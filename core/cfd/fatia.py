"""UMA FATIA da malha: o que um plano corta das células dela que não são de tubo nenhum, para os desenhos de uma malha em que ele não é uma linha dela
(core/cfd/choke/fatias.py).

Cada célula que o plano atravessa dá um polígono. Os cantos dele são os pontos em que o plano corta as arestas da célula, e cada lado é o corte de uma face
dela. A ordem sai das faces, sem supor o polígono convexo: andando em volta de uma face com a normal para fora, cada aresta que passa de trás do plano para a
frente liga-se à seguinte que volta; e uma aresta corre em sentidos opostos nas duas faces da célula que a têm, de modo que cada canto sai de uma e entra na
outra, e a volta fecha. Um ponto que está no plano conta como à frente dele: num plano que passa entre duas células, só a de trás dá o polígono.

De cada canto fica também a aresta da malha que ele corta, e em que parte dela: é de onde saem as cores suaves (core/cfd/no_corte.py).
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property

import numpy as np

from core.cfd import tetraedros
from core.cfd.avulsas.malha_avulsas import MalhaComAvulsas
from core.cfd.malha_bloco import FACES_DO_HEXAEDRO
from core.cfd.retalho import Cortes, Retalho

NO_PLANO = 1.0e-9                    # um ponto mais perto do plano do que esta parte da extensão da malha está nele
# as doze arestas de um hexaedro, e a de cada lado de cada face: (6, 4)
_LADOS = np.stack([FACES_DO_HEXAEDRO, np.roll(FACES_DO_HEXAEDRO, -1, axis=1)], axis=2)
ARESTAS, _qual = np.unique(np.sort(_LADOS, axis=2).reshape(-1, 2), axis=0, return_inverse=True)
ARESTA_DO_LADO = _qual.reshape(6, 4)


@dataclass(frozen=True)
class Fatia:
    cantos: np.ndarray               # (polígonos, 12, 3) [m]: os de cada um em volta, o último repetido até ao fim
    n_cantos: np.ndarray             # (polígonos,)
    face: np.ndarray                 # (polígonos, 12): a face da célula, 0 a 5, em que está o lado que sai de cada canto
    celula: np.ndarray               # (polígonos,): a célula de cada um, na ordem das que se cortaram
    nos: np.ndarray                  # (polígonos, 12, 2): as pontas da aresta que cada canto corta, na numeração dos pontos dados
    parte: np.ndarray                # (polígonos, 12): em que parte dela, da primeira para a segunda

    def __len__(self) -> int:
        return len(self.celula)

    @cached_property
    def _lados(self) -> tuple[np.ndarray, np.ndarray]:
        """(o polígono, o canto de que sai) de cada lado."""
        return np.nonzero(np.arange(self.cantos.shape[1]) < self.n_cantos[:, None])

    def segmentos(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """((lados, 2, 3) [m]; a célula e a face dela em que cada um está)."""
        i, j = self._lados
        seguinte = np.where(j + 1 < self.n_cantos[i], j + 1, 0)
        return np.stack([self.cantos[i, j], self.cantos[i, seguinte]], axis=1), self.celula[i], self.face[i, j]

    @cached_property
    def _leque(self) -> tuple[np.ndarray, np.ndarray]:
        """((n, 1) o polígono, (n, 4) os cantos dele) de cada quadrilátero em que os polígonos se dividem, a partir do primeiro canto."""
        ultimo, partes = self.cantos.shape[1] - 1, []
        for j in range(1, ultimo, 2):
            quem = np.flatnonzero(self.n_cantos > j + 1)
            partes.append(np.stack([quem, *(np.full(len(quem), canto) for canto in (0, j, j + 1, min(j + 2, ultimo)))], axis=1))
        juntos = np.concatenate(partes)
        return juntos[:, :1], juntos[:, 1:]

    def quadrilateros(self) -> tuple[np.ndarray, np.ndarray]:
        """((n, 4, 3) [m]; a célula de cada um); um triângulo tem o último canto repetido."""
        quem, cantos = self._leque
        return self.cantos[quem, cantos], self.celula[quem[:, 0]]

    def cortes(self) -> Cortes:
        """Os dos cantos dos `quadrilateros`."""
        return Cortes(self.nos[self._leque], self.parte[self._leque])


def cortar(pontos: np.ndarray, celulas: np.ndarray, origem: np.ndarray, normal: np.ndarray) -> Fatia:
    """`pontos`: (n, 3) [m]; `celulas`: (m, 8), na ordem de um hexaedro."""
    longe = (pontos - origem) @ normal
    longe[np.abs(longe) < NO_PLANO * float(np.ptp(pontos, axis=0).max())] = 0.0
    frente = longe >= 0.0
    nos = frente[celulas]
    cortadas = np.flatnonzero(nos.any(axis=1) & ~nos.all(axis=1))
    celulas, nos = celulas[cortadas], nos[cortadas]
    a, b = celulas[:, ARESTAS[:, 0]], celulas[:, ARESTAS[:, 1]]
    da, db = longe[a], longe[b]
    corta = frente[a] != frente[b]
    parte = np.divide(da, da - db, out=np.zeros_like(da), where=corta)[..., None]
    no_plano = pontos[a] * (1.0 - parte) + pontos[b] * parte                       # (m, 12, 3): só onde `corta`
    seguinte, da_face = _ligar(nos)
    quem, onde = [], []
    livres = corta.copy()
    linhas = np.arange(len(celulas))
    while livres.any():                                                              # um plano pode cortar uma célula em dois pedaços
        com = linhas[livres.any(axis=1)]
        agora = livres[com].argmax(axis=1)
        volta = np.full((len(com), len(ARESTAS)), -1)
        andando = np.ones(len(com), dtype=bool)
        for j in range(len(ARESTAS)):
            volta[andando, j] = agora[andando]
            livres[com[andando], agora[andando]] = False
            agora = np.where(andando, seguinte[com, agora], agora)
            andando &= livres[com, agora]
        quem.append(com)
        onde.append(volta)
    quem, onde = np.concatenate(quem), np.concatenate(onde)
    n = (onde >= 0).sum(axis=1)
    lugar = quem[:, None], np.where(onde >= 0, onde, onde[np.arange(len(onde)), n - 1][:, None])
    return Fatia(no_plano[lugar], n, da_face[lugar], cortadas[quem], np.stack([a[lugar], b[lugar]], axis=2), parte[lugar][..., 0])


def retalho_de(malha: MalhaComAvulsas, perto: np.ndarray, origem: np.ndarray, normal: np.ndarray) -> Retalho:
    """O que o plano corta das avulsas `perto`, por número entre elas. Um lado que não é da parede está em duas células, e conta-se uma vez."""
    celulas = malha.celulas[malha.n_dos_tubos:][perto]
    f = cortar(malha.pontos(), celulas, origem, normal)
    lados, celula, face = f.segmentos()
    na_parede = malha.borda_das_avulsas[perto[celula], face] <= tetraedros.PAREDE
    dentro = np.flatnonzero(~na_parede)
    nos = np.sort(celulas[celula[dentro, None], FACES_DO_HEXAEDRO[face[dentro]]], axis=1)
    _nos, primeiro = np.unique(nos, axis=0, return_index=True)
    quadrilateros, donas = f.quadrilateros()
    donas = perto[donas]
    return Retalho(list(lados[dentro[primeiro]]), quadrilateros, np.stack([donas, donas], axis=1), [], list(lados[na_parede]), f.cortes())


def _ligar(nos: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(a aresta cortada que vem depois de cada uma na volta do polígono; a face que as liga), (m, 12) as duas. `nos`: (m, 8), se cada um está à frente."""
    seguinte, face = np.zeros((len(nos), len(ARESTAS)), dtype=np.int64), np.zeros((len(nos), len(ARESTAS)), dtype=np.int64)
    linhas = np.arange(len(nos))
    for f, cantos in enumerate(FACES_DO_HEXAEDRO):
        de, para = nos[:, cantos], nos[:, np.roll(cantos, -1)]
        entra, sai = ~de & para, de & ~para
        for j in range(4):
            com = linhas[entra[:, j]]
            passos = np.stack([sai[com, (j + p) % 4] for p in (1, 2, 3)], axis=1).argmax(axis=1) + 1
            seguinte[com, ARESTA_DO_LADO[f, j]] = ARESTA_DO_LADO[f, (j + passos) % 4]
            face[com, ARESTA_DO_LADO[f, j]] = f
    return seguinte, face
