"""Escreve instalador/erosion_rate.ico: o ícone do programa (gui/widgets/icones.py) num arquivo, para o executável e o instalador do Windows.

    python scripts/gerar_icone.py              # escreve o arquivo
    python scripts/gerar_icone.py --saida x    # noutro lugar

O formato ICO: um cabeçalho de 6 bytes (0, 1, o número de imagens), 16 bytes por imagem (a largura, a altura, 0 cores, 0, 1 plano,
32 bits por ponto, o tamanho e o lugar dela no arquivo; 0 na largura quer dizer 256) e as imagens. A de 256 vai em PNG; as menores, em
mapa de bits (DIB), que todo programa do Windows lê: alguns só aceitam o PNG na de 256.
"""
from __future__ import annotations

import argparse
import os
import struct
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))
ARQUIVO = RAIZ / "instalador" / "erosion_rate.ico"


LADO_PNG = 256


def montar(imagens: list[tuple[int, bytes]]) -> bytes:
    """`imagens`: (o lado em pixels, o PNG ou o DIB)."""
    lugar = 6 + 16 * len(imagens)
    cabecalho, corpo = struct.pack("<HHH", 0, 1, len(imagens)), b""
    for lado, dados in imagens:
        cabecalho += struct.pack("<BBBBHHII", lado % 256, lado % 256, 0, 0, 1, 32, len(dados), lugar + len(corpo))
        corpo += dados
    return cabecalho + corpo


def dib(lado: int, bgra: bytes) -> bytes:
    """O mapa de bits de um ícone: o BITMAPINFOHEADER com o DOBRO da altura (a imagem e a máscara), as linhas de baixo para cima e a
    máscara de 1 bit, com 1 onde o ponto é transparente, cada linha dela completada até 4 bytes."""
    passo, da_mascara = 4 * lado, 4 * -(-lado // 32)
    linhas = [bgra[k * passo:(k + 1) * passo] for k in reversed(range(lado))]
    mascara = b""
    for linha in linhas:
        bits = "".join("1" if linha[4 * x + 3] == 0 else "0" for x in range(lado)).ljust(8 * da_mascara, "0")
        mascara += int(bits, 2).to_bytes(da_mascara, "big")
    corpo = b"".join(linhas) + mascara
    return struct.pack("<IiiHHIIiiII", 40, lado, 2 * lado, 1, 32, 0, len(corpo), 0, 0, 0, 0) + corpo


def desenhar() -> bytes:
    """O arquivo inteiro; pede uma aplicação do Qt já criada."""
    from PyQt6.QtCore import QBuffer, QIODevice
    from PyQt6.QtGui import QImage

    from gui.widgets.icones import TAMANHOS_PROGRAMA, imagem_programa

    imagens = []
    for lado in TAMANHOS_PROGRAMA:
        if lado < LADO_PNG:
            pontos = imagem_programa(lado).toImage().convertToFormat(QImage.Format.Format_ARGB32)   # na memória: B, G, R, A
            imagens.append((lado, dib(lado, pontos.constBits().asstring(pontos.sizeInBytes()))))
            continue
        memoria = QBuffer()
        memoria.open(QIODevice.OpenModeFlag.WriteOnly)
        if not imagem_programa(lado).save(memoria, "PNG"):
            raise RuntimeError(f"o Qt não escreveu a imagem de {lado} px")
        imagens.append((lado, bytes(memoria.data())))
    return montar(imagens)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--saida", type=Path, default=ARQUIVO)
    destino = p.parse_args().saida
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PyQt6.QtWidgets import QApplication

    _app = QApplication(sys.argv[:1])
    dados = desenhar()
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(dados)
    print(f"{destino}: {len(dados)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
