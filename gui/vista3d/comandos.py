"""OS COMANDOS da vista 3D, num lugar só: as vistas padrão, a anterior e a seguinte, e as três preferências (o costume do mouse, o giro por lugar e
a projeção). As mesmas ações aparecem na barra em cima da vista, no menu do botão direito e no menu da janela principal, e as preferências
gravam-se nas configurações do programa."""
from __future__ import annotations

from PyQt6.QtCore import QObject, QPoint, QSettings, QSize, Qt, pyqtSignal
from PyQt6.QtGui import QAction, QActionGroup
from PyQt6.QtWidgets import QMenu, QToolBar, QToolButton, QWidget

from core.geometria import camera3d as c3
from gui.vista3d import icones_vista as icones
from gui.vista3d.navegador import AJUSTAR, CTRL_MOVE, ESQUEMAS, INICIAL, VISTA_ANTERIOR, VISTA_SEGUINTE, Navegador
from idiomas import Tradutor

CHAVE_ESQUEMA, CHAVE_LUGAR, CHAVE_ORTOGRAFICA = "vista3d/esquema", "vista3d/giro_por_lugar", "vista3d/ortografica"
DO_MODELO = "centro_do_modelo"
LADO_ICONE = 20


class ComandosVista3D(QObject):
    mudou_preferencia = pyqtSignal()

    def __init__(self, t: Tradutor, parent: QWidget) -> None:
        super().__init__(parent)
        self.t = t
        self.navegador: Navegador | None = None
        self.acoes: dict[str, QAction] = {}
        for nome in (*c3.VISTAS, INICIAL, VISTA_ANTERIOR, VISTA_SEGUINTE, AJUSTAR, DO_MODELO):
            acao = QAction(parent)
            acao.triggered.connect(lambda _marcada, n=nome: self._fazer(n))
            self.acoes[nome] = acao
        self.grupo = QActionGroup(self)
        self.esquemas: dict[str, QAction] = {}
        for nome in ESQUEMAS:
            acao = QAction(parent, checkable=True, checked=nome == CTRL_MOVE)
            self.grupo.addAction(acao)
            self.esquemas[nome] = acao
        self.por_lugar = QAction(parent, checkable=True)
        self.ortografica = QAction(parent, checkable=True)
        for acao in (*self.esquemas.values(), self.por_lugar, self.ortografica):
            acao.triggered.connect(lambda _marcada: self._ao_preferir())
        self._menus: list[QMenu] = []
        self._botao_mouse = QToolButton()
        self.desenhar_icones()
        self.traduzir(t)

    def desenhar_icones(self) -> None:
        for nome in (*c3.VISTAS, INICIAL, VISTA_ANTERIOR, VISTA_SEGUINTE):
            self.acoes[nome].setIcon(icones.icone(nome))
        self.ortografica.setIcon(icones.icone(icones.ORTOGRAFICA))
        self._botao_mouse.setIcon(icones.icone(icones.MOUSE))

    # ---- as preferências ----------------------------------------------------------------------------------------------
    def ler(self, configuracoes: QSettings) -> None:
        """As gravadas; um valor que não é nenhum dos conhecidos (o arquivo editado à mão) deixa a do começo."""
        esquema = configuracoes.value(CHAVE_ESQUEMA)
        if esquema in self.esquemas:
            self.esquemas[esquema].setChecked(True)
        for chave, acao in ((CHAVE_LUGAR, self.por_lugar), (CHAVE_ORTOGRAFICA, self.ortografica)):
            acao.setChecked(str(configuracoes.value(chave, "false")).lower() == "true")
        self._aplicar()

    def gravar(self, configuracoes: QSettings) -> None:
        configuracoes.setValue(CHAVE_ESQUEMA, self.esquema())
        configuracoes.setValue(CHAVE_LUGAR, "true" if self.por_lugar.isChecked() else "false")
        configuracoes.setValue(CHAVE_ORTOGRAFICA, "true" if self.ortografica.isChecked() else "false")

    def esquema(self) -> str:
        return next(nome for nome, acao in self.esquemas.items() if acao.isChecked())

    def _ao_preferir(self) -> None:
        self._aplicar()
        self.mudou_preferencia.emit()

    def _aplicar(self) -> None:
        if self.navegador is not None:
            self.navegador.esquema = self.esquema()
            self.navegador.giro_por_lugar = self.por_lugar.isChecked()
            self.navegador.definir_projecao(self.ortografica.isChecked())

    # ---- a vista ------------------------------------------------------------------------------------------------------
    def ligar(self, navegador: Navegador) -> None:
        self.navegador = navegador
        navegador.mudou.connect(self.atualizar)
        navegador.pediu_menu.connect(self._abrir_menu)
        self._aplicar()
        self.atualizar()

    def _fazer(self, nome: str) -> None:
        if self.navegador is None:
            return
        if nome == DO_MODELO:
            self.navegador.centro_de_giro = None
        else:
            self.navegador.fazer(nome)
        self.atualizar()

    def atualizar(self) -> None:
        """Os que agora não têm o que fazer ficam apagados."""
        n = self.navegador
        self.acoes[VISTA_ANTERIOR].setEnabled(n is not None and n.tem_anterior())
        self.acoes[VISTA_SEGUINTE].setEnabled(n is not None and n.tem_seguinte())
        self.acoes[DO_MODELO].setEnabled(n is not None and n.centro_de_giro is not None)

    # ---- onde aparecem --------------------------------------------------------------------------------------------------
    def barra(self) -> QToolBar:
        """Os botões em cima da vista; numa janela estreita, os que não cabem passam para a seta no fim dela."""
        barra = QToolBar()
        barra.setIconSize(QSize(LADO_ICONE, LADO_ICONE))
        for nome in (INICIAL, *c3.VISTAS):
            barra.addAction(self.acoes[nome])
        barra.addSeparator()
        barra.addAction(self.acoes[VISTA_ANTERIOR])
        barra.addAction(self.acoes[VISTA_SEGUINTE])
        barra.addSeparator()
        barra.addAction(self.ortografica)
        self._botao_mouse.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self._botao_mouse.setMenu(self._novo_menu(barra, com_projecao=False))
        barra.addWidget(self._botao_mouse)
        return barra

    def menu_das_preferencias(self, menu_da_janela: QMenu) -> QMenu:
        menu = self._novo_menu(menu_da_janela, com_projecao=True)
        menu_da_janela.addMenu(menu)
        self._menus.append(menu)
        self.traduzir(self.t)
        return menu

    def _novo_menu(self, parent: QWidget, com_projecao: bool) -> QMenu:
        menu = QMenu(parent)
        menu.addActions(list(self.esquemas.values()))
        menu.addSeparator()
        menu.addAction(self.por_lugar)
        if com_projecao:
            menu.addAction(self.ortografica)
        return menu

    def _abrir_menu(self, onde: QPoint) -> None:
        self.atualizar()
        menu = QMenu(self.navegador.alvo)
        menu.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        menu.addActions([self.acoes[nome] for nome in (AJUSTAR, INICIAL, *c3.VISTAS)])
        menu.addSeparator()
        menu.addActions([self.acoes[nome] for nome in (VISTA_ANTERIOR, VISTA_SEGUINTE, DO_MODELO)])
        menu.addSeparator()
        menu.addActions([*self.esquemas.values(), self.por_lugar, self.ortografica])
        menu.popup(onde)

    def traduzir(self, t: Tradutor) -> None:
        self.t = t
        for nome, acao in self.acoes.items():
            acao.setText(t("ui.v3d." + nome))
            acao.setToolTip(t("ui.v3d.dica." + nome))
        for nome, acao in self.esquemas.items():
            acao.setText(t("ui.v3d.esquema." + nome))
        self.por_lugar.setText(t("ui.v3d.giro_por_lugar"))
        self.por_lugar.setToolTip(t("ui.v3d.dica.giro_por_lugar"))
        self.ortografica.setText(t("ui.v3d.ortografica"))
        self.ortografica.setToolTip(t("ui.v3d.dica.ortografica"))
        self._botao_mouse.setToolTip(t("ui.v3d.dica.mouse"))
        for menu in self._menus:
            menu.setTitle(t("ui.v3d.menu"))
