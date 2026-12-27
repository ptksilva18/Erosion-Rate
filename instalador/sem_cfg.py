"""O CONTROL FLOW GUARD fora dos executáveis do pacote (D-2026-12-27-5, BUGS.md §57).

O executável que o PyInstaller traz pronto pede ao Windows essa proteção, e ela vale para o processo inteiro: também para o driver da placa de vídeo, que
o Windows carrega nele. Com um driver da Intel de 2017, o programa fechava ao abrir, sem mensagem nenhuma (ntdll.dll, 0xc0000409, subcódigo 0xa). O
python.exe oficial não a pede, e a documentação do PyInstaller avisa que ela derruba programas por causa de certas bibliotecas.

O pedido é um bit do cabeçalho do executável. Tira-se o bit e refaz-se a soma de conferência do arquivo, o mesmo que faz `editbin /guard:no`:

    python -m instalador.sem_cfg <programa.exe> [<outro.exe> …]

O formato é o da Microsoft («PE Format»): o começo do cabeçalho está escrito em 0x3c; depois da assinatura (4 bytes) e do cabeçalho COFF (20) vem o
opcional, com a soma no byte 64 e as características no 70, tanto no de 32 bits como no de 64."""
from __future__ import annotations

import struct
import sys
from array import array
from pathlib import Path

GUARD_CF = 0x4000                          # IMAGE_DLLCHARACTERISTICS_GUARD_CF
ONDE_COMECA = 0x3C
ASSINATURA, COFF = b"PE\0\0", 20
SOMA, CARACTERISTICAS = 64, 70             # a partir do começo do cabeçalho opcional
FORMATOS = (0x10B, 0x20B)                  # PE32 e PE32+


def _opcional(dados: bytes) -> int:
    """Onde começa o cabeçalho opcional; ValueError se os dados não são de um executável do Windows."""
    if len(dados) < ONDE_COMECA + 4 or dados[:2] != b"MZ":
        raise ValueError("não é um executável do Windows")
    inicio, = struct.unpack_from("<I", dados, ONDE_COMECA)
    opcional = inicio + len(ASSINATURA) + COFF
    if dados[inicio:inicio + len(ASSINATURA)] != ASSINATURA or len(dados) < opcional + CARACTERISTICAS + 2:
        raise ValueError("não é um executável do Windows")
    if struct.unpack_from("<H", dados, opcional)[0] not in FORMATOS:
        raise ValueError("o cabeçalho do executável não é de um formato conhecido")
    return opcional


def ligado(dados: bytes) -> bool:
    return bool(struct.unpack_from("<H", dados, _opcional(dados) + CARACTERISTICAS)[0] & GUARD_CF)


def soma(dados: bytes) -> int:
    """A soma de conferência de um executável: a dos pares de bytes, com o que passa de 16 bits somado de volta, mais o tamanho do arquivo. O campo dela
    conta como zero."""
    onde = _opcional(dados) + SOMA
    limpo = bytearray(dados)
    limpo[onde:onde + 4] = bytes(4)
    if len(limpo) % 2:
        limpo.append(0)
    pares = array("H", bytes(limpo))
    if sys.byteorder == "big":
        pares.byteswap()
    total = sum(pares)
    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)
    return total + len(dados)


def sem(dados: bytes) -> bytes:
    """O mesmo executável, sem pedir a proteção."""
    opcional = _opcional(dados)
    novo = bytearray(dados)
    caracteristicas, = struct.unpack_from("<H", novo, opcional + CARACTERISTICAS)
    struct.pack_into("<H", novo, opcional + CARACTERISTICAS, caracteristicas & ~GUARD_CF)
    struct.pack_into("<I", novo, opcional + SOMA, soma(bytes(novo)))
    return bytes(novo)


def tirar(arquivo: Path) -> None:
    arquivo.write_bytes(sem(arquivo.read_bytes()))
    if ligado(arquivo.read_bytes()):
        raise SystemExit(f"PACOTE: {arquivo.name} continua a pedir o Control Flow Guard")
    print(f"  {arquivo.name}: sem o Control Flow Guard")


if __name__ == "__main__":
    for nome in sys.argv[1:]:
        tirar(Path(nome))
