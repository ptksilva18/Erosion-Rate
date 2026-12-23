"""RODAR UM UTILITÁRIO do solver na pasta de um caso: a saída inteira vai ao log dele, o usuário pode parar no meio, e uma falha
volta com o motivo e as últimas linhas.

Tudo sem terminal: no Windows, sem abrir janela de console. Em paralelo quem abre os processos é o mpiexec do MS-MPI (Windows) ou o mpirun
da distribuição (Linux), e parar encerra todos (execucao/arvore.py).
"""
from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from threading import Event

from core.cfd import escrita_areia
from execucao.ambiente import Instalacao
from execucao.arvore import Arvore
from execucao.erros import ErroExecucao, Parado

PASSO = 0.1                        # de quanto em quanto tempo se olha se é para parar [s]
LINHAS_FINAIS = 12
FALTA_DLL = 0xC0000135             # o Windows não achou uma DLL do executável: quase sempre, a do MS-MPI
# o Linux só devolve a memória de um campo quando ele é um bloco à parte. O solver das partículas cria e desfaz vários campos por passo, e o
# registro dos choques ocupa pedacinhos do lugar deles: com o limite que o sistema move sozinho, cada passo pede memória nova
NA_MEMORIA = {escrita_areia.SOLVER: {"MALLOC_MMAP_THRESHOLD_": str(2 ** 20)}}
JUNTOS = ("-fileHandler", "collated")      # os campos de todos os processos num arquivo só, e não um por processo


def _final(log: Path) -> str:
    linhas = [linha.rstrip() for linha in log.read_text("utf-8", "replace").splitlines() if linha.strip()]
    return "\n".join(linhas[-LINHAS_FINAIS:])


@contextmanager
def aberto(instalacao: Instalacao, caso: Path, nome: str, *args: str, n: int = 1) -> Iterator[Arvore]:
    """O utilitário rodando, em `n` processos, com a saída em `log.<nome>`. ErroExecucao quando ele não abre."""
    with (caso / f"log.{nome}").open("wb") as saida:
        try:
            arvore = Arvore([*instalacao.paralelo(n), str(instalacao.executavel(nome)), *args, *(("-parallel",) if n > 1 else ())],
                            caso, {**instalacao.ambiente(caso, n), **NA_MEMORIA.get(nome, {})}, saida)
        except OSError as erro:
            raise ErroExecucao("erro.cfd.nao_abre", utilitario=nome, motivo=str(erro)) from erro
        with arvore:
            yield arvore


def exigir_sucesso(caso: Path, nome: str, codigo: int) -> None:
    """ErroExecucao com as últimas linhas do log quando o utilitário saiu com erro."""
    if codigo == FALTA_DLL:
        raise ErroExecucao("erro.cfd.falta_dll", utilitario=nome)
    if codigo != 0:
        log = caso / f"log.{nome}"
        raise ErroExecucao("erro.cfd.passo", utilitario=nome, codigo=hex(codigo) if codigo > 255 else str(codigo),
                           log=str(log), final=_final(log))


def rodar(instalacao: Instalacao, caso: Path, nome: str, *args: str, parar: Event, n: int = 1) -> str:
    """Roda o utilitário `nome` e devolve o que ele escreveu, que fica também em `log.<nome>`. ErroExecucao quando ele não abre
    ou sai com erro, e Parado quando `parar` é ligado."""
    if parar.is_set():
        raise Parado
    with aberto(instalacao, caso, nome, *args, n=n) as arvore:
        while (codigo := arvore.esperar(PASSO)) is None:
            if parar.is_set():
                raise Parado
    exigir_sucesso(caso, nome, codigo)
    return (caso / f"log.{nome}").read_text("utf-8", "replace")
