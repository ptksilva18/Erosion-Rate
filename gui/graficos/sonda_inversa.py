"""O gráfico da vazão de areia pela sonda (core/dnv/sonda_inversa.py): a areia que dá a perda medida contra a velocidade
do escoamento, da menor velocidade em que a sonda se usa até o dobro da velocidade da base, e o ponto de operação. A
escala da areia é logarítmica (ela varia com uma potência da velocidade), salvo com perda medida zero: ali a areia é
zero, e a escala é a linear."""
from __future__ import annotations

from core.dnv import sonda_inversa
from core.dnv.sonda_inversa import V_LIMITE, ResultadoSondaInversa
from gui.graficos import legenda
from gui.widgets.celulas import TradutorDuplo, juntar

COR_CURVA = "#2c7bb6"
COR_PONTO = "#d7191c"
COR_LIMITE = "#7b8794"
ALCANCE = 2.0   # a curva vai até o dobro da maior entre a velocidade da base e a menor velocidade da sonda


def desenhar(eixos, r: ResultadoSondaInversa, t: TradutorDuplo) -> str:
    curva = sonda_inversa.curva_velocidade(r, ALCANCE * max(r.v_m, V_LIMITE))
    eixos.plot([p.v for p in curva], [p.ton_ano for p in curva], color=COR_CURVA, linewidth=1.5, label=t("ui.sin.leg.curva"))
    eixos.axvline(V_LIMITE, color=COR_LIMITE, linestyle="--", linewidth=1.2, label=t("ui.sin.leg.limite", limite=V_LIMITE))
    eixos.plot([r.v_m], [r.ton_ano], color=COR_PONTO, marker="D", markersize=8, linestyle="none",
               label=t("ui.graf.ponto_operacao"))
    if r.ton_ano > 0.0:
        eixos.set_yscale("log")
    eixos.set_xlim(0.0, curva[-1].v)
    eixos.set_xlabel(t("ui.ges.eixo_x"), loc="right")
    eixos.set_ylabel(f"{t('ui.sin.res.areia')} [{t('unidade.ton_ano')}]")
    eixos.grid(True, which="both", alpha=0.3)
    legenda.embaixo(eixos)
    linhas = [t("ui.sin.graf.ponto", v=r.v_m, e=r.entradas.e_medida_mm_ano, ton=r.ton_ano)]
    if r.v_m < V_LIMITE:
        linhas.append(t("ui.sin.graf.abaixo", limite=V_LIMITE))
    fora = sum(p.fora_de_faixa for p in curva)
    if fora:
        linhas.append(t("ui.graf.fora_de_faixa", n=fora, total=len(curva)))
    linhas.append(t("ui.sin.graf.nota"))
    return juntar(linhas)
