"""A MEIA-ESQUADRIA dos três tubos de um tê: como as estações da malha passam de planas, longe do cruzamento, aos planos em que
os tubos se encontram.

Os três tubos têm o mesmo raio R e os eixos se cruzam no nó. O tronco chega na direção a, o ramal sai na direção b, a δ de a, e a
perna cega continua o tronco. A DOBRA é a reta que passa pelo nó, perpendicular aos dois eixos. Os cilindros se encontram em três
semiplanos que saem dela:
    tronco com ramal    pelo canto de montante da boca, na direção b − a, a bissetriz entre −a e b;
    ramal com cega      pelo canto de jusante, na direção a + b, a bissetriz entre a e b;
    tronco com cega     do lado oposto ao ramal, perpendicular a a.
Num eixo e na distância x à dobra medida na seção, cada semiplano é uma inclinação f: o ponto fica a f·x do nó ao longo do eixo.
Com t = tan(δ/2), do lado do ramal o tronco acaba em −t·x e a cega começa em x/t; o ramal começa em t·x do lado de montante e em
x/t do lado de jusante; do lado oposto ao ramal a inclinação é zero (`do_te`). Os cantos da boca, x = R, são os de
core/cfd/tracado.boca_do_te.

DA ESTAÇÃO PLANA À ESQUADRIA. Numa zona de comprimento L, do nó à última estação plana, a inclinação de cada estação cresce de 0
a f: F(u) = f·φ(u), com u de 0 (a plana) a 1 (o nó). A parede do lado mais curto, o do canto, tem as mesmas células que o eixo num
comprimento L − |f|·R: elas ali são φ′ menores. φ′ não salta: cresce em linha reta numa parte ρ da zona e fica constante no resto,

    φ(u) = c·u²/(2ρ) até u = ρ e c·(u − ρ/2) depois,      c = 1/(1 − ρ/2)

e ρ é o maior, até 1, que deixa a célula do canto com pelo menos metade da média dela: com β = |f|·R/L, ρ = 2·(1 − β)/(1 + β).

NAS CAMADAS as linhas são perpendiculares à parede, e não podem seguir o plano inclinado: um ponto à profundidade e da parede,
no raio que faz θ com a direção da dobra para fora, fica em

    F·|cos θ|·(R − λ·e)

com λ = 0 nas estações longe do nó (a mesma distância em todas as profundidades: a linha é a normal da parede) e λ = 1 no nó (o
plano da esquadria, de que três tubos partilham os pontos). Entre os dois λ cai como a bissetriz de uma quina
(core/cfd/malha_tubo.py): em ALCANCE_QUINA vezes o desvio que ela dá na borda das camadas. Das camadas ao eixo, a estação são
dois semiplanos que saem do diâmetro da dobra e passam pela borda das camadas.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

ALCANCE_QUINA = 3.0        # em quanto o desvio da bissetriz se desfaz, em vezes ele mesmo (as linhas não se cruzam: > 1)


@dataclass(frozen=True)
class Esquadria:
    """A ponta de um tubo num tê. `quarto`: a direção do lado de fora da dobra do escoamento na seção (core/cfd/topologia.py);
    `fora` e `dentro`: a inclinação f dos dois lados da dobra, o de fora e o outro, com o sinal do deslocamento no sentido do
    escoamento; `plana`: a estação do tubo em que a zona inclinada começa."""

    plana: int
    quarto: int
    fora: float
    dentro: float

    @property
    def maior(self) -> float:
        return max(abs(self.fora), abs(self.dentro))


@dataclass(frozen=True)
class Inclinacoes:
    """As dos três tubos de um tê: (do lado de fora da dobra, do lado de dentro)."""

    chega: tuple[float, float]
    sai: tuple[float, float]
    cega: tuple[float, float]


def do_te(delta: float) -> Inclinacoes:
    """`delta` [rad]: o ângulo entre o tronco e o ramal. O lado de fora é, no tronco e na cega, o oposto ao ramal; no ramal, o de
    jusante."""
    t = math.tan(delta / 2.0)
    return Inclinacoes((0.0, -t), (1.0 / t, t), (0.0, 1.0 / t))


def parte_da_inclinacao(u: np.ndarray, beta: float) -> np.ndarray:
    """φ(u) do docstring do módulo; β < 1."""
    rampa = min(1.0, 2.0 * (1.0 - beta) / (1.0 + beta))
    c = 1.0 / (1.0 - rampa / 2.0)
    return np.where(u < rampa, c * u * u / (2.0 * rampa), c * (u - rampa / 2.0))


def rampa(e: Esquadria, distancia: np.ndarray, raio: float, espessura: float) -> tuple[np.ndarray, np.ndarray]:
    """(φ, λ) de cada estação da zona. `distancia`: a de cada uma ao nó, ao longo do eixo, da plana (a primeira) ao nó (a última,
    zero) [m]."""
    zona = float(distancia[0])
    beta = e.maior * raio / zona
    u = 1.0 - distancia / zona
    phi = parte_da_inclinacao(u, beta)
    phi[-1] = 1.0
    no_canto = distancia - e.maior * raio * (1.0 - phi)          # da estação ao plano da esquadria, na parede do canto
    lam = np.maximum(1.0 - no_canto / (ALCANCE_QUINA * e.maior * espessura), 0.0)
    lam[-1] = 1.0
    return phi, lam
