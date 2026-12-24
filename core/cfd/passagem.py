"""A PASSAGEM: quanto o fluido leva para atravessar a geometria cortada, da entrada à saída, em D/U.

A vazão é a mesma em todo lugar, e a velocidade média num diâmetro d é U·(D/d)², com D e U os do tubo da análise de base:
    t·U/D = ∫ (d/D)² ds/D
Em cada segmento d varia em linha reta com s, de d0 a d1, e a integral é exata: L·(d0² + d0·d1 + d1²)/(3·D³). A perna cega de um tê, que o fluido não
atravessa, não conta.
"""
from __future__ import annotations

from core.cfd.linha_centro import LinhaCentro


def em_du(linha: LinhaCentro, d: float) -> float:
    """`linha`: a do domínio; `d`: o diâmetro do tubo da análise de base [m]."""
    return sum(seg.comprimento * (seg.d0 ** 2 + seg.d0 * seg.d1 + seg.d1 ** 2) for seg in linha.segmentos) / (3.0 * d ** 3)
