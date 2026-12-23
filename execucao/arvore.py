"""UM PROCESSO COM OS FILHOS DELE: rodar em paralelo abre um processo que abre outros, e encerrar só o primeiro deixaria os outros
calculando sozinhos na pasta do caso.

  Linux     o processo começa um grupo novo, e o sinal vai ao grupo inteiro. Quando o programa cai, o sistema manda o processo acabar
            (prctl, PR_SET_PDEATHSIG), e ele encerra os filhos: senão, o solver continuaria sozinho até a última iteração, na pasta em
            que a corrida seguinte vai escrever.
  Windows   ele e os que ele abrir ficam num «job object» que encerra todos quando se fecha: também quando o programa cai. A ordem volta
            antes de eles acabarem, e por isso se espera até não haver nenhum: um que ainda acaba tem os arquivos do caso abertos.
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
_LIMITES, _MATAR_AO_FECHAR = 9, 0x2000        # JobObjectExtendedLimitInformation, JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
_CONTAS = 1                                   # JobObjectBasicAccountingInformation


class Arvore:
    """Use como gerenciador de contexto: na saída não sobra processo nenhum, também quando uma exceção passa por ela."""

    def __init__(self, comando: list[str], pasta: Path, ambiente: dict[str, str], saida: IO[bytes]) -> None:
        """OSError quando o executável não abre."""
        windows = sys.platform == "win32"
        if sys.platform == "linux":
            executavel = shutil.which(comando[0])
            if executavel is None:                       # quem diria isto é o processo, tarde
                raise FileNotFoundError(errno.ENOENT, os.strerror(errno.ENOENT), comando[0])
            comando = [sys.executable, "-I", "-S", "-c", _JUNTO, str(os.getpid()), executavel, *comando[1:]]
        self._grupo = _Grupo() if windows else None
        try:
            self.processo = subprocess.Popen(
                comando, cwd=pasta, env=ambiente, stdin=subprocess.DEVNULL, stdout=saida, stderr=subprocess.STDOUT,
                start_new_session=not windows, creationflags=subprocess.CREATE_NO_WINDOW if windows else 0)
        except OSError:
            if self._grupo is not None:
                self._grupo.fechar()
            raise
        if self._grupo is not None:
            self._grupo.por(self.processo)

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
            self._grupo.fechar()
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


class _Grupo:
    """O «job object» do Windows."""

    def __init__(self) -> None:
        import ctypes
        from ctypes import wintypes

        class Basicos(ctypes.Structure):
            _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
                        ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                        ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                        ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD), ("SchedulingClass", wintypes.DWORD)]

        class Estendidos(ctypes.Structure):
            _fields_ = [("BasicLimitInformation", Basicos), ("IoInfo", ctypes.c_uint64 * 6),
                        ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
                        ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t)]

        class Contas(ctypes.Structure):
            _fields_ = [("Tempos", ctypes.c_int64 * 4), ("TotalPageFaultCount", wintypes.DWORD), ("TotalProcesses", wintypes.DWORD),
                        ("ActiveProcesses", wintypes.DWORD), ("TotalTerminatedProcesses", wintypes.DWORD)]

        nucleo = self._nucleo = ctypes.WinDLL("kernel32", use_last_error=True)
        nucleo.CreateJobObjectW.restype = wintypes.HANDLE
        nucleo.CreateJobObjectW.argtypes = (ctypes.c_void_p, wintypes.LPCWSTR)
        nucleo.SetInformationJobObject.argtypes = (wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD)
        nucleo.AssignProcessToJobObject.argtypes = (wintypes.HANDLE, wintypes.HANDLE)
        nucleo.TerminateJobObject.argtypes = (wintypes.HANDLE, wintypes.UINT)
        nucleo.QueryInformationJobObject.argtypes = (wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD, ctypes.c_void_p)
        nucleo.CloseHandle.argtypes = (wintypes.HANDLE,)
        self._contas = Contas()
        self._handle = nucleo.CreateJobObjectW(None, None)
        limites = Estendidos()
        limites.BasicLimitInformation.LimitFlags = _MATAR_AO_FECHAR
        if not self._handle or not nucleo.SetInformationJobObject(self._handle, _LIMITES, ctypes.byref(limites),
                                                                  ctypes.sizeof(limites)):
            raise ctypes.WinError(ctypes.get_last_error())

    def por(self, processo: subprocess.Popen) -> None:
        import ctypes

        if not self._nucleo.AssignProcessToJobObject(self._handle, int(processo._handle)) and processo.poll() is None:
            erro = ctypes.WinError(ctypes.get_last_error())
            processo.kill()
            raise erro

    def _de_pe(self) -> int:
        """Quantos ainda não acabaram: o sistema tira um da conta depois de fechar os arquivos dele."""
        import ctypes

        if not self._nucleo.QueryInformationJobObject(self._handle, _CONTAS, ctypes.byref(self._contas), ctypes.sizeof(self._contas), None):
            raise ctypes.WinError(ctypes.get_last_error())
        return self._contas.ActiveProcesses

    def fechar(self) -> None:
        if self._handle:
            self._nucleo.TerminateJobObject(self._handle, 1)
            limite = time.monotonic() + ESPERA
            try:
                while self._de_pe() and time.monotonic() < limite:
                    time.sleep(OLHADA)
            finally:
                self._nucleo.CloseHandle(self._handle)
                self._handle = None
