"""O desenho do tubo reto e liso — DNV-RP-O501, secção 4.5. A correlação (Eq. 4.21/4.22) usa só D e U_p e dá a
perda média da parede: não há ponto de impacto a marcar. O comprimento (4·D) é esquemático.
"""
from __future__ import annotations

from core.geometria.primitivas import Desenho
from core.geometria.trechos import COMPRIMENTO_ESQUEMATICO_D, cota_diametro_vertical, seta_horizontal, trecho_horizontal


def desenhar(d: float) -> Desenho:
    comp = COMPRIMENTO_ESQUEMATICO_D * d
    des = Desenho("tubo_reto")
    trecho_horizontal(des, -comp, comp, 0.0, d)
    seta_horizontal(des, -comp, 0.0, d)
    cota_diametro_vertical(des, 0.0, 0.0, d, "des.cota.d", d)
    des.anotar("des.leg.d", d, "m", "4.21")
    des.notas.append("des.nota.esquematico")
    return des
