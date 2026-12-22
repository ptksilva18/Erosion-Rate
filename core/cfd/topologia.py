"""A TOPOLOGIA da malha: quais pontos e quais células ela tem e quem é vizinho de quem, sem nenhuma coordenada.

A malha é feita de TUBOS, cada um com a mesma seção em «O» (core/cfd/secao_malha.py) repetida em todas as estações dele. Um
domínio sem tê é um tubo só. Num TÊ encontram-se três, cortados em meia-esquadria (core/cfd/esquadria.py): o que CHEGA (o
tronco), o que SAI (o ramal) e a perna CEGA. Os três têm em comum a dobra, o diâmetro da seção perpendicular ao plano do tê, que
parte a seção de cada um em duas metades, e cada metade é a de um vizinho:

    a última estação do que chega, do lado do ramal     = a primeira do que sai, do lado de montante   (o mesmo número na seção)
    a última estação do que chega, do outro lado         = a primeira da cega, do outro lado            (o mesmo número)
    a primeira estação da cega, do lado do ramal         = a primeira do que sai, do lado de jusante   (o número do espelho)

A seção do que sai é a do que chega girada em volta da dobra (core/cfd/varredura.py), e a da cega é a do que chega levada reto:
é o que faz os números baterem.

A NUMERAÇÃO: os tubos em ordem; em cada um, as estações em ordem; em cada estação, a numeração da seção. Um ponto de dois ou três
tubos tem um número só, o do primeiro deles.

A mesma classe numera a malha e o desenho de referência do gerador de blocos (core/cfd/referencia.py), que é uma malha com oito
faces em volta e uma célula por bloco.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from core.cfd import secao_malha
from core.cfd.secao_malha import Secao


@dataclass(frozen=True)
class Te:
    """Os índices dos três tubos de um tê, com chega < sai < cega, e a direção do lado de fora da dobra do escoamento (o oposto
    do ramal) na seção: `quarto` quartos de volta a partir de e1, no sentido de e2."""

    chega: int
    sai: int
    cega: int
    quarto: int


class Topologia:
    def __init__(self, secao: Secao, n_estacoes: Sequence[int], tes: Sequence[Te] = ()) -> None:
        self.secao = secao
        self.n_estacoes = tuple(n_estacoes)
        self.tes = tuple(tes)
        n = secao.n_pontos
        saem, cegas = {te.sai: te for te in tes}, {te.cega: te for te in tes}
        self._primeira: list[np.ndarray] = []      # os números da primeira estação de cada tubo
        self._proprios: list[np.ndarray] = []      # quais deles são deste tubo, e não de um anterior
        self._base: list[int] = []                 # o número do primeiro ponto da segunda estação
        total = 0
        for tubo, estacoes in enumerate(self.n_estacoes):
            if tubo in cegas:
                te = cegas[tubo]
                lado = secao_malha.lados(secao, te.quarto)
                primeira = np.where(lado >= 0, self.ultima(te.chega),
                                    self._primeira[te.sai][secao_malha.espelho(secao, te.quarto)])
                proprios = np.zeros(n, dtype=bool)
            elif tubo in saem:
                te = saem[tubo]
                proprios = secao_malha.lados(secao, te.quarto) > 0
                primeira = self.ultima(te.chega).copy()
                primeira[proprios] = total + np.arange(int(proprios.sum()))
            else:
                proprios = np.ones(n, dtype=bool)
                primeira = total + np.arange(n)
            total += int(proprios.sum())
            self._primeira.append(primeira)
            self._proprios.append(proprios)
            self._base.append(total)
            total += n * (estacoes - 1)
        self.n_pontos = total

    @property
    def n_celulas(self) -> int:
        return self.secao.n_celulas * sum(n - 1 for n in self.n_estacoes)

    def ultima(self, tubo: int) -> np.ndarray:
        """Os números da última estação do tubo."""
        return self.numeros(tubo, self.n_estacoes[tubo] - 1)

    def numeros(self, tubo: int, estacao: int) -> np.ndarray:
        """Os números dos pontos de uma estação do tubo, na ordem da seção."""
        if estacao == 0:
            return self._primeira[tubo]
        n = self.secao.n_pontos
        return self._base[tubo] + (estacao - 1) * n + np.arange(n)

    def numerar(self, tubo: int, estacao: np.ndarray, na_secao: np.ndarray) -> np.ndarray:
        """O número de cada ponto dado pela estação dele no tubo e pelo número dele na seção."""
        return np.where(estacao == 0, self._primeira[tubo][na_secao],
                        self._base[tubo] + (estacao - 1) * self.secao.n_pontos + na_secao)

    def proprios(self, tubo: int) -> np.ndarray:
        """Quais pontos da primeira estação do tubo são numerados nele. Os das outras estações são todos."""
        return self._proprios[tubo]

    def base(self, tubo: int) -> int:
        """O número do primeiro ponto da segunda estação do tubo; daí em diante eles são seguidos."""
        return self._base[tubo]

    def celulas(self, tubo: int) -> np.ndarray:
        """(células do tubo, 8): os quatro pontos de montante e os quatro de jusante de cada uma, na ordem de um hexaedro."""
        q = secao_malha.quadrilateros(self.secao)
        return np.concatenate([np.hstack([self.numeros(tubo, k)[q], self.numeros(tubo, k + 1)[q]])
                               for k in range(self.n_estacoes[tubo] - 1)])
