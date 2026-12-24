"""OS NÚMEROS SORTEADOS da conta das trajetórias: a turbulência e o ricochete.

Cada sorteio é o de um grão, e não o de uma fila: o gerador Philox 4x32-10 (Salmon, Moraes, Dror e Shaw, 2011) embaralha um CONTADOR, sem
guardar nada entre um sorteio e o seguinte. O contador é (o que se sorteia, o número da vez, a tentativa), e a chave é o número do grão. O
caminho de um grão sai então o mesmo, ao bit, seja qual for a ordem em que os grãos se calculam, os que vão junto dele e o número de
processos; e rodar a conta de novo dá o mesmo resultado.

A normal sai de dois números uniformes por Box e Muller (1958).
"""
from __future__ import annotations

import math

import numpy as np

_M0, _M1 = np.uint64(0xD2511F53), np.uint64(0xCD9E8D57)
_W0, _W1 = 0x9E3779B9, 0xBB67AE85
_BAIXO, _METADE = np.uint64(0xFFFFFFFF), np.uint64(32)
VOLTAS = 10
SEMENTE = 501                                  # a segunda palavra da chave
TURBULENCIA, RICOCHETE, FACETA, ESCOLHA = range(4)       # o que se sorteia


def philox(contador: np.ndarray, chave: np.ndarray) -> np.ndarray:
    """(4, n) palavras de 32 bits, de `contador` (4, n) e `chave` (2, n)."""
    a, b, c, d = (x.astype(np.uint64) for x in contador)
    k0, k1 = (x.astype(np.uint64) for x in chave)
    for volta in range(VOLTAS):
        if volta:
            k0, k1 = (k0 + np.uint64(_W0)) & _BAIXO, (k1 + np.uint64(_W1)) & _BAIXO
        p, q = _M0 * a, _M1 * c
        a, b, c, d = (q >> _METADE) ^ b ^ k0, q & _BAIXO, (p >> _METADE) ^ d ^ k1, p & _BAIXO
    return np.stack([a, b, c, d])


def uniformes(o_que: int, grao: np.ndarray, vez: np.ndarray, tentativa: int = 0) -> np.ndarray:
    """(4, n), entre 0 e 1 sem as pontas. `grao`: o termo da sequência que o lançou (core/cfd/injecao_areia.py)."""
    n = len(grao)
    contador = np.stack([np.full(n, o_que), vez, np.full(n, tentativa), np.zeros(n, dtype=np.int64)])
    return (philox(contador, np.stack([grao, np.full(n, SEMENTE)])) + 0.5) / 2.0 ** 32


def normais(o_que: int, grao: np.ndarray, vez: np.ndarray, tentativa: int = 0) -> np.ndarray:
    """(4, n) números da normal de média 0 e desvio padrão 1."""
    u = uniformes(o_que, grao, vez, tentativa)
    raio, angulo = np.sqrt(-2.0 * np.log(u[:2])), 2.0 * math.pi * u[2:]
    return np.concatenate([raio * np.cos(angulo), raio * np.sin(angulo)])
