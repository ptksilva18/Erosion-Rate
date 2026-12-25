"""O METAL ENTRE DUAS PAREDES do mesmo escoamento: a haste de uma sonda, a gaiola e o obturador de um choke gastam-se dos dois lados.

A outra parede em frente a uma face é a primeira que a reta do centro dela, pela normal, encontra do outro lado do metal, na geometria de projeto: um
lugar numa face, que anda com os cantos dela. O metal que sobra em frente à face é
    L = (y − x)·n,
com x o centro da face, n a normal de projeto dela e y aquele lugar, os dois onde estão agora. Quando L chega a zero os dois lados do escoamento
encontram-se, e a peça furou de um lado ao outro. A malha não o diria: as células de um lado não sabem das do outro, e atravessar-se-iam sem nenhuma
ficar do avesso.

As duas têm de olhar uma para a outra: o ângulo entre uma normal e o contrário da outra é menor que QUINA (core/cfd/deformacao.py). Os dois lados de
uma quina do metal também se encontram, na quina, e isso não é furar.

Uma face sem parede nenhuma em frente (a do tubo, a do corpo de um choke) tem L infinito: o metal dela acaba na parede de fora, que o escoamento não
vê.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from core.cfd.deformacao import QUINA
from core.cfd.superficie import Superficie

RETAS = 128                          # as que se procuram de cada vez
METADES = np.array(((0, 1, 2), (0, 2, 3)))


@dataclass(frozen=True)
class Frente:
    faces: np.ndarray                # (F,): as que têm uma parede em frente
    normais: np.ndarray              # (F, 3): as de projeto
    outra: np.ndarray                # (F,): a face em que a reta de cada uma cai
    pesos: np.ndarray                # (F, 4): os dos cantos dela no lugar em que cai

    def sobra(self, cantos: np.ndarray, faces: int) -> np.ndarray:
        """(faces,): L em frente a cada face da parede com os `cantos` (faces, 4, 3) de agora [m]; infinito numa sem parede em frente."""
        saida = np.full(faces, np.inf)
        ali = np.einsum("fc,fci->fi", self.pesos, cantos[self.outra])
        # o centro é a média dos cantos, e não o da área: os dois lados da conta andam com os cantos
        saida[self.faces] = ((ali - cantos[self.faces].mean(axis=1)) * self.normais).sum(axis=1)
        return saida


def procurar(parede: Superficie, quais: np.ndarray) -> Frente:
    """`quais`: (faces,), as das peças que o escoamento cerca; só entre elas se procura."""
    dentro = np.flatnonzero(quais)
    cantos, normais = parede.cantos[dentro], parede.normais[dentro]
    x, meio = cantos.mean(axis=1), cantos.mean(axis=1)
    raio = np.linalg.norm(cantos - meio[:, None], axis=2).max(axis=1)
    achou, onde, pesos = [], [], []
    for i in range(0, len(dentro), RETAS):
        bloco = np.arange(i, min(i + RETAS, len(dentro)))
        ate = meio[None] - x[bloco, None]                                              # (retas, faces, 3)
        ao_longo = np.einsum("rfi,ri->rf", ate, normais[bloco])
        longe2 = np.einsum("rfi,rfi->rf", ate, ate) - ao_longo ** 2
        r, f = np.nonzero((longe2 <= (raio * (1.0 + 1.0e-9)) ** 2) & (ao_longo > -raio) & (normais[bloco] @ normais.T < -math.cos(QUINA)))
        t, p = _na_face(x[bloco[r]], normais[bloco[r]], cantos[f])
        bate = np.flatnonzero(np.isfinite(t) & (t > 0.0))
        r, f, t, p = r[bate], f[bate], t[bate], p[bate]
        ordem = np.lexsort((t, r))
        primeiro = ordem[np.flatnonzero(np.diff(r[ordem], prepend=-1))]
        achou.append(bloco[r[primeiro]])
        onde.append(f[primeiro])
        pesos.append(p[primeiro])
    achou, onde = np.concatenate([np.zeros(0, dtype=np.int64), *achou]), np.concatenate([np.zeros(0, dtype=np.int64), *onde])
    return Frente(dentro[achou], normais[achou], dentro[onde], np.concatenate([np.zeros((0, 4)), *pesos]))


def _na_face(x: np.ndarray, n: np.ndarray, cantos: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(a que distância de `x` a reta de direção `n` corta a face, os pesos dos cantos dela ali); a distância é nan numa que ela não corta."""
    quanto, pesos = np.full(len(x), np.nan), np.zeros((len(x), 4))
    for metade in METADES:
        a, b, c = (cantos[:, i] for i in metade)
        ab, ac = b - a, c - a
        h = np.cross(n, ac)
        det = (ab * h).sum(axis=1)
        det[det == 0.0] = np.nan                                                        # uma reta paralela à face não a corta
        q = np.cross(x - a, ab)
        u, v, t = (soma / det for soma in (((x - a) * h).sum(axis=1), (n * q).sum(axis=1), (ac * q).sum(axis=1)))
        # um pouco além dos lados: a reta que passa por uma aresta corta uma das duas faces dela
        corta = np.flatnonzero((u >= -1.0e-9) & (v >= -1.0e-9) & (u + v <= 1.0 + 1.0e-9) & np.isnan(quanto))
        quanto[corta] = t[corta]
        pesos[np.ix_(corta, metade)] = np.stack([1.0 - u[corta] - v[corta], u[corta], v[corta]], axis=1)
    return quanto, pesos
