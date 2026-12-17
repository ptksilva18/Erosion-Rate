"""A galeria de choke (estilo angular) — DNV-RP-O501, secção 4.12.5, Tabela 4-5: o modelo de curva da secção 4.7
com estas entradas:
    R   — o raio da galeria [m]
    D   — a folga entre a gaiola e o corpo do choke [m]
    H   — a altura (efetiva) da galeria [m]
    A_g = 2 · H · D                                  [m²]
    U_p = ¾ · Q_m / A_g                              [m/s]   (Q_m = a vazão real [m³/s])
    C1  = 1.25
A norma valida o modelo contra CFD e poucos ensaios em escala real: precisão não melhor que um fator ±3 — o
resultado leva esse aviso sempre.

Leitura (D-2026-12-17-2): a Tabela 4-5 dá R em METROS; a Eq. 4.28 pede R em NÚMERO DE DIÂMETROS. Converte-se
R/D (com D = a folga), a única forma de a Eq. 4.28 receber um número adimensional. Os demais parâmetros do
modelo de curva (A_t pela Eq. 4.32 com D = a folga, γ = d_p/D, o GF da Tabela 4-2) seguem a secção 4.7, pois a
Tabela 4-5 não os substitui.
"""
from __future__ import annotations

from core.dnv.avisos import Aviso, exigir_positivo
from core.dnv.componentes import curva
from core.dnv.materiais import Material
from core.dnv.resultado import Resultado

C1_GALERIA = 1.25
FRACAO_VELOCIDADE = 0.75
INCERTEZA_FATOR = 3.0


def area_galeria(h: float, folga: float) -> float:
    """Tabela 4-5 — A_g = 2·H·D."""
    return 2.0 * exigir_positivo("H", h) * exigir_positivo("D", folga)


def velocidade_galeria(q_m: float, a_g: float) -> float:
    """Tabela 4-5 — U_p = ¾ · Q_m / A_g."""
    return FRACAO_VELOCIDADE * exigir_positivo("Q_m", q_m) / exigir_positivo("A_g", a_g)


def calcular(*, r_galeria: float, folga: float, h: float, q_m: float, rho_m: float, mu_m: float, d_p: float,
             rho_p: float, material: Material, k: float, gf: float, m_p: float | None = None,
             massa_p_ton: float | None = None) -> Resultado:
    folga = exigir_positivo("D", folga)
    a_g = area_galeria(h, folga)
    u_p = velocidade_galeria(q_m, a_g)
    r_diametros = exigir_positivo("R", r_galeria) / folga
    base = curva.calcular(d=folga, r=r_diametros, u_p=u_p, rho_m=rho_m, mu_m=mu_m, d_p=d_p, rho_p=rho_p,
                          material=material, k=k, gf=gf, m_p=m_p, massa_p_ton=massa_p_ton, c1=C1_GALERIA,
                          componente="choke_galeria")
    base.anotar("A_g", a_g, "m²", "Tab. 4-5")
    base.anotar("R_diametros", r_diametros, "-", "Tab. 4-5")
    base.avisos.append(Aviso("aviso.choke_incerteza", {"fator": INCERTEZA_FATOR}))
    return base
