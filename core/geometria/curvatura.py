"""O RAIO DE CURVATURA de uma linha dada por pontos: o círculo pelos três pontos vizinhos (curvatura de Menger).

Para três pontos P_{i−1}, P_i, P_{i+1} (em metros, no espaço), o raio do círculo que passa pelos três é o raio do
círculo circunscrito ao triângulo:

    R_i = |P_{i−1}P_i| · |P_iP_{i+1}| · |P_{i−1}P_{i+1}| / (4 · Área(P_{i−1}, P_i, P_{i+1}))

e, com v1 = P_i − P_{i−1}, v2 = P_{i+1} − P_i, a área é |v1 × v2| / 2, então

    R_i = |v1| · |v2| · |v1 + v2| / (2 · |v1 × v2|).

É a geometria do triângulo, sem parâmetro: para pontos SOBRE um círculo o R sai igual ao raio dele, com qualquer
espaçamento, e não há suavização para calibrar. O produto vetorial usa as diferenças dos pontos VIZINHOS (v1 e v2),
não a corda longa P_{i+1} − P_{i−1}: perto do reto, é a forma que perde menos algarismos.

Três pontos alinhados (o produto vetorial zero EXATO) não definem círculo: o raio é infinito (`math.inf`), o tubo é
reto ali. Como na rota (core/geometria/rota.py), a comparação é com o zero exato, sem tolerância.

O que o raio por pontos NÃO esconde: a curvatura é uma segunda derivada; com pontos ruidosos ou com espaçamento
muito desigual o R oscila de um ponto ao vizinho. O programa não suaviza: mostra o R de cada ponto com o
espaçamento dos dois lados (`espacamentos`), e quem lê decide.

Os pontos das PONTAS (o primeiro e o último) não têm vizinho dos dois lados: o raio deles não existe (`None`).
"""
from __future__ import annotations

import math
from collections.abc import Sequence

Ponto3 = tuple[float, float, float]


def _sub(a: Ponto3, b: Ponto3) -> Ponto3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def raio_tres_pontos(anterior: Ponto3, ponto: Ponto3, seguinte: Ponto3) -> float:
    """R = |v1|·|v2|·|v1 + v2| / (2·|v1 × v2|) [m] (o docstring do módulo); `math.inf` com os três alinhados.

    Os três pontos têm de ser distintos dois a dois (quem chama confere: `raios` recusa ponto repetido)."""
    v1 = _sub(ponto, anterior)
    v2 = _sub(seguinte, ponto)
    cruz = (v1[1] * v2[2] - v1[2] * v2[1], v1[2] * v2[0] - v1[0] * v2[2], v1[0] * v2[1] - v1[1] * v2[0])
    dobro_area = math.hypot(*cruz)
    if dobro_area == 0.0:
        return math.inf
    return math.hypot(*v1) * math.hypot(*v2) * math.dist(anterior, seguinte) / (2.0 * dobro_area)


def raios(pontos: Sequence[Ponto3]) -> list[float | None]:
    """O raio em cada ponto da linha [m]: `None` nas duas pontas, `raio_tres_pontos` nos internos.

    Recusa (ValueError com o índice, contado de 1) dois pontos seguidos iguais: o trecho de comprimento zero não
    tem direção. Menos de 3 pontos não têm ponto interno: a lista sai só com `None`."""
    for i in range(1, len(pontos)):
        if math.dist(pontos[i - 1], pontos[i]) == 0.0:
            raise ValueError(i)
    saida: list[float | None] = [None] * len(pontos)
    for i in range(1, len(pontos) - 1):
        saida[i] = raio_tres_pontos(pontos[i - 1], pontos[i], pontos[i + 1])
    return saida


def espacamentos(pontos: Sequence[Ponto3]) -> list[float]:
    """O comprimento de cada corda entre pontos seguidos [m] (math.dist: n − 1 valores)."""
    return [math.dist(pontos[i - 1], pontos[i]) for i in range(1, len(pontos))]


def comprimento_acumulado(pontos: Sequence[Ponto3]) -> list[float]:
    """s em cada ponto [m]: a soma das cordas desde o primeiro ponto (s = 0 nele). É o comprimento da poligonal,
    não o do arco: a diferença é a da corda para o arco em cada trecho, e é dita na tela.

    A soma corre com a compensação de Neumaier (o erro de cada adição guardado e devolvido), para que o s do último
    de milhares de pontos não acumule o arredondamento de cada parcela."""
    s = [0.0]
    soma, compensacao = 0.0, 0.0
    for corda in espacamentos(pontos):
        t = soma + corda
        if abs(soma) >= abs(corda):
            compensacao += (soma - t) + corda
        else:
            compensacao += (corda - t) + soma
        soma = t
        s.append(soma + compensacao)
    return s
