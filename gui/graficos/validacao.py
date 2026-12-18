"""O gráfico de paridade do programa contra os ensaios medidos (os pontos vêm de core.dnv.validacao): o E_L,m do
programa e o cálculo impresso da referência contra o medido, em escala log-log, com a reta da igualdade e as do
fator 2 (y = 2·x e y = x/2)."""
from __future__ import annotations

from core.dnv.validacao import FATOR, PontoValidacao

COR_PROGRAMA = "#2563eb"
COR_IMPRESSO = "#6b7280"
COR_IGUAL = "#111827"
COR_FATOR = "#d92d20"
MARGEM = 1.5   # a folga dos eixos, em fator, além do menor e do maior valor


def plotar(eixos, pontos: list[PontoValidacao], rotulo_x: str, rotulo_y: str, rotulo_programa: str,
           rotulo_impresso: str, rotulo_igual: str, rotulo_fator: str) -> tuple[float, float]:
    """Desenha e devolve os limites (iguais nos dois eixos)."""
    valores = [v for p in pontos for v in (p.programa, p.medido, p.impresso)]
    baixo, alto = min(valores) / MARGEM, max(valores) * MARGEM
    eixos.plot([baixo, alto], [baixo, alto], color=COR_IGUAL, linewidth=1.0, label=rotulo_igual)
    eixos.plot([baixo, alto], [baixo * FATOR, alto * FATOR], color=COR_FATOR, linewidth=1.0, linestyle="--",
               label=rotulo_fator)
    eixos.plot([baixo, alto], [baixo / FATOR, alto / FATOR], color=COR_FATOR, linewidth=1.0, linestyle="--",
               label="_fator_inferior")
    eixos.plot([p.medido for p in pontos], [p.impresso for p in pontos], marker="s", markersize=6,
               markerfacecolor="none", color=COR_IMPRESSO, linestyle="none", label=rotulo_impresso)
    eixos.plot([p.medido for p in pontos], [p.programa for p in pontos], marker="o", markersize=5,
               color=COR_PROGRAMA, linestyle="none", label=rotulo_programa)
    eixos.set_xscale("log")
    eixos.set_yscale("log")
    eixos.set_xlim(baixo, alto)
    eixos.set_ylim(baixo, alto)
    eixos.set_aspect("equal", adjustable="box")
    eixos.set_xlabel(rotulo_x)
    eixos.set_ylabel(rotulo_y)
    eixos.grid(True, which="both", alpha=0.3)
    # a legenda FORA dos eixos, embaixo da figura (o layout «constrained» reserva o lugar dela): os pontos ocupam a
    # faixa toda da diagonal e nenhum canto dos eixos fica livre
    eixos.figure.legend(*eixos.get_legend_handles_labels(), loc="outside lower center", ncol=2)
    return baixo, alto
