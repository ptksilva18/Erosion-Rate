"""O fator de correção de tamanho de partícula e densidade do fluido C2 — DNV-RP-O501, Eq. 4.25 (solda),
4.53 (redução) e 4.59 (sonda intrusiva); as três têm a mesma forma:

    x = 10^6 · d_p / (30 · ρ_m^(1/2))
    C2 = x   se x < 1
    C2 = 1   se x ≥ 1

com d_p em metros (10^6 · d_p = d_p em µm) e ρ_m em kg/m³.
"""
from __future__ import annotations

import math

from core.dnv.avisos import exigir_positivo


def grupo_c2(d_p: float, rho_m: float) -> float:
    """O argumento x das Eq. 4.25 / 4.53 / 4.59."""
    return 1.0e6 * exigir_positivo("d_p", d_p) / (30.0 * math.sqrt(exigir_positivo("rho_m", rho_m)))


def c2(d_p: float, rho_m: float) -> float:
    """Eq. 4.25 / 4.53 / 4.59 [-]."""
    x = grupo_c2(d_p, rho_m)
    return x if x < 1.0 else 1.0
