"""A sonda intrusiva de erosão — DNV-RP-O501, secção 4.10, Eq. 4.58 a 4.63. Válido para o ângulo da superfície
da sonda entre 10° e 90° (típico 45° ± 15°); supõe areia distribuída homogeneamente na secção do tubo.

1)  A_t = π/4 · D² · 1/sin(α)                                   (4.58)
2)  F(α) pela curva de correlação, OU conservadoramente F(α) = 1 (a norma dá as duas opções)
3)  C2 = x se x < 1, 1 se x ≥ 1;  x = 10^6·d_p/(30·ρ_m^½)        (4.59)
4)  C_unit = 1000·3600·24·365                                   (4.60)
5)  E_L,m = K·U_p^n·F(α)/(A_t·ρ_t) · C2 · 10^6        [mm/ton]   (4.61)
    E_L,y = K·U_p^n·F(α)/(A_t·ρ_t) · C2 · m_p · C_unit [mm/ano]  (4.62)

A vazão de areia a partir da erosão medida pela sonda (inversa):
    m_p = E_L,measured / (E_L,m · C_unit');   C_unit' = 3600·24·365/1000 (impresso 3.15·10^4)   (4.63)
A norma avisa: não usar a inversa com V_m < 5 m/s (incerteza da distribuição da areia).
"""
from __future__ import annotations

import math

from core.dnv.angulo import f_material
from core.dnv.avisos import Aviso, exigir_intervalo, exigir_nao_negativo, exigir_positivo
from core.dnv.componentes.saidas import mm_acumulado, mm_por_ano, mm_por_ton
from core.dnv.constantes import C_UNIT_SONDA
from core.dnv.correcao_c2 import c2 as fator_c2
from core.dnv.limites import conferir
from core.dnv.materiais import Material
from core.dnv.resultado import Resultado

ALFA_MIN_GRAUS, ALFA_MAX_GRAUS = 10.0, 90.0
V_MIN_INVERSA = 5.0


def calcular(*, d: float, alfa_graus: float, u_p: float, rho_m: float, d_p: float, material: Material, k: float,
             f_conservador: bool = False, m_p: float | None = None,
             massa_p_ton: float | None = None) -> Resultado:
    d = exigir_positivo("D", d)
    alfa_graus = exigir_intervalo("alpha", alfa_graus, 0.0, 90.0)
    exigir_positivo("alpha", alfa_graus)
    alfa = math.radians(alfa_graus)
    a_t = math.pi / 4.0 * d ** 2 / math.sin(alfa)                       # 4.58
    f = 1.0 if f_conservador else f_material(alfa, material)            # passo 2
    c2 = fator_c2(d_p, rho_m)                                            # 4.59
    x = k * exigir_nao_negativo("U_p", u_p) ** material.n * f / (a_t * material.rho_t) * c2
    res = Resultado("sonda", mm_por_ton(x), mm_por_ano(x, m_p), mm_acumulado(x, massa_p_ton))
    res.anotar("A_t", a_t, "m²", "4.58")
    res.anotar("F_alpha", f, "-", "4.10 passo 2")
    res.anotar("C2", c2, "-", "4.59")
    res.anotar("U_p", u_p, "m/s", "4.6")
    avisos: list[Aviso] = []
    if alfa_graus < ALFA_MIN_GRAUS:
        avisos.append(Aviso("aviso.sonda_angulo", {"valor": alfa_graus, "minimo": ALFA_MIN_GRAUS,
                                                    "maximo": ALFA_MAX_GRAUS}))
    avisos += conferir("d", d) + conferir("d_p_mm", d_p * 1000.0) + conferir("rho_t", material.rho_t)
    res.avisos.extend(avisos)
    return res


def vazao_areia_medida(e_l_medida_mm_ano: float, e_lm_mm_ton: float, v_m: float) -> tuple[float, list[Aviso]]:
    """Eq. 4.63 — m_p [kg/s] a partir da erosão medida pela sonda [mm/ano] e do E_L,m do modelo [mm/ton]."""
    m_p = exigir_nao_negativo("E_L,measured", e_l_medida_mm_ano) / (
        exigir_positivo("E_L,m", e_lm_mm_ton) * C_UNIT_SONDA)
    avisos = []
    if v_m < V_MIN_INVERSA:
        avisos.append(Aviso("aviso.sonda_inversa_v_baixa", {"valor": v_m, "minimo": V_MIN_INVERSA}))
    return m_p, avisos
