"""O desenho do duto flexível com carcaça intertravada — DNV-RP-O501, secção 4.11: o modelo de curva (4.7) com
D = o menor diâmetro interno da carcaça e R = MBR/D (4.11 a e b). A parede é desenhada com o símbolo da carcaça
(o perfil intertravado não é cotado: o modelo não o usa); o fator da carcaça entra na legenda (4.11 c).
"""
from __future__ import annotations

from core.geometria.componentes import curva
from core.geometria.primitivas import Desenho


def desenhar(d_min: float, mbr: float, gf_carcaca: float) -> Desenho:
    r = mbr / d_min                                                     # 4.11 b)
    des = curva.desenhar(d_min, r, componente="flexivel", estilo_parede="carcaca")
    des.anotar("des.leg.mbr", mbr, "m", "4.11 b)")
    des.anotar("des.leg.gf_carcaca", gf_carcaca, "-", "4.11 c)")
    return des
