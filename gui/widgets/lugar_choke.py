"""ONDE, NUM CHOKE, está um ponto de maior erosão, por extenso: a parte dele (core/cfd/choke/superficies.py), numa janela qual ela é, e a altura a partir do
meio da galeria."""
from __future__ import annotations

import numpy as np

from core.cfd.choke.superficies import ENTRADA, JANELAS
from core.cfd.dominio import ResultadoCFD
from core.cfd.pontos_erosao import PontoErosao
from idiomas import Tradutor


def onde(res: ResultadoCFD, p: PontoErosao, t: Tradutor) -> str:
    x = res.malha.no_choke(np.array(p.lugar))
    if p.parte == JANELAS:
        fileira, janela = res.malha.medidas.janela_em(x)
        return t("ui.cfd.choke.lugar.janela", janela=str(janela + 1), fileira=str(fileira + 1), z=float(x[2]))
    parte = t("ui.cfd.choke.parte." + p.parte)
    return parte if p.parte == ENTRADA else t("ui.cfd.choke.lugar.altura", parte=parte, z=float(x[2]))
