"""O desenho da junta soldada com reforço interno — DNV-RP-O501, secção 4.6, Figura 4-2.

Face para o escoamento (Eq. 4.23–4.26): o cordão na parede de baixo, com o flanco a montante a α da direção do
escoamento (α informado, ou 60° — 4.6 passo 1). Uma partícula que segue o escoamento bate nesse flanco com o
ângulo α; o flanco é a superfície exposta. O modelo da face não usa a altura do cordão: o desenho usa a altura h
do caso quando h > 0 e, senão, D/20 — esquemática, sem cota.
A jusante (Eq. 4.27): a altura h do cordão está em escala e com cota; a parede logo a jusante do cordão é a
superfície exposta (o desprendimento de vórtices). Os flancos a 45° e o comprimento da zona marcada (3·h) são
esquemáticos.
"""
from __future__ import annotations

import math

from core.dnv.componentes.solda import ALFA_PADRAO_GRAUS
from core.geometria.lado_livre import ACIMA_E_A_ESQUERDA
from core.geometria.primitivas import Cota, CotaAngulo, Desenho, Linha, Marca, Poligono
from core.geometria.trechos import COMPRIMENTO_ESQUEMATICO_D, cota_diametro_vertical, seta_horizontal, trecho_horizontal

ALTURA_ESQUEMATICA_D = 1.0 / 20.0
FLANCO_JUSANTE_GRAUS = 45.0
ZONA_JUSANTE_H = 3.0


def perfil_do_cordao(y_parede: float, x0: float, h: float, flanco_montante: float, flanco_jusante: float
            ) -> tuple[tuple[float, float], ...]:
    """O cordão: pé a montante em x0, topo plano de largura h, flancos com as inclinações dadas [rad]."""
    run_m = h / math.tan(flanco_montante)
    run_j = h / math.tan(flanco_jusante)
    return ((x0, y_parede), (x0 + run_m, y_parede + h), (x0 + run_m + h, y_parede + h),
            (x0 + run_m + h + run_j, y_parede))


def desenhar_face(d: float, alfa_graus: float | None, h_caso: float) -> Desenho:
    usado = ALFA_PADRAO_GRAUS if alfa_graus is None else alfa_graus
    alfa = math.radians(usado)
    h = h_caso if h_caso > 0.0 else ALTURA_ESQUEMATICA_D * d
    comp = COMPRIMENTO_ESQUEMATICO_D * d
    y = -d / 2.0
    des = Desenho("solda_face")
    trecho_horizontal(des, -comp, comp, 0.0, d)
    pontos = perfil_do_cordao(y, 0.0, h, alfa, alfa)
    des.add(Poligono(pontos), Linha(pontos[0], pontos[1], "erosao"),
            Marca(((pontos[0][0] + pontos[1][0]) / 2.0, (pontos[0][1] + pontos[1][1]) / 2.0)),
            Linha((-comp, y), pontos[0], "tangente"),
            CotaAngulo(pontos[0], 0.3 * d, 0.0, alfa, "des.cota.alfa", usado))
    seta_horizontal(des, -comp, 0.0, d)
    cota_diametro_vertical(des, -0.5 * comp, 0.0, d, "des.cota.d", d)
    des.anotar("des.leg.d", d, "m", "4.23")
    des.anotar("des.leg.alfa", usado, "°", "4.6")
    if alfa_graus is None:
        des.notas.append("des.nota.alfa_padrao")
    des.notas.append("des.nota.esquematico")
    return des


def desenhar_jusante(d: float, h: float) -> Desenho:
    comp = COMPRIMENTO_ESQUEMATICO_D * d
    y = -d / 2.0
    des = Desenho("solda_jusante")
    trecho_horizontal(des, -comp, comp, 0.0, d)
    flanco = math.radians(FLANCO_JUSANTE_GRAUS)
    if h > 0.0:
        pontos = perfil_do_cordao(y, 0.0, h, flanco, flanco)
        des.add(Poligono(pontos), Cota((-h, y), (-h, y + h), 0.0, "des.cota.h", h, "m", encaixe=ACIMA_E_A_ESQUERDA))
        pe_jusante = pontos[3]
        zona = ZONA_JUSANTE_H * h
    else:
        pe_jusante = (0.0, y)
        zona = ALTURA_ESQUEMATICA_D * d * ZONA_JUSANTE_H
    des.add(Linha(pe_jusante, (pe_jusante[0] + zona, y), "erosao"), Marca((pe_jusante[0] + zona / 2.0, y)))
    seta_horizontal(des, -comp, 0.0, d)
    cota_diametro_vertical(des, -0.5 * comp, 0.0, d, "des.cota.d", d)
    des.anotar("des.leg.d", d, "m", "4.27")
    des.anotar("des.leg.h", h, "m", "4.27")
    des.notas.append("des.nota.esquematico")
    return des
