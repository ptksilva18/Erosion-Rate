"""AS ESTAÇÕES da malha: os s da linha de centro em que há uma seção (core/cfd/secao_malha.py).

Cada faixa [a, b] do domínio tem o tamanho de célula dela (o alvo o mais fino, o tubo reto o mais grosso). Entre duas faixas o
tamanho não salta: ele cresce com a distância,

    h(s) = min sobre as faixas de  h_faixa + ln(g)·(a distância de s à faixa)

e as estações ficam a passos iguais ΔI ≤ 1 de I(s) = ∫ ds/h(s), que conta células. Onde h cresce em linha reta com a inclinação
m = ln(g), cada célula é e^(m·ΔI) ≤ g vezes a anterior: a razão entre vizinhas não passa de g.

Num trecho entre duas estações obrigatórias (as pontas do domínio, do alvo e do cone de uma redução), o número delas é I
arredondado para cima. A função h é linear por partes, e a integral e a inversa dela são exatas: onde h = h0 + m·x,
I = ln(1 + m·x/h0)/m e x = h0·(e^(m·I) − 1)/m.

JUNTO DE UMA PAREDE no fim da linha (o fundo da perna cega de um tê), a última célula tem de medir no máximo h1:
`tamanho_junto_da_parede` é o tamanho da faixa, de comprimento zero, que dá isso com ΔI = 1.
"""
from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

FOLGA_CONTA = 1.0e-9     # quanto I pode passar de um inteiro sem pedir uma célula a mais (o arredondamento)


@dataclass(frozen=True)
class Faixa:
    a: float
    b: float
    tamanho: float       # [m]


def tamanho(faixas: Sequence[Faixa], g: float, s: float) -> float:
    """h(s): o docstring do módulo."""
    m = math.log(g)
    return min(f.tamanho + m * max(f.a - s, s - f.b, 0.0) for f in faixas)


def tamanho_junto_da_parede(h1: float, g: float) -> float:
    """O h na parede com que a célula encostada nela mede h1: x(I = 1) = h·(e^m − 1)/m = h1, com m = ln(g)."""
    return h1 * math.log(g) / (g - 1.0)


def alcance(de: float, ate: float, g: float) -> float:
    """A distância em que h cresce de um tamanho ao outro."""
    return max(ate - de, 0.0) / math.log(g)


def _quebras(faixas: Sequence[Faixa], g: float, a: float, b: float) -> list[float]:
    """Os s em que h(s) pode mudar de reta em [a, b]: as pontas das faixas, e onde a reta de uma encontra a de outra."""
    m = math.log(g)
    subidas = [(f.b, f.tamanho) for f in faixas]       # h = t + m·(s − b), à direita da faixa
    descidas = [(f.a, f.tamanho) for f in faixas]      # h = t + m·(a − s), à esquerda dela
    pontos = {a, b}
    pontos.update(x for f in faixas for x in (f.a, f.b))
    for sb, tb in subidas:
        for sa, ta in descidas:
            pontos.add((sb + sa) / 2.0 + (ta - tb) / (2.0 * m))      # t_b + m·(s − b) = t_a + m·(a − s)
        for f in faixas:
            pontos.add(sb + (f.tamanho - tb) / m)
    for sa, ta in descidas:
        for f in faixas:
            pontos.add(sa - (f.tamanho - ta) / m)
    return sorted(p for p in pontos if a <= p <= b)


Trecho = tuple[float, float, float, float]   # onde ele começa, o tamanho ali, a inclinação de h(s) e as células dele (I)


def _trechos(faixas: Sequence[Faixa], g: float, a: float, b: float) -> tuple[list[Trecho], float, int]:
    """Os pedaços de [a, b] em que h(s) é uma reta, a soma dos I deles e o número de células."""
    pontos = _quebras(faixas, g, a, b)
    trechos: list[Trecho] = []
    for p, q in zip(pontos, pontos[1:]):
        h0, h1 = tamanho(faixas, g, p), tamanho(faixas, g, q)
        m = (h1 - h0) / (q - p)
        trechos.append((p, h0, m, (q - p) / h0 if m == 0.0 else math.log1p(m * (q - p) / h0) / m))
    total = math.fsum(t[3] for t in trechos)
    return trechos, total, max(1, math.ceil(total - FOLGA_CONTA))


def contar(faixas: Sequence[Faixa], g: float, obrigatorias: Sequence[float]) -> int:
    """Quantas células ao longo do tubo `distribuir` põe."""
    return sum(_trechos(faixas, g, a, b)[2] for a, b in zip(obrigatorias, obrigatorias[1:]))


def distribuir(faixas: Sequence[Faixa], g: float, obrigatorias: Sequence[float]) -> list[float]:
    """As estações, com todas as `obrigatorias` (crescentes; a primeira e a última são as pontas da linha)."""
    saida = [obrigatorias[0]]
    for a, b in zip(obrigatorias, obrigatorias[1:]):
        trechos, total, n = _trechos(faixas, g, a, b)
        i, antes = 0, 0.0
        for k in range(1, n):
            conta = total * k / n
            while i < len(trechos) - 1 and conta > antes + trechos[i][3]:
                antes += trechos[i][3]
                i += 1
            p, h0, m, _ = trechos[i]
            resto = conta - antes
            saida.append(p + (h0 * resto if m == 0.0 else h0 * math.expm1(m * resto) / m))
        saida.append(b)
    return saida
