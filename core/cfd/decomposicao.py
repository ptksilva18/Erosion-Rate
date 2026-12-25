"""A DIVISÃO DA MALHA entre os processos: fatias ao longo do tubo, com o mesmo número de células cada uma.

As células vão em PEDAÇOS que não se cortam, um atrás do outro na ordem em que o fluido os corre, e um pedaço vai para o processo em que cai a primeira
célula dele. Numa malha de tubos um pedaço é uma estação inteira. Todas têm as mesmas células, as da seção: fatias com o mesmo número de estações, e o que
cada processo troca com o vizinho é uma seção. A perna cega de um tê vem logo depois do tubo que chega nele. A divisão é uma conta, e não uma busca:
repete-se igual em qualquer computador.
"""
from __future__ import annotations

from functools import singledispatch
from pathlib import Path
from typing import Any

import numpy as np

from core.cfd import dicionario
from core.cfd.malha_bloco import Malha
from core.cfd.ordem_celulas import Lugares

ARQUIVO = "constant/decomposicao"


@singledispatch
def maximo(malha: Malha) -> int:
    """O maior número de processos: um pedaço para cada um. O de uma malha com células avulsas está em core/cfd/avulsas/ordem_avulsas.py."""
    return sum(tubo.n_ao_longo for tubo in malha.tubos)


def antes_de_cada_tubo(malha: Malha) -> np.ndarray:
    """(tubos,): quantas estações vêm antes das de cada um, na ordem em que o fluido os corre."""
    cegas = {te.chega: te.cega for te in malha.tes}
    antes, soma = np.zeros(len(malha.tubos), dtype=np.int64), 0
    for i in range(malha.n_na_linha):
        for tubo in (i, cegas.get(i)):
            if tubo is not None:
                antes[tubo] = soma
                soma += malha.tubos[tubo].n_ao_longo
    return antes


@singledispatch
def pedacos(malha: Malha, lugares: Lugares) -> np.ndarray:
    """O de cada célula, na ordem do solver: um número que cresce no sentido do escoamento."""
    return antes_de_cada_tubo(malha)[lugares.tubo] + lugares.estacao


def processos(malha: Malha, lugares: Lugares, n: int) -> np.ndarray:
    """O processo de cada célula, na ordem do solver."""
    if not 1 <= n <= maximo(malha):
        raise ValueError(f"{n} processos, no máximo {maximo(malha)}")
    _pedacos, qual, quantas = np.unique(pedacos(malha, lugares), return_inverse=True, return_counts=True)
    antes = np.cumsum(quantas) - quantas
    return (antes * n // malha.n_celulas)[qual.reshape(-1)]


def escrever(pasta: Path, malha: Malha, lugares: Lugares, n: int) -> None:
    """O arquivo com o processo de cada célula e o dicionário que o usa."""
    de_cada = processos(malha, lugares, n)
    corpo = dicionario.cabecalho("labelList", Path(ARQUIVO).name, "constant") + f"\n{len(de_cada)}\n(\n"
    (pasta / ARQUIVO).write_bytes((corpo + "\n".join(map(str, de_cada.tolist())) + "\n)\n").encode("ascii"))
    dicionario.escrever(pasta / "system/decomposeParDict", dicionario_de(n))


def dicionario_de(n: int) -> dict[str, Any]:
    return {"numberOfSubdomains": n, "method": "manual", "manualCoeffs": {"dataFile": f'"{Path(ARQUIVO).name}"'}}
