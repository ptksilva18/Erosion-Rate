"""A ALTURA DA PRIMEIRA CÉLULA junto da parede: a que dá o y⁺ pedido, estimada antes da simulação, e a comparação dela com
o grão de areia (a referência de cálculo, Apêndice C, C.6).

O y⁺ é o do CENTRO da primeira célula, a meia altura dela: y⁺ = (h1/2)·u_τ·ρ/μ. A velocidade de atrito sai do escoamento
desenvolvido num tubo LISO, u_τ = U·√(λ/8), com o fator de atrito λ (o de Darcy) de

    McKeon, Zagarola e Smits (2005, eq. 3.5), 10·10³ ≤ Re ≤ 30·10⁶ (dentro de 1.4 % dos ensaios deles):
        1/√λ = 1.920·log10(Re·√λ) − 0.475 − 7.04/(Re·√λ)^0.55
    Blasius (1913), 4000 ≤ Re < 10·10³:   λ = 0.3164·Re^(−1/4)

É uma ESTIMATIVA: numa curva o atrito varia em volta do tubo, e o y⁺ de verdade só sai da simulação. Abaixo de Re = 4000 o
escoamento não é turbulento de todo e o y⁺ não diz a altura: ela tem de ser informada.

ONDE O y⁺ SERVE. A lei de parede do modelo de turbulência supõe o centro da célula na região logarítmica:
  - em baixo, y⁺ ≥ 30: entre 5 e 30 fica a camada de transição (Pope, 2000, cap. 7);
  - em cima, y ≤ 0.12·R, isto é y⁺ ≤ 0.12·R⁺ com R⁺ = R·u_τ/ν (McKeon, Zagarola e Smits, 2005, secção 2).

O GRÃO. O C.6 diz que uma primeira célula da mesma ordem de grandeza do diâmetro da partícula dá resultado não físico. Aqui
«mesma ordem» é a razão entre os dois menor que 10, para cima ou para baixo (a decisão D-2026-12-22-4). O C.6 não diz qual
altura usar: diz para fazer o estudo com alturas diferentes. Por isso sai um aviso, com os dois valores de y⁺ que tirariam a
célula dessa faixa, e não uma recusa.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from core.dnv.avisos import Aviso, ErroEntrada

RE_TURBULENTO = 4000.0
RE_MCKEON = 10.0e3          # abaixo, a de Blasius
RE_MCKEON_MAXIMO = 30.0e6   # acima, a correlação é extrapolada: vai com aviso
Y_MAIS_MINIMO = 30.0
FRACAO_LOG = 0.12           # o teto da região logarítmica, em raios do tubo
MESMA_ORDEM = 10.0          # a razão entre a célula e o grão que ainda é «a mesma ordem de grandeza»


@dataclass(frozen=True)
class PrimeiraCelula:
    d: float                 # o diâmetro da estimativa: o menor do alvo, onde se escoa mais depressa [m]
    u: float                 # a velocidade nele [m/s]
    re: float
    atrito: float | None     # λ de Darcy; None fora do regime turbulento
    u_tau: float | None      # [m/s]
    y_mais: float | None     # o do centro da célula
    y_mais_teto: float | None    # 0.12·R⁺
    h1: float                # a altura [m]
    d_p: float               # o grão [m]
    avisos: tuple[Aviso, ...] = ()

    @property
    def razao_grao(self) -> float:
        """A altura da célula em diâmetros do grão."""
        return self.h1 / self.d_p

    def y_mais_de(self, h: float) -> float | None:
        """O y⁺ de uma célula de altura `h`; o y⁺ é proporcional a ela."""
        return None if self.y_mais is None else self.y_mais * h / self.h1


def fator_atrito(re: float) -> float:
    """λ de Darcy do tubo liso com o escoamento desenvolvido (o docstring do módulo); Re ≥ 4000."""
    if re < RE_TURBULENTO:
        raise ValueError(re)
    if re < RE_MCKEON:
        return 0.3164 / re ** 0.25
    x = 8.0                                     # 1/√λ; a iteração contrai (a derivada do lado direito é < 0.2)
    for _ in range(200):
        w = re / x                              # Re·√λ
        novo = 1.920 * math.log10(w) - 0.475 - 7.04 / w ** 0.55
        if abs(novo - x) <= 1.0e-15 * novo:
            break
        x = novo
    return 1.0 / (novo * novo)


def primeira_celula(*, y_mais: float, h1: float | None, d: float, u: float, rho: float, mu: float,
                    d_p: float) -> PrimeiraCelula:
    """A altura que dá `y_mais`, ou a informada (`h1` [m]) com o y⁺ que ela dá."""
    re = rho * u * d / mu
    if re < RE_TURBULENTO:
        if h1 is None:
            raise ErroEntrada("erro.cfd.malha_re_baixo", re=re, minimo=RE_TURBULENTO)
        return PrimeiraCelula(d, u, re, None, None, None, None, h1, d_p, tuple(_grao(h1, d_p, None, None)))
    atrito = fator_atrito(re)
    u_tau = u * math.sqrt(atrito / 8.0)
    por_altura = u_tau * rho / mu / 2.0          # y⁺ por metro de altura da célula
    if h1 is None:
        h1 = y_mais / por_altura
    else:
        y_mais = h1 * por_altura
    teto = FRACAO_LOG * (d / 2.0) * u_tau * rho / mu
    avisos: list[Aviso] = []
    if re > RE_MCKEON_MAXIMO:
        avisos.append(Aviso("aviso.cfd.malha_re_alto", {"re": re, "maximo": RE_MCKEON_MAXIMO}))
    if teto < Y_MAIS_MINIMO:     # o tubo todo é camada de transição: nenhuma altura serve à lei de parede
        avisos.append(Aviso("aviso.cfd.malha_sem_log", {"teto": teto, "minimo": Y_MAIS_MINIMO}))
    elif y_mais < Y_MAIS_MINIMO:
        avisos.append(Aviso("aviso.cfd.malha_y_baixo", {"valor": y_mais, "minimo": Y_MAIS_MINIMO}))
    elif y_mais > teto:
        avisos.append(Aviso("aviso.cfd.malha_y_alto", {"valor": y_mais, "teto": teto}))
    avisos += _grao(h1, d_p, por_altura, teto)
    return PrimeiraCelula(d, u, re, atrito, u_tau, y_mais, teto, h1, d_p, tuple(avisos))


def _grao(h1: float, d_p: float, por_altura: float | None, teto: float | None) -> list[Aviso]:
    """O aviso da célula da mesma ordem de grandeza do grão, com o y⁺ que a tira da faixa por cima, quando ele ainda cabe
    na região logarítmica (por baixo, ele quase sempre cai na camada de transição: o aviso diz os dois)."""
    if not d_p / MESMA_ORDEM < h1 < d_p * MESMA_ORDEM:
        return []
    h, d, razao = h1 * 1.0e6, d_p * 1.0e6, h1 / d_p
    if por_altura is None or teto is None:
        return [Aviso("aviso.cfd.malha_grao_sem_y", {"h": h, "d": d, "razao": razao})]
    acima, abaixo = por_altura * d_p * MESMA_ORDEM, por_altura * d_p / MESMA_ORDEM
    if acima <= teto:
        return [Aviso("aviso.cfd.malha_grao", {"h": h, "d": d, "razao": razao, "acima": acima, "abaixo": abaixo})]
    return [Aviso("aviso.cfd.malha_grao_sem_teto", {"h": h, "d": d, "razao": razao, "acima": acima, "abaixo": abaixo,
                                                    "teto": teto})]
