"""O ícone do próprio programa, desenhado em código (uma curva de tubo com as partículas de areia batendo na parede externa): não há
desenho de terceiros. O das ações, das análises e das mensagens é outro conjunto, em gui/icones/.

O instalador do Windows precisa dele num arquivo: `scripts/gerar_icone.py` escreve `instalador/erosion_rate.ico` com estes tamanhos.
"""
from __future__ import annotations

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QBrush, QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap

TAMANHOS_PROGRAMA = (16, 20, 24, 32, 40, 48, 64, 128, 256)


def _pintar_programa(pintor: QPainter, lado: float) -> None:
    """Um quadrado arredondado azul-petróleo; dentro, uma curva de 90° de tubo (a boca de entrada à esquerda, a
    de saída embaixo) e três grãos de areia que seguem reto e batem na parede externa da curva, onde fica a marca
    laranja da erosão."""
    pintor.setRenderHint(QPainter.RenderHint.Antialiasing)
    fundo = QRectF(0.0, 0.0, lado, lado).adjusted(lado * 0.03, lado * 0.03, -lado * 0.03, -lado * 0.03)
    pintor.setPen(Qt.PenStyle.NoPen)
    pintor.setBrush(QBrush(QColor(16, 72, 96)))
    pintor.drawRoundedRect(fundo, lado * 0.18, lado * 0.18)
    # a curva: um quarto de anel com o centro no canto inferior esquerdo do quadro interno
    centro = QPointF(lado * 0.18, lado * 0.82)
    r_ext, r_int = lado * 0.62, lado * 0.32
    tubo = QPainterPath()
    tubo.moveTo(centro.x(), centro.y() - r_ext)
    tubo.arcTo(QRectF(centro.x() - r_ext, centro.y() - r_ext, 2 * r_ext, 2 * r_ext), 90.0, -90.0)
    tubo.lineTo(centro.x() + r_int, centro.y())
    tubo.arcTo(QRectF(centro.x() - r_int, centro.y() - r_int, 2 * r_int, 2 * r_int), 0.0, 90.0)
    tubo.closeSubpath()
    pintor.setBrush(QBrush(QColor(196, 214, 222)))
    pintor.drawPath(tubo)
    # a marca da erosão na parede externa, a 45°
    pintor.setPen(QPen(QColor(236, 120, 32), max(1.5, lado * 0.07), Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    pintor.setBrush(Qt.BrushStyle.NoBrush)
    pintor.drawArc(QRectF(centro.x() - r_ext, centro.y() - r_ext, 2 * r_ext, 2 * r_ext), 30 * 16, 30 * 16)
    # os grãos: entram pela boca da esquerda e seguem reto, na horizontal, até a parede externa (a ~49°)
    if lado >= 24:
        pintor.setPen(Qt.PenStyle.NoPen)
        pintor.setBrush(QBrush(QColor(236, 196, 120)))
        raio = lado * 0.035
        for x in (0.26, 0.36, 0.46):
            pintor.drawEllipse(QPointF(lado * x, lado * 0.35), raio, raio)


def imagem_programa(lado: int) -> QPixmap:
    pixmap = QPixmap(lado, lado)
    pixmap.fill(Qt.GlobalColor.transparent)
    pintor = QPainter(pixmap)
    _pintar_programa(pintor, float(lado))
    pintor.end()
    return pixmap


def icone_programa() -> QIcon:
    """O ícone do programa, desenhado em cada tamanho que o Windows e os desktops do Linux pedem."""
    icone = QIcon()
    for lado in TAMANHOS_PROGRAMA:
        icone.addPixmap(imagem_programa(lado))
    return icone
