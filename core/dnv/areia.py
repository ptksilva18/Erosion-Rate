"""A carga de areia — DNV-RP-O501, secção 4.4.3, Eq. 4.19 e 4.20, e as unidades alternativas do texto.

Eq. 4.19  m_p = m_m · ppmW · 10^-6                  [kg/s]  (ppm em massa; m_m = vazão mássica total)
Eq. 4.20  m_p = ρ_p · (m_m / ρ_m) · ppmV · 10^-6    [kg/s]  (ppm em volume; m_m/ρ_m = Q_m, a vazão real)

O texto da 4.4.3 admite também g/s e ton/ano. O ppmV muda com a pressão e a temperatura (a norma avisa): ele
tem de estar referido à condição em que a vazão real foi calculada. A norma recomenda calcular E_L,m [mm/ton]
e multiplicar pela carga de areia — os modelos daqui devolvem sempre o E_L,m, e o anual só quando há m_p.
"""
from __future__ import annotations

from enum import Enum

from core.dnv.avisos import exigir_nao_negativo, exigir_positivo
from core.dnv.constantes import KG_POR_TON, PPM, SEGUNDOS_POR_ANO


class UnidadeAreia(str, Enum):
    KG_S = "kg_s"
    G_S = "g_s"
    TON_ANO = "ton_ano"
    PPMW = "ppmw"
    PPMV = "ppmv"


CHAVES = tuple(u.value for u in UnidadeAreia)


def de_ppmw(m_m: float, ppmw: float) -> float:
    """Eq. 4.19 — m_m [kg/s] é a vazão mássica total da mistura."""
    return exigir_nao_negativo("m_m", m_m) * exigir_nao_negativo("ppmW", ppmw) * PPM


def de_ppmv(rho_p: float, m_m: float, rho_m: float, ppmv: float) -> float:
    """Eq. 4.20."""
    return (exigir_positivo("rho_p", rho_p) * exigir_nao_negativo("m_m", m_m) / exigir_positivo("rho_m", rho_m)
            * exigir_nao_negativo("ppmV", ppmv) * PPM)


def de_g_s(g_s: float) -> float:
    return exigir_nao_negativo("g/s", g_s) / 1000.0


def de_ton_ano(ton_ano: float) -> float:
    return exigir_nao_negativo("ton/ano", ton_ano) * KG_POR_TON / SEGUNDOS_POR_ANO


def para_ton_ano(m_p: float) -> float:
    return exigir_nao_negativo("m_p", m_p) * SEGUNDOS_POR_ANO / KG_POR_TON


def vazao_areia(unidade: UnidadeAreia | str, valor: float, *, rho_p: float, rho_m: float, q_m: float) -> float:
    """m_p [kg/s] a partir da carga na unidade escolhida. q_m = vazão real da mistura [m³/s]
    (m_m = ρ_m · q_m nas Eq. 4.19 e 4.20)."""
    u = UnidadeAreia(unidade)
    if u is UnidadeAreia.KG_S:
        return exigir_nao_negativo("m_p", valor)
    if u is UnidadeAreia.G_S:
        return de_g_s(valor)
    if u is UnidadeAreia.TON_ANO:
        return de_ton_ano(valor)
    m_m = exigir_positivo("rho_m", rho_m) * exigir_nao_negativo("Q_m", q_m)
    if u is UnidadeAreia.PPMW:
        return de_ppmw(m_m, valor)
    return de_ppmv(rho_p, m_m, rho_m, valor)


def ppmv_equivalente(m_p: float, rho_p: float, q_m: float) -> float | None:
    """A concentração volumétrica que m_p representa na vazão real q_m (para conferir o limite de 500 ppmV da
    Tabela 4-1): ppmV = m_p / (ρ_p · Q_m) · 10^6 — a Eq. 4.20 invertida. None se Q_m = 0."""
    if q_m <= 0.0:
        return None
    return exigir_nao_negativo("m_p", m_p) / (exigir_positivo("rho_p", rho_p) * q_m) / PPM
