"""A EROSÃO EM CADA PARTE DA PAREDE-ALVO, quando ela tem partes que uma pessoa distingue e troca em separado: num choke, a linha de entrada, o corpo, a gaiola, as
janelas, o obturador e o furo (core/cfd/choke/superficies.py). De cada uma:

    maior     a maior das médias num disco (core/cfd/disco_erosao.py) com o centro numa face dela; perto de uma quina, o disco também apanha a parte vizinha
    media     Σ w_i / A,   com w_i o que cada choque nela tirou (core/cfd/erosao_impacto.py) e A a área das faces dela
    choques   quantos nela
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import numpy as np

from core.cfd.impactos import Impactos
from core.cfd.pontos_erosao import inteiro, numero
from core.cfd.superficie import Superficie


@dataclass(frozen=True)
class NaParte:
    parte: str
    maior: float             # [m/kg]
    media: float             # [m/kg]
    choques: int

    def para_dict(self) -> dict[str, Any]:
        return asdict(self)


def medir(superficie: Superficie, no_disco: np.ndarray, i: Impactos, w: np.ndarray) -> tuple[NaParte, ...]:
    """`no_disco`: a média num disco em volta do centro de cada face; `w`: o que cada choque tirou. Vazio numa parede sem partes."""
    saida = []
    for parte, faces in superficie.por_parte.items():
        nela = faces[i.face]
        saida.append(NaParte(parte, float(no_disco[faces].max()), float(w[nela].sum() / superficie.areas[faces].sum()), int(nela.sum())))
    return tuple(saida)


def de_dict(bruto: Any) -> NaParte:
    """O caminho de volta do registro; ValueError, TypeError ou KeyError quando ele não está inteiro."""
    lido = dict(bruto)
    parte = lido.pop("parte")
    if not isinstance(parte, str):
        raise ValueError("parte")
    return NaParte(parte, choques=inteiro(lido.pop("choques")), **{nome: numero(v) for nome, v in lido.items()})
