"""A ORDEM DAS CÉLULAS de uma malha com avulsas (core/cfd/ordem_celulas.py): a do disco é a do programa. As que são da malha de tubos têm o lugar delas; as
avulsas, as últimas, não têm tubo nenhum: os valores delas vão num arranjo a mais, depois dos tubos, e nas caixas os arranjos por tubo ficam com nan
(−1, num arranjo de inteiros)."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from core.cfd import decomposicao, ordem_celulas
from core.cfd.avulsas.malha_avulsas import MalhaComAvulsas
from core.cfd.malha_bloco import Malha
from core.cfd.ordem_celulas import Lugares

SEM_TUBO = -1


@dataclass(frozen=True)
class LugaresComAvulsas(Lugares):
    n_dos_tubos: int = 0             # as células que são da malha de tubos, as primeiras

    def em_ordem(self, malha: Malha, valores: np.ndarray) -> list[np.ndarray]:
        sem = np.nan if np.issubdtype(valores.dtype, np.inexact) else SEM_TUBO
        saida = []
        for i, tubo in enumerate(malha.tubos):
            quais = np.flatnonzero(self.tubo == i)
            arrumado = np.full((tubo.n_ao_longo, malha.secao.n_celulas, *valores.shape[1:]), sem, dtype=valores.dtype)
            arrumado[self.estacao[quais], self.na_secao[quais]] = valores[quais]
            saida.append(arrumado)
        return [*saida, valores[self.n_dos_tubos:]]

    def no_solver(self, arrumados: list[np.ndarray]) -> np.ndarray:
        dos_tubos, saida = slice(0, self.n_dos_tubos), np.empty((len(self.tubo), *arrumados[-1].shape[1:]), dtype=arrumados[-1].dtype)
        saida[dos_tubos] = Lugares(self.tubo[dos_tubos], self.estacao[dos_tubos], self.na_secao[dos_tubos]).no_solver(arrumados[:-1])
        saida[self.n_dos_tubos:] = arrumados[-1]
        return saida


@ordem_celulas.lugares.register
def lugares(malha: MalhaComAvulsas) -> Lugares:
    m = malha.secao.n_celulas
    tubo = np.repeat(np.arange(len(malha.tubos)), [t.n_ao_longo * m for t in malha.tubos])
    estacao = np.concatenate([np.repeat(np.arange(t.n_ao_longo), m) for t in malha.tubos])
    na_secao = np.tile(np.arange(m), sum(t.n_ao_longo for t in malha.tubos))
    sobra = np.full(malha.n_avulsas, SEM_TUBO, dtype=np.int64)
    return LugaresComAvulsas(*(np.concatenate([x[malha.ficam], sobra]) for x in (tubo, estacao, na_secao)), malha.n_dos_tubos)


@decomposicao.maximo.register
def maximo(malha: MalhaComAvulsas) -> int:
    """Com o maior pedaço em cada processo ainda sobra uma célula para todos os outros."""
    _pedacos, quantas = np.unique(decomposicao.pedacos(malha, lugares(malha)), return_counts=True)
    return malha.n_celulas // int(quantas.max())
