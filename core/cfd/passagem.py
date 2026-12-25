"""A PASSAGEM: quanto o fluido leva para atravessar a geometria cortada, da entrada à saída, em D/U.

A vazão é a mesma em todo lugar, e a velocidade média num diâmetro d é U·(D/d)², com D e U os do tubo da análise de base:
    t·U/D = ∫ (d/D)² ds/D
Em cada segmento d varia em linha reta com s, de d0 a d1, e a integral é exata: L·(d0² + d0·d1 + d1²)/(3·D³). A perna cega de um tê, que o fluido não
atravessa, não conta. No corpo de um choke, em que a velocidade média não segue a linha de centro, conta o volume dele entre as duas bocas:
t·U/D = 4·V/(π·D³) (core/cfd/guarnicao.Medidas.volume).
"""
from __future__ import annotations

import math

from core.cfd.linha_centro import CHOKE
from core.cfd.recorte import Dominio


def em_du(dominio: Dominio, d: float) -> float:
    """`d`: o diâmetro do tubo da análise de base [m]."""
    nos_tubos = sum(seg.comprimento * (seg.d0 ** 2 + seg.d0 * seg.d1 + seg.d1 ** 2) for seg in dominio.linha.segmentos if seg.tipo != CHOKE) / (3.0 * d ** 3)
    return nos_tubos + sum(4.0 * c.choke.medidas.volume / (math.pi * d ** 3) for c in dominio.componentes if c.choke is not None)
