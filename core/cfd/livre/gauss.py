"""O GRADIENTE POR CÉLULAS, na conta do solver, para uma malha dada pelas faces (core/cfd/livre/poliedros.py):

    ∇φ = Σ_faces S_f·φ_f / V,     com φ_f interpolado em linha reta entre os centros das duas células, nas distâncias medidas na normal da face
"""
from __future__ import annotations

from functools import cached_property

import numpy as np

from core.cfd.livre.poliedros import Poliedros


class Gauss:
    def __init__(self, malha: Poliedros) -> None:
        self.malha = malha

    @cached_property
    def peso(self) -> np.ndarray:
        """O da dona na interpolação até cada face de dentro, (faces, 1)."""
        m, n = self.malha, self.malha.n_dentro
        area, centro = m.areas[:n], m.centros_das_faces[:n]
        a, b = (np.abs((area * (centro - m.centros[celula])).sum(axis=1, keepdims=True)) for celula in (m.dona[:n], m.vizinha))
        return b / (a + b)

    def nas_faces(self, nas_celulas: np.ndarray, na_borda: np.ndarray) -> np.ndarray:
        """`nas_celulas` (células, m) e `na_borda` (faces da borda, m) → o valor em cada face."""
        m, n = self.malha, self.malha.n_dentro
        dentro = self.peso * nas_celulas[m.dona[:n]] + (1.0 - self.peso) * nas_celulas[m.vizinha]
        return np.concatenate([dentro, na_borda])

    def gradiente(self, nas_celulas: np.ndarray, na_borda: np.ndarray) -> np.ndarray:
        """(células, 3, m): a segunda dimensão é a direção da derivada."""
        m, valor = self.malha, self.nas_faces(nas_celulas, na_borda)
        soma = np.stack([m.somar(m.areas[:, j:j + 1] * valor) for j in range(3)], axis=1)
        return soma / m.volumes[:, None, None]
