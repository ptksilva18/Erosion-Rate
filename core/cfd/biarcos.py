"""A linha de centro pelos PONTOS de um riser (a decisão D9 do plano, D-2026-12-22-3): os círculos pelos três pontos, os
mesmos de que sai o raio de cada ponto (core/geometria/curvatura.py), unidos na tangente.

Em cada ponto interno P_i, a linha tem a tangente do círculo por P_{i−1}, P_i, P_{i+1}. Com v1 = P_i − P_{i−1} e
v2 = P_{i+1} − P_i, as cordas valem |v1| = 2R·sen α e |v2| = 2R·sen β, e v̂1 e v̂2 fazem −α e +β com a tangente, então

    t_i ∝ |v2|·v̂1 + |v1|·v̂2          (a parte perpendicular, 2R·(−sen β·sen α + sen α·sen β), é zero)

Nas pontas, a tangente é a do círculo do vizinho: as duas tangentes de uma corda são simétricas em relação a ela,

    t_1 = 2(t_2·v̂)v̂ − t_2             (v̂ a direção da corda P_1P_2; na outra ponta, igual)

Entre dois pontos seguidos, dois arcos de círculo com a tangente comum na emenda (o biarco), de tangentes IGUAIS: com
v = P_2 − P_1, t = t_1 + t_2 e o comprimento d das tangentes dos dois arcos, a condição de os dois se tocarem é
|v − d·t| = 2d, isto é, |t_1 − t_2|²·d² + 2(v·t)·d − |v|² = 0, e a raiz positiva é

    d = |v|² / (v·t + √((v·t)² + |t_1 − t_2|²·|v|²))        (a forma sem cancelamento)

    J_1 = P_1 + d·t_1,   J_2 = P_2 − d·t_2,   a emenda M = (J_1 + J_2)/2

O arco de P_1 a M é tangente a P_1J_1 e a J_1M, as duas de comprimento d: varre o ângulo δ entre t_1 e (J_2 − J_1) e tem
o raio R = d/tan(δ/2). O de M a P_2, do mesmo jeito.

O que isso dá: pontos sobre um círculo devolvem o círculo, pontos numa reta devolvem a reta, com qualquer espaçamento; a
linha passa por todos os pontos e a direção nunca salta. Onde o raio muda de um ponto ao outro, o raio dos dois arcos ao
lado de P_i fica em volta do R_i, não igual a ele: uma linha de arcos com a tangente contínua não pode ter exatamente o
R_i em todo ponto e mudar de curvatura entre eles sem um arco mais fechado no meio. A análise mostra os dois: o raio da
conta e o menor raio da linha no alvo.
"""
from __future__ import annotations

import math
from collections.abc import Sequence

from core.cfd.linha_centro import Arco, Peca, Reta, angulo_entre
from core.dnv.avisos import ErroEntrada
from core.geometria.malha3d import Ponto3, diferenca, escalar, norma, soma, unitario, vezes


def tangentes(pontos: Sequence[Ponto3]) -> list[Ponto3]:
    """A tangente unitária da linha em cada ponto (o docstring do módulo). Recusa (ErroEntrada, com o número do ponto) a
    volta sobre si mesma: a direção não existe ali."""
    n = len(pontos)
    cordas = [diferenca(pontos[i + 1], pontos[i]) for i in range(n - 1)]
    if n == 2:
        return [unitario(cordas[0])] * 2
    saida: list[Ponto3] = [(0.0, 0.0, 0.0)] * n
    for i in range(1, n - 1):
        v1, v2 = cordas[i - 1], cordas[i]
        l1, l2 = norma(v1), norma(v2)
        t = soma(vezes(l2 / l1, v1), vezes(l1 / l2, v2))
        if angulo_entre(v1, v2) == math.pi or norma(t) == 0.0:
            raise ErroEntrada("erro.cfd.riser_volta", ponto=i + 1)
        saida[i] = unitario(t)
    saida[0] = _refletir(saida[1], unitario(cordas[0]))
    saida[-1] = _refletir(saida[-2], unitario(cordas[-1]))
    return saida


def _refletir(t: Ponto3, corda: Ponto3) -> Ponto3:
    """2(t·v̂)v̂ − t: a tangente da outra ponta da corda, no mesmo círculo."""
    return unitario(diferenca(vezes(2.0 * escalar(t, corda), corda), t))


def _arco(inicio: Ponto3, direcao: Ponto3, saida: Ponto3, tangente: float) -> Peca:
    """O arco que sai de `inicio` na direção `direcao` e acaba na direção `saida`, com as duas tangentes de comprimento
    `tangente`; sem mudança de direção, a reta de comprimento 2·tangente.

    «Sem mudança» é a do número em ponto flutuante: a flecha do arco, R·(1 − cos(δ/2)) = d·δ/4 para δ pequeno, não passa do
    último bit das coordenadas do começo dele, e o arco e a reta são os mesmos pontos (os pontos de uma reta com direção que
    não é a de um eixo já trazem esse arredondamento)."""
    angulo = angulo_entre(direcao, saida)
    if tangente * angulo / 4.0 <= math.ulp(max(tangente, *(abs(x) for x in inicio))):
        return Reta(inicio, direcao, 2.0 * tangente)
    perpendicular = diferenca(saida, vezes(escalar(saida, direcao), direcao))
    if norma(perpendicular) == 0.0:   # π: a direção se inverte e não há arco de tangentes finitas
        raise ValueError("biarco")
    raio = tangente / math.tan(angulo / 2.0)
    return Arco(inicio, direcao, unitario(perpendicular), raio, raio * angulo)


def biarco(p1: Ponto3, t1: Ponto3, p2: Ponto3, t2: Ponto3) -> tuple[Peca, Peca]:
    """As duas peças de p1 (na direção t1) a p2 (na direção t2). ValueError se não há biarco de tangentes iguais (as duas
    direções iguais e contrárias ao avanço)."""
    v = diferenca(p2, p1)
    t = soma(t1, t2)
    dif = diferenca(t1, t2)
    vt, vv = escalar(v, t), escalar(v, v)
    denominador = vt + math.sqrt(vt * vt + escalar(dif, dif) * vv)
    if not denominador > 0.0:
        raise ValueError("biarco")
    d = vv / denominador
    j1, j2 = soma(p1, vezes(d, t1)), diferenca(p2, vezes(d, t2))
    meio = unitario(diferenca(j2, j1))
    emenda = vezes(0.5, soma(j1, j2))
    return _arco(p1, t1, meio, d), _arco(emenda, meio, t2, d)


def pelos_pontos(pontos: Sequence[Ponto3]) -> list[tuple[Peca, Peca]]:
    """As duas peças de cada intervalo entre pontos seguidos, do primeiro ao último (n − 1 pares)."""
    direcoes = tangentes(pontos)
    saida = []
    for i in range(len(pontos) - 1):
        try:
            saida.append(biarco(pontos[i], direcoes[i], pontos[i + 1], direcoes[i + 1]))
        except ValueError:
            raise ErroEntrada("erro.cfd.riser_volta", ponto=i + 1) from None
    return saida
