"""AS CORES de um campo do CFD, as mesmas nos desenhos 2D, na vista 3D e na faixa de cores das duas. As paletas:

    azul_vermelho           azul, ciano, verde, amarelo e vermelho, em partes iguais: a de costume nos programas de CFD
    viridis                 a do matplotlib, que clareia sempre: lê-se em preto e branco e por quem não distingue o vermelho do verde
    azul_branco_vermelho    a «coolwarm» do matplotlib, clara no meio: para o que tem dois lados
    cinza                   do preto ao branco, para imprimir

Uma paleta de n cores tem as duas pontas e as outras a espaços iguais entre elas.
"""
from __future__ import annotations

from functools import cache

import matplotlib
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from PyQt6.QtCore import QLineF, QPointF, QRectF
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPixmap

from core.geometria.exibicao import AZUL_BRANCO_VERMELHO, AZUL_VERMELHO, CINZA, CONTINUA, VIRIDIS, Exibicao
from core.geometria.faixa import Faixa

PARADAS_FAIXA = 33           # as cores do degradê de uma faixa contínua
_MAPAS = {AZUL_VERMELHO: LinearSegmentedColormap.from_list(AZUL_VERMELHO, ["#0000ff", "#00ffff", "#00ff00", "#ffff00", "#ff0000"], N=CONTINUA),
          VIRIDIS: matplotlib.colormaps["viridis"], AZUL_BRANCO_VERMELHO: matplotlib.colormaps["coolwarm"], CINZA: matplotlib.colormaps["gray"]}


class Cores:
    """As n cores de uma paleta e a de cada valor numa faixa (core/geometria/faixa.py)."""

    def __init__(self, paleta: str, n: int) -> None:
        self.n = n
        self.tabela = (_MAPAS[paleta](np.linspace(0.0, 1.0, n))[:, :3] * 255.0).round().astype(np.uint8)       # (n, 3)

    def niveis(self, valores: np.ndarray, faixa: Faixa) -> np.ndarray:
        """A linha da tabela de cada um; tudo a primeira num campo com um valor só."""
        return np.minimum((faixa.fracoes(valores) * self.n).astype(np.int64), self.n - 1)

    def cor(self, nivel: int) -> QColor:
        return QColor(*(int(c) for c in self.tabela[nivel]))

    def cor_de(self, valor: float, faixa: Faixa) -> str:
        return self.cor(int(self.niveis(np.array([valor]), faixa)[0])).name()

    def marcas(self, faixa: Faixa) -> list[tuple[float, float]]:
        """(o lugar na faixa, o valor) de cada número dela: com poucas cores, onde uma acaba."""
        return faixa.marcas(6 if self.n % 4 else 5)

    def pintar_faixa(self, pintor: QPainter, caixa: QRectF) -> None:
        """Da esquerda (o mínimo) para a direita, sem a borda."""
        if self.n == CONTINUA:
            degrade = QLinearGradient(QPointF(caixa.left(), caixa.center().y()), QPointF(caixa.right(), caixa.center().y()))
            for i in range(PARADAS_FAIXA):
                degrade.setColorAt(i / (PARADAS_FAIXA - 1), self.cor(round(i * (self.n - 1) / (PARADAS_FAIXA - 1))))
            pintor.fillRect(caixa, degrade)
            return
        for i in range(self.n):
            x = caixa.left() + caixa.width() * i / self.n
            pintor.fillRect(QRectF(x, caixa.top(), caixa.right() - x, caixa.height()), self.cor(i))        # até ao fim: a emenda não deixa ver o fundo

    def amostra(self, largura: int, altura: int) -> QPixmap:
        """A de um menu."""
        imagem = QPixmap(largura, altura)
        pintor = QPainter(imagem)
        for x in range(largura):
            pintor.setPen(self.cor(x * self.n // largura))
            pintor.drawLine(QLineF(x, 0, x, altura))
        pintor.end()
        return imagem


@cache
def _cores(paleta: str, n: int) -> Cores:
    return Cores(paleta, n)


def de(exibicao: Exibicao) -> Cores:
    return _cores(exibicao.paleta, exibicao.n_cores)
