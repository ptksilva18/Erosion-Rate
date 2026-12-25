"""DE ONDE SE VÊ a mancha mais gasta de uma parede quando ela tem paredes na frente: num choke, o obturador e a gaiola escondem-na de quase todo lado.

A mancha são as faces que perdem pelo menos metade da que mais perde. As direções são as que saem do meio de um cubo: para os oito cantos, como a do
isométrico, para o meio das doze arestas e para o meio dos seis lados. Fica a de que se vê mais dela, em área na projeção de quem olha; num empate, a
primeira nessa ordem.

A cena aberta só desenha as faces que mostram o lado do fluido a quem olha. Uma face da mancha vê-se quando ela é uma dessas e nenhuma outra cobre o meio
dela: na projeção, as metades das outras em volta desse ponto, e a profundidade delas ali. Se nenhuma direção vê a mancha, fica o canto mais de frente para a
face que mais perde, e o número dela diz onde ela está.
"""
from __future__ import annotations

from itertools import product

import numpy as np

from core.cfd.superficie import Superficie
from core.geometria.malha3d import Ponto3

MANCHA = 0.5
FACES_MAXIMO = 100                  # as da mancha que se procuram, das que mais perdem: numa malha fina são milhares, e o lugar é o mesmo
RENTE = 1.0e-9                      # uma face de lado para quem olha não cobre nada: a parte da normal ao longo da direção
_DO_CUBO = np.array([v for v in product((1.0, 0.0, -1.0), repeat=3) if any(v)])
CANTOS, _ARESTAS, _LADOS = (_DO_CUBO[np.count_nonzero(_DO_CUBO, axis=1) == n] / np.sqrt(n) for n in (3, 2, 1))
DIRECOES = np.concatenate([CANTOS, _ARESTAS, _LADOS])        # para quem olha, unitárias


def direcao(parede: Superficie, perda: np.ndarray) -> Ponto3:
    """A direção para quem olha, unitária; `perda`: a de cada face, com alguma acima de zero."""
    faces = np.flatnonzero(perda >= MANCHA * perda.max())
    faces = faces[np.argsort(-perda[faces], kind="stable")[:FACES_MAXIMO]]
    vistas = [_a_vista(parede, faces, v) for v in DIRECOES]
    if max(vistas) > 0.0:
        return tuple(DIRECOES[int(np.argmax(vistas))].tolist())
    return tuple(CANTOS[int(np.argmin(CANTOS @ parede.normais[faces[0]]))].tolist())


def _a_vista(parede: Superficie, faces: np.ndarray, v: np.ndarray) -> float:
    """Quanto se vê das faces, na projeção [m²]."""
    de_frente = -(parede.normais[faces] @ v)                                     # a normal sai do fluido, e vê-se o lado de dentro
    voltadas = de_frente > RENTE
    faces, de_frente = faces[voltadas], de_frente[voltadas]
    if not len(faces):
        return 0.0
    return float((parede.areas[faces] * de_frente)[~_cobertas(parede, faces, v)].sum())


def _cobertas(parede: Superficie, faces: np.ndarray, v: np.ndarray) -> np.ndarray:
    a = np.cross(v, np.eye(3)[np.argmin(np.abs(v))])
    a /= np.linalg.norm(a)
    base = np.stack([a, np.cross(v, a), v], axis=1)                              # na tela, para um lado e para cima, e para quem olha
    p = parede.centros[faces] @ base
    quais = np.flatnonzero(parede.normais @ v < -RENTE)
    q = parede.cantos[quais] @ base
    menor, maior = q.min(axis=1), q.max(axis=1)                                  # só as que passam pela janela dos pontos, e não atrás de todos
    perto = ((menor[:, :2] <= p[:, :2].max(axis=0)) & (maior[:, :2] >= p[:, :2].min(axis=0))).all(axis=1) & (maior[:, 2] > p[:, 2].min())
    quais, q = quais[perto], q[perto]
    t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])                       # as metades
    # o dobro da área, com sinal, do triângulo que o ponto faz com cada lado: (o lado, o ponto, a metade)
    ate = t[None, :, :, :2] - p[:, None, None, :2]
    lados = np.stack([ate[:, :, i, 0] * ate[:, :, j, 1] - ate[:, :, i, 1] * ate[:, :, j, 0] for i, j in ((1, 2), (2, 0), (0, 1))])
    inteiro = lados.sum(axis=0)
    # um ponto na aresta de duas metades conta nas duas: nenhuma o deixa passar entre elas
    dentro = ((lados >= 0.0).all(axis=0) | (lados <= 0.0).all(axis=0)) & (inteiro != 0.0)
    fundo = (lados * t[None, :, :, 2].transpose(2, 0, 1)).sum(axis=0) / np.where(dentro, inteiro, 1.0)
    outras = np.tile(quais, 2)[None] != faces[:, None]
    return (dentro & outras & (fundo > p[:, 2:] + 1.0e-6 * np.sqrt(parede.areas[faces])[:, None])).any(axis=1)
