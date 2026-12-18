"""A perda acumulada no tempo e a vida até a espessura admissível, a partir da taxa anual E_L,y da DNV-RP-O501.

E_L,y [mm/ano] é a perda de espessura com a vazão de areia m_p CONSTANTE (Eq. 4.35, 4.48, 4.56, 4.62, 4.22, 4.26,
4.27). Com m_p constante, a massa de areia que passa em t anos é M_p = m_p·t·(3600·24·365)/1000 [ton], e a perda
acumulada das Eq. 4.36/4.49/4.57 (E = E_L,m·M_p) fica
    E(t) = E_L,y · t                     [mm]   (t em anos)
e o tempo até consumir a espessura admissível e_adm [mm] (a sobre-espessura de erosão, dado do projeto) é
    t_vida = e_adm / E_L,y               [ano]  (E_L,y > 0; com E_L,y = 0 a perda não avança e não há vida finita)
No tubo reto a Eq. 4.22 (impressa com 2.5·10^-5) difere em 0.9 % de E_L,m × carga anual (D-2026-12-17-2, item
10): aqui entra a E_L,y que o modelo devolve, a mesma da tabela de resultados. Nada aqui muda a taxa: a geometria inicial vale o tempo todo (a norma calcula com a geometria inicial — 4.6).
"""
from __future__ import annotations

from core.dnv.avisos import exigir_nao_negativo, exigir_positivo
from core.dnv.sensibilidade import grade


def perda_acumulada(e_ly_mm_ano: float, anos: float) -> float:
    """E(t) = E_L,y · t [mm]."""
    return exigir_nao_negativo("E_L,y", e_ly_mm_ano) * exigir_nao_negativo("t", anos)


def vida_anos(espessura_admissivel_mm: float, e_ly_mm_ano: float) -> float | None:
    """t_vida = e_adm / E_L,y [ano]; None quando E_L,y = 0 (a perda não avança)."""
    e_adm = exigir_positivo("e_adm", espessura_admissivel_mm)
    taxa = exigir_nao_negativo("E_L,y", e_ly_mm_ano)
    if taxa == 0.0:
        return None
    return e_adm / taxa


def curva_perda(e_ly_mm_ano: float, horizonte_anos: float, n: int = 101) -> list[tuple[float, float]]:
    """Os pares (t [ano], E(t) [mm]) de 0 ao horizonte, na grade exata de core.dnv.sensibilidade."""
    fim = exigir_positivo("horizonte", horizonte_anos)
    return [(t, perda_acumulada(e_ly_mm_ano, t)) for t in grade(0.0, fim, n)]
