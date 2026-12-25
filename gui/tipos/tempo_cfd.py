"""O ESCOAMENTO NO TEMPO DO CFD na janela principal: em que pé está o de cada análise no disco e a simulação dele em segundo plano
(execucao/simular_tempo.py), com o andamento nas abas e na barra de estado.

Uma classe de mistura de gui/main.py (MainWindow), ao lado de gui/tipos/escoamento_cfd.py, que sabe se há um permanente de onde partir, e de
gui/tipos/erosao_cfd.py, que lança a areia neste quando a análise o pede.
"""
from __future__ import annotations

import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from PyQt6.QtWidgets import QMessageBox

from core.analises import Analise
from core.cfd import escrita_tempo, instantes_corte, meio_disco, passagem, tempo_disco
from core.cfd.caso_escoamento import LAMINAR
from core.cfd.dominio import ResultadoCFD
from core.cfd.monitores import Historico, Leitura
from core.cfd.tempo_disco import ASSENTOU, TempoGravado
from core.dnv.avisos import ErroEntrada
from execucao import estado, simular_tempo
from execucao.erros import ErroExecucao
from execucao.estado import EstadoTempo
from execucao.simular_tempo import Andamento
from gui.dialogs.cfd import JanelaCFD
from gui.dialogs.cfd_tempo import SituacaoNoTempo
from gui.graficos.tempo_cfd import DadosNoTempo
from gui.leitor import Leitor, Pedido
from gui.leitor import Leitura as LeituraDoDisco
from gui.servico_cfd import TEMPO, Trabalho
from gui.tipos import linhas_escoamento, linhas_tempo
from gui.widgets import textos as tx
from gui.widgets.celulas import TradutorDuplo, juntar
from gui.widgets.formatacao import aviso_guardado, texto_motivo, textos_avisos
from gui.widgets.mensagens import AVISO, INFO
from idiomas import Tradutor

FALHOU = "ui.log.cfd.tempo_falhou"
INTERVALO = 1.0                       # as telas acompanham a simulação de tanto em tanto tempo [s]


def _du(conta: ResultadoCFD) -> float:
    """D/U [s]."""
    return conta.fluido.d / conta.fluido.u


class TempoCFD:
    def _criar_tempo_cfd(self) -> None:
        self.falhas_tempo: dict[str, ErroEntrada] = {}           # a última de cada análise, nesta sessão
        self.andamento_tempo: Andamento | None = None
        self._no_tempo_de: ResultadoCFD | None = None            # a conta que a simulação usa
        self._tempos: dict[str, EstadoTempo] = {}                # o que já se leu do disco para a tela de agora
        self._historico_tempo: tuple[Any, Historico] | None = None
        self.leitor_instantes = Leitor(self)
        self.leitor_instantes.mudou.connect(self.vista_modelo.instantes_andaram)

    # ---- no disco --------------------------------------------------------------------------------------------------------------
    def estado_do_tempo(self, analise: Analise, conta: ResultadoCFD) -> EstadoTempo:
        """Lido do disco uma vez por seleção, como o do permanente. `conta` tem malha."""
        if analise.id not in self._tempos:
            entradas = conta.entradas.tempo
            self._tempos[analise.id] = estado.ler_tempo(self.estado_da_malha(analise, conta), self.estado_do_escoamento(analise, conta),
                                                        tempo_disco.impressao(entradas, escrita_tempo.duracao_do_quadro(conta)))
        return self._tempos[analise.id]

    def tempo_da_areia(self, analise: Analise, conta: ResultadoCFD) -> EstadoTempo | None:
        """O escoamento no tempo em que os grãos andam; None quando a análise os lança no permanente."""
        return self.estado_do_tempo(analise, conta) if conta.entradas.tempo.ligado else None

    def _sendo_no_tempo(self, ident: str | None) -> bool:
        trabalho = self.servico_cfd.trabalho
        return trabalho is not None and trabalho.tipo == TEMPO and trabalho.ident == ident

    def tempo_que_vale(self, analise: Analise, conta: ResultadoCFD) -> TempoGravado | None:
        """O das entradas de agora, já com as médias; None quando não há um."""
        if conta.malha is None or not conta.entradas.tempo.ligado or self._sendo_no_tempo(analise.id):
            return None
        lido = self.estado_do_tempo(analise, conta)
        return lido.gravado if lido.situacao == estado.ATUAL and lido.gravado.numeros is not None else None

    def chave_do_tempo(self, analise: Analise, conta: ResultadoCFD) -> Any:
        """Muda quando a aba Charts tem de se refazer por causa dele."""
        g = self.tempo_que_vale(analise, conta)
        return self._sendo_no_tempo(analise.id), None if g is None else (g.criada, g.ultimo)

    def _ler_historico_no_tempo(self, pasta: Path, g: TempoGravado) -> Historico:
        """ErroEntrada quando os arquivos saíram do lugar ou não se leem."""
        chave = pasta, g.criada, g.ultimo
        if self._historico_tempo is None or self._historico_tempo[0] != chave:
            try:
                self._historico_tempo = chave, Leitura(pasta / tempo_disco.PASTA, 0.0, float).ler()
            except (OSError, ValueError, IndexError) as erro:
                raise ErroExecucao("erro.cfd.arquivo_do_solver", arquivo=str(pasta / tempo_disco.PASTA), motivo=str(erro)) from erro
        return self._historico_tempo[1]

    def dados_no_tempo(self, analise: Analise, conta: ResultadoCFD | None) -> DadosNoTempo | None:
        """O que a aba Charts e a janela da análise desenham: a simulação que está rodando, ou o resultado no disco."""
        if conta is None or conta.malha is None:
            return None
        if self._sendo_no_tempo(analise.id):
            if self.andamento_tempo is None:
                return None
            de = self._no_tempo_de or conta
            return DadosNoTempo(de.entradas.tempo, de.fluido.por_pressao, _du(de), lambda h=self.andamento_tempo.historico: h, None, de)
        g = self.tempo_que_vale(analise, conta)
        if g is None:
            return None
        pasta, du = self.estado_da_malha(analise, conta).pasta, _du(conta)
        return DadosNoTempo(conta.entradas.tempo, conta.fluido.por_pressao, du, lambda: self._ler_historico_no_tempo(pasta, g),
                            (g.primeiro * g.quadro / du, g.ultimo * g.quadro / du), conta)

    def quadros_da_janela(self, analise: Analise, conta: ResultadoCFD, g: TempoGravado) -> tuple[list[Path], list[float]]:
        """(a pasta, o instante [s]) de cada um. ErroEntrada quando alguma saiu do lugar."""
        pasta, numeros = self.estado_da_malha(analise, conta).pasta / tempo_disco.PASTA, range(g.primeiro, g.ultimo + 1)
        try:
            gravados = tempo_disco.quadros(pasta, g.quadro)
            return [gravados[k] for k in numeros], [k * g.quadro for k in numeros]
        except (OSError, KeyError) as erro:
            raise ErroExecucao("erro.cfd.arquivo_do_solver", arquivo=str(pasta), motivo=str(erro)) from erro

    def instantes_do_cfd(self, analise: Analise, conta: ResultadoCFD | None) -> Callable[[], LeituraDoDisco] | None:
        """A função que lê os instantes da janela para a aba Model, em segundo plano; None quando não há um escoamento no tempo que valha."""
        g = None if conta is None else self.tempo_que_vale(analise, conta)
        if g is None:
            return None

        def ler() -> LeituraDoDisco:
            pastas, tempos = self.quadros_da_janela(analise, conta, g)
            return self.leitor_instantes.pedir((pastas[0].parent, g.criada, g.ultimo, conta.entradas), lambda: Pedido(
                len(pastas), lambda: instantes_corte.ler(conta, pastas, tempos), pastas.__getitem__))
        return ler

    # ---- a janela da análise ---------------------------------------------------------------------------------------------------------
    def _ligar_tempo(self, janela: JanelaCFD) -> None:
        janela.tempo_fn = lambda: self._situacao_no_tempo(janela.id_analise)
        janela.simular_tempo_fn = lambda do_zero: self.simular_no_tempo(janela.id_analise, do_zero)

    def _situacao_no_tempo(self, ident: str | None) -> SituacaoNoTempo:
        t = self.t
        analise, trabalho = self.analise(ident), self.servico_cfd.trabalho
        calculo = self.calculo_valido(analise)
        rodando = self._sendo_no_tempo(ident)
        passo = self._texto_do_passo(trabalho) if rodando else ""
        if calculo is None or calculo.resultado.malha is None:            # os botões calculam antes com o que está na janela
            recado, _instalado = self._recado_no_tempo(ident, None, rodando)
            return SituacaoNoTempo(t("ui.cfd.tempo.sem_conta") if calculo is None else texto_motivo(calculo.resultado.sem_malha, t),
                                   recado=recado, passo=passo, rodando=rodando, pode=calculo is None and trabalho is None)
        conta, entradas, duplo = calculo.resultado, calculo.resultado.entradas.tempo, TradutorDuplo(t)
        if not rodando:                                  # a pasta pode ter mudado fora do programa
            self._esquecer_disco(analise.id)
        lido, permanente = self.estado_do_tempo(analise, conta), self._que_vale(analise, conta)
        recado, instalado = self._recado_no_tempo(ident, lido, rodando)
        if permanente is None and not recado:
            recado = t("ui.cfd.tempo.sem_permanente")
        g = lido.gravado
        acabou = lido.situacao == estado.ATUAL and g.fim == ASSENTOU and g.criterios == entradas.criterios
        a = self.andamento_tempo if rodando else None
        andamento = "" if a is None else juntar([p for p in (linhas_tempo.andamento(a, duplo), linhas_tempo.medias(a, entradas, _du(conta), duplo)) if p])
        return SituacaoNoTempo(
            situacao=t("ui.cfd.tempo.simulando") if rodando else linhas_tempo.situacao(lido, _du(conta), t), recado=recado, passo=passo, andamento=andamento,
            rodando=rodando, pode=instalado and trabalho is None and permanente is not None, continuar=lido.situacao == estado.ATUAL and not acabou,
            acabou=acabou, dados=self.dados_no_tempo(analise, conta),
            versao=(ident, len(a.historico)) if a is not None else (ident, self.chave_do_tempo(analise, conta)),
            tamanho=duplo("ui.cfd.tempo.tamanho", du=_du(conta), passagem=passagem.em_du(conta.dominio, conta.caso.d), n=entradas.intervalos + 1,
                          gb=escrita_tempo.espaco(conta) / 1.0e9, areia=meio_disco.espaco(conta.malha, conta.fluido.modelo != LAMINAR,
                                                                                         entradas.intervalos + 1, conta.fluido.mistura is not None) / 1.0e9))

    def _recado_no_tempo(self, ident: str | None, lido: EstadoTempo | None, rodando: bool) -> tuple[str, bool]:
        """(o que dizer embaixo dos botões, se há um solver)."""
        t, trabalho = self.t, self.servico_cfd.trabalho
        try:
            self.instalacao_cfd()
        except ErroEntrada as erro:
            return texto_motivo(erro, t), False
        if rodando:
            return "", True
        if trabalho is not None:
            return t("ui.cfd.gerar.ocupado", nome=tx.em(trabalho.nome, t)), True
        if ident in self.falhas_tempo:
            return texto_motivo(self.falhas_tempo[ident], t), True
        if lido is not None and lido.situacao == estado.ATUAL:
            return "\n".join(textos_avisos(lido.gravado.avisos(), t)), True
        return "", True

    # ---- simular ----------------------------------------------------------------------------------------------------------------------
    def _perguntar_apagar_tempo(self, nome: str, resumo: str) -> bool:
        """O que o usuário pediu apaga um escoamento no tempo já calculado (isolada para as réguas)."""
        resposta = QMessageBox.question(
            self, self.t("ui.cfd.tempo.apagar_titulo"), self.t("ui.cfd.tempo.apagar_texto", nome=nome, resumo=resumo),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
        return resposta == QMessageBox.StandardButton.Yes

    def simular_no_tempo(self, ident: str | None, do_zero: bool = False) -> bool:
        """O escoamento no tempo de uma análise com o permanente calculado, em segundo plano. Devolve se começou."""
        pronto = self._antes_de_rodar(ident, self.falhas_tempo, FALHOU)
        if pronto is None:
            return False
        analise, conta, instalacao, destino = pronto
        if not conta.entradas.tempo.ligado:
            return False
        if self._que_vale(analise, conta) is None:
            self.falhas_tempo[analise.id] = ErroExecucao("erro.cfd.sem_escoamento")
            self._atualizar_janela_cfd()
            return False
        lido = self.estado_do_tempo(analise, conta)
        if (do_zero or lido.situacao != estado.ATUAL) and lido.gravado is not None and lido.gravado.numeros is not None:
            if not self._perguntar_apagar_tempo(self.nome_analise(analise), linhas_tempo.situacao(lido, _du(conta), self.t)):
                return False
        elif not self._pode_apagar_erosao(analise, conta):          # ele continua e muda: a erosão feita nele não fica
            return False
        nome, n = self.nome_guardado(analise), self.processos_cfd(conta)
        self.mensagens.registrar(tx.chave("ui.log.cfd.tempo_simulando", nome=nome, n=conta.malha.n_celulas, processos=n, pasta=str(destino)),
                                 origem=nome, id_origem=analise.id)
        self.andamento_tempo, self._no_tempo_de = None, conta
        pedido = simular_tempo.Pedido(conta, n, do_zero)
        self._comecar(Trabalho(TEMPO, analise.id, nome, self.projeto, self.caminho, destino),
                      lambda avisar, parar: simular_tempo.simular(pedido, instalacao, destino, avisar, parar))
        self._mostrar_selecao()
        return True

    # ---- enquanto ele roda ------------------------------------------------------------------------------------------------------------------
    def _tempo_avisou(self, trabalho: Trabalho, aviso: Andamento) -> None:
        self.andamento_tempo = aviso
        if time.monotonic() - self._mostrado_em < INTERVALO:
            return
        self._mostrar_trabalho()
        analise = self._analise_do_trabalho(trabalho)
        if analise is not None and analise.id == self.id_selecionado:
            calculo = self.calculo_valido(analise)
            self.graficos.atualizar_cfd_no_tempo(self.dados_no_tempo(analise, None if calculo is None else calculo.resultado))
        self._mostrado_em = time.monotonic()                        # depois de desenhar: numa máquina lenta os avisos não se amontoam

    def _texto_da_barra_no_tempo(self, trabalho: Trabalho) -> str:
        """Quanto ele já andou; vazio quando o passo é outro."""
        if trabalho.passo != simular_tempo.RESOLVER or self.andamento_tempo is None:
            return ""
        return linhas_tempo.andamento(self.andamento_tempo, self.t)

    # ---- como ele acabou ------------------------------------------------------------------------------------------------------------------------
    def _tempo_acabou(self, trabalho: Trabalho) -> None:
        self.andamento_tempo, self._no_tempo_de = None, None
        self._esquecer_disco(trabalho.ident)
        self._mostrar_selecao()
        self._mostrar_trabalho()

    def _tempo_terminou(self, trabalho: Trabalho, g: TempoGravado) -> None:
        fecho = tx.chave(linhas_tempo.CHAVES_FIM[g.fim], **linhas_tempo.do_fim(g, _du(self._no_tempo_de)))
        self.mensagens.registrar(tx.chave("ui.log.cfd.tempo_simulado", nome=trabalho.nome, pasta=str(trabalho.pasta / tempo_disco.PASTA), fim=fecho),
                                 INFO if g.fim == ASSENTOU else AVISO, trabalho.nome, trabalho.ident)
        self.mensagens.mostrar_avisos([aviso_guardado(a) for a in g.avisos()], trabalho.nome, trabalho.ident)
        self._tempo_acabou(trabalho)

    def _tempo_falhou(self, trabalho: Trabalho, erro: ErroEntrada) -> None:
        if self._analise_do_trabalho(trabalho) is not None:
            self.falhas_tempo[trabalho.ident] = erro
        self._registrar_falha_da_simulacao(trabalho.ident, trabalho.nome, erro, FALHOU)
        self._tempo_acabou(trabalho)

    def _tempo_parou(self, trabalho: Trabalho) -> None:
        self.mensagens.registrar(tx.chave("ui.log.cfd.tempo_parado", nome=trabalho.nome), origem=trabalho.nome, id_origem=trabalho.ident)
        self._tempo_acabou(trabalho)

    # ---- as linhas ----------------------------------------------------------------------------------------------------------------------------
    def linhas_do_tempo(self, analise: Analise, conta: ResultadoCFD, t: Tradutor) -> list[tuple[str, str]]:
        """O Properties: em que pé ele está; nada quando a areia anda no permanente."""
        if conta.malha is None or not conta.entradas.tempo.ligado:
            return []
        texto = (t("ui.cfd.tempo.simulando") if self._sendo_no_tempo(analise.id)
                 else linhas_tempo.situacao(self.estado_do_tempo(analise, conta), _du(conta), t))
        return [(t("ui.cfd.disco.situacao_tempo"), texto)]

    def secoes_do_tempo(self, analise: Analise, conta: ResultadoCFD, t: Tradutor) -> dict[str, linhas_escoamento.Linhas]:
        """A aba Results."""
        if conta.malha is None or not conta.entradas.tempo.ligado:
            return {}
        if self._sendo_no_tempo(analise.id):
            return {t("ui.cfd.sec.tempo"): [(t("ui.cfd.disco.situacao_tempo"), t("ui.cfd.tempo.simulando"))]}
        return {t("ui.cfd.sec.tempo"): linhas_tempo.no_disco(self.estado_do_tempo(analise, conta), conta.fluido.por_pressao, _du(conta), t)}
