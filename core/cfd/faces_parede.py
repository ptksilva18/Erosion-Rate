"""AS FACES DA PAREDE no disco: de que tubo, estação e lugar em volta é cada uma, para um valor por face lido do solver (a tensão na
parede, o y⁺, a pressão) voltar ao lugar dele.

O solver guarda as faces de cada parede em seguida, a partir da primeira que o arquivo «boundary» diz, e o arquivo «owner» dá a célula
de cada uma; onde a célula está, core/cfd/ordem_celulas.py sabe. As do anel de fora da seção encostam na parede do tubo: a face é a
de número j em volta, o mesmo da célula. No fundo de uma perna cega todas as células da seção têm uma face, e as do anel de fora têm
duas, a do lado e a do fundo: quando as duas são da mesma parede, a do lado vem antes, a ordem em que core/cfd/referencia.py as pede.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import singledispatch
from typing import Any

import numpy as np

from core.cfd import secao_malha
from core.cfd.malha_bloco import PAREDE, PAREDE_ALVO, Malha, centro_e_area
from core.cfd.ordem_celulas import Lugares


@dataclass(frozen=True)
class NaParede:
    """Um valor por face da parede, arrumado; também serve às áreas delas."""

    lados: list[np.ndarray]              # um por tubo: (células ao longo, faces em volta)
    fundos: dict[int, np.ndarray]        # o de cada perna cega: (células da seção,)
    # numa malha com células avulsas (core/cfd/avulsas/malha_avulsas.py), o das faces delas; os lados têm nan nas caixas que elas tomaram
    avulsas: np.ndarray | None = None


@dataclass(frozen=True)
class FacesDaParede:
    """O índice de cada face no arranjo de cada parede do solver."""

    malha: Malha
    regiao_lados: list[np.ndarray]       # (células ao longo,): se a face é da parede-alvo
    lados: list[np.ndarray]              # (células ao longo, faces em volta): a posição na lista da parede dela
    fundos: dict[int, np.ndarray]

    def arrumar(self, valores: dict[str, np.ndarray]) -> NaParede:
        """Os `valores` de cada parede (PAREDE e PAREDE_ALVO), um número por face."""
        lados = []
        for no_alvo, indices in zip(self.regiao_lados, self.lados):
            lado = np.empty(indices.shape)
            lado[no_alvo] = valores[PAREDE_ALVO][indices[no_alvo]]
            lado[~no_alvo] = valores[PAREDE][indices[~no_alvo]]
            lados.append(lado)
        fundos = {i: valores[PAREDE_ALVO if self.malha.tubos[i].fundo_alvo else PAREDE][indices]
                  for i, indices in self.fundos.items()}
        return NaParede(lados, fundos)


@singledispatch
def localizar(malha: Malha, lugares: Lugares, dono: np.ndarray, contorno: dict[str, dict[str, Any]]) -> FacesDaParede:
    """`dono`: a célula de cada face da malha; `contorno`: o arquivo «boundary». ValueError quando eles não são os da malha."""
    volta = malha.secao.n_volta
    no_alvo = [_do_alvo(tubo.n_ao_longo, tubo.alvo0, tubo.alvo1) for tubo in malha.tubos]
    lados = [np.full((tubo.n_ao_longo, volta), -1, dtype=np.int64) for tubo in malha.tubos]
    fundos = {i: np.full(malha.secao.n_celulas, -1, dtype=np.int64) for i, tubo in enumerate(malha.tubos) if tubo.cego}
    for regiao in (PAREDE, PAREDE_ALVO):
        n, primeira = contorno[regiao]["nFaces"], contorno[regiao]["startFace"]
        if n != malha.n_faces_parede[regiao]:
            raise ValueError(f"{regiao}: {n} faces, esperadas {malha.n_faces_parede[regiao]}")
        donos = dono[primeira:primeira + n]
        na_ordem = np.zeros(n, dtype=bool)                        # se é a primeira vez que a célula aparece nesta parede
        na_ordem[np.unique(donos, return_index=True)[1]] = True
        for i in range(len(malha.tubos)):
            quais = np.flatnonzero(lugares.tubo[donos] == i)
            estacao, na_secao = lugares.estacao[donos[quais]], lugares.na_secao[donos[quais]]
            do_lado = (na_secao < volta) & na_ordem[quais] & (no_alvo[i][estacao] == (regiao == PAREDE_ALVO))
            lados[i][estacao[do_lado], na_secao[do_lado]] = quais[do_lado]
            resto = ~do_lado
            if resto.any():
                if i not in fundos or np.any(estacao[resto] != malha.tubos[i].n_ao_longo - 1):
                    raise ValueError(f"{regiao}: uma face fora do lugar")
                fundos[i][na_secao[resto]] = quais[resto]
    if any(np.any(indices < 0) for indices in (*lados, *fundos.values())):
        raise ValueError("uma face da parede sem lugar")
    return FacesDaParede(malha, no_alvo, lados, fundos)


def _do_alvo(n: int, a: int, b: int) -> np.ndarray:
    k = np.arange(n)
    return (k >= a) & (k < b)


@singledispatch
def do_alvo(malha: Malha, valores: NaParede) -> np.ndarray:
    """Os das faces da parede-alvo. As de uma malha com células avulsas estão em core/cfd/avulsas/parede_avulsas.py."""
    return np.concatenate([*(lado[tubo.alvo0:tubo.alvo1].ravel() for lado, tubo in zip(valores.lados, malha.tubos)),
                           *(valores.fundos[i] for i, tubo in enumerate(malha.tubos) if tubo.fundo_alvo)])


@singledispatch
def das_celulas(malha: Malha, por_tubo: list[np.ndarray]) -> NaParede:
    """O valor da célula encostada em cada face da parede; `por_tubo`: os de core/cfd/ordem_celulas.Lugares.em_ordem."""
    return NaParede([p[:, :malha.secao.n_volta] for p in por_tubo], {i: por_tubo[i][-1] for i, tubo in enumerate(malha.tubos) if tubo.cego})


@singledispatch
def em_volta(malha: Malha, valores: NaParede) -> list[np.ndarray]:
    """Os das faces em volta de cada estação dos tubos da linha de centro, (células ao longo, faces), sem as pernas cegas."""
    return valores.lados[:malha.n_na_linha]


def s_das_celulas(malha: Malha) -> np.ndarray:
    """O do meio de cada célula ao longo da linha de centro, na ordem de `em_volta` [m]."""
    antes, s = 0.0, []
    for tubo in malha.tubos[:malha.n_na_linha]:
        s.append(antes + (tubo.estacoes[:-1] + tubo.estacoes[1:]) / 2.0)
        antes += float(tubo.estacoes[-1])
    return np.concatenate(s)


@singledispatch
def areas(malha: Malha) -> NaParede:
    """A de cada face da parede [m²], pela regra do solver."""
    lados, fundos = [], {}
    q = secao_malha.quadrilateros(malha.secao)
    for i, tubo in enumerate(malha.tubos):
        p = tubo.pontos_da_parede()
        a, b = p[:-1], p[1:]
        faces = np.stack([a, np.roll(a, -1, axis=1), np.roll(b, -1, axis=1), b], axis=2)
        lados.append(_area(faces.reshape(-1, 4, 3)).reshape(faces.shape[:2]))
        if tubo.cego:
            fundos[i] = _area(tubo.secoes(slice(-1, None))[0][q])
    return NaParede(lados, fundos)


def _area(faces: np.ndarray) -> np.ndarray:
    return np.linalg.norm(centro_e_area(faces)[1], axis=1)
