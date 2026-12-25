"""A legenda FORA dos eixos: embaixo da figura, numa coluna só (os gráficos do choke e os das análises de gui/tipos/), ou ao lado
deles, onde as curvas enchem os eixos e a figura é baixa (os resíduos do escoamento do CFD, também na janela da análise).

Dentro dos eixos, ela cobria os degraus e a faixa. Em duas colunas, com os textos longos do choke, ela (medida a
100 dpi, o padrão do matplotlib) ocupava 494 a 510 px, no limite da figura de 505 a 517 px da janela de 1280 × 800
(BUGS.md §24)."""
from __future__ import annotations


def embaixo(eixos, colunas: int = 1) -> None:
    """`colunas`: mais de uma só com textos curtos."""
    eixos.figure.legend(*eixos.get_legend_handles_labels(), loc="outside lower center", ncol=colunas)


def ao_lado(eixos) -> None:
    eixos.figure.legend(*eixos.get_legend_handles_labels(), loc="outside right upper", ncol=1)
