"""A PAREDE QUE RECUA na janela principal: em que pé está a conta de cada análise no disco, e a conta em segundo plano (execucao/recuar.py), com a etapa em
que ela vai nas janelas e na barra de estado.

Uma classe de mistura de gui/main.py (MainWindow), ao lado de gui/tipos/erosao_cfd.py, que sabe se há uma erosão que valha: a primeira etapa é ela.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from PyQt6.QtWidgets import QMessageBox

from core.analises import Analise
from core.cfd import conferencia_recuo, recuo, recuo_disco
from core.cfd.caso_disco import INTERROMPIDO, PAROU, ErroRegistro
from core.cfd.dominio import ResultadoCFD
from core.cfd.parede_no_tempo import ParedeNoTempo
from core.cfd.recuo import MALHA, MM, PERFUROU, ParedeDeProjeto
from core.cfd.recuo_disco import RecuoGravado
from core.dnv.avisos import ErroEntrada
from execucao import estado, recuar
from execucao.erros import ErroExecucao
from execucao.estado import EstadoRecuo
from execucao.gerar_malha import Gerada
from gui.dialogs.cfd import JanelaCFD
from gui.dialogs.cfd_recuo import SituacaoRecuo
from gui.graficos.recuo_cfd import DadosDoRecuo
from gui.servico_cfd import RECUO, Trabalho
from gui.tipos import linhas_recuo
from gui.widgets import textos as tx
from gui.widgets.celulas import TradutorDuplo
from gui.widgets.formatacao import aviso_guardado, texto_motivo, textos_avisos
from gui.widgets.mensagens import AVISO, INFO
from idiomas import Tradutor

FALHOU = "ui.log.cfd.recuo_falhou"


class RecuoCFD:
    def _criar_recuo_cfd(self) -> None:
        self.falhas_recuo: dict[str, ErroEntrada] = {}           # a última de cada análise, nesta sessão
        self.etapa_do_recuo: recuar.NaEtapa | None = None        # a que está a fazer-se; None enquanto a conta ainda lê as prontas
        self._prontas: RecuoGravado | None = None                # as etapas prontas da conta que está a correr
        self._recuada: ResultadoCFD | None = None                # a conta que ela usa
        self._recuos: dict[str, EstadoRecuo] = {}                # o que já se leu do disco para a tela de agora
        self._no_tempo: tuple[Any, ParedeNoTempo] | None = None  # a do último resultado aberto

    # ---- no disco --------------------------------------------------------------------------------------------------------------
    def estado_do_recuo(self, analise: Analise, conta: ResultadoCFD) -> EstadoRecuo:
        """Lido do disco uma vez por seleção, como o da erosão. `conta` tem malha."""
        if analise.id not in self._recuos:
            self._recuos[analise.id] = estado.ler_recuo(self.estado_da_malha(analise, conta), self.estado_da_erosao(analise, conta), recuo.impressao(conta))
        return self._recuos[analise.id]

    def _sendo_recuada(self, ident: str | None) -> bool:
        trabalho = self.servico_cfd.trabalho
        return trabalho is not None and trabalho.tipo == RECUO and trabalho.ident == ident

    def dados_do_recuo(self, analise: Analise, conta: ResultadoCFD | None) -> DadosDoRecuo | None:
        """O que as abas, a janela da análise e o relatório mostram: a conta das entradas de agora, com pelo menos uma etapa; None sem ela."""
        if conta is None or not conta.entradas.recuo.ligado or self._sendo_recuada(analise.id) or self.dados_da_erosao(analise, conta) is None:
            return None
        lido = self.estado_do_recuo(analise, conta)
        if lido.situacao != estado.ATUAL or not lido.gravado.etapas:
            return None
        return self._dados_do_recuo(conta, self.estado_da_malha(analise, conta).pasta, lido.gravado)

    def _dados_do_recuo(self, conta: ResultadoCFD, pasta: Path, g: RecuoGravado) -> DadosDoRecuo:
        return DadosDoRecuo(conta, g, lambda: self._ler_parede_no_tempo(conta, pasta, g))

    def _ler_parede_no_tempo(self, conta: ResultadoCFD, pasta: Path, g: RecuoGravado) -> ParedeNoTempo:
        """As etapas leem-se do disco quando um desenho as pede: ErroEntrada quando o arquivo de uma saiu do lugar."""
        chave = pasta, g.criada, len(g.etapas)
        if self._no_tempo is None or self._no_tempo[0] != chave:
            parede = self._parede_de(conta)

            def ler(k: int) -> recuo_disco.CamposDaEtapa:
                return self._do_disco(recuo_disco.arquivo(pasta, k), lambda: recuo_disco.ler_campos(pasta, k, len(parede)))

            self._no_tempo = chave, ParedeNoTempo(ParedeDeProjeto(conta, parede), g, ler)
        return self._no_tempo[1]

    def chave_do_recuo(self, analise: Analise, conta: ResultadoCFD) -> Any:
        """Muda quando as abas Model e Charts têm de se refazer por causa dela."""
        dados = self.dados_do_recuo(analise, conta)
        return self._sendo_recuada(analise.id), None if dados is None else (dados.gravado.criada, dados.gravado.fim, len(dados.gravado.etapas))

    # ---- a janela da análise ------------------------------------------------------------------------------------------------------------
    def _ligar_recuo(self, janela: JanelaCFD) -> None:
        janela.recuo_fn = lambda: self._situacao_do_recuo(janela.id_analise)
        janela.recuar_fn = lambda do_zero: self.calcular_recuo(janela.id_analise, do_zero)

    def _situacao_do_recuo(self, ident: str | None) -> SituacaoRecuo:
        t, duplo = self.t, TradutorDuplo(self.t)
        analise, trabalho = self.analise(ident), self.servico_cfd.trabalho
        calculo, rodando = self.calculo_valido(analise), self._sendo_recuada(ident)
        prontas: tuple[tuple[Any, ...], ...] = ()
        if rodando and self._prontas is not None:
            prontas = tuple(map(tuple, linhas_recuo.etapas(self._dados_do_recuo(self._recuada, trabalho.pasta, self._prontas), duplo)))
        passo, andamento = (self._texto_do_passo(trabalho), self._andamento_da_erosao(trabalho)) if rodando else ("", "")
        if calculo is None or calculo.resultado.malha is None:            # os botões calculam antes com o que está na janela
            recado = self._recado_do_recuo(ident, None, rodando)
            return SituacaoRecuo(t("ui.cfd.recuo.sem_conta") if calculo is None else texto_motivo(calculo.resultado.sem_malha, t), recado=recado, passo=passo,
                                 andamento=andamento, rodando=rodando, etapas=prontas)
        conta = calculo.resultado
        if not rodando:                                  # a pasta pode ter mudado fora do programa
            self._esquecer_disco(analise.id)
        da_erosao, dados = self.dados_da_erosao(analise, conta), self.dados_do_recuo(analise, conta)
        lido, sem_solver = self.estado_do_recuo(analise, conta), self._sem_solver()
        tem_pico = da_erosao is not None and da_erosao.gravada.numeros.pico is not None
        recado = self._recado_do_recuo(ident, [] if dados is None else conferencia_recuo.avisos(dados.gravado), rodando)
        nao_recua = self._por_que_nao_recua(conta)
        if nao_recua is not None and not rodando:
            recado = texto_motivo(nao_recua, t)
        elif not recado and not rodando:
            recado = sem_solver or ("" if tem_pico else t("ui.cfd.recuo.sem_erosao"))
        vale = not rodando and lido.situacao == estado.ATUAL
        continuar = vale and lido.gravado.fim in (PAROU, INTERROMPIDO)
        return SituacaoRecuo(
            situacao=t("ui.cfd.recuo.calculando") if rodando else linhas_recuo.situacao(lido, t), recado=recado, passo=passo, andamento=andamento,
            rodando=rodando, pode=trabalho is None and not sem_solver and tem_pico and nao_recua is None, continuar=continuar, acabou=vale and not continuar,
            etapas=prontas if dados is None else tuple(map(tuple, linhas_recuo.etapas(dados, duplo))))

    @staticmethod
    def _por_que_nao_recua(conta: ResultadoCFD) -> ErroEntrada | None:
        """O que impede a conta nesta malha, com qualquer erosão."""
        try:
            recuo.exigir_furo_liso(conta)
        except ErroEntrada as erro:
            return erro
        return None

    def _recado_do_recuo(self, ident: str | None, avisos: list | None, rodando: bool) -> str:
        """O que dizer embaixo dos botões."""
        t, trabalho = self.t, self.servico_cfd.trabalho
        if rodando:
            return ""
        if trabalho is not None:
            return t("ui.cfd.gerar.ocupado", nome=tx.em(trabalho.nome, t))
        if ident in self.falhas_recuo:
            return texto_motivo(self.falhas_recuo[ident], t)
        return "\n".join(textos_avisos(avisos, t)) if avisos else ""

    # ---- calcular ---------------------------------------------------------------------------------------------------------------------------
    def _perguntar_apagar_recuo(self, nome: str, resumo: str) -> bool:
        """O que o usuário pediu deixa sem valor uma conta já feita (isolada para as réguas)."""
        resposta = QMessageBox.question(
            self, self.t("ui.cfd.recuo.apagar_titulo"), self.t("ui.cfd.recuo.apagar_texto", nome=nome, resumo=resumo),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
        return resposta == QMessageBox.StandardButton.Yes

    def _pode_apagar_recuo(self, analise: Analise, conta: ResultadoCFD) -> bool:
        """Sem etapas prontas no disco, sim; com elas, o usuário decide. As que já não são da erosão que está lá não valem nada: não se pergunta."""
        self._esquecer_disco(analise.id)
        lido = self.estado_do_recuo(analise, conta)
        da_erosao = self.estado_da_erosao(analise, conta).gravada
        if lido.gravado is None or not lido.gravado.etapas or lido.gravado.erosao != (da_erosao.criada, da_erosao.rodadas):
            return True
        return self._perguntar_apagar_recuo(self.nome_analise(analise), linhas_recuo.do_fim(lido.gravado).em(self.t))

    def calcular_recuo(self, ident: str | None, do_zero: bool = False) -> bool:
        """A conta de uma análise com a erosão calculada, em segundo plano. Devolve se começou."""
        pronto = self._antes_de_rodar(ident, self.falhas_recuo, FALHOU)
        if pronto is None:
            return False
        analise, conta, instalacao, destino = pronto
        if not conta.entradas.recuo.ligado:
            return False
        da_erosao, nao_recua = self.dados_da_erosao(analise, conta), self._por_que_nao_recua(conta)
        if nao_recua is not None or da_erosao is None or da_erosao.gravada.numeros.pico is None:
            self.falhas_recuo[analise.id] = nao_recua or ErroExecucao("erro.cfd.recuo_sem_erosao")
            self._atualizar_janela_cfd()
            return False
        if (do_zero or self.estado_do_recuo(analise, conta).situacao != estado.ATUAL) and not self._pode_apagar_recuo(analise, conta):
            return False
        nome, n = self.nome_guardado(analise), self.processos_cfd(conta)
        self.mensagens.registrar(tx.chave("ui.log.cfd.recuando", nome=nome, horizonte=conta.entradas.recuo.horizonte, processos=n, pasta=str(destino)),
                                 origem=nome, id_origem=analise.id)
        self._recuada, self._prontas, self.etapa_do_recuo = conta, None, None
        self._sem_andamento()
        pedido = recuar.Pedido(conta, n, do_zero)
        self._comecar(Trabalho(RECUO, analise.id, nome, self.projeto, self.caminho, destino),
                      lambda avisar, parar: recuar.recuar(pedido, instalacao, destino, avisar, parar))
        self._mostrar_selecao()
        return True

    # ---- enquanto ela corre ------------------------------------------------------------------------------------------------------------------
    def _recuo_avisou(self, trabalho: Trabalho, aviso: Any) -> None:
        if isinstance(aviso, recuar.NaEtapa):
            self.etapa_do_recuo = aviso
            self._sem_andamento()
            try:                                         # as prontas até aqui já estão no disco
                self._prontas = recuo_disco.ler(trabalho.pasta)
            except (OSError, ErroRegistro):              # a tabela delas espera a etapa seguinte
                self._prontas = None
            self.mensagens.registrar(tx.chave("ui.log.cfd.recuo_etapa", nome=trabalho.nome, k=aviso.numero, inicio=aviso.inicio), origem=trabalho.nome,
                                     id_origem=trabalho.ident)
            self._mostrar_trabalho()
        elif isinstance(aviso, Gerada):                  # a malha de uma etapa: só interessa quando deixou outra de lado
            self._registrar_guardada(trabalho, aviso)
        else:
            self._guardar_andamento(aviso)

    def _texto_da_etapa(self) -> str:
        """A que está a fazer-se; vazio enquanto não se sabe."""
        e = self.etapa_do_recuo
        return "" if e is None else self.t("ui.cfd.recuo.na_etapa", k=e.numero, inicio=e.inicio, horizonte=e.conta.entradas.recuo.horizonte)

    # ---- como ela acabou -----------------------------------------------------------------------------------------------------------------------
    def _recuo_acabou(self, trabalho: Trabalho) -> None:
        self._recuada, self._prontas, self.etapa_do_recuo = None, None, None
        self._sem_andamento()
        self._esquecer_disco(trabalho.ident)
        self._mostrar_selecao()
        self._mostrar_trabalho()

    def _recuo_terminou(self, trabalho: Trabalho, g: RecuoGravado) -> None:
        fecho = linhas_recuo.do_fim(g)
        texto = (tx.chave("ui.log.cfd.recuado", nome=trabalho.nome, fim=fecho, fundo=g.etapas[-1].mais_fundo.valor / MM) if g.etapas else
                 tx.chave("ui.log.cfd.recuado_sem", nome=trabalho.nome, fim=fecho))
        self.mensagens.registrar(texto, AVISO if g.fim in (MALHA, recuo.LIMITE) else INFO, trabalho.nome, trabalho.ident)
        if g.etapas:
            self.mensagens.mostrar_avisos([aviso_guardado(a) for a in conferencia_recuo.avisos(g)], trabalho.nome, trabalho.ident)
        self._recuo_acabou(trabalho)

    def _recuo_falhou(self, trabalho: Trabalho, erro: ErroEntrada) -> None:
        if self._analise_do_trabalho(trabalho) is not None:
            self.falhas_recuo[trabalho.ident] = erro
        self._registrar_falha_da_simulacao(trabalho.ident, trabalho.nome, erro, FALHOU)
        self._recuo_acabou(trabalho)

    def _recuo_parou(self, trabalho: Trabalho) -> None:
        """Antes de a primeira etapa acabar; depois dela, a conta termina com as prontas."""
        self.mensagens.registrar(tx.chave("ui.log.cfd.recuo_parado", nome=trabalho.nome), origem=trabalho.nome, id_origem=trabalho.ident)
        self._recuo_acabou(trabalho)

    # ---- as linhas ----------------------------------------------------------------------------------------------------------------------------
    def linhas_do_recuo(self, analise: Analise, conta: ResultadoCFD, t: Tradutor) -> list[tuple[str, float | str]]:
        """O Properties: em que pé ela está, até onde chegou e a maior profundidade; nada quando a análise não a pede."""
        if conta.malha is None or not conta.entradas.recuo.ligado:
            return []
        linhas: list[tuple[str, float | str]] = [(t("ui.cfd.disco.situacao_recuo"), self._texto_do_recuo(analise, conta, t))]
        dados = self.dados_do_recuo(analise, conta)
        if dados is not None:
            linhas.append((t("ui.cfd.recuo.num.vida_com" if dados.gravado.fim == PERFUROU else "ui.cfd.recuo.num.tempo"), dados.gravado.tempo))
            linhas.append((t("ui.cfd.recuo.num.fundo"), dados.gravado.etapas[-1].mais_fundo.valor / MM))
        return linhas

    def secoes_do_recuo(self, analise: Analise, conta: ResultadoCFD, t: Tradutor) -> dict[str, linhas_recuo.Linhas]:
        """A aba Results."""
        if conta.malha is None or not conta.entradas.recuo.ligado:
            return {}
        dados = self.dados_do_recuo(analise, conta)
        if dados is None:
            return {t("ui.cfd.sec.recuo"): [(t("ui.cfd.disco.situacao_recuo"), self._texto_do_recuo(analise, conta, t))]}
        return linhas_recuo.secoes(dados, t)

    def _texto_do_recuo(self, analise: Analise, conta: ResultadoCFD, t: Tradutor) -> str:
        return t("ui.cfd.recuo.calculando") if self._sendo_recuada(analise.id) else linhas_recuo.situacao(self.estado_do_recuo(analise, conta), t)
