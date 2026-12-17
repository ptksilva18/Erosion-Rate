"""As propriedades da mistura — DNV-RP-O501, secção 4.4.2, Eq. 4.9 a 4.11 (médias ponderadas pelas
velocidades superficiais).

Eq. 4.9   ρ_m = (ρ_l · V_ls + ρ_g · V_gs) / (V_ls + V_gs)     [kg/m³]
Eq. 4.10  μ_m = (μ_l · V_ls + μ_g · V_gs) / (V_ls + V_gs)     [kg/(m·s)]
Eq. 4.11  ν_m = μ_m / ρ_m                                     [m²/s]

Uma fase ausente (V = 0) não entra: a sua propriedade pode ser None. Com V_ls + V_gs = 0 não há mistura e a
conta é recusada.
"""
from __future__ import annotations

from core.dnv.avisos import ErroEntrada, exigir_nao_negativo, exigir_positivo


def _ponderada(nome_l: str, valor_l: float | None, v_ls: float, nome_g: str, valor_g: float | None,
               v_gs: float) -> float:
    exigir_nao_negativo("V_ls", v_ls)
    exigir_nao_negativo("V_gs", v_gs)
    total = v_ls + v_gs
    if total <= 0.0:
        raise ErroEntrada("erro.sem_escoamento")
    soma = 0.0
    if v_ls > 0.0:
        if valor_l is None:
            raise ErroEntrada("erro.falta_propriedade", nome=nome_l)
        soma += exigir_positivo(nome_l, valor_l) * v_ls
    if v_gs > 0.0:
        if valor_g is None:
            raise ErroEntrada("erro.falta_propriedade", nome=nome_g)
        soma += exigir_positivo(nome_g, valor_g) * v_gs
    return soma / total


def densidade_mistura(rho_l: float | None, v_ls: float, rho_g: float | None, v_gs: float) -> float:
    """Eq. 4.9."""
    return _ponderada("rho_l", rho_l, v_ls, "rho_g", rho_g, v_gs)


def viscosidade_mistura(mu_l: float | None, v_ls: float, mu_g: float | None, v_gs: float) -> float:
    """Eq. 4.10."""
    return _ponderada("mu_l", mu_l, v_ls, "mu_g", mu_g, v_gs)


def viscosidade_cinematica(mu_m: float, rho_m: float) -> float:
    """Eq. 4.11."""
    return exigir_positivo("mu_m", mu_m) / exigir_positivo("rho_m", rho_m)
