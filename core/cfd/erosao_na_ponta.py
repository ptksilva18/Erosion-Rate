"""A EROSÃO MÉDIA NA PONTA de uma sonda: o que ela mede. O elemento que uma sonda intrusiva expõe à areia é a face da ponta dela, e a leitura é a perda de
espessura da face inteira. É também o que a fórmula da referência de cálculo dá para uma sonda (core/dnv/componentes/sonda.py): a areia que cai na projeção
da face, espalhada na área dela. O pico da parede (core/cfd/pontos_erosao.py) é outra coisa: a média num disco, onde ela é maior.

    Ē = Σ w_i / A,   com w_i o que cada choque na ponta tirou (core/cfd/erosao_impacto.py) e A = π·r²/cos α a área exata dela

O erro é o de N partículas independentes, como no disco (core/cfd/disco_erosao.py). Com os choques na face vão o ângulo e a velocidade médios deles, pesados
pelo que cada um tirou, e a captura: os grãos que bateram nela, em partes dos que passariam pela projeção da face com a areia espalhada por igual na seção do
tubo, a hipótese da fórmula:
    captura = n/(N·A·sen α/A_tubo)
Um grão que bate nela duas vezes conta uma na captura, e as duas na perda.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np

from core.cfd import disco_erosao
from core.cfd.impactos import Impactos
from core.cfd.pontos_erosao import inteiro, numero
from core.cfd.superficie import Superficie


@dataclass(frozen=True)
class NaPonta:
    e_lm: float              # [m/kg]
    erro: float              # um desvio padrão, em partes de e_lm; zero sem choques
    choques: int
    captura: float           # [-]
    angulo: float            # [°]
    velocidade: float        # [m/s]

    def para_dict(self) -> dict[str, Any]:
        return asdict(self)


def medir(superficie: Superficie, i: Impactos, w: np.ndarray, lancadas: int) -> NaPonta | None:
    """`w`: o que cada choque tirou. None sem uma sonda na malha."""
    if superficie.ponta is None:
        return None
    ponta = superficie.ponta
    quais = np.flatnonzero(ponta.faces[i.face])
    w, total = w[quais], float(w[quais].sum())
    captura = len(np.unique(i.particula[quais])) / (lancadas * ponta.parte_da_secao)
    if not total > 0.0:
        return NaPonta(0.0, 0.0, len(quais), captura, 0.0, 0.0)
    return NaPonta(total / ponta.area, disco_erosao.desvio(i.particula[quais], w, lancadas) / total, len(quais), captura,
                   math.degrees(float((i.angulo[quais] * w).sum() / total)), float((i.velocidade[quais] * w).sum() / total))


def de_dict(bruto: Any) -> NaPonta:
    """O caminho de volta do registro; ValueError, TypeError ou KeyError quando ele não está inteiro."""
    lido = dict(bruto)
    return NaPonta(choques=inteiro(lido.pop("choques")), **{nome: numero(v) for nome, v in lido.items()})
