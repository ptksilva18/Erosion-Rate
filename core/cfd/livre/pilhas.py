"""AS PILHAS DE CÉLULAS em cima da parede, numa malha de células de seis faces de quatro pontos (core/cfd/hexaedros.py): da célula encostada numa face da
parede passa-se à da face oposta, e assim por diante. Cada canto da face da parede tem uma linha da malha, que sobe por um canto de cada célula. Num prisma,
que é um hexaedro com dois cantos no mesmo ponto (core/cfd/livre/costura.py), duas dessas linhas são a mesma.
"""
from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

import numpy as np

from core.cfd.hexaedros import FACE_OPOSTA, PONTA_OPOSTA
from core.cfd.malha_bloco import FACES_DO_HEXAEDRO


@dataclass(frozen=True)
class Encostadas:
    """A célula de cada face da parede, na ordem da superfície."""

    celula: np.ndarray               # (faces,)
    face: np.ndarray                 # (faces,): qual das seis dela é a da parede
    pedaco: np.ndarray               # (faces,): as faces do mesmo pedaço liso da parede têm o mesmo número; entre dois pedaços há uma quina
    camadas: np.ndarray              # (faces,): até quantas células a pilha dela tem

    def __len__(self) -> int:
        return len(self.celula)


@dataclass(frozen=True)
class Camada:
    """Uma célula por linha."""

    faces: np.ndarray                # a da parede embaixo de cada uma
    celula: np.ndarray
    embaixo: np.ndarray              # (linhas, 4): os cantos da célula na linha de cada canto da face, do lado da parede
    em_cima: np.ndarray              # (linhas, 4): os do outro lado


def primeira(encostadas: Encostadas) -> Camada:
    embaixo = FACES_DO_HEXAEDRO[encostadas.face]
    return Camada(np.arange(len(encostadas)), encostadas.celula, embaixo, PONTA_OPOSTA[encostadas.face[:, None], embaixo])


def seguinte(camada: Camada, quais: np.ndarray, celulas: np.ndarray, vizinhas: np.ndarray) -> Camada:
    """A de cima, só nas linhas `quais`. ValueError quando uma pilha chega à borda da malha."""
    c = camada.celula[quais]
    de_cima = celulas[c[:, None], camada.em_cima[quais]]                       # os pontos por onde se passa
    todos = celulas[c]
    # a face por onde se sai: a que tem os quatro
    tem = (todos[:, :, None] == de_cima[:, None, :]).any(axis=2)
    por_onde = np.argmax(tem[:, FACES_DO_HEXAEDRO].all(axis=2), axis=1)
    nova = vizinhas[c, por_onde]
    if np.any(nova < 0):
        raise ValueError("uma pilha de células chega à borda da malha")
    iguais = celulas[nova][:, None, :] == de_cima[:, :, None]
    embaixo = np.argmax(iguais, axis=2)
    entrada = np.argmax(iguais.any(axis=1)[:, FACES_DO_HEXAEDRO].all(axis=2), axis=1)
    return Camada(camada.faces[quais], nova, embaixo, PONTA_OPOSTA[entrada[:, None], embaixo])


def subir(encostadas: Encostadas, celulas: np.ndarray, vizinhas: np.ndarray) -> Iterator[Camada]:
    """Todas, camada a camada, até a altura de cada pilha; `seguinte` faz o mesmo só com as linhas que se querem."""
    camada, n = primeira(encostadas), 1
    while len(camada.faces):
        yield camada
        quais = np.flatnonzero(encostadas.camadas[camada.faces] > n)
        camada, n = seguinte(camada, quais, celulas, vizinhas), n + 1


__all__ = ("Camada", "Encostadas", "FACE_OPOSTA", "primeira", "seguinte", "subir")
