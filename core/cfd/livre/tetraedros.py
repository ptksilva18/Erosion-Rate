"""UMA MALHA DE POLIEDROS CORTADA EM TETRAEDROS, para a conta das trajetórias (core/cfd/trajetoria.py). É a mesma ideia de core/cfd/tetraedros.py, sem
supor que a célula tem seis faces de quatro pontos: cada face se corta num leque de triângulos a partir de um ponto dela, e cada triângulo com um ponto
de dentro da célula, o MIOLO dela, faz um tetraedro. Aqui os tetraedros se guardam um a um, com os quatro vizinhos deles.

O MIOLO E O LEQUE. Nenhum tetraedro pode sair do avesso: um grão que entrasse nele não teria por onde sair. O miolo tem de ver cada triângulo da célula
pelo lado de dentro. Numa célula comum o centro serve. Numa fina e torcida, encostada numa parede curva em que as linhas da malha não seguem o tubo, a
face vira um telhado de duas águas mais alto que a célula é grossa, e o centro fica do outro lado de uma delas. Ali:
    1. o leque começa pelo ponto de menor número da face, que numa pilha de camadas corta todas elas do mesmo jeito;
    2. onde o centro não serve, o miolo anda contra o triângulo mais apertado, até ficar longe de todos os da célula (o método da relaxação de Agmon,
       1954, para um sistema de desigualdades);
    3. onde nem assim, as faces da célula trocam o leque pelo que deixa maior o pior tetraedro dos dois lados, e volta-se a 2.
Quando nada serve, a célula é torcida demais para a conta, e a malha é recusada. O valor de um campo no miolo é o da célula mais o gradiente dela vezes o
desvio do miolo para o centro (core/cfd/livre/meio.py).

O TAMANHO DA CÉLULA em cada direção, para o passo do grão (`por_celula`): as três direções principais das faces dela, os eixos de Σ S·Sᵀ/|S| com S a área
de cada uma; ao longo de um eixo e, a célula mede V/(½·Σ|S·e|), o volume dividido pela sombra dela. Num paralelepípedo são os lados.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from core.cfd.livre.poliedros import Poliedros
from core.cfd.tetraedros import ENTRADA, PAREDE, SAIDA

__all__ = ("ENTRADA", "PAREDE", "SAIDA", "TetraedrosLivres", "cortar")
CELULAS_POR_VEZ = 200_000
# as folgas do miolo até o triângulo mais perto, em partes de r = 3·V/ΣA, que é o raio da esfera de dentro num cubo e uma vez e meia a grossura numa placa
FOLGA_MINIMA = 0.1                   # abaixo dela procura-se um miolo melhor
FOLGAS = tuple(0.3 * 0.6 ** i for i in range(8))          # as que se procuram, da maior à menor; no meio de uma placa a folga é 1/3
PASSOS = 40                          # os de cada procura
VOLTAS = 4                           # quantas vezes o leque e o miolo se acertam um com o outro


class MalhaTorcida(ValueError):
    """Uma célula em que nenhum corte serve: o número dela."""


@dataclass(frozen=True)
class TetraedrosLivres:
    pontos: np.ndarray               # (p, 3) [m]
    centros: np.ndarray              # (n, 3): o miolo de cada célula [m]
    primeiros: np.ndarray            # (n + 1,): o primeiro tetraedro de cada célula
    das_celulas: np.ndarray          # (t,): a célula de cada tetraedro
    de_fora: np.ndarray              # (t, 3): os pontos dos três vértices de fora, na ordem em que a normal sai da célula
    dos_cantos: np.ndarray           # (t, 3): o lugar deles entre os cantos da célula
    vizinhos: np.ndarray             # (t, 4): o do outro lado da face oposta a cada vértice; na borda, ENTRADA, SAIDA ou PAREDE − k
    por_celula: np.ndarray           # (n, 3, 3): as linhas dão, de um vetor, quantas células ele atravessa em cada direção [1/m]
    centro: int                      # o número do centro da célula entre os «cantos» dela: o maior número de cantos de uma

    def __len__(self) -> int:
        return len(self.centros)

    def primeiro(self, celula: np.ndarray) -> np.ndarray:
        return self.primeiros[celula]

    def canto(self, _celula: np.ndarray, tetra: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """(os cantos da célula nos três vértices de fora, os números deles na malha)."""
        return self.dos_cantos[tetra].astype(np.int64), self.de_fora[tetra]

    def passar(self, celula: np.ndarray, tetra: np.ndarray, por_onde: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Do outro lado da face oposta ao vértice `por_onde`: (o que há na borda, ou 0; a célula; o tetraedro). Quem chega à borda fica onde está."""
        novo = self.vizinhos[tetra, por_onde].astype(np.int64)
        borda = np.minimum(novo, 0)
        novo = np.where(borda < 0, tetra, novo)
        return borda, np.where(borda < 0, celula, self.das_celulas[novo]).astype(np.int64), novo


def cortar(malha: Poliedros, borda: np.ndarray) -> TetraedrosLivres:
    """`borda`: o que há do outro lado de cada face da borda da malha, na ordem dela: ENTRADA, SAIDA ou PAREDE − k. MalhaTorcida quando uma célula
    não se corta."""
    n, lados = malha.n_celulas, malha.lados
    das_celulas, comeco = malha.das_celulas
    da_dona = malha.dona[das_celulas] == np.repeat(np.arange(n), np.diff(comeco))
    centros, leque = _miolos(malha)
    quantos = lados[das_celulas] - 2                                         # os triângulos de cada face de cada célula
    onde = np.concatenate([[0], np.cumsum(quantos)])
    primeiros, t = onde[comeco], int(onde[-1])
    # o lugar de cada face entre as das duas células dela
    lugar = np.empty((2, malha.n_faces), dtype=np.int64)
    lugar[np.where(da_dona, 0, 1), das_celulas] = np.arange(len(das_celulas))
    celula = np.repeat(np.arange(n), np.diff(primeiros))
    fora, cantos, vizinhos = np.empty((t, 3), dtype=np.int32), np.empty((t, 3), dtype=np.int16), np.empty((t, 4), dtype=np.int64)
    chaves, inicio_dos_cantos = malha.cantos
    dos_cantos = np.repeat(np.arange(n), np.diff(inicio_dos_cantos)) * len(malha.pontos) + chaves
    for a in range(0, n, CELULAS_POR_VEZ):
        b = min(a + CELULAS_POR_VEZ, n)
        quais = slice(comeco[a], comeco[b])                                  # as faces dessas células
        i = slice(primeiros[a], primeiros[b])
        qual = np.repeat(np.arange(quais.start, quais.stop), quantos[quais])
        passo, face = np.arange(i.start, i.stop) - onde[qual], das_celulas[qual]
        vertices = np.stack([leque[face], (leque[face] + passo + 1) % lados[face], (leque[face] + passo + 2) % lados[face]], axis=1)
        pontos = malha.das_faces[malha.inicio[face][:, None] + vertices]
        virada = ~da_dona[qual]
        pontos[virada] = pontos[virada][:, [0, 2, 1]]
        fora[i] = pontos
        chave = celula[i][:, None] * len(malha.pontos) + pontos
        cantos[i] = np.searchsorted(dos_cantos, chave) - inicio_dos_cantos[celula[i]][:, None]
        # o outro lado da face da célula: o mesmo triângulo do leque, na outra célula
        dentro = face < malha.n_dentro
        vizinhos[i, 0] = np.where(dentro, onde[lugar[np.where(virada, 0, 1), np.where(dentro, face, 0)]] + passo,
                                  borda[np.maximum(face - malha.n_dentro, 0)])
        vizinhos[i, 1:] = i.start + _ao_lado(celula[i] - a, pontos, len(malha.pontos))
    if t > np.iinfo(np.int32).max:
        raise MemoryError
    return TetraedrosLivres(malha.pontos, centros, primeiros, celula.astype(np.int32), fora, cantos, vizinhos.astype(np.int32),
                            _por_celula(malha), int(np.diff(inicio_dos_cantos).max()))


def _miolos(malha: Poliedros) -> tuple[np.ndarray, np.ndarray]:
    """(o miolo de cada célula, o ponto de onde sai o leque de cada face, contado na lista dela)."""
    miolo, leque = malha.centros.copy(), _do_menor(malha)
    raio = 3.0 * malha.volumes / malha.somar(np.linalg.norm(malha.areas, axis=1), sem_sinal=True)
    quais = np.arange(malha.n_celulas)
    for volta in range(VOLTAS + 1):
        folga = np.concatenate([_folgas(_Triangulos(malha, leque, quais[i:i + CELULAS_POR_VEZ]), miolo) for i in range(0, len(quais), CELULAS_POR_VEZ)])
        quais = quais[folga < FOLGA_MINIMA * raio[quais]]
        if not len(quais) or volta == VOLTAS:
            break
        if volta > 0:
            faces = np.unique(_faces_das(malha, quais)[1])
            leque[faces] = _melhores(malha, faces, miolo)
            # as do outro lado dessas faces também mudaram
            quais = np.unique(np.concatenate([malha.dona[faces], malha.vizinha[faces[faces < malha.n_dentro]]]))
        for i in range(0, len(quais), CELULAS_POR_VEZ):
            parte = quais[i:i + CELULAS_POR_VEZ]
            miolo[parte] = _procurar(_Triangulos(malha, leque, parte), miolo, raio)
    if len(quais):
        folga = _folgas(_Triangulos(malha, leque, quais), miolo)
        if not folga.min() > 0.0:
            raise MalhaTorcida(int(quais[np.argmin(folga)]))
    return miolo, leque


def _faces_das(malha: Poliedros, celulas: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(a célula, contada nas pedidas; a face) de cada face delas."""
    das_celulas, comeco = malha.das_celulas
    quantas = comeco[celulas + 1] - comeco[celulas]
    qual = np.repeat(np.arange(len(celulas)), quantas)
    dentro = np.arange(len(qual)) - np.repeat(np.concatenate([[0], np.cumsum(quantas)[:-1]]), quantas)
    return qual, das_celulas[comeco[celulas][qual] + dentro]


class _Triangulos:
    """Os planos dos triângulos de fora das células pedidas."""

    def __init__(self, malha: Poliedros, leque: np.ndarray, celulas: np.ndarray) -> None:
        self.celulas = celulas
        qual, face = _faces_das(malha, celulas)
        quantos = malha.lados[face] - 2
        passo = np.arange(int(quantos.sum())) - np.repeat(np.concatenate([[0], np.cumsum(quantos)[:-1]]), quantos)
        qual, face = np.repeat(qual, quantos), np.repeat(face, quantos)
        x0, x1, x2 = (malha.pontos[malha.das_faces[malha.inicio[face] + v % malha.lados[face]]]
                      for v in (leque[face], leque[face] + passo + 1, leque[face] + passo + 2))
        sinal = np.where(malha.dona[face] == celulas[qual], 1.0, -1.0)
        self.normal, self.ponto = _unitaria(np.cross(x1 - x0, x2 - x0)) * sinal[:, None], x0
        self.qual = qual
        self.comeco = np.flatnonzero(np.diff(qual, prepend=-1))

    def folgas(self, miolo: np.ndarray) -> np.ndarray:
        """A de cada triângulo; `miolo`: o de cada uma das células pedidas."""
        return ((self.ponto - miolo[self.qual]) * self.normal).sum(axis=1)


def _unitaria(v: np.ndarray) -> np.ndarray:
    return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), np.finfo(float).tiny)


def _folgas(t: _Triangulos, miolo: np.ndarray) -> np.ndarray:
    """A menor de cada célula [m]."""
    return np.minimum.reduceat(t.folgas(miolo[t.celulas]), t.comeco)


def _procurar(t: _Triangulos, miolo: np.ndarray, raio: np.ndarray) -> np.ndarray:
    """Um miolo com a maior das FOLGAS que se acha em cada célula; onde não se acha nenhuma, fica o que havia."""
    saida, faltam, vezes = miolo[t.celulas], np.ones(len(t.celulas), dtype=bool), raio[t.celulas]
    for parte in FOLGAS:
        x, pedida, andam = saida.copy(), parte * vezes, faltam.copy()
        for _ in range(PASSOS):
            folga = t.folgas(x)
            menor = np.minimum.reduceat(folga, t.comeco)
            andam &= menor < pedida * (1.0 - 1.0e-9)
            if not andam.any():
                break
            # o primeiro dos mais apertados de cada célula
            aperta = np.flatnonzero(folga == menor[t.qual])
            aperta = aperta[np.flatnonzero(np.diff(t.qual[aperta], prepend=-1))]
            x[andam] -= ((pedida - menor)[:, None] * t.normal[aperta])[andam]
        achou = faltam & (np.minimum.reduceat(t.folgas(x), t.comeco) >= pedida * (1.0 - 1.0e-9))
        saida[achou] = x[achou]
        faltam &= ~achou
        if not faltam.any():
            break
    return saida


def _do_menor(malha: Poliedros) -> np.ndarray:
    """O lugar do ponto de menor número em cada face."""
    menor = np.minimum.reduceat(malha.das_faces, malha.inicio[:-1])
    quais = np.flatnonzero(malha.das_faces == np.repeat(menor, malha.lados))
    return quais - malha.inicio[:-1]


def _melhores(malha: Poliedros, faces: np.ndarray, miolo: np.ndarray) -> np.ndarray:
    """O leque de cada uma das `faces` que deixa maior a menor folga, dos dois lados dela."""
    saida = np.empty(len(faces), dtype=np.int64)
    for m in np.unique(malha.lados[faces]):
        estas = np.flatnonzero(malha.lados[faces] == m)
        f = faces[estas]
        ids = malha.das_faces[malha.inicio[f][:, None] + np.arange(m)]
        p, dentro, notas = malha.pontos[ids], f < malha.n_dentro, np.empty((m, len(f)))
        for k in range(m):
            pior = np.full(len(f), np.inf)
            for j in range(1, m - 1):
                x0 = p[:, k]
                normal = _unitaria(np.cross(p[:, (k + j) % m] - x0, p[:, (k + j + 1) % m] - x0))
                pior = np.minimum(pior, ((x0 - miolo[malha.dona[f]]) * normal).sum(axis=1))
                pior[dentro] = np.minimum(pior[dentro], ((miolo[malha.vizinha[f[dentro]]] - x0[dentro]) * normal[dentro]).sum(axis=1))
            notas[k] = pior
        melhor = notas.max(axis=0)
        empatam = notas >= melhor - 1.0e-9 * np.abs(melhor)              # as faces planas: fica o ponto de menor número
        saida[estas] = np.argmin(np.where(empatam.T, ids, np.iinfo(np.int64).max), axis=1)
    return saida


def _ao_lado(celula: np.ndarray, pontos: np.ndarray, n_pontos: int) -> np.ndarray:
    """O tetraedro da mesma célula do outro lado da aresta oposta a cada um dos três vértices de fora: (t, 3), contados do primeiro deles."""
    a, b = pontos[:, [1, 2, 0]].astype(np.int64), pontos[:, [2, 0, 1]].astype(np.int64)
    ordem_a = np.lexsort((np.maximum(a, b).ravel(), np.minimum(a, b).ravel(), np.repeat(celula, 3)))
    par = ordem_a.reshape(-1, 2)                                             # cada aresta de uma célula é de dois triângulos dela
    um, dois = np.minimum(a, b).ravel() * n_pontos + np.maximum(a, b).ravel(), np.repeat(celula, 3)
    if len(ordem_a) % 2 or np.any(um[par[:, 0]] != um[par[:, 1]]) or np.any(dois[par[:, 0]] != dois[par[:, 1]]):
        raise ValueError("uma célula da malha não fecha")
    saida = np.empty(len(ordem_a), dtype=np.int64)
    saida[par[:, 0]], saida[par[:, 1]] = par[:, 1] // 3, par[:, 0] // 3
    return saida.reshape(-1, 3)


def _por_celula(malha: Poliedros) -> np.ndarray:
    """(o docstring do módulo)."""
    s = malha.areas
    modulo = np.linalg.norm(s, axis=1)
    momento = malha.somar(s[:, :, None] * s[:, None, :] / modulo[:, None, None], sem_sinal=True)
    eixos = np.linalg.eigh(momento)[1]                                       # nas colunas
    sombra = np.zeros((malha.n_celulas, 3))
    for celula, quais, _sinal in malha.lados_das_faces:
        na_direcao = np.abs(np.einsum("fi,fij->fj", s[quais], eixos[celula]))
        for j in range(3):
            sombra[:, j] += np.bincount(celula, na_direcao[:, j], malha.n_celulas) / 2.0
    return eixos.transpose(0, 2, 1) * (sombra / malha.volumes[:, None])[:, :, None]
