"""O desenho do tê cego — DNV-RP-O501, secção 4.8. O escoamento entra pelo tronco (em +x), bate na extremidade
cega e sai pelo ramo (em +y). O modelo usa só D (Eq. 4.37–4.49; A_t = π·D²/4, Eq. 4.45) e não tem F(α): o impacto
é frontal na parede cega, marcado no eixo. O ramo tem o mesmo D (esquemático); o comprimento da perna cega
(1·D além do ramo) e os trechos retos (2·D) são esquemáticos, sem cota.
"""
from __future__ import annotations

from core.geometria.primitivas import Desenho, Linha, Marca, Seta
from core.geometria.trechos import COMPRIMENTO_ESQUEMATICO_D, SETA_FRACAO_D, cota_diametro_vertical

PERNA_CEGA_D = 1.0


def desenhar(d: float) -> Desenho:
    meio = d / 2.0
    comp = COMPRIMENTO_ESQUEMATICO_D * d
    x_cego = meio + PERNA_CEGA_D * d
    des = Desenho("te_cego")
    des.add(Linha((-comp, -meio), (x_cego, -meio)),            # a parede de baixo do tronco
            Linha((x_cego, -meio), (x_cego, meio), "erosao"),  # a extremidade cega (o alvo do impacto)
            Linha((-comp, meio), (-meio, meio)), Linha((meio, meio), (x_cego, meio)),
            Linha((-meio, meio), (-meio, meio + comp)), Linha((meio, meio), (meio, meio + comp)),
            Linha((-comp, 0.0), (x_cego, 0.0), "eixo"), Linha((0.0, 0.0), (0.0, meio + comp), "eixo"),
            Linha((-comp, 0.0), (x_cego, 0.0), "trajetoria"), Marca((x_cego, 0.0)),
            Seta((-comp, 0.0), (-comp + SETA_FRACAO_D * d, 0.0)),
            Seta((0.0, meio + comp - SETA_FRACAO_D * d), (0.0, meio + comp)))
    cota_diametro_vertical(des, -0.5 * comp, 0.0, d, "des.cota.d", d)
    des.anotar("des.leg.d", d, "m", "4.37")
    des.notas.append("des.nota.esquematico")
    return des
