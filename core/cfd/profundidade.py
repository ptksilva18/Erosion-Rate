"""QUANTO A PAREDE JÁ PERDEU em cada lugar: a distância de cada ponto da parede gasta à parede de projeto. Num tubo com a parede de fora paralela à de
dentro, a espessura que sobra em frente a um ponto é a de projeto menos ela, ao bit; somar o que cada face perdeu daria outro número onde a parede
gasta ficou inclinada.

A parede de projeto são os triângulos em que a diagonal corta cada face dela (as faces são planas ou quase, e as duas diagonais dão o mesmo a menos da
curvatura de uma face). O ponto mais perto de um triângulo acha-se pelas regiões dele: a face, os três lados e os três cantos (Ericson, 2005, secção
5.1.5).

QUEM PODE ESTAR PERTO: a distância não passa do que o ponto andou, e só entram as faces cuja esfera (o centro e o canto mais longe) chega até ela. Um
ponto que não andou perdeu zero.
"""
from __future__ import annotations

import numpy as np

from core.cfd.disco_erosao import Grade
from core.cfd.superficie import Superficie

BLOCO = 200                          # os pontos que se resolvem de cada vez


def medir(projeto: Superficie, pontos: np.ndarray, andou: np.ndarray) -> np.ndarray:
    """(pontos,) [m]. `andou`: a que distância da parede cada ponto está no máximo; zero para um que está nela."""
    saida, quais = np.zeros(len(pontos)), np.flatnonzero(andou > 0.0)
    if not len(quais):
        return saida
    raio = np.linalg.norm(projeto.cantos - projeto.centros[:, None], axis=2).max(axis=1)
    # as faces pela classe do tamanho delas: uma grande num canto da parede não obriga a olhar todas as pequenas em volta
    classe = np.floor(np.log2(raio)).astype(np.int64)
    menor = np.full(len(quais), np.inf)
    for c in np.unique(classe).tolist():
        faces = np.flatnonzero(classe == c)
        grade = Grade(projeto.centros[faces], float(andou.max()) + 2.0 ** (c + 1))
        for i in range(0, len(quais), BLOCO):
            bloco = quais[i:i + BLOCO]
            p, f, distancia = grade.perto(pontos[bloco])
            alcanca = distancia <= andou[bloco][p] + raio[faces[f]]
            p, f = p[alcanca], faces[f[alcanca]]
            cantos, x = projeto.cantos[f], pontos[bloco][p]
            d = np.minimum(*(ao_triangulo(x, cantos[:, 0], cantos[:, a], cantos[:, b]) for a, b in ((1, 2), (2, 3))))
            np.minimum.at(menor, i + p, d)
    if not np.all(np.isfinite(menor)):
        raise ValueError("um ponto da parede gasta longe demais da de projeto")
    saida[quais] = menor
    return saida


def ao_triangulo(x: np.ndarray, a: np.ndarray, b: np.ndarray, c: np.ndarray) -> np.ndarray:
    """A distância de cada ponto ao triângulo dele: (n,)."""
    ab, ac, ax, bx, cx = b - a, c - a, x - a, x - b, x - c
    d1, d2, d3, d4, d5, d6 = ((u * v).sum(axis=1) for u, v in ((ab, ax), (ac, ax), (ab, bx), (ac, bx), (ab, cx), (ac, cx)))
    va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2
    with np.errstate(divide="ignore", invalid="ignore"):               # as regiões que não valem para um ponto dividem por zero
        soma = va + vb + vc
        v, w = vb / soma, vc / soma
        em_ab, em_ac, em_bc = d1 / (d1 - d3), d2 / (d2 - d6), (d4 - d3) / ((d4 - d3) + (d5 - d6))
    zero, um = np.zeros_like(d1), np.ones_like(d1)
    regioes = [(d1 <= 0.0) & (d2 <= 0.0), (d3 >= 0.0) & (d4 <= d3), (d6 >= 0.0) & (d5 <= d6), (vc <= 0.0) & (d1 >= 0.0) & (d3 <= 0.0),
               (vb <= 0.0) & (d2 >= 0.0) & (d6 <= 0.0), (va <= 0.0) & (d4 - d3 >= 0.0) & (d5 - d6 >= 0.0)]
    v = np.select(regioes, [zero, um, zero, em_ab, zero, 1.0 - em_bc], v)
    w = np.select(regioes, [zero, zero, um, zero, em_ac, em_bc], w)
    return np.linalg.norm(ax - v[:, None] * ab - w[:, None] * ac, axis=1)
