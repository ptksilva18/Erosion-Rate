"""OS COMANDOS DAS CORES de um campo do CFD, num lugar só: o botão em cima do desenho e o menu da janela principal têm as mesmas ações.

São de duas espécies. As PREFERÊNCIAS valem para todos os campos e gravam-se nas configurações do programa: as cores suaves ou uma por célula, a paleta, o
número de cores e as linhas da malha. A FAIXA e a escala logarítmica são do desenho à vista, e guardam-se na análise (core/parametros_campos.py).
"""
from __future__ import annotations

from dataclasses import replace

from PyQt6.QtCore import QObject, QSettings, pyqtSignal
from PyQt6.QtGui import QAction, QActionGroup, QIcon
from PyQt6.QtWidgets import QMenu, QPushButton, QWidget

from core.geometria.exibicao import CONTINUA, N_CORES, PALETAS, Exibicao
from core.geometria.faixa import FaixaPedida
from gui.desenhos.cores_campo import Cores
from idiomas import Tradutor

CHAVE_SUAVE, CHAVE_PALETA, CHAVE_N, CHAVE_LINHAS = "campos/suave", "campos/paleta", "campos/cores", "campos/linhas"
AMOSTRA = 48, 12             # a de cada paleta no menu [px]
SUAVE, POR_CELULA = "suave", "por_celula"


class ComandosDeCores(QObject):
    mudou_preferencia = pyqtSignal()
    pediu_escala = pyqtSignal(bool)                   # logarítmica (True) ou linear, no desenho à vista
    pediu_faixa = pyqtSignal()
    pediu_faixa_automatica = pyqtSignal()

    def __init__(self, t: Tradutor, parent: QWidget) -> None:
        super().__init__(parent)
        comeco = Exibicao()
        self.modos = self._grupo(parent, (SUAVE, POR_CELULA), SUAVE if comeco.suave else POR_CELULA)
        self.paletas = self._grupo(parent, PALETAS, comeco.paleta)
        self.numeros = self._grupo(parent, N_CORES, comeco.n_cores)
        self.linhas = QAction(parent, checkable=True)
        self.linhas.triggered.connect(lambda _marcada: self.mudou_preferencia.emit())
        self.logaritmica = QAction(parent, checkable=True)
        self.logaritmica.triggered.connect(self.pediu_escala)
        self.faixa = QAction(parent)
        self.faixa.triggered.connect(lambda _marcada: self.pediu_faixa.emit())
        self.automatica = QAction(parent)
        self.automatica.triggered.connect(lambda _marcada: self.pediu_faixa_automatica.emit())
        self._do_desenho = (self.logaritmica, self.faixa, self.automatica)
        for nome, acao in self.paletas.items():
            acao.setIcon(QIcon(Cores(nome, CONTINUA).amostra(*AMOSTRA)))
        self._menus: list[tuple[QMenu, str]] = []
        self.botao = QPushButton()                         # como os que estão ao lado dele: a altura e a moldura são as mesmas
        self.botao.setMenu(self._preencher(QMenu(self.botao)))
        self.mostrar(None)
        self.traduzir(t)

    def _grupo(self, parent: QWidget, opcoes: tuple, escolhida: str | int) -> dict:
        grupo, acoes = QActionGroup(self), {}
        for opcao in opcoes:
            acoes[opcao] = QAction(parent, checkable=True, checked=opcao == escolhida)
            grupo.addAction(acoes[opcao])
        grupo.triggered.connect(lambda _acao: self.mudou_preferencia.emit())
        return acoes

    # ---- as preferências ----------------------------------------------------------------------------------------------
    def exibicao(self, faixa: FaixaPedida = FaixaPedida()) -> Exibicao:
        return replace(Exibicao(), suave=self.modos[SUAVE].isChecked(), paleta=_escolhida(self.paletas), n_cores=_escolhida(self.numeros),
                       linhas=self.linhas.isChecked(), faixa=faixa)

    def ler(self, configuracoes: QSettings) -> None:
        """As gravadas; um valor que não é nenhum dos conhecidos (o arquivo editado à mão) deixa a do começo."""
        for chave, acoes in ((CHAVE_PALETA, self.paletas), (CHAVE_N, {str(n): acao for n, acao in self.numeros.items()})):
            acao = acoes.get(str(configuracoes.value(chave)))
            if acao is not None:
                acao.setChecked(True)
        if str(configuracoes.value(CHAVE_SUAVE, "true")).lower() == "false":
            self.modos[POR_CELULA].setChecked(True)
        self.linhas.setChecked(str(configuracoes.value(CHAVE_LINHAS, "false")).lower() == "true")

    def gravar(self, configuracoes: QSettings) -> None:
        escolhas = self.exibicao()
        configuracoes.setValue(CHAVE_SUAVE, "true" if escolhas.suave else "false")
        configuracoes.setValue(CHAVE_PALETA, escolhas.paleta)
        configuracoes.setValue(CHAVE_N, str(escolhas.n_cores))
        configuracoes.setValue(CHAVE_LINHAS, "true" if escolhas.linhas else "false")

    # ---- o desenho à vista ----------------------------------------------------------------------------------------------
    def mostrar(self, faixa: FaixaPedida | None) -> None:
        """`faixa`: a que se pediu para ele; None: o que está à vista não tem cores de um campo, e o botão não aparece."""
        self.botao.setVisible(faixa is not None)
        for acao in self._do_desenho:
            acao.setEnabled(faixa is not None)
        pedida = faixa if faixa is not None else FaixaPedida()
        self.logaritmica.setChecked(pedida.logaritmica)
        self.automatica.setEnabled(pedida.minimo is not None or pedida.maximo is not None)

    # ---- onde aparecem --------------------------------------------------------------------------------------------------
    def menu_da_janela(self, menu_da_janela: QMenu) -> QMenu:
        menu = menu_da_janela.addMenu("")
        self._menus.append((menu, "ui.cores.menu"))
        self._preencher(menu)
        self.traduzir(self.t)
        return menu

    def _preencher(self, menu: QMenu) -> QMenu:
        menu.addActions(list(self.modos.values()))
        menu.addSeparator()
        for chave, acoes in (("ui.cores.paleta", self.paletas), ("ui.cores.numero", self.numeros)):
            filho = menu.addMenu("")
            filho.addActions(list(acoes.values()))
            self._menus.append((filho, chave))
        menu.addAction(self.linhas)
        menu.addSeparator()
        menu.addActions(list(self._do_desenho))
        return menu

    def traduzir(self, t: Tradutor) -> None:
        self.t = t
        for nome, acao in self.modos.items():
            acao.setText(t("ui.cores." + nome))
        for nome, acao in self.paletas.items():
            acao.setText(t("ui.cores.paleta." + nome))
        for n, acao in self.numeros.items():
            acao.setText(t("ui.cores.continua") if n == CONTINUA else str(n))
        self.linhas.setText(t("ui.cores.linhas"))
        self.logaritmica.setText(t("ui.cores.logaritmica"))
        self.faixa.setText(t("ui.cores.faixa"))
        self.automatica.setText(t("ui.cores.automatica"))
        for menu, chave in self._menus:
            menu.setTitle(t(chave))
        self.botao.setText(t("ui.cores.botao"))
        self.botao.setToolTip(t("ui.cores.dica"))


def _escolhida(acoes: dict) -> str | int:
    return next(opcao for opcao, acao in acoes.items() if acao.isChecked())
