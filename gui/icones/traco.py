"""O TRAÇO dos ícones do programa: as cores, a pena e as formas simples, em frações do lado do ícone.

A linha é escura no tema claro do sistema e clara no escuro (`cor_da_linha`, medida na paleta da aplicação quando o ícone se desenha): a
cinza-azulada sumia num fundo escuro. As outras cores leem-se nos dois. Quando o sistema troca de tema, a janela principal desenha-os de novo.
"""
from __future__ import annotations

from collections.abc import Callable, Sequence

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QGuiApplication, QIcon, QPainter, QPalette, QPen, QPixmap, QPolygonF

LADOS = (16, 20, 24, 32, 48)
COR_LINHA, COR_LINHA_ESCURO = "#3e4c59", "#c9d4de"
COR_FACE, COR_CLARA, COR_MEDIA = "#2c7bb6", "#dbe9f4", "#9cc4e0"
COR_EROSAO, COR_AREIA = "#ec7820", "#d99a2b"                    # as do ícone do programa: a marca na parede e os grãos
COR_ERRO, COR_AVISO, COR_CERTO = "#c8373a", "#f0ab2e", "#3a9a5b"
COR_PAPEL = "#ffffff"
MEIA_LUMINOSIDADE = 128


def tema_escuro() -> bool:
    return QGuiApplication.palette().color(QPalette.ColorRole.Window).lightness() < MEIA_LUMINOSIDADE


def cor_da_linha() -> str:
    return COR_LINHA_ESCURO if tema_escuro() else COR_LINHA


class Pena:
    """Desenha num ícone de `lado` pixels; todos os lugares e tamanhos vão de 0 a 1, com a origem no canto de cima, à esquerda."""

    def __init__(self, pintor: QPainter, lado: float) -> None:
        self.pintor, self.lado = pintor, lado
        self.linha_padrao = cor_da_linha()

    def _ponto(self, x: float, y: float) -> QPointF:
        return QPointF(x * self.lado, y * self.lado)

    def _preparar(self, cor: str | None, fator: float, fundo: str | None) -> None:
        if fator:
            largura = fator * max(1.0, self.lado / 20.0)
            self.pintor.setPen(QPen(QColor(cor or self.linha_padrao), largura, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                                    Qt.PenJoinStyle.RoundJoin))
        else:
            self.pintor.setPen(Qt.PenStyle.NoPen)
        self.pintor.setBrush(QColor(fundo) if fundo is not None else Qt.BrushStyle.NoBrush)

    def linha(self, *pontos: tuple[float, float], cor: str | None = None, fator: float = 1.0) -> None:
        self._preparar(cor, fator, None)
        self.pintor.drawPolyline(QPolygonF([self._ponto(*p) for p in pontos]))

    def poligono(self, pontos: Sequence[tuple[float, float]], fundo: str | None = None, cor: str | None = None, fator: float = 1.0) -> None:
        self._preparar(cor, fator, fundo)
        self.pintor.drawPolygon(QPolygonF([self._ponto(*p) for p in pontos]))

    def caixa(self, x: float, y: float, largura: float, altura: float, raio: float = 0.0, fundo: str | None = None, cor: str | None = None,
              fator: float = 1.0) -> None:
        self._preparar(cor, fator, fundo)
        self.pintor.drawRoundedRect(QRectF(x * self.lado, y * self.lado, largura * self.lado, altura * self.lado), raio * self.lado, raio * self.lado)

    def circulo(self, x: float, y: float, raio: float, fundo: str | None = None, cor: str | None = None, fator: float = 1.0) -> None:
        self._preparar(cor, fator, fundo)
        self.pintor.drawEllipse(self._ponto(x, y), raio * self.lado, raio * self.lado)

    def arco(self, x: float, y: float, raio: float, comeco: float, abertura: float, cor: str | None = None, fator: float = 1.0) -> None:
        """`comeco` e `abertura` em graus, no sentido contrário ao dos ponteiros do relógio, a partir da direita."""
        self._preparar(cor, fator, None)
        quadro = QRectF((x - raio) * self.lado, (y - raio) * self.lado, 2.0 * raio * self.lado, 2.0 * raio * self.lado)
        self.pintor.drawArc(quadro, round(comeco * 16), round(abertura * 16))


Desenho = Callable[[Pena], None]


def fazer(desenho: Desenho) -> QIcon:
    """O ícone em cada um dos LADOS, cada tamanho desenhado, nenhum reduzido de outro."""
    feito = QIcon()
    for lado in LADOS:
        imagem = QPixmap(lado, lado)
        imagem.fill(Qt.GlobalColor.transparent)
        pintor = QPainter(imagem)
        pintor.setRenderHint(QPainter.RenderHint.Antialiasing)
        desenho(Pena(pintor, float(lado)))
        pintor.end()
        feito.addPixmap(imagem)
    return feito
