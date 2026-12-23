"""A tela de um gráfico: a figura do matplotlib no Qt (FigureCanvasQTAgg) e a barra de navegação com os textos
de idiomas/ (início, voltar, avançar, mover, zoom, exportar). As ferramentas da barra original que abrem janelas
com texto próprio do matplotlib (ajuste dos subgráficos, edição de parâmetros) ficam de fora: todo texto da tela
mora em idiomas/ (D-2026-12-17-4). A exportação grava PNG, SVG ou PDF pela extensão escolhida.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg, NavigationToolbar2QT
from matplotlib.figure import Figure
from PyQt6.QtWidgets import QFileDialog, QVBoxLayout, QWidget

from idiomas import Tradutor

ESTILO = {"font.size": 9.0, "axes.titlesize": 9.0, "axes.labelsize": 9.0, "legend.fontsize": 8.5,
          "xtick.labelsize": 8.5, "ytick.labelsize": 8.5}   # o texto da figura no tamanho do texto da tela
MINIMO_ALTURA = 220   # o mínimo FUNCIONAL do gráfico (regra H): abaixo disso a figura não desenha os eixos
MINIMO_LARGURA = 260
DPI_TELA = 100        # o padrão do matplotlib, dito aqui: quem já o usa pode ter outro no arquivo de configuração dele
DPI_EXPORTACAO = 200
EXTENSOES = (".png", ".svg", ".pdf")
# a ferramenta da barra → a chave do texto da dica
DICAS = {"home": "ui.graf.dica.inicio", "back": "ui.graf.dica.voltar", "forward": "ui.graf.dica.avancar",
         "pan": "ui.graf.dica.mover", "zoom": "ui.graf.dica.zoom", "save_figure": "ui.graf.dica.exportar"}


class BarraGrafico(NavigationToolbar2QT):
    toolitems = [item for item in NavigationToolbar2QT.toolitems
                 if item[0] is None or item[3] in DICAS]

    def __init__(self, canvas: FigureCanvasQTAgg, parent: QWidget, t: Tradutor) -> None:
        self.t = t
        super().__init__(canvas, parent, coordinates=True)
        self.traduzir(t)

    def traduzir(self, t: Tradutor) -> None:
        self.t = t
        for nome, acao in self._actions.items():
            if nome in DICAS:
                acao.setToolTip(t(DICAS[nome]))
                acao.setText(t(DICAS[nome]))

    def save_figure(self, *args) -> None:  # noqa: D102 (a ferramenta «Save» do matplotlib, com o nosso diálogo)
        caminho, _ = QFileDialog.getSaveFileName(self.canvas.parent(), self.t("ui.graf.exportar_titulo"), "",
                                                 self.t("ui.exportar.filtro"))
        if caminho:
            exportar(self.canvas.figure, Path(caminho))


def exportar(figura: Figure, caminho: Path) -> None:
    """Grava a figura pela extensão (.png, .svg, .pdf); outra extensão é recusada com ValueError."""
    sufixo = caminho.suffix.lower()
    if sufixo not in EXTENSOES:
        raise ValueError(sufixo)
    figura.savefig(caminho, format=sufixo[1:], dpi=DPI_EXPORTACAO, bbox_inches="tight")


class TelaGrafico(QWidget):
    def __init__(self, t: Tradutor, parent: QWidget | None = None, com_barra: bool = True) -> None:
        super().__init__(parent)
        self.figura = Figure(layout="constrained", dpi=DPI_TELA)
        self.canvas = FigureCanvasQTAgg(self.figura)
        self.canvas.setMinimumSize(MINIMO_LARGURA, MINIMO_ALTURA)
        self.barra = BarraGrafico(self.canvas, self, t) if com_barra else None
        coluna = QVBoxLayout(self)
        coluna.setContentsMargins(0, 0, 0, 0)
        if self.barra is not None:
            coluna.addWidget(self.barra)
        coluna.addWidget(self.canvas, 1)

    def eixos_novos(self, n: int = 1):
        """Uma figura vazia: um eixo ou, com `n` maior, tantos um embaixo do outro, com o mesmo eixo horizontal."""
        self.figura.clear()
        with matplotlib.rc_context(ESTILO):
            return self.figura.add_subplot() if n == 1 else self.figura.subplots(n, 1, sharex=True)

    def mexendo(self) -> bool:
        """O usuário está com o zoom ou o mover ligado: um gráfico que se refaz sozinho espera."""
        return self.barra is not None and bool(self.barra.mode)

    def redesenhar(self) -> None:
        self.canvas.draw_idle()
