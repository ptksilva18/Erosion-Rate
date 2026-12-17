"""Os parâmetros de resistência à erosão a partir de ensaio — DNV-RP-O501, Apêndice B.10.

O expoente médio (N velocidades de ensaio u_p,i em ordem, E_90 = perda medida a F(α) = 1):
    n = 1/(N−1) · Σ_{i=1}^{N−1} ln[E_90(u_p,i+1) / E_90(u_p,i)] / ln[u_p,i+1 / u_p,i]
A constante, com esse n:
    K = 1/N · Σ_{i=1}^{N} E(u_p,i) / u_p,i^n
E em kg/kg (perda de massa por massa de sólidos), u em m/s. Exige N ≥ 2 e velocidades distintas.
"""
from __future__ import annotations

import math
from collections.abc import Sequence

from core.dnv.avisos import ErroEntrada, exigir_positivo


def expoente_n(velocidades: Sequence[float], perdas: Sequence[float]) -> float:
    _conferir(velocidades, perdas)
    soma = 0.0
    for i in range(len(velocidades) - 1):
        soma += (math.log(perdas[i + 1] / perdas[i]) / math.log(velocidades[i + 1] / velocidades[i]))
    return soma / (len(velocidades) - 1)


def constante_k(velocidades: Sequence[float], perdas: Sequence[float], n: float) -> float:
    _conferir(velocidades, perdas)
    return sum(e / u ** n for u, e in zip(velocidades, perdas)) / len(velocidades)


def ajustar(velocidades: Sequence[float], perdas: Sequence[float]) -> tuple[float, float]:
    """(K, n) pelo Apêndice B.10."""
    n = expoente_n(velocidades, perdas)
    return constante_k(velocidades, perdas, n), n


def _conferir(velocidades: Sequence[float], perdas: Sequence[float]) -> None:
    if len(velocidades) != len(perdas):
        raise ErroEntrada("erro.ensaio_tamanhos", n_u=len(velocidades), n_e=len(perdas))
    if len(velocidades) < 2:
        raise ErroEntrada("erro.ensaio_poucos", n=len(velocidades))
    for u in velocidades:
        exigir_positivo("u_p", u)
    for e in perdas:
        exigir_positivo("E_90", e)
    if len(set(velocidades)) != len(velocidades):
        raise ErroEntrada("erro.ensaio_velocidades_repetidas")
