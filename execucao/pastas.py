"""AS PASTAS DOS CASOS: onde elas ficam, de quem são e como uma malha nova toma o lugar da anterior.

ONDE. Ao lado do arquivo do projeto, em `<projeto>_cfd` (a decisão D8 do plano), ou debaixo de uma pasta que o usuário escolhe
para as simulações, em `<projeto>_cfd` também. Uma análise tem a pasta dela, com o nome e o começo do identificador. O projeto
guarda o caminho: relativo a ele quando a pasta está debaixo da dele (o conjunto muda de lugar junto), senão o inteiro.

DE QUEM. O programa só escreve numa pasta nova, vazia ou dele: a que tem o registro que ele grava (core/cfd/caso_disco.py).

A TROCA. A malha nova se faz numa pasta ao lado, com o final NOVA; só depois de pronta e conferida ela toma o lugar da
anterior. Parar no meio, ou uma falha, deixa a anterior como estava. A anterior só se apaga quando tudo o que há nela é do
programa; com um arquivo de outra origem lá dentro, ela fica ao lado, com outro nome.

APAGAR E TROCAR insistem, no Windows, com um arquivo que outro tem aberto (core/disco.py).
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import unicodedata
from collections.abc import Iterable
from contextlib import suppress
from functools import partial
from pathlib import Path, PurePosixPath

from core import disco
from core.cfd import caso_disco, contorno, erosao_disco, monitores, recuo_disco, tempo_disco
from core.cfd.caso_disco import ErroRegistro
from execucao.erros import ErroExecucao

SUFIXO = "_cfd"
NOVA = ".new"
ANTERIOR = ".old"
COPIA = ".test"
MAXIMO_NOME = 40
CONTADOR = "uniform"            # numa iteração, a pasta dos números do solver que não são campos, com o contador dos passos dele
CAMPOS = "|".join((*contorno.CLASSES, contorno.DENSIDADE, "phi", "Phi", monitores.Y_MAIS, monitores.TENSAO_PAREDE, monitores.MODULO_TENSAO))
# o que mora numa pasta de iteração, a do caso e a dos processos dele, e a malha
INSTANTE = r"[0-9]+(\.[0-9]+)?(e[+-]?[0-9]+)?"            # o nome da pasta de uma iteração, ou o de um instante numa conta no tempo
# «_0»: o campo do passo anterior, que a conta no tempo guarda; «expressions»: o que o solver guarda das condições com expressões, num fluido que se comprime
DA_ITERACAO = rf"{INSTANTE}/(({CAMPOS})(_0)*|{CONTADOR}/.+|expressions/exprResultGlobals)"
DA_MALHA = r"constant/polyMesh/(points|faces|owner|neighbour|boundary|sets/\w+|\w+ProcAddressing)"
DOS_PROCESSOS = rf"processors?[0-9]+(_[0-9]+-[0-9]+)?/({DA_ITERACAO}|{DA_MALHA})"
DA_EROSAO = (rf"{erosao_disco.PASTA}/(erosao\.json(\.new)?|choques[0-9]+\.npz|{re.escape(erosao_disco.MAPA)}"
             rf"|{re.escape(erosao_disco.TRAJETORIAS)}(\.new)?)|{erosao_disco.PASTA_DA_CONTA}/.+")      # a segunda pasta sai no fim da conta
DO_SOLVER = (
    rf"log\.[A-Za-z]+|system/(controlDict|fvSchemes|fvSolution|referenceBlocks|decomposeParDict)|{DA_MALHA}"
    r"|constant/(transportProperties|thermophysicalProperties|turbulenceProperties|decomposicao)|"
    rf"{monitores.PASTA}/({'|'.join((*monitores.LIDOS, monitores.P_SAIDA, monitores.Y_MAIS, monitores.TENSAO_PAREDE))})/{INSTANTE}/\w+\.dat"
    rf"|{monitores.CONVERGIU}|{monitores.PARAR}|{DA_ITERACAO}|{DOS_PROCESSOS}")
DO_RECUO = rf"{recuo_disco.PASTA}/({re.escape(recuo_disco.REGISTRO)}|etapa[0-9]+\.npz)(\.new)?"
DO_PROGRAMA = re.compile(rf"caso\.json(\.new)?|{DO_SOLVER}|{DA_EROSAO}|{DO_RECUO}"
                         rf"|{tempo_disco.PASTA}/({re.escape(tempo_disco.REGISTRO)}(\.new)?|{DO_SOLVER})")


# ---- onde -----------------------------------------------------------------------------------------------------------
def dos_casos(projeto: Path, escolhida: Path | None) -> Path:
    """A pasta em que ficam os casos do projeto."""
    return (projeto.parent if escolhida is None else escolhida) / (projeto.stem + SUFIXO)


def so_ascii(nome: str) -> str:
    """O nome da análise como nome de pasta: letras sem acento, algarismos, «-» e «_»."""
    sem = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^A-Za-z0-9-]+", "_", sem).strip("_")[:MAXIMO_NOME].rstrip("_")


def _final(ident: str) -> str:
    """O fim do nome da pasta, que diz de quem ela é: o começo do identificador que o programa deu (core/analises.novo_id). Um que outro escreveu pode
    começar como o de outra análise do projeto, ou ter o que não cabe num nome de pasta: dele, o começo do resumo."""
    if re.fullmatch(r"[0-9a-f]{16}|[0-9a-z-]{0,8}", ident):
        return ident[:8]
    return hashlib.sha256(ident.encode("utf-8")).hexdigest()[:8]


def da_analise(casos: Path, nome: str, ident: str, gravada: Path | None) -> Path:
    """A pasta do caso: a que a análise já tem, se está em `casos`; senão, uma com o nome da análise.

    Uma pasta do programa com o identificador dela no fim do nome também é a que ela já tem. O projeto só passa a dizê-lo quando o
    usuário o salva: se o programa caiu antes, e o nome da análise ou a língua mudou depois, só o identificador a encontra."""
    if gravada is not None and gravada.parent == casos:
        return gravada
    final = _final(ident)
    if final and casos.is_dir():
        for pasta in sorted(casos.iterdir()):
            if (pasta.name == final or pasta.name.endswith("_" + final)) and pasta.is_dir() and do_programa(pasta):
                return pasta
    return casos / "_".join(parte for parte in (so_ascii(nome), final) if parte)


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
def exigir_espaco(pasta: Path, precisa: float) -> None:
    """ErroExecucao quando o disco da pasta não tem `precisa` bytes livres."""
    livre = shutil.disk_usage(pasta).free
    if livre < precisa:
        raise ErroExecucao("erro.cfd.sem_espaco", pasta=str(pasta), precisa=precisa / 1.0e9, livre=livre / 1.0e9)


def ao_lado(pasta: Path, final: str) -> Path:
    return pasta.with_name(pasta.name + final)


def abrir_nova(destino: Path) -> Path:
    """A pasta em que a malha nova se faz, vazia e já com o registro do programa. A que sobrou de uma geração interrompida
    (o computador desligou) sai antes."""
    exigir_livre(destino)
    nova = ao_lado(destino, NOVA)
    exigir_livre(nova)
    if nova.exists() and not _apagar(nova):
        _renomear(nova, _nome_livre(destino))
    nova.mkdir(parents=True)
    caso_disco.escrever_registro(nova, None)
    return nova


def trocar(destino: Path) -> Path | None:
    """A nova, pronta, toma o lugar de `destino`. Devolve onde a anterior ficou guardada, quando não se podia apagá-la."""
    nova, anterior = ao_lado(destino, NOVA), None
    if destino.exists():
        exigir_livre(destino)
        anterior = _nome_livre(destino)
        _renomear(destino, anterior)
    try:
        _renomear(nova, destino)
    except OSError:
        if anterior is not None:
            _renomear(anterior, destino)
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
        with suppress(OSError):
            _tirar([nova / "constant"])


def abrir_copia(caso: Path) -> Path:
    """Uma pasta ao lado com uma cópia da malha de `caso`, para uma medida que não mexe nele (execucao/medir_processos.py)."""
    copia = ao_lado(caso, COPIA)
    exigir_livre(copia)
    if copia.exists() and not _apagar(copia):
        _renomear(copia, _nome_livre(caso))
    copia.mkdir()
    caso_disco.escrever_registro(copia, None)
    for arquivo in caso_disco.ARQUIVOS_DA_MALHA:
        (copia / arquivo).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(caso / arquivo, copia / arquivo)
    return copia


def apagar_copia(caso: Path) -> None:
    apagar_do_programa(ao_lado(caso, COPIA))


def apagar_do_programa(pasta: Path) -> None:
    """A pasta sai quando é do programa, com tudo o que há nela."""
    if pasta.is_dir() and do_programa(pasta):
        _apagar(pasta)


# ---- o escoamento -------------------------------------------------------------------------------------------------------
# As que apagam dão OSError quando alguma coisa ficou, depois de tirar todo o resto: uma corrida não pode partir com sobras de outra.
def iteracoes(pasta: Path) -> list[int]:
    """As iterações gravadas em `pasta` (a do caso ou uma dos processos dele), em ordem, sem a de partida."""
    return sorted(int(p.name) for p in pasta.iterdir() if p.name.isdigit() and p.name != "0" and p.is_dir())


def dos_processos(pasta: Path) -> list[Path]:
    return [p for p in pasta.glob("processor*") if p.is_dir()]


def apagar_iteracoes(pasta: Path, quais: Iterable[int], espera: float | None = None) -> None:
    """As pastas dessas iterações saem, a do caso e as dos processos."""
    nomes = [str(n) for n in quais]
    _tirar([onde / nome for onde in (pasta, *dos_processos(pasta)) for nome in nomes], espera)


def apagar_processos(pasta: Path) -> None:
    _tirar(dos_processos(pasta))


def apagar_escoamento(pasta: Path) -> None:
    """Tudo o que uma corrida gravou sai, e o que saiu dela; ficam a malha, os dicionários e os logs."""
    _tirar([*dos_processos(pasta), *(pasta / str(i) for i in (0, *iteracoes(pasta))), pasta / monitores.PASTA, *_da_erosao(pasta),
            pasta / tempo_disco.PASTA])


def apagar_escoamento_no_tempo(pasta: Path) -> None:
    """O escoamento no tempo do caso sai, com a pasta dele (core/cfd/tempo_disco.py)."""
    _tirar([pasta / tempo_disco.PASTA])


def _da_erosao(pasta: Path) -> list[Path]:
    return [pasta / erosao_disco.PASTA, pasta / erosao_disco.PASTA_DA_CONTA]


def apagar_erosao(pasta: Path) -> None:
    """A erosão sai: as partículas andaram noutro escoamento, ou com outras entradas."""
    _tirar(_da_erosao(pasta))


def apagar_conta_da_areia(pasta: Path) -> None:
    """A pasta em que os grãos correm sai (execucao/levar_graos.py)."""
    _tirar([pasta / erosao_disco.PASTA_DA_CONTA])


def apagar_contador(pasta: Path, iteracao: int) -> None:
    """O que o solver guarda ao lado dos campos de uma iteração para uma continuação: o contador dos passos (core/cfd/numerica.py)."""
    _tirar([pasta / str(iteracao) / CONTADOR])


def apagar_monitores(pasta: Path, desde: int) -> None:
    """Os das corridas que partiram de `desde` ou de mais longe saem: eles são do que não vale mais (core/cfd/monitores.py)."""
    _tirar([p for p in (pasta / monitores.PASTA).glob("*/*") if p.name.isdigit() and int(p.name) >= desde])


# ---- os gestos ---------------------------------------------------------------------------------------------------------------
def _renomear(de: Path, para: Path) -> None:
    disco.insistir(partial(de.rename, para), disco.ESPERA)


def _tirar(quais: list[Path], espera: float | None = None) -> None:
    """Cada pasta sai, com tudo o que há nela; a que não existe já saiu. Uma que não se deixa apagar não segura as outras: no fim, o
    OSError da primeira. `espera`: o prazo de cada uma [s]; sem ele, o de quem grava."""
    falhas = []
    for pasta in quais:
        if not pasta.exists():
            continue
        try:
            disco.insistir(partial(shutil.rmtree, pasta), disco.ESPERA if espera is None else espera)
        except OSError as erro:
            shutil.rmtree(pasta, ignore_errors=True)          # o que der, para o disco não ficar cheio de sobras
            falhas.append(erro)
    if falhas:
        raise falhas[0]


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
        disco.insistir(partial(shutil.rmtree, pasta), disco.ESPERA)
    except OSError:
        return False
    return True
