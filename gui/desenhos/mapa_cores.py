"""O MAPA DE CORES de um campo do CFD na cena 2D (core/geometria/primitivas.py: `Mapa`), pelas duas maneiras de o mostrar:

  - uma cor por célula: um contorno por quadrilátero;
  - cores suaves: em cada triângulo de core/geometria/suave.py o valor é linear, e a região de cada cor é a que fica entre dois valores seguidos da faixa.
    Quem traça essas regiões é o tricontourf do matplotlib, a partir dos mesmos triângulos: são linhas exatas do campo desenhado, que no SVG e no PDF ficam
    nítidas em qualquer aumento.

Nos dois um item da cena por cor, que se repinta sem refazer o resto do desenho.
"""
from __future__ import annotations

from typing import Any

import numpy as np
from matplotlib.figure import Figure
from matplotlib.path import Path as Contorno
from matplotlib.tri import Triangulation
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QBrush, QColor, QPainter, QPainterPath, QPaintEngine, QPen
from PyQt6.QtWidgets import QGraphicsPathItem, QGraphicsScene
from pyqtgraph.functions import arrayToQPath

from core.geometria import suave
from core.geometria.exibicao import Exibicao
from core.geometria.primitivas import Mapa
from gui.desenhos import cores_campo

MM_POR_M = 1000.0
ATRAS = -1.0                 # o mapa de cores fica atrás do contorno, também quando se repinta
LARGURA_EMENDA = 0.4         # px: o traço que fecha as emendas entre as cores no SVG e no PDF
COR_LINHAS, OPACIDADE_LINHAS = "#1f2933", 0.35


class CorDoMapa(QGraphicsPathItem):
    """As regiões de uma cor. Na tela e no PNG elas se pintam sem suavizar as bordas: cada pixel é de uma só, e a emenda de duas não deixa ver o fundo. No
    SVG e no PDF quem suaviza é o programa que os abre, e um traço fino da mesma cor fecha a emenda."""

    def paint(self, pintor: QPainter, opcao: Any, widget: Any = None) -> None:
        motor = pintor.paintEngine()
        if motor is not None and motor.type() == QPaintEngine.Type.Raster:
            pintor.setRenderHint(QPainter.RenderHint.Antialiasing, False)
            pintor.fillPath(self.path(), self.brush())
            return
        pen = QPen(self.brush().color(), LARGURA_EMENDA)
        pen.setCosmetic(True)
        pintor.setPen(pen)
        pintor.setBrush(self.brush())
        pintor.drawPath(self.path())


class LinhasDoMapa(QGraphicsPathItem):
    """As da malha, por cima das cores."""


def pintar(cena: QGraphicsScene, mapa: Mapa, exibicao: Exibicao) -> None:
    cores = cores_campo.de(exibicao)
    for nivel, caminho in _por_celula(mapa, cores) if mapa.suave is None else _suaves(mapa, cores):
        item = CorDoMapa(caminho)
        item.setPen(QPen(Qt.PenStyle.NoPen))
        item.setBrush(QBrush(cores.cor(nivel)))
        item.setZValue(ATRAS)
        cena.addItem(item)
    if mapa.linhas:
        cena.addItem(_linhas(mapa))


def repintar(cena: QGraphicsScene, mapa: Mapa, exibicao: Exibicao) -> None:
    """As cores de `mapa` no lugar das que lá estão; o resto da cena não muda."""
    for item in cena.items():
        if isinstance(item, (CorDoMapa, LinhasDoMapa)):
            cena.removeItem(item)
    pintar(cena, mapa, exibicao)


def _por_celula(mapa: Mapa, cores: cores_campo.Cores) -> list[tuple[int, QPainterPath]]:
    fechados = np.concatenate([mapa.quadrilateros, mapa.quadrilateros[:, :1]], axis=1)
    niveis = cores.niveis(mapa.valores, mapa.faixa)
    return [(nivel, _caminho(fechados[niveis == nivel])) for nivel in np.unique(niveis).tolist()]


def _caminho(linhas: np.ndarray) -> QPainterPath:
    """`linhas`: (n, pontos, 2) [m], cada uma por si."""
    segue = np.ones(linhas.shape[:2], dtype=np.int32)
    segue[:, -1] = 0
    return arrayToQPath(MM_POR_M * linhas[..., 0].ravel(), -MM_POR_M * linhas[..., 1].ravel(), segue.ravel())


def _suaves(mapa: Mapa, cores: cores_campo.Cores) -> list[tuple[int, QPainterPath]]:
    campo, faixa = mapa.suave, mapa.faixa
    menor, maior = mapa.extremos()
    if faixa.vazia or maior <= faixa.minimo or menor >= faixa.maximo or maior <= menor:           # tudo da mesma cor
        return [(int(nivel), _caminho(np.concatenate([mapa.quadrilateros, mapa.quadrilateros[:, :1]], axis=1)))
                for nivel in cores.niveis(np.array([(menor + maior) / 2.0]), faixa)]
    limites = np.array([faixa.valor(i / cores.n) for i in range(cores.n + 1)])
    # o que passa das pontas leva a cor delas, e o valor igual a um limite não pode ficar de fora por ser a borda da região
    limites[0], limites[-1] = min(menor, limites[0]) - (maior - menor), max(maior, limites[-1]) + (maior - menor)
    xy = MM_POR_M * campo.pontos * (1.0, -1.0)
    regioes = Figure().add_subplot().tricontourf(Triangulation(xy[:, 0], xy[:, 1], campo.lados), campo.valores, levels=limites).get_paths()
    return [(nivel, _da_regiao(regiao)) for nivel, regiao in enumerate(regioes) if len(regiao.vertices)]


def _da_regiao(regiao: Contorno) -> QPainterPath:
    segue = np.ones(len(regiao.vertices), dtype=np.int32)
    segue[:-1][regiao.codes[1:] == Contorno.MOVETO] = 0
    segue[-1] = 0
    return arrayToQPath(regiao.vertices[:, 0], regiao.vertices[:, 1], segue)


def _linhas(mapa: Mapa) -> LinhasDoMapa:
    """Cada lado uma vez, também o que é de duas células."""
    nos = suave.nos(mapa.quadrilateros)
    lados = np.stack([nos.numeros, np.roll(nos.numeros, -1, axis=1)], axis=2).reshape(-1, 2)
    lados = np.unique(np.sort(lados[lados[:, 0] != lados[:, 1]], axis=1), axis=0)
    item = LinhasDoMapa(_caminho(nos.pontos[lados]))
    cor = QColor(COR_LINHAS)
    cor.setAlphaF(OPACIDADE_LINHAS)
    pen = QPen(cor, 1.0)
    pen.setCosmetic(True)
    item.setPen(pen)
    item.setZValue(ATRAS / 2.0)
    return item
