"""O tubo reto e liso de aço — DNV-RP-O501, secção 4.5, Eq. 4.21 e 4.22 (escoamento turbulento).

Eq. 4.21  E_L,m = 8.0·10^-10 · U_p^2.6 · D^-2          [mm/ton]
Eq. 4.22  E_L,y = 2.5·10^-5  · U_p^2.6 · D^-2 · m_p    [mm/ano]   (U_p em m/s, D em m, m_p em kg/s)

As duas equações vão como a norma as imprime. Nota: 8.0·10^-10 · (3600·24·365/1000) = 2.52288·10^-5, que a
norma arredonda para 2.5·10^-5 na Eq. 4.22 — por isso E_L,y difere de E_L,m × (carga anual) em 0.9 %. O
resultado anota as duas formas; a de referência para o anual é a Eq. 4.22, como impressa.
A correlação independe da densidade, da viscosidade e do tamanho de partícula (a norma o diz). Foi estabelecida
para tubo vertical; vale, conservadoramente, para horizontal com areia dispersa.
A perda acumulada E [mm] não é dada pela secção 4.5; ela é E_L,m [mm/ton] × M_p [ton] (Eq. 4.5).
"""
from __future__ import annotations

from core.dnv.avisos import exigir_nao_negativo, exigir_positivo
from core.dnv.constantes import KG_POR_TON, SEGUNDOS_POR_ANO
from core.dnv.limites import conferir
from core.dnv.resultado import Resultado

COEF_4_21 = 8.0e-10
COEF_4_22 = 2.5e-05
EXPOENTE = 2.6


def calcular(*, d: float, u_p: float, m_p: float | None = None, massa_p_ton: float | None = None) -> Resultado:
    d, u_p = exigir_positivo("D", d), exigir_nao_negativo("U_p", u_p)
    e_lm = COEF_4_21 * u_p ** EXPOENTE * d ** -2                                    # 4.21
    e_ly = None if m_p is None else COEF_4_22 * u_p ** EXPOENTE * d ** -2 * exigir_nao_negativo("m_p", m_p)  # 4.22
    e = None if massa_p_ton is None else e_lm * exigir_nao_negativo("M_p", massa_p_ton)    # 4.5
    res = Resultado("tubo_reto", e_lm, e_ly, e)
    res.anotar("U_p", u_p, "m/s", "4.6")
    if m_p is not None:
        res.anotar("E_Lm_x_carga_anual", e_lm * m_p * SEGUNDOS_POR_ANO / KG_POR_TON, "mm/ano", "4.21")
    res.avisos.extend(conferir("d", d))
    return res
