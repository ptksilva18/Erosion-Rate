"""A LINHA QUE O FLUIDO MOLHA de uma tira da carcaça (core/geometria/camadas/tira.py), em arcos e retas, no corte normal a ela, em milímetros: x ao
longo do duto, a partir do lado do gancho, y do furo para fora. Vai do bico, onde o gancho da própria tira encosta no fundo do vão de antes, pelo
gancho, a face de dentro, a alma e o fundo do vão de depois, até o bico da tira seguinte:

    o arco de cima do gancho, o lado dele, o arco de baixo       do bico à face de dentro
    a face de dentro, a dobra, a alma, a dobra do fundo, o fundo

O fluido fica sempre à direita de quem anda por ela; a normal aponta para ele. Os pontos e as normais são os exatos, ao arredondamento do número.

O BICO entre o gancho e o fundo não tem altura: a linha acaba onde o arco do gancho já se afastou `psi` do ponto em que encosta, dos dois lados dele.
"""
from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from functools import cached_property

import numpy as np

from core.geometria.camadas.tira import Perfil

QUARTO = math.pi / 2.0
# as partes de uma tira que se distinguem, na ordem da linha: o gancho, até a face de dentro; ela; a dobra para a alma; a alma; o fundo, com a dobra dele
PARTES = GANCHO, FACE, DOBRA, ALMA, FUNDO = ("gancho", "face", "dobra", "alma", "fundo")
SEM_COMPRIMENTO = 1.0e-9              # [mm]: um trecho mais curto que isto não existe


@dataclass(frozen=True)
class Reta:
    comeco: tuple[float, float]
    direcao: tuple[float, float]
    comprimento: float

    def em(self, s: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """(os pontos, as direções de quem anda), com s contado do começo."""
        d = np.array(self.direcao)
        return np.array(self.comeco) + s[:, None] * d, np.broadcast_to(d, (len(s), 2))

    def pe(self, pontos: np.ndarray) -> np.ndarray:
        """O s do ponto dela mais perto de cada um dos `pontos`."""
        return np.clip((pontos - np.array(self.comeco)) @ np.array(self.direcao), 0.0, self.comprimento)


@dataclass(frozen=True)
class Arco:
    centro: tuple[float, float]
    raio: float
    de: float                         # o ângulo de x para y [rad]
    ate: float

    @property
    def comprimento(self) -> float:
        return self.raio * abs(self.ate - self.de)

    @property
    def sinal(self) -> float:
        """+1 de x para y. O fluido, à direita, fica então do lado de fora do arco, e com −1 do lado do centro."""
        return 1.0 if self.ate > self.de else -1.0

    def em(self, s: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        a = self.de + self.sinal * s / self.raio
        cos, sen = np.cos(a), np.sin(a)
        return np.array(self.centro) + self.raio * np.stack([cos, sen], axis=1), self.sinal * np.stack([-sen, cos], axis=1)

    def pe(self, pontos: np.ndarray) -> np.ndarray:
        v, meio = pontos - np.array(self.centro), (self.de + self.ate) / 2.0
        do_meio = (np.arctan2(v[:, 1], v[:, 0]) - meio + math.pi) % (2.0 * math.pi) - math.pi        # fora do arco, a ponta mais perto
        return np.clip(self.sinal * do_meio * self.raio + self.comprimento / 2.0, 0.0, self.comprimento)


@dataclass(frozen=True)
class Linha:
    trechos: tuple[Reta | Arco, ...]

    @cached_property
    def emendas(self) -> np.ndarray:
        """(trechos + 1,): o s em que cada um começa, e o fim [mm]."""
        return np.concatenate([[0.0], np.cumsum([t.comprimento for t in self.trechos])])

    @property
    def comprimento(self) -> float:
        return float(self.emendas[-1])

    def em(self, s: np.ndarray | float) -> tuple[np.ndarray, np.ndarray]:
        """((n, 2) os pontos [mm], (n, 2) as normais, unitárias, para o fluido)."""
        s = np.clip(np.atleast_1d(np.asarray(s, dtype=float)), 0.0, self.comprimento)
        qual = np.clip(np.searchsorted(self.emendas, s, side="right") - 1, 0, len(self.trechos) - 1)
        pontos, normais = np.empty((len(s), 2)), np.empty((len(s), 2))
        for i, trecho in enumerate(self.trechos):
            quais = qual == i
            pontos[quais], anda = trecho.em(s[quais] - self.emendas[i])
            normais[quais] = _a_direita(anda)
        return pontos, normais

    def pe(self, pontos: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """(a que distância da linha está cada um dos `pontos` (n, 2) [mm]; o s do ponto dela mais perto)."""
        menor, onde = np.full(len(pontos), np.inf), np.empty(len(pontos))
        for trecho, comeco in zip(self.trechos, self.emendas):
            s = trecho.pe(pontos)
            longe = np.linalg.norm(pontos - trecho.em(s)[0], axis=1)
            quais = longe < menor
            menor[quais], onde[quais] = longe[quais], comeco + s[quais]
        return menor, onde

    def distancia(self, pontos: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """(a de cada um dos `pontos` (n, 2) à linha, positiva no fluido [mm]; a normal dela no ponto mais perto)."""
        menor, d, normais = np.full(len(pontos), np.inf), np.empty(len(pontos)), np.empty((len(pontos), 2))
        for trecho in self.trechos:
            pe, anda = trecho.em(trecho.pe(pontos))
            normal, ate = _a_direita(anda), pontos - pe
            longe = np.hypot(ate[:, 0], ate[:, 1])
            quais = longe < menor
            menor[quais], normais[quais] = longe[quais], normal[quais]
            d[quais] = np.copysign(longe, (ate * normal).sum(axis=1))[quais]
        return d, normais


def _a_direita(anda: np.ndarray) -> np.ndarray:
    return np.stack([anda[:, 1], -anda[:, 0]], axis=1)


@dataclass(frozen=True)
class Molhada:
    """A linha de uma tira, com os lugares dela que a malha usa [mm]."""

    perfil: Perfil
    linha: Linha
    fim_do_gancho: float              # o s em que o gancho acaba e a face de dentro começa
    fim_da_alma: float                # em que a dobra do fundo começa
    comeco_do_fundo: float            # em que ela acaba

    @property
    def comeco_das_partes(self) -> tuple[float, ...]:
        """O s em que cada uma das PARTES começa, sem a primeira, que começa em zero."""
        face = self.fim_do_gancho + self.perfil.reto
        return self.fim_do_gancho, face, face + self.perfil.raio_alma * self.perfil.phi, self.fim_da_alma

    def parte(self, pontos: np.ndarray) -> np.ndarray:
        """A parte, contada em PARTES, em que está o ponto da parede de um passo mais perto de cada um dos `pontos` (n, 2): desta tira ou do gancho da
        seguinte."""
        uma, na_uma = self.linha.pe(pontos)
        outra, na_outra = self.linha.pe(pontos - np.array([self.perfil.p, 0.0]))
        return np.searchsorted(self.comeco_das_partes, np.where(uma <= outra, na_uma, na_outra), side="right")

    @property
    def meio_da_dobra(self) -> float:
        """O s do canto entre a alma e o fundo."""
        return (self.fim_da_alma + self.comeco_do_fundo) / 2.0


def molhada(perf: Perfil, psi: float) -> Molhada:
    """`psi`: o docstring do módulo [rad]."""
    d, gancho, dobra, fundo, phi = perf.profundidade, perf.raio_gancho, perf.raio_alma, perf.raio_fundo, perf.phi
    cos, sen = math.cos(phi), math.sin(phi)
    do_gancho = [Arco((gancho, d - gancho), gancho, QUARTO + psi, 2.0 * QUARTO), Reta((0.0, d - gancho), (0.0, -1.0), perf.lado),
                 Arco((gancho, gancho), gancho, 2.0 * QUARTO, 3.0 * QUARTO)]
    ate_a_alma = [Reta((gancho, 0.0), (1.0, 0.0), perf.reto), Arco((perf.x_dobra, dobra), dobra, -QUARTO, phi - QUARTO),
                  Reta((perf.x_dobra + dobra * sen, dobra * (1.0 - cos)), (cos, sen), perf.alma)]
    do_fundo = [Arco((perf.x_fundo, d - fundo), fundo, QUARTO + phi, QUARTO),
                Reta((perf.x_fundo, d), (1.0, 0.0), perf.p + gancho * (1.0 - math.sin(psi)) - perf.x_fundo)]
    partes = [[t for t in parte if t.comprimento > SEM_COMPRIMENTO] for parte in (do_gancho, ate_a_alma, do_fundo[:1], do_fundo[1:])]
    fim = np.cumsum([sum(t.comprimento for t in parte) for parte in partes]).tolist()
    return Molhada(perf, Linha(tuple(t for parte in partes for t in parte)), *fim[:3])


def comprimentos(polilinha: np.ndarray) -> np.ndarray:
    """(n,): a distância andada até cada ponto."""
    return np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(polilinha, axis=0), axis=1))])


def repartir(polilinha: np.ndarray, onde: Sequence[float] | np.ndarray) -> np.ndarray:
    """Os pontos da polilinha às distâncias `onde` do começo dela."""
    s = comprimentos(polilinha)
    return np.stack([np.interp(onde, s, polilinha[:, j]) for j in range(polilinha.shape[1])], axis=1)
