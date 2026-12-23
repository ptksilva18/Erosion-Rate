"""A curva de tubulação — DNV-RP-O501, secção 4.7, Eq. 4.28 a 4.36 (passos 1 a 10).

1)  α = arctan(1 / sqrt(2·R))                                (4.28)  R = raio de curvatura em diâmetros
2)  A = ρ_m² · tan(α) · U_p · D / (ρ_p · μ_m) = Re_D·tan α/β;  β = ρ_p / ρ_m                (4.29)
3)  γ_c = ρ_m / (ρ_p · [1.88·ln(A) − 6.04]) = 1 / (β·[1.88·ln(A) − 6.04]),  se 0 < γ_c < 0.1
    γ_c = 0.1,                                                  se γ_c > 0.1 ou γ_c ≤ 0     (4.30)
    γ = d_p / D
4)  G = γ / γ_c se γ < γ_c;  G = 1 se γ ≥ γ_c                                              (4.31)
5)  A_t = π·D² / (4·sin α) = A_pipe / sin α                                                 (4.32)
6)  F(α) pelo material (Eq. 3.3 / 3.4)
7)  C1 = 2.5 (fator de modelo/geometria)
9)  C_unit = 1000·3600·24·365                                                               (4.33)
10) E_L,m = K·F(α)·U_p^n/(ρ_t·A_t)·G·C1·GF·10^6        [mm/ton]                            (4.34)
    E_L,y = K·F(α)·U_p^n/(ρ_t·A_t)·G·C1·GF·m_p·C_unit  [mm/ano]                            (4.35)
    E     = K·F(α)·U_p^n/(ρ_t·A_t)·G·C1·GF·M_p·10^3    [mm]                                (4.36)

Sobre a Eq. 4.30: quando 1.88·ln(A) − 6.04 = 0 (A = e^(6.04/1.88)) o quociente não existe; é o limite em que
γ_c → ±∞, e a própria equação manda γ_c = 0.1 em ambos os lados (γ_c > 0.1 ou γ_c ≤ 0). Usa-se 0.1.
A curva também é a base da carcaça de duto flexível (secção 4.11) e da galeria de choke (Tabela 4-5), que trocam
C1 e as entradas geométricas — por isso C1 é parâmetro (padrão 2.5).

Sobre a Eq. 4.31: o G desconta a areia que acompanha o fluido e bate menos. Num gás leve e devagar o A fica pequeno, a Eq. 4.30 dá um γ_c
grande (0.1 abaixo de A ≈ 25) e o G divide a erosão por 8 a 50, embora o grão atravesse o tubo sem que o gás o desvie. Cinco ensaios
publicados com ar a 11, 15 e 19 m/s num cotovelo de 76.2 mm (Vieira e outros, Powder Technology 288, 2016, 339-353) mediram de 13 a 65 vezes
a erosão desta fórmula; os sete a 23 m/s ou mais, com G = 1, ficaram de 0.8 a 2.1 vezes. A conta segue a norma, e um AVISO diz isso quando G < 1 e a distância de
parada do grão passa de um diâmetro (core/dnv/parada_grao.py; D-2026-12-23-3).
"""
from __future__ import annotations

import math

from core.dnv import parada_grao
from core.dnv.angulo import f_material
from core.dnv.avisos import Aviso, exigir_positivo
from core.dnv.componentes.saidas import mm_acumulado, mm_por_ano, mm_por_ton
from core.dnv.limites import conferir
from core.dnv.materiais import Material
from core.dnv.resultado import Resultado

C1_CURVA = 2.5
GAMA_C_TETO = 0.1


def angulo_impacto(r: float) -> float:
    """Eq. 4.28 [rad]."""
    return math.atan(1.0 / math.sqrt(2.0 * exigir_positivo("R", r)))


def grupo_a(rho_m: float, alfa: float, u_p: float, d: float, rho_p: float, mu_m: float) -> float:
    """Eq. 4.29 — o grupo adimensional A."""
    return (exigir_positivo("rho_m", rho_m) ** 2 * math.tan(alfa) * exigir_positivo("U_p", u_p)
            * exigir_positivo("D", d) / (exigir_positivo("rho_p", rho_p) * exigir_positivo("mu_m", mu_m)))


def gama_critico(a: float, beta: float) -> float:
    """Eq. 4.30 — o diâmetro crítico relativo γ_c = d_p,c / D."""
    denominador = beta * (1.88 * math.log(exigir_positivo("A", a)) - 6.04)
    if denominador == 0.0:
        return GAMA_C_TETO
    gama_c = 1.0 / denominador
    if gama_c > GAMA_C_TETO or gama_c <= 0.0:
        return GAMA_C_TETO
    return gama_c


def funcao_g(gama: float, gama_c: float) -> float:
    """Eq. 4.31."""
    return gama / gama_c if gama < gama_c else 1.0


def avisos_da_correcao(g: float, d: float, *, u_p: float, rho_m: float, mu_m: float, d_p: float, rho_p: float) -> list[Aviso]:
    """O aviso de um G que desconta a areia numa curva em que o grão não acompanha o fluido (o docstring do módulo)."""
    if g >= 1.0:
        return []
    parada_d = parada_grao.distancia(rho_p, d_p, rho_m, mu_m, u_p) / d
    return [Aviso("aviso.curva_correcao_grao", {"reducao": 1.0 / g, "parada_d": parada_d})] if parada_d > 1.0 else []


def area_impacto(d: float, alfa: float) -> float:
    """Eq. 4.32 [m²]."""
    return math.pi * exigir_positivo("D", d) ** 2 / (4.0 * math.sin(alfa))


def calcular(*, d: float, r: float, u_p: float, rho_m: float, mu_m: float, d_p: float, rho_p: float,
             material: Material, k: float, gf: float, m_p: float | None = None, massa_p_ton: float | None = None,
             c1: float = C1_CURVA, componente: str = "curva", conferir_r: bool = True) -> Resultado:
    """O procedimento da secção 4.7. `k` é o K efetivo (agentes.k_efetivo); n e ρ_t são os do material."""
    d, d_p, gf = exigir_positivo("D", d), exigir_positivo("d_p", d_p), exigir_positivo("GF", gf)
    alfa = angulo_impacto(r)                                     # 4.28
    beta = exigir_positivo("rho_p", rho_p) / exigir_positivo("rho_m", rho_m)
    a = grupo_a(rho_m, alfa, u_p, d, rho_p, mu_m)                # 4.29
    gama_c = gama_critico(a, beta)                               # 4.30
    gama = d_p / d
    g = funcao_g(gama, gama_c)                                   # 4.31
    a_t = area_impacto(d, alfa)                                  # 4.32
    f = f_material(alfa, material)                               # 3.3 / 3.4
    x = k * f * u_p ** material.n / (material.rho_t * a_t) * g * c1 * gf   # [m/kg]
    res = Resultado(componente, mm_por_ton(x), mm_por_ano(x, m_p), mm_acumulado(x, massa_p_ton))
    res.anotar("alpha_graus", math.degrees(alfa), "°", "4.28")
    res.anotar("grupo_A", a, "-", "4.29")
    res.anotar("beta", beta, "-", "4.29")
    res.anotar("gama", gama, "-", "4.30")
    res.anotar("gama_c", gama_c, "-", "4.30")
    res.anotar("G", g, "-", "4.31")
    res.anotar("A_t", a_t, "m²", "4.32")
    res.anotar("F_alpha", f, "-", "3.3/3.4")
    res.anotar("C1", c1, "-", "4.7")
    res.anotar("GF", gf, "-", "4.3")
    res.anotar("U_p", u_p, "m/s", "4.6")
    avisos = conferir("d", d) + conferir("d_p_mm", d_p * 1000.0) + conferir("rho_p", rho_p)
    avisos += conferir("rho_t", material.rho_t)
    if conferir_r:
        avisos += conferir("r_curvatura", r)
    avisos += avisos_da_correcao(g, d, u_p=u_p, rho_m=rho_m, mu_m=mu_m, d_p=d_p, rho_p=rho_p)
    res.avisos.extend(avisos)
    return res
