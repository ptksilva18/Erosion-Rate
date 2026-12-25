"""A ORDEM DAS CÉLULAS no disco: a que o gerador de blocos do solver lhes dá, a partir do desenho de referência
(core/cfd/referencia.py). Com ela, um valor por célula lido do solver (core/cfd/campos.py) volta ao tubo, à estação e ao lugar na
seção em que a célula está.

O gerador numera os blocos na ordem em que o dicionário os traz: os tubos em ordem; em cada um, os trechos entre os níveis; em cada
trecho, os vinte blocos da seção. Dentro de um bloco de (nx, ny, nz) células, a primeira direção corre mais depressa, e a última é a do
escoamento. Que quadrilátero da seção (core/cfd/secao_malha.quadrilateros) é cada célula de um bloco sai dos quatro cantos dela no
desenho, reconhecidos como os pontos da malha.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import singledispatch

import numpy as np

from core.cfd import referencia, secao_malha
from core.cfd.malha_bloco import Malha
from core.cfd.secao_malha import Secao


@dataclass(frozen=True)
class Lugares:
    """Onde está cada célula, na ordem do solver."""

    tubo: np.ndarray
    estacao: np.ndarray            # a célula está entre esta estação do tubo e a seguinte
    na_secao: np.ndarray           # a linha dela em secao_malha.quadrilateros

    def em_ordem(self, malha: Malha, valores: np.ndarray) -> list[np.ndarray]:
        """Os `valores` por célula arrumados em (células ao longo, células da seção, …), um por tubo."""
        saida = []
        for i, tubo in enumerate(malha.tubos):
            quais = self.tubo == i
            arrumado = np.empty((tubo.n_ao_longo, malha.secao.n_celulas, *valores.shape[1:]), dtype=valores.dtype)
            arrumado[self.estacao[quais], self.na_secao[quais]] = valores[quais]
            saida.append(arrumado)
        return saida

    def no_solver(self, arrumados: list[np.ndarray]) -> np.ndarray:
        """O caminho de volta: um valor por célula, na ordem do solver."""
        saida = np.empty((len(self.tubo), *arrumados[0].shape[2:]), dtype=arrumados[0].dtype)
        for i, arrumado in enumerate(arrumados):
            quais = self.tubo == i
            saida[quais] = arrumado[self.estacao[quais], self.na_secao[quais]]
        return saida


def _dos_blocos(s: Secao) -> list[np.ndarray]:
    """Para cada bloco da seção, o quadrilátero de cada célula dele, com a primeira direção correndo mais depressa."""
    quadrilateros = np.sort(secao_malha.quadrilateros(s), axis=1)
    achar = {tuple(q): i for i, q in enumerate(quadrilateros.tolist())}
    saida = []
    for cantos, (nx, ny) in zip(secao_malha.quadrilateros(referencia.SECAO_REF), referencia.celulas_dos_blocos(s)):
        a, b, c, d = referencia.VERTICES_REF[cantos]
        x, y = np.meshgrid(np.arange(nx + 1) / nx, np.arange(ny + 1) / ny)          # (ny + 1, nx + 1)
        x, y = x[..., None], y[..., None]
        uv = (1.0 - x) * (1.0 - y) * a + x * (1.0 - y) * b + x * y * c + (1.0 - x) * y * d
        n = referencia.na_secao(s, uv.reshape(-1, 2)).reshape(ny + 1, nx + 1)
        celulas = np.sort(np.stack([n[:-1, :-1], n[:-1, 1:], n[1:, 1:], n[1:, :-1]], axis=-1).reshape(-1, 4), axis=1)
        saida.append(np.array([achar[tuple(q)] for q in celulas.tolist()], dtype=np.int64))
    return saida


@singledispatch
def lugares(malha: Malha) -> Lugares:
    """Os de uma malha com células avulsas estão em core/cfd/avulsas/ordem_avulsas.py."""
    blocos = _dos_blocos(malha.secao)
    tubos, estacoes, na_secao = [], [], []
    for i, tubo in enumerate(malha.tubos):
        niveis = referencia.niveis(tubo)
        for za, zb in zip(niveis, niveis[1:]):
            for bloco in blocos:
                estacoes.append(np.repeat(np.arange(za, zb), len(bloco)))
                na_secao.append(np.tile(bloco, zb - za))
                tubos.append(np.full(len(bloco) * (zb - za), i))
    return Lugares(np.concatenate(tubos), np.concatenate(estacoes), np.concatenate(na_secao))
