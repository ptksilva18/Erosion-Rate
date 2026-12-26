"""O ESCOAMENTO DO CFD na janela principal: em que pé está o de cada análise no disco, a simulação dele em segundo plano
(execucao/simular.py) com o andamento nas abas e na barra de estado, e a medida do melhor número de processos nesta máquina.

Uma classe de mistura de gui/main.py (MainWindow), ao lado de gui/tipos/malha_cfd.py, que é a dona do serviço de fundo e da instalação
do solver. O número de processos fica nas configurações do usuário: é do computador, e não do projeto.
"""
from __future__ import annotations

import time
from dataclasses import replace
from pathlib import Path
from typing import Any

from PyQt6.QtWidgets import QMessageBox

from core.analises import Analise
from core.cfd import decomposicao, dominio, escrita_escoamento
from core.cfd import resultado_escoamento as resultado
from core.cfd.caso_disco import CONVERGIU, ESGOTOU, EscoamentoGravado
from core.cfd.dominio import ResultadoCFD
from core.cfd.monitores import Historico, Leitura
from core.cfd.resultado_escoamento import AoLongo, CamposDaMalha
from core.dnv.avisos import ErroEntrada
from execucao import ambiente, estado, medir_processos, processadores, simular
from execucao.ambiente import Instalacao
from execucao.erros import ErroExecucao
from execucao.estado import EstadoEscoamento
from execucao.gerar_malha import Gerada
from execucao.medir_processos import Medida
from execucao.simular import Alongada, Andamento, Pedido
from gui.dialogs.cfd import JanelaCFD
from gui.dialogs.cfd_escoamento import SituacaoSimulacao
from gui.graficos.escoamento_cfd import DadosDoEscoamento
from gui.servico_cfd import AREIA, ESCOAMENTO, ESTUDO, MEDIDA, RECUO, TEMPO, Trabalho
from gui.tipos import linhas_escoamento, linhas_malha
from gui.widgets import textos as tx
from gui.widgets.formatacao import aviso_guardado, motivo_guardado, texto_motivo, textos_avisos
from gui.widgets.mensagens import AVISO, INFO
from idiomas import Tradutor

CONF_PROCESSOS = "cfd_processos"      # "" = o programa escolhe
FALHOU = "ui.log.cfd.simulacao_falhou"
INTERVALO = 1.0                       # as telas acompanham a simulação de tanto em tanto tempo [s]


class EscoamentoCFD:
    def _criar_escoamento_cfd(self) -> None:
        self.falhas_escoamento: dict[str, ErroEntrada] = {}      # a última de cada análise, nesta sessão
        self.medidas: dict[str, list[Medida]] = {}               # as de cada análise, nesta sessão
        self.andamento: Andamento | None = None                  # o da simulação que está rodando
        self._simulada: tuple[ResultadoCFD, str] | None = None   # a conta que ela usa e a impressão digital dela
        self._medindo = 0                                        # o número de processos sendo medido
        self._mostrado_em = 0.0
        self._escoamentos: dict[str, EstadoEscoamento] = {}      # o que já se leu do disco para a tela de agora
        self._campos: tuple[Any, CamposDaMalha] | None = None    # os do último resultado aberto: o disco demora a dar
        self._historico: tuple[Any, Historico] | None = None     # idem
        self._nucleos: int | None = None
        self.servico_cfd.avisou.connect(self._trabalho_avisou)

    # ---- o que esta máquina tem ------------------------------------------------------------------------------------------------
    def nucleos(self) -> int:
        if self._nucleos is None:
            self._nucleos = processadores.nucleos()
        return self._nucleos

    def _processos_escolhidos(self) -> int | None:
        texto = self._configurado(CONF_PROCESSOS)
        return int(texto) if texto.isascii() and texto.isdigit() and int(texto) > 0 else None

    def _escolher_processos(self, n: int | None) -> None:
        self.configuracoes.setValue(CONF_PROCESSOS, "" if n is None else str(n))

    def processos_cfd(self, conta: ResultadoCFD) -> int:
        """O número que o usuário escolheu ou, sem escolha, um por núcleo físico, até onde a malha deixa."""
        escolhido = self._processos_escolhidos()
        return escolhido if escolhido is not None else min(self.nucleos(), decomposicao.maximo(conta.malha))

    # ---- o escoamento no disco ---------------------------------------------------------------------------------------------------
    def estado_do_escoamento(self, analise: Analise, conta: ResultadoCFD) -> EstadoEscoamento:
        """Lido do disco uma vez por seleção, como o da malha (gui/tipos/malha_cfd.estado_da_malha). `conta` tem malha."""
        if analise.id not in self._escoamentos:
            lido = estado.ler_escoamento(self.estado_da_malha(analise, conta), escrita_escoamento.impressao(conta))
            if lido.situacao == estado.ATUAL and lido.gravado.numeros is not None:
                lido = replace(lido, gravado=replace(lido.gravado, numeros=resultado.com_o_fluido_de_agora(lido.gravado.numeros, conta.fluido)))
            self._escoamentos[analise.id] = lido
        return self._escoamentos[analise.id]

    def _sendo_simulada(self, ident: str | None) -> bool:
        trabalho = self.servico_cfd.trabalho
        return trabalho is not None and trabalho.tipo == ESCOAMENTO and trabalho.ident == ident

    def _que_vale(self, analise: Analise, conta: ResultadoCFD) -> tuple[Path, EscoamentoGravado] | None:
        """A pasta e o escoamento das entradas de agora, já com os números; None quando não há um."""
        if conta.malha is None or self._sendo_simulada(analise.id):
            return None
        lido = self.estado_do_escoamento(analise, conta)
        if lido.situacao != estado.ATUAL or lido.gravado.numeros is None:
            return None
        return self.estado_da_malha(analise, conta).pasta, lido.gravado

    def chave_do_escoamento(self, analise: Analise, conta: ResultadoCFD | None) -> Any:
        """Muda quando as abas Model e Charts têm de se refazer por causa do escoamento (gui/main.py)."""
        if conta is None:
            return None
        achado = self._que_vale(analise, conta)
        return (self._sendo_simulada(analise.id), None if achado is None else (str(achado[0]), achado[1].iteracao, achado[1].criada),
                None if achado is None else (self.chave_do_tempo(analise, conta), self.chave_da_erosao(analise, conta), self.chave_do_recuo(analise, conta)))

    def _ler_campos(self, conta: ResultadoCFD, pasta: Path, gravado: EscoamentoGravado) -> CamposDaMalha:
        """ErroEntrada quando os arquivos saíram do lugar ou não se leem."""
        chave = (pasta, gravado.iteracao, gravado.criada)
        if self._campos is None or self._campos[0] != chave:
            try:
                self._campos = chave, resultado.ler(pasta, conta.malha, gravado.iteracao, conta.fluido.por_pressao)
            except (OSError, ValueError) as erro:
                raise ErroExecucao("erro.cfd.arquivo_do_solver", arquivo=str(pasta / str(gravado.iteracao)), motivo=str(erro)) from erro
        return self._campos[1]

    def _ler_historico(self, pasta: Path, gravado: EscoamentoGravado) -> Historico:
        chave = (pasta, gravado.iteracao, gravado.criada)
        if self._historico is None or self._historico[0] != chave:
            try:
                self._historico = chave, Leitura(pasta).ler().ate(gravado.iteracao)
            except (OSError, ValueError, IndexError) as erro:
                raise ErroExecucao("erro.cfd.arquivo_do_solver", arquivo=str(pasta), motivo=str(erro)) from erro
        return self._historico[1]

    def campos_do_cfd(self, analise: Analise, conta: ResultadoCFD | None) -> Any:
        """A função que dá os campos aos desenhos da aba Model; None quando não há um escoamento que valha."""
        achado = None if conta is None else self._que_vale(analise, conta)
        return None if achado is None else lambda: self._ler_campos(conta, *achado)

    def dados_do_grafico(self, analise: Analise, conta: ResultadoCFD) -> DadosDoEscoamento | None:
        """O que a aba Charts e a janela da análise desenham: a simulação que está rodando, ou o resultado no disco."""
        if conta.malha is None:
            return None
        if self._sendo_simulada(analise.id):
            simulada = conta if self._simulada is None else self._simulada[0]
            return None if self.andamento is None else self._dados(simulada, lambda h=self.andamento.historico: h, None)
        achado = self._que_vale(analise, conta)
        if achado is None:
            return None
        residuo, variacao, janela = achado[1].criterios            # os com que ele foi julgado, e não os de agora

        def ao_longo() -> AoLongo:
            return resultado.ao_longo(self._ler_campos(conta, *achado))

        dados = self._dados(conta, lambda: self._ler_historico(*achado), ao_longo)
        return replace(dados, caso=replace(dados.caso, residuo=residuo, variacao_pct=variacao, janela=janela))

    @staticmethod
    def _dados(conta: ResultadoCFD, historico: Any, ao_longo: Any) -> DadosDoEscoamento:
        return DadosDoEscoamento(conta.entradas.escoamento, conta.fluido.por_pressao, historico, ao_longo,
                                 (conta.dominio.s0_alvo, conta.dominio.s1_alvo), conta)

    # ---- a janela da análise ---------------------------------------------------------------------------------------------------------
    def _ligar_escoamento(self, janela: JanelaCFD) -> None:
        janela.simulacao_fn = lambda: self._situacao_da_simulacao(janela.id_analise)
        janela.simular_fn = lambda do_zero: self.simular_escoamento(janela.id_analise, do_zero)
        janela.medir_fn = lambda: self.medir_processos(janela.id_analise)
        janela.processos_fn = self._escolher_processos

    def _situacao_da_simulacao(self, ident: str | None) -> SituacaoSimulacao:
        t = self.t
        analise, trabalho = self.analise(ident), self.servico_cfd.trabalho
        calculo = self.calculo_valido(analise)
        escolhidos = self._processos_escolhidos()
        rodando = trabalho is not None and trabalho.ident == ident and trabalho.tipo in (ESCOAMENTO, MEDIDA)
        simulando = self._sendo_simulada(ident)
        passo, andamento = (self._texto_do_passo(trabalho), self._texto_do_andamento()) if simulando else ("", "")
        if calculo is None or calculo.resultado.malha is None:            # os botões calculam antes com o que está na janela
            recado, instalado = self._recado_da_simulacao(ident, None, rodando)
            return SituacaoSimulacao(
                t("ui.cfd.sim.sem_conta") if calculo is None else texto_motivo(calculo.resultado.sem_malha, t), recado=recado,
                passo=passo, andamento=andamento, rodando=rodando, pode=instalado and trabalho is None, processos=escolhidos or self.nucleos(),
                informados=escolhidos is not None)
        conta = calculo.resultado
        if not rodando:                                  # a pasta pode ter mudado fora do programa
            self._esquecer_disco(analise.id)
        malha = self.estado_da_malha(analise, conta)
        lido = self.estado_do_escoamento(analise, conta)
        recado, instalado = self._recado_da_simulacao(ident, lido, rodando)
        continuar, acabou = self._o_que_falta(conta, lido)
        dados = self.dados_do_grafico(analise, conta)
        versao = ((ident, len(self.andamento.historico), self.andamento.ultima) if simulando and self.andamento is not None
                  else (ident, self.chave_do_escoamento(analise, conta)))
        return SituacaoSimulacao(
            situacao=t("ui.cfd.sim.simulando") if simulando else linhas_escoamento.situacao(lido, t),
            pasta="" if malha.pasta is None else str(malha.pasta), recado=recado,
            passo=passo, andamento=andamento, rodando=rodando, pode=instalado and trabalho is None, continuar=continuar, acabou=acabou,
            dados=dados, versao=versao, processos=self.processos_cfd(conta), informados=escolhidos is not None,
            maquina=t("ui.cfd.sim.maquina", nucleos=self.nucleos(), maximo=decomposicao.maximo(conta.malha),
                      automatico=min(self.nucleos(), decomposicao.maximo(conta.malha))),
            medidas=self._texto_das_medidas(ident, rodando and trabalho.tipo == MEDIDA))

    def _recado_da_simulacao(self, ident: str | None, lido: EstadoEscoamento | None, rodando: bool) -> tuple[str, bool]:
        """(o que dizer embaixo dos botões, se há um solver); `lido` None sem uma conta que diga o que procurar no disco."""
        t, trabalho = self.t, self.servico_cfd.trabalho
        try:
            self.instalacao_cfd()
        except ErroEntrada as erro:
            return texto_motivo(erro, t), False
        if rodando:
            return "", True
        if trabalho is not None:
            return t("ui.cfd.gerar.ocupado", nome=tx.em(trabalho.nome, t)), True
        if ident in self.falhas_escoamento:
            return texto_motivo(self.falhas_escoamento[ident], t), True
        if self.caminho is None:
            return t("ui.cfd.sim.sem_projeto"), True
        if lido is not None and lido.situacao == estado.ATUAL and lido.gravado.numeros is not None:
            return "\n".join(textos_avisos(lido.gravado.avisos(), t)), True
        return "", True

    @staticmethod
    def _o_que_falta(conta: ResultadoCFD, lido: EstadoEscoamento) -> tuple[bool, bool]:
        """(há o que continuar, não há mais o que fazer) com o que está no disco."""
        if lido.situacao != estado.ATUAL:
            return False, False
        g, caso = lido.gravado, conta.entradas.escoamento
        com_refluxo = g.numeros is not None and g.numeros.refluxo > resultado.REFLUXO_MINIMO and caso.saida_tentativas > 0
        acabou = g.fim == CONVERGIU and g.criterios == caso.criterios and not com_refluxo
        return not acabou, acabou

    def _texto_do_passo(self, trabalho: Trabalho) -> str:
        if trabalho.parando:
            return self.t("ui.cfd.sim.parando")
        passos = linhas_malha.passos_do_trabalho(trabalho.passo)
        return "" if passos is None else self.t("ui.cfd.sim.passo", i=passos.index(trabalho.passo) + 1, n=len(passos),
                                                passo=self.t("ui.cfd.passo." + trabalho.passo))

    def _texto_do_andamento(self) -> str:
        a, t = self.andamento, self.t
        if a is None or not len(a.historico):
            return ""
        feita = int(a.historico.iteracao[-1])
        if a.segundos is None:
            return t("ui.cfd.sim.andamento", i=feita, n=a.ultima)
        return t("ui.cfd.sim.andamento_tempo", i=feita, n=a.ultima, segundos=a.segundos,
                 falta=linhas_escoamento.duracao((a.ultima - feita) * a.segundos, t))

    def _texto_das_medidas(self, ident: str, medindo: bool) -> str:
        t = self.t
        if medindo:
            return t("ui.cfd.sim.medindo", n=self._medindo) if self._medindo else t("ui.cfd.sim.medindo_malha")
        medidas = self.medidas.get(ident)
        if not medidas:
            return ""
        linhas = [t("ui.cfd.sim.medida", n=m.processos, segundos=m.segundos) for m in medidas]
        return "\n".join([*linhas, t("ui.cfd.sim.melhor", n=medir_processos.melhor(medidas))])

    # ---- simular ----------------------------------------------------------------------------------------------------------------------
    def _perguntar_apagar_escoamento(self, nome: str, resumo: str) -> bool:
        """O que o usuário pediu apaga um escoamento já calculado (isolada para as réguas)."""
        resposta = QMessageBox.question(
            self, self.t("ui.cfd.sim.apagar_titulo"), self.t("ui.cfd.sim.apagar_texto", nome=nome, resumo=resumo),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
        return resposta == QMessageBox.StandardButton.Yes

    def _pode_apagar_escoamento(self, analise: Analise, conta: ResultadoCFD, destino: Path) -> bool:
        """Sem um resultado em `destino`, sim; com um, o usuário decide. A erosão calculada nele sai junto: o texto da pergunta diz."""
        self._esquecer_disco(analise.id)
        lido, malha = self.estado_do_escoamento(analise, conta), self.estado_da_malha(analise, conta)
        if lido.gravado is None or lido.gravado.numeros is None or malha.pasta != destino:
            return True
        return self._perguntar_apagar_escoamento(self.nome_analise(analise), linhas_escoamento.situacao(lido, self.t))

    def _antes_de_calcular(self, ident: str | None, falhas: dict[str, ErroEntrada]) -> tuple[Analise, ResultadoCFD, Path] | None:
        """O que uma conta em segundo plano precisa: a análise calculada, o projeto salvo e a pasta do caso. None quando falta um deles. A falha
        de antes sai de `falhas`."""
        analise = self.analise(ident)
        calculo = self.calculo_valido(analise)
        if calculo is None or calculo.resultado.malha is None or self.servico_cfd.trabalho is not None:
            return None
        if self.caminho is None and not self.salvar_projeto_como():
            return None
        conta = calculo.resultado
        falhas.pop(analise.id, None)
        malha = self.estado_da_malha(analise, conta)
        # a malha que já serve fica onde está, também quando a pasta dos casos mudou depois dela
        return analise, conta, malha.pasta if malha.situacao == estado.ATUAL else self._destino(analise)

    def _antes_de_rodar(self, ident: str | None, falhas: dict[str, ErroEntrada], chave_da_falha: str
                        ) -> tuple[Analise, ResultadoCFD, Instalacao, Path] | None:
        """O mesmo, com o solver; a falta dele fica dita e guardada em `falhas`."""
        pronto = self._antes_de_calcular(ident, falhas)
        if pronto is None:
            return None
        analise, conta, destino = pronto
        try:
            return analise, conta, self.instalacao_cfd(), destino
        except ErroEntrada as erro:
            falhas[analise.id] = erro
            self._registrar_falha_da_simulacao(analise.id, self.nome_guardado(analise), erro, chave_da_falha)
            return None

    def simular_escoamento(self, ident: str | None, do_zero: bool = False) -> bool:
        """O escoamento de uma análise calculada, em segundo plano; a malha antes, se a do disco não é a das entradas de agora. Devolve se
        começou."""
        pronto = self._antes_de_rodar(ident, self.falhas_escoamento, FALHOU)
        if pronto is None:
            return False
        analise, conta, instalacao, destino = pronto
        impressao = escrita_escoamento.impressao(conta)
        lido = self.estado_do_escoamento(analise, conta)
        if do_zero or lido.situacao != estado.ATUAL:
            if not self._pode_apagar_escoamento(analise, conta, destino):
                return False
        elif not self._pode_apagar_erosao(analise, conta):          # o escoamento continua e muda: a erosão feita nele não fica
            return False
        nome, n = self.nome_guardado(analise), self.processos_cfd(conta)
        base = self.calculos[analise.depende_de[0]]

        def alongar(l_jusante_d: float) -> ResultadoCFD:
            return dominio.calcular(replace(conta.entradas, l_jusante_d=l_jusante_d), base.objeto, base.resultado)

        if instalacao.versao != ambiente.VERSAO_PROVADA:
            self.mensagens.registrar(tx.chave("ui.log.cfd.outra_versao", versao=instalacao.nome,
                                              provada=f"v{ambiente.VERSAO_PROVADA}"), AVISO, nome, analise.id)
        self.mensagens.registrar(tx.chave("ui.log.cfd.simulando", nome=nome, n=conta.malha.n_celulas, processos=n, pasta=str(destino)),
                                 origem=nome, id_origem=analise.id)
        self.andamento, self._simulada = None, (conta, impressao)
        pedido = Pedido(conta, n, do_zero, alongar)
        self._comecar(Trabalho(ESCOAMENTO, analise.id, nome, self.projeto, self.caminho, destino),
                      lambda avisar, parar: simular.simular(pedido, instalacao, destino, avisar, parar))
        self._mostrar_selecao()
        return True

    def medir_processos(self, ident: str | None) -> bool:
        """Com quantos processos o solver anda mais depressa nesta máquina com a malha desta análise. Devolve se começou."""
        pronto = self._antes_de_rodar(ident, self.falhas_escoamento, FALHOU)
        if pronto is None:
            return False
        analise, conta, instalacao, destino = pronto
        if self.estado_da_malha(analise, conta).situacao != estado.ATUAL:
            self.falhas_escoamento[analise.id] = ErroExecucao("erro.cfd.medir_sem_malha")
            self._atualizar_janela_cfd()
            return False
        quais = medir_processos.candidatos(self.nucleos(), decomposicao.maximo(conta.malha))
        self._medindo = 0
        nome = tx.chave("ui.cfd.sim.nome_medida", nome=self.nome_guardado(analise))
        self._comecar(Trabalho(MEDIDA, analise.id, nome, self.projeto, self.caminho, destino),
                      lambda avisar, parar: medir_processos.medir(conta, instalacao, destino, quais, avisar, parar))
        return True

    # ---- enquanto ele roda ------------------------------------------------------------------------------------------------------------------
    def _trabalho_andou(self, trabalho: Trabalho) -> None:
        """Um passo novo, ou a ordem de parar."""
        if trabalho.tipo in (AREIA, ESTUDO, RECUO) and not trabalho.parando:
            self._erosao_andou()
        self._mostrar_trabalho()

    def _trabalho_avisou(self, trabalho: Trabalho, aviso: Any) -> None:
        if trabalho.tipo in (AREIA, ESTUDO):
            self._erosao_avisou(trabalho, aviso)
        elif trabalho.tipo == RECUO:
            self._recuo_avisou(trabalho, aviso)
        elif trabalho.tipo == TEMPO:
            self._tempo_avisou(trabalho, aviso)
        elif trabalho.tipo == MEDIDA:
            self._medindo = aviso
            self._mostrar_trabalho()
        elif isinstance(aviso, Gerada):
            self._registrar_malha(trabalho, aviso)
        elif isinstance(aviso, Alongada):
            self._ao_alongar(trabalho, aviso)
        elif isinstance(aviso, Andamento):
            self.andamento = aviso
            if time.monotonic() - self._mostrado_em >= INTERVALO:
                self._mostrar_trabalho()
                self._andamento_no_grafico(trabalho)
                self._mostrado_em = time.monotonic()        # depois de desenhar: numa máquina lenta os avisos não se amontoam

    def _andamento_no_grafico(self, trabalho: Trabalho) -> None:
        analise = self._analise_do_trabalho(trabalho)
        if analise is None or analise.id != self.id_selecionado:
            return
        calculo = self.calculo_valido(analise)
        dados = None if calculo is None else self.dados_do_grafico(analise, calculo.resultado)
        if dados is not None:
            self.graficos.atualizar_cfd(dados)

    def _ao_alongar(self, trabalho: Trabalho, a: Alongada) -> None:
        """A saída foi alongada: a análise passa a ter esse comprimento, se ela ainda é a que está sendo simulada. Com as entradas mudadas
        enquanto o solver rodava, ela fica como o usuário a deixou."""
        self.andamento = None
        analise = self._analise_do_trabalho(trabalho)
        calculo = self.calculo_valido(analise)
        self.mensagens.registrar(tx.chave("ui.log.cfd.alongada", nome=trabalho.nome, l=a.l_jusante_d, refluxo=100.0 * a.refluxo), AVISO,
                                 trabalho.nome, trabalho.ident)
        antes, impressao = self._simulada
        if calculo is None or calculo.resultado.malha is None or escrita_escoamento.impressao(calculo.resultado) != impressao:
            self._simulada = replace(antes, entradas=replace(antes.entradas, l_jusante_d=a.l_jusante_d)), ""
            self.mensagens.registrar(tx.chave("ui.log.cfd.alongada_fora", nome=trabalho.nome, l=a.l_jusante_d), AVISO, trabalho.nome,
                                     trabalho.ident)
            return
        analise.entradas = {**analise.entradas, "l_jusante_d": a.l_jusante_d}
        self._calcular_cadeia(analise)
        nova = self.calculos[analise.id].resultado
        self._simulada = nova, escrita_escoamento.impressao(nova)
        if isinstance(self.dialogo_aberto, JanelaCFD) and self.dialogo_aberto.id_analise == analise.id:
            self.dialogo_aberto.alongou(a.l_jusante_d)
        self._atualizar_arvore()

    # ---- como ele acabou ------------------------------------------------------------------------------------------------------------------------
    def _escoamento_acabou(self, trabalho: Trabalho) -> None:
        """Com ou sem resultado: a pasta do caso fica guardada no projeto, e as telas se refazem com o que há nela."""
        self.andamento, self._simulada = None, None
        self._esquecer_disco(trabalho.ident)
        analise = self._analise_do_trabalho(trabalho)
        if analise is not None and trabalho.pasta.is_dir():
            self._guardar_pasta(analise, trabalho, trabalho.pasta)
        self._mostrar_selecao()
        self._mostrar_trabalho()

    def _simulacao_terminou(self, trabalho: Trabalho, fim: simular.Simulada) -> None:
        g = fim.escoamento
        self.mensagens.registrar(tx.chave("ui.log.cfd.simulado", nome=trabalho.nome, pasta=str(fim.pasta),
                                          fim=tx.chave(linhas_escoamento.CHAVES_FIM[g.fim], n=g.iteracao, quando=linhas_escoamento.quando(g),
                                                       solver=g.solver)), AVISO if g.fim == ESGOTOU else INFO, trabalho.nome, trabalho.ident)
        self.mensagens.mostrar_avisos([aviso_guardado(a) for a in g.avisos()], trabalho.nome, trabalho.ident)
        self._escoamento_acabou(trabalho)

    def _medida_terminou(self, trabalho: Trabalho, medidas: list[Medida]) -> None:
        """O melhor número fica escolhido."""
        melhor = medir_processos.melhor(medidas)
        self.medidas[trabalho.ident] = medidas
        self._escolher_processos(melhor)
        self.mensagens.registrar(tx.chave("ui.log.cfd.medida", n=melhor, medidas=tx.lista(
            tx.chave("ui.cfd.sim.medida", n=m.processos, segundos=m.segundos) for m in medidas)), origem=trabalho.nome,
            id_origem=trabalho.ident)
        self._mostrar_trabalho()

    def _escoamento_falhou(self, trabalho: Trabalho, erro: ErroEntrada) -> None:
        if self._analise_do_trabalho(trabalho) is not None:
            self.falhas_escoamento[trabalho.ident] = erro
        self._registrar_falha_da_simulacao(trabalho.ident, trabalho.nome, erro, FALHOU)
        if trabalho.tipo == ESCOAMENTO:
            self._escoamento_acabou(trabalho)
        self._mostrar_trabalho()

    def _escoamento_parou(self, trabalho: Trabalho) -> None:
        chave = "ui.log.cfd.simulacao_parada" if trabalho.tipo == ESCOAMENTO else "ui.log.cfd.medida_parada"
        self.mensagens.registrar(tx.chave(chave, nome=trabalho.nome), origem=trabalho.nome, id_origem=trabalho.ident)
        if trabalho.tipo == ESCOAMENTO:
            self._escoamento_acabou(trabalho)
        self._mostrar_trabalho()

    def _registrar_falha_da_simulacao(self, ident: str, nome: Any, erro: ErroEntrada, chave: str) -> None:
        self.mensagens.erro(tx.chave(chave, nome=nome, motivo=motivo_guardado(erro)), nome, ident)
        self._atualizar_janela_cfd()

    # ---- as linhas ----------------------------------------------------------------------------------------------------------------------------
    def linhas_do_escoamento(self, analise: Analise, conta: ResultadoCFD, t: Tradutor) -> list[tuple[str, str]]:
        """O Properties: em que pé ele está."""
        if conta.malha is None:
            return []
        texto = (t("ui.cfd.sim.simulando") if self._sendo_simulada(analise.id)
                 else linhas_escoamento.situacao(self.estado_do_escoamento(analise, conta), t))
        return [(t("ui.cfd.disco.situacao_escoamento"), texto)]

    def secoes_do_escoamento(self, analise: Analise, conta: ResultadoCFD, t: Tradutor) -> dict[str, linhas_escoamento.Linhas]:
        """A aba Results: o fluido que vai ser simulado e o resultado que está no disco."""
        if conta.malha is None:
            return {}
        secoes = {t("ui.cfd.sec.fluido"): linhas_escoamento.fluido(conta, t)}
        if self._sendo_simulada(analise.id):
            secoes[t("ui.cfd.sec.escoamento")] = [(t("ui.cfd.disco.situacao_escoamento"), t("ui.cfd.sim.simulando"))]
        else:
            secoes[t("ui.cfd.sec.escoamento")] = linhas_escoamento.no_disco(self.estado_do_escoamento(analise, conta), t)
        return secoes
