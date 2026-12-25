"""AS CÉLULAS DADAS PELAS FACES, como o solver as guarda no disco: cada face é um polígono de pontos da malha, com a célula DONA dela e, numa face de
dentro, a VIZINHA. A normal da face, pela regra da mão direita, sai da dona. As de dentro vêm antes; as da borda vêm depois, juntas por região
(a entrada, a saída, cada parede).

    a ordem do solver: as faces de dentro, pela dona e, em cada dona, pela vizinha; a dona é sempre a de menor número

AS MEDIDAS seguem as regras do solver, para um número calculado aqui ser o dele:
    a face     os triângulos em volta da média dos pontos dela; o centro é a média dos deles, pesada pela área projetada na normal
    a célula   as pirâmides das faces até a média dos centros delas, cada uma com o centro a três quartos da altura, pesadas pelo volume
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import numpy as np

from core.cfd import dicionario, hexaedros
from core.cfd.malha_bloco import FACES_DO_HEXAEDRO

PASTA = "constant/polyMesh"


@dataclass(frozen=True)
class Regiao:
    nome: str
    primeira: int                    # a primeira face dela
    n: int
    parede: bool

    @property
    def faces(self) -> slice:
        return slice(self.primeira, self.primeira + self.n)


@dataclass(frozen=True)
class Poliedros:
    pontos: np.ndarray               # (p, 3) [m]
    das_faces: np.ndarray            # os pontos de todas as faces, em seguida
    inicio: np.ndarray               # (faces + 1,): onde os de cada uma começam em `das_faces`
    dona: np.ndarray                 # (faces,)
    vizinha: np.ndarray              # (faces de dentro,)
    regioes: tuple[Regiao, ...]

    def __post_init__(self) -> None:
        n = len(self.dona)
        if len(self.inicio) != n + 1 or self.inicio[-1] != len(self.das_faces) or len(self.vizinha) > n:
            raise ValueError("as listas da malha não têm o mesmo tamanho")
        onde = len(self.vizinha)
        for r in self.regioes:
            if r.primeira != onde:
                raise ValueError(f"{r.nome}: as faces da borda não vêm em seguida")
            onde += r.n
        if onde != n:
            raise ValueError("há faces da borda sem região")

    # ---- o tamanho -------------------------------------------------------------------------------------------------------------------------
    @property
    def n_faces(self) -> int:
        return len(self.dona)

    @property
    def n_dentro(self) -> int:
        """As faces entre duas células."""
        return len(self.vizinha)

    @cached_property
    def n_celulas(self) -> int:
        return int(max(self.dona.max(), self.vizinha.max(initial=0))) + 1        # a última pode não ser dona de nenhuma face

    @cached_property
    def lados(self) -> np.ndarray:
        """Quantos pontos tem cada face."""
        return np.diff(self.inicio)

    def regiao(self, nome: str) -> Regiao:
        return next(r for r in self.regioes if r.nome == nome)

    # ---- as medidas ------------------------------------------------------------------------------------------------------------------------
    @cached_property
    def _faces(self) -> tuple[np.ndarray, np.ndarray]:
        return centro_e_area(self.pontos, self.das_faces, self.inicio)

    @property
    def centros_das_faces(self) -> np.ndarray:
        return self._faces[0]

    @property
    def areas(self) -> np.ndarray:
        """O vetor área de cada face, para fora da dona [m²]."""
        return self._faces[1]

    @cached_property
    def _celulas(self) -> tuple[np.ndarray, np.ndarray]:
        n, (centro, area) = self.n_celulas, self._faces
        quantas = self.somar(np.ones(self.n_faces), True)
        meio = self.somar(centro, True) / quantas[:, None]
        volume, momento = np.zeros(n), np.zeros((n, 3))
        for celula, quais, sinal in self.lados_das_faces:
            piramide = sinal * ((centro[quais] - meio[celula]) * area[quais]).sum(axis=1)
            volume += np.bincount(celula, piramide, n)
            for j in range(3):
                momento[:, j] += np.bincount(celula, piramide * (0.75 * centro[quais, j] + 0.25 * meio[celula, j]), n)
        return momento / volume[:, None], volume / 3.0

    @property
    def centros(self) -> np.ndarray:
        return self._celulas[0]

    @property
    def volumes(self) -> np.ndarray:
        """[m³]"""
        return self._celulas[1]

    @property
    def lados_das_faces(self) -> tuple[tuple[np.ndarray, slice, float], ...]:
        """Os dois lados das faces: (a célula de cada uma, que faces, o sinal da área delas visto da célula)."""
        return (self.dona, slice(None), 1.0), (self.vizinha, slice(0, self.n_dentro), -1.0)

    def somar(self, valores: np.ndarray, sem_sinal: bool = False) -> np.ndarray:
        """A soma, em cada célula, dos valores das faces dela; o fluxo que sai conta com o sinal da área, a menos que se peça sem ele."""
        n = self.n_celulas
        colunas = valores.reshape(len(valores), -1)
        saida = np.zeros((n, colunas.shape[1]))
        for celula, quais, sinal in self.lados_das_faces:
            for j in range(saida.shape[1]):
                saida[:, j] += (1.0 if sem_sinal else sinal) * np.bincount(celula, colunas[quais, j], n)
        return saida.reshape(n, *valores.shape[1:])

    # ---- quem toca em quem -------------------------------------------------------------------------------------------------------------------
    @cached_property
    def das_celulas(self) -> tuple[np.ndarray, np.ndarray]:
        """(as faces de todas as células, em seguida; onde as de cada uma começam)."""
        celula = np.concatenate([self.dona, self.vizinha])
        face = np.concatenate([np.arange(self.n_faces), np.arange(self.n_dentro)])
        ordem = np.lexsort((face, celula))
        return face[ordem], np.concatenate([[0], np.cumsum(np.bincount(celula, minlength=self.n_celulas))])

    @cached_property
    def cantos(self) -> tuple[np.ndarray, np.ndarray]:
        """(os pontos de todas as células, em seguida e em ordem em cada uma; onde os de cada uma começam)."""
        da_face = np.repeat(np.arange(self.n_faces), self.lados)
        dentro = da_face < self.n_dentro
        celula = np.concatenate([self.dona[da_face], self.vizinha[da_face[dentro]]]).astype(np.int64)
        chave = np.unique(celula * len(self.pontos) + np.concatenate([self.das_faces, self.das_faces[dentro]]))
        celula, ponto = np.divmod(chave, len(self.pontos))
        return ponto, np.concatenate([[0], np.cumsum(np.bincount(celula, minlength=self.n_celulas))])


def centro_e_area(pontos: np.ndarray, das_faces: np.ndarray, inicio: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """O centro e o vetor área de cada polígono, pela regra do solver (o docstring do módulo)."""
    lados = np.diff(inicio)
    n, da_face = len(lados), np.repeat(np.arange(len(lados)), lados)
    aqui = pontos[das_faces]
    seguinte = np.arange(1, len(das_faces) + 1)
    seguinte[inicio[1:] - 1] = inicio[:-1]
    depois = aqui[seguinte]
    meio = np.stack([np.bincount(da_face, aqui[:, j], n) for j in range(3)], axis=1) / lados[:, None]
    triangulo = 0.5 * np.cross(depois - aqui, meio[da_face] - aqui)
    area = np.stack([np.bincount(da_face, triangulo[:, j], n) for j in range(3)], axis=1)
    peso = (triangulo * (area / np.linalg.norm(area, axis=1, keepdims=True))[da_face]).sum(axis=1)
    soma = aqui + depois + meio[da_face]
    centro = np.stack([np.bincount(da_face, peso * soma[:, j], n) for j in range(3)], axis=1)
    return centro / (3.0 * np.bincount(da_face, peso, n))[:, None], area


# ---- montar ----------------------------------------------------------------------------------------------------------------------------------
def de_hexaedros(pontos: np.ndarray, celulas: np.ndarray, borda: np.ndarray, nomes: Sequence[tuple[str, bool]]) -> Poliedros:
    """`celulas` (n, 8), na ordem de um hexaedro; `borda` (n, 6): em cada face da borda, a linha de `nomes` da região dela, e −1 nas de dentro.
    `nomes`: (o nome, se é uma parede). A numeração das células fica. ValueError quando uma face de dentro não tem a célula do outro lado,
    ou uma da borda tem."""
    faces = celulas[:, FACES_DO_HEXAEDRO].reshape(-1, 4).astype(np.int64)
    celula, na_borda = np.repeat(np.arange(len(celulas)), 6), borda.ravel()
    da_dona, da_vizinha = hexaedros.outro_lado(faces, len(pontos))                    # a dona, a de menor número, vem antes
    dentro = np.zeros(len(faces), dtype=bool)
    dentro[da_dona] = dentro[da_vizinha] = True
    if np.any(dentro != (na_borda < 0)):
        raise ValueError("a malha não fecha")
    por_ordem = np.lexsort((celula[da_vizinha], celula[da_dona]))
    da_dona, da_vizinha = da_dona[por_ordem], da_vizinha[por_ordem]
    soltas = ordem_da_borda(borda)
    todas = np.concatenate([da_dona, soltas])
    regioes, onde = [], len(da_dona)
    for i, (nome, parede) in enumerate(nomes):
        n = int((na_borda == i).sum())
        regioes.append(Regiao(nome, onde, n, parede))
        onde += n
    return Poliedros(pontos, faces[todas].ravel(), 4 * np.arange(len(todas) + 1), celula[todas], celula[da_vizinha], tuple(regioes))


def ordem_da_borda(borda: np.ndarray) -> np.ndarray:
    """Que face de que célula, em 6·célula + face, é cada uma das faces da borda da malha de `de_hexaedros`, na ordem dela."""
    soltas = np.flatnonzero(borda.ravel() >= 0)
    return soltas[np.argsort(borda.ravel()[soltas], kind="stable")]


# ---- o disco -----------------------------------------------------------------------------------------------------------------------------------
def escrever(caso: Path, malha: Poliedros) -> None:
    """A malha na pasta do caso, nos arquivos e na ordem que o solver lê."""
    pasta = caso / PASTA
    pasta.mkdir(parents=True, exist_ok=True)
    dicionario.escrever_vetores(pasta / "points", malha.pontos, "vectorField", PASTA)
    dicionario.escrever_faces(pasta / "faces", malha.das_faces, malha.inicio, PASTA)
    dicionario.escrever_rotulos(pasta / "owner", malha.dona, PASTA)
    dicionario.escrever_rotulos(pasta / "neighbour", malha.vizinha, PASTA)
    dicionario.escrever_contorno(pasta / "boundary", {r.nome: {"type": "wall" if r.parede else "patch", "nFaces": r.n, "startFace": r.primeira}
                                                      for r in malha.regioes}, PASTA)


def ler(caso: Path) -> Poliedros:
    """O caminho de volta. OSError ou ErroFormato quando ela não está lá ou não se lê; ValueError quando os arquivos não são de uma malha só."""
    pasta = caso / PASTA
    das_faces, inicio = dicionario.ler_faces(pasta / "faces")
    contorno: Mapping = dicionario.ler_contorno(pasta / "boundary")
    regioes = tuple(Regiao(nome, r["startFace"], r["nFaces"], r["type"] == "wall") for nome, r in contorno.items())
    return Poliedros(dicionario.ler_vetores(pasta / "points"), das_faces, inicio, dicionario.ler_rotulos(pasta / "owner"),
                     dicionario.ler_rotulos(pasta / "neighbour"), regioes)
