"""A junta soldada com reforço interno — DNV-RP-O501, secção 4.6, Eq. 4.23 a 4.27. A geometria é a inicial da
solda (a mudança dela ao erodir não é considerada).

Lado de face para o escoamento (procedimento de 5 passos):
1)  α = o ângulo entre a solda e o escoamento; desconhecido → α = 60° (conservador)
2)  F(α) (Figura 3-2 — a função do material, Eq. 3.3 / 3.4)
3)  A_t = π·D²/(4·sin α) = A_pipe / sin α                         (4.23)
    C_unit = 1000·3600·24·365                                     (4.24)
4)  C2 = x se x < 1, 1 se x ≥ 1;  x = 10^6·d_p/(30·ρ_m^½)          (4.25)
5)  E_L,y = K·F(α)·U_p^n · sin(α)/(ρ_t·A_pipe) · C2 · C_unit · m_p  [mm/ano]   (4.26)   K=2.0E-09, n=2.6

Lado a jusante (a turbulência do desprendimento de vórtices), h = altura da solda [m]:
    E_L,y = 3.3·10^-2 · (7.5·10^-4 + h) · U_p^2.6 · D^-2 · m_p          [mm/ano]   (4.27)

A secção 4.6 dá só a forma anual. A forma por tonelada sai da mesma equação dividida pela carga anual
(m_p · 3600·24·365/1000 ton/ano) — é a relação das Eq. 4.3/4.4 — e é anotada como derivada. A erosão na face da
solda arredonda o cordão e normalmente não limita a integridade (a norma o diz); a de jusante é a que conta.
A Eq. 4.26 fixa K = 2.0E-09 e n = 2.6 (aço); com outro material, aviso. Com o material do usuário, o aviso é outro: ele
pode ser um aço ensaiado, e quem sabe é o usuário.
"""
from __future__ import annotations

import math

from core.dnv.angulo import f_material
from core.dnv.avisos import Aviso, exigir_intervalo, exigir_nao_negativo, exigir_positivo
from core.dnv.componentes.saidas import mm_acumulado, mm_por_ano, mm_por_ton
from core.dnv.constantes import KG_POR_TON, SEGUNDOS_POR_ANO
from core.dnv.correcao_c2 import c2 as fator_c2
from core.dnv.limites import conferir
from core.dnv.materiais import Grupo, Material, e_aco
from core.dnv.resultado import Resultado

ALFA_PADRAO_GRAUS = 60.0
COEF_4_27 = 3.3e-02
H0_4_27 = 7.5e-04
EXPOENTE_4_27 = 2.6


def face(*, d: float, u_p: float, rho_m: float, d_p: float, material: Material, k: float,
         alfa_graus: float | None = None, m_p: float | None = None, massa_p_ton: float | None = None) -> Resultado:
    """O lado de face (Eq. 4.23–4.26). alfa_graus None → 60° (passo 1)."""
    d = exigir_positivo("D", d)
    usado = ALFA_PADRAO_GRAUS if alfa_graus is None else alfa_graus
    usado = exigir_intervalo("alpha", usado, 0.0, 90.0)
    if usado <= 0.0:
        exigir_positivo("alpha", usado)
    alfa = math.radians(usado)
    f = f_material(alfa, material)                                       # passo 2
    a_pipe = math.pi * d ** 2 / 4.0
    a_t = a_pipe / math.sin(alfa)                                        # 4.23
    c2 = fator_c2(d_p, rho_m)                                            # 4.25
    x = k * f * exigir_nao_negativo("U_p", u_p) ** material.n * math.sin(alfa) / (material.rho_t * a_pipe) * c2
    res = Resultado("solda_face", mm_por_ton(x), mm_por_ano(x, m_p), mm_acumulado(x, massa_p_ton))
    res.anotar("alpha_graus", usado, "°", "4.6 passo 1")
    res.anotar("F_alpha", f, "-", "3.3/3.4")
    res.anotar("A_t", a_t, "m²", "4.23")
    res.anotar("C2", c2, "-", "4.25")
    res.anotar("U_p", u_p, "m/s", "4.6")
    avisos: list[Aviso] = []
    if alfa_graus is None:
        avisos.append(Aviso("aviso.solda_angulo_padrao", {"valor": ALFA_PADRAO_GRAUS}))
    if material.grupo is Grupo.USUARIO:   # o programa não sabe se o material do usuário é um aço
        avisos.append(Aviso("aviso.modelo_so_aco_usuario", {}))
    elif not e_aco(material):
        avisos.append(Aviso("aviso.modelo_so_aco", {"material": material.chave}))
    avisos += conferir("d", d) + conferir("d_p_mm", d_p * 1000.0) + conferir("rho_t", material.rho_t)
    res.avisos.extend(avisos)
    return res


def jusante(*, d: float, h: float, u_p: float, m_p: float | None = None,
            massa_p_ton: float | None = None) -> Resultado:
    """O lado a jusante (Eq. 4.27)."""
    d, h, u_p = exigir_positivo("D", d), exigir_nao_negativo("h", h), exigir_nao_negativo("U_p", u_p)
    por_kg_s = COEF_4_27 * (H0_4_27 + h) * u_p ** EXPOENTE_4_27 * d ** -2     # [mm/ano por kg/s]
    e_lm = por_kg_s / (SEGUNDOS_POR_ANO / KG_POR_TON)                         # derivada [mm/ton]
    e_ly = None if m_p is None else por_kg_s * exigir_nao_negativo("m_p", m_p)  # 4.27
    e = None if massa_p_ton is None else e_lm * exigir_nao_negativo("M_p", massa_p_ton)
    res = Resultado("solda_jusante", e_lm, e_ly, e)
    res.anotar("h", h, "m", "4.27")
    res.anotar("U_p", u_p, "m/s", "4.6")
    res.avisos.extend(conferir("d", d))
    return res
