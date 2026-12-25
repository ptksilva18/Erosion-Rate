"""A MALHA DE CÉLULAS DE SEIS FACES como a conta do grão e o solver a pedem: as mesmas células vistas pelas faces (core/cfd/livre/poliedros.py), cortadas em
tetraedros (core/cfd/livre/tetraedros.py) e com as pilhas em cima da parede (core/cfd/livre/pilhas.py).

A BORDA diz-se com os números de core/cfd/tetraedros.py: ENTRADA, SAIDA ou PAREDE − k, com k a face da superfície, e 0 nas faces de dentro.
"""
from __future__ import annotations

import numpy as np

from core.cfd import malha_bloco
from core.cfd.livre import poliedros, tetraedros
from core.cfd.livre.meio import MalhaDeHexaedros
from core.cfd.livre.pilhas import Encostadas
from core.cfd.livre.poliedros import Poliedros
from core.cfd.malha_bloco import Malha
from core.cfd.superficie import Superficie
from core.cfd.tetraedros import ENTRADA, PAREDE, SAIDA


def regioes(borda: np.ndarray, no_alvo: np.ndarray) -> np.ndarray:
    """(n, 6): a linha de malha_bloco.REGIOES de cada face da borda; −1 nas de dentro."""
    saida = np.full(borda.shape, -1, dtype=np.int64)
    saida[borda == ENTRADA], saida[borda == SAIDA] = 0, 1
    parede = borda <= PAREDE
    saida[parede] = np.where(no_alvo[PAREDE - borda[parede]], 3, 2)
    return saida


def vistas(pontos: np.ndarray, celulas: np.ndarray, borda: np.ndarray, no_alvo: np.ndarray) -> Poliedros:
    """`no_alvo`: se cada face da superfície é da parede-alvo."""
    nomes = [(nome, nome in (malha_bloco.PAREDE, malha_bloco.PAREDE_ALVO)) for nome in malha_bloco.REGIOES]
    return poliedros.de_hexaedros(pontos, celulas, regioes(borda, no_alvo), nomes)


def montar(malha: Poliedros, celulas: np.ndarray, borda: np.ndarray, parede: Superficie, pedaco: np.ndarray, camadas: np.ndarray,
           vizinhas: np.ndarray) -> MalhaDeHexaedros:
    """`malha` e `vizinhas`: a de `vistas` e as de core/cfd/hexaedros.py, ou as duas que core/cfd/livre/costura.py dá; `pedaco` e `camadas`: os de
    core/cfd/livre/pilhas.Encostadas. MalhaTorcida quando uma célula não se corta em tetraedros."""
    na_borda = borda.ravel()[poliedros.ordem_da_borda(regioes(borda, parede.no_alvo))]
    onde = np.empty(len(parede), dtype=np.int64)
    da_parede = np.flatnonzero(borda.ravel() <= PAREDE)
    onde[PAREDE - borda.ravel()[da_parede]] = da_parede
    return MalhaDeHexaedros(malha, tetraedros.cortar(malha, na_borda), celulas, vizinhas,
                            Encostadas(onde // 6, onde % 6, pedaco, camadas), parede, np.where(na_borda <= PAREDE, PAREDE - na_borda, -1))


def pedacos_dos_tubos(malha: Malha) -> tuple[np.ndarray, np.ndarray]:
    """(o pedaço liso, até quantas camadas a pilha tem) de cada face da parede de uma malha de tubos, na ordem da superfície dela: a parede de cada tubo
    entre duas quinas, e o fundo de cada perna cega."""
    pedacos, camadas, n = [], [], 0
    for tubo in malha.tubos:
        por_camada = np.searchsorted(np.asarray(tubo.parede.quinas), tubo.estacoes[:-1], side="right")
        pedacos.append(np.repeat(n + por_camada, malha.secao.n_volta))
        camadas.append(np.full(len(pedacos[-1]), malha.secao.n_aneis - 1))
        n += int(por_camada[-1]) + 1
    for tubo in malha.tubos:
        if tubo.cego:
            pedacos.append(np.full(malha.secao.n_celulas, n))
            camadas.append(np.full(malha.secao.n_celulas, tubo.n_ao_longo))
            n += 1
    return np.concatenate(pedacos), np.concatenate(camadas)
