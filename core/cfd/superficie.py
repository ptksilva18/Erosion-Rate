"""A PAREDE COMO UMA LISTA DE FACES, para o que chega a ela ponto a ponto: o choque de uma partícula, a erosão num disco.

A ordem é a de core/cfd/faces_parede.NaParede desfiada: os lados de cada tubo, estação por estação e, em cada uma, em volta; depois os
fundos das pernas cegas. `do_solver` diz que face desta lista é cada face da malha gravada pelo solver.

ONDE ESTÁ CADA FACE, para se dizer a uma pessoa: o s da linha de centro e o ângulo em volta do tubo. O ponto da linha é o do meio das duas
estações da face, mais o que o centro dela passa dele ao longo da tangente: zero onde as estações são planas. Numa perna cega o s segue a
reta do tronco, a partir do nó do tê.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property, singledispatch
from typing import Any

import numpy as np

from core.cfd import secao_malha
from core.cfd.faces_parede import FacesDaParede, NaParede
from core.cfd.malha_bloco import PAREDE, PAREDE_ALVO, Malha, centro_e_area


@dataclass(frozen=True)
class Ponta:
    """A face da ponta da haste de uma sonda (core/cfd/haste.py)."""

    faces: np.ndarray              # (faces,): se cada uma é dela
    area: float                    # a exata: π·r²/cos α [m²]
    parte_da_secao: float          # a projeção dela na seção do tubo, em partes da seção: r²·tan α/R²


@dataclass(frozen=True)
class Superficie:
    malha: Malha
    cantos: np.ndarray             # (faces, 4, 3) [m], na ordem em que a normal sai do fluido
    no_alvo: np.ndarray            # (faces,)

    @cached_property
    def _medidas(self) -> tuple[np.ndarray, np.ndarray]:
        return centro_e_area(self.cantos)

    @property
    def centros(self) -> np.ndarray:
        return self._medidas[0]

    @cached_property
    def areas(self) -> np.ndarray:
        """[m²]"""
        return np.linalg.norm(self._medidas[1], axis=1)

    @cached_property
    def normais(self) -> np.ndarray:
        """As unitárias, para fora do fluido."""
        return self._medidas[1] / self.areas[:, None]

    def __len__(self) -> int:
        return len(self.cantos)

    @cached_property
    def lugares(self) -> tuple[np.ndarray, np.ndarray]:
        """(o s contado da entrada do domínio [m], o ângulo em volta do tubo a partir da direção e1 da seção (core/cfd/varredura.py), no
        sentido de e2, entre −π e π)."""
        tubos, centros = self.malha.tubos, self.centros
        fim = np.cumsum([tubo.estacoes[-1] for tubo in tubos[:self.malha.n_na_linha]])
        comeco = {i: 0.0 if i == 0 else float(fim[i - 1]) for i in range(self.malha.n_na_linha)}
        comeco |= {te.cega: float(fim[te.chega]) for te in self.malha.tes}
        s, angulo, i = np.empty(len(self)), np.empty(len(self)), 0

        def por(t: int, na_linha: np.ndarray, vezes: int) -> None:
            nonlocal i
            quais = slice(i, i + vezes * len(na_linha))
            eixo, tangente, e1, e2 = np.repeat(tubos[t].varredura.triedros(na_linha), vezes, axis=0).transpose(1, 0, 2)
            braco = centros[quais] - eixo
            s[quais] = comeco[t] + np.repeat(na_linha, vezes) + (braco * tangente).sum(axis=1)
            angulo[quais] = np.arctan2((braco * e2).sum(axis=1), (braco * e1).sum(axis=1))
            i = quais.stop

        for t, tubo in enumerate(tubos):
            por(t, (tubo.estacoes[:-1] + tubo.estacoes[1:]) / 2.0, self.malha.secao.n_volta)
        for t, tubo in enumerate(tubos):
            if tubo.cego:
                por(t, tubo.estacoes[-1:], self.malha.secao.n_celulas)
        return s, angulo

    @cached_property
    def na_perna_cega(self) -> np.ndarray:
        """(faces,): as do lado e as do fundo das pernas cegas."""
        n, tubos = self.malha.n_na_linha, self.malha.tubos
        lados = [np.full(tubo.n_ao_longo * self.malha.secao.n_volta, t >= n) for t, tubo in enumerate(tubos)]
        return np.concatenate([*lados, np.ones(len(self) - sum(map(len, lados)), dtype=bool)])

    @property
    def ponta(self) -> Ponta | None:
        """A de uma sonda; None numa malha sem uma (core/cfd/sonda/parede_sonda.py)."""
        return None

    @property
    def por_parte(self) -> dict[str, np.ndarray]:
        """(faces,), se cada uma é dela, de cada parte com nome da parede-alvo: as de um choke (core/cfd/choke/parede_choke.py). Vazio nas outras malhas."""
        return {}

    def parte_da_face(self, face: int) -> str | None:
        """A parte com nome em que uma face está; None nas que não são de nenhuma."""
        return next((nome for nome, dela in self.por_parte.items() if dela[face]), None)

    def na_parede(self, valores: np.ndarray) -> NaParede:
        """Um valor por face (um número ou um vetor), de volta ao tubo, à estação e ao lugar em volta."""
        lados, fundos, i = [], {}, 0
        volta, na_secao = self.malha.secao.n_volta, self.malha.secao.n_celulas
        for tubo in self.malha.tubos:
            n = tubo.n_ao_longo * volta
            lados.append(valores[i:i + n].reshape(tubo.n_ao_longo, volta, *valores.shape[1:]))
            i += n
        for t, tubo in enumerate(self.malha.tubos):
            if tubo.cego:
                fundos[t] = valores[i:i + na_secao]
                i += na_secao
        return NaParede(lados, fundos)

    def do_solver(self, faces: FacesDaParede, contorno: dict[str, dict[str, Any]], n_faces: int) -> np.ndarray:
        """Para cada uma das `n_faces` faces da malha gravada, a posição dela nesta lista; −1 nas que não são da parede."""
        comeco = {regiao: contorno[regiao]["startFace"] for regiao in (PAREDE, PAREDE_ALVO)}
        partes = [(indices + np.where(no_alvo, comeco[PAREDE_ALVO], comeco[PAREDE])[:, None]).ravel()
                  for no_alvo, indices in zip(faces.regiao_lados, faces.lados)]
        partes += [faces.fundos[i] + comeco[PAREDE_ALVO if tubo.fundo_alvo else PAREDE]
                   for i, tubo in enumerate(self.malha.tubos) if tubo.cego]
        saida = np.full(n_faces, -1, dtype=np.int64)
        na_malha = np.concatenate(partes)
        saida[na_malha] = np.arange(len(na_malha))
        return saida


def do_alvo(malha: Malha) -> np.ndarray:
    """(faces,): se cada uma é da parede-alvo."""
    lados = [np.repeat((np.arange(tubo.n_ao_longo) >= tubo.alvo0) & (np.arange(tubo.n_ao_longo) < tubo.alvo1), malha.secao.n_volta)
             for tubo in malha.tubos]
    return np.concatenate([*lados, *(np.full(malha.secao.n_celulas, tubo.fundo_alvo) for tubo in malha.tubos if tubo.cego)])


@singledispatch
def da_malha(malha: Malha) -> Superficie:
    """A de uma malha com uma sonda está em core/cfd/sonda/parede_sonda.py, e a de um choke, em core/cfd/choke/parede_choke.py."""
    cantos, fundos = [], []
    q = secao_malha.quadrilateros(malha.secao)
    for tubo in malha.tubos:
        p = tubo.pontos_da_parede()
        a, b = p[:-1], p[1:]
        cantos.append(np.stack([a, np.roll(a, -1, axis=1), np.roll(b, -1, axis=1), b], axis=2).reshape(-1, 4, 3))
        if tubo.cego:
            fundos.append(tubo.secoes(slice(-1, None))[0][q])
    return Superficie(malha, np.concatenate([*cantos, *fundos]), do_alvo(malha))
