"""CÉLULAS DE SEIS FACES DE QUATRO PONTOS, dadas pelos oito pontos de cada uma na ordem do solver (core/cfd/malha_bloco.FACES_DO_HEXAEDRO): quem encosta
em quem, e o que fica do outro lado de cada célula.
"""
from __future__ import annotations

import numpy as np

from core.cfd.malha_bloco import FACES_DO_HEXAEDRO

FACE_OPOSTA = np.array((1, 0, 4, 5, 2, 3))                                  # a do outro lado da célula
_ATRAVESSA = {0: (4, 5, 6, 7, 0, 1, 2, 3), 2: (3, 2, 1, 0, 7, 6, 5, 4), 3: (1, 0, 3, 2, 5, 4, 7, 6)}
PONTA_OPOSTA = np.array([_ATRAVESSA[min(f, int(FACE_OPOSTA[f]))] for f in range(6)])      # (6, 8): a outra ponta da aresta que vai de uma face à oposta


def outro_lado(faces: np.ndarray, n_pontos: int) -> tuple[np.ndarray, np.ndarray]:
    """`faces` (f, 4): as de todas as células, cada face de dentro duas vezes. Devolve (as faces, nos pares, de menor número primeiro; as que lhes
    correspondem). ValueError quando três delas são a mesma."""
    menor = np.argmin(faces, axis=1)
    linhas = np.arange(len(faces))
    # numa malha, o ponto de menor número e o oposto dele na face são de uma face só
    chave = faces[linhas, menor].astype(np.int64) * n_pontos + faces[linhas, (menor + 2) % 4]
    ordem = np.argsort(chave, kind="stable")
    par = np.flatnonzero(chave[ordem][1:] == chave[ordem][:-1])
    if np.any(np.diff(par) == 1):
        raise ValueError("a malha não fecha")
    return ordem[par], ordem[par + 1]


def vizinhas(celulas: np.ndarray, n_pontos: int) -> np.ndarray:
    """(n, 6): a célula do outro lado de cada face, −1 na borda."""
    a, b = outro_lado(celulas[:, FACES_DO_HEXAEDRO].reshape(-1, 4), n_pontos)
    saida = np.full(6 * len(celulas), -1, dtype=np.int64)
    saida[a], saida[b] = b // 6, a // 6
    return saida.reshape(-1, 6)
