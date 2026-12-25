"""AS MEDIDAS DE QUALIDADE de uma malha dada pelas faces (core/cfd/livre/poliedros.py), na conta do verificador do solver, para o programa as ter sem o
abrir:

    não ortogonalidade     o ângulo entre a normal da face e a reta que liga os centros das duas células dela
    distorção              quanto essa reta passa ao lado do centro da face, em partes do tamanho dela na direção do desvio
Numa face da borda não há a segunda célula: a reta é a perpendicular à face que sai do centro da célula.
"""
from __future__ import annotations

import numpy as np

from core.cfd.livre.poliedros import Poliedros

MINUSCULO = 1.0e-150


def nao_ortogonalidade(malha: Poliedros) -> np.ndarray:
    """A de cada face de dentro [°]."""
    n = malha.n_dentro
    d = malha.centros[malha.vizinha] - malha.centros[malha.dona[:n]]
    area = malha.areas[:n]
    cosseno = (d * area).sum(axis=1) / (np.linalg.norm(d, axis=1) * np.linalg.norm(area, axis=1))
    return np.degrees(np.arccos(np.clip(cosseno, -1.0, 1.0)))


def distorcao(malha: Poliedros) -> np.ndarray:
    """A de cada face, as de dentro primeiro."""
    n, area, centro = malha.n_dentro, malha.areas, malha.centros_das_faces
    ate = centro - malha.centros[malha.dona]
    d = np.empty_like(ate)
    d[:n] = malha.centros[malha.vizinha] - malha.centros[malha.dona[:n]]
    normal = area[n:] / np.linalg.norm(area[n:], axis=1, keepdims=True)
    d[n:] = normal * (normal * ate[n:]).sum(axis=1, keepdims=True)
    desvio = ate - ((area * ate).sum(axis=1) / ((area * d).sum(axis=1) + MINUSCULO))[:, None] * d
    modulo = np.linalg.norm(desvio, axis=1)
    direcao = desvio / (modulo + MINUSCULO)[:, None]
    da_face = np.repeat(np.arange(malha.n_faces), malha.lados)
    nos_cantos = np.abs((direcao[da_face] * (malha.pontos[malha.das_faces] - centro[da_face])).sum(axis=1))
    tamanho = np.where(np.arange(malha.n_faces) < n, 0.2, 0.4) * np.linalg.norm(d, axis=1)
    return modulo / (np.maximum(tamanho, np.maximum.reduceat(nos_cantos, malha.inicio[:-1])) + MINUSCULO)
