"""OS ÍCONES dos botões da vista 3D, desenhados em código: um cubo com a face de que se olha pintada, as setas, as duas projeções e o mouse."""
from __future__ import annotations

from collections.abc import Callable

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap, QPolygonF

from core.geometria import camera3d as c3

LADOS = (16, 20, 24, 32, 48)
COR_LINHA, COR_FACE, COR_CLARA, COR_MEDIA = "#3e4c59", "#2c7bb6", "#dbe9f4", "#9cc4e0"
ANTERIOR, SEGUINTE, INICIAL, ORTOGRAFICA, MOUSE = "anterior", "seguinte", "inicial", "ortografica", "mouse"
_VERTICES = [(x, y, z) for x in (-1.0, 1.0) for y in (-1.0, 1.0) for z in (-1.0, 1.0)]
# as quatro quinas de cada face, em roda, e a normal dela
_FACES = {c3.DIREITA: ((4, 5, 7, 6), (1, 0, 0)), c3.ESQUERDA: ((0, 1, 3, 2), (-1, 0, 0)), c3.TRAS: ((2, 3, 7, 6), (0, 1, 0)),
          c3.FRENTE: ((0, 1, 5, 4), (0, -1, 0)), c3.CIMA: ((1, 3, 7, 5), (0, 0, 1)), c3.BAIXO: ((0, 2, 6, 4), (0, 0, -1))}


def icone(qual: str) -> QIcon:
    pintar: dict[str, Callable[[QPainter, float], None]] = {ANTERIOR: lambda p, s: _seta(p, s, -1.0), SEGUINTE: lambda p, s: _seta(p, s, 1.0),
                                                            INICIAL: _casa, ORTOGRAFICA: _projecao, MOUSE: _mouse}
    feito = QIcon()
    for lado in LADOS:
        desenho = QPixmap(lado, lado)
        desenho.fill(Qt.GlobalColor.transparent)
        pintor = QPainter(desenho)
        pintor.setRenderHint(QPainter.RenderHint.Antialiasing)
        pintar.get(qual, lambda p, s: _cubo(p, s, qual))(pintor, float(lado))
        pintor.end()
        feito.addPixmap(desenho)
    return feito


def _caneta(lado: float, cor: str = COR_LINHA, fator: float = 1.0) -> QPen:
    return QPen(QColor(cor), fator * max(1.0, lado / 20.0), Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)


def _cubo(pintor: QPainter, lado: float, vista: str) -> None:
    """O cubo visto do isométrico: a face de `vista` pintada, também quando ela está do outro lado; no isométrico, as três que se veem."""
    m = c3.matriz(c3.rotacao_da_vista(c3.ISOMETRICA))
    escala = 0.27 * lado
    na_tela = [QPointF(lado / 2.0 + escala * float(m[0] @ v), lado / 2.0 - escala * float(m[1] @ v)) for v in _VERTICES]
    a_vista = {nome: float(m[2] @ normal) > 0.0 for nome, (_quinas, normal) in _FACES.items()}
    tons = {c3.CIMA: COR_CLARA, c3.FRENTE: COR_MEDIA, c3.ESQUERDA: COR_FACE}
    for frente in (False, True):
        for nome, (quinas, _normal) in _FACES.items():
            if a_vista[nome] != frente:
                continue
            cor = tons.get(nome) if vista == c3.ISOMETRICA else COR_FACE if nome == vista else None
            pintor.setBrush(QColor(cor) if cor is not None else Qt.BrushStyle.NoBrush)
            pintor.setPen(_caneta(lado) if frente else _caneta(lado, "#b8c4ce", 0.7))
            pintor.drawPolygon(QPolygonF([na_tela[k] for k in quinas]))


def _seta(pintor: QPainter, lado: float, sentido: float) -> None:
    pintor.setPen(_caneta(lado, COR_FACE, 2.0))
    meio, x = lado / 2.0, sentido * 0.30 * lado
    pintor.drawLine(QPointF(meio - x, meio), QPointF(meio + x, meio))
    for dy in (-0.22, 0.22):
        pintor.drawLine(QPointF(meio + x, meio), QPointF(meio + x - sentido * 0.24 * lado, meio + dy * lado))


def _casa(pintor: QPainter, lado: float) -> None:
    pintor.setPen(_caneta(lado))
    pintor.setBrush(QColor(COR_CLARA))
    pintor.drawRect(QRectF(0.25 * lado, 0.48 * lado, 0.50 * lado, 0.36 * lado))
    pintor.setBrush(QColor(COR_FACE))
    pintor.drawPolygon(QPolygonF([QPointF(0.12 * lado, 0.50 * lado), QPointF(0.50 * lado, 0.15 * lado), QPointF(0.88 * lado, 0.50 * lado)]))


def _projecao(pintor: QPainter, lado: float) -> None:
    """Duas faces iguais ligadas por paralelas."""
    pintor.setPen(_caneta(lado))
    de, para = QRectF(0.38 * lado, 0.12 * lado, 0.48 * lado, 0.48 * lado), QRectF(0.14 * lado, 0.38 * lado, 0.48 * lado, 0.48 * lado)
    pintor.setBrush(Qt.BrushStyle.NoBrush)
    pintor.drawRect(de)
    for a, b in ((de.topLeft(), para.topLeft()), (de.topRight(), para.topRight()), (de.bottomRight(), para.bottomRight())):
        pintor.drawLine(a, b)
    pintor.setBrush(QColor(COR_MEDIA))
    pintor.drawRect(para)


def _mouse(pintor: QPainter, lado: float) -> None:
    pintor.setPen(_caneta(lado))
    pintor.setBrush(QColor(COR_CLARA))
    corpo = QRectF(0.26 * lado, 0.12 * lado, 0.48 * lado, 0.76 * lado)
    pintor.drawRoundedRect(corpo, 0.24 * lado, 0.24 * lado)
    pintor.drawLine(QPointF(corpo.left(), 0.46 * lado), QPointF(corpo.right(), 0.46 * lado))
    pintor.setPen(Qt.PenStyle.NoPen)
    pintor.setBrush(QColor(COR_FACE))
    pintor.drawRoundedRect(QRectF(0.44 * lado, 0.20 * lado, 0.12 * lado, 0.20 * lado), 0.05 * lado, 0.05 * lado)
