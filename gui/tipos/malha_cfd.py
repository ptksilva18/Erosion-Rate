"""A MALHA DO CFD na janela principal: a instalação do solver e a pasta dos casos escolhidas nesta máquina, em que pé está a malha
de cada análise no disco, e a geração dela em segundo plano (gui/servico_cfd.py), com o passo na barra de estado.

Uma classe de mistura de gui/main.py (MainWindow): usa os métodos dela (as análises, o cálculo que vale, salvar, o Messages). O
escoamento, a erosão e a parede que recua, que usam o mesmo serviço, a mesma instalação e a mesma pasta, estão em
gui/tipos/escoamento_cfd.py, erosao_cfd.py e recuo_cfd.py.
Nada aqui é de uma máquina só: a instalação e a pasta dos casos ficam nas configurações do usuário, e não no projeto. No projeto
fica só a pasta em que a malha de cada análise foi gravada (core/analises.Analise.pasta).
"""
from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction, QGuiApplication
from PyQt6.QtWidgets import QLabel, QMessageBox, QProgressDialog, QPushButton, QWidget

from core import analises as an
from core.analises import Analise
from core.cfd.caso_recuo import ETAPAS
from core.cfd.dominio import ResultadoCFD
from core.cfd.estudo_malha import MALHAS
from core.dnv.avisos import ErroEntrada
from execucao import ambiente, estado, estudar_malha, gerar_malha, pastas, prova, recuar, simular
from execucao.ambiente import Instalacao
from execucao.erros import ErroExecucao
from execucao.estado import EstadoMalha
from gui.dialogs.ambiente_cfd import JanelaAmbienteCFD
from gui.dialogs.cfd import JanelaCFD
from gui.dialogs.cfd_malha import SituacaoGeracao
from gui.servico_cfd import AREIA, ESCOAMENTO, ESTUDO, MALHA, MEDIDA, PROVA, RECUO, TEMPO, ServicoCFD, Trabalho
from gui.tipos import linhas_malha
from gui.widgets import textos as tx
from gui.widgets.formatacao import motivo_guardado, texto_motivo
from gui.widgets.mensagens import AVISO
from idiomas import Tradutor

CONF_INSTALACAO, CONF_PASTA = "cfd_instalacao", "cfd_pasta_casos"   # "" = a mais nova achada; ao lado do projeto


class MalhaCFD:
    # ---- a montagem ------------------------------------------------------------------------------------------------
    def _criar_malha_cfd(self) -> None:
        """O serviço de fundo e o lugar dele na barra de estado."""
        self.servico_cfd = ServicoCFD(self)
        self.servico_cfd.andou.connect(self._trabalho_andou)
        self.servico_cfd.terminou.connect(self._trabalho_terminou)
        self.servico_cfd.falhou.connect(self._trabalho_falhou)
        self.servico_cfd.parou.connect(self._trabalho_parou)
        self.falhas_malha: dict[str, ErroEntrada] = {}      # a última de cada análise, nesta sessão
        self.janela_ambiente: JanelaAmbienteCFD | None = None
        self._instalacoes: list[Instalacao] | None = None   # None = ainda não se procurou
        self._estados: dict[str, EstadoMalha] = {}          # o que já se leu do disco para a tela de agora
        self.texto_trabalho = QLabel()
        self.botao_parar_trabalho = QPushButton()
        self.botao_parar_trabalho.clicked.connect(self.servico_cfd.parar)
        for peca in (self.texto_trabalho, self.botao_parar_trabalho):
            self.statusBar().addPermanentWidget(peca)
            peca.hide()
        self._criar_escoamento_cfd()
        self._criar_tempo_cfd()
        self._criar_erosao_cfd()
        self._criar_recuo_cfd()
        self._criar_equacoes_cfd()
        # o trabalho → quem o recebe quando ele termina, falha e para; os da malha e da prova estão aqui mesmo
        self._fins: dict[str, tuple[Any, Any, Any]] = {
            ESCOAMENTO: (self._simulacao_terminou, self._escoamento_falhou, self._escoamento_parou),
            TEMPO: (self._tempo_terminou, self._tempo_falhou, self._tempo_parou),
            MEDIDA: (self._medida_terminou, self._escoamento_falhou, self._escoamento_parou),
            AREIA: (self._erosao_terminou, self._erosao_falhou, self._erosao_parou),
            ESTUDO: (self._estudo_terminou, self._erosao_falhou, self._erosao_parou),
            RECUO: (self._recuo_terminou, self._recuo_falhou, self._recuo_parou)}

    def _criar_acao_ambiente(self) -> None:
        self.acao_ambiente_cfd: QAction = self._acao(lambda: self.abrir_ambiente_cfd())
        self.menu_ferramentas.addAction(self.acao_ambiente_cfd)

    def _traduzir_malha_cfd(self) -> None:
        self.acao_ambiente_cfd.setText(self.t("ui.acao.ambiente_cfd"))
        self.acao_equacoes.setText(self.t("ui.acao.equacoes_cfd"))
        self.botao_parar_trabalho.setText(self.t("ui.cfd.gerar.parar"))
        self._mostrar_trabalho()

    # ---- o que esta máquina tem --------------------------------------------------------------------------------------
    def _configurado(self, chave: str) -> str:
        valor = self.configuracoes.value(chave, "")
        return valor if isinstance(valor, str) else ""

    def instalacoes_cfd(self, de_novo: bool = False) -> list[Instalacao]:
        """As instalações achadas na máquina. A procura abre as pastas usuais de cada disco, e é feita uma vez por sessão ou
        quando o usuário pede."""
        if self._instalacoes is None or de_novo:
            QGuiApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            try:
                self._instalacoes = ambiente.procurar()
            finally:
                QGuiApplication.restoreOverrideCursor()
        return self._instalacoes

    def instalacao_cfd(self) -> Instalacao:
        """A que o usuário escolheu ou, sem escolha, a mais nova achada; ErroExecucao quando não há."""
        escolhida = self._configurado(CONF_INSTALACAO)
        if escolhida:
            return ambiente.em(Path(escolhida))
        achadas = self.instalacoes_cfd()
        if not achadas:
            raise ErroExecucao("erro.cfd.sem_instalacao")
        return achadas[0]

    def abrir_ambiente_cfd(self, pai: QWidget | None = None) -> None:
        """Tools → CFD environment…, ou o botão da página Generate."""
        janela = JanelaAmbienteCFD(self.t, self._configurado(CONF_INSTALACAO), self._configurado(CONF_PASTA),
                                   self.instalacoes_cfd, self.caminho, pai if pai is not None else self)
        janela.testar_fn = self.testar_instalacao
        janela.parar_fn = self.servico_cfd.parar
        janela.accepted.connect(lambda: self._aceitar_ambiente(janela))
        self.janela_ambiente = janela
        janela.mostrar_ocupado(self.servico_cfd.trabalho is not None)
        janela.open()

    def _aceitar_ambiente(self, janela: JanelaAmbienteCFD) -> None:
        self.configuracoes.setValue(CONF_INSTALACAO, janela.instalacao_escolhida())
        self.configuracoes.setValue(CONF_PASTA, janela.pasta_escolhida())
        self._mostrar_selecao()
        self._atualizar_janela_cfd()

    def testar_instalacao(self, instalacao: Instalacao) -> None:
        """A malha pequena da prova e o escoamento nela (execucao/prova.py)."""
        nome = tx.chave("ui.cfd.amb.prova", versao=instalacao.nome)
        self._comecar(Trabalho(PROVA, nome=nome), lambda passo, parar: prova.provar(instalacao, passo, parar))

    # ---- a malha no disco ---------------------------------------------------------------------------------------------
    def _pasta_da_malha(self, analise: Analise) -> tuple[Path | None, bool]:
        """(a pasta, se o projeto a guarda): a guardada ou, sem ela, aquela em que a malha ficaria (uma malha gerada e um projeto
        fechado sem salvar: ela ainda se acha). None sem um arquivo de projeto."""
        gravada = pastas.de_gravada(analise.pasta, self.caminho)
        if gravada is not None:
            return gravada, True
        return (None if self.caminho is None else self._destino(analise)), False

    def _destino(self, analise: Analise) -> Path:
        """Onde a próxima malha da análise se grava."""
        escolhida = self._configurado(CONF_PASTA)
        casos = pastas.dos_casos(self.caminho, Path(escolhida) if escolhida else None)
        return pastas.da_analise(casos, self.nome_analise(analise), analise.id, pastas.de_gravada(analise.pasta, self.caminho))

    def estado_da_malha(self, analise: Analise, resultado: ResultadoCFD) -> EstadoMalha:
        """Lido do disco uma vez por seleção: o Properties escreve as mesmas linhas duas vezes (as casas da tela e todos os
        dígitos), e a geração pode trocar a pasta entre uma e outra."""
        if analise.id not in self._estados:
            impressao = resultado.malha.impressao() if resultado.malha is not None else ""
            self._estados[analise.id] = estado.ler(*self._pasta_da_malha(analise), impressao)
        return self._estados[analise.id]

    def _esquecer_disco(self, ident: str | None = None) -> None:
        """O que está no disco lê-se de novo: o de uma análise ou, sem `ident`, o de todas."""
        for lidos in (self._estados, self._escoamentos, self._tempos, self._erosoes, self._recuos):
            if ident is None:
                lidos.clear()
            else:
                lidos.pop(ident, None)

    def _levar_pastas(self, destino: Path) -> Callable[[], None]:
        """Save As noutra pasta: o caminho de cada malha, relativo ao arquivo do projeto, escreve-se de novo, e a malha
        continua onde está. Devolve o que desfaz a troca, para uma gravação que não deu certo."""
        antes = [(a, a.pasta) for a in self.projeto.analises]
        for analise, _pasta in antes:
            inteira = pastas.de_gravada(analise.pasta, self.caminho)
            if inteira is not None:
                analise.pasta = pastas.para_gravar(inteira, destino)

        def voltar() -> None:
            for analise, pasta in antes:
                analise.pasta = pasta

        return voltar

    # ---- a janela da análise ---------------------------------------------------------------------------------------------
    def _ligar_malha(self, janela: JanelaCFD) -> None:
        janela.situacao_fn = lambda: self._situacao_da_geracao(janela.id_analise)
        janela.gerar_fn = lambda: self.gerar_malha(janela.id_analise)
        janela.parar_fn = self.servico_cfd.parar
        janela.ambiente_fn = lambda: self.abrir_ambiente_cfd(janela)
        janela.abrir_url = self.abrir_url
        self._ligar_escoamento(janela)
        self._ligar_tempo(janela)
        self._ligar_erosao(janela)
        self._ligar_recuo(janela)

    def _atualizar_janela_cfd(self) -> None:
        if isinstance(self.dialogo_aberto, JanelaCFD):
            self.dialogo_aberto.atualizar_paginas()

    def _situacao_da_geracao(self, ident: str | None) -> SituacaoGeracao:
        t = self.t
        analise, trabalho = self.analise(ident), self.servico_cfd.trabalho
        try:
            instalacao = self.instalacao_cfd()
            solver = t("ui.cfd.amb.usada", versao=instalacao.nome, pasta=str(instalacao.raiz))
        except ErroEntrada as erro:
            instalacao, solver = None, texto_motivo(erro, t)
        calculo = self.calculo_valido(analise)
        existe, pasta, pronta = False, None, False
        if analise is None or calculo is None:
            situacao = t("ui.cfd.gerar.sem_conta")
        elif calculo.resultado.malha is None:
            situacao = texto_motivo(calculo.resultado.sem_malha, t)
        else:
            self._esquecer_disco(analise.id)        # a pasta pode ter mudado fora do programa
            lido = self.estado_da_malha(analise, calculo.resultado)
            situacao, pasta = linhas_malha.situacao(lido, t), lido.pasta
            existe, pronta = pasta is not None and pasta.is_dir(), lido.situacao == estado.ATUAL
        falha = self.falhas_malha.get(ident) if ident is not None else None
        recado, passo = "", None
        if trabalho is not None and trabalho.tipo == MALHA and trabalho.ident == ident:
            passo = trabalho.passo
        elif trabalho is not None:
            recado = t("ui.cfd.gerar.ocupado", nome=tx.em(trabalho.nome, t))
        elif falha is not None:
            recado = texto_motivo(falha, t)
        elif self.caminho is None:
            recado = t("ui.cfd.gerar.sem_projeto")
        return SituacaoGeracao(solver, situacao, "" if pasta is None else str(pasta), existe, recado, passo,
                               instalacao is not None and trabalho is None, pronta)

    # ---- gerar --------------------------------------------------------------------------------------------------------------
    def gerar_malha(self, ident: str | None) -> bool:
        """A malha de uma análise calculada, em segundo plano. Devolve se começou."""
        analise = self.analise(ident)
        calculo = self.calculo_valido(analise)
        if calculo is None or calculo.resultado.malha is None or self.servico_cfd.trabalho is not None:
            return False
        if self.caminho is None and not self.salvar_projeto_como():    # os casos ficam na pasta do projeto, ou com o nome dele
            return False
        malha, nome = calculo.resultado.malha, self.nome_guardado(analise)
        self.falhas_malha.pop(analise.id, None)
        try:
            instalacao = self.instalacao_cfd()
        except ErroEntrada as erro:
            self.falhas_malha[analise.id] = erro
            self._registrar_falha(analise.id, nome, erro)
            return False
        destino = self._destino(analise)
        if not self._pode_apagar_escoamento(analise, calculo.resultado, destino):
            return False
        if instalacao.versao != ambiente.VERSAO_PROVADA:
            self.mensagens.registrar(tx.chave("ui.log.cfd.outra_versao", versao=instalacao.nome,
                                              provada=f"v{ambiente.VERSAO_PROVADA}"), AVISO, nome, analise.id)
        self.mensagens.registrar(tx.chave("ui.log.cfd.gerando", nome=nome, n=malha.n_celulas, pasta=str(destino)), origem=nome,
                                 id_origem=analise.id)
        self._comecar(Trabalho(MALHA, analise.id, nome, self.projeto, self.caminho),
                      lambda passo, parar: gerar_malha.gerar(malha, instalacao, destino, passo, parar))
        return True

    def _comecar(self, trabalho: Trabalho, funcao: Any) -> None:
        self._largar_leituras()                          # o trabalho pode apagar os arquivos que elas leem
        self.servico_cfd.comecar(trabalho, funcao)
        self._mostrar_trabalho()

    def _registrar_falha(self, ident: str, nome: Any, erro: ErroEntrada) -> None:
        """No Messages e nas janelas abertas; o motivo que a janela da análise mostra (`falhas_malha`) é de quem chama."""
        self.mensagens.erro(tx.chave("ui.log.cfd.falhou", nome=nome, motivo=motivo_guardado(erro)), nome, ident)
        self._atualizar_janela_cfd()

    def _mostrar_trabalho(self) -> None:
        """A barra de estado e as janelas abertas, com o passo de agora."""
        trabalho = self.servico_cfd.trabalho
        if trabalho is not None:
            self.texto_trabalho.setText(self._texto_da_barra(trabalho))
        self.texto_trabalho.setVisible(trabalho is not None)
        self.botao_parar_trabalho.setVisible(trabalho is not None)
        self._atualizar_janela_cfd()
        if self.janela_ambiente is not None:
            self.janela_ambiente.mostrar_ocupado(trabalho is not None)

    def _texto_da_barra(self, trabalho: Trabalho) -> str:
        t, nome = self.t, str(tx.em(trabalho.nome, self.t))
        if trabalho.parando:
            return t("ui.cfd.sim.barra_parando", nome=nome)
        # sem iteração nenhuma ainda, ou com a rodada por começar, a barra diz o passo
        if trabalho.tipo == ESCOAMENTO and trabalho.passo == simular.RESOLVER and (andamento := self._texto_do_andamento()):
            return t("ui.cfd.sim.barra", nome=nome, andamento=andamento)
        if trabalho.tipo == TEMPO and (andamento := self._texto_da_barra_no_tempo(trabalho)):
            return t("ui.cfd.sim.barra", nome=nome, andamento=andamento)
        if trabalho.tipo in (AREIA, ESTUDO, RECUO) and (andamento := self._texto_da_barra_da_erosao(trabalho)):
            return t("ui.cfd.sim.barra", nome=nome, andamento=andamento)
        passos = linhas_malha.passos_do_trabalho(trabalho.passo)
        if passos is None:
            return nome
        return t("ui.cfd.gerar.barra", nome=nome, i=passos.index(trabalho.passo) + 1, n=len(passos),
                 passo=t("ui.cfd.passo." + trabalho.passo))

    # ---- como ele acabou ------------------------------------------------------------------------------------------------------
    def _analise_do_trabalho(self, trabalho: Trabalho) -> Analise | None:
        """A análise, se o projeto dela ainda é o aberto (o mesmo, também depois de um Save As, ou o mesmo arquivo reaberto)."""
        mesmo = trabalho.projeto is self.projeto or (trabalho.arquivo is not None and trabalho.arquivo == self.caminho)
        return self.analise(trabalho.ident) if mesmo else None

    def _trabalho_terminou(self, trabalho: Trabalho, fim: Any) -> None:
        if trabalho.tipo == PROVA:
            self._fim_da_prova(tx.chave("ui.cfd.amb.passou", versao=fim.malha.solver, n=fim.malha.qualidade.celulas,
                                        processos=fim.processos))
            return
        if trabalho.tipo in self._fins:
            self._fins[trabalho.tipo][0](trabalho, fim)
            return
        self._registrar_malha(trabalho, fim)
        analise = self._analise_do_trabalho(trabalho)
        if analise is not None:
            self._guardar_pasta(analise, trabalho, fim.pasta)
            self._mostrar_selecao()
        self._mostrar_trabalho()

    def _registrar_malha(self, trabalho: Trabalho, gerada: gerar_malha.Gerada) -> None:
        """Uma malha nova no disco: o Messages diz o tamanho e o lugar dela e, se for o caso, onde ficou guardada a anterior."""
        self.mensagens.registrar(tx.chave("ui.log.cfd.gerada", nome=trabalho.nome, n=gerada.malha.qualidade.celulas,
                                          pasta=str(gerada.pasta)), origem=trabalho.nome, id_origem=trabalho.ident)
        self._registrar_guardada(trabalho, gerada)

    def _registrar_guardada(self, trabalho: Trabalho, gerada: gerar_malha.Gerada) -> None:
        if gerada.guardada is not None:
            self.mensagens.registrar(tx.chave("ui.log.cfd.guardada", pasta=str(gerada.guardada)), AVISO, trabalho.nome,
                                     trabalho.ident)

    def _guardar_pasta(self, analise: Analise, trabalho: Trabalho, pasta: Path) -> None:
        """O projeto passa a guardar a pasta do caso da análise."""
        anterior = pastas.de_gravada(analise.pasta, self.caminho)
        if anterior is not None and anterior != pasta and anterior.is_dir():
            self.mensagens.registrar(tx.chave("ui.log.cfd.anterior", pasta=str(anterior)), AVISO, trabalho.nome, trabalho.ident)
        analise.pasta = pastas.para_gravar(pasta, self.caminho)
        self._atualizar_titulo()

    def _trabalho_falhou(self, trabalho: Trabalho, erro: ErroEntrada) -> None:
        if trabalho.tipo == PROVA:
            self._fim_da_prova(tx.chave("ui.cfd.amb.falhou", motivo=motivo_guardado(erro)), erro=True)
            return
        if trabalho.tipo in self._fins:
            self._fins[trabalho.tipo][1](trabalho, erro)
            return
        if self._analise_do_trabalho(trabalho) is not None:
            self.falhas_malha[trabalho.ident] = erro
        self._registrar_falha(trabalho.ident, trabalho.nome, erro)
        self._mostrar_trabalho()

    def _trabalho_parou(self, trabalho: Trabalho) -> None:
        if trabalho.tipo == PROVA:
            self._fim_da_prova(tx.chave("ui.cfd.amb.parou"))
            return
        if trabalho.tipo in self._fins:
            self._fins[trabalho.tipo][2](trabalho)
            return
        self.mensagens.registrar(tx.chave("ui.log.cfd.parada", nome=trabalho.nome), origem=trabalho.nome,
                                 id_origem=trabalho.ident)
        self._mostrar_trabalho()

    def _fim_da_prova(self, texto: tx.Chave, erro: bool = False) -> None:
        if erro:
            self.mensagens.erro(texto)
        else:
            self.mensagens.registrar(texto)
        self._mostrar_trabalho()
        if self.janela_ambiente is not None:
            self.janela_ambiente.mostrar_teste(texto.em(self.t))

    # ---- apagar a análise e fechar o programa --------------------------------------------------------------------------------
    def _ao_apagar_malha(self, analise: Analise, nome: tx.NomeAnalise) -> None:
        """A análise saiu do projeto: o trabalho dela para, e as pastas dela, que o programa não apaga, são ditas."""
        trabalho = self.servico_cfd.trabalho
        if trabalho is not None and trabalho.ident == analise.id:
            self.servico_cfd.parar()
        pasta, _guardada = self._pasta_da_malha(analise) if analise.tipo == an.TIPO_CFD else (None, False)
        if pasta is None:
            return
        for uma in (pasta, *(estudar_malha.pasta(pasta, nivel) for nivel in range(1, MALHAS)), *(recuar.pasta(pasta, k) for k in range(2, ETAPAS[1] + 1))):
            if uma.is_dir():
                self.mensagens.registrar(tx.chave("ui.log.cfd.pasta_fica", nome=nome, pasta=str(uma)))

    def _perguntar_parar(self) -> bool:
        """O programa vai fechar com um trabalho no meio (isolada para as réguas)."""
        resposta = QMessageBox.question(
            self, self.t("ui.cfd.fechar_titulo"), self.t("ui.cfd.fechar_texto", nome=tx.em(self.servico_cfd.trabalho.nome, self.t)),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
        return resposta == QMessageBox.StandardButton.Yes

    def _pode_fechar_cfd(self) -> bool:
        """Sem trabalho, sim; com um, o usuário decide, e o programa espera ele largar os arquivos."""
        if self.servico_cfd.trabalho is None:
            return True
        if not self._perguntar_parar():
            return False
        self.servico_cfd.parar()
        espera = QProgressDialog(self.t("ui.cfd.fechar_espera"), "", 0, 0, self)     # sem fim marcado, e
        espera.setCancelButton(None)                                                 # sem como desistir: o pedido já foi feito
        espera.setWindowTitle(self.t("ui.cfd.fechar_titulo"))
        espera.setWindowModality(Qt.WindowModality.WindowModal)
        espera.show()
        self.servico_cfd.esperar()
        espera.close()
        return True

    # ---- as linhas ----------------------------------------------------------------------------------------------------------
    def linhas_da_malha(self, analise: Analise, resultado: ResultadoCFD, t: Tradutor) -> list[tuple[str, float | str]]:
        """O Properties: quantas células e em que pé está no disco. A pasta fica na aba Results e na janela: um caminho não se
        parte em linhas e alargaria o painel."""
        if resultado.malha is None:
            return []
        lido = self.estado_da_malha(analise, resultado)
        return [(t("ui.cfd.malha.res.celulas"), str(resultado.malha.n_celulas)),
                (t("ui.cfd.disco.situacao"), linhas_malha.situacao(lido, t))]

    def secoes_da_malha(self, analise: Analise, resultado: ResultadoCFD, t: Tradutor) -> dict[str, linhas_malha.Linhas]:
        """A aba Results: a malha prevista e a que está no disco."""
        secoes = {t("ui.cfd.sec.malha"): linhas_malha.prevista(resultado, t)}
        if resultado.malha is not None:
            secoes[t("ui.cfd.sec.malha_disco")] = linhas_malha.no_disco(self.estado_da_malha(analise, resultado), t)
        return secoes
