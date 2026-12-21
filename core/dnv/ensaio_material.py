"""Os parâmetros de resistência à erosão a partir de ensaio — DNV-RP-O501, Apêndice B.10.

O expoente médio (N velocidades de ensaio u_p,i em ordem, E_90 = a perda a 90°):
    n = 1/(N−1) · Σ_{i=1}^{N−1} ln[E_90(u_p,i+1) / E_90(u_p,i)] / ln[u_p,i+1 / u_p,i]
A constante, com esse n (E = a perda no ângulo em que F(α) = 1):
    K = 1/N · Σ_{i=1}^{N} E(u_p,i) / u_p,i^n
E em kg/kg (perda de massa por massa de sólidos), u em m/s. Exige N ≥ 2 e velocidades distintas.

A leitura (D-2026-12-21-6): UMA perda por velocidade serve às duas contas, a do ângulo em que F(α) = 1. O n é o mesmo em
qualquer ângulo, desde que seja um só em todas as velocidades (o F(α) cancela na razão). Num frágil, F(90°) = 1 e as duas
perdas são a mesma. Num dúctil, F(90°) = 0.6 (Eq. 3.3): a perda a 90° no lugar da certa dá o mesmo n, mas um K 40 % mais
baixo, o lado inseguro.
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
