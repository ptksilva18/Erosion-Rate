"""A FAIXA DE CORES de um campo: que valor fica em cada lugar dela, do mínimo (0) ao máximo (1), em escala linear ou logarítmica:

    linear          f = (v − a)/(b − a)
    logarítmica     f = ln(v/a)/ln(b/a),  com a > 0

com a o mínimo e b o máximo. Um valor fora dela leva a cor da ponta mais perto. A escolhida pelo usuário para um campo (`FaixaPedida`) diz só o que ele
quer mudar; o que falta é o menor e o maior valor do que se desenha. Numa escala logarítmica o mínimo que falta é o menor valor acima de zero, e um campo que
não tem nenhum fica na linear.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

MARCAS = 5                   # os números da faixa: os dois extremos e três entre eles
MARCAS_LOG = 7               # os mais que a logarítmica tem; as potências de dez que não cabem saem uma sim e outra não
FOLGA_DA_PONTA = 0.06        # uma potência de dez mais perto de um extremo do que isto, em partes da faixa, não leva número: os dois cobriam-se


@dataclass(frozen=True)
class Faixa:
    minimo: float
    maximo: float
    logaritmica: bool = field(default=False, kw_only=True)

    @property
    def vazia(self) -> bool:
        """Um campo com um valor só."""
        return self.maximo <= self.minimo

    def fracoes(self, valores: np.ndarray) -> np.ndarray:
        """De 0 a 1; tudo 0 numa faixa vazia."""
        v = np.asarray(valores, dtype=float)
        if self.vazia:
            return np.zeros(v.shape)
        if self.logaritmica:
            return np.minimum(np.log(np.maximum(v, self.minimo) / self.minimo) / math.log(self.maximo / self.minimo), 1.0)
        return np.clip((v - self.minimo) / (self.maximo - self.minimo), 0.0, 1.0)

    def valor(self, fracao: float) -> float:
        if fracao <= 0.0 or self.vazia:
            return self.minimo
        if fracao >= 1.0:
            return self.maximo
        if self.logaritmica:
            return self.minimo * (self.maximo / self.minimo) ** fracao
        return self.minimo + (self.maximo - self.minimo) * fracao

    def marcas(self, n: int = MARCAS) -> list[tuple[float, float]]:
        """(o lugar, o valor) de cada número: `n` a espaços iguais, com as duas pontas; na logarítmica, as pontas e as potências de dez entre elas quando há
        pelo menos duas. Uma faixa vazia tem um só."""
        if self.vazia:
            return [(0.5, self.minimo)]
        if self.logaritmica:
            potencias = self._potencias()
            if len(potencias) >= 2:
                return [(0.0, self.minimo), *potencias, (1.0, self.maximo)]
        return [(i / (n - 1), self.valor(i / (n - 1))) for i in range(n)]

    def _potencias(self) -> list[tuple[float, float]]:
        expoentes = range(math.floor(math.log10(self.minimo)), math.ceil(math.log10(self.maximo)) + 1)
        todas = [(float(self.fracoes(np.array([10.0 ** k]))[0]), 10.0 ** k) for k in expoentes if self.minimo < 10.0 ** k < self.maximo]
        dentro = [(f, v) for f, v in todas if FOLGA_DA_PONTA <= f <= 1.0 - FOLGA_DA_PONTA]
        return dentro[::max(1, math.ceil(len(dentro) / (MARCAS_LOG - 2)))]


@dataclass(frozen=True)
class FaixaPedida:
    """O que o usuário escolheu; None: o do que se desenha."""

    minimo: float | None = None
    maximo: float | None = None
    logaritmica: bool = False

    @property
    def do_comeco(self) -> bool:
        """Se nada mudou."""
        return self == FaixaPedida()

    def em(self, *valores: np.ndarray) -> Faixa:
        """A do campo com esses valores todos."""
        menor, maior = min(float(np.min(v)) for v in valores), max(float(np.max(v)) for v in valores)
        logaritmica = self.logaritmica and (self.maximo if self.maximo is not None else maior) > 0.0
        if logaritmica and self.minimo is None:
            positivos = [float(np.min(v[v > 0.0])) for v in valores if np.any(v > 0.0)]
            menor, logaritmica = (min(positivos), True) if positivos else (menor, False)
        a = menor if self.minimo is None else self.minimo
        b = maior if self.maximo is None else self.maximo
        if b < a:                                            # só um dos dois foi escolhido, e o campo está todo do outro lado dele
            a, b = (a, a) if self.maximo is None else (b, b)
        return Faixa(a, b, logaritmica=logaritmica and a > 0.0)
