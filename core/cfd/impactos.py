"""O QUE FICA DE UMA CONTA DAS TRAJETÓRIAS (core/cfd/trajetoria.py), no arranjo compacto em que o programa o guarda, um arquivo por rodada: os
choques dos grãos na parede e a chegada deles ao alvo.

Os choques ficam em seguida para cada grão, na ordem em que aconteceram. A velocidade é a de ANTES do ricochete, e o ângulo, o que ela faz com a
parede lisa no lugar do choque. Um grão que escorrega encostado na parede não bate: por onde a areia chega ao alvo, quem diz é o lugar em que
cada grão entra nele (core/cfd/areia_no_fundo.py).
"""
from __future__ import annotations

import zipfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from core.cfd.dicionario import ErroFormato


@dataclass(frozen=True)
class Impactos:
    """Um por linha."""

    particula: np.ndarray        # o termo da sequência que a lançou, contado de 1 (core/cfd/injecao_areia.py)
    face: np.ndarray             # na lista de core/cfd/superficie.Superficie
    posicao: np.ndarray          # (n, 3) [m]
    velocidade: np.ndarray       # o módulo [m/s]
    angulo: np.ndarray           # [rad]

    def __len__(self) -> int:
        return len(self.face)

    def em_ordem(self) -> Impactos:
        """Os de cada grão em seguida; entre os dele, a ordem em que já estavam."""
        ordem = np.argsort(self.particula, kind="stable")
        return Impactos(*(getattr(self, campo)[ordem] for campo in Impactos.__dataclass_fields__))

    def vezes_antes(self, quais: np.ndarray) -> np.ndarray:
        """Quantas vezes a mesma partícula já tinha batido numa face de `quais` (um bool por face) antes de cada choque."""
        aqui = quais[self.face].astype(np.int64)
        ate = np.cumsum(aqui) - aqui
        primeira = np.concatenate(([True], self.particula[1:] != self.particula[:-1])) if len(self) else np.empty(0, dtype=bool)
        return ate - np.maximum.accumulate(np.where(primeira, ate, 0)) if len(self) else ate


@dataclass(frozen=True)
class Chegadas:
    """Onde cada grão entrou no alvo, a primeira vez que entrou. Um por linha."""

    particula: np.ndarray
    posicao: np.ndarray          # (n, 3) [m]
    velocidade: np.ndarray       # o módulo [m/s]

    def __len__(self) -> int:
        return len(self.particula)


@dataclass(frozen=True)
class Levados:
    choques: Impactos
    chegadas: Chegadas


_PARTES = {"choques": Impactos, "chegadas": Chegadas}


def juntar_colunas(partes: list) -> Impactos | Chegadas:
    """As linhas de todas, que são da mesma classe, em seguida."""
    classe = type(partes[0])
    return classe(*(np.concatenate([getattr(p, campo) for p in partes]) for campo in classe.__dataclass_fields__))


def juntar(partes: list[Levados]) -> Levados:
    return Levados(*(juntar_colunas([getattr(p, parte) for p in partes]) for parte in _PARTES))


def gravar(arquivo: Path, levados: Levados) -> None:
    with arquivo.open("wb") as saida:
        np.savez(saida, **{f"{parte}_{campo}": getattr(getattr(levados, parte), campo)
                           for parte, classe in _PARTES.items() for campo in classe.__dataclass_fields__})


def ler(arquivo: Path) -> Levados:
    """OSError ou ErroFormato quando ele não está lá ou não se lê."""
    try:
        with np.load(arquivo, allow_pickle=False) as lido:
            partes = [classe(*(lido[f"{parte}_{campo}"] for campo in classe.__dataclass_fields__)) for parte, classe in _PARTES.items()]
    except (KeyError, ValueError, EOFError, zipfile.BadZipFile) as erro:
        raise ErroFormato(f"{arquivo.name}: {erro}") from None
    if any(len(getattr(p, campo)) != len(p) for p in partes for campo in p.__dataclass_fields__):
        raise ErroFormato(f"{arquivo.name}: colunas de tamanhos diferentes")
    return Levados(*partes)
