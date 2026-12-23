"""OS CHOQUES DAS PARTÍCULAS NA PAREDE, como o solver os registra: a leitura do arquivo dele e o arranjo compacto em que o programa os guarda.

O solver grava uma linha por choque: o instante, o processo, o lugar, a face, quem é a partícula, o diâmetro e a velocidade. A velocidade é
a de ANTES do rebote (medido: BUGS.md §43). A face é a da malha inteira quando ele roda em um processo só, e a da parte dela em cada
processo quando roda em vários: o arquivo «faceProcAddressing» traz a da malha inteira (somada de 1, com o sinal do lado).

Quem é a partícula: o solver as numera na ordem em que nascem, e todas nascem no processo que tem a entrada (core/cfd/decomposicao.py). O
número é então o lugar dela em core/cfd/injecao_areia.Partida, e o diâmetro, que o solver repete em cada choque, o confere.

Os choques ficam na ordem de cada partícula: a da idade dela.
"""
from __future__ import annotations

import re
import zipfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from core.cfd.dicionario import ErroFormato

COLUNAS = ("Time", "currentProc", "position0", "position1", "position2", "facei", "origProc", "origId", "d", "U0", "U1", "U2", "age")
CAMPOS = ("position", "facei", "origProc", "origId", "d", "U", "age")        # os que se pedem ao solver
TOL_DIAMETRO = 1.0e-12
_FORA = re.compile(r'[#"()]')
_SEM_PARENTESES = bytes.maketrans(b"()", b"  ")


@dataclass(frozen=True)
class Impactos:
    """Um por linha."""

    particula: np.ndarray        # o termo da sequência que a lançou, contado de 1 (core/cfd/injecao_areia.py)
    face: np.ndarray             # na lista de core/cfd/superficie.Superficie
    posicao: np.ndarray          # (n, 3) [m]
    velocidade: np.ndarray       # (n, 3), a de antes do rebote [m/s]

    def __len__(self) -> int:
        return len(self.face)

    def vezes_antes(self, quais: np.ndarray) -> np.ndarray:
        """Quantas vezes a mesma partícula já tinha batido numa face de `quais` (um bool por face) antes de cada choque."""
        aqui = quais[self.face].astype(np.int64)
        ate = np.cumsum(aqui) - aqui
        primeira = np.concatenate(([True], self.particula[1:] != self.particula[:-1])) if len(self) else np.empty(0, dtype=bool)
        return ate - np.maximum.accumulate(np.where(primeira, ate, 0)) if len(self) else ate


def juntar(partes: list[Impactos]) -> Impactos:
    return Impactos(*(np.concatenate([getattr(p, campo) for p in partes]) for campo in Impactos.__dataclass_fields__))


def ler_do_solver(arquivos: list[Path], faces: np.ndarray, dos_processos: list[np.ndarray] | None, primeira: int,
                  diametros: np.ndarray) -> Impactos:
    """Os choques de uma rodada. `faces`: de cada face da malha, o lugar dela na lista da superfície (−1 fora da parede);
    `dos_processos`: o «faceProcAddressing» de cada processo, None com um só; `primeira`: o termo da sequência da primeira partícula da
    rodada; `diametros`: os das partículas dela. ErroFormato quando os arquivos não são os desta rodada."""
    t = np.concatenate([_tabela(arquivo) for arquivo in arquivos])
    processo, face, de_onde, numero = (t[:, COLUNAS.index(nome)].astype(np.int64) for nome in ("currentProc", "facei", "origProc", "origId"))
    if len(np.unique(de_onde)) > 1 or np.any((numero < 0) | (numero >= len(diametros))):
        raise ErroFormato("choques de partículas que esta rodada não lançou")
    if np.any(np.abs(t[:, COLUNAS.index("d")] / diametros[numero] - 1.0) > TOL_DIAMETRO):
        raise ErroFormato("choques de partículas com outro diâmetro")
    if dos_processos is not None:
        comeco = np.cumsum([0, *(len(lista) for lista in dos_processos)])
        if np.any((processo < 0) | (processo >= len(dos_processos))) or np.any((face < 0) | (face >= np.diff(comeco)[processo])):
            raise ErroFormato("choques numa face que o processo não tem")
        face = np.abs(np.concatenate(dos_processos)[comeco[processo] + face]) - 1
    if np.any((face < 0) | (face >= len(faces))) or np.any(faces[face] < 0):
        raise ErroFormato("choques numa face que não é da parede")
    ordem = np.lexsort((t[:, COLUNAS.index("age")], numero))
    p, u = COLUNAS.index("position0"), COLUNAS.index("U0")
    return Impactos(primeira + numero[ordem], faces[face][ordem], t[ordem, p:p + 3], t[ordem, u:u + 3])


def _tabela(arquivo: Path) -> np.ndarray:
    with arquivo.open("rb") as aberto:
        cabecalho = _FORA.sub(" ", aberto.readline().decode("latin-1")).split()
        corpo = aberto.read()
    if not cabecalho[2:] and not corpo.strip():                     # nenhuma partícula bateu nessa parede: só os dois primeiros nomes
        return np.empty((0, len(COLUNAS)))
    if tuple(cabecalho) != COLUNAS:
        raise ErroFormato(f"{arquivo.name}: outras colunas ({' '.join(cabecalho)})")
    try:
        valores = np.array(corpo.translate(_SEM_PARENTESES).split(), dtype=float)
    except ValueError as erro:
        raise ErroFormato(f"{arquivo.name}: {erro}") from None
    if len(valores) % len(COLUNAS):
        raise ErroFormato(f"{arquivo.name}: uma linha sem todas as colunas")
    return valores.reshape(-1, len(COLUNAS))


# ---- o arranjo do programa ---------------------------------------------------------------------------------------------------
def gravar(arquivo: Path, i: Impactos) -> None:
    with arquivo.open("wb") as saida:
        np.savez(saida, **{campo: getattr(i, campo) for campo in Impactos.__dataclass_fields__})


def ler(arquivo: Path) -> Impactos:
    """OSError ou ErroFormato quando ele não está lá ou não se lê."""
    try:
        with np.load(arquivo, allow_pickle=False) as lido:
            i = Impactos(*(lido[campo] for campo in Impactos.__dataclass_fields__))
    except (KeyError, ValueError, EOFError, zipfile.BadZipFile) as erro:
        raise ErroFormato(f"{arquivo.name}: {erro}") from None
    if any(len(getattr(i, campo)) != len(i) for campo in Impactos.__dataclass_fields__):
        raise ErroFormato(f"{arquivo.name}: colunas de tamanhos diferentes")
    return i
