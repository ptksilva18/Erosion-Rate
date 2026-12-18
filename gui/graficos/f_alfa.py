"""O gráfico de F(α) do material (Eq. 3.3 dúctil ou Eq. 3.4 frágil, de 0° a 90°) com o ângulo de impacto do caso
(os pontos vêm de core.dnv.sensibilidade.curva_f_alfa; o F do caso é o intermediário que o modelo anotou)."""
from __future__ import annotations

COR_LINHA = "#2563eb"
COR_PONTO = "#d92d20"


def plotar(eixos, curva: list[tuple[float, float]], alfa_caso: float | None, f_caso: float | None,
           rotulo_x: str, rotulo_y: str, rotulo_curva: str, rotulo_ponto: str) -> None:
    eixos.plot([a for a, _ in curva], [f for _, f in curva], color=COR_LINHA, linewidth=1.6, label=rotulo_curva)
    if alfa_caso is not None and f_caso is not None:
        eixos.plot([alfa_caso], [f_caso], marker="o", color=COR_PONTO, linestyle="none", label=rotulo_ponto)
    eixos.set_xlabel(rotulo_x)
    eixos.set_ylabel(rotulo_y)
    eixos.set_xlim(0.0, 90.0)
    eixos.set_ylim(0.0, 1.05)
    eixos.grid(True, alpha=0.3)
    eixos.legend(loc="best")
