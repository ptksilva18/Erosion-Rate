"""AS QUINAS DA PAREDE: onde ela muda de direção de uma vez, na boca de um cone, no pé de um cordão de solda e nos cantos da boca de um tê.

Em cada quina há um plano da malha, com uma camada de células de cada lado: `encontros` diz quais. Num tubo é a estação da quina; num tê, a
meia-esquadria em que dois tubos dele se encostam (core/cfd/topologia.py).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from core.cfd import secao_malha
from core.cfd.malha_bloco import Malha

FOLGA = 1.0e-7               # o seno do ângulo entre duas normais abaixo do qual as paredes são uma só, e o arredondamento das contas


@dataclass(frozen=True)
class Lado:
    """As células de um lado do plano da quina."""

    tubo: int
    camada: int                  # a camada de células do tubo
    ponta: int                   # onde o plano fica nela: 0 na estação de montante, 1 na de jusante
    na_secao: np.ndarray         # as linhas delas em secao_malha.quadrilateros


@dataclass(frozen=True)
class Encontro:
    """Um plano em que a parede tem uma quina, em toda a volta ou, num tê, em parte dela: a célula i de um lado encosta na célula i do outro."""

    a: Lado
    b: Lado


def encontros(malha: Malha) -> list[Encontro]:
    todas = np.arange(malha.secao.n_celulas)
    saida = []
    for i, tubo in enumerate(malha.tubos):
        for s in tubo.parede.quinas:
            k = int(np.flatnonzero(tubo.estacoes == s)[0])           # a quina está numa estação ao bit (core/cfd/projeto_malha.py)
            saida.append(Encontro(Lado(i, k - 1, 1, todas), Lado(i, k, 0, todas)))
    q = secao_malha.quadrilateros(malha.secao)
    for te in malha.tes:
        pontas = {t: (malha.tubos[t].n_estacoes - 1, 1) if t == te.chega else (0, 0) for t in (te.chega, te.sai, te.cega)}
        faces = {t: np.sort(malha.topologia.numeros(t, estacao)[q], axis=1) for t, (estacao, _ponta) in pontas.items()}
        for a, b in ((te.chega, te.sai), (te.chega, te.cega), (te.sai, te.cega)):
            _faces, na_a, na_b = np.intersect1d(_como_uma(faces[a]), _como_uma(faces[b]), assume_unique=True, return_indices=True)
            saida.append(Encontro(*(Lado(t, pontas[t][0] - pontas[t][1], pontas[t][1], quais) for t, quais in ((a, na_a), (b, na_b)))))
    return saida


def _como_uma(faces: np.ndarray) -> np.ndarray:
    """Cada linha de quatro números de ponto como um valor só, para comparar."""
    faces = np.ascontiguousarray(faces)
    return faces.view([("", faces.dtype)] * faces.shape[1]).ravel()


def angulo(n_a: np.ndarray, n_b: np.ndarray) -> np.ndarray:
    """O das duas paredes em cada quina, de 0 a π [rad]; zero ao bit onde elas são uma só."""
    seno = np.linalg.norm(np.cross(n_a, n_b), axis=1)
    return np.where(seno < FOLGA, 0.0, np.arctan2(seno, (n_a * n_b).sum(axis=1)))
