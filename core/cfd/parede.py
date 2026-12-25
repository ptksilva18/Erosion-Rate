"""O PERFIL DA PAREDE de um tubo da malha, no plano que passa pelo eixo: o raio dela ao longo da linha de centro, em pedaços, e a
curva paralela a ela, à distância e para dentro do escoamento, onde as camadas acabam (core/cfd/malha_tubo.py).

Um PEDAÇO é uma reta (o tubo, ou o cone de uma redução) ou um cordão de solda (core/cfd/cordao.py), um arco de raio ρ que entra no
tubo. A inclinação da parede é positiva quando o tubo fecha. Com s ao longo do eixo, r a distância a ele e β a inclinação:
    na reta     a tangente é (cos β, −sen β) e a normal para dentro (−sen β, −cos β);
    no cordão   s = s_c + ρ·sen ψ e r = R + ρ·cos α − ρ·cos ψ, com ψ de −α a α; a inclinação é −ψ, e a paralela é o arco de raio
                ρ + e com o mesmo centro.

NUMA QUINA, em que dois pedaços se encontram com inclinações diferentes, a linha da malha é a que vai do canto da parede ao ponto
em que as duas paralelas se cruzam: fica à distância e das duas paredes. `_encontro` diz quanto esse ponto anda, em cada paralela, a
partir do pé da normal de cada pedaço. Entre duas retas são e·tan(γ/2) para cada lado, γ a diferença das inclinações. Entre uma
reta e um arco, com γ a diferença medida da reta para o arco no sentido em que os dois se afastam do canto, o ponto anda na reta
    v = √((ρ + e)² − (ρ·cos γ + e)²) − ρ·sen γ     para longe do arco,
e no arco o ângulo entre ψ = α e o do ponto, ψ' = acos((ρ·cos γ + e)/(ρ + e)), para dentro dele. Dois cordões iguais encostados
cruzam-se no plano entre eles, em ψ' = asen(ρ·sen α/(ρ + e)).

O desvio se desfaz ao longo da parede em ALCANCE_QUINA vezes ele mesmo. `espessura_maxima` é a maior distância e em que os desvios
das duas pontas de um pedaço ainda cabem nele.
"""
from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from core.cfd.cordao import Cordao
from core.cfd.esquadria import ALCANCE_QUINA

BISSECOES = 60


@dataclass(frozen=True)
class Pedaco:
    s0: float                      # na linha do tubo [m]
    s1: float
    raio0: float                   # o da parede em s0 e em s1 [m]; num cordão, os dois são o do tubo
    raio1: float
    cordao: Cordao | None = None

    @property
    def inclinacao(self) -> float:
        """A de uma reta [rad]; positiva quando o tubo fecha."""
        return math.atan((self.raio0 - self.raio1) / (self.s1 - self.s0))

    @property
    def _centro(self) -> float:
        return (self.s0 + self.s1) / 2.0

    def _psi(self, s: np.ndarray) -> np.ndarray:
        return np.arcsin(np.clip((s - self._centro) / self.cordao.raio, -math.sin(self.cordao.angulo), math.sin(self.cordao.angulo)))

    def raio(self, s: np.ndarray) -> np.ndarray:
        if self.cordao is not None:
            return self.raio0 - self.cordao.raio * (np.cos(self._psi(s)) - math.cos(self.cordao.angulo))
        return self.raio0 + (self.raio1 - self.raio0) * (s - self.s0) / (self.s1 - self.s0)

    @property
    def nas_pontas(self) -> tuple[float, float]:
        """A inclinação no começo e no fim [rad]."""
        if self.cordao is not None:
            return self.cordao.angulo, -self.cordao.angulo
        return self.inclinacao, self.inclinacao

    @property
    def comprimento(self) -> float:
        """O da parede [m]."""
        if self.cordao is not None:
            return self.cordao.comprimento
        return (self.s1 - self.s0) / math.cos(self.inclinacao)

    def dividir(self, n: int) -> list[float]:
        """Os n + 1 s que partem a parede do pedaço em n partes iguais; o primeiro e o último são s0 e s1, ao bit."""
        if self.cordao is None:
            meio = [self.s0 + (self.s1 - self.s0) * k / n for k in range(1, n)]
        else:
            meio = [self._centro + self.cordao.raio * math.sin(self.cordao.angulo * (2.0 * k / n - 1.0)) for k in range(1, n)]
        return [self.s0, *meio, self.s1]

    def ao_longo(self, s: np.ndarray) -> np.ndarray:
        """A distância do começo do pedaço, medida na parede [m]."""
        if self.cordao is not None:
            return self.cordao.raio * (self._psi(s) + self.cordao.angulo)
        return (s - self.s0) / math.cos(self.inclinacao)

    def paralela(self, s: np.ndarray, desvio: np.ndarray, e: float) -> tuple[np.ndarray, np.ndarray]:
        """(quanto o ponto se afasta de s ao longo do eixo, a distância dele ao eixo): o ponto da curva paralela à distância e, a
        `desvio` do pé da normal de s, medido nela."""
        if self.cordao is not None:
            rho = self.cordao.raio
            psi = self._psi(s) + desvio / (rho + e)
            return (self._centro + (rho + e) * np.sin(psi) - s,
                    self.raio0 + rho * math.cos(self.cordao.angulo) - (rho + e) * np.cos(psi))
        seno, cosseno = math.sin(self.inclinacao), math.cos(self.inclinacao)
        return desvio * cosseno - e * seno, self.raio(s) - desvio * seno - e * cosseno


def _encontro(antes: Pedaco, depois: Pedaco, e: float) -> tuple[float, float]:
    """Numa quina, quanto o cruzamento das duas paralelas anda em cada uma, positivo no sentido de s (o docstring do módulo)."""
    giro = depois.nas_pontas[0] - antes.nas_pontas[1]
    arco = antes.cordao or depois.cordao
    if arco is None:
        v = e * math.tan(giro / 2.0)
        return -v, v
    rho = arco.raio
    if antes.cordao is not None and depois.cordao is not None:       # iguais (a análise tem um cordão só): cruzam-se no meio
        v = (rho + e) * (arco.angulo - math.asin(rho * math.sin(arco.angulo) / (rho + e)))
        return -v, v
    psi = math.acos((rho * math.cos(giro) + e) / (rho + e))
    na_reta, no_arco = (rho + e) * math.sin(psi) - rho * math.sin(giro), (rho + e) * (giro - psi)
    return (-na_reta, no_arco) if depois.cordao is not None else (-no_arco, na_reta)


@dataclass(frozen=True)
class Parede:
    """Os pedaços seguidos da parede de um tubo."""

    pedacos: tuple[Pedaco, ...]

    @property
    def reta(self) -> bool:
        """Se o raio é o mesmo no tubo todo."""
        return len(self.pedacos) == 1 and self.pedacos[0].inclinacao == 0.0 and self.pedacos[0].cordao is None

    @property
    def menor_raio(self) -> float:
        """O do lugar mais estreito [m]."""
        return min(min(p.raio0, p.raio1) - (0.0 if p.cordao is None else p.cordao.altura) for p in self.pedacos)

    @property
    def quinas(self) -> tuple[float, ...]:
        """Os s em que a inclinação salta."""
        return tuple(p.s1 for p in self.pedacos[:-1])

    def _pedaco_de(self, s: np.ndarray) -> np.ndarray:
        return np.searchsorted(np.array(self.quinas), s, side="right")

    def raio(self, s: np.ndarray) -> np.ndarray:
        saida, qual = np.empty(len(s)), self._pedaco_de(s)
        for i, p in enumerate(self.pedacos):
            saida[qual == i] = p.raio(s[qual == i])
        return saida

    def _desvios(self, e: float) -> list[tuple[float, float]]:
        """Para cada pedaço, os desvios das quinas do começo e do fim dele; zero numa ponta do tubo."""
        cantos = [_encontro(p, q, e) for p, q in zip(self.pedacos, self.pedacos[1:])]
        return [(cantos[i - 1][1] if i > 0 else 0.0, cantos[i][0] if i < len(cantos) else 0.0)
                for i in range(len(self.pedacos))]

    def borda(self, s: np.ndarray, e: float) -> tuple[np.ndarray, np.ndarray]:
        """Para a estação em cada s: (quanto o fim das camadas dela se afasta de s ao longo do eixo, a distância dele ao eixo). As
        `quinas` têm de estar em s, ao bit."""
        z, r, qual = np.empty(len(s)), np.empty(len(s)), self._pedaco_de(s)
        for i, (p, (no_comeco, no_fim)) in enumerate(zip(self.pedacos, self._desvios(e))):
            quais = qual == i
            t = p.ao_longo(s[quais])
            desvio = np.zeros(len(t))
            for v, distancia in ((no_comeco, t), (no_fim, p.comprimento - t)):
                if v != 0.0:
                    desvio += v * np.maximum(1.0 - distancia / (ALCANCE_QUINA * abs(v)), 0.0)
            z[quais], r[quais] = p.paralela(s[quais], desvio, e)
        return z, r

    def reto_em_volta(self, s: float, e: float) -> tuple[float, float]:
        """(de onde, até onde) em volta de s a parede é a de um tubo reto e nenhum desvio das quinas a toca, com as camadas de espessura e; s duas
        vezes quando ali não é."""
        i = int(self._pedaco_de(np.array([s]))[0])
        p, (no_comeco, no_fim) = self.pedacos[i], self._desvios(e)[i]
        if p.cordao is not None or p.inclinacao != 0.0:
            return s, s
        return min(p.s0 + ALCANCE_QUINA * abs(no_comeco), s), max(p.s1 - ALCANCE_QUINA * abs(no_fim), s)

    def espessura_maxima(self, teto: float, plana0: float, plana1: float) -> float:
        """A maior distância e, até `teto`, em que os desvios das duas pontas de cada pedaço cabem nele, sem contar o que está
        antes de `plana0` e depois de `plana1`: as zonas inclinadas dos tês, que não chegam a uma quina."""
        espacos = [p.comprimento for p in self.pedacos]
        primeiro, ultimo = self.pedacos[0], self.pedacos[-1]
        espacos[0] -= float(primeiro.ao_longo(np.array([plana0]))[0])
        espacos[-1] -= ultimo.comprimento - float(ultimo.ao_longo(np.array([plana1]))[0])

        def cabe(e: float) -> bool:
            return all(ALCANCE_QUINA * (abs(a) + abs(b)) <= espaco for espaco, (a, b) in zip(espacos, self._desvios(e)))

        if self.reta or cabe(teto):
            return teto
        baixo, alto = 0.0, teto
        for _ in range(BISSECOES):
            meio = (baixo + alto) / 2.0
            baixo, alto = (meio, alto) if cabe(meio) else (baixo, meio)
        return baixo


def juntar(pedacos: Sequence[Pedaco]) -> Parede:
    """A parede, com as retas seguidas de mesma inclinação numa só."""
    saida: list[Pedaco] = []
    for p in pedacos:
        anterior = saida[-1] if saida else None
        if anterior is not None and anterior.cordao is None and p.cordao is None and anterior.inclinacao == p.inclinacao:
            saida[-1] = Pedaco(anterior.s0, p.s1, anterior.raio0, p.raio1)
        else:
            saida.append(p)
    return Parede(tuple(saida))
