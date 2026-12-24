"""UM PROCESSO COM OS FILHOS DELE: rodar em paralelo abre um processo que abre outros, e encerrar só o primeiro deixaria os outros
calculando sozinhos na pasta do caso.

  Linux     o processo começa um grupo novo, e o sinal vai ao grupo inteiro. Quando o programa cai, o sistema manda o processo acabar
            (prctl, PR_SET_PDEATHSIG), e ele encerra os filhos: senão, o solver continuaria sozinho até a última iteração, na pasta em
            que a corrida seguinte vai escrever.
  Windows   ele e os que ele abrir ficam num grupo do sistema que encerra todos quando se fecha: também quando o programa cai
            (execucao/grupo_windows.py).
"""
from __future__ import annotations

import errno
import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import IO

ESPERA = 5.0                       # quanto se espera um processo obedecer antes de encerrá-lo à força [s], e
OLHADA = 0.02                      # de quanto em quanto tempo se olha se ele obedeceu
# no Linux o processo pede o sinal, confere que o programa ainda vive e vira o utilitário, com o mesmo número de processo
_JUNTO = ("import ctypes, os, signal, sys\n"
          "ctypes.CDLL(None).prctl(1, signal.SIGTERM)\n"
          "os.getppid() == int(sys.argv[1]) and os.execv(sys.argv[2], sys.argv[2:])")


class Arvore:
    """Use como gerenciador de contexto: na saída não sobra processo nenhum, também quando uma exceção passa por ela."""

    def __init__(self, comando: list[str], pasta: Path, ambiente: dict[str, str], saida: IO[bytes]) -> None:
        """OSError quando o executável não abre."""
        self._grupo, sinais = None, 0
        if sys.platform == "linux":
            executavel = shutil.which(comando[0])
            if executavel is None:                       # quem diria isto é o processo, tarde
                raise FileNotFoundError(errno.ENOENT, os.strerror(errno.ENOENT), comando[0])
            comando = [sys.executable, "-I", "-S", "-c", _JUNTO, str(os.getpid()), executavel, *comando[1:]]
        elif sys.platform == "win32":
            from execucao.grupo_windows import SUSPENSO, Grupo

            self._grupo, sinais = Grupo(), subprocess.CREATE_NO_WINDOW | SUSPENSO
        try:
            self.processo = subprocess.Popen(
                comando, cwd=pasta, env=ambiente, stdin=subprocess.DEVNULL, stdout=saida, stderr=subprocess.STDOUT,
                start_new_session=self._grupo is None, creationflags=sinais)
            if self._grupo is not None:
                self._grupo.por(self.processo)
        except OSError:
            if self._grupo is not None:
                self._grupo.fechar(ESPERA)
            raise

    def __enter__(self) -> Arvore:
        return self

    def __exit__(self, *_erro: object) -> None:
        self.encerrar()

    def esperar(self, segundos: float) -> int | None:
        """O código de saída, sem sinal; None quando ele ainda roda depois de `segundos`."""
        try:
            return self.processo.wait(segundos) & 0xFFFFFFFF
        except subprocess.TimeoutExpired:
            return None

    def encerrar(self) -> None:
        if self._grupo is not None:
            self._grupo.fechar(ESPERA)
            self.processo.wait()
            return
        for sinal in (signal.SIGTERM, signal.SIGKILL):
            try:
                os.killpg(self.processo.pid, sinal)
            except (ProcessLookupError, PermissionError):       # o grupo já não existe
                break
            limite = time.monotonic() + ESPERA
            while (de_pe := self.esperar(OLHADA) is None or self._ha_grupo()) and time.monotonic() < limite:
                time.sleep(OLHADA)
            if not de_pe:
                break
        self.processo.wait()

    def _ha_grupo(self) -> bool:
        """Se ainda há um do grupo: o primeiro pode acabar antes dos que ele abriu."""
        try:
            os.killpg(self.processo.pid, 0)
        except (ProcessLookupError, PermissionError):
            return False
        return True
