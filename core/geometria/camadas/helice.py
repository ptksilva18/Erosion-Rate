"""O QUE SE ENROLA EM HÉLICE. Desenrolado, o cilindro do diâmetro médio D_m da camada é uma faixa de largura π·D_m, e n fios iguais são n retas
paralelas nela, com o ângulo φ do eixo do duto:

    tan φ = π·D_m/L          L: o avanço de uma volta de um mesmo fio, ao longo do eixo
    v = π·D_m·cos φ/n        o vão: a distância, na perpendicular aos fios, entre o meio de um e o do vizinho; é também L·sen φ/n
    F = b/v                  o preenchimento, com b a largura de um deles

OS DOIS DADOS DO MESMO ÂNGULO. Um fabricante dá o ângulo, o avanço ou os dois, e uma fita dá também a largura e a sobreposição, que com o diâmetro já
dizem o vão. Quando dois deles dão ângulos que diferem mais de TOLERANCIA, um está errado ou o diâmetro é outro: a camada é recusada. Dentro dela vale
o avanço, que se mede com mais algarismos.
"""
from __future__ import annotations

import math

from core.geometria.camadas.dados import DIREITA

TOLERANCIA = 0.1                      # [°]: o arredondamento de um ângulo dado com uma casa decimal


def angulo_do_avanco(d_medio: float, avanco: float) -> float:
    """[°]"""
    return math.degrees(math.atan2(math.pi * d_medio, avanco))


def avanco_do_angulo(d_medio: float, angulo: float) -> float:
    return math.pi * d_medio / math.tan(math.radians(angulo))


def vao(d_medio: float, angulo: float, n: int) -> float:
    return math.pi * d_medio * math.cos(math.radians(angulo)) / n


def angulo_do_vao(d_medio: float, v: float, n: int) -> float | None:
    """[°]; None quando `n` vãos não cabem na volta."""
    cosseno = n * v / (math.pi * d_medio)
    return math.degrees(math.acos(cosseno)) if 0.0 <= cosseno <= 1.0 else None


def sinal(sentido: str) -> float:
    """O do giro em volta do eixo, visto de trás de quem avança nele: +1 no sentido dos ponteiros, o de um parafuso comum, com a hélice à direita."""
    return 1.0 if sentido == DIREITA else -1.0
