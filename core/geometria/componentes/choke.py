"""O desenho da galeria de choke (estilo angular) — DNV-RP-O501, secção 4.12.5, Tabela 4-5 e Figura 4-9, em
VISTA DE CIMA: a gaiola (círculo de raio R, o raio da galeria) e o corpo (círculo de raio R + D, com D a folga
gaiola-corpo), a entrada vindo da esquerda com o diâmetro d da linha. A parede do corpo em volta da galeria é a
superfície exposta (Figura 4-9). A altura H não aparece nesta vista: vai à legenda, com A_g = 2·H·D (Tabela 4-5)
e R/D (a leitura 6 da D-2026-12-17-2). O comprimento da entrada (2·d) é esquemático.
"""
from __future__ import annotations

import math

from core.dnv.componentes.choke_galeria import area_galeria
from core.geometria.lado_livre import ABAIXO_E_A_ESQUERDA, POR_CIMA
from core.geometria.primitivas import Circulo, Cota, Desenho, Linha, Seta
from core.geometria.trechos import COMPRIMENTO_ESQUEMATICO_D, SETA_FRACAO_D, cota_diametro_vertical


def desenhar(d: float, r_galeria: float, folga: float, h: float) -> Desenho:
    r_corpo = r_galeria + folga
    meio = d / 2.0
    des = Desenho("choke_galeria")
    des.add(Circulo((0.0, 0.0), r_galeria, "componente"), Circulo((0.0, 0.0), r_corpo, "erosao"))
    if meio < r_corpo:
        x_corpo = -math.sqrt(r_corpo ** 2 - meio ** 2)   # onde a parede da entrada encontra o corpo
        x0 = x_corpo - COMPRIMENTO_ESQUEMATICO_D * d
        des.add(Linha((x0, -meio), (x_corpo, -meio)), Linha((x0, meio), (x_corpo, meio)),
                Linha((x0, 0.0), (-r_galeria, 0.0), "eixo"), Seta((x0, 0.0), (x0 + SETA_FRACAO_D * d, 0.0)))
        cota_diametro_vertical(des, x0 + 0.5 * (x_corpo - x0), 0.0, d, "des.cota.d_choke", d,
                               por_fora=ABAIXO_E_A_ESQUERDA)
    else:
        des.notas.append("des.nota.entrada_maior")
    cima = math.pi / 2.0
    des.add(Cota((0.0, 0.0), (r_galeria * math.cos(-cima / 2.0), r_galeria * math.sin(-cima / 2.0)), 0.0,
                 "des.cota.r_galeria", r_galeria, "m", encaixe=POR_CIMA, texto=(0.0, 0.0)),
            Cota((0.0, r_galeria), (0.0, r_corpo), 0.0, "des.cota.folga", folga, "m", encaixe=POR_CIMA, texto=(0.0, r_corpo)))
    des.anotar("des.leg.d_choke", d, "m", "4.12.5")
    des.anotar("des.leg.r_galeria", r_galeria, "m", "Tab. 4-5")
    des.anotar("des.leg.folga", folga, "m", "Tab. 4-5")
    des.anotar("des.leg.h_galeria", h, "m", "Tab. 4-5")
    des.anotar("des.leg.a_g", area_galeria(h, folga), "m²", "Tab. 4-5")
    des.anotar("des.leg.r_diametros", r_galeria / folga, "-", "D-2026-12-17-2 (6)")
    des.notas.append("des.nota.vista_cima")
    return des
