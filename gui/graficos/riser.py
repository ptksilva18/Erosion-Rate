"""Os gráficos do riser flexível (a aba Charts da análise «riser»): ao longo do comprimento s desde o topo,

  o raio de curvatura R(s) do perfil (core/geometria/riser.py), em escala logarítmica (do TDP ao topo da catenária
  o raio cresce por ordens de grandeza), com a linha do MBR de projeto da base e o ponto de menor raio marcado;
  a perda anual E_L,y(s) de cada ponto calculado com o seu raio (D-2026-12-19-1, quando o raio do perfil é o da
  conta), com o ponto que governa marcado; com o MBR de projeto (o padrão), a conta é uma só e a linha é ela.

Os valores vêm do domínio (core/dnv/riser.py); os exatos ficam no texto abaixo do gráfico e na aba Results, em repr.
Os pontos sem raio (as pontas dos pontos importados) e os retos (raio infinito) não entram no gráfico do raio."""
from __future__ import annotations

import math

COR_LINHA = "#2c7bb6"
COR_MBR = "#7b8794"
COR_MARCA = "#d7191c"


def plotar_raio(eixos, s: list[float], r: list[float | None], mbr: float, s_min: float | None,
                r_min: float | None, rotulo_x: str, rotulo_y: str, rotulo_mbr: str) -> None:
    pares = [(si, ri) for si, ri in zip(s, r) if ri is not None and math.isfinite(ri)]
    if pares:
        eixos.plot([a for a, _ in pares], [b for _, b in pares], color=COR_LINHA, linewidth=1.2, marker=".",
                   markersize=3)
    eixos.axhline(mbr, color=COR_MBR, linestyle="--", linewidth=1.0, label=rotulo_mbr)
    if s_min is not None and r_min is not None:
        eixos.plot([s_min], [r_min], marker="o", color=COR_MARCA, markersize=6)
    eixos.set_yscale("log")
    eixos.set_xlabel(rotulo_x, loc="right")
    eixos.set_ylabel(rotulo_y)
    eixos.grid(True, which="both", alpha=0.3)
    eixos.legend(loc="best")


def plotar_perda(eixos, s: list[float], e: list[float], s_gov: float | None, e_gov: float | None,
                 rotulo_x: str, rotulo_y: str) -> None:
    eixos.plot(s, e, color=COR_LINHA, linewidth=1.2, marker=".", markersize=3)
    if s_gov is not None and e_gov is not None:
        eixos.plot([s_gov], [e_gov], marker="o", color=COR_MARCA, markersize=6)
    eixos.set_xlabel(rotulo_x, loc="right")
    eixos.set_ylabel(rotulo_y)
    eixos.set_ylim(bottom=0.0)
    eixos.grid(True, alpha=0.3)
