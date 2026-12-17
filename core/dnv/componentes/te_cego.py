"""O tê cego — DNV-RP-O501, secção 4.8, Eq. 4.37 a 4.49.

1)  γ = d_p / D (4.37);  β = ρ_p / ρ_m (4.38);  Re_D = V_m·D / ν_m (4.39)
    β < 40:   γ_c = 0.14/β (4.40);  c = 19/ln(Re_D) se γ < γ_c, 0 se γ ≥ γ_c (4.41);  C1 = 3/β^0.3 (4.42)
    β ≥ 40:   b = [ln(Re_D/10000 + 1) + 1]^(−0.6) − 1.2;  γ_c = 0.0035·(β/40)^b;
              c = 19/ln(Re_D) se γ < γ_c,  −0.3·(1 − 1.01^(40−β)) se γ ≥ γ_c;  C1 = 1.0     (4.43)
2)  G = (γ/γ_c)^c                                                                          (4.44)
3)  A_t = π·D²/4                                                                           (4.45)
4)  C_unit = 1000·3600·24·365                                                              (4.46)
5)  E_L,m = K·U_p^n/(ρ_t·A_t)·G·C1·GF·10^6        [mm/ton]                                (4.47)
    E_L,y = K·U_p^n/(ρ_t·A_t)·G·C1·GF·m_p·C_unit  [mm/ano]                                (4.48)
    E     = K·U_p^n/(ρ_t·A_t)·G·C1·GF·M_p·10^3    [mm]                                    (4.49)

Notas tipográficas (D-2026-12-17-2):
  • o ramo da Eq. 4.43 vem rotulado «For b ≥ 40»; o ramo anterior é «For β < 40» e b só é definido DENTRO do
    ramo — a condição é β ≥ 40.
  • a Eq. 4.48 imprime m_p DUAS vezes (no numerador e depois de GF). Com m_p ao quadrado a unidade sai
    mm·kg/(ano·s), não mm/ano, e a equação deixaria de ser a 4.47 vezes a carga anual (como nas curvas, 4.35, e
    nas reduções, 4.56). Usa-se m_p UMA vez.
O tê não tem F(α) (impacto frontal na parede cega). Re_D ≤ 1 deixa 19/ln(Re_D) sem sentido (divisão por zero ou
expoente negativo fora da correlação) — recusado; o modelo é para escoamento turbulento.
"""
from __future__ import annotations

import math

from core.dnv.avisos import ErroEntrada, exigir_positivo
from core.dnv.componentes.saidas import mm_acumulado, mm_por_ano, mm_por_ton
from core.dnv.limites import conferir
from core.dnv.materiais import Material
from core.dnv.resultado import Resultado

BETA_LIMITE = 40.0


def reynolds(v_m: float, d: float, nu_m: float) -> float:
    """Eq. 4.39."""
    return exigir_positivo("V_m", v_m) * exigir_positivo("D", d) / exigir_positivo("nu_m", nu_m)


def fatores_modelo(gama: float, beta: float, re: float) -> dict[str, float]:
    """Eq. 4.40–4.43: γ_c, c, C1 (e b quando β ≥ 40)."""
    if re <= 1.0:
        raise ErroEntrada("erro.reynolds_baixo", re=re)
    if beta < BETA_LIMITE:
        gama_c = 0.14 / beta                                             # 4.40
        c = 19.0 / math.log(re) if gama < gama_c else 0.0                # 4.41
        return {"gama_c": gama_c, "c": c, "C1": 3.0 / beta ** 0.3}       # 4.42
    b = (math.log(re / 10000.0 + 1.0) + 1.0) ** (-0.6) - 1.2            # 4.43
    gama_c = 0.0035 * (beta / 40.0) ** b
    if gama < gama_c:
        c = 19.0 / math.log(re)
    else:
        c = -0.3 * (1.0 - 1.01 ** (40.0 - beta))
    return {"b": b, "gama_c": gama_c, "c": c, "C1": 1.0}


def calcular(*, d: float, v_m: float, rho_m: float, nu_m: float, d_p: float, rho_p: float, material: Material,
             k: float, gf: float, m_p: float | None = None, massa_p_ton: float | None = None) -> Resultado:
    d, d_p, gf = exigir_positivo("D", d), exigir_positivo("d_p", d_p), exigir_positivo("GF", gf)
    gama = d_p / d                                                       # 4.37
    beta = exigir_positivo("rho_p", rho_p) / exigir_positivo("rho_m", rho_m)   # 4.38
    re = reynolds(v_m, d, nu_m)                                          # 4.39
    fat = fatores_modelo(gama, beta, re)
    g = (gama / fat["gama_c"]) ** fat["c"]                               # 4.44
    a_t = math.pi * d ** 2 / 4.0                                         # 4.45
    u_p = v_m                                                            # 4.6
    x = k * u_p ** material.n / (material.rho_t * a_t) * g * fat["C1"] * gf
    res = Resultado("te_cego", mm_por_ton(x), mm_por_ano(x, m_p), mm_acumulado(x, massa_p_ton))
    res.anotar("gama", gama, "-", "4.37")
    res.anotar("beta", beta, "-", "4.38")
    res.anotar("Re_D", re, "-", "4.39")
    if "b" in fat:
        res.anotar("b", fat["b"], "-", "4.43")
    res.anotar("gama_c", fat["gama_c"], "-", "4.40" if beta < BETA_LIMITE else "4.43")
    res.anotar("c", fat["c"], "-", "4.41" if beta < BETA_LIMITE else "4.43")
    res.anotar("C1", fat["C1"], "-", "4.42" if beta < BETA_LIMITE else "4.43")
    res.anotar("G", g, "-", "4.44")
    res.anotar("A_t", a_t, "m²", "4.45")
    res.anotar("GF", gf, "-", "4.3")
    res.anotar("U_p", u_p, "m/s", "4.6")
    res.avisos.extend(conferir("d", d) + conferir("d_p_mm", d_p * 1000.0) + conferir("rho_p", rho_p)
                      + conferir("rho_t", material.rho_t))
    return res
