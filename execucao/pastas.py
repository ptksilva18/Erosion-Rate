"""AS PASTAS DOS CASOS: onde elas ficam, de quem são e como uma malha nova toma o lugar da anterior.

ONDE. Ao lado do arquivo do projeto, em `<projeto>_cfd` (a decisão D8 do plano), ou debaixo de uma pasta que o usuário escolhe
para as simulações, em `<projeto>_cfd` também. Uma análise tem a pasta dela, com o nome e o começo do identificador. O projeto
guarda o caminho: relativo a ele quando a pasta está debaixo da dele (o conjunto muda de lugar junto), senão o inteiro.

DE QUEM. O programa só escreve numa pasta nova, vazia ou dele: a que tem o registro que ele grava (core/cfd/caso_disco.py).

A TROCA. A malha nova se faz numa pasta ao lado, com o final NOVA; só depois de pronta e conferida ela toma o lugar da
anterior. Parar no meio, ou uma falha, deixa a anterior como estava. A anterior só se apaga quando tudo o que há nela é do
programa; com um arquivo de outra origem lá dentro, ela fica ao lado, com outro nome.
"""
from __future__ import annotations

import os
import re
import shutil
import unicodedata
from pathlib import Path, PurePosixPath

from core.cfd import caso_disco
from core.cfd.caso_disco import ErroRegistro
from execucao.erros import ErroExecucao

SUFIXO = "_cfd"
NOVA = ".new"
ANTERIOR = ".old"
MAXIMO_NOME = 40
DO_PROGRAMA = re.compile(r"caso\.json|log\.[A-Za-z]+|system/(controlDict|fvSchemes|fvSolution|referenceBlocks)"
                         r"|constant/polyMesh/(points|faces|owner|neighbour|boundary|sets/\w+)")


# ---- onde -----------------------------------------------------------------------------------------------------------
def dos_casos(projeto: Path, escolhida: Path | None) -> Path:
    """A pasta em que ficam os casos do projeto."""
    return (projeto.parent if escolhida is None else escolhida) / (projeto.stem + SUFIXO)


def _so_ascii(nome: str) -> str:
    """O nome da análise como nome de pasta: letras sem acento, algarismos, «-» e «_»."""
    sem = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^A-Za-z0-9-]+", "_", sem).strip("_")[:MAXIMO_NOME].rstrip("_")


def da_analise(casos: Path, nome: str, ident: str, gravada: Path | None) -> Path:
    """A pasta do caso: a que a análise já tem, se está em `casos`; senão, uma com o nome da análise."""
    if gravada is not None and gravada.parent == casos:
        return gravada
    return casos / "_".join(parte for parte in (_so_ascii(nome), _so_ascii(ident)[:8]) if parte)


def para_gravar(pasta: Path, projeto: Path) -> str:
    """O caminho como o arquivo do projeto o guarda (o docstring do módulo)."""
    try:
        return pasta.relative_to(projeto.parent).as_posix()
    except ValueError:
        return str(pasta)


def de_gravada(texto: str, projeto: Path | None) -> Path | None:
    """O caminho de volta; None quando não há um, ou quando ele é relativo e o projeto não tem arquivo."""
    if not texto:
        return None
    if Path(texto).is_absolute():
        return Path(texto)
    return None if projeto is None else projeto.parent.joinpath(*PurePosixPath(texto).parts)


# ---- de quem ----------------------------------------------------------------------------------------------------------
def do_programa(pasta: Path) -> bool:
    """Se foi o programa que fez a pasta: ela tem o registro dele."""
    try:
        caso_disco.ler_registro(pasta)
    except (OSError, ErroRegistro):
        return False
    return True


def _livre(pasta: Path) -> bool:
    if not os.path.lexists(pasta):
        return True
    return pasta.is_dir() and not pasta.is_symlink() and (do_programa(pasta) or not any(pasta.iterdir()))


def exigir_livre(pasta: Path) -> None:
    if not _livre(pasta):
        raise ErroExecucao("erro.cfd.pasta_alheia", pasta=str(pasta))


# ---- a troca ------------------------------------------------------------------------------------------------------------
def ao_lado(pasta: Path, final: str) -> Path:
    return pasta.with_name(pasta.name + final)


def abrir_nova(destino: Path) -> Path:
    """A pasta em que a malha nova se faz, vazia e já com o registro do programa. A que sobrou de uma geração interrompida
    (o computador desligou) sai antes."""
    exigir_livre(destino)
    nova = ao_lado(destino, NOVA)
    exigir_livre(nova)
    if nova.exists() and not _apagar(nova):
        nova.rename(_nome_livre(destino))
    nova.mkdir(parents=True)
    caso_disco.escrever_registro(nova, None)
    return nova


def trocar(destino: Path) -> Path | None:
    """A nova, pronta, toma o lugar de `destino`. Devolve onde a anterior ficou guardada, quando não se podia apagá-la."""
    nova, anterior = ao_lado(destino, NOVA), None
    if destino.exists():
        exigir_livre(destino)
        anterior = _nome_livre(destino)
        destino.rename(anterior)
    try:
        nova.rename(destino)
    except OSError:
        if anterior is not None:
            anterior.rename(destino)
        raise
    return anterior if anterior is not None and not _apagar(anterior) else None


def descartar(destino: Path) -> None:
    """A geração parou: a pasta nova sai."""
    nova = ao_lado(destino, NOVA)
    if nova.is_dir() and do_programa(nova):
        _apagar(nova)


def deixar_so_os_logs(destino: Path) -> None:
    """A geração falhou: da pasta nova sai a malha, que ocupa espaço, e ficam os dicionários e os logs."""
    nova = ao_lado(destino, NOVA)
    if nova.is_dir() and do_programa(nova):
        shutil.rmtree(nova / "constant", ignore_errors=True)


def _nome_livre(destino: Path) -> Path:
    i = 1
    while os.path.lexists(guardada := ao_lado(destino, f"{ANTERIOR}{i}")):
        i += 1
    return guardada


def _apagar(pasta: Path) -> bool:
    """Apaga a pasta, se todo arquivo dela é dos que o programa e o solver gravam. False: ela tem um de outra origem, ou um
    aberto noutro programa, e ficou."""
    arquivos = (p.relative_to(pasta).as_posix() for p in pasta.rglob("*") if p.is_symlink() or not p.is_dir())
    if any(DO_PROGRAMA.fullmatch(nome) is None for nome in arquivos):
        return False
    try:
        shutil.rmtree(pasta)
    except OSError:
        return False
    return True
