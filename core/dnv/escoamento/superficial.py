"""As velocidades superficiais e a velocidade de impacto — DNV-RP-O501, secção 4.4.2, Eq. 4.6 a 4.8.

Eq. 4.6  U_p = V_m = V_ls + V_gs                 [m/s]  (salvo indicação em contrário no modelo)
Eq. 4.7  V_ls = 4 · m_l / (ρ_l · π · D²)         [m/s]
Eq. 4.8  V_gs = 4 · m_g / (ρ_g · π · D²)         [m/s]
"""
from __future__ import annotations

import math

from core.dnv.avisos import exigir_nao_negativo, exigir_positivo


def v_ls_de_vazao_massica(m_l: float, rho_l: float, d: float) -> float:
    """Eq. 4.7."""
    return 4.0 * exigir_nao_negativo("m_l", m_l) / (exigir_positivo("rho_l", rho_l) * math.pi
                                                     * exigir_positivo("D", d) ** 2)


def v_gs_de_vazao_massica(m_g: float, rho_g: float, d: float) -> float:
    """Eq. 4.8."""
    return 4.0 * exigir_nao_negativo("m_g", m_g) / (exigir_positivo("rho_g", rho_g) * math.pi
                                                     * exigir_positivo("D", d) ** 2)


def velocidade_mistura(v_ls: float, v_gs: float) -> float:
    """Eq. 4.6 — V_m = V_ls + V_gs (= U_p)."""
    return exigir_nao_negativo("V_ls", v_ls) + exigir_nao_negativo("V_gs", v_gs)
