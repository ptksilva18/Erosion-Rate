"""O gráfico de barras da rota: a perda anual E_L,y de cada componente, na ordem do escoamento (de cima para
baixo), com as cores do isométrico (gui/desenhos/escala.py) e o componente de maior perda com a borda grossa. Os
valores vêm de core.dnv.rota; o número exato fica no texto abaixo do gráfico e na aba Results, em repr."""
from __future__ import annotations

COR_BORDA = "#1f2933"


def plotar(eixos, nomes: list[str], valores: list[float], cores: list[str], indice_pior: int | None,
           rotulo_x: str) -> None:
    posicoes = list(range(len(nomes)))
    barras = eixos.barh(posicoes, valores, color=cores, edgecolor=COR_BORDA, linewidth=0.6)
    if indice_pior is not None:
        barras[indice_pior].set_linewidth(2.0)
    eixos.set_yticks(posicoes, labels=nomes)
    eixos.invert_yaxis()               # o 1.º componente do escoamento em cima
    # o rótulo alinhado à direita dos eixos: centrado, ele passava da borda da figura quando os nomes longos à
    # esquerda estreitam os eixos (captura da fase 3: «[mm/year» cortado)
    eixos.set_xlabel(rotulo_x, loc="right")
    eixos.set_xlim(left=0.0)
    eixos.grid(True, axis="x", alpha=0.3)
