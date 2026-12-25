"""O gráfico da EROSÃO POR PARTE de um choke ou de uma tira da carcaça (core/cfd/erosao_por_parte.py), na aba Charts e no relatório: duas barras em cada parte,
a maior perda e a média dela, em mm por tonelada de areia, e a perda do modelo empírico. Num choke ele é o da galeria: a linha dele passa só pelas duas partes
que a fórmula cobre, o corpo e a gaiola por fora. Numa carcaça ele é o do duto, e a linha passa por todas."""
from __future__ import annotations

import numpy as np

from core.cfd.choke.superficies import NA_GALERIA
from core.dnv.componentes import saidas
from gui.graficos import legenda
from gui.graficos.erosao_cfd import COR_EMPIRICO, COR_MAIOR, COR_MEDIA, EMPIRICO_LONGE, SOBRA_NO_ALTO, DadosDaErosao
from gui.widgets.celulas import TradutorDuplo, juntar
from gui.widgets.partes import nome

PARTES = "cfd_erosao_partes"
ALTURA = 0.38                    # de uma barra; as duas de uma parte encostam uma na outra


def por_parte(eixos, d: DadosDaErosao, t: TradutorDuplo) -> str:
    partes, empirico = d.gravada.numeros.partes, d.conta.alvo.e_lm_mm_ton
    y = np.arange(len(partes))
    maiores, medias = ([saidas.mm_por_ton(v) for v in valores] for valores in ([p.maior for p in partes], [p.media for p in partes]))
    eixos.barh(y - ALTURA / 2.0, maiores, ALTURA, color=COR_MAIOR, label=t("ui.graf.cfd.parte_maior"))
    eixos.barh(y + ALTURA / 2.0, medias, ALTURA, color=COR_MEDIA, label=t("ui.graf.cfd.parte_media"))
    maior, na_galeria = max(maiores), [k for k, p in enumerate(partes) if p.parte in NA_GALERIA]
    longe = 0.0 < EMPIRICO_LONGE * maior < empirico
    if longe:
        eixos.plot([], [], color=COR_EMPIRICO, linestyle=":", linewidth=1.5, label=t("ui.graf.cfd.erosao_empirica_longe", valor=empirico))
    elif na_galeria:
        eixos.plot([empirico, empirico], [min(na_galeria) - 0.5, max(na_galeria) + 0.5], color=COR_EMPIRICO, linestyle=":", linewidth=1.5,
                   label=t("ui.graf.cfd.parte_empirica"))
    else:
        eixos.axvline(empirico, color=COR_EMPIRICO, linestyle=":", linewidth=1.5, label=t("ui.graf.cfd.erosao_empirica"))
    nomes = [nome(p.parte, t) for p in partes]
    eixos.set_yticks(y, nomes)
    eixos.invert_yaxis()                               # a primeira parte, a da entrada, em cima
    eixos.set_xlim(0.0, SOBRA_NO_ALTO * maior if longe else None)
    eixos.set_xlabel(t("ui.graf.cfd.erosao_eixo"), loc="right")
    eixos.grid(True, axis="x", alpha=0.3)
    legenda.embaixo(eixos)
    linhas = [t("ui.graf.cfd.parte_linha", parte=dela, maior=a, media=m, choques=p.choques) for dela, a, m, p in zip(nomes, maiores, medias, partes)]
    return juntar([t("ui.graf.cfd.parte_texto" if na_galeria else "ui.graf.cfd.parte_texto_carcaca", empirico=empirico), *linhas])
