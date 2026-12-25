"""MONTAR A MALHA por blocos de hexaedros: os pontos entram com o número deles, e cada bloco dá as células pelos números. Um bloco é uma grade de números
O[p, q, d]; dois blocos encostam-se por terem os mesmos números na face em comum.

O FORRO. As camadas da parede de um furo redondo não cabem numa grade de quadriláteros: o contorno do quadrado tem quatro cantos, e no círculo não há nenhum.
Um bloco FORRADO (a dilatação de uma camada dual da malha, Mitchell e Tautges, 1995) resolve isso sem mexer no que está em volta: os pontos das faces de fora
dele ficam onde estão, o miolo encolhe para dentro, e entre os dois entram m camadas de células, uma pilha em cima de cada quadrilátero de fora. Onde o bloco sai
do furo e entra na galeria, o forro fecha-se por uma tampa, e do lado de fora dela a malha segue como se ele não existisse.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from core.cfd.malha_bloco import FACES_DO_HEXAEDRO, centro_e_area

VIRADA = (4, 5, 6, 7, 0, 1, 2, 3)           # os oito pontos da mesma célula, vista do outro lado
SEM_NUMERO = -1
AMOSTRA = 64                                # as células de um bloco que dizem para que lado ele todo olha


@dataclass(frozen=True)
class Forrado:
    """O que o forro de um bloco deixou."""

    miolo: np.ndarray               # os números do bloco encolhido, na forma do bloco
    camadas: np.ndarray             # (m + 1, forma do bloco): os números das camadas nos pontos forrados, a 0 a de fora; SEM_NUMERO nos outros


def volumes(cantos: np.ndarray) -> np.ndarray:
    """O de cada célula (n, 8, 3) pela regra do solver, negativo numa célula virada [m³]."""
    centro, area = (x.reshape(-1, 6, 3) for x in centro_e_area(cantos[:, FACES_DO_HEXAEDRO].reshape(-1, 4, 3)))
    return (area * (centro - centro.mean(axis=1, keepdims=True))).sum(axis=(1, 2)) / 3.0


def pela_grade(o: np.ndarray) -> np.ndarray:
    """(a, b, c, 8): as células de uma grade de números."""
    return np.stack([o[:-1, :-1, :-1], o[1:, :-1, :-1], o[1:, 1:, :-1], o[:-1, 1:, :-1], o[:-1, :-1, 1:], o[1:, :-1, 1:], o[1:, 1:, 1:], o[:-1, 1:, 1:]], axis=-1)


def _quadrilateros(o: np.ndarray) -> np.ndarray:
    return np.stack([o[:-1, :-1], o[1:, :-1], o[1:, 1:], o[:-1, 1:]], axis=-1)


class Construtor:
    def __init__(self) -> None:
        self._pontos: list[np.ndarray] = [np.empty((0, 3))]
        self.n_pontos = 0
        self._blocos: list[np.ndarray] = []

    def por(self, x: np.ndarray) -> np.ndarray:
        """Os números dos pontos novos (…, 3), na forma deles."""
        n = x.size // 3
        self._pontos.append(np.array(x, dtype=float).reshape(-1, 3))
        self.n_pontos += n
        return np.arange(self.n_pontos - n, self.n_pontos).reshape(x.shape[:-1])

    @property
    def pontos(self) -> np.ndarray:
        """Todos até agora; mudar um valor aqui muda o ponto."""
        if len(self._pontos) > 1:
            self._pontos = [np.concatenate(self._pontos)]
        return self._pontos[0]

    def celulas(self, c: np.ndarray) -> None:
        """Um bloco delas (n, 8): todas olham para o mesmo lado, que se acerta em `terminar`."""
        self._blocos.append(c.reshape(-1, 8))

    def entre(self, de: np.ndarray, ate: np.ndarray) -> None:
        """As que vão de cada quadrilátero (…, 4) ao correspondente."""
        self.celulas(np.concatenate([de.reshape(-1, 4), ate.reshape(-1, 4)], axis=1))

    def forrar(self, o: np.ndarray, tem: np.ndarray, tampas: tuple[bool, bool], lugares: np.ndarray, dadas: np.ndarray | None = None) -> Forrado:
        """Forra o bloco de números `o` (a + 1, b + 1, c + 1) pelos lados p = 0, p = a, q = 0 e q = b e, conforme `tampas`, por d = 0 e d = c. `tem` (a, b, c):
        as células dele que existem. `lugares` (m + 1, forma de o, 3): onde fica cada camada de cada ponto, a 0 a de fora e a m o miolo encolhido. `dadas`
        (m + 1, a + 1, b + 1): os números, que já existem, das camadas e do miolo em d = 0."""
        m, n = lugares.shape[0] - 1, np.arange(o.size).reshape(o.shape)
        lados = [_quadrilateros(n[0])[tem[0]], _quadrilateros(n[-1])[tem[-1]], _quadrilateros(n[:, 0])[tem[:, 0]], _quadrilateros(n[:, -1])[tem[:, -1]]]
        for tampa, d in zip(tampas, (0, -1)):
            if tampa:
                lados.append(_quadrilateros(n[:, :, d])[tem[:, :, d]])
        forrado = np.zeros(o.size, dtype=bool)
        forrado[np.concatenate(lados)] = True
        camadas = np.full((m + 1, o.size), SEM_NUMERO, dtype=np.int64)
        camadas[0, forrado] = o.ravel()[forrado]
        novos = forrado.copy()
        if dadas is not None:
            novos.reshape(o.shape)[:, :, 0] = False
        numeros = self.por(lugares.reshape(m + 1, -1, 3)[1:, novos])
        camadas[1:, novos] = numeros
        miolo = np.where(forrado, camadas[m], o.ravel())
        if dadas is not None:
            em_zero = n[:, :, 0]
            camadas[:, em_zero] = np.where(forrado[em_zero], dadas, SEM_NUMERO)
            miolo[em_zero] = dadas[m]
        for lado in lados:
            for k in range(m):
                self.entre(camadas[k][lado], camadas[k + 1][lado])
        # os de dentro do bloco, que o forro não toca, andam para o lugar do miolo encolhido
        usados = np.zeros(o.shape, dtype=bool)
        for p in (slice(0, -1), slice(1, None)):
            for q in (slice(0, -1), slice(1, None)):
                for d in (slice(0, -1), slice(1, None)):
                    usados[p, q, d] |= tem
        soltos = usados.ravel() & ~forrado
        if dadas is not None:
            soltos.reshape(o.shape)[:, :, 0] = False
        self.pontos[o.ravel()[soltos]] = lugares[m].reshape(-1, 3)[soltos]
        miolo = miolo.reshape(o.shape)
        self.celulas(pela_grade(miolo)[tem])
        return Forrado(miolo, camadas.reshape(m + 1, *o.shape))

    def terminar(self, trocas: tuple[np.ndarray, np.ndarray] = (np.empty(0, dtype=np.int64), np.empty(0, dtype=np.int64))) -> np.ndarray:
        """As células (n, 8) de todos os blocos, na ordem de um hexaedro. `trocas`: números que passam a ser outros, dois a dois."""
        novo, pontos = np.arange(self.n_pontos), self.pontos
        novo[trocas[0]] = trocas[1]
        saida = []
        for bloco in self._blocos:
            bloco = novo[bloco]
            # o bloco inteiro vira-se quando a maior parte dele está do avesso: uma célula virada no meio dele continua a aparecer
            amostra = bloco[::max(len(bloco) // AMOSTRA, 1)]
            if len(bloco) and np.median(np.sign(volumes(pontos[amostra]))) < 0.0:
                bloco = bloco[:, VIRADA]
            saida.append(bloco)
        return np.concatenate(saida)
