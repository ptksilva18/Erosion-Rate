"""O gráfico da gestão de areia (core/dnv/gestao_areia.py): a areia que a erosão aceita contra a velocidade do escoamento,
a que a capacidade aceita (uma reta: não depende da velocidade), os limites das classes de serviço erosivo e o ponto de
operação da base. A escala da areia é logarítmica: uma areia zero não cabe nela, e o texto diz."""
from __future__ import annotations

from core.dnv import gestao_areia as ga
from gui.graficos import legenda
from gui.widgets.celulas import TradutorDuplo, juntar

COR_EROSAO = "#2c7bb6"
COR_CAPACIDADE = "#1a9641"
COR_PONTO = "#d7191c"
COR_CLASSES = "#7b8794"
FAIXA = (0.25, 2.0)   # a faixa da velocidade, em frações da velocidade da base (a da sensibilidade: painel.py)


def desenhar(eixos, r: ga.ResultadoGestao, t: TradutorDuplo) -> str:
    inicio, fim = FAIXA[0] * r.v_m, FAIXA[1] * r.v_m
    curva = [p for p in ga.curva_velocidade(r, inicio, fim) if p.ton_ano is not None]
    if curva:
        eixos.plot([p.v for p in curva], [p.ton_ano for p in curva], color=COR_EROSAO, linewidth=1.5,
                   label=t("ui.ges.leg.erosao"))
    if r.capacidade_ton_ano is not None:
        eixos.axhline(r.capacidade_ton_ano, color=COR_CAPACIDADE, linewidth=1.5, linestyle="-.",
                      label=t("ui.ges.leg.capacidade"))
    fronteiras = [c.fim for c in ga.TABELA_2_1 if inicio < c.fim < fim]
    for i, v in enumerate(fronteiras):
        eixos.axvline(v, color=COR_CLASSES, linestyle=":", linewidth=1.0, label=t("ui.ges.leg.classes") if i == 0 else None)
    if r.atual_ton_ano > 0.0:
        eixos.plot([r.v_m], [r.atual_ton_ano], color=COR_PONTO, marker="D", markersize=8, linestyle="none",
                   label=t("ui.ges.leg.atual"))
    eixos.set_yscale("log")
    eixos.set_xlim(inicio, fim)
    eixos.set_xlabel(t("ui.ges.eixo_x"), loc="right")
    eixos.set_ylabel(f"{t('ui.ges.eixo_y')} [{t('unidade.ton_ano')}]")
    eixos.grid(True, which="major", alpha=0.3)
    legenda.embaixo(eixos)
    if r.aceitavel_ton_ano is None:
        linhas = [t("ui.ges.graf.sem_limite", v=r.v_m, atual=r.atual_ton_ano)]
    else:
        linhas = [t("ui.ges.graf.ponto", v=r.v_m, atual=r.atual_ton_ano, aceitavel=r.aceitavel_ton_ano)]
    if not r.atual_ton_ano > 0.0:
        linhas.append(t("ui.ges.graf.sem_areia"))
    fora = sum(p.fora_de_faixa for p in curva)
    if fora:
        linhas.append(t("ui.graf.fora_de_faixa", n=fora, total=len(curva)))
    return juntar([*linhas, t("ui.ges.graf.nota")])
