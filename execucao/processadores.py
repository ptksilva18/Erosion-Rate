"""QUANTOS NÚCLEOS esta máquina tem, para dizer com quantos processos o solver roda quando o usuário não escolheu.

Contam os núcleos FÍSICOS: dois processos no mesmo núcleo dividem a memória e a conta dele, e o solver quase não ganha. Só os que o
programa pode usar: a afinidade do processo e, num contêiner do Linux, a cota de processador dele. Sem como saber, valem os
processadores que o Python conta.
"""
from __future__ import annotations

import math
import os
import struct
import sys
from pathlib import Path

CPUS = Path("/sys/devices/system/cpu")
COTA = Path("/sys/fs/cgroup/cpu.max")
_NUCLEO = 0                                  # RelationProcessorCore


def nucleos() -> int:
    """Os núcleos físicos à disposição, pelo menos um."""
    try:
        achados = _no_windows() if sys.platform == "win32" else _no_linux()
    except (OSError, ValueError, AttributeError):
        achados = 0
    return max(1, achados or os.cpu_count() or 1)


def _no_linux() -> int:
    vistos = set()
    for cpu in os.sched_getaffinity(0):
        lugar = CPUS / f"cpu{cpu}" / "topology"
        vistos.add(tuple((lugar / nome).read_text("ascii").strip() for nome in ("physical_package_id", "core_id")))
    try:
        cota, periodo = COTA.read_text("ascii").split()
    except (OSError, ValueError):
        return len(vistos)
    return len(vistos) if cota == "max" else min(len(vistos), max(1, math.ceil(int(cota) / int(periodo))))


def _no_windows() -> int:
    """Pelos registros de GetLogicalProcessorInformationEx, um por núcleo: cada um começa pelo tipo e pelo tamanho dele."""
    import ctypes

    funcao = ctypes.windll.kernel32.GetLogicalProcessorInformationEx
    tamanho = ctypes.c_ulong(0)
    funcao(_NUCLEO, None, ctypes.byref(tamanho))
    corpo = ctypes.create_string_buffer(tamanho.value)
    if not funcao(_NUCLEO, corpo, ctypes.byref(tamanho)):
        raise ctypes.WinError()
    n = lugar = 0
    while lugar < tamanho.value:
        tipo, quanto = struct.unpack_from("<LL", corpo, lugar)
        n += tipo == _NUCLEO
        lugar += quanto
    return n
