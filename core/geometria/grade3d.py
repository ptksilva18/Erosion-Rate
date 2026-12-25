"""Uma superfície de muitos quadriláteros para a vista 3D (a malha do CFD na parede e na entrada do tubo), em arrays.

As peças de core/geometria/malha3d.py são listas de pontos, boas para as centenas de faces de um tubo desenhado. A parede de
uma malha tem centenas de milhares: aqui os vértices, os triângulos e as linhas da malha ficam em arrays do numpy, e a tela os
leva ao OpenGL como estão. Cada quadrilátero sai em dois triângulos; as linhas são só os lados dele, sem a diagonal.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np

from core.geometria.suave import Superficie, superficie


@dataclass(frozen=True)
class Grade3D:
    vertices: np.ndarray        # (N, 3) [m]
    faces: np.ndarray           # (M, 3): os números dos vértices de cada triângulo
    arestas: np.ndarray         # (K, 2): os das pontas de cada linha da malha, sem repetição
    item: int | None            # como o de core/geometria/cena3d.Peca3D: a tela tira dele a cor
    valores: np.ndarray | None = None      # (M,): o de um campo do CFD em cada triângulo, que dá a cor dele

    @property
    def quadrilateros(self) -> np.ndarray:
        """(M/2, 4): os que deram os triângulos."""
        n = len(self.faces) // 2
        return np.column_stack([self.faces[:n], self.faces[n:, 2]])


def de_quadrilateros(vertices: np.ndarray, quadrilateros: np.ndarray, item: int | None) -> Grade3D:
    """`quadrilateros`: (Q, 4) números de vértice, na ordem em volta de cada um."""
    q = np.asarray(quadrilateros, dtype=np.int64)
    faces = np.concatenate([q[:, (0, 1, 2)], q[:, (0, 2, 3)]])
    lados = np.sort(np.concatenate([q[:, (i, (i + 1) % 4)] for i in range(4)]), axis=1)
    return Grade3D(np.asarray(vertices, dtype=float), faces, np.unique(lados, axis=0), item)


def sem_linhas(grade: Grade3D) -> Grade3D:
    return replace(grade, arestas=np.empty((0, 2), dtype=np.int64))


def com_valores(grade: Grade3D, valores: np.ndarray) -> Grade3D:
    """A mesma superfície, com o valor de cada quadrilátero."""
    return replace(grade, valores=np.concatenate([valores, valores]))


def com_e_sem_valor(grade: Grade3D, valores: np.ndarray) -> list[Grade3D]:
    """A mesma superfície: as faces que têm valor e, noutra grade, as que não têm (nan)."""
    tem = np.isfinite(valores)
    if tem.all():
        return [com_valores(grade, valores)]
    return [*([com_valores(_so(grade, tem), valores[tem])] if tem.any() else []), _so(grade, ~tem)]


def _so(grade: Grade3D, quais: np.ndarray) -> Grade3D:
    """As faces de alguns dos quadriláteros, com as linhas delas quando a grade as tem."""
    dessas = de_quadrilateros(grade.vertices, grade.quadrilateros[quais], grade.item)
    return dessas if len(grade.arestas) else sem_linhas(dessas)


def suavizar(todas: list[Grade3D]) -> Superficie:
    """As que têm valores numa superfície só, com as cores a passar de uma face à outra sem degrau."""
    grades = [g for g in todas if g.valores is not None]
    antes = np.cumsum([0, *(len(g.vertices) for g in grades[:-1])])
    return superficie(np.concatenate([g.vertices for g in grades]), np.concatenate([g.quadrilateros + n for g, n in zip(grades, antes)]),
                      np.concatenate([g.valores[:len(g.valores) // 2] for g in grades]))


def soltos(cantos: np.ndarray, item: int | None) -> Grade3D:
    """A de quadriláteros dados pelos cantos, (faces, 4, 3): os cantos iguais são um vértice só."""
    vertices, numeros = np.unique(cantos.reshape(-1, 3), axis=0, return_inverse=True)
    return de_quadrilateros(vertices, numeros.reshape(-1, 4), item)


def tubo(aneis: np.ndarray, item: int | None, existem: np.ndarray | None = None) -> Grade3D:
    """A superfície entre anéis seguidos, cada um fechado em volta: `aneis` (estações, pontos em volta, 3), com a normal
    para fora quando os pontos giram no sentido anti-horário visto de jusante. `existem` (estações − 1, pontos em volta): sem as outras faces."""
    n_aneis, volta, _tres = aneis.shape
    j = np.arange(volta)
    seguinte = (j + 1) % volta
    base = (np.arange(n_aneis - 1) * volta)[:, None]
    q = np.stack([base + j, base + seguinte, base + volta + seguinte, base + volta + j], axis=-1).reshape(-1, 4)
    return de_quadrilateros(aneis.reshape(-1, 3), q if existem is None else q[existem.ravel()], item)
