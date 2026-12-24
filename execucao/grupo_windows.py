"""O GRUPO DE PROCESSOS DO WINDOWS («job object»): quem abre dentro dele fica nele com todos os que abrir, e fechá-lo encerra todos,
também quando quem o fecha é o sistema, porque o programa caiu.

  Entrar    o processo abre suspenso e só anda depois de estar no grupo: um filho que ele abrisse antes ficaria de fora, e ninguém o
            encerraria. Basta para isso que outra linha de execução do programa o ocupe por alguns milissegundos nesse lugar.
  Acabar    a ordem de encerrar volta antes de os processos acabarem, e o sistema tira-os da conta do grupo antes de lhes fechar os
            arquivos. O que diz que um acabou é ele próprio, e por isso cada um se abre antes da ordem e se espera por ele.
"""
from __future__ import annotations

import ctypes
import subprocess
import time
from collections.abc import Iterator
from ctypes import wintypes

SUSPENSO = 0x4                                    # CREATE_SUSPENDED: o sinal com que o processo abre
_CONTAS, _QUAIS, _LIMITES = 1, 3, 9               # JobObject-BasicAccountingInformation, -BasicProcessIdList, -ExtendedLimitInformation
_MATAR_AO_FECHAR = 0x2000                         # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
_ESPERAR_E_PERGUNTAR = 0x00100000 | 0x1000        # SYNCHRONIZE | PROCESS_QUERY_LIMITED_INFORMATION
_HA_MAIS = 234                                    # ERROR_MORE_DATA: a lista não coube
_CABEM = 16                                       # quantos processos, pelo menos, cabem na lista da primeira vez que se pede
_PAUSA = 0.01                                     # entre uma ordem de encerrar e a seguinte [s]


class _Basicos(ctypes.Structure):
    _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64), ("LimitFlags", wintypes.DWORD),
                ("MinimumWorkingSetSize", ctypes.c_size_t), ("MaximumWorkingSetSize", ctypes.c_size_t),
                ("ActiveProcessLimit", wintypes.DWORD), ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD),
                ("SchedulingClass", wintypes.DWORD)]


class _Estendidos(ctypes.Structure):
    _fields_ = [("BasicLimitInformation", _Basicos), ("IoInfo", ctypes.c_uint64 * 6), ("ProcessMemoryLimit", ctypes.c_size_t),
                ("JobMemoryLimit", ctypes.c_size_t), ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t)]


class _Contas(ctypes.Structure):
    _fields_ = [("Tempos", ctypes.c_int64 * 4), ("TotalPageFaultCount", wintypes.DWORD), ("TotalProcesses", wintypes.DWORD),
                ("ActiveProcesses", wintypes.DWORD), ("TotalTerminatedProcesses", wintypes.DWORD)]


def _nucleo() -> ctypes.WinDLL:
    H, D, B, P = wintypes.HANDLE, wintypes.DWORD, wintypes.BOOL, ctypes.c_void_p
    nucleo = ctypes.WinDLL("kernel32", use_last_error=True)
    for nome, devolve, recebe in (
            ("CreateJobObjectW", H, (P, wintypes.LPCWSTR)), ("SetInformationJobObject", B, (H, ctypes.c_int, P, D)),
            ("QueryInformationJobObject", B, (H, ctypes.c_int, P, D, P)), ("AssignProcessToJobObject", B, (H, H)),
            ("IsProcessInJob", B, (H, H, P)), ("TerminateJobObject", B, (H, wintypes.UINT)), ("OpenProcess", H, (D, B, D)),
            ("WaitForSingleObject", D, (H, D)), ("CloseHandle", B, (H,))):
        funcao = getattr(nucleo, nome)
        funcao.restype, funcao.argtypes = devolve, recebe
    return nucleo


def _retomar(processo: subprocess.Popen) -> None:
    """Deixa andar um processo suspenso. OSError quando o sistema recusa.

    O Python fecha a linha de execução que recebeu ao abri-lo, e a API pública só retoma por ela: seria preciso procurá-la entre as de todo o
    sistema, milhares, uma chamada de cada vez, e com o programa ocupado isso levava minutos. NtResumeProcess retoma o processo inteiro
    numa chamada só."""
    sistema = ctypes.WinDLL("ntdll")
    sistema.NtResumeProcess.restype, sistema.NtResumeProcess.argtypes = ctypes.c_long, (wintypes.HANDLE,)
    sistema.RtlNtStatusToDosError.restype, sistema.RtlNtStatusToDosError.argtypes = wintypes.ULONG, (ctypes.c_long,)
    estado = sistema.NtResumeProcess(int(processo._handle))
    if estado < 0:
        raise ctypes.WinError(sistema.RtlNtStatusToDosError(estado))


class Grupo:
    def __init__(self) -> None:
        """OSError quando o sistema não o dá."""
        self._nucleo = _nucleo()
        self._grupo = self._nucleo.CreateJobObjectW(None, None)
        limites = _Estendidos()
        limites.BasicLimitInformation.LimitFlags = _MATAR_AO_FECHAR
        if not self._grupo or not self._nucleo.SetInformationJobObject(self._grupo, _LIMITES, ctypes.byref(limites),
                                                                       ctypes.sizeof(limites)):
            raise self._erro()

    @staticmethod
    def _erro() -> OSError:
        return ctypes.WinError(ctypes.get_last_error())

    def por(self, processo: subprocess.Popen) -> None:
        """Põe no grupo um processo que abriu suspenso, e só então o deixa andar. OSError, com ele já encerrado, se o sistema recusa."""
        try:
            if not self._nucleo.AssignProcessToJobObject(self._grupo, int(processo._handle)):
                raise self._erro()
            _retomar(processo)
        except OSError:
            processo.kill()
            processo.wait()
            raise

    def fechar(self, espera: float) -> None:
        """Encerra todos e volta quando acabaram, ou depois de `espera` [s]."""
        if not self._grupo:
            return
        limite = time.monotonic() + espera
        try:
            while True:                           # de novo enquanto houver: um deles podia estar abrindo outro na hora da ordem
                abertos = list(self._abertos())
                self._nucleo.TerminateJobObject(self._grupo, 1)
                for processo in abertos:
                    self._nucleo.WaitForSingleObject(processo, max(0, round(1000 * (limite - time.monotonic()))))
                    self._nucleo.CloseHandle(processo)
                if not self._quantos() or time.monotonic() >= limite:
                    break
                time.sleep(_PAUSA)
        finally:
            self._nucleo.CloseHandle(self._grupo)
            self._grupo = None

    def _abertos(self) -> Iterator[int]:
        """Os do grupo, cada um aberto para se esperar por ele. Quem recebe fecha-os."""
        for pid in self._quais():
            processo = self._nucleo.OpenProcess(_ESPERAR_E_PERGUNTAR, False, pid)
            if not processo:                      # já acabou
                continue
            dele = wintypes.BOOL()
            if self._nucleo.IsProcessInJob(processo, self._grupo, ctypes.byref(dele)) and dele:
                yield processo
            else:                                 # acabou, e o número é agora de outro, que nada tem com o programa
                self._nucleo.CloseHandle(processo)

    def _quais(self) -> list[int]:
        """Os números deles."""
        quantos = max(_CABEM, 2 * self._quantos())
        while True:
            class Quais(ctypes.Structure):
                _fields_ = [("NumberOfAssignedProcesses", wintypes.DWORD), ("NumberOfProcessIdsInList", wintypes.DWORD),
                            ("ProcessIdList", ctypes.c_size_t * quantos)]

            quais = Quais()
            if self._nucleo.QueryInformationJobObject(self._grupo, _QUAIS, ctypes.byref(quais), ctypes.sizeof(quais), None):
                return list(quais.ProcessIdList[:quais.NumberOfProcessIdsInList])
            if ctypes.get_last_error() != _HA_MAIS:
                raise self._erro()
            quantos *= 2

    def _quantos(self) -> int:
        contas = _Contas()
        if not self._nucleo.QueryInformationJobObject(self._grupo, _CONTAS, ctypes.byref(contas), ctypes.sizeof(contas), None):
            raise self._erro()
        return contas.ActiveProcesses
