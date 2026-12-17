"""A redução — DNV-RP-O501, secção 4.9, Eq. 4.50 a 4.57 (procedimento de 7 passos). Válido para o ângulo da
parte cônica α ∈ [10°, 80°] (fora disso, aviso).

1)  F(α) pelo material (Eq. 3.3 / 3.4); α = o ângulo da parede cônica com o eixo (Figura 4-3)
2)  A_t = π/(4·sin α) · (D1² − D2²)                       (4.50)
3)  A_ratio = 1 − (D2/D1)²                                 (4.51)
4)  U_p = V_m,2 = V_m,1 · (D1/D2)²                         (4.52)
5)  C2 = x se x < 1, 1 se x ≥ 1;  x = 10^6·d_p/(30·ρ_m^½)  (4.53)
6)  C_unit = 1000·3600·24·365                              (4.54)
7)  E_L,m = K·F(α)·U_p^n/(ρ_t·A_t)·A_ratio·C2·GF·10^6        [mm/ton]   (4.55)
    E_L,y = K·F(α)·U_p^n/(ρ_t·A_t)·A_ratio·C2·GF·m_p·C_unit  [mm/ano]   (4.56)
    E     = K·F(α)·U_p^n/(ρ_t·A_t)·A_ratio·C2·GF·M_p·10^3    [mm]       (4.57)

O passo 1 diz «from specified correlations (ductile)»: para os aços da Tabela 3-2 a função é a dúctil; para um
material frágil usa-se a Eq. 3.4, pela coluna «Angle dependency» do material.
"""
from __future__ import annotations

import math

from core.dnv.angulo import f_material
from core.dnv.avisos import Aviso, ErroEntrada, exigir_intervalo, exigir_positivo
from core.dnv.componentes.saidas import mm_acumulado, mm_por_ano, mm_por_ton
from core.dnv.correcao_c2 import c2 as fator_c2
from core.dnv.limites import conferir
from core.dnv.materiais import Material
from core.dnv.resultado import Resultado

ALFA_MIN_GRAUS, ALFA_MAX_GRAUS = 10.0, 80.0


def calcular(*, d1: float, d2: float, alfa_graus: float, v_m1: float, rho_m: float, d_p: float, rho_p: float,
             material: Material, k: float, gf: float, m_p: float | None = None,
             massa_p_ton: float | None = None) -> Resultado:
    d1, d2 = exigir_positivo("D1", d1), exigir_positivo("D2", d2)
    if d2 >= d1:
        raise ErroEntrada("erro.reducao_d2_maior", d1=d1, d2=d2)
    alfa_graus = exigir_intervalo("alpha", alfa_graus, 0.0, 90.0)
    if alfa_graus <= 0.0:
        raise ErroEntrada("erro.nao_positivo", nome="alpha", valor=alfa_graus)
    gf = exigir_positivo("GF", gf)
    alfa = math.radians(alfa_graus)
    f = f_material(alfa, material)                                       # passo 1
    a_t = math.pi / (4.0 * math.sin(alfa)) * (d1 ** 2 - d2 ** 2)         # 4.50
    a_ratio = 1.0 - (d2 / d1) ** 2                                       # 4.51
    u_p = exigir_positivo("V_m1", v_m1) * (d1 / d2) ** 2                 # 4.52
    c2 = fator_c2(d_p, rho_m)                                            # 4.53
    x = k * f * u_p ** material.n / (material.rho_t * a_t) * a_ratio * c2 * gf
    res = Resultado("reducao", mm_por_ton(x), mm_por_ano(x, m_p), mm_acumulado(x, massa_p_ton))
    res.anotar("F_alpha", f, "-", "3.3/3.4")
    res.anotar("A_t", a_t, "m²", "4.50")
    res.anotar("A_ratio", a_ratio, "-", "4.51")
    res.anotar("U_p", u_p, "m/s", "4.52")
    res.anotar("C2", c2, "-", "4.53")
    res.anotar("GF", gf, "-", "4.3")
    avisos: list[Aviso] = []
    if not ALFA_MIN_GRAUS <= alfa_graus <= ALFA_MAX_GRAUS:
        avisos.append(Aviso("aviso.reducao_angulo", {"valor": alfa_graus, "minimo": ALFA_MIN_GRAUS,
                                                      "maximo": ALFA_MAX_GRAUS}))
    avisos += conferir("d", d1) + conferir("d", d2) + conferir("d_p_mm", d_p * 1000.0) + conferir("rho_p", rho_p)
    avisos += conferir("rho_t", material.rho_t)
    res.avisos.extend(avisos)
    return res
