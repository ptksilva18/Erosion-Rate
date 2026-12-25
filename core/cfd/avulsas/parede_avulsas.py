"""A PAREDE de uma malha com células avulsas, face a face (core/cfd/superficie.py e faces_parede.py): as faces dos tubos que ficam, e depois as das avulsas, na
ordem de core/cfd/avulsas/malha_avulsas.py. O lugar de uma face que não é de tubo nenhum quem diz é cada malha (`lugares_das_avulsas`): o s da linha de centro e
um ângulo, como o das outras.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property
from typing import Any

import numpy as np

from core.cfd import faces_parede, superficie, tetraedros
from core.cfd.avulsas.malha_avulsas import MalhaComAvulsas
from core.cfd.faces_parede import FacesDaParede, NaParede
from core.cfd.malha_bloco import PAREDE, PAREDE_ALVO
from core.cfd.ordem_celulas import Lugares
from core.cfd.superficie import Superficie


@dataclass(frozen=True)
class SuperficieComAvulsas(Superficie):
    malha: MalhaComAvulsas

    @cached_property
    def dos_tubos(self) -> Superficie:
        """A da malha de tubos inteira."""
        return superficie.da_malha(self.malha.cheia)

    @property
    def n_dos_tubos(self) -> int:
        """As faces que são dos tubos: as primeiras."""
        return len(self) - len(self.malha.avulsa_no_alvo)

    def lugares_das_avulsas(self) -> tuple[np.ndarray, np.ndarray]:
        """(o s contado da entrada do domínio [m], o ângulo) de cada uma."""
        raise NotImplementedError

    @cached_property
    def lugares(self) -> tuple[np.ndarray, np.ndarray]:
        nos_tubos, nas_avulsas = self.dos_tubos.lugares, self.lugares_das_avulsas()
        return tuple(np.concatenate([x[self.malha.faces_que_ficam], y]) for x, y in zip(nos_tubos, nas_avulsas))

    @cached_property
    def na_perna_cega(self) -> np.ndarray:
        dos_tubos = self.dos_tubos.na_perna_cega[self.malha.faces_que_ficam]
        return np.concatenate([dos_tubos, np.zeros(len(self) - len(dos_tubos), dtype=bool)])

    def faces(self, parte: slice) -> slice:
        """Um pedaço das avulsas, contado da primeira delas, nesta lista."""
        return slice(self.n_dos_tubos + parte.start, self.n_dos_tubos + parte.stop)

    def nos_tubos(self, valores: np.ndarray) -> np.ndarray:
        """Um valor por face da malha de tubos inteira, com nan nas que saíram."""
        saida = np.full((len(self.dos_tubos), *valores.shape[1:]), np.nan)
        saida[self.malha.faces_que_ficam] = valores[:self.n_dos_tubos]
        return saida

    def na_parede(self, valores: np.ndarray) -> NaParede:
        inteiros = self.dos_tubos.na_parede(self.nos_tubos(valores))
        return NaParede(inteiros.lados, inteiros.fundos, valores[self.n_dos_tubos:])

    def do_solver(self, _faces: FacesDaParede, contorno: dict[str, dict[str, Any]], n_faces: int) -> np.ndarray:
        saida = np.full(n_faces, -1, dtype=np.int64)
        for regiao, quais in no_disco(self.malha).items():
            saida[contorno[regiao]["startFace"]:][:len(quais)] = quais
        return saida


def _no_alvo(malha: MalhaComAvulsas) -> np.ndarray:
    """(faces,): se cada uma é da parede-alvo."""
    return np.concatenate([superficie.do_alvo(malha.cheia)[malha.faces_que_ficam], malha.avulsa_no_alvo])


def montar(classe: type[SuperficieComAvulsas], malha: MalhaComAvulsas) -> SuperficieComAvulsas:
    """A de `classe`, a de cada malha."""
    return classe(malha, np.concatenate([superficie.da_malha(malha.cheia).cantos[malha.faces_que_ficam], malha.cantos_das_avulsas]), _no_alvo(malha))


def no_disco(malha: MalhaComAvulsas) -> dict[str, np.ndarray]:
    """As faces da superfície de cada parede, na ordem em que o programa as gravou."""
    no_alvo, borda = _no_alvo(malha), malha.borda.ravel()
    faces = tetraedros.PAREDE - borda[borda <= tetraedros.PAREDE]             # a ordem é a das células
    return {PAREDE: faces[~no_alvo[faces]], PAREDE_ALVO: faces[no_alvo[faces]]}


@dataclass(frozen=True)
class FacesComAvulsas(FacesDaParede):
    malha: MalhaComAvulsas

    def arrumar(self, valores: dict[str, np.ndarray]) -> NaParede:
        na_ordem = np.empty(sum(map(len, valores.values())))
        for regiao, quais in no_disco(self.malha).items():
            na_ordem[quais] = valores[regiao]
        return superficie.da_malha(self.malha).na_parede(na_ordem)


@faces_parede.localizar.register
def localizar(malha: MalhaComAvulsas, _lugares: Lugares, dono: np.ndarray, contorno: dict[str, dict[str, Any]]) -> FacesDaParede:
    # a malha do disco é a que o programa escreveu: basta conferir que é mesmo ela
    borda = malha.borda.ravel()
    na_parede = np.flatnonzero(borda <= tetraedros.PAREDE)
    da_celula = np.empty(len(na_parede), dtype=np.int64)
    da_celula[tetraedros.PAREDE - borda[na_parede]] = na_parede // 6
    for regiao, quais in no_disco(malha).items():
        n, primeira = contorno[regiao]["nFaces"], contorno[regiao]["startFace"]
        if n != len(quais):
            raise ValueError(f"{regiao}: {n} faces, esperadas {len(quais)}")
        if not np.array_equal(dono[primeira:primeira + n], da_celula[quais]):
            raise ValueError(f"{regiao}: uma face fora do lugar")
    return FacesComAvulsas(malha, [], [], {})


@faces_parede.do_alvo.register
def do_alvo(malha: MalhaComAvulsas, valores: NaParede) -> np.ndarray:
    nos_tubos = faces_parede.do_alvo(malha.cheia, valores)[malha.faces_que_ficam[superficie.do_alvo(malha.cheia)]]
    return np.concatenate([nos_tubos, valores.avulsas[malha.avulsa_no_alvo]])


@faces_parede.das_celulas.register
def das_celulas(malha: MalhaComAvulsas, por_tubo: list[np.ndarray]) -> NaParede:
    nos_tubos = faces_parede.das_celulas(malha.cheia, por_tubo[:-1])
    celula, face = np.nonzero(malha.borda_das_avulsas <= tetraedros.PAREDE)
    avulsas = np.empty((len(celula), *por_tubo[-1].shape[1:]), dtype=por_tubo[-1].dtype)
    avulsas[tetraedros.PAREDE - malha.borda_das_avulsas[celula, face]] = por_tubo[-1][celula]
    return NaParede(nos_tubos.lados, nos_tubos.fundos, avulsas)


@faces_parede.areas.register
def areas(malha: MalhaComAvulsas) -> NaParede:
    parede = superficie.da_malha(malha)
    return parede.na_parede(parede.areas)
