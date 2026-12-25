"""O MEIO DO GRÃO NO DISCO (core/cfd/meio_do_grao.py): um arquivo por arranjo, para os processos da conta das trajetórias lerem todos a mesma cópia,
sem trazê-la para a memória de cada um. Só enquanto os grãos correm.

    <pasta>/                   o que é da malha: um arquivo por arranjo
    <pasta>/quadro<k>/         o que é do escoamento no instante k: um só num escoamento parado, e vários seguidos num que muda no tempo
"""
from __future__ import annotations

from dataclasses import fields
from pathlib import Path

import numpy as np

from core.cfd.livre.tetraedros import TetraedrosLivres
from core.cfd.malha_bloco import PAREDE, PAREDE_ALVO, Malha
from core.cfd.meio_do_grao import Junto, Meio
from core.cfd.tetraedros import Tetraedros

CAMPOS = ("velocidade", "aceleracao", "turbulencia", "densidade")
LUGARES = ("pontos", "centros")
DO_ESCOAMENTO = ("velocidade", "excesso", "lam")              # as colunas de Junto que mudam com ele; as outras são da malha


def _da_malha(classe: type) -> list[tuple[str, str]]:
    """(a parte do meio, o campo dela); `classe`: a dos tetraedros."""
    return [("tetra", campo.name) for campo in fields(classe)] + [("junto", c.name) for c in fields(Junto) if c.name not in DO_ESCOAMENTO]


def _classe(pasta: Path) -> type:
    """A dos tetraedros gravados: a que tem todos os campos dela na pasta."""
    return next(c for c in (Tetraedros, TetraedrosLivres) if all((pasta / f"tetra_{campo.name}.npy").is_file() for campo in fields(c)))


def gravar(pasta: Path, meio: Meio, quadro: int = 0) -> None:
    """`quadro`: o número do instante; o que é da malha grava-se com o zero."""
    if quadro == 0:
        for parte, campo in _da_malha(type(meio.tetra)):
            np.save(pasta / f"{parte}_{campo}.npy", getattr(getattr(meio, parte), campo))
    dele = _do_quadro(pasta, quadro)
    dele.mkdir()
    for campo in DO_ESCOAMENTO:
        np.save(dele / f"junto_{campo}.npy", getattr(meio.junto, campo))
    for campo in CAMPOS:
        if (par := getattr(meio, campo)) is not None:
            for lugar, valores in zip(LUGARES, par):
                np.save(dele / f"{campo}_{lugar}.npy", valores)


def espaco(malha: Malha, turbulento: bool, quadros: int, comprime: bool = False) -> float:
    """Quantos bytes tem o que é do escoamento em `quadros` instantes. O que é da malha grava-se uma vez só, e fica de fora."""
    nos_lugares = 3 + 3 + (2 if turbulento else 0) + (1 if comprime else 0)          # a velocidade, a aceleração, k e k/ε, a densidade
    nas_faces = 9 * 3 + 1 + 1                                     # as colunas de DO_ESCOAMENTO
    faces = malha.n_faces_parede[PAREDE] + malha.n_faces_parede[PAREDE_ALVO]
    return 8.0 * quadros * (nos_lugares * (malha.n_pontos + malha.n_celulas) + nas_faces * faces)


class Quadros:
    """Os meios gravados numa pasta: `quadros(k)` abre o do instante k."""

    def __init__(self, pasta: Path) -> None:
        self.pasta = pasta
        self.n = sum(1 for _ in pasta.glob("quadro*"))
        classe = _classe(pasta)
        lidos = {(parte, campo): _ler(pasta / f"{parte}_{campo}.npy") for parte, campo in _da_malha(classe)}
        self._tetra = classe(**{campo: valores for (parte, campo), valores in lidos.items() if parte == "tetra"})
        self._junto = {campo: valores for (parte, campo), valores in lidos.items() if parte == "junto"}

    def __len__(self) -> int:
        return self.n

    def __call__(self, quadro: int) -> Meio:
        dele = _do_quadro(self.pasta, quadro)
        junto = Junto(**self._junto, **{campo: _ler(dele / f"junto_{campo}.npy") for campo in DO_ESCOAMENTO})
        campos = {campo: tuple(_ler(dele / f"{campo}_{lugar}.npy") for lugar in LUGARES)
                  if (dele / f"{campo}_{LUGARES[0]}.npy").is_file() else None for campo in CAMPOS}
        return Meio(self._tetra, junto=junto, **campos)


def abrir(pasta: Path) -> Meio:
    """O do primeiro instante: o único num escoamento parado."""
    return Quadros(pasta)(0)


def _do_quadro(pasta: Path, quadro: int) -> Path:
    return pasta / f"quadro{quadro}"


def _ler(arquivo: Path) -> np.ndarray | int:
    # como arranjo comum: a classe do numpy para um arquivo aberto na memória custa em cada conta
    lido = np.asarray(np.load(arquivo, mmap_mode="r", allow_pickle=False))
    return lido if lido.ndim else lido.item()
