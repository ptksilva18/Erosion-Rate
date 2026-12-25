"""A DIVISÃO ENTRE OS PROCESSOS de uma malha com uma sonda (core/cfd/decomposicao.py). Na caixa, uma estação tem muito mais células que as outras, e cada fatia em
pé da casca e o miolo dela são um pedaço."""
from __future__ import annotations

import numpy as np

from core.cfd import decomposicao
from core.cfd.ordem_celulas import Lugares
from core.cfd.sonda.malha_sonda import MalhaComSonda


@decomposicao.pedacos.register
def pedacos(malha: MalhaComSonda, lugares: Lugares) -> np.ndarray:
    c = malha.coluna
    antes, por_estacao = decomposicao.antes_de_cada_tubo(malha), 2 * c.n_em_volta + 2
    saida = np.empty(malha.n_celulas, dtype=np.int64)
    n = malha.n_dos_tubos
    saida[:n] = (antes[lugares.tubo[:n]] + lugares.estacao[:n]) * por_estacao
    saida[n:] = (antes[malha.na_haste] + c.k0 + c.estacoes_das_novas) * por_estacao + 1 + c.fatias_das_novas
    return saida
