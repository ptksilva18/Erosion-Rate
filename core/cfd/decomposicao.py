"""A DIVISÃO DA MALHA entre os processos: fatias ao longo do tubo, com o mesmo número de estações cada uma.

Todas as estações de todos os tubos têm as mesmas células na seção; fatias com o mesmo número de estações têm o mesmo número de
células, e o que cada processo troca com o vizinho é uma seção. Os tubos se seguem na ordem em que o fluido os corre, com a perna cega
de um tê logo depois do tubo que chega nele. A divisão é uma conta, e não uma busca: repete-se igual em qualquer computador.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np

from core.cfd import dicionario
from core.cfd.malha_bloco import Malha
from core.cfd.ordem_celulas import Lugares

ARQUIVO = "constant/decomposicao"


def maximo(malha: Malha) -> int:
    """O maior número de processos: uma estação para cada um."""
    return sum(tubo.n_ao_longo for tubo in malha.tubos)


def processos(malha: Malha, lugares: Lugares, n: int) -> np.ndarray:
    """O processo de cada célula, na ordem do solver."""
    if not 1 <= n <= maximo(malha):
        raise ValueError(f"{n} processos para {maximo(malha)} estações")
    cegas = {te.chega: te.cega for te in malha.tes}
    antes, soma = np.zeros(len(malha.tubos), dtype=np.int64), 0
    for i in range(malha.n_na_linha):
        for tubo in (i, cegas.get(i)):
            if tubo is not None:
                antes[tubo] = soma
                soma += malha.tubos[tubo].n_ao_longo
    return (antes[lugares.tubo] + lugares.estacao) * n // soma


def escrever(pasta: Path, malha: Malha, lugares: Lugares, n: int) -> None:
    """O arquivo com o processo de cada célula e o dicionário que o usa."""
    de_cada = processos(malha, lugares, n)
    corpo = dicionario.cabecalho("labelList", Path(ARQUIVO).name, "constant") + f"\n{len(de_cada)}\n(\n"
    (pasta / ARQUIVO).write_bytes((corpo + "\n".join(map(str, de_cada.tolist())) + "\n)\n").encode("ascii"))
    dicionario.escrever(pasta / "system/decomposeParDict", dicionario_de(n))


def dicionario_de(n: int) -> dict[str, Any]:
    return {"numberOfSubdomains": n, "method": "manual", "manualCoeffs": {"dataFile": f'"{Path(ARQUIVO).name}"'}}
