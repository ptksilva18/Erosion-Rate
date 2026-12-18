"""O desenho da sonda intrusiva — DNV-RP-O501, secção 4.10, Figura 4-4 (montagem na parede). A face do elemento
faz o ângulo α com a direção do escoamento; é a superfície exposta (A_t = π·D²/(4·sin α), Eq. 4.58). O tamanho
do elemento (a face com D/4 e a espessura D/10) é esquemático, sem cota; D e α estão em escala.
"""
from __future__ import annotations

import math

from core.geometria.primitivas import CotaAngulo, Desenho, Linha, Marca, Poligono
from core.geometria.trechos import COMPRIMENTO_ESQUEMATICO_D, cota_diametro_vertical, seta_horizontal, trecho_horizontal

FACE_D = 0.25
ESPESSURA_D = 0.10


def desenhar(d: float, alfa_graus: float, f_conservador: bool) -> Desenho:
    alfa = math.radians(alfa_graus)
    comp = COMPRIMENTO_ESQUEMATICO_D * d
    y = -d / 2.0
    face = FACE_D * d
    topo = (face * math.cos(alfa), y + face * math.sin(alfa))
    espessura = ESPESSURA_D * d
    des = Desenho("sonda")
    trecho_horizontal(des, -comp, comp, 0.0, d)
    des.add(Poligono(((0.0, y), topo, (topo[0] + espessura, topo[1]), (topo[0] + espessura, y))),
            Linha((0.0, y), topo, "erosao"), Marca((topo[0] / 2.0, (y + topo[1]) / 2.0)),
            Linha((-comp, y), (0.0, y), "tangente"),
            CotaAngulo((0.0, y), 0.3 * d, 0.0, alfa, "des.cota.alfa", alfa_graus))
    seta_horizontal(des, -comp, 0.0, d)
    cota_diametro_vertical(des, -0.5 * comp, 0.0, d, "des.cota.d", d)
    des.anotar("des.leg.d", d, "m", "4.58")
    des.anotar("des.leg.alfa", alfa_graus, "°", "4.58")
    if f_conservador:
        des.notas.append("des.nota.f_conservador")
    des.notas.append("des.nota.esquematico")
    return des
