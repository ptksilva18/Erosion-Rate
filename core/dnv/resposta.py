"""O modelo de resposta à erosão — DNV-RP-O501, Eq. 3.1/3.2 (secção 3.2.1) e Eq. 4.1 a 4.5 (secção 4.4.1).

Eq. 4.1  E_m,m = K · U_p^n · F(α)            perda de massa relativa       [kg/kg]
Eq. 4.2  E_m   = E_m,m · m_p                  taxa de perda de massa        [kg/s]
Eq. 4.3  E_L,m = E_m,m / (ρ_t · A_t)          perda de espessura relativa   [m/kg]
Eq. 4.4  E_L   = E_L,m · m_p                  taxa de perda de espessura    [m/s]
Eq. 4.5  E     = E_L,m · M_p                  perda de espessura            [m]
"""
from __future__ import annotations

from core.dnv.avisos import exigir_nao_negativo, exigir_positivo


def perda_massa_relativa(k: float, u_p: float, n: float, f_alfa: float) -> float:
    """Eq. 3.1 / 4.1 [kg/kg]."""
    exigir_positivo("K", k)
    exigir_nao_negativo("U_p", u_p)
    exigir_positivo("n", n)
    exigir_nao_negativo("F(alpha)", f_alfa)
    return k * u_p ** n * f_alfa


def taxa_perda_massa(e_mm: float, m_p: float) -> float:
    """Eq. 3.2 / 4.2 [kg/s]."""
    return exigir_nao_negativo("E_m,m", e_mm) * exigir_nao_negativo("m_p", m_p)


def perda_espessura_relativa(e_mm: float, rho_t: float, a_t: float) -> float:
    """Eq. 4.3 [m/kg]."""
    return exigir_nao_negativo("E_m,m", e_mm) / (exigir_positivo("rho_t", rho_t) * exigir_positivo("A_t", a_t))


def taxa_perda_espessura(e_lm: float, m_p: float) -> float:
    """Eq. 4.4 [m/s]."""
    return exigir_nao_negativo("E_L,m", e_lm) * exigir_nao_negativo("m_p", m_p)


def perda_espessura(e_lm: float, massa_p: float) -> float:
    """Eq. 4.5 [m]."""
    return exigir_nao_negativo("E_L,m", e_lm) * exigir_nao_negativo("M_p", massa_p)
