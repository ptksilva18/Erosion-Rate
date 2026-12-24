"""A MALHA CORTADA EM TETRAEDROS, para a conta das trajetórias saber em que célula está cada grão e o que ele encontra ali.

O CORTE. Cada célula tem seis faces de quatro pontos. Uma diagonal corta cada face em dois triângulos, e cada triângulo com o centro da célula
faz um tetraedro: doze por célula. As duas células de uma face têm de usar a mesma diagonal, senão sobra um vão entre elas: ela é a que passa
pelo ponto de menor número da face. Nenhum tetraedro se guarda: o de número 2·f + t de uma célula, com f a face (FACES_DO_HEXAEDRO) e t o
triângulo dela, sai da célula e da paridade das seis diagonais.

UM PONTO dentro de um tetraedro é x = Σ λ_i·x_i, com os quatro λ_i ≥ 0 de soma 1, e um campo dado nos quatro vértices vale ali Σ λ_i·f_i. O
vértice 0 é sempre o centro da célula, e os outros três são os do triângulo, na ordem em que a normal dele sai da célula. O tetraedro do outro
lado da face oposta ao vértice i: para i = 0 ele é o da célula vizinha; para os outros, é da mesma célula.

A PAREDE desta malha é a de triângulos: numa face curva ela passa um pouco para dentro da de verdade, como a do solver.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from core.cfd.malha_bloco import FACES_DO_HEXAEDRO, Malha, centro_das_celulas

POR_CELULA = 12
CENTRO = 8                          # o número do centro da célula entre os «cantos» dela, depois dos oito vértices
ENTRADA, SAIDA, PAREDE = -1, -2, -3 # o que há do outro lado de uma face da borda; a face k da parede é PAREDE − k
DE_MONTANTE, DE_JUSANTE, DA_PAREDE = 0, 1, 3          # as faces da célula: nas estações, e a encostada na parede do tubo no anel de fora
CELULAS_POR_VEZ = 200_000


def _cantos() -> np.ndarray:
    """(2, 12, 3): os cantos dos três vértices de fora de cada tetraedro, para cada diagonal da face dele."""
    saida = np.empty((2, POR_CELULA, 3), dtype=np.int8)
    for paridade in (0, 1):
        for f, face in enumerate(FACES_DO_HEXAEDRO):
            for t, triangulo in enumerate(((0, 1, 2), (0, 2, 3))):
                saida[paridade, 2 * f + t] = [face[(paridade + i) % 4] for i in triangulo]
    return saida


CANTOS = _cantos()


def _ao_lado() -> np.ndarray:
    """(64, 12, 3): para cada conjunto das paridades das seis faces (um bit por face), o tetraedro da mesma célula do outro lado da face oposta
    a cada um dos três vértices de fora."""
    saida = np.empty((64, POR_CELULA, 3), dtype=np.int8)
    for conjunto in range(64):
        de_quem: dict[frozenset[int], list[tuple[int, int]]] = {}
        for t in range(POR_CELULA):
            cantos = CANTOS[conjunto >> (t // 2) & 1, t]
            for i in range(3):
                de_quem.setdefault(frozenset((int(cantos[(i + 1) % 3]), int(cantos[(i + 2) % 3]))), []).append((t, i))
        for (t, i), (u, j) in de_quem.values():
            saida[conjunto, t, i], saida[conjunto, u, j] = u, t
    return saida


AO_LADO = _ao_lado()


@dataclass(frozen=True)
class Tetraedros:
    """As células na ordem do programa: os tubos, as camadas de cada um, as células da seção."""

    pontos: np.ndarray               # (p, 3) [m]
    centros: np.ndarray              # (n, 3) [m]
    celulas: np.ndarray              # (n, 8): os números dos pontos
    vizinhas: np.ndarray             # (n, 6): a célula do outro lado de cada face, ou a borda
    paridades: np.ndarray            # (n,): um bit por face, a diagonal dela
    do_outro: np.ndarray             # (n, 12): o tetraedro da célula vizinha encostado neste
    por_celula: np.ndarray           # (n, 3, 3): as linhas dão, de um vetor, quantas células ele atravessa em cada direção dela [1/m]

    def __len__(self) -> int:
        return len(self.celulas)

    def cantos(self, celula: np.ndarray, tetra: np.ndarray) -> np.ndarray:
        """(k, 3): os cantos da célula nos três vértices de fora."""
        return CANTOS[self.paridades[celula] >> (tetra // 2) & 1, tetra]


def cortar(celulas: np.ndarray, pontos: np.ndarray, borda: np.ndarray) -> Tetraedros:
    """`celulas` (n, 8), na ordem de um hexaedro; `borda` (n, 6): ENTRADA, SAIDA ou PAREDE − k nas faces da borda, 0 nas outras. ValueError
    quando uma face de dentro não tem a célula do outro lado, ou uma da borda tem."""
    n = len(celulas)
    faces = celulas[:, FACES_DO_HEXAEDRO].reshape(-1, 4)
    menor = np.argmin(faces, axis=1)
    linhas = np.arange(len(faces))
    # numa malha, o ponto de menor número e o oposto dele na face são de uma face só
    chave = faces[linhas, menor].astype(np.int64) * len(pontos) + faces[linhas, (menor + 2) % 4]
    ordem = np.argsort(chave, kind="stable")
    par = np.flatnonzero(chave[ordem][1:] == chave[ordem][:-1])
    a, b = ordem[par], ordem[par + 1]
    outra = np.full(len(faces), -1, dtype=np.int64)
    outra[a], outra[b] = b, a
    dentro = outra >= 0
    if np.any(np.diff(par) == 1) or np.any(dentro != (borda.ravel() == 0)):
        raise ValueError("a malha não fecha")
    vizinhas = np.where(dentro, outra // 6, borda.ravel()).astype(np.int32).reshape(n, 6)
    paridade = menor % 2
    paridades = (paridade.reshape(n, 6) << np.arange(6)).sum(axis=1).astype(np.uint8)
    # o vértice fora da diagonal diz que triângulo da outra célula é este
    fora = faces[linhas[:, None], (paridade[:, None] + (1, 3)) % 4]
    do_outro = np.full((len(faces), 2), -1, dtype=np.int8)
    trocado = fora[outra[dentro], 0] != fora[dentro, 0]
    do_outro[dentro] = (2 * (outra[dentro] % 6))[:, None] + np.where(trocado[:, None], (1, 0), (0, 1))
    centros, por_celula = np.empty((n, 3)), np.empty((n, 3, 3))
    for i in range(0, n, CELULAS_POR_VEZ):
        cantos = pontos[celulas[i:i + CELULAS_POR_VEZ]]
        centros[i:i + CELULAS_POR_VEZ] = centro_das_celulas(cantos)
        lados = np.stack([cantos[:, depois].mean(axis=1) - cantos[:, antes].mean(axis=1)
                          for antes, depois in (((0, 3, 7, 4), (1, 2, 6, 5)), ((0, 1, 5, 4), (3, 2, 6, 7)), ((0, 1, 2, 3), (4, 5, 6, 7)))], axis=2)
        por_celula[i:i + CELULAS_POR_VEZ] = np.linalg.inv(lados)
    return Tetraedros(pontos, centros, celulas.astype(np.int32), vizinhas, paridades, do_outro.reshape(n, POR_CELULA), por_celula)


def da_malha(malha: Malha) -> Tetraedros:
    secao, topologia = malha.secao, malha.topologia
    volta, m = secao.n_volta, secao.n_celulas
    comeco = np.cumsum([0, *(tubo.n_ao_longo for tubo in malha.tubos)])
    borda = np.zeros((m * int(comeco[-1]), 6), dtype=np.int64)
    por_camada = borda.reshape(-1, m, 6)
    por_camada[0, :, DE_MONTANTE] = ENTRADA
    por_camada[comeco[malha.n_na_linha] - 1, :, DE_JUSANTE] = SAIDA
    por_camada[:, :volta, DA_PAREDE] = PAREDE - np.arange(volta * int(comeco[-1])).reshape(-1, volta)
    fundo = volta * int(comeco[-1])                                   # a ordem de core/cfd/superficie.py
    for i, tubo in enumerate(malha.tubos):
        if tubo.cego:
            por_camada[comeco[i + 1] - 1, :, DE_JUSANTE] = PAREDE - np.arange(fundo, fundo + m)
            fundo += m
    return cortar(np.concatenate([topologia.celulas(i) for i in range(len(malha.tubos))]), malha.pontos(), borda)
