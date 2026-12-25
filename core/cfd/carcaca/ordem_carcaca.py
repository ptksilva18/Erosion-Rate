"""A DIVISÃO ENTRE OS PROCESSOS de uma malha com a carcaça (core/cfd/decomposicao.py): cada célula das tiras vai com a estação do tubo em que está."""
from __future__ import annotations

import numpy as np

from core.cfd import decomposicao
from core.cfd.carcaca.malha_carcaca import MalhaComCarcaca
from core.cfd.ordem_celulas import Lugares


@decomposicao.pedacos.register
def pedacos(malha: MalhaComCarcaca, lugares: Lugares) -> np.ndarray:
    n, antes = malha.n_dos_tubos, decomposicao.antes_de_cada_tubo(malha)
    _tubo, estacao = malha.fora_dos_tubos
    return np.concatenate([antes[lugares.tubo[:n]] + lugares.estacao[:n], antes[malha.na_carcaca] + estacao])
