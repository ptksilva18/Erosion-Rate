"""O gráfico do ensaio de material (core/dnv/ensaio_ajuste.py): a perda medida em cada velocidade de impacto, a curva
ajustada K·U_p^n e a do material da biblioteca, em escala logarítmica nos dois eixos (a lei de potência é uma reta, e o n
é a inclinação dela). Os números exatos ficam no texto abaixo do gráfico e na aba Results."""
from __future__ import annotations

from core.dnv import ensaio_ajuste
from core.dnv.ensaio_ajuste import ResultadoEnsaio
from gui.graficos import legenda
from gui.widgets.celulas import TradutorDuplo, juntar

COR_AJUSTE = "#2c7bb6"
COR_ENSAIO = "#d7191c"
COR_BIBLIOTECA = "#7b8794"


def desenhar(eixos, r: ResultadoEnsaio, t: TradutorDuplo) -> str:
    curvas = ensaio_ajuste.curvas(r)
    velocidades = [u for u, _, _ in curvas]
    material = r.material.chave
    eixos.plot(velocidades, [e for _, e, _ in curvas], color=COR_AJUSTE, linewidth=1.5, label=t("ui.ens.leg.ajuste"))
    eixos.plot(velocidades, [e for _, _, e in curvas], color=COR_BIBLIOTECA, linewidth=1.2, linestyle="--",
               label=t("ui.ens.leg.ref", material=material))
    eixos.plot([p.u_p for p in r.pontos], [p.e for p in r.pontos], color=COR_ENSAIO, marker="D", markersize=7,
               linestyle="none", label=t("ui.ens.leg.medida"))
    eixos.set_xscale("log")
    eixos.set_yscale("log")
    eixos.set_xlabel(t("ui.ens.eixo_x"), loc="right")
    eixos.set_ylabel(t("ui.ens.eixo_y"))
    eixos.grid(True, which="both", alpha=0.3)
    legenda.embaixo(eixos)
    return juntar([t("ui.ens.graf.ajuste", n=r.n, k=r.k, inicio=r.pontos[0].u_p, fim=r.pontos[-1].u_p),
                   t("ui.ens.graf.ref", material=material, n=r.material.n, k=r.material.k)])
