"""O gráfico de sensibilidade: uma saída da DNV-RP-O501 (E_L,m, E_L,y ou E) contra a entrada variada, com o
ponto de operação do caso. Os pontos que a conta recusou ficam de fora da linha (uma lacuna, não uma ligação
inventada entre os vizinhos). Os valores vêm prontos de core.dnv.sensibilidade."""
from __future__ import annotations

import math

from core.dnv.sensibilidade import Ponto

COR_LINHA = "#2563eb"
COR_PONTO = "#d92d20"


def series(pontos: list[Ponto], saida: str) -> tuple[list[float], list[float]]:
    """x e y para o matplotlib; o ponto sem resultado (ou sem a saída) entra como NaN — a lacuna."""
    xs, ys = [], []
    for p in pontos:
        y = p.saida(saida)
        xs.append(p.x)
        ys.append(math.nan if y is None else y)
    return xs, ys


def plotar(eixos, pontos: list[Ponto], saida: str, x_atual: float, y_atual: float | None, rotulo_x: str,
           rotulo_y: str, rotulo_curva: str, rotulo_ponto: str) -> None:
    xs, ys = series(pontos, saida)
    eixos.plot(xs, ys, color=COR_LINHA, linewidth=1.6, label=rotulo_curva)
    if y_atual is not None:
        eixos.plot([x_atual], [y_atual], marker="o", color=COR_PONTO, linestyle="none", label=rotulo_ponto)
    eixos.set_xlabel(rotulo_x)
    eixos.set_ylabel(rotulo_y)
    eixos.grid(True, alpha=0.3)
    eixos.legend(loc="best")
