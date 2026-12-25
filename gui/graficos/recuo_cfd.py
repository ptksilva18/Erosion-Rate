"""Os gráficos da PAREDE QUE RECUA da análise de CFD (a aba Charts e o relatório):

  no tempo     a maior profundidade da parede e a do lugar que acaba mais fundo, no começo e no fim de cada etapa; a mesma parede sem o recuo, com a taxa
               da geometria de projeto o tempo todo; a do modelo empírico no alvo (só o número, na legenda, quando ela passa de EMPIRICO_LONGE vezes a
               maior); e a espessura da parede, se ela foi dada, com o instante em que ela fura
  ao longo     a maior profundidade em volta do tubo, da entrada à saída, no fim das etapas: a forma da cova, com a faixa clara do alvo. Com muitas etapas
               saem CURVAS delas, espaçadas, e a última

Dentro de uma etapa a taxa não muda, e a profundidade anda em linha reta: as retas entre os pontos são a conta, e não um enfeite.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
from matplotlib import colormaps

from core.cfd import conferencia_recuo, parede_no_tempo
from core.cfd.dominio import ResultadoCFD
from core.cfd.parede_no_tempo import ParedeNoTempo
from core.cfd.recuo import MM, PERFUROU
from core.cfd.recuo_disco import RecuoGravado
from gui.graficos import legenda
from gui.graficos.erosao_cfd import COR_EMPIRICO, COR_FAIXA, COR_MAIOR, COR_MEDIA, EMPIRICO_LONGE
from gui.widgets.celulas import TradutorDuplo, juntar
from gui.widgets.lugar_choke import onde

NO_TEMPO, AO_LONGO = "cfd_recuo_no_tempo", "cfd_recuo_ao_longo"
GRAFICOS = (NO_TEMPO, AO_LONGO)
COR_ALI, COR_ESPESSURA = "#009E73", "#1f2933"
CURVAS, COLUNAS = 8, 4               # as curvas ao longo do tubo, e as colunas da legenda delas
LONGE = EMPIRICO_LONGE               # o mesmo para a espessura: acima de tantas vezes a maior profundidade, só o número dela na legenda


@dataclass(frozen=True)
class DadosDoRecuo:
    """Uma conta das entradas de agora, com pelo menos uma etapa; `parede` lê o disco só quando um desenho a pede (ErroEntrada quando os arquivos saíram do
    lugar)."""

    conta: ResultadoCFD
    gravado: RecuoGravado
    parede: Callable[[], ParedeNoTempo]


def no_tempo(eixos, d: DadosDoRecuo, t: TradutorDuplo) -> str:
    h, sem, espessura = d.gravado.historia, conferencia_recuo.sem_recuo(d.conta, d.gravado), d.conta.entradas.recuo.espessura
    fim, maior = h.tempo[-1], h.maior[-1] / MM
    eixos.plot(h.tempo, [v / MM for v in h.maior], "o-", color=COR_MAIOR, markersize=4, linewidth=1.4, label=t("ui.graf.cfd.recuo_maior"))
    if h.ali != h.maior:
        eixos.plot(h.tempo, [v / MM for v in h.ali], "s--", color=COR_ALI, markersize=3, linewidth=1.0, label=t("ui.graf.cfd.recuo_ali"))
    eixos.plot([0.0, fim], [0.0, sem.perda], color=COR_MEDIA, linestyle="--", linewidth=1.2, label=t("ui.graf.cfd.recuo_sem"))
    altura = LONGE * max(maior, sem.perda)
    if sem.empirico * fim > altura:
        eixos.plot([], [], color=COR_EMPIRICO, linestyle=":", linewidth=1.5, label=t("ui.graf.cfd.recuo_empirico_longe", valor=sem.empirico))
    else:
        eixos.plot([0.0, fim], [0.0, sem.empirico * fim], color=COR_EMPIRICO, linestyle=":", linewidth=1.5, label=t("ui.graf.cfd.recuo_empirico"))
    if espessura is not None and espessura > altura:
        eixos.plot([], [], color=COR_ESPESSURA, linestyle="-.", linewidth=1.2, label=t("ui.graf.cfd.recuo_espessura_longe", valor=espessura))
    elif espessura is not None:
        eixos.axhline(espessura, color=COR_ESPESSURA, linestyle="-.", linewidth=1.2, label=t("ui.graf.cfd.recuo_espessura"))
    eixos.set_xlim(0.0, fim)
    eixos.set_ylim(0.0, None)
    eixos.set_xlabel(f"{t('ui.graf.tempo')} [{t('unidade.ano')}]", loc="right")
    eixos.set_ylabel(t("ui.graf.cfd.recuo_eixo"))
    eixos.grid(True, alpha=0.3)
    legenda.embaixo(eixos)
    linhas = [t("ui.graf.cfd.recuo_no_tempo_texto", tempo=fim, fundo=maior, onde=lugar(d, d.gravado.etapas[-1].mais_fundo, t)),
              t("ui.graf.cfd.recuo_sem_texto", taxa=sem.taxa, perda=sem.perda)]
    if sem.vida is not None:
        linhas.append(t("ui.graf.cfd.recuo_vidas", com=fim, sem=sem.vida) if d.gravado.fim == PERFUROU else
                      t("ui.graf.cfd.recuo_vida_sem", sem=sem.vida))
    return juntar(linhas)


def ao_longo(eixos, d: DadosDoRecuo, t: TradutorDuplo) -> str:
    p, dominio = d.parede(), d.conta.dominio
    if dominio.s1_alvo > dominio.s0_alvo:
        eixos.axvspan(dominio.s0_alvo, dominio.s1_alvo, color=COR_FAIXA, alpha=0.4, linewidth=0.0)
    else:
        eixos.axvline(dominio.s0_alvo, color=COR_FAIXA, linewidth=2.0)
    quais = instantes(p.ultimo)
    cores = colormaps["viridis_r"](np.linspace(0.15, 1.0, len(quais)))
    for k, cor in zip(quais, cores):
        s, fundo = parede_no_tempo.ao_longo(p, k)
        eixos.plot(s, fundo / MM, color=cor, linewidth=1.2, label=t("ui.graf.cfd.recuo_aos", tempo=p.tempos[k]))
    eixos.set_ylim(0.0, None)
    eixos.set_xlabel(t("ui.graf.cfd.s"), loc="right")
    eixos.set_ylabel(t("ui.graf.cfd.recuo_eixo"))
    eixos.grid(True, alpha=0.3)
    legenda.embaixo(eixos, COLUNAS)
    linhas = [t("ui.graf.cfd.recuo_ao_longo_texto")]
    if len(quais) < p.ultimo:
        linhas.append(t("ui.graf.cfd.recuo_curvas", n=len(quais), total=p.ultimo))
    fundo = d.gravado.etapas[-1].mais_fundo
    if fundo.na_perna_cega or fundo.parte is not None:                   # fora da linha de centro, e o gráfico não o mostra
        linhas.append(t("ui.graf.cfd.recuo_fora", onde=lugar(d, fundo, t), fundo=fundo.valor / MM))
    return juntar(linhas)


def instantes(ultimo: int) -> list[int]:
    """Os que se desenham, contados de 1: no máximo CURVAS, igualmente espaçados, com o último."""
    return sorted({round(ultimo * (i + 1) / min(CURVAS, ultimo)) for i in range(min(CURVAS, ultimo))})


def lugar(d: DadosDoRecuo, p, t: TradutorDuplo) -> str:
    """`p`: um core/cfd/recuo.Lugar."""
    if p.parte is not None:
        return onde(d.conta, p, t)
    return t("ui.cfd.recuo.na_cega" if p.na_perna_cega else "ui.cfd.recuo.a_s", s=p.s, volta=p.volta)
