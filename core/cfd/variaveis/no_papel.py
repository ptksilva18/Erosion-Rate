"""OS PONTOS DA MALHA QUE UM DESENHO 2D MOSTRA: as células que se encostam nos quadriláteros dele (core/cfd/papel_campo.py) e as faces da parede delas. Uma
equação que se desenha calcula-se só neles, e o valor de cada quadrilátero sai dos deles:

    o do meio        a média das duas células que se encostam nele; sem valor numa, ele não tem nenhum
    o da parede      a média das faces que as células dele têm nela, que as cores suaves levam aos nós que lá estão (core/cfd/faces_no_papel.py)

Depois dos quadriláteros vêm, com as mesmas contas, as células em volta das que o plano corta pelo meio (core/cfd/no_corte.py), cada uma com o valor dela.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from core.cfd.papel_campo import Papel
from core.cfd.variaveis.malha_lida import MalhaLida
from core.cfd.variaveis.nos_instantes import Pontos
from core.equacoes.catalogo import Lugar


@dataclass(frozen=True)
class NoPapel:
    papel: Papel
    pontos: Pontos
    das_celulas: np.ndarray              # (Q + V, 2): onde está em `pontos.celulas` cada uma das duas de cada quadrilátero, ou a que está em volta
    encostam: np.ndarray                 # (E,): uma linha de `das_celulas` que tem uma célula na parede
    das_faces: np.ndarray                # (E,): onde está em `pontos.faces` a face dela
    na_parede: np.ndarray                # (W,): as que têm alguma, em ordem

    def nos_quadrilateros(self, valores: np.ndarray) -> np.ndarray:
        """(Q + V,) `valores`: um por ponto."""
        return valores[:len(self.pontos.celulas)][self.das_celulas].mean(axis=1)

    def nas_paredes(self, valores: np.ndarray) -> np.ndarray:
        """(W,): o da parede de cada um dos de `na_parede`; nan onde a equação não tem valor em nenhuma das faces."""
        v = valores[len(self.pontos.celulas):][self.das_faces]
        tem = np.isfinite(v)
        soma = np.bincount(self.encostam[tem], weights=v[tem], minlength=len(self.das_celulas))[self.na_parede]
        quantas = np.bincount(self.encostam[tem], minlength=len(self.das_celulas))[self.na_parede]
        return np.divide(soma, quantas, out=np.full(len(self.na_parede), np.nan), where=quantas > 0)


def montar(papel: Papel, malha: MalhaLida, com_parede: bool) -> NoPapel:
    """`com_parede`: se a equação também se calcula nas faces dela."""
    numeros = np.arange(malha.malha.n_celulas)
    das_duas = papel.pegar(malha.lugares.em_ordem(malha.res.malha, numeros))
    celulas, onde = np.unique(das_duas, return_inverse=True)
    onde = onde.reshape(-1, 2)
    vazio = np.empty(0, dtype=np.int64)
    if not com_parede:
        return NoPapel(papel, Pontos(celulas, vazio), onde, vazio, vazio, vazio)
    donas = malha.malha.dona[malha.faces[Lugar.PAREDE]]
    faces = np.flatnonzero(np.isin(donas, celulas))
    faces = faces[np.argsort(donas[faces], kind="stable")]                       # as de uma célula em seguida
    das_faces = np.searchsorted(celulas, donas[faces])
    primeira, quantas = np.searchsorted(das_faces, np.arange(len(celulas))), np.bincount(das_faces, minlength=len(celulas))
    de_cada = quantas[onde].reshape(-1)                                          # quantas tem cada célula de cada quadrilátero
    comeco = np.repeat(np.cumsum(de_cada) - de_cada, de_cada)
    quais = np.repeat(primeira[onde].reshape(-1), de_cada) + np.arange(int(de_cada.sum())) - comeco
    encostam = np.repeat(np.repeat(np.arange(len(onde)), 2), de_cada)
    return NoPapel(papel, Pontos(celulas, faces), onde, encostam, quais, np.unique(encostam))
