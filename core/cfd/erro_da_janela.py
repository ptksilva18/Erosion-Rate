"""O ERRO DA JANELA: quanto o pico da erosão muda com o pedaço do escoamento no tempo que se gravou.

O erro estatístico do pico (core/cfd/disco_erosao.desvio) trata cada grão como independente dos outros. Num escoamento que muda no tempo, os que partem
juntos encontram os mesmos redemoinhos, e lançar mais deles na mesma janela não tira esse erro. Mede-se assim: a janela corta-se em PEDACOS iguais, e cada
um dá um pico, o dos grãos que partiram nele (core/cfd/trajetoria_no_tempo.partidas). O erro da média deles é
    √(Σ_j (x_j − x̄)²/(B·(B − 1)))/x̄,     B = PEDACOS
Ele já traz o acaso dos grãos, que cada pedaço tem por sua conta. O que sobra dele é do escoamento: com s_J o erro acima e s o estatístico do pico,
    s_E = √(s_J² − s²)     (0 quando s_J ≤ s)
Com dez pedaços s_J também tem um acaso, de um quarto dele para mais ou para menos: por isso só se diz que o pico muda com o pedaço quando s_E passa do
erro que se pediu e do estatístico. Se nada no escoamento mudasse, isso sairia uma vez em cada trinta (o χ² de nove graus de liberdade acima de 18).
Um redemoinho que dure mais que um pedaço faz dois seguidos parecerem-se, e o erro de verdade é então maior que este. Num choke foi de duas a três vezes e meia
maior, e a janela sozinha não o mostra: por isso ali o aviso é pelo tamanho dela (core/cfd/caso_tempo.JANELA_DO_CHOKE; BUGS.md §55).
"""
from __future__ import annotations

import math

import numpy as np

from core.cfd import trajetoria_no_tempo

PEDACOS = 10


def medir(particula: np.ndarray, w: np.ndarray, intervalos: int) -> float:
    """Em partes do pico. `particula` e `w`: as dos choques no disco dele e o que cada um tirou; `intervalos`: os da janela."""
    qual, parte = trajetoria_no_tempo.partidas(particula, intervalos)
    pedaco = np.minimum(((qual + parte) / intervalos * PEDACOS).astype(np.int64), PEDACOS - 1)
    x = np.bincount(pedaco, w, PEDACOS)
    return float(np.sqrt(((x - x.mean()) ** 2).sum() / (PEDACOS * (PEDACOS - 1))) / x.mean())


def do_escoamento(janela: float, graos: float) -> float:
    """A parte do erro entre os pedaços que o acaso dos grãos não explica. `janela`: o de `medir`; `graos`: o estatístico do pico."""
    return math.sqrt(max(janela ** 2 - graos ** 2, 0.0))


def curta(janela: float, graos: float, pedido: float) -> bool:
    """Se o pico muda com o pedaço do escoamento mais do que o acaso dos grãos e mais do que o erro que se pediu."""
    return do_escoamento(janela, graos) > max(pedido, graos)
