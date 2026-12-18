"""O gráfico da perda acumulada E(t) = E_L,y·t, com a espessura admissível e o ano em que ela é consumida (os
valores vêm de core.dnv.vida)."""
from __future__ import annotations

COR_LINHA = "#2563eb"
COR_LIMITE = "#d92d20"


def plotar(eixos, curva: list[tuple[float, float]], espessura_admissivel: float, vida: float | None,
           rotulo_x: str, rotulo_y: str, rotulo_curva: str, rotulo_limite: str, rotulo_vida: str | None) -> None:
    eixos.plot([t for t, _ in curva], [e for _, e in curva], color=COR_LINHA, linewidth=1.6, label=rotulo_curva)
    eixos.axhline(espessura_admissivel, color=COR_LIMITE, linestyle="--", linewidth=1.2, label=rotulo_limite)
    horizonte = curva[-1][0]
    if vida is not None and rotulo_vida is not None and vida <= horizonte:
        eixos.axvline(vida, color=COR_LIMITE, linestyle=":", linewidth=1.2, label=rotulo_vida)
    eixos.set_xlabel(rotulo_x)
    eixos.set_ylabel(rotulo_y)
    eixos.set_xlim(0.0, horizonte)   # o período escolhido; a vida além dele vai no texto, não estica o eixo
    eixos.set_ylim(bottom=0.0)
    eixos.grid(True, alpha=0.3)
    eixos.legend(loc="best")
