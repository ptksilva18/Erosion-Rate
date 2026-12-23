"""A DISTÂNCIA DE PARADA de um grão num fluido parado: quanto ele anda, solto com a velocidade do escoamento, até o arrasto o parar. É a
medida de quem manda no caminho dele (D-2026-12-23-3): um grão que anda mais que um diâmetro do tubo atravessa a curva e bate na parede;
um que para muito antes acompanha o fluido.

Com o arrasto de Putnam (1961), C_D = 24/Re_p·(1 + Re_p^(2/3)/6) até Re_p = 1000 e 0.424 daí em diante, Re_p = ρ·v·d/μ:
  até Re_p = 1000   dv/dx = −(1/τ)·(1 + a·v^(2/3)),  τ = ρ_p·d²/(18·μ),  a = (ρ·d/μ)^(2/3)/6
                    x = τ·∫₀^v dv/(1 + a·v^(2/3)) = (3·τ/a)·[v^(1/3) − arctan(√a·v^(1/3))/√a]
  acima             dv/dx = −k·v,  k = (3/4)·0.424·ρ/(ρ_p·d),  e x soma ln(Re_p/1000)/k, até Re_p = 1000
As duas formas do C_D se encontram em Re_p = 1000: 24/1000·(1 + 100/6) = 0.424.
"""
from __future__ import annotations

import math

from core.dnv.avisos import exigir_positivo

RE_NEWTON = 1000.0
CD_NEWTON = 0.424


def distancia(rho_p: float, d_p: float, rho: float, mu: float, u: float) -> float:
    """A distância até parar [m] de um grão de densidade `rho_p` e diâmetro `d_p` solto a `u` num fluido parado."""
    rho_p, d_p, u = exigir_positivo("rho_p", rho_p), exigir_positivo("d_p", d_p), exigir_positivo("U_p", u)
    rho, mu = exigir_positivo("rho_m", rho), exigir_positivo("mu_m", mu)
    newton = 0.0
    re = rho * u * d_p / mu
    if re > RE_NEWTON:
        newton = math.log(re / RE_NEWTON) * rho_p * d_p / (0.75 * CD_NEWTON * rho)
        u = RE_NEWTON * mu / (rho * d_p)
    a = (rho * d_p / mu) ** (2.0 / 3.0) / 6.0
    raiz, w = math.sqrt(a), u ** (1.0 / 3.0)
    x = raiz * w
    # x − arctan x com x pequeno perde os dígitos na subtração: a série x³/3 − x⁵/5 + x⁷/7 … até o último bit
    resto = x - math.atan(x) if x > 0.1 else math.fsum((-1) ** (k + 1) * x ** (2 * k + 1) / (2 * k + 1) for k in range(1, 9))
    return newton + 3.0 * (rho_p * d_p * d_p / (18.0 * mu)) * resto / (a * raiz)
