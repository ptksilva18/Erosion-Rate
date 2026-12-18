"""A janela principal. Rodar: `python -m gui.main`.

O leiaute (docs/ARQUITETURA.md, «A janela principal»):
  menu (File · Edit · View · Tools · Help) e barra de ferramentas;
  à esquerda, o dock «Project» (a árvore dos objetos do modelo);
  no centro, as abas de trabalho — «Model» (o desenho cotado do componente do caso, gui/desenhos/),
  «Results» (a variável escolhida num combobox + a tabela dos valores) e «Charts» (sensibilidade, vida e
  F(α), gui/graficos/);
  à direita, o dock «Properties» (o formulário do objeto selecionado, numa área que rola);
  embaixo, o dock «Messages» (os avisos do último cálculo, cada um uma vez, e o registro);
  a barra de estado (o projeto, as unidades, o estado).
Os docks movem-se, empilham-se e fecham-se; a geometria grava-se ao sair e volta ao abrir. Sem
geometria gravada, a janela nasce em 85 % da área útil, centrada. O mínimo cabe na menor área útil
prevista (1366 × 728 a 125 %).

A língua (português, inglês, espanhol) escolhe-se em View → Language e grava-se nas configurações; todo texto
da tela vem de idiomas/ (D-2026-12-17-2). Os nomes internos dos docks e da barra (o saveState) são fixos,
independentes da língua — senão o leiaute gravado se perderia ao trocar de língua.
O cálculo de erosão abre em Tools → Erosion calculation…; o caso fica no projeto (dados["caso_erosao"]).
"""
from __future__ import annotations

import sys
from pathlib import Path

from PyQt6.QtCore import QByteArray, QSettings, QSize, Qt
from PyQt6.QtGui import QAction, QActionGroup, QCloseEvent, QGuiApplication, QKeySequence
from PyQt6.QtWidgets import (
    QApplication,
    QComboBox,
    QDockWidget,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from core.dnv.resultado import Resultado
from core.projeto import EXTENSAO, ErroProjeto, Projeto, carregar, salvar
from core.projeto import texto as texto_projeto
from core.versao_modelo import MODEL_VERSION
from core.dnv.choke_abertura import Abertura
from gui.desenhos.vista_modelo import VistaModelo
from gui.dialogs.choke import JanelaChoke
from gui.dialogs.erosao import JanelaErosao
from gui.dialogs.exemplo import JanelaExemplo
from gui.graficos.painel import PainelGraficos
from gui.widgets import icones
from gui.widgets.accessible_window import area_rolavel, formulario, rotulo_longo
from gui.widgets.formatacao import linhas_intermediarios, linhas_saidas, textos_avisos
from gui.widgets.mensagens import PainelMensagens
from idiomas import LINGUAS, NOMES, PADRAO, Tradutor

TITULO = "Erosion Rate"  # o nome do programa
ORGANIZACAO = "Erosion Rate"  # a chave das configurações gravadas
MINIMO_PRINCIPAL = QSize(800, 500)
FRACAO_INICIAL = 0.85
FRACAO_LATERAL = 0.18   # a largura inicial dos docks Project e Properties
FRACAO_MENSAGENS = 0.22  # a altura inicial do dock Messages — a área de trabalho é a MAIOR
CHAVE_CASO = "caso_erosao"
ID_WINDOWS = "ErosionRate.ErosionRate"  # o AppUserModelID: a barra de tarefas do Windows mostra o ícone do programa


class PainelResultados(QWidget):
    """Os resultados prontos e selecionáveis: escolhe-se a variável no combobox, a tabela mostra os valores.
    A 1.ª coluna é a posição (número) ou o nome da grandeza (texto); a 2.ª, o valor em repr (precisão total)."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._series: dict[str, list[tuple[float | str, float]]] = {}
        self.variavel = QComboBox()
        self.tabela = QTableWidget(0, 2)
        self.tabela.setHorizontalHeaderLabels(["Position", "Value"])
        self.tabela.horizontalHeader().setStretchLastSection(True)
        self.rotulo_variavel = QLabel("Variable:")
        topo = QHBoxLayout()
        topo.addWidget(self.rotulo_variavel)
        topo.addWidget(self.variavel, 1)
        coluna = QVBoxLayout(self)
        coluna.addLayout(topo)
        coluna.addWidget(self.tabela, 1)
        self.variavel.currentTextChanged.connect(self._mostrar)

    def definir(self, series: dict[str, list[tuple[float | str, float]]],
                cabecalhos: tuple[str, str] | None = None) -> None:
        self._series = dict(series)
        if cabecalhos is not None:
            self.tabela.setHorizontalHeaderLabels(list(cabecalhos))
        self.variavel.blockSignals(True)
        self.variavel.clear()
        self.variavel.addItems(list(self._series))
        self.variavel.blockSignals(False)
        self._mostrar(self.variavel.currentText())

    def _mostrar(self, nome: str) -> None:
        pontos = self._series.get(nome, [])
        self.tabela.setRowCount(len(pontos))
        for i, (x, y) in enumerate(pontos):
            self.tabela.setItem(i, 0, QTableWidgetItem(x if isinstance(x, str) else repr(x)))
            self.tabela.setItem(i, 1, QTableWidgetItem(repr(y)))


class MainWindow(QMainWindow):
    def __init__(self, configuracoes: QSettings | None = None) -> None:
        super().__init__()
        self.configuracoes = configuracoes or QSettings(ORGANIZACAO, TITULO)
        lingua = self.configuracoes.value("idioma", PADRAO)
        self.t = Tradutor(lingua if isinstance(lingua, str) else PADRAO)
        self.projeto = Projeto()
        self.caminho: Path | None = None
        self.dialogo_aberto: JanelaExemplo | JanelaErosao | JanelaChoke | None = None
        self.ultimo_resultado: Resultado | None = None
        self.caso_calculado: Caso | None = None
        self._salvo = texto_projeto(self.projeto)  # o texto da última gravação: alterado = diferente dele
        self.setMinimumSize(MINIMO_PRINCIPAL)
        self.setDockOptions(
            QMainWindow.DockOption.AnimatedDocks
            | QMainWindow.DockOption.AllowNestedDocks
            | QMainWindow.DockOption.AllowTabbedDocks
        )
        # o centro: as abas de trabalho
        self.abas_centrais = QTabWidget()
        self.abas_centrais.setDocumentMode(True)
        self.vista_modelo = VistaModelo(self.t)
        self.resultados = PainelResultados()
        self.graficos = PainelGraficos(self.t)
        # o desenho e os gráficos têm um mínimo funcional (regra H): dentro de uma rolagem, para não forçar o
        # mínimo da janela principal acima da menor tela prevista
        self.abas_centrais.addTab(area_rolavel(self.vista_modelo), "Model")
        self.abas_centrais.addTab(self.resultados, "Results")
        self.abas_centrais.addTab(area_rolavel(self.graficos), "Charts")
        self.setCentralWidget(self.abas_centrais)
        # os docks
        self.arvore = QTreeWidget()
        self.arvore.setHeaderHidden(True)  # o título do dock já diz «Project»
        self.item_raiz = QTreeWidgetItem(self.arvore, ["(empty project)"])
        self.dock_projeto = self._dock("dock_project", self.arvore, Qt.DockWidgetArea.LeftDockWidgetArea)
        propriedades = QWidget()
        self.form_propriedades = formulario()
        propriedades.setLayout(self.form_propriedades)
        self.rotulo_propriedades = rotulo_longo("")  # quebra a linha
        self.form_propriedades.addRow(self.rotulo_propriedades)
        self.dock_propriedades = self._dock(
            "dock_properties", area_rolavel(propriedades), Qt.DockWidgetArea.RightDockWidgetArea
        )
        self.mensagens = PainelMensagens()
        self.dock_mensagens = self._dock("dock_messages", self.mensagens, Qt.DockWidgetArea.BottomDockWidgetArea)
        # os menus, a barra de ferramentas e a barra de estado
        self._menus()
        self.estado_projeto = QLabel()
        self.estado_unidades = QLabel()
        self.statusBar().addPermanentWidget(self.estado_projeto)
        self.statusBar().addPermanentWidget(self.estado_unidades)
        self._traduzir()
        self._restaurar_geometria()

    # ---- montagem -------------------------------------------------------------------------------
    def _dock(self, nome_interno: str, widget: QWidget, area: Qt.DockWidgetArea) -> QDockWidget:
        dock = QDockWidget(self)
        dock.setObjectName(nome_interno)  # o saveState precisa do nome — fixo, independente da língua
        dock.setWidget(widget)
        self.addDockWidget(area, dock)
        return dock

    def _acao(self, gatilho, atalho: QKeySequence.StandardKey | None = None) -> QAction:
        acao = QAction(self)
        if atalho is not None:
            acao.setShortcut(QKeySequence(atalho))
        acao.triggered.connect(gatilho)
        return acao

    def _menus(self) -> None:
        barra = self.menuBar()
        self.menu_arquivo = barra.addMenu("")
        self.acao_novo = self._acao(self.novo_projeto, QKeySequence.StandardKey.New)
        self.acao_abrir = self._acao(self.abrir_projeto, QKeySequence.StandardKey.Open)
        self.acao_salvar = self._acao(self.salvar_projeto, QKeySequence.StandardKey.Save)
        self.acao_salvar_como = self._acao(self.salvar_projeto_como, QKeySequence.StandardKey.SaveAs)
        self.acao_sair = self._acao(self.close, QKeySequence.StandardKey.Quit)
        desenhos = icones.icones_arquivo(self)
        for chave, acao in ((icones.NOVO, self.acao_novo), (icones.ABRIR, self.acao_abrir),
                            (icones.SALVAR, self.acao_salvar), (icones.SALVAR_COMO, self.acao_salvar_como)):
            acao.setIcon(desenhos[chave])
        for acao in (self.acao_novo, self.acao_abrir, self.acao_salvar, self.acao_salvar_como):
            self.menu_arquivo.addAction(acao)
        self.menu_arquivo.addSeparator()
        self.menu_arquivo.addAction(self.acao_sair)
        self.menu_editar = barra.addMenu("")
        self.menu_exibir = barra.addMenu("")
        for dock in (self.dock_projeto, self.dock_propriedades, self.dock_mensagens):
            self.menu_exibir.addAction(dock.toggleViewAction())
        self.menu_exibir.addSeparator()
        self.menu_idioma = self.menu_exibir.addMenu("")
        self.grupo_idioma = QActionGroup(self)
        self.acoes_idioma: dict[str, QAction] = {}
        for lingua in LINGUAS:
            acao = QAction(NOMES[lingua], self, checkable=True)
            acao.setChecked(lingua == self.t.lingua)
            acao.triggered.connect(lambda _marcada, l=lingua: self.definir_idioma(l))
            self.grupo_idioma.addAction(acao)
            self.menu_idioma.addAction(acao)
            self.acoes_idioma[lingua] = acao
        self.menu_ferramentas = barra.addMenu("")
        self.acao_erosao = self._acao(self.abrir_erosao)
        self.acao_choke = self._acao(self.abrir_choke)
        self.acao_exemplo = self._acao(self.abrir_exemplo)
        self.menu_ferramentas.addAction(self.acao_erosao)
        self.menu_ferramentas.addAction(self.acao_choke)
        self.menu_ferramentas.addAction(self.acao_exemplo)
        self.menu_ajuda = barra.addMenu("")
        self.acao_sobre = self._acao(self.sobre)
        self.menu_ajuda.addAction(self.acao_sobre)
        ferramentas_barra = self.addToolBar("Main")
        ferramentas_barra.setObjectName("toolbar_main")
        for acao in (self.acao_novo, self.acao_abrir, self.acao_salvar, self.acao_salvar_como):
            ferramentas_barra.addAction(acao)

    # ---- a língua -------------------------------------------------------------------------------
    def _traduzir(self) -> None:
        """Todos os textos da janela principal na língua atual."""
        t = self.t
        textos = (
            (self.menu_arquivo, "ui.menu.arquivo"), (self.menu_editar, "ui.menu.editar"),
            (self.menu_exibir, "ui.menu.exibir"), (self.menu_ferramentas, "ui.menu.ferramentas"),
            (self.menu_ajuda, "ui.menu.ajuda"), (self.menu_idioma, "ui.menu.idioma"),
        )
        for menu, chave in textos:
            menu.setTitle(t(chave))
        for acao, chave in ((self.acao_novo, "ui.acao.novo"), (self.acao_abrir, "ui.acao.abrir"),
                            (self.acao_salvar, "ui.acao.salvar"), (self.acao_salvar_como, "ui.acao.salvar_como"),
                            (self.acao_sair, "ui.acao.sair"), (self.acao_erosao, "ui.acao.erosao"),
                            (self.acao_choke, "ui.acao.choke"),
                            (self.acao_exemplo, "ui.acao.exemplo"), (self.acao_sobre, "ui.acao.sobre")):
            acao.setText(t(chave))
        self.dock_projeto.setWindowTitle(t("ui.dock.projeto"))
        self.dock_propriedades.setWindowTitle(t("ui.dock.propriedades"))
        self.dock_mensagens.setWindowTitle(t("ui.dock.mensagens"))
        self.abas_centrais.setTabText(0, t("ui.aba.modelo"))
        self.abas_centrais.setTabText(1, t("ui.aba.resultados"))
        self.abas_centrais.setTabText(2, t("ui.aba.graficos"))
        self.vista_modelo.traduzir(t)
        self.graficos.traduzir(t)
        self.rotulo_propriedades.setText(t("ui.selecione_objeto"))
        self.resultados.rotulo_variavel.setText(t("ui.resultados.variavel"))
        self.mensagens.definir_textos(t("ui.msg.titulo_avisos"), t("ui.msg.nenhum"), t("ui.msg.avisos"),
                                      t("ui.msg.registro"))
        self._atualizar_arvore()
        self._atualizar_estado()
        if self.ultimo_resultado is not None:
            self._mostrar_resultado(self.ultimo_resultado)
        else:
            self.resultados.tabela.setHorizontalHeaderLabels([t("ui.resultados.posicao"), t("ui.resultados.valor")])
        self.statusBar().showMessage(t("ui.status.pronto"))

    def definir_idioma(self, lingua: str) -> None:
        if lingua not in LINGUAS:
            return
        self.t = Tradutor(lingua)
        self.configuracoes.setValue("idioma", lingua)
        self.acoes_idioma[lingua].setChecked(True)
        self._traduzir()
        self.mensagens.registrar(self.t("ui.log.idioma", nome=NOMES[lingua]))

    # ---- geometria ------------------------------------------------------------------------------
    def _restaurar_geometria(self) -> None:
        geometria = self.configuracoes.value("geometria")
        estado = self.configuracoes.value("estado")
        if isinstance(geometria, QByteArray) and self.restoreGeometry(geometria):
            if isinstance(estado, QByteArray):
                self.restoreState(estado)
            return
        util = (self.screen() or QGuiApplication.primaryScreen()).availableGeometry()
        tamanho = QSize(int(util.width() * FRACAO_INICIAL), int(util.height() * FRACAO_INICIAL))
        tamanho = tamanho.expandedTo(MINIMO_PRINCIPAL).boundedTo(util.size())
        self.resize(tamanho)
        self.move(util.center().x() - tamanho.width() // 2, util.center().y() - tamanho.height() // 2)
        self.resizeDocks([self.dock_projeto, self.dock_propriedades],
                         [int(tamanho.width() * FRACAO_LATERAL)] * 2, Qt.Orientation.Horizontal)
        self.resizeDocks([self.dock_mensagens], [int(tamanho.height() * FRACAO_MENSAGENS)], Qt.Orientation.Vertical)

    def closeEvent(self, evento: QCloseEvent) -> None:  # noqa: N802 (nome do Qt)
        if not self.pode_descartar():  # alterações não salvas: o usuário salvou, descartou ou desistiu de sair
            evento.ignore()
            return
        self.configuracoes.setValue("geometria", self.saveGeometry())
        self.configuracoes.setValue("estado", self.saveState())
        super().closeEvent(evento)

    # ---- o projeto ------------------------------------------------------------------------------
    def _atualizar_estado(self) -> None:
        nome = self.caminho.name if self.caminho else self.projeto.nome
        self.estado_projeto.setText(self.t("ui.status.projeto", nome=nome))
        self.estado_unidades.setText(self.t("ui.status.unidades", unidades=self.projeto.unidades))
        self._atualizar_titulo()

    # ---- as alterações não salvas -----------------------------------------------------------------
    def alterado(self) -> bool:
        """O projeto difere do que foi gravado (ou aberto, ou criado) por último. Compara-se o TEXTO que seria
        gravado: desfazer uma mudança à mão volta a «não alterado», e nenhuma mudança escapa por falta de aviso.
        Um projeto que nem se consegue escrever (ValueError, TypeError) conta como alterado."""
        try:
            return texto_projeto(self.projeto) != self._salvo
        except (TypeError, ValueError):
            return True

    def _atualizar_titulo(self) -> None:
        """«nome do projeto[*] — Erosion Rate»; o Qt troca o [*] por * quando há alteração não salva."""
        nome = self.caminho.name if self.caminho else self.projeto.nome
        self.setWindowTitle(f"{nome}[*] — {TITULO}")
        self.setWindowModified(self.alterado())

    def _marcar_salvo(self) -> None:
        self._salvo = texto_projeto(self.projeto)
        self._atualizar_titulo()

    def _perguntar_descartar(self) -> QMessageBox.StandardButton:
        """A pergunta das alterações não salvas (isolada para as réguas a responderem sem abrir o diálogo)."""
        nome = self.caminho.name if self.caminho else self.projeto.nome
        return QMessageBox.question(
            self, self.t("ui.dlg.alteracoes_titulo"), self.t("ui.dlg.alteracoes_texto", nome=nome),
            QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Save)

    def pode_descartar(self) -> bool:
        """Antes de trocar ou fechar o projeto: sem alteração, segue; com alteração, o usuário escolhe salvar
        (segue só se a gravação deu certo), descartar (segue) ou cancelar (não segue)."""
        if not self.alterado():
            return True
        resposta = self._perguntar_descartar()
        if resposta == QMessageBox.StandardButton.Save:
            return self.salvar_projeto()
        return resposta == QMessageBox.StandardButton.Discard

    def _pasta_inicial(self) -> str:
        """A pasta do projeto atual; sem ele, a última pasta usada nos diálogos de arquivo."""
        if self.caminho is not None:
            return str(self.caminho.parent)
        pasta = self.configuracoes.value("pasta_projetos", "")
        return pasta if isinstance(pasta, str) and pasta and Path(pasta).is_dir() else ""

    def _escolher_destino(self) -> Path | None:
        """O diálogo do Save As (isolado para as réguas). Um QFileDialog próprio, e não o estático, por causa do
        sufixo padrão: digitado «caso», grava «caso.json» — e a pergunta de sobrescrever é sobre ESSE nome."""
        dialogo = QFileDialog(self, self.t("ui.dlg.salvar"), self._pasta_inicial(), self.t("ui.dlg.filtro"))
        dialogo.setAcceptMode(QFileDialog.AcceptMode.AcceptSave)
        dialogo.setFileMode(QFileDialog.FileMode.AnyFile)
        dialogo.setDefaultSuffix(EXTENSAO.lstrip("."))
        dialogo.selectFile(self.caminho.name if self.caminho else self.projeto.nome + EXTENSAO)
        if not dialogo.exec():
            return None
        escolhidos = dialogo.selectedFiles()
        return Path(escolhidos[0]) if escolhidos else None

    def _escolher_origem(self) -> Path | None:
        """O diálogo do Open (isolado para as réguas)."""
        caminho, _ = QFileDialog.getOpenFileName(self, self.t("ui.dlg.abrir"), self._pasta_inicial(),
                                                 self.t("ui.dlg.filtro"))
        return Path(caminho) if caminho else None

    def _texto_erro_arquivo(self, erro: Exception) -> str:
        if isinstance(erro, ErroProjeto):
            return self.t(erro.chave, **erro.params)
        return str(erro)

    def _caso_do_projeto(self) -> Caso | None:
        bruto = self.projeto.dados.get(CHAVE_CASO)
        if not isinstance(bruto, dict):
            return None
        try:
            return Caso.de_dict(bruto)
        except (ErroEntrada, TypeError):
            return None

    def _atualizar_arvore(self) -> None:
        self._atualizar_titulo()  # toda mudança do caso passa por aqui: o * do título acompanha
        self.item_raiz.takeChildren()
        caso = self._caso_do_projeto()
        if caso is None:
            self.item_raiz.setText(0, self.t("ui.projeto_vazio"))
            return
        self.item_raiz.setText(0, self.caminho.name if self.caminho else self.projeto.nome)
        QTreeWidgetItem(self.item_raiz, [self.t("ui.caso.no_arvore",
                                                componente=self.t("componente." + caso.componente))])
        self.item_raiz.setExpanded(True)

    def novo_projeto(self) -> None:
        if not self.pode_descartar():
            return
        self.projeto, self.caminho = Projeto(), None
        self._salvo = texto_projeto(self.projeto)
        self.ultimo_resultado = None
        self.caso_calculado = None
        self.resultados.definir({})
        self._atualizar_arvore()
        self._atualizar_estado()
        self._atualizar_vistas(desenhar_graficos=False)
        self.mensagens.registrar(self.t("ui.log.novo"))

    def abrir_projeto(self) -> None:
        if not self.pode_descartar():
            return
        caminho = self._escolher_origem()
        if caminho is not None:
            self.abrir_arquivo(caminho)

    def abrir_arquivo(self, caminho: Path) -> None:
        try:
            self.projeto = carregar(caminho)
        except (OSError, ValueError) as erro:  # o erro vai ao usuário, nunca some; o projeto atual fica
            QMessageBox.critical(self, self.t("ui.dlg.abrir"), self.t("ui.dlg.erro_abrir", nome=caminho.name,
                                                                       erro=self._texto_erro_arquivo(erro)))
            return
        self.caminho = caminho
        self._salvo = texto_projeto(self.projeto)
        self.configuracoes.setValue("pasta_projetos", str(caminho.parent))
        self._avisar_caso_ilegivel()
        self.ultimo_resultado = None
        self.caso_calculado = None
        self.resultados.definir({})
        self._atualizar_arvore()
        self._atualizar_estado()
        self._atualizar_vistas(desenhar_graficos=False)
        self.mensagens.registrar(self.t("ui.log.aberto", caminho=caminho))

    def _avisar_caso_ilegivel(self) -> None:
        """Um caso de erosão no arquivo que esta versão não lê: o registro diz, e o caso fica intacto no arquivo
        (nada o apaga até o usuário confirmar um caso novo na janela de erosão)."""
        bruto = self.projeto.dados.get(CHAVE_CASO)
        if bruto is None:
            return
        try:
            if not isinstance(bruto, dict):
                raise TypeError(type(bruto).__name__)
            Caso.de_dict(bruto)
        except ErroEntrada as erro:
            self.mensagens.registrar(self.t("ui.log.caso_ilegivel", erro=self.t(erro.chave, **erro.params)))
        except TypeError as erro:
            self.mensagens.registrar(self.t("ui.log.caso_ilegivel", erro=erro))

    def salvar_projeto(self) -> bool:
        """Grava no arquivo atual (sem ele, pergunta onde). Devolve se gravou."""
        if self.caminho is None:
            return self.salvar_projeto_como()
        return self._gravar(self.caminho)

    def salvar_projeto_como(self) -> bool:
        """Pergunta onde e grava. Devolve se gravou; o arquivo atual só muda se a gravação deu certo."""
        caminho = self._escolher_destino()
        if caminho is None:
            return False
        if not self._gravar(caminho):
            return False
        self.caminho = caminho
        self._atualizar_estado()
        self._atualizar_arvore()
        return True

    def _gravar(self, caminho: Path) -> bool:
        try:
            salvar(self.projeto, caminho)
        except (OSError, TypeError, ValueError) as erro:  # o erro vai ao usuário; o arquivo anterior fica intacto
            QMessageBox.critical(self, self.t("ui.dlg.salvar"), self.t("ui.dlg.erro_salvar", nome=caminho.name,
                                                                        erro=self._texto_erro_arquivo(erro)))
            return False
        self.configuracoes.setValue("pasta_projetos", str(caminho.parent))
        self._marcar_salvo()
        self.mensagens.registrar(self.t("ui.log.salvo", caminho=caminho))
        return True

    # ---- o cálculo de erosão --------------------------------------------------------------------
    def abrir_erosao(self) -> None:
        janela = JanelaErosao(self.t, self._caso_do_projeto(), self._ao_calcular, self)
        janela.accepted.connect(lambda: self._guardar_caso(janela.ler_caso))
        self.dialogo_aberto = janela
        janela.open()  # modal sem bloquear o laço de eventos (as réguas usam o mesmo caminho)

    def _guardar_caso(self, ler) -> None:
        try:
            caso = ler()
        except ErroEntrada:
            return
        self.projeto.dados[CHAVE_CASO] = caso.para_dict()
        self._atualizar_arvore()
        if caso == self.caso_calculado:
            self.vista_modelo.mostrar(caso)  # o mesmo caso do último cálculo: os resultados e os gráficos valem
            return
        # outro caso: o resultado e os gráficos do caso anterior não valem para ele
        self.ultimo_resultado = None
        self.caso_calculado = None
        self.resultados.definir({})
        self._atualizar_vistas(desenhar_graficos=False)

    def _ao_calcular(self, resultado: Resultado | None, caso: Caso | None) -> None:
        self.ultimo_resultado = resultado
        self.caso_calculado = caso if resultado is not None else None
        if resultado is None:
            self.resultados.definir({})
            return
        self._mostrar_resultado(resultado)
        self.mensagens.mostrar_avisos(textos_avisos(resultado.avisos, self.t))
        self.mensagens.registrar(self.t("ui.log.calculado", componente=self.t("componente." + resultado.componente)))
        if caso is not None:
            self.projeto.dados[CHAVE_CASO] = caso.para_dict()
            self._atualizar_arvore()
            self._atualizar_vistas(desenhar_graficos=True)

    def _atualizar_vistas(self, desenhar_graficos: bool) -> None:
        """O desenho (aba Model) e os gráficos (aba Charts) com o caso do projeto."""
        caso = self._caso_do_projeto()
        self.vista_modelo.mostrar(caso)
        self.graficos.definir_caso(caso, desenhar_graficos and caso is not None)

    def _mostrar_resultado(self, resultado: Resultado) -> None:
        t = self.t
        self.resultados.definir(
            {t("ui.resultados.saidas"): linhas_saidas(resultado, t),
             t("ui.resultados.intermediarios"): linhas_intermediarios(resultado, t)},
            (t("ui.resultados.grandeza"), t("ui.resultados.valor")))

    # ---- as janelas -----------------------------------------------------------------------------
    def abrir_choke(self) -> None:
        """A abertura mínima de choke: uma ferramenta à parte, sem caso no projeto (as entradas não são gravadas)."""
        self.dialogo_aberto = JanelaChoke(self.t, self._ao_calcular_choke, self)
        self.dialogo_aberto.open()  # modal sem bloquear o laço de eventos (as réguas usam o mesmo caminho)

    def _ao_calcular_choke(self, resultado: Abertura | None) -> None:
        """Os avisos da abertura de choke vão ao painel Messages (o último cálculo), como os do cálculo de erosão."""
        if resultado is None:
            return
        self.mensagens.mostrar_avisos(textos_avisos(resultado.avisos, self.t))
        self.mensagens.registrar(self.t("ui.log.choke"))

    def abrir_exemplo(self) -> None:
        self.dialogo_aberto = JanelaExemplo(self)
        self.dialogo_aberto.open()  # modal sem bloquear o laço de eventos (as réguas usam o mesmo caminho)

    def sobre(self) -> None:
        QMessageBox.about(self, self.t("ui.sobre.titulo"), self.t("ui.sobre.texto", nome=TITULO,
                                                                  versao=MODEL_VERSION))


def _identidade_windows() -> None:
    """No Windows, o programa roda dentro do python.exe: sem um AppUserModelID próprio, a barra de tarefas agrupa a
    janela com o Python e mostra o ícone dele, não o do programa."""
    if sys.platform != "win32":
        return
    import ctypes

    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(ID_WINDOWS)


def main() -> int:
    _identidade_windows()  # antes de qualquer janela
    app = QApplication(sys.argv)
    app.setApplicationName(TITULO)
    app.setOrganizationName(ORGANIZACAO)
    app.setWindowIcon(icones.icone_programa())
    janela = MainWindow()
    janela.show()
    argumentos = app.arguments()[1:]  # um projeto na linha de comando (ou arrastado sobre o atalho) abre direto
    if argumentos:
        janela.abrir_arquivo(Path(argumentos[0]))
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
