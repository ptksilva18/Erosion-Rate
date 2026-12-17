"""A dependência do ângulo de impacto F(α) — DNV-RP-O501, secção 3.2.1, Eq. 3.3 (dúctil) e 3.4 (frágil).

Eq. 3.3:  F(α) = A · [sin α + B · (sin α − sin² α)]^k · [1 − exp(−C · α)],  A=0.6, B=7.2, C=20, k=0.6
Eq. 3.4:  F(α) = 2α/π
Ambas definidas para α ∈ [0, π/2] (radianos) e com F ∈ [0, 1]. Fora do domínio a conta é recusada.
"""
from __future__ import annotations

import math

from core.dnv.avisos import exigir_intervalo
from core.dnv.constantes import DUCTIL_A, DUCTIL_B, DUCTIL_C, DUCTIL_K
from core.dnv.materiais import Ductilidade, Material

MEIO_PI = math.pi / 2.0


def f_ductil(alfa: float) -> float:
    """Eq. 3.3 — α em radianos, α ∈ [0, π/2]."""
    a = exigir_intervalo("alpha", alfa, 0.0, MEIO_PI)
    s = math.sin(a)
    base = s + DUCTIL_B * (s - s * s)
    return DUCTIL_A * base ** DUCTIL_K * (1.0 - math.exp(-DUCTIL_C * a))


def f_fragil(alfa: float) -> float:
    """Eq. 3.4 — α em radianos, α ∈ [0, π/2]."""
    a = exigir_intervalo("alpha", alfa, 0.0, MEIO_PI)
    return 2.0 * a / math.pi


def f_alfa(alfa: float, ductilidade: Ductilidade) -> float:
    return f_ductil(alfa) if ductilidade is Ductilidade.DUCTIL else f_fragil(alfa)


def f_material(alfa: float, material: Material) -> float:
    """F(α) pela coluna «Angle dependency» da Tabela 3-2 do material."""
    return f_alfa(alfa, material.ductilidade)
