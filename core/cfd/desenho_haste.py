"""A HASTE DE UMA SONDA nos desenhos do corte (core/cfd/desenho.py, core/cfd/cena.py), no tamanho e na forma verdadeiros: core/cfd/haste.py.

NO PAPEL ela é a sombra do que está dentro do tubo. Essa parte é a interseção de dois cilindros cheios e de um semiespaço, um convexo, cujos pontos
extremos estão na borda da ponta e na linha em que a haste encontra a parede: a sombra é o fecho convexo da projeção dessas duas linhas.

EM 3D o tubo a esconde. A haste sai para fora dele FORA_D diâmetros, um comprimento esquemático, como a nota da vista diz: a análise não o tem.
"""
from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np

from core.cfd.haste import Haste
from core.geometria.malha3d import LADOS, Malha, Ponto3, vetorial
from core.geometria.primitivas import Poligono, Ponto

LADOS_NO_PAPEL = 180         # os pontos de cada uma das duas linhas
FORA_D = 0.25                # quanto a haste aparece por fora do tubo, em diâmetros dele


def na_base(haste: Haste, centro: Ponto3, t: Ponto3, pontos: np.ndarray) -> np.ndarray:
    """Os `pontos` (…, 3) do referencial da haste, no sistema da base; `centro` e `t`: o ponto da linha de centro na haste e a tangente ali."""
    y = haste.direcao(t)
    return np.array(centro) + pontos @ np.array([t, y, vetorial(t, y)])


def _em_volta(haste: Haste, lados: int) -> tuple[np.ndarray, np.ndarray]:
    """(x, z) de `lados` pontos na borda de uma seção da haste, no sentido anti-horário de quem olha contra +y."""
    phi = 2.0 * math.pi * np.arange(lados) / lados
    return haste.raio * np.sin(phi), haste.raio * np.cos(phi)


def sombra(haste: Haste, centro: Ponto3, t: Ponto3, raio: float, papel: Callable[[Ponto3], Ponto]) -> Poligono:
    """A dela num tubo de raio `raio` [m]."""
    x, z = _em_volta(haste, LADOS_NO_PAPEL)
    linhas = np.concatenate([np.stack([x, y, z], axis=1) for y in (haste.plano(x), np.sqrt(raio ** 2 - z ** 2))])
    return Poligono(tuple(fecho_convexo([papel(tuple(p)) for p in na_base(haste, centro, t, linhas).tolist()])))


def fecho_convexo(pontos: list[Ponto]) -> list[Ponto]:
    """Os cantos dele, em ordem anti-horária (o algoritmo da cadeia monótona, Andrew, 1979)."""
    em_ordem = sorted(set(pontos))

    def cadeia(lista: list[Ponto]) -> list[Ponto]:
        saida: list[Ponto] = []
        for p in lista:
            while len(saida) > 1 and _vira(saida[-2], saida[-1], p) <= 0.0:
                saida.pop()
            saida.append(p)
        return saida[:-1]

    return cadeia(em_ordem) + cadeia(em_ordem[::-1])


def _vira(a: Ponto, b: Ponto, c: Ponto) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def malhas(haste: Haste, centro: Ponto3, t: Ponto3, d: float) -> list[Malha]:
    """O lado dela, a ponta e o topo, com as faces para fora, num tubo de diâmetro `d` [m]."""
    x, z = _em_volta(haste, LADOS)
    topo = (0.5 + FORA_D) * d
    ponta, em_cima = np.stack([x, haste.plano(x), z], axis=1), np.stack([x, np.full(LADOS, topo), z], axis=1)
    k = range(LADOS)
    seguinte = [(i + 1) % LADOS for i in k]
    lado = [f for i, j in zip(k, seguinte) for f in ((i, j, LADOS + i), (j, LADOS + j, LADOS + i))]
    tampas = ((ponta, haste.ponta, [(0, 1 + j, 1 + i) for i, j in zip(k, seguinte)]), (em_cima, topo, [(0, 1 + i, 1 + j) for i, j in zip(k, seguinte)]))

    def malha(pontos: np.ndarray, faces: list[tuple[int, int, int]]) -> Malha:
        return Malha(tuple(tuple(p) for p in na_base(haste, centro, t, pontos).tolist()), tuple(faces))

    return [malha(np.concatenate([ponta, em_cima]), lado),
            *(malha(np.concatenate([[[0.0, y, 0.0]], anel]), faces) for anel, y, faces in tampas)]
