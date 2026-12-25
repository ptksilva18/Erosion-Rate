"""A EROSÃO DO CFD na janela principal: em que pé está a de cada análise no disco, a areia lançada no escoamento calculado
(execucao/simular_areia.py) e o estudo de malha (execucao/estudar_malha.py) em segundo plano, o que as abas mostram, e o relatório. A areia não
precisa do solver; o estudo precisa, porque faz a malha e o escoamento de outras duas.

Uma classe de mistura de gui/main.py (MainWindow), ao lado de gui/tipos/malha_cfd.py, que é a dona do serviço de fundo, e de
gui/tipos/escoamento_cfd.py, que sabe se há um escoamento que valha.
"""
from __future__ import annotations

import time
from pathlib import Path
from typing import Any

from PyQt6.QtWidgets import QFileDialog, QMessageBox

from core import disco
from core.analises import Analise
from core.cfd import conferencia_erosao, conferencia_recuo, decomposicao, dominio, erosao_disco, lancamento, resultado_areia, superficie
from core.cfd import trajetorias as dos_caminhos
from core.cfd.caso_cfd import CasoCFD
from core.cfd.dominio import ResultadoCFD
from core.cfd.erosao_disco import ErosaoGravada
from core.cfd.estudo_malha import MALHAS, EstudoMalha
from core.cfd.resultado_areia import MapaErosao
from core.cfd.superficie import Superficie
from core.cfd.trajetorias import Trajetorias
from core.dnv.avisos import ErroEntrada
from core.dnv.componentes import saidas
from execucao import estado, estudar_malha, pastas, simular, simular_areia, simular_tempo
from execucao.erros import ErroExecucao
from execucao.estado import EstadoErosao
from execucao.gerar_malha import Gerada
from execucao.simular import Alongada
from execucao.simular_areia import Erodida
from gui import relatorio_cfd
from gui.desenhos.vista_modelo import CAMINHOS, MAPA_EROSAO
from gui.desenhos.vista_recuo import PAREDE_GASTA
from gui.dialogs.cfd import JanelaCFD
from gui.dialogs.cfd_areia import SituacaoErosao
from gui.graficos.erosao_cfd import DadosDaErosao
from gui.servico_cfd import AREIA, ESTUDO, RECUO, Trabalho
from gui.tipos import linhas_areia, linhas_carcaca, linhas_choke, linhas_haste
from gui.widgets.partes import CHAVES, DA_CARCACA, DO_CHOKE, nome, onde
from gui.widgets import textos as tx
from gui.widgets.celulas import TradutorDuplo
from gui.widgets.formatacao import aviso_guardado, motivo_guardado, texto_motivo, textos_avisos
from gui.widgets.mensagens import AVISO, INFO
from idiomas import Tradutor

INTERVALO = 1.0                       # a barra de estado acompanha as partículas de tanto em tanto tempo [s]


class ErosaoCFD:
    def _criar_erosao_cfd(self) -> None:
        self.falhas_erosao: dict[str, ErroEntrada] = {}          # a última de cada análise, nesta sessão
        self.andamento_areia: simular_areia.Andamento | None = None
        self.semeando: simular_areia.Semeando | None = None      # os instantes do escoamento no tempo que já servem aos grãos
        self.malha_do_estudo: estudar_malha.Malha | None = None  # a em que o estudo está
        self._erosoes: dict[str, EstadoErosao] = {}              # o que já se leu do disco para a tela de agora
        self._parede: tuple[Any, Superficie] | None = None       # a da última malha mostrada
        self._mapa: tuple[Any, MapaErosao] | None = None         # o do último resultado aberto
        self._caminhos: tuple[Any, Trajetorias] | None = None

    # ---- a erosão no disco -----------------------------------------------------------------------------------------------------------
    def estado_da_erosao(self, analise: Analise, conta: ResultadoCFD) -> EstadoErosao:
        """Lido do disco uma vez por seleção, como os da malha e do escoamento. `conta` tem malha."""
        if analise.id not in self._erosoes:
            self._erosoes[analise.id] = estado.ler_erosao(self.estado_da_malha(analise, conta), self.estado_do_escoamento(analise, conta),
                                                          lancamento.impressao(conta), resultado_areia.impressao(conta), self.tempo_da_areia(analise, conta))
        return self._erosoes[analise.id]

    def _sendo_erodida(self, ident: str | None) -> bool:
        trabalho = self.servico_cfd.trabalho
        return trabalho is not None and trabalho.tipo == AREIA and trabalho.ident == ident

    def dados_da_erosao(self, analise: Analise, conta: ResultadoCFD | None) -> DadosDaErosao | None:
        """O que as abas, a janela da análise e o relatório mostram: a erosão das entradas de agora, já com os números; None sem ela."""
        achado = None if conta is None or self._sendo_erodida(analise.id) else self._que_vale(analise, conta)
        if achado is None:
            return None
        lida = self.estado_da_erosao(analise, conta)
        if lida.situacao != estado.ATUAL or lida.gravada.numeros is None:
            return None
        pasta, gravada = achado[0], lida.gravada
        return DadosDaErosao(conta, gravada, conferencia_erosao.estudo_atual(conta, gravada),
                             lambda: self._ler_mapa(conta, pasta, gravada), lambda: self._ler_caminhos(pasta, gravada),
                             self.tempo_que_vale(analise, conta))

    def chave_da_erosao(self, analise: Analise, conta: ResultadoCFD) -> Any:
        """Muda quando as abas Model e Charts têm de se refazer por causa da erosão."""
        dados = self.dados_da_erosao(analise, conta)
        if dados is None:
            return self._sendo_erodida(analise.id)
        g = dados.gravada
        return g.criada, g.rodadas, g.medida, g.erro_pct, dados.estudo_atual, None if g.estudo is None else len(g.estudo.niveis)

    def _ler_mapa(self, conta: ResultadoCFD, pasta: Path, g: ErosaoGravada) -> tuple[Superficie, MapaErosao]:
        """ErroEntrada quando o arquivo saiu do lugar ou não se lê."""
        parede, arquivo = self._parede_de(conta), pasta / erosao_disco.PASTA / erosao_disco.MAPA
        chave = pasta, g.criada, g.rodadas, g.medida
        if self._mapa is None or self._mapa[0] != chave:
            self._mapa = chave, self._do_disco(arquivo, lambda: resultado_areia.ler(arquivo, len(parede)))
        return parede, self._mapa[1]

    def _parede_de(self, conta: ResultadoCFD) -> Superficie:
        da_malha = conta.malha.impressao()
        if self._parede is None or self._parede[0] != da_malha:
            self._parede = da_malha, superficie.da_malha(conta.malha)
        return self._parede[1]

    def _ler_caminhos(self, pasta: Path, g: ErosaoGravada) -> Trajetorias:
        arquivo, chave = pasta / erosao_disco.PASTA / erosao_disco.TRAJETORIAS, (pasta, g.escoamento, g.impressao)
        if self._caminhos is None or self._caminhos[0] != chave:
            self._caminhos = chave, self._do_disco(arquivo, lambda: dos_caminhos.ler(arquivo))
        return self._caminhos[1]

    @staticmethod
    def _do_disco(arquivo: Path, ler: Any) -> Any:
        try:
            return disco.insistir(ler, disco.ESPERA_LEITURA)
        except (OSError, ValueError) as erro:                        # ErroFormato é um ValueError
            raise ErroExecucao("erro.cfd.arquivo_do_solver", arquivo=str(arquivo), motivo=str(erro)) from erro

    # ---- a janela da análise ------------------------------------------------------------------------------------------------------------
    def _ligar_erosao(self, janela: JanelaCFD) -> None:
        janela.erosao_fn = lambda: self._situacao_da_erosao(janela.id_analise)
        janela.erodir_fn = lambda do_zero: self.calcular_erosao(janela.id_analise, do_zero)
        janela.estudar_fn = lambda: self.estudar_malha(janela.id_analise)
        janela.relatorio_fn = lambda: self.gravar_relatorio(janela.id_analise, janela)

    def _situacao_da_erosao(self, ident: str | None) -> SituacaoErosao:
        t = self.t
        analise, trabalho = self.analise(ident), self.servico_cfd.trabalho
        calculo = self.calculo_valido(analise)
        rodando = trabalho is not None and trabalho.ident == ident and trabalho.tipo in (AREIA, ESTUDO)
        passo, andamento = (self._texto_do_passo(trabalho), self._andamento_da_erosao(trabalho)) if rodando else ("", "")
        if calculo is None or calculo.resultado.malha is None:            # os botões calculam antes com o que está na janela
            recado = self._recado_da_erosao(ident, None, rodando)
            return SituacaoErosao(t("ui.cfd.areia.sem_conta") if calculo is None else texto_motivo(calculo.resultado.sem_malha, t),
                                  recado=recado, passo=passo, andamento=andamento, rodando=rodando)
        conta = calculo.resultado
        if not rodando:                                  # a pasta pode ter mudado fora do programa
            self._esquecer_disco(analise.id)
        escoamento = self._que_vale(analise, conta)
        lida, dados = self.estado_da_erosao(analise, conta), self.dados_da_erosao(analise, conta)
        avisos = [] if dados is None else conferencia_erosao.avisos(conta, escoamento[1], dados.gravada, dados.tempo)
        sem_tempo = conta.entradas.tempo.ligado and self.tempo_que_vale(analise, conta) is None
        recado, sem_solver = self._recado_da_erosao(ident, avisos, rodando), self._sem_solver()
        if escoamento is None and not recado:
            recado = t("ui.cfd.areia.sem_escoamento")
        elif sem_tempo and not recado:
            recado = texto_motivo(ErroExecucao("erro.cfd.sem_escoamento_no_tempo"), t)
        pode = trabalho is None and escoamento is not None and not sem_tempo
        acabou = (dados is not None and dados.gravada.fim == erosao_disco.ASSENTOU
                  and dados.gravada.erro_pct == conta.entradas.areia.erro_pct)
        duplo = TradutorDuplo(t)
        return SituacaoErosao(
            situacao=t("ui.cfd.areia.calculando") if self._sendo_erodida(ident) else linhas_areia.situacao(lida, t), recado=recado, passo=passo,
            andamento=andamento, rodando=rodando, pode=pode, acabou=acabou,
            continuar=not acabou and lida.gravada is not None and lida.situacao in (estado.ATUAL, estado.OUTRA_MEDIDA),
            pontos=() if dados is None else tuple(map(tuple, linhas_areia.pontos(dados, duplo))),
            empirico=self._contra_o_empirico(dados, duplo),
            pode_estudar=pode and not sem_solver and dados is not None and dados.gravada.numeros.pico is not None,
            estudo="\n".join(p for p in (self._texto_do_estudo(dados, rodando and trabalho.tipo == ESTUDO, duplo),
                                         sem_solver if dados is not None else "") if p),
            niveis=() if dados is None else tuple(map(tuple, linhas_areia.niveis(dados, duplo))), pode_relatorio=dados is not None)

    @staticmethod
    def _contra_o_empirico(dados: DadosDaErosao | None, t: TradutorDuplo) -> str:
        if dados is None:
            return ""
        if dados.gravada.numeros.ponta is not None:
            return linhas_haste.contra_o_empirico(dados, t)
        partes = {p.parte for p in dados.gravada.numeros.partes}
        if partes & DO_CHOKE.keys():
            return linhas_choke.contra_o_empirico(dados, t)
        if partes & DA_CARCACA.keys() and (texto := linhas_carcaca.contra_o_empirico(dados, t)):
            return texto
        return t("ui.cfd.areia.empirico", valor=dados.conta.alvo.e_lm_mm_ton)

    def _recado_da_erosao(self, ident: str | None, avisos: list | None, rodando: bool) -> str:
        """O que dizer embaixo dos botões."""
        t, trabalho = self.t, self.servico_cfd.trabalho
        if rodando:
            return ""
        if trabalho is not None:
            return t("ui.cfd.gerar.ocupado", nome=tx.em(trabalho.nome, t))
        if ident in self.falhas_erosao:
            return texto_motivo(self.falhas_erosao[ident], t)
        return "\n".join(textos_avisos(avisos, t)) if avisos else ""

    def _sem_solver(self) -> str:
        """Por que não há um; vazio quando há."""
        try:
            self.instalacao_cfd()
        except ErroEntrada as erro:
            return texto_motivo(erro, self.t)
        return ""

    def _texto_do_estudo(self, dados: DadosDaErosao | None, estudando: bool, t: TradutorDuplo) -> str:
        if estudando:
            return self.t("ui.cfd.areia.estudo.fazendo")
        if dados is None:
            return ""
        if dados.gravada.estudo is None:
            return self.t("ui.cfd.areia.estudo.nenhum")
        if not dados.estudo_atual:
            return self.t("ui.cfd.areia.estudo.de_outras")
        if len(dados.gravada.estudo.niveis) < MALHAS:
            return self.t("ui.cfd.areia.estudo.parcial", n=len(dados.gravada.estudo.niveis), total=MALHAS)
        return "\n".join(linhas_areia.texto_do_estudo(dados, t))

    def _andamento_da_erosao(self, trabalho: Trabalho) -> str:
        """As partículas, ou onde está o escoamento, numa malha do estudo ou numa etapa da parede que recua."""
        t, partes = self.t, []
        if trabalho.tipo == ESTUDO and self.malha_do_estudo is not None:
            m = self.malha_do_estudo
            partes.append(t("ui.cfd.areia.estudo.malha", i=m.nivel + 1, n=MALHAS, celulas=m.conta.malha.n_celulas))
        elif trabalho.tipo == RECUO:
            partes.append(self._texto_da_etapa())
        if trabalho.passo == simular_areia.LANCAR and self.andamento_areia is not None:
            partes.append(linhas_areia.andamento(self.andamento_areia, t))
        elif trabalho.passo == simular_areia.SEMEAR and self.semeando is not None:
            partes.append(self._texto_dos_instantes())
        elif trabalho.passo == simular.RESOLVER:
            partes.append(self._texto_do_andamento())
        else:
            partes.append(self._texto_da_barra_no_tempo(trabalho))
        return "\n".join(p for p in partes if p)

    # ---- calcular ---------------------------------------------------------------------------------------------------------------------------
    def _perguntar_apagar_erosao(self, nome: str, resumo: str) -> bool:
        """O que o usuário pediu apaga uma erosão já calculada (isolada para as réguas)."""
        resposta = QMessageBox.question(
            self, self.t("ui.cfd.areia.apagar_titulo"), self.t("ui.cfd.areia.apagar_texto", nome=nome, resumo=resumo),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
        return resposta == QMessageBox.StandardButton.Yes

    def _pode_apagar_erosao(self, analise: Analise, conta: ResultadoCFD) -> bool:
        """Sem uma erosão com números no disco, sim; com uma, o usuário decide."""
        self._esquecer_disco(analise.id)
        lida = self.estado_da_erosao(analise, conta)
        if lida.gravada is None or lida.gravada.numeros is None:
            return True
        return self._perguntar_apagar_erosao(self.nome_analise(analise), linhas_areia.situacao(lida, self.t))

    def calcular_erosao(self, ident: str | None, do_zero: bool = False) -> bool:
        """A erosão de uma análise com o escoamento calculado, em segundo plano. Devolve se começou."""
        pronto = self._antes_de_calcular(ident, self.falhas_erosao)
        if pronto is None:
            return False
        analise, conta, destino = pronto
        sem_tempo = conta.entradas.tempo.ligado and self.tempo_que_vale(analise, conta) is None
        if self._que_vale(analise, conta) is None or sem_tempo:
            self.falhas_erosao[analise.id] = ErroExecucao("erro.cfd.sem_escoamento_no_tempo" if sem_tempo else "erro.cfd.sem_escoamento")
            self._atualizar_janela_cfd()
            return False
        aproveita = self.estado_da_erosao(analise, conta).situacao in (estado.ATUAL, estado.OUTRA_MEDIDA)
        if not (self._pode_apagar_erosao if do_zero or not aproveita else self._pode_apagar_recuo)(analise, conta):
            return False
        nome, n, areia = self.nome_guardado(analise), self.processos_cfd(conta), conta.entradas.areia
        self.mensagens.registrar(tx.chave("ui.log.cfd.erodindo", nome=nome, n=areia.particulas, rodadas=areia.rodadas, processos=n,
                                          pasta=str(destino)), origem=nome, id_origem=analise.id)
        self.andamento_areia = None
        pedido = simular_areia.Pedido(conta, n, do_zero)
        self._comecar(Trabalho(AREIA, analise.id, nome, self.projeto, self.caminho, destino),
                      lambda avisar, parar: simular_areia.erodir(pedido, destino, avisar, parar))
        self._mostrar_selecao()
        return True

    def estudar_malha(self, ident: str | None) -> bool:
        """O estudo de malha de uma análise com a erosão calculada, em segundo plano. Devolve se começou."""
        pronto = self._antes_de_rodar(ident, self.falhas_erosao, "ui.log.cfd.estudo_falhou")
        if pronto is None:
            return False
        analise, conta, instalacao, destino = pronto
        if self.dados_da_erosao(analise, conta) is None:
            self.falhas_erosao[analise.id] = ErroExecucao("erro.cfd.sem_erosao")
            self._atualizar_janela_cfd()
            return False
        escolhidos, nucleos, base = self._processos_escolhidos(), self.nucleos(), self.calculos[analise.depende_de[0]]

        def processos(da: ResultadoCFD) -> int:          # uma malha mais grossa divide-se em menos partes
            return min(escolhidos or nucleos, decomposicao.maximo(da.malha))

        def outra(entradas: CasoCFD) -> ResultadoCFD:
            return dominio.calcular(entradas, base.objeto, base.resultado)

        nome = self.nome_guardado(analise)
        self.mensagens.registrar(tx.chave("ui.log.cfd.estudando", nome=nome, n=MALHAS, pasta=str(destino.parent)), origem=nome,
                                 id_origem=analise.id)
        self.andamento_areia, self.andamento, self.malha_do_estudo = None, None, None
        pedido = estudar_malha.Pedido(conta, processos, outra)
        self._comecar(Trabalho(ESTUDO, analise.id, nome, self.projeto, self.caminho, destino),
                      lambda avisar, parar: estudar_malha.estudar(pedido, instalacao, destino, avisar, parar))
        self._mostrar_selecao()
        return True

    # ---- enquanto ele roda -------------------------------------------------------------------------------------------------------------------
    def _erosao_andou(self) -> None:
        """Um passo novo: as partículas contadas até aqui são as da rodada de antes, ou da malha de antes."""
        self.andamento_areia, self.semeando = None, None

    def _sem_andamento(self) -> None:
        """O que se contou até aqui era de outro caso."""
        self.andamento, self.andamento_tempo, self.andamento_areia, self.semeando = None, None, None, None

    def _erosao_avisou(self, trabalho: Trabalho, aviso: Any) -> None:
        if isinstance(aviso, Gerada):
            self._registrar_malha(trabalho, aviso)
        elif isinstance(aviso, Alongada):                # só a malha grossa do estudo: a da análise já tem o comprimento dela
            self.mensagens.registrar(tx.chave("ui.log.cfd.estudo_alongou", nome=trabalho.nome, l=aviso.l_jusante_d,
                                              refluxo=100.0 * aviso.refluxo), AVISO, trabalho.nome, trabalho.ident)
        elif isinstance(aviso, estudar_malha.Malha):
            self.malha_do_estudo = aviso
            self._sem_andamento()
            self._mostrar_trabalho()
        else:
            self._guardar_andamento(aviso)

    def _guardar_andamento(self, aviso: Any) -> None:
        if isinstance(aviso, simular.Andamento):
            self.andamento = aviso
        elif isinstance(aviso, simular_tempo.Andamento):
            self.andamento_tempo = aviso
        elif isinstance(aviso, simular_areia.Semeando):
            self.semeando = aviso
        else:
            self.andamento_areia = aviso
        if time.monotonic() - self._mostrado_em >= INTERVALO:
            self._mostrar_trabalho()
            self._mostrado_em = time.monotonic()

    def _texto_dos_instantes(self) -> str:
        return self.t("ui.cfd.tempo.semeando", k=self.semeando.prontos, n=self.semeando.total)

    def _texto_da_barra_da_erosao(self, trabalho: Trabalho) -> str:
        """Uma linha: a malha do estudo ou a etapa da parede que recua, e a rodada das partículas ou a iteração do escoamento; vazio quando o passo é outro."""
        t, partes = self.t, []
        if trabalho.tipo == ESTUDO and self.malha_do_estudo is not None:
            partes.append(t("ui.cfd.areia.barra_malha", i=self.malha_do_estudo.nivel + 1, n=MALHAS))
        elif trabalho.tipo == RECUO and self.etapa_do_recuo is not None:
            partes.append(t("ui.cfd.recuo.barra_etapa", k=self.etapa_do_recuo.numero))
        a = self.andamento_areia
        if trabalho.passo == simular_areia.LANCAR and a is not None:
            partes.append(t("ui.cfd.areia.barra", rodada=a.rodada, ultima=a.ultima, fora=a.fora, total=a.total))
        elif trabalho.passo == simular_areia.SEMEAR and self.semeando is not None:
            partes.append(self._texto_dos_instantes())
        elif trabalho.passo == simular.RESOLVER and (iteracao := self._texto_do_andamento()):
            partes.append(iteracao)
        elif no_tempo := self._texto_da_barra_no_tempo(trabalho):
            partes.append(no_tempo)
        else:
            return ""
        return ", ".join(partes)

    # ---- como ele acabou -----------------------------------------------------------------------------------------------------------------------
    def _erosao_acabou(self, trabalho: Trabalho) -> None:
        self.malha_do_estudo = None
        self._sem_andamento()
        self._esquecer_disco(trabalho.ident)
        self._mostrar_selecao()
        self._mostrar_trabalho()

    def _erosao_terminou(self, trabalho: Trabalho, fim: Erodida) -> None:
        g, analise = fim.gravada, self._analise_do_trabalho(trabalho)
        pico = g.numeros.pico
        fecho = tx.chave(linhas_areia.CHAVES_FIM[g.fim], n=g.lancadas, quando=linhas_areia.quando(g))
        nivel = INFO if g.fim == erosao_disco.ASSENTOU else AVISO
        ponta = g.numeros.ponta
        texto = (tx.chave("ui.log.cfd.erodido_sem", nome=trabalho.nome, fim=fecho) if pico is None else
                 tx.chave("ui.log.cfd.erodido_ponta", nome=trabalho.nome, fim=fecho, ponta=saidas.mm_por_ton(ponta.e_lm), erro=100.0 * ponta.erro,
                          pico=saidas.mm_por_ton(pico.e_lm)) if ponta is not None else
                 tx.chave("ui.log.cfd.erodido_choke", nome=trabalho.nome, fim=fecho, pico=saidas.mm_por_ton(pico.e_lm), erro=100.0 * pico.erro,
                          parte=tx.chave(CHAVES[pico.parte])) if pico.parte in DO_CHOKE else
                 tx.chave("ui.log.cfd.erodido_carcaca", nome=trabalho.nome, fim=fecho, pico=saidas.mm_por_ton(pico.e_lm), erro=100.0 * pico.erro,
                          s=pico.s, parte=tx.chave(CHAVES[pico.parte])) if pico.parte is not None else
                 tx.chave("ui.log.cfd.erodido", nome=trabalho.nome, fim=fecho, pico=saidas.mm_por_ton(pico.e_lm),
                          erro=100.0 * pico.erro, s=pico.s))
        self.mensagens.registrar(texto, nivel, trabalho.nome, trabalho.ident)
        calculo = self.calculo_valido(analise)
        if calculo is not None and calculo.resultado.malha is not None:
            self._esquecer_disco(analise.id)
            dados, vale = self.dados_da_erosao(analise, calculo.resultado), self._que_vale(analise, calculo.resultado)
            if dados is not None:
                self.mensagens.mostrar_avisos([aviso_guardado(a) for a in conferencia_erosao.avisos(calculo.resultado, vale[1], dados.gravada,
                                                                                                              dados.tempo)],
                                              trabalho.nome, trabalho.ident)
        self._erosao_acabou(trabalho)

    def _estudo_terminou(self, trabalho: Trabalho, estudo: EstudoMalha) -> None:
        self.mensagens.registrar(tx.chave("ui.log.cfd.estudado", nome=trabalho.nome, picos=tx.lista(
            tx.chave("ui.cfd.areia.estudo.pico", n=n.celulas, pico=saidas.mm_por_ton(n.pico)) for n in estudo.niveis)),
            origem=trabalho.nome, id_origem=trabalho.ident)
        self._erosao_acabou(trabalho)

    def _erosao_falhou(self, trabalho: Trabalho, erro: ErroEntrada) -> None:
        if self._analise_do_trabalho(trabalho) is not None:
            self.falhas_erosao[trabalho.ident] = erro
        chave = "ui.log.cfd.erosao_falhou" if trabalho.tipo == AREIA else "ui.log.cfd.estudo_falhou"
        self.mensagens.erro(tx.chave(chave, nome=trabalho.nome, motivo=motivo_guardado(erro)), trabalho.nome, trabalho.ident)
        self._erosao_acabou(trabalho)

    def _erosao_parou(self, trabalho: Trabalho) -> None:
        chave = "ui.log.cfd.erosao_parada" if trabalho.tipo == AREIA else "ui.log.cfd.estudo_parado"
        self.mensagens.registrar(tx.chave(chave, nome=trabalho.nome), origem=trabalho.nome, id_origem=trabalho.ident)
        self._erosao_acabou(trabalho)

    # ---- o relatório ------------------------------------------------------------------------------------------------------------------------------
    def _pedir_arquivo(self, sugerido: Path, pai: Any) -> Path | None:
        """Onde gravar o relatório (isolada para as réguas)."""
        caminho, _filtro = QFileDialog.getSaveFileName(pai, self.t("ui.rel.titulo_salvar"), str(sugerido), self.t("ui.rel.filtro"))
        return Path(caminho) if caminho else None

    def gravar_relatorio(self, ident: str | None, pai: Any = None) -> bool:
        """O relatório da erosão de uma análise, em PDF ou numa página HTML inteira num arquivo só. Devolve se gravou."""
        analise = self.analise(ident)
        calculo = self.calculo_valido(analise)
        dados = None if calculo is None else self.dados_da_erosao(analise, calculo.resultado)
        if dados is None:
            return False
        nome = self.nome_guardado(analise)
        pasta = self.caminho.parent if self.caminho is not None else Path.home()
        arquivo = self._pedir_arquivo(pasta / f"{pastas.so_ascii(self.nome_analise(analise)) or analise.id}.pdf", pai or self)
        if arquivo is None:
            return False
        try:
            relatorio_cfd.gravar(self._conteudo_do_relatorio(analise, dados), arquivo, self.t)
        except (OSError, ValueError, ErroEntrada) as erro:
            motivo = motivo_guardado(erro) if isinstance(erro, ErroEntrada) else str(erro)
            self.mensagens.erro(tx.chave("ui.log.cfd.relatorio_falhou", nome=nome, arquivo=str(arquivo), motivo=motivo), nome, analise.id)
            return False
        self.mensagens.registrar(tx.chave("ui.log.cfd.relatorio", nome=nome, arquivo=str(arquivo)), origem=nome, id_origem=analise.id)
        return True

    def _conteudo_do_relatorio(self, analise: Analise, dados: DadosDaErosao) -> relatorio_cfd.Conteudo:
        t, conta = TradutorDuplo(self.t), dados.conta
        _pasta, escoamento = self._que_vale(analise, conta)
        base, do_recuo = self.analise(analise.depende_de[0]), self.dados_do_recuo(analise, conta)
        return relatorio_cfd.Conteudo(
            projeto=self._nome_projeto(), analise=self.nome_analise(analise), base=self.nome_analise(base), dados=dados,
            entradas_base=self._entradas_da_cadeia(base), entradas=self._entradas_do_tipo(analise, self.t),
            avisos=textos_avisos([*conta.avisos, *conferencia_erosao.do_permanente(escoamento, dados.tempo),
                                  *conferencia_erosao.avisos(conta, escoamento, dados.gravada, dados.tempo),
                                  *([] if do_recuo is None else conferencia_recuo.avisos(do_recuo.gravado))], self.t),
            erosao=self.secoes_da_erosao(analise, conta, t), recuo=do_recuo, secoes_recuo=self.secoes_do_recuo(analise, conta, t),
            malha=self.secoes_da_malha(analise, conta, t),
            escoamento={**self.secoes_do_escoamento(analise, conta, t), **self.secoes_do_tempo(analise, conta, t),
                        **self.secoes_das_equacoes(analise, conta, t, no_relatorio=True)},
            no_tempo=self.dados_no_tempo(analise, conta), cores_mapa=self.vista_modelo.exibicao_guardada(analise.campos, MAPA_EROSAO),
            cores_caminhos=self.vista_modelo.exibicao_guardada(analise.campos, CAMINHOS),
            cores_recuo=self.vista_modelo.exibicao_guardada(analise.campos, PAREDE_GASTA))

    def _entradas_da_cadeia(self, analise: Analise) -> list[tuple[str, list[tuple[str, str]]]]:
        """(o nome, as entradas) da análise de baixo e das de que ela depende, da primeira da cadeia para ela."""
        saida = []
        for ident in analise.depende_de:
            saida += self._entradas_da_cadeia(self.analise(ident))
        return [*saida, (self.nome_analise(analise), self._linhas_entradas(analise, self.t))]

    # ---- as linhas ---------------------------------------------------------------------------------------------------------------------------------
    def linhas_da_erosao(self, analise: Analise, conta: ResultadoCFD, t: Tradutor) -> list[tuple[str, str | float]]:
        """O Properties: em que pé ela está e, quando ela vale, o pico, a parte de um choke ou da tira da carcaça em que ele está e a média na face da ponta
        de uma sonda."""
        if conta.malha is None:
            return []
        texto = (t("ui.cfd.areia.calculando") if self._sendo_erodida(analise.id)
                 else linhas_areia.situacao(self.estado_da_erosao(analise, conta), t))
        linhas: list[tuple[str, str | float]] = [(t("ui.cfd.disco.situacao_erosao"), texto)]
        dados = self.dados_da_erosao(analise, conta)
        if dados is not None and dados.gravada.numeros.pico is not None:
            pico = dados.gravada.numeros.pico
            linhas.append((f"{t('ui.cfd.areia.num.pico')} [mm/ton]", saidas.mm_por_ton(pico.e_lm)))
            if pico.parte in DO_CHOKE:
                linhas.append((t("ui.cfd.choke.lugar"), onde(conta, pico, t)))
            elif pico.parte is not None:
                linhas.append((t("ui.cfd.carcaca.onde"), nome(pico.parte, t)))
        if dados is not None and dados.gravada.numeros.ponta is not None:
            linhas.append((f"{t('ui.cfd.areia.num.ponta')} [mm/ton]", saidas.mm_por_ton(dados.gravada.numeros.ponta.e_lm)))
        return linhas

    def secoes_da_erosao(self, analise: Analise, conta: ResultadoCFD, t: Tradutor) -> dict[str, linhas_areia.Linhas]:
        """A aba Results: a erosão que está no disco."""
        if conta.malha is None:
            return {}
        dados = self.dados_da_erosao(analise, conta)
        if dados is None:
            texto = (t("ui.cfd.areia.calculando") if self._sendo_erodida(analise.id)
                     else linhas_areia.situacao(self.estado_da_erosao(analise, conta), t))
            return {t("ui.cfd.sec.erosao"): [(t("ui.cfd.disco.situacao_erosao"), texto)]}
        return linhas_areia.secoes(dados, self._que_vale(analise, conta)[1], t)
