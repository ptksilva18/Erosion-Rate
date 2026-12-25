"""O PASSO DA CARCAÇA AO LONGO DO DUTO, de uma tira à seguinte na linha de centro. Sem uma tabela é o da tira. Com ela é o que o usuário dá em cada lugar, do
fabricante ou de uma análise estrutural feita fora: entre dois pontos muda em linha reta, e antes do primeiro e depois do último fica como neles.

QUANTAS TIRAS há de um lugar a outro é N(s) = ∫ ds/P(s), e em cada pedaço, em que P = P_i + b·x com x = s − s_i,
    N − N_i = ln(1 + b·x/P_i)/b,         x = P_i·(e^(b·(N − N_i)) − 1)/b         (com b = 0, N − N_i = x/P_i)

A HÉLICE acompanha o passo: no corte normal à tira, que é rígida, x mede-se com o seno do ângulo dela com o eixo do duto,
    sen φ = π·D_m/√((π·D_m)² + (E·P)²)        com D_m o diâmetro médio da camada e E as entradas
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from functools import cached_property

import numpy as np

MM = 1.0e-3


@dataclass(frozen=True)
class Passo:
    nominal: float                                      # o da tira [mm]
    entradas: int
    d_medio: float                                      # [mm]
    pontos: tuple[tuple[float, float], ...] = ()        # (o s na linha de centro do domínio [m], o passo [mm]), com o s a crescer

    @cached_property
    def _tabela(self) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """(o s de cada ponto, o passo nele, quanto o passo cresce por metro a partir dele, as tiras até ele): o último pedaço não acaba [m]."""
        s, p = np.array(self.pontos or ((0.0, self.nominal),), dtype=float).T
        p = p * MM
        cresce = np.append(np.diff(p) / np.diff(s), 0.0)
        tiras = np.append(0.0, np.cumsum([_quantas(x, a, b) for x, a, b in zip(np.diff(s), p, cresce)]))
        return s, p, cresce, tiras

    def em(self, s: np.ndarray | float) -> np.ndarray:
        """O passo em cada s [m]."""
        lugares, p, _cresce, _tiras = self._tabela
        return np.interp(s, lugares, p)

    def seno(self, s: np.ndarray | float) -> np.ndarray:
        """sen φ em cada s."""
        em_volta = math.pi * self.d_medio * MM
        return em_volta / np.hypot(em_volta, self.entradas * self.em(s))

    def tiras(self, s: np.ndarray | float) -> np.ndarray:
        """N em cada s, contado do primeiro ponto da tabela."""
        lugares, p, cresce, tiras = self._tabela
        s = np.asarray(s, dtype=float)
        i = np.clip(np.searchsorted(lugares, s, side="right") - 1, 0, len(lugares) - 1)
        x = s - lugares[i]
        return tiras[i] + np.where(x < 0.0, x / p[i], _quantas(np.maximum(x, 0.0), p[i], cresce[i]))

    def s(self, tiras: np.ndarray | float) -> np.ndarray:
        """O inverso de `tiras` [m]."""
        lugares, p, cresce, ate = self._tabela
        n = np.asarray(tiras, dtype=float)
        i = np.clip(np.searchsorted(ate, n, side="right") - 1, 0, len(ate) - 1)
        x, b = n - ate[i], cresce[i]
        curvo = (b != 0.0) & (x > 0.0)
        return lugares[i] + p[i] * np.where(curvo, np.expm1(b * x) / np.where(curvo, b, 1.0), x)


def _quantas(x: np.ndarray | float, p: np.ndarray | float, cresce: np.ndarray | float) -> np.ndarray:
    """N − N_i do docstring do módulo."""
    reto = np.asarray(cresce) == 0.0
    b = np.where(reto, 1.0, cresce)
    return np.where(reto, np.asarray(x) / p, np.log1p(b * np.asarray(x) / p) / b)
