"""O MEIO DO GRÃO NO DISCO (core/cfd/meio_do_grao.py): um arquivo por arranjo, para os processos da conta das trajetórias lerem todos a mesma cópia,
sem trazê-la para a memória de cada um. Só enquanto os grãos correm.
"""
from __future__ import annotations

from dataclasses import fields
from pathlib import Path

import numpy as np

from core.cfd.meio_do_grao import Junto, Meio
from core.cfd.tetraedros import Tetraedros

PARTES = {"tetra": Tetraedros, "junto": Junto}
CAMPOS = ("velocidade", "aceleracao", "turbulencia")
LUGARES = ("pontos", "centros")


def gravar(pasta: Path, meio: Meio) -> None:
    for parte, classe in PARTES.items():
        for campo in fields(classe):
            np.save(pasta / f"{parte}_{campo.name}.npy", getattr(getattr(meio, parte), campo.name))
    for campo in CAMPOS:
        if (par := getattr(meio, campo)) is not None:
            for lugar, valores in zip(LUGARES, par):
                np.save(pasta / f"{campo}_{lugar}.npy", valores)


def abrir(pasta: Path) -> Meio:
    partes = {parte: classe(**{campo.name: _ler(pasta / f"{parte}_{campo.name}.npy") for campo in fields(classe)})
              for parte, classe in PARTES.items()}
    campos = {campo: tuple(_ler(pasta / f"{campo}_{lugar}.npy") for lugar in LUGARES)
              if (pasta / f"{campo}_{LUGARES[0]}.npy").is_file() else None for campo in CAMPOS}
    return Meio(**partes, **campos)


def _ler(arquivo: Path) -> np.ndarray:
    # como arranjo comum: a classe do numpy para um arquivo aberto na memória custa em cada conta
    return np.asarray(np.load(arquivo, mmap_mode="r", allow_pickle=False))
