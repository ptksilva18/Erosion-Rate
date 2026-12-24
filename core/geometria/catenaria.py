"""A CATENÁRIA ESTÁTICA de uma linha flexível suspensa: o perfil do topo ao ponto de toque no fundo (TDP) e o raio
de curvatura ao longo dele.

O modelo (a catenária de cabo, derivada aqui, não lida de fonte): um cabo inextensível, sem rigidez à flexão, com
peso submerso w por metro constante, sem corrente e sem movimento do topo. Sem força horizontal externa, a tração
horizontal H é a mesma em todo ponto; o equilíbrio de um trecho ds dá

    H · d²z/dx² = w · ds/dx = w · √(1 + (dz/dx)²).

Com a origem no TDP (x = 0, z = 0, a tangente horizontal, o fundo plano) e a = H / w, a solução é

    z(x) = a · (cosh(x/a) − 1),        s(x) = a · sinh(x/a)        (s = o comprimento do arco desde o TDP),

e a curvatura κ = z'' / (1 + z'²)^{3/2} = 1 / (a · cosh²(x/a)), então o RAIO

    R(x) = a · cosh²(x/a) = a + s² / a.

O menor raio está no TDP e vale R = a; ele cresce para o topo.

O topo: a altura h do topo acima do fundo (a lâmina d'água menos a profundidade do ponto de conexão) e o ângulo θ
da tangente com a VERTICAL. Lá dz/dx = cot θ = sinh(X/a), então cosh(X/a) = 1/sin θ e

    a = h · sin θ / (1 − sin θ),        S = a · cot θ (o comprimento suspenso),        X = a · asinh(cot θ).

Em função do arco (a forma usada aqui, sem cosh grande nem cancelamento perto do TDP):

    x(s) = a · asinh(s/a),    z(s) = √(a² + s²) − a = s² / (√(a² + s²) + a),    R(s) = (a² + s²) / a.

E 1 − sin θ = 2 · sin²((90° − θ)/2), a forma sem cancelamento quando θ se aproxima de 90°.

O que o modelo NÃO tem, e a tela diz: a rigidez à flexão (que tira a curvatura do TDP e a espalha), a corrente, o
movimento da unidade, a dinâmica (que a referência de cálculo manda considerar no raio do flexível em operação), o
fundo inclinado e o trecho apoiado depois do TDP. É o perfil de referência de livro, não a análise global.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from core.dnv.avisos import ErroEntrada

PONTOS_MAX = 100_000   # a proteção da tela (desenho, tabela), não física: o passo que passa disso é recusado


@dataclass(frozen=True)
class Catenaria:
    h: float            # a altura do topo acima do fundo [m]
    theta: float        # o ângulo da tangente no topo com a vertical [°]
    a: float            # H / w = o raio no TDP [m]
    comprimento: float  # S, o comprimento suspenso, do TDP ao topo [m]
    alcance: float      # X, a distância horizontal do TDP ao topo [m]


@dataclass(frozen=True)
class PontoCatenaria:
    s: float    # o arco desde o TOPO [m] (0 no topo, S no TDP)
    x: float    # a distância horizontal desde o TDP [m]
    z: float    # a altura acima do fundo [m]
    r: float    # o raio de curvatura [m]


def _finito(nome: str, valor: float) -> float:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)) or not math.isfinite(valor):
        raise ErroEntrada("erro.nao_finito", nome=nome, valor=valor)
    return float(valor)


def resolver(h: float, theta: float) -> Catenaria:
    """h [m] > 0 e θ [°] em (0, 90) → a, S e X (o docstring do módulo). θ = 0 (o topo vertical) não tem catenária
    (a = 0, o cabo cai a prumo); θ = 90° (o topo horizontal) não toca o fundo."""
    h, theta = _finito("h", h), _finito("theta", theta)
    if h <= 0.0:
        raise ErroEntrada("erro.catenaria.altura", valor=h)
    if not 0.0 < theta < 90.0:
        raise ErroEntrada("erro.catenaria.angulo", valor=theta)
    seno = math.sin(math.radians(theta))
    um_menos_seno = 2.0 * math.sin(math.radians(90.0 - theta) / 2.0) ** 2
    a = h * seno / um_menos_seno
    cotangente = math.cos(math.radians(theta)) / seno
    return Catenaria(h, theta, a, a * cotangente, a * math.asinh(cotangente))


def no_arco(cat: Catenaria, s_tdp: float) -> tuple[float, float, float]:
    """(x, z, R) no ponto a s_tdp [m] do TDP ao longo do arco (0 ≤ s_tdp ≤ S; o docstring do módulo)."""
    a = cat.a
    raiz = math.hypot(a, s_tdp)
    return (a * math.asinh(s_tdp / a), s_tdp * s_tdp / (raiz + a), (a * a + s_tdp * s_tdp) / a)


def perfil(cat: Catenaria, passo: float) -> list[PontoCatenaria]:
    """Os pontos do TOPO ao TDP, um a cada `passo` [m] de arco medido do TDP (s_tdp = k·passo), mais o topo exato
    (s_tdp = S) quando o passo não cai nele. O TDP (o menor raio) e o topo entram sempre."""
    passo = _finito("passo", passo)
    if passo <= 0.0:
        raise ErroEntrada("erro.catenaria.passo", valor=passo)
    comprimento = _finito("comprimento", cat.comprimento)
    inteiros = comprimento // passo                   # em float: um passo minúsculo dá mais do que cabe na memória, ou inf
    if inteiros >= PONTOS_MAX:                         # recusa-se ANTES de fazer a lista
        quantos = inteiros + 1.0 + (math.fmod(comprimento, passo) > 0.0)
        raise ErroEntrada("erro.catenaria.pontos_demais", n=int(quantos) if quantos <= 2.0 ** 53 else quantos,
                          maximo=PONTOS_MAX)
    n = int(inteiros)
    while n > 0 and n * passo > comprimento:
        n -= 1
    arcos = [k * passo for k in range(n + 1)]
    if arcos[-1] < comprimento:
        arcos.append(comprimento)
    if len(arcos) > PONTOS_MAX:
        raise ErroEntrada("erro.catenaria.pontos_demais", n=len(arcos), maximo=PONTOS_MAX)
    pontos = []
    for s_tdp in reversed(arcos):
        x, z, r = no_arco(cat, s_tdp)
        pontos.append(PontoCatenaria(cat.comprimento - s_tdp, x, z, r))
    return pontos
