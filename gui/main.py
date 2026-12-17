"""A janela principal. Rodar: `python -m gui.main`.

O leiaute (docs/ARQUITETURA.md, «A janela principal»):
  menu (File · Edit · View · Tools · Help) e barra de ferramentas;
  à esquerda, o dock «Project» (a árvore dos objetos do modelo);
  no centro, as abas de trabalho — «Model» (a vista do modelo) e «Results» (a variável escolhida
  num combobox + a tabela dos valores);
  à direita, o dock «Properties» (o formulário do objeto selecionado, numa área que rola);
  embaixo, o dock «Messages» (os avisos do último cálculo, cada um uma vez, e o registro);
  a barra de estado (o projeto, as unidades, o estado).
Os docks movem-se, empilham-se e fecham-se; a geometria grava-se ao sair e volta ao abrir. Sem
geometria gravada, a janela nasce em 85 % da área útil, centrada. O mínimo cabe na menor área útil
prevista (1366 × 728 a 125 %).
"""
from __future__ import annotations

import sys
from pathlib import Path

from PyQt6.QtCore import QByteArray, QSettings, QSize, Qt
from PyQt6.QtGui import QAction, QCloseEvent, QGuiApplication, QKeySequence
from PyQt6.QtWidgets import (
    QApplication,
    QComboBox,
    QDockWidget,
    QFileDialog,
    QGraphicsScene,
    QGraphicsView,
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

from core.projeto import Projeto, carregar, salvar
from gui.dialogs.exemplo import JanelaExemplo
from gui.widgets.accessible_window import area_rolavel, formulario, rotulo_longo
from gui.widgets.mensagens import PainelMensagens

TITULO = "Erosion Rate"  # o nome do programa
ORGANIZACAO = "Erosion Rate"  # a chave das configurações gravadas
MINIMO_PRINCIPAL = QSize(800, 500)
FRACAO_INICIAL = 0.85
FRACAO_LATERAL = 0.18   # a largura inicial dos docks Project e Properties
FRACAO_MENSAGENS = 0.22  # a altura inicial do dock Messages — a área de trabalho é a MAIOR


class PainelResultados(QWidget):
    """Os resultados prontos e selecionáveis: escolhe-se a variável no combobox, a tabela mostra os valores."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._series: dict[str, list[tuple[float, float]]] = {}
        self.variavel = QComboBox()
        self.tabela = QTableWidget(0, 2)
        self.tabela.setHorizontalHeaderLabels(["Position", "Value"])
        self.tabela.horizontalHeader().setStretchLastSection(True)
        topo = QHBoxLayout()
        topo.addWidget(QLabel("Variable:"))
        topo.addWidget(self.variavel, 1)
        coluna = QVBoxLayout(self)
        coluna.addLayout(topo)
        coluna.addWidget(self.tabela, 1)
        self.variavel.currentTextChanged.connect(self._mostrar)

    def definir(self, series: dict[str, list[tuple[float, float]]]) -> None:
        self._series = dict(series)
        self.variavel.blockSignals(True)
        self.variavel.clear()
        self.variavel.addItems(list(self._series))
        self.variavel.blockSignals(False)
        self._mostrar(self.variavel.currentText())

    def _mostrar(self, nome: str) -> None:
        pontos = self._series.get(nome, [])
        self.tabela.setRowCount(len(pontos))
        for i, (x, y) in enumerate(pontos):
            self.tabela.setItem(i, 0, QTableWidgetItem(repr(x)))
            self.tabela.setItem(i, 1, QTableWidgetItem(repr(y)))


class MainWindow(QMainWindow):
    def __init__(self, configuracoes: QSettings | None = None) -> None:
        super().__init__()
        self.configuracoes = configuracoes or QSettings(ORGANIZACAO, TITULO)
        self.projeto = Projeto()
        self.caminho: Path | None = None
        self.dialogo_aberto: JanelaExemplo | None = None
        self.setWindowTitle(TITULO)
        self.setMinimumSize(MINIMO_PRINCIPAL)
        self.setDockOptions(
            QMainWindow.DockOption.AnimatedDocks
            | QMainWindow.DockOption.AllowNestedDocks
            | QMainWindow.DockOption.AllowTabbedDocks
        )
        # o centro: as abas de trabalho
        self.abas_centrais = QTabWidget()
        self.abas_centrais.setDocumentMode(True)
        self.cena = QGraphicsScene(self)
        self.vista_modelo = QGraphicsView(self.cena)
        self.resultados = PainelResultados()
        self.abas_centrais.addTab(self.vista_modelo, "Model")
        self.abas_centrais.addTab(self.resultados, "Results")
        self.setCentralWidget(self.abas_centrais)
        # os docks
        self.arvore = QTreeWidget()
        self.arvore.setHeaderHidden(True)  # o título do dock já diz «Project»
        QTreeWidgetItem(self.arvore, ["(empty project)"])
        self.dock_projeto = self._dock("Project", self.arvore, Qt.DockWidgetArea.LeftDockWidgetArea)
        propriedades = QWidget()
        self.form_propriedades = formulario()
        propriedades.setLayout(self.form_propriedades)
        self.form_propriedades.addRow(rotulo_longo("Select an object to edit its properties."))  # quebra a linha
        self.dock_propriedades = self._dock(
            "Properties", area_rolavel(propriedades), Qt.DockWidgetArea.RightDockWidgetArea
        )
        self.mensagens = PainelMensagens()
        self.dock_mensagens = self._dock("Messages", self.mensagens, Qt.DockWidgetArea.BottomDockWidgetArea)
        # os menus, a barra de ferramentas e a barra de estado
        self._menus()
        self.estado_projeto = QLabel()
        self.estado_unidades = QLabel()
        self.statusBar().addPermanentWidget(self.estado_projeto)
        self.statusBar().addPermanentWidget(self.estado_unidades)
        self._atualizar_estado()
        self.statusBar().showMessage("Ready")
        self._restaurar_geometria()

    # ---- montagem -------------------------------------------------------------------------------
    def _dock(self, titulo: str, widget: QWidget, area: Qt.DockWidgetArea) -> QDockWidget:
        dock = QDockWidget(titulo, self)
        dock.setObjectName(f"dock_{titulo.lower()}")  # o saveState precisa do nome
        dock.setWidget(widget)
        self.addDockWidget(area, dock)
        return dock

    def _acao(self, texto: str, gatilho, atalho: QKeySequence.StandardKey | None = None) -> QAction:
        acao = QAction(texto, self)
        if atalho is not None:
            acao.setShortcut(QKeySequence(atalho))
        acao.triggered.connect(gatilho)
        return acao

    def _menus(self) -> None:
        barra = self.menuBar()
        arquivo = barra.addMenu("&File")
        self.acao_novo = self._acao("&New", self.novo_projeto, QKeySequence.StandardKey.New)
        self.acao_abrir = self._acao("&Open…", self.abrir_projeto, QKeySequence.StandardKey.Open)
        self.acao_salvar = self._acao("&Save", self.salvar_projeto, QKeySequence.StandardKey.Save)
        self.acao_salvar_como = self._acao("Save &As…", self.salvar_projeto_como, QKeySequence.StandardKey.SaveAs)
        self.acao_sair = self._acao("E&xit", self.close, QKeySequence.StandardKey.Quit)
        for acao in (self.acao_novo, self.acao_abrir, self.acao_salvar, self.acao_salvar_como):
            arquivo.addAction(acao)
        arquivo.addSeparator()
        arquivo.addAction(self.acao_sair)
        barra.addMenu("&Edit")
        exibir = barra.addMenu("&View")
        for dock in (self.dock_projeto, self.dock_propriedades, self.dock_mensagens):
            exibir.addAction(dock.toggleViewAction())
        ferramentas = barra.addMenu("&Tools")
        self.acao_exemplo = self._acao("Example dialog…", self.abrir_exemplo)
        ferramentas.addAction(self.acao_exemplo)
        ajuda = barra.addMenu("&Help")
        ajuda.addAction(self._acao("&About", self.sobre))
        ferramentas_barra = self.addToolBar("Main")
        ferramentas_barra.setObjectName("toolbar_main")
        for acao in (self.acao_novo, self.acao_abrir, self.acao_salvar):
            ferramentas_barra.addAction(acao)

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
        self.configuracoes.setValue("geometria", self.saveGeometry())
        self.configuracoes.setValue("estado", self.saveState())
        super().closeEvent(evento)

    # ---- o projeto ------------------------------------------------------------------------------
    def _atualizar_estado(self) -> None:
        nome = self.caminho.name if self.caminho else self.projeto.nome
        self.estado_projeto.setText(f"Project: {nome}")
        self.estado_unidades.setText(f"Units: {self.projeto.unidades}")

    def novo_projeto(self) -> None:
        self.projeto, self.caminho = Projeto(), None
        self._atualizar_estado()
        self.mensagens.registrar("New project.")

    def abrir_projeto(self) -> None:
        caminho, _ = QFileDialog.getOpenFileName(self, "Open project", "", "Project (*.json)")
        if caminho:
            self.abrir_arquivo(Path(caminho))

    def abrir_arquivo(self, caminho: Path) -> None:
        try:
            self.projeto = carregar(caminho)
        except (OSError, ValueError) as erro:  # o erro vai ao usuário, nunca some
            QMessageBox.critical(self, "Open project", f"Could not open {caminho.name}: {erro}")
            return
        self.caminho = caminho
        self._atualizar_estado()
        self.mensagens.registrar(f"Opened {caminho}.")

    def salvar_projeto(self) -> None:
        if self.caminho is None:
            self.salvar_projeto_como()
            return
        salvar(self.projeto, self.caminho)
        self.mensagens.registrar(f"Saved {self.caminho}.")

    def salvar_projeto_como(self) -> None:
        caminho, _ = QFileDialog.getSaveFileName(self, "Save project", "", "Project (*.json)")
        if caminho:
            self.caminho = Path(caminho)
            self.salvar_projeto()
            self._atualizar_estado()

    # ---- as janelas -----------------------------------------------------------------------------
    def abrir_exemplo(self) -> None:
        self.dialogo_aberto = JanelaExemplo(self)
        self.dialogo_aberto.open()  # modal sem bloquear o laço de eventos (as réguas usam o mesmo caminho)

    def sobre(self) -> None:
        QMessageBox.about(self, "About", TITULO)


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName(TITULO)
    app.setOrganizationName(ORGANIZACAO)
    janela = MainWindow()
    janela.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
