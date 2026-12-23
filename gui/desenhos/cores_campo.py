"""AS CORES de um campo do CFD: a tabela viridis do matplotlib, que vai do escuro ao claro sem voltar, em 256 cores. Ela se lê também em
preto e branco e por quem não distingue o vermelho do verde. A mesma nos desenhos 2D, na vista 3D e na faixa de cores das duas."""
from __future__ import annotations

import matplotlib
import numpy as np
from PyQt6.QtCore import QPointF, QRectF
from PyQt6.QtGui import QColor, QLinearGradient

N_CORES = 256
MARCAS = 5                   # os números da faixa de cores: os dois extremos e três entre eles
PARADAS_FAIXA = 33
TABELA = (matplotlib.colormaps["viridis"](np.arange(N_CORES))[:, :3] * 255.0).round().astype(np.uint8)


def niveis(valores: np.ndarray, minimo: float, maximo: float) -> np.ndarray:
    """A linha da TABELA de cada valor; um campo com um valor só leva a primeira."""
    if maximo <= minimo:
        return np.zeros(len(valores), dtype=np.int64)
    fracao = np.clip((valores - minimo) / (maximo - minimo), 0.0, 1.0)
    return np.minimum((fracao * N_CORES).astype(np.int64), N_CORES - 1)


def cor(nivel: int) -> QColor:
    return QColor(*(int(c) for c in TABELA[nivel]))


def cor_de(valor: float, minimo: float, maximo: float) -> str:
    return cor(int(niveis(np.array([valor]), minimo, maximo)[0])).name()


def marcas(minimo: float, maximo: float) -> list[tuple[float, float]]:
    """(a fração da faixa, o valor) de cada número dela; um campo com um valor só tem um número."""
    if maximo <= minimo:
        return [(0.5, minimo)]
    return [(i / (MARCAS - 1), minimo + (maximo - minimo) * i / (MARCAS - 1)) for i in range(MARCAS - 1)] + [(1.0, maximo)]


def faixa(caixa: QRectF) -> QLinearGradient:
    """O degradê da esquerda (o mínimo) para a direita."""
    degrade = QLinearGradient(QPointF(caixa.left(), caixa.center().y()), QPointF(caixa.right(), caixa.center().y()))
    for i in range(PARADAS_FAIXA):
        degrade.setColorAt(i / (PARADAS_FAIXA - 1), cor(round(i * (N_CORES - 1) / (PARADAS_FAIXA - 1))))
    return degrade
