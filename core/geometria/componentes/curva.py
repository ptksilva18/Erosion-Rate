"""O desenho da curva — DNV-RP-O501, secção 4.7 (e a base do flexível, secção 4.11).

A geometria (centro de curvatura O na origem; a entrada horizontal abaixo de O, escoando em +x; a saída vertical):
    R_c = R·D   o raio da linha de centro [m]            (R em diâmetros, nota da Eq. 4.28)
    R_e = R_c + D/2  e  R_i = R_c − D/2                  as paredes externa e interna
    α = arctan(1/√(2R))                                  (Eq. 4.28, core.dnv.componentes.curva.angulo_impacto)
O ponto de impacto P é o ponto da parede externa onde a tangente faz o ângulo α com a direção de entrada:
    P = (R_e·sin α, −R_e·cos α)      e a tangente em P tem a direção (cos α, sin α)
Uma partícula que segue reta desde a entrada (y = −R_e·cos α) chega a P com o ângulo α. Ela parte de dentro do
furo da entrada (R_e·cos α ≥ R_i) para todo R > 0: com tan α = 1/√(2R), cos α = √(2R/(2R+1)); para R ≥ 1/2 a
desigualdade ao quadrado é 2R(2R+1) ≥ (2R−1)², isto é, 6R ≥ 1; para R < 1/2, R_i < 0. Com R ≤ 1/2 não há parede
interna (R_i ≤ 0) e o desenho leva a nota. O modelo não depende do ângulo de deflexão da curva: o desenho mostra 90°,
esquemático, e os trechos retos (2·D) também são esquemáticos.
"""
from __future__ import annotations

import math

from core.dnv.componentes.curva import angulo_impacto
from core.geometria.lado_livre import ABAIXO_E_A_DIREITA, ABAIXO_E_A_ESQUERDA, ACIMA_E_A_ESQUERDA
from core.geometria.primitivas import Arco, Cota, CotaAngulo, Desenho, Linha, Marca, Seta
from core.geometria.trechos import COMPRIMENTO_ESQUEMATICO_D, SETA_FRACAO_D, cota_diametro_vertical

MEIO_PI = math.pi / 2.0


def ponto_impacto(r_externo: float, alfa: float) -> tuple[float, float]:
    """P na parede externa, no ângulo central α contado a partir do início da curva."""
    return (r_externo * math.sin(alfa), -r_externo * math.cos(alfa))


def desenhar(d: float, r: float, componente: str = "curva", estilo_parede: str = "parede") -> Desenho:
    """O desenho da curva com diâmetro `d` [m] e raio `r` [diâmetros]."""
    alfa = angulo_impacto(r)                                    # Eq. 4.28 (recusa R ≤ 0)
    r_c = r * d
    r_e = r_c + d / 2.0
    r_i = r_c - d / 2.0
    comp = COMPRIMENTO_ESQUEMATICO_D * d
    des = Desenho(componente)
    # a entrada (y ∈ [−R_e, −R_i]), a curva e a saída (x ∈ [R_i, R_e])
    des.add(Linha((-comp, -r_e), (0.0, -r_e), estilo_parede), Linha((-comp, -r_c), (0.0, -r_c), "eixo"),
            Arco((0.0, 0.0), r_e, -MEIO_PI, 0.0, estilo_parede), Arco((0.0, 0.0), r_c, -MEIO_PI, 0.0, "eixo"),
            Linha((r_e, 0.0), (r_e, comp), estilo_parede), Linha((r_c, 0.0), (r_c, comp), "eixo"))
    if r_i > 0.0:
        des.add(Linha((-comp, -r_i), (0.0, -r_i), estilo_parede), Arco((0.0, 0.0), r_i, -MEIO_PI, 0.0, estilo_parede),
                Linha((r_i, 0.0), (r_i, comp), estilo_parede))
    else:
        des.notas.append("des.nota.raio_interno")
    des.add(Seta((-comp, -r_c), (-comp + SETA_FRACAO_D * d, -r_c)),
            Seta((r_c, comp - SETA_FRACAO_D * d), (r_c, comp)))
    # a trajetória da partícula, o ponto de impacto, a tangente e o ângulo α
    p = ponto_impacto(r_e, alfa)
    des.add(Linha((-comp, p[1]), p, "trajetoria"), Marca(p))
    meia_tangente = 0.75 * d
    des.add(Linha((p[0] - meia_tangente * math.cos(alfa), p[1] - meia_tangente * math.sin(alfa)),
                  (p[0] + meia_tangente * math.cos(alfa), p[1] + meia_tangente * math.sin(alfa)), "tangente"),
            CotaAngulo(p, 0.5 * d, math.pi, math.pi + alfa, "des.cota.alfa", math.degrees(alfa), texto=p,
                       encaixe=ABAIXO_E_A_DIREITA))                                      # o texto por fora do tubo
    # as cotas: D na entrada e R·D (o raio da linha de centro) a 45°; o texto de R·D fica no centro da curva, longe das paredes
    cota_diametro_vertical(des, -0.5 * comp, -r_c, d, "des.cota.d", d, por_fora=ABAIXO_E_A_ESQUERDA)
    meio = -MEIO_PI / 2.0
    des.add(Cota((0.0, 0.0), (r_c * math.cos(meio), r_c * math.sin(meio)), 0.0, "des.cota.r_c", r_c, "m",
                 encaixe=ACIMA_E_A_ESQUERDA, texto=(0.0, 0.0)))
    des.anotar("des.leg.d", d, "m", "4.7")
    des.anotar("des.leg.r", r, "D", "4.28")
    des.anotar("des.leg.r_c", r_c, "m", "4.28")
    des.anotar("des.leg.alfa", math.degrees(alfa), "°", "4.28")
    des.notas.append("des.nota.curva_90")
    return des
