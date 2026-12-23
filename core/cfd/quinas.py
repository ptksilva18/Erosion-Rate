"""AS QUINAS DA PAREDE: onde ela muda de direção de uma vez, na boca de um cone, no pé de um cordão de solda e nos cantos da boca de um tê.

Em cada quina há um plano da malha, com uma camada de células de cada lado: `encontros` diz quais. Num tubo é a estação da quina; num tê, a
meia-esquadria em que dois tubos dele se encostam (core/cfd/topologia.py).

A VELOCIDADE NA ARESTA. O solver das partículas interpola a velocidade entre os vértices das células, e a de um vértice da parede é a média
das faces dela em volta. Na aresta da quina essa média aponta para dentro de uma das duas paredes, e o grão que passa rente é levado contra
ela: na boca de um cone de 30°, com 45 m/s, a 12 m/s. O fluido não atravessa nenhuma das duas. As duas faces recebem então a média delas sem a
parte que entra em cada parede (`sem_atravessar`), com n_a e n_b as normais para fora do fluido:
    a de um lado, v_a = v − max(v·n_a, 0)·n_a, quando ela também não entra na outra parede;
    senão a do outro, v_b, na mesma condição;
    senão a parte de v ao longo da aresta, a única que não entra em nenhuma das duas.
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


def tem(malha: Malha) -> bool:
    return bool(malha.tes) or any(tubo.parede.quinas for tubo in malha.tubos)


def _como_uma(faces: np.ndarray) -> np.ndarray:
    """Cada linha de quatro números de ponto como um valor só, para comparar."""
    faces = np.ascontiguousarray(faces)
    return faces.view([("", faces.dtype)] * faces.shape[1]).ravel()


def angulo(n_a: np.ndarray, n_b: np.ndarray) -> np.ndarray:
    """O das duas paredes em cada quina, de 0 a π [rad]; zero ao bit onde elas são uma só."""
    seno = np.linalg.norm(np.cross(n_a, n_b), axis=1)
    return np.where(seno < FOLGA, 0.0, np.arctan2(seno, (n_a * n_b).sum(axis=1)))


def sem_atravessar(v: np.ndarray, n_a: np.ndarray, n_b: np.ndarray) -> np.ndarray:
    """A parte de `v` (faces, 3) que não entra em nenhuma das duas paredes, de normais `n_a` e `n_b` para fora do fluido (o docstring do
    módulo)."""
    v_a, v_b = (v - np.maximum((v * n).sum(axis=1, keepdims=True), 0.0) * n for n in (n_a, n_b))
    aresta = np.cross(n_a, n_b)
    seno = np.linalg.norm(aresta, axis=1, keepdims=True)
    ao_longo = (v * aresta).sum(axis=1, keepdims=True) * aresta / np.maximum(seno, FOLGA) ** 2
    folga = FOLGA * np.linalg.norm(v, axis=1, keepdims=True)
    uma_so = seno < FOLGA
    serve_a = uma_so | ((v_a * n_b).sum(axis=1, keepdims=True) <= folga)
    serve_b = (v_b * n_a).sum(axis=1, keepdims=True) <= folga
    return np.where(serve_a, v_a, np.where(serve_b, v_b, ao_longo))
