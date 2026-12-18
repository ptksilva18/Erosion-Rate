"""Os ícones do programa: os das ações de arquivo (New, Open, Save, Save As) e o do próprio programa.

As ações usam os ícones do TEMA do sistema (QIcon.ThemeIcon, Qt ≥ 6.7: no Windows 11 a fonte Segoe Fluent
Icons, no Windows 10 a Segoe MDL2 Assets, no Linux o tema do desktop). O tema vale só se tiver os QUATRO: um
conjunto misturado (dois do tema, dois de outro desenho) fica pior que nenhum. Sem o tema inteiro, os quatro
vêm do estilo do Qt (QStyle.StandardPixmap) — o Save As é o Save com um lápis por cima, porque o estilo não tem
um ícone próprio para ele.

O ícone do programa é desenhado aqui, em código (uma curva de tubo com as partículas de areia batendo na parede
externa): não há arquivo de imagem no repositório nem desenho de terceiros.
"""
from __future__ import annotations

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QBrush, QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap
from PyQt6.QtWidgets import QStyle, QWidget

NOVO, ABRIR, SALVAR, SALVAR_COMO = "novo", "abrir", "salvar", "salvar_como"
ACOES = (NOVO, ABRIR, SALVAR, SALVAR_COMO)
_TEMA = {NOVO: "DocumentNew", ABRIR: "DocumentOpen", SALVAR: "DocumentSave", SALVAR_COMO: "DocumentSaveAs"}
_ESTILO = {
    NOVO: QStyle.StandardPixmap.SP_FileIcon,
    ABRIR: QStyle.StandardPixmap.SP_DialogOpenButton,
    SALVAR: QStyle.StandardPixmap.SP_DialogSaveButton,
    SALVAR_COMO: QStyle.StandardPixmap.SP_DialogSaveButton,
}
TAMANHOS_PROGRAMA = (16, 20, 24, 32, 40, 48, 64, 128, 256)
TAMANHOS_ACAO = (16, 24, 32, 48)


def _do_tema() -> dict[str, QIcon] | None:
    """Os quatro ícones do tema, ou None se faltar o enum (Qt < 6.7) ou qualquer um dos quatro."""
    enum = getattr(QIcon, "ThemeIcon", None)
    if enum is None:
        return None
    icones = {acao: QIcon.fromTheme(getattr(enum, nome)) for acao, nome in _TEMA.items()}
    return icones if all(not i.isNull() for i in icones.values()) else None


def _com_lapis(base: QIcon) -> QIcon:
    """O ícone `base` com um lápis no canto inferior direito, em cada tamanho das ações."""
    icone = QIcon()
    for lado in TAMANHOS_ACAO:
        pixmap = QPixmap(lado, lado)
        pixmap.fill(Qt.GlobalColor.transparent)
        pintor = QPainter(pixmap)
        pintor.setRenderHint(QPainter.RenderHint.Antialiasing)
        base.paint(pintor, 0, 0, lado, lado)
        espessura = max(2.0, lado / 8.0)
        pintor.setPen(QPen(QColor(255, 255, 255), espessura + 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        inicio, fim = QPointF(lado * 0.50, lado * 0.95), QPointF(lado * 0.95, lado * 0.50)
        pintor.drawLine(inicio, fim)  # o contorno claro separa o lápis do disquete
        pintor.setPen(QPen(QColor(200, 110, 20), espessura, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        pintor.drawLine(inicio, fim)
        pintor.end()
        icone.addPixmap(pixmap)
    return icone


def icones_arquivo(widget: QWidget) -> dict[str, QIcon]:
    """Os ícones das quatro ações de arquivo, todos do mesmo conjunto (o tema ou o estilo de `widget`)."""
    tema = _do_tema()
    if tema is not None:
        return tema
    estilo = widget.style()
    icones = {acao: estilo.standardIcon(padrao) for acao, padrao in _ESTILO.items()}
    icones[SALVAR_COMO] = _com_lapis(icones[SALVAR])
    return icones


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


def icone_programa() -> QIcon:
    """O ícone do programa, desenhado em cada tamanho que o Windows e os desktops do Linux pedem."""
    icone = QIcon()
    for lado in TAMANHOS_PROGRAMA:
        pixmap = QPixmap(lado, lado)
        pixmap.fill(Qt.GlobalColor.transparent)
        pintor = QPainter(pixmap)
        _pintar_programa(pintor, float(lado))
        pintor.end()
        icone.addPixmap(pixmap)
    return icone
