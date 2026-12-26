"""O desenho da redução — DNV-RP-O501, secção 4.9, Figura 4-3. D1 a montante, D2 a jusante; α é o ângulo entre a
parede cônica e a direção do eixo (a parede a montante prolongada). A parede cônica é a superfície exposta.

    meia-diferença  s = (D1 − D2)/2
    comprimento do cone  L_c = s / tan α        (geometria do cone com a parede a α do eixo)
Os trechos retos (2·D1 e 2·D2) são esquemáticos; o cone, D1, D2 e α estão em escala.
"""
from __future__ import annotations

import math

from core.geometria.lado_livre import ABAIXO_E_A_DIREITA
from core.geometria.primitivas import CotaAngulo, Desenho, Linha, Marca, Seta
from core.geometria.trechos import COMPRIMENTO_ESQUEMATICO_D, SETA_FRACAO_D, cota_diametro_vertical, trecho_horizontal


def comprimento_cone(d1: float, d2: float, alfa_graus: float) -> float:
    """L_c = (D1 − D2) / (2·tan α)."""
    return (d1 - d2) / (2.0 * math.tan(math.radians(alfa_graus)))


def desenhar(d1: float, d2: float, alfa_graus: float) -> Desenho:
    alfa = math.radians(alfa_graus)
    l_c = comprimento_cone(d1, d2, alfa_graus)
    l1, l2 = COMPRIMENTO_ESQUEMATICO_D * d1, COMPRIMENTO_ESQUEMATICO_D * d2
    des = Desenho("reducao")
    trecho_horizontal(des, -l1, 0.0, 0.0, d1)
    trecho_horizontal(des, l_c, l_c + l2, 0.0, d2)
    cima_1, cima_2 = (0.0, d1 / 2.0), (l_c, d2 / 2.0)
    baixo_1, baixo_2 = (0.0, -d1 / 2.0), (l_c, -d2 / 2.0)
    des.add(Linha(cima_1, cima_2, "erosao"), Linha(baixo_1, baixo_2, "erosao"), Linha((0.0, 0.0), (l_c, 0.0), "eixo"),
            Marca(((cima_1[0] + cima_2[0]) / 2.0, (cima_1[1] + cima_2[1]) / 2.0)),
            Marca(((baixo_1[0] + baixo_2[0]) / 2.0, (baixo_1[1] + baixo_2[1]) / 2.0)),
            Linha(cima_1, (cima_1[0] + 0.6 * d1, cima_1[1]), "tangente"),
            CotaAngulo(cima_1, 0.45 * d1, -alfa, 0.0, "des.cota.alfa", alfa_graus),
            Seta((-l1, 0.0), (-l1 + SETA_FRACAO_D * d1, 0.0)),
            Seta((l_c + l2 - SETA_FRACAO_D * d2, 0.0), (l_c + l2, 0.0)))
    cota_diametro_vertical(des, -0.5 * l1, 0.0, d1, "des.cota.d1", d1)
    cota_diametro_vertical(des, l_c + 0.5 * l2, 0.0, d2, "des.cota.d2", d2, por_fora=ABAIXO_E_A_DIREITA)
    des.anotar("des.leg.d1", d1, "m", "4.50")
    des.anotar("des.leg.d2", d2, "m", "4.50")
    des.anotar("des.leg.alfa", alfa_graus, "°", "4.50")
    des.anotar("des.leg.l_cone", l_c, "m", "Fig. 4-3")
    des.notas.append("des.nota.esquematico")
    return des
