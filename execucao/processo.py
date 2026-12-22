"""RODAR UM UTILITÁRIO do solver na pasta de um caso: a saída inteira vai ao log dele, o usuário pode parar no meio, e uma falha
volta com o motivo e as últimas linhas.

O processo é um só, sem terminal: no Windows, sem abrir janela de console. Parar pede a ele que termine e, se ele não obedece
em ESPERA segundos, encerra à força.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from threading import Event

from execucao.ambiente import Instalacao
from execucao.erros import ErroExecucao, Parado

ESPERA = 5.0                       # [s]
PASSO = 0.1                        # de quanto em quanto tempo se olha se é para parar [s]
LINHAS_FINAIS = 12
FALTA_DLL = 0xC0000135             # o Windows não achou uma DLL do executável: quase sempre, a do MS-MPI


def _final(log: Path) -> str:
    linhas = [linha.rstrip() for linha in log.read_text("utf-8", "replace").splitlines() if linha.strip()]
    return "\n".join(linhas[-LINHAS_FINAIS:])


def rodar(instalacao: Instalacao, caso: Path, nome: str, *args: str, parar: Event) -> str:
    """Roda o utilitário `nome` e devolve o que ele escreveu, que fica também em `log.<nome>`. ErroExecucao quando ele não abre
    ou sai com erro, e Parado quando `parar` é ligado."""
    if parar.is_set():
        raise Parado
    log = caso / f"log.{nome}"
    sem_janela = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
    with log.open("wb") as saida:
        try:
            processo = subprocess.Popen([str(instalacao.executavel(nome)), *args], cwd=caso, env=instalacao.ambiente(caso),
                                        stdin=subprocess.DEVNULL, stdout=saida, stderr=subprocess.STDOUT,
                                        creationflags=sem_janela)
        except OSError as erro:
            raise ErroExecucao("erro.cfd.nao_abre", utilitario=nome, motivo=str(erro)) from erro
        while True:
            try:
                codigo = processo.wait(PASSO)
                break
            except subprocess.TimeoutExpired:
                if parar.is_set():
                    _encerrar(processo)
                    raise Parado from None
    codigo &= 0xFFFFFFFF
    if codigo == FALTA_DLL:
        raise ErroExecucao("erro.cfd.falta_dll", utilitario=nome)
    if codigo != 0:
        raise ErroExecucao("erro.cfd.passo", utilitario=nome, codigo=hex(codigo) if codigo > 255 else str(codigo),
                           log=str(log), final=_final(log))
    return log.read_text("utf-8", "replace")


def _encerrar(processo: subprocess.Popen) -> None:
    processo.terminate()
    try:
        processo.wait(ESPERA)
    except subprocess.TimeoutExpired:
        processo.kill()
        processo.wait()
