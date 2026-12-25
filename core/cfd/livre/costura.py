"""AS MESMAS CÉLULAS DE SEIS FACES vistas pelas faces (core/cfd/livre/poliedros.py), quando nem todas têm oito pontos nem todas as faces ficam inteiras:

    UM PRISMA de base triangular é um hexaedro com uma aresta fechada: dois pontos com o mesmo número. A face que se fecha com ela some, e as duas
    encostadas na aresta ficam triângulos;
    UMA FACE CORTADA por uma diagonal é dois triângulos, cada um com a célula dele do outro lado. É como duas partes da malha se encontram onde as linhas
    de uma saltam as da outra (core/cfd/carcaca/enrolado.py).
"""
from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from core.cfd import hexaedros
from core.cfd.livre.poliedros import Poliedros, Regiao, ordem_da_borda
from core.cfd.malha_bloco import FACES_DO_HEXAEDRO


def _sem_repetidos(faces: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(cada face com os pontos dela à frente e −1 no fim, quantos são): um ponto que se repete é o seguinte do anterior."""
    fica = faces != np.roll(faces, 1, axis=1)
    lados = fica.sum(axis=1)
    ordem = np.argsort(~fica, axis=1, kind="stable")
    arrumadas = np.take_along_axis(faces, ordem, axis=1)
    return np.where(np.arange(4) < lados[:, None], arrumadas, -1), lados


def _pares_de_triangulos(triangulos: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(os que são de duas células, nos pares, o primeiro; os que lhes correspondem)."""
    em_ordem = np.sort(triangulos[:, :3], axis=1)
    ordem = np.lexsort(em_ordem.T[::-1])
    par = np.flatnonzero((em_ordem[ordem][1:] == em_ordem[ordem][:-1]).all(axis=1))
    if np.any(np.diff(par) == 1):
        raise ValueError("a malha não fecha")
    return ordem[par], ordem[par + 1]


def de_celulas(pontos: np.ndarray, celulas: np.ndarray, borda: np.ndarray, nomes: Sequence[tuple[str, bool]],
               cortes: np.ndarray) -> tuple[Poliedros, np.ndarray]:
    """(a malha; (n, 6) a célula do outro lado de cada face, −1 na borda, numa face cortada e numa que sumiu). `celulas`, `borda` e `nomes`: os de
    core/cfd/livre/poliedros.de_hexaedros. `cortes` (m, 4): a célula, a face dela, e os dois pontos da diagonal. ValueError quando a malha não fecha."""
    n = len(celulas)
    faces = celulas[:, FACES_DO_HEXAEDRO].reshape(-1, 4).astype(np.int64)
    inteiras = np.ones(len(faces), dtype=bool)
    cortadas = cortes[:, 0] * 6 + cortes[:, 1]
    inteiras[cortadas] = False
    repetem = np.flatnonzero(inteiras & (faces == np.roll(faces, 1, axis=1)).any(axis=1))
    arrumadas, lados = _sem_repetidos(faces[repetem])
    quadradas = inteiras.copy()
    quadradas[repetem] = False
    quais = np.flatnonzero(quadradas)
    a, b = hexaedros.outro_lado(faces[quais], len(pontos))
    a, b = quais[a], quais[b]
    # ---- os triângulos: os dos prismas e as metades das faces cortadas
    cantos = faces[cortadas]
    comeco = np.argmax((cantos[:, :, None] == cortes[:, None, 2:]).any(axis=2), axis=1)
    if not np.array_equal(np.sort(np.take_along_axis(cantos, (comeco[:, None] + np.array([0, 2])) % 4, axis=1), axis=1), np.sort(cortes[:, 2:], axis=1)):
        raise ValueError("um corte que não é uma diagonal da face")
    metades = np.concatenate([np.take_along_axis(cantos, (comeco[:, None] + np.array(m)) % 4, axis=1) for m in ((0, 1, 2), (2, 3, 0))])
    de_prisma = lados == 3
    triangulos = np.concatenate([arrumadas[de_prisma, :3], metades])
    de_quem = np.concatenate([repetem[de_prisma], cortadas, cortadas])                       # 6·célula + face
    c, d = _pares_de_triangulos(triangulos)
    troca = de_quem[c] // 6 > de_quem[d] // 6
    c, d = np.where(troca, d, c), np.where(troca, c, d)
    # ---- quem é de dentro e quem é da borda
    na_borda = borda.ravel()
    dentro = np.zeros(len(faces), dtype=np.int64)
    np.add.at(dentro, np.concatenate([a, b, de_quem[c], de_quem[d]]), 1)
    pede = np.where(na_borda >= 0, 0, 1)
    pede[cortadas] = 2
    pede[repetem[lados < 3]] = 0
    if np.any(dentro != pede) or np.any(na_borda[cortadas] >= 0):
        raise ValueError("a malha não fecha")
    soltas = ordem_da_borda(borda)
    # as faces de todas: as de quatro pontos de dentro, os triângulos de dentro e as da borda
    fora, lados_fora = _sem_repetidos(faces[soltas])
    pontos_de = np.concatenate([faces[a], np.column_stack([triangulos[c], np.full(len(c), -1)]), fora])
    quantos = np.concatenate([np.full(len(a), 4), np.full(len(c), 3), lados_fora])
    dona = np.concatenate([a // 6, de_quem[c] // 6, soltas // 6])
    vizinha = np.concatenate([b // 6, de_quem[d] // 6])
    ordem = np.concatenate([np.lexsort((vizinha, dona[:len(vizinha)])), len(vizinha) + np.arange(len(soltas))])
    pontos_de, quantos = pontos_de[ordem], quantos[ordem]
    regioes, onde = [], len(vizinha)
    for i, (nome, parede) in enumerate(nomes):
        desta = int((na_borda == i).sum())
        regioes.append(Regiao(nome, onde, desta, parede))
        onde += desta
    malha = Poliedros(pontos, pontos_de[pontos_de >= 0], np.concatenate([[0], np.cumsum(quantos)]), dona[ordem], vizinha[ordem[:len(vizinha)]],
                      tuple(regioes))
    do_outro = np.full(6 * n, -1, dtype=np.int64)
    do_outro[a], do_outro[b] = b // 6, a // 6
    inteiros = inteiras[de_quem[c]] & inteiras[de_quem[d]]
    do_outro[de_quem[c][inteiros]], do_outro[de_quem[d][inteiros]] = de_quem[d][inteiros] // 6, de_quem[c][inteiros] // 6
    return malha, do_outro.reshape(-1, 6)
