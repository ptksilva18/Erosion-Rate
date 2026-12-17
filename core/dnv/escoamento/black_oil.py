"""O modelo black oil — DNV-RP-O501, secção 4.4.2, Tabela 4-3 e Eq. 4.12 a 4.18.

Notação: f_g = P0 · T · Z / (P · T0) é o volume real de gás por Sm³ (o termo que aparece nas Eq. 4.14, 4.17 e
4.18); r_w = WC / (1 − WC) = Q_w / Q_o (pela Eq. 4.12).

Eq. 4.12  WC  = Q_w / (Q_o + Q_w)                                                      [Sm³/Sm³]
Eq. 4.13  GOR = Q_g / Q_o                                                              [Sm³/Sm³]
Eq. 4.14  Q_m = Q_o · [1 + r_w + GOR · f_g] / (24 · 3600)                               [m³/s]
Eq. 4.15  A_pipe = π/4 · D²                                                            [m²]
Eq. 4.16  V_m = Q_m / A_pipe                                                           [m/s]
Eq. 4.17  ρ_m = [ρ_o + r_w · ρ_w + GOR · P0 · MW · 10^5 / (R · T0)] / [1 + r_w + GOR · f_g]  [kg/m³]
Eq. 4.18  μ_m = [μ_o + r_w · μ_w + GOR · f_g · μ_g] / [1 + r_w + GOR · f_g]               [kg/(m·s)]

Nota tipográfica (D-2026-12-17-2): na Eq. 4.14 a norma imprime «P_o» (índice o) no numerador do termo do gás;
nas Eq. 4.17 e 4.18 o mesmo termo aparece com P_0. «P_o» não é definido em lugar nenhum da Tabela 4-3, e o termo
só é a razão de volumes do gás (real/padrão) com a pressão padrão P0 = 1.0 bara. Usa-se P0.

As viscosidades μ_o, μ_w, μ_g entram na Eq. 4.18 mas não estão na Tabela 4-3: são entradas obrigatórias, sem
padrão. A formulação é por Sm³ de óleo: exige Q_o > 0 e WC < 1 (escoamento sem óleo → use as velocidades
superficiais diretamente).

As velocidades superficiais e as densidades de fase NÃO são saídas da norma neste modelo; são os próprios termos
das Eq. 4.14 e 4.17 separados por fase, calculados para conferir a Tabela 4-1:
    V_ls = Q_o · (1 + r_w) / (86400 · A_pipe),   V_gs = Q_o · GOR · f_g / (86400 · A_pipe)
    ρ_l  = (ρ_o + r_w · ρ_w) / (1 + r_w),        ρ_g  = P0 · MW · 10^5 / (R · T0) / f_g
    μ_l  = (μ_o + r_w · μ_w) / (1 + r_w)
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from core.dnv.avisos import ErroEntrada, exigir_intervalo, exigir_nao_negativo, exigir_positivo
from core.dnv.constantes import P0_BARA, PA_POR_BAR, R_UNIVERSAL, T0_K

SEGUNDOS_POR_DIA = 24.0 * 3600.0


def corte_agua(q_o: float, q_w: float) -> float:
    """Eq. 4.12."""
    q_o, q_w = exigir_nao_negativo("Q_o", q_o), exigir_nao_negativo("Q_w", q_w)
    if q_o + q_w <= 0.0:
        raise ErroEntrada("erro.sem_escoamento")
    return q_w / (q_o + q_w)


def razao_gas_oleo(q_o: float, q_g: float) -> float:
    """Eq. 4.13."""
    return exigir_nao_negativo("Q_g", q_g) / exigir_positivo("Q_o", q_o)


def fator_volume_gas(p_bara: float, t_k: float, z: float) -> float:
    """f_g = P0 · T · Z / (P · T0) — o termo do gás das Eq. 4.14, 4.17 e 4.18 [m³ reais / Sm³]."""
    return (P0_BARA * exigir_positivo("T", t_k) * exigir_positivo("Z", z)) / (exigir_positivo("P", p_bara) * T0_K)


def densidade_gas_padrao(mw: float) -> float:
    """P0 · MW · 10^5 / (R · T0) — o termo do gás no numerador da Eq. 4.17 [kg/Sm³]."""
    return P0_BARA * exigir_positivo("MW", mw) * PA_POR_BAR / (R_UNIVERSAL * T0_K)


def area_tubo(d: float) -> float:
    """Eq. 4.15."""
    return math.pi / 4.0 * exigir_positivo("D", d) ** 2


@dataclass(frozen=True)
class EntradaBlackOil:
    q_o: float            # vazão de óleo padrão [Sm³/d]
    wc: float             # corte de água [Sm³/Sm³]
    gor: float            # razão gás-óleo [Sm³/Sm³]
    p_bara: float         # pressão [bara]
    t_k: float            # temperatura [K]
    d: float              # diâmetro interno [m]
    mu_o: float           # viscosidade do óleo [kg/(m·s)]
    mu_w: float           # viscosidade da água [kg/(m·s)]
    mu_g: float           # viscosidade do gás [kg/(m·s)]
    rho_o: float = 800.0  # Tabela 4-3
    rho_w: float = 1000.0
    mw: float = 20.0
    z: float = 0.9


@dataclass(frozen=True)
class SaidaBlackOil:
    q_m: float     # Eq. 4.14 [m³/s]
    a_pipe: float  # Eq. 4.15 [m²]
    v_m: float     # Eq. 4.16 [m/s]
    rho_m: float   # Eq. 4.17 [kg/m³]
    mu_m: float    # Eq. 4.18 [kg/(m·s)]
    f_g: float     # P0·T·Z/(P·T0) [-]
    v_ls: float    # termo do líquido da Eq. 4.14 / A_pipe [m/s]
    v_gs: float    # termo do gás da Eq. 4.14 / A_pipe [m/s]
    rho_l: float   # termo do líquido da Eq. 4.17 [kg/m³]
    rho_g: float   # densidade real do gás [kg/m³]
    mu_l: float    # termo do líquido da Eq. 4.18 [kg/(m·s)]


def calcular(e: EntradaBlackOil) -> SaidaBlackOil:
    q_o = exigir_positivo("Q_o", e.q_o)
    wc = exigir_intervalo("WC", e.wc, 0.0, 1.0)
    if wc >= 1.0:
        raise ErroEntrada("erro.black_oil_sem_oleo")
    gor = exigir_nao_negativo("GOR", e.gor)
    r_w = wc / (1.0 - wc)
    f_g = fator_volume_gas(e.p_bara, e.t_k, e.z)
    rho_o, rho_w = exigir_positivo("rho_o", e.rho_o), exigir_positivo("rho_w", e.rho_w)
    mu_o, mu_w, mu_g = (exigir_positivo("mu_o", e.mu_o), exigir_positivo("mu_w", e.mu_w),
                        exigir_positivo("mu_g", e.mu_g))
    rho_g0 = densidade_gas_padrao(e.mw)
    volume_real = 1.0 + r_w + gor * f_g                      # m³ reais por Sm³ de óleo
    q_m = q_o * volume_real / SEGUNDOS_POR_DIA               # Eq. 4.14
    a = area_tubo(e.d)                                       # Eq. 4.15
    v_m = q_m / a                                            # Eq. 4.16
    rho_m = (rho_o + r_w * rho_w + gor * rho_g0) / volume_real        # Eq. 4.17
    mu_m = (mu_o + r_w * mu_w + gor * f_g * mu_g) / volume_real       # Eq. 4.18
    v_ls = q_o * (1.0 + r_w) / (SEGUNDOS_POR_DIA * a)
    v_gs = q_o * gor * f_g / (SEGUNDOS_POR_DIA * a)
    rho_l = (rho_o + r_w * rho_w) / (1.0 + r_w)
    rho_g = rho_g0 / f_g
    mu_l = (mu_o + r_w * mu_w) / (1.0 + r_w)
    return SaidaBlackOil(q_m, a, v_m, rho_m, mu_m, f_g, v_ls, v_gs, rho_l, rho_g, mu_l)
