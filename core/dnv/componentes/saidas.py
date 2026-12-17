"""As três saídas comuns aos modelos com a forma «E_L,m [m/kg] · fatores» (curva, tê, redução, sonda, solda).

Dado X = a perda de espessura relativa já com todos os fatores do modelo [m/kg] (ex.: na curva,
X = K·F(α)·U_p^n/(ρ_t·A_t)·G·C1·GF):
    E_L,m [mm/ton] = X · 10^6                  (Eq. 4.34, 4.47, 4.55, 4.61)
    E_L,y [mm/ano] = X · m_p · C_unit          (Eq. 4.35, 4.48, 4.56, 4.62, 4.26)
    E     [mm]     = X · M_p · 10^3            (Eq. 4.36, 4.49, 4.57; M_p em kg)
"""
from __future__ import annotations

from core.dnv.avisos import exigir_nao_negativo
from core.dnv.constantes import C_UNIT, FATOR_MM_POR_KG_M, FATOR_MM_POR_TON, KG_POR_TON


def mm_por_ton(x_m_kg: float) -> float:
    return x_m_kg * FATOR_MM_POR_TON


def mm_por_ano(x_m_kg: float, m_p: float | None) -> float | None:
    if m_p is None:
        return None
    return x_m_kg * exigir_nao_negativo("m_p", m_p) * C_UNIT


def mm_acumulado(x_m_kg: float, massa_p_ton: float | None) -> float | None:
    """M_p entra em TONELADAS (a carga total de areia) e é convertida para kg, como pede a Eq. 4.36/4.49/4.57."""
    if massa_p_ton is None:
        return None
    return x_m_kg * exigir_nao_negativo("M_p", massa_p_ton) * KG_POR_TON * FATOR_MM_POR_KG_M
