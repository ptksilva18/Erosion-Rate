"""A LINHA DE CENTRO exata de uma tubulação, em peças parametrizadas pelo COMPRIMENTO DE ARCO s [m], no sentido do
escoamento, no sistema da rota (x leste, y norte, z para cima; core/geometria/rota.py).

Uma peça responde por: `comprimento` (L), `ponto(s)`, `tangente(s)` (unitária, no sentido do escoamento), `raio(s)` (o de
curvatura; `math.inf` na reta), `normal(s)` (unitária, para o centro da curvatura; None na reta), `parte(a, b)` (a mesma
peça de s = a a s = b) e `invertida()` (o escoamento ao contrário). Com 0 ≤ s ≤ L, contado do começo da peça:

  Reta         p(s) = p0 + s·t
  Arco         o círculo de raio R tangente a t em p0, com o centro em p0 + R·n (n unitária, perpendicular a t):
                   p(s) = p0 + R·sen φ·t + 2R·sen²(φ/2)·n,      φ = s/R      (R·(1 − cos φ) na forma sem cancelamento)
                   t(s) = cos φ·t + sen φ·n,                    n(s) = −sen φ·t + cos φ·n
  ArcoCatenaria  o trecho σ de `sigma0` a `sigma1` da catenária de parâmetro a (core/geometria/catenaria.py), com σ o
                   arco desde o TDP, o TDP no ponto `tdp` e `h` a direção horizontal do TDP para o topo:
                   p(σ) = tdp + a·asinh(σ/a)·h + [σ²/(√(a²+σ²) + a)]·k
                   dp/dσ = (a·h + σ·k)/√(a²+σ²),                R(σ) = (a² + σ²)/a
               O escoamento sobe (sigma1 > sigma0) ou desce (sigma1 < sigma0): t = ±dp/dσ.

As três são exatas: nenhuma amostra nem corda. A tela e a malha é que tomam pontos delas.

A `LinhaCentro` junta os `Segmento`s (uma peça, o que ela é e os diâmetros nas duas pontas) e responde pelas mesmas
perguntas no s da linha inteira. Onde duas peças se encontram, vale a de jusante (o s é o começo dela); num tê cego e no
eixo da gaiola de um choke a tangente salta ali, e só ali.
"""
from __future__ import annotations

import bisect
import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, replace

from core.geometria.malha3d import Ponto3, diferenca, norma, soma, vetorial, vezes

VERTICAL: Ponto3 = (0.0, 0.0, 1.0)
# o que um segmento é
TIPOS = TUBO, CURVA, REDUCAO, RISER, EXTENSAO, CHOKE = "tubo", "curva", "reducao", "riser", "extensao", "choke"


def acumular(valores: Iterable[float]) -> list[float]:
    """As somas parciais [0, v1, v1 + v2, …], com a compensação de Neumaier (o s do fim de milhares de peças não
    acumula o arredondamento de cada uma)."""
    saida = [0.0]
    total, compensacao = 0.0, 0.0
    for v in valores:
        t = total + v
        compensacao += ((total - t) + v) if abs(total) >= abs(v) else ((v - t) + total)
        total = t
        saida.append(total + compensacao)
    return saida


@dataclass(frozen=True)
class Reta:
    inicio: Ponto3
    direcao: Ponto3          # unitária
    comprimento: float

    def ponto(self, s: float) -> Ponto3:
        return soma(self.inicio, vezes(s, self.direcao))

    def tangente(self, _s: float) -> Ponto3:
        return self.direcao

    def normal(self, _s: float) -> None:
        return None

    def raio(self, _s: float) -> float:
        return math.inf

    def parte(self, a: float, b: float) -> Reta:
        return Reta(self.ponto(a), self.direcao, b - a)

    def invertida(self) -> Reta:
        return Reta(self.ponto(self.comprimento), vezes(-1.0, self.direcao), self.comprimento)


@dataclass(frozen=True)
class Arco:
    inicio: Ponto3
    direcao: Ponto3          # a tangente no começo, unitária
    centro_para: Ponto3      # n: do começo para o centro, unitária e perpendicular à tangente
    raio_curva: float        # [m]
    comprimento: float       # R·(o ângulo varrido)

    @property
    def angulo(self) -> float:
        """O ângulo varrido [rad]."""
        return self.comprimento / self.raio_curva

    @property
    def centro(self) -> Ponto3:
        return soma(self.inicio, vezes(self.raio_curva, self.centro_para))

    def ponto(self, s: float) -> Ponto3:
        phi = s / self.raio_curva
        meio = math.sin(phi / 2.0)
        return soma(self.inicio, soma(vezes(self.raio_curva * math.sin(phi), self.direcao),
                                      vezes(2.0 * self.raio_curva * meio * meio, self.centro_para)))

    def tangente(self, s: float) -> Ponto3:
        phi = s / self.raio_curva
        return soma(vezes(math.cos(phi), self.direcao), vezes(math.sin(phi), self.centro_para))

    def normal(self, s: float) -> Ponto3:
        phi = s / self.raio_curva
        return soma(vezes(-math.sin(phi), self.direcao), vezes(math.cos(phi), self.centro_para))

    def raio(self, _s: float) -> float:
        return self.raio_curva

    def parte(self, a: float, b: float) -> Arco:
        return Arco(self.ponto(a), self.tangente(a), self.normal(a), self.raio_curva, b - a)

    def invertida(self) -> Arco:
        fim = self.comprimento
        return Arco(self.ponto(fim), vezes(-1.0, self.tangente(fim)), self.normal(fim), self.raio_curva, fim)


@dataclass(frozen=True)
class ArcoCatenaria:
    a: float                 # H/w = o raio no TDP [m]
    tdp: Ponto3
    horizontal: Ponto3       # do TDP para o topo, unitária e horizontal
    sigma0: float            # o arco desde o TDP no começo e no fim (no sentido do escoamento) [m]
    sigma1: float

    @property
    def comprimento(self) -> float:
        return abs(self.sigma1 - self.sigma0)

    @property
    def _sentido(self) -> float:
        return 1.0 if self.sigma1 >= self.sigma0 else -1.0

    def _sigma(self, s: float) -> float:
        return self.sigma0 + self._sentido * s

    def ponto(self, s: float) -> Ponto3:
        sigma = self._sigma(s)
        x = self.a * math.asinh(sigma / self.a)
        z = sigma * sigma / (math.hypot(self.a, sigma) + self.a)
        return soma(self.tdp, soma(vezes(x, self.horizontal), vezes(z, VERTICAL)))

    def tangente(self, s: float) -> Ponto3:
        sigma = self._sigma(s)
        raiz = math.hypot(self.a, sigma)
        return vezes(self._sentido, soma(vezes(self.a / raiz, self.horizontal), vezes(sigma / raiz, VERTICAL)))

    def normal(self, s: float) -> Ponto3:
        """Para o centro da curvatura: o lado de cima da linha (a catenária abre para cima)."""
        sigma = self._sigma(s)
        raiz = math.hypot(self.a, sigma)
        return soma(vezes(-sigma / raiz, self.horizontal), vezes(self.a / raiz, VERTICAL))

    def raio(self, s: float) -> float:
        sigma = self._sigma(s)
        return (self.a * self.a + sigma * sigma) / self.a

    def parte(self, a: float, b: float) -> ArcoCatenaria:
        return replace(self, sigma0=self._sigma(a), sigma1=self._sigma(b))

    def invertida(self) -> ArcoCatenaria:
        return replace(self, sigma0=self.sigma1, sigma1=self.sigma0)


Peca = Reta | Arco | ArcoCatenaria


@dataclass(frozen=True)
class Segmento:
    """Uma peça da linha de centro e o tubo em volta dela: `tipo` (TUBO, CURVA, REDUCAO, RISER, EXTENSAO), `item` (o
    índice do componente na base: o da cor dos desenhos; None numa extensão) e o diâmetro interno nas duas pontas [m]."""

    peca: Peca
    tipo: str
    item: int | None
    d0: float
    d1: float

    @property
    def comprimento(self) -> float:
        return self.peca.comprimento

    def parte(self, a: float, b: float) -> Segmento:
        """O segmento de s = a a s = b (locais); o diâmetro varia em linha reta entre as duas pontas (o cone)."""
        comprimento = self.comprimento
        if a == 0.0 and b == comprimento:
            return self
        if self.d0 == self.d1:
            return replace(self, peca=self.peca.parte(a, b))
        inclinacao = (self.d1 - self.d0) / comprimento
        return replace(self, peca=self.peca.parte(a, b), d0=self.d0 + inclinacao * a, d1=self.d0 + inclinacao * b)

    def invertido(self) -> Segmento:
        return replace(self, peca=self.peca.invertida(), d0=self.d1, d1=self.d0)


class LinhaCentro:
    """Os segmentos em sequência, com o s [m] de 0 (o começo) a `comprimento` (o docstring do módulo)."""

    def __init__(self, segmentos: Sequence[Segmento]) -> None:
        if not segmentos:
            raise ValueError("linha sem segmentos")
        self.segmentos = tuple(segmentos)
        self.s = tuple(acumular(seg.comprimento for seg in self.segmentos))   # o s de cada emenda (n + 1 valores)

    @property
    def comprimento(self) -> float:
        return self.s[-1]

    def dentro(self, s: float) -> float:
        """O s da linha mais perto de `s`: o pé de um cordão de solda no primeiro ou no último nó passa da ponta dela."""
        return min(max(s, 0.0), self.comprimento)

    def _achar(self, s: float) -> tuple[int, float]:
        """(o índice do segmento, o s dentro dele); numa emenda, o de jusante. Fora da linha, ValueError."""
        if not 0.0 <= s <= self.comprimento:
            raise ValueError(f"s = {s!r} fora de [0, {self.comprimento!r}]")
        i = min(bisect.bisect_right(self.s, s) - 1, len(self.segmentos) - 1)
        return i, min(s - self.s[i], self.segmentos[i].comprimento)

    def ponto(self, s: float) -> Ponto3:
        i, local = self._achar(s)
        return self.segmentos[i].peca.ponto(local)

    def tangente(self, s: float) -> Ponto3:
        i, local = self._achar(s)
        return self.segmentos[i].peca.tangente(local)

    def normal(self, s: float) -> Ponto3 | None:
        i, local = self._achar(s)
        return self.segmentos[i].peca.normal(local)

    def raio(self, s: float) -> float:
        i, local = self._achar(s)
        return self.segmentos[i].peca.raio(local)

    def diametro(self, s: float) -> float:
        i, local = self._achar(s)
        seg = self.segmentos[i]
        return seg.d0 if seg.d0 == seg.d1 else seg.d0 + (seg.d1 - seg.d0) * local / seg.comprimento

    def recortar(self, a: float, b: float) -> list[Segmento]:
        """Os segmentos de s = a a s = b, os das pontas cortados no lugar exato. a < b, dentro da linha."""
        if not 0.0 <= a < b <= self.comprimento:
            raise ValueError(f"recorte [{a!r}, {b!r}] fora de [0, {self.comprimento!r}]")
        saida: list[Segmento] = []
        for i, seg in enumerate(self.segmentos):
            ini, fim = max(a, self.s[i]), min(b, self.s[i + 1])
            if fim > ini:
                local0 = 0.0 if ini == self.s[i] else ini - self.s[i]
                local1 = seg.comprimento if fim == self.s[i + 1] else fim - self.s[i]
                saida.append(seg.parte(local0, local1))
        return saida

    def so_retas(self, a: float, b: float) -> bool:
        """Se a linha é só de retas entre s = a e s = b."""
        return all(isinstance(seg.peca, Reta) for seg in self.recortar(a, b))

    def menor_raio(self, a: float, b: float) -> float:
        """O menor raio de curvatura da linha entre s = a e s = b [m] (`math.inf` se é reta). Exato: o raio de uma reta e
        o de um arco são constantes, e o da catenária, (a² + σ²)/a, é menor na ponta mais perto do TDP (σ ≥ 0)."""
        menores = [min(seg.peca.raio(0.0), seg.peca.raio(seg.comprimento)) for seg in self.recortar(a, b)]
        return min(menores)

    def invertida(self) -> LinhaCentro:
        return LinhaCentro([seg.invertido() for seg in reversed(self.segmentos)])


def angulo_entre(u: Ponto3, v: Ponto3) -> float:
    """O ângulo entre duas direções [rad], de 0 a π (atan2: exato perto dos dois extremos)."""
    return math.atan2(norma(vetorial(u, v)), u[0] * v[0] + u[1] * v[1] + u[2] * v[2])


def distancia(a: Ponto3, b: Ponto3) -> float:
    return norma(diferenca(a, b))
