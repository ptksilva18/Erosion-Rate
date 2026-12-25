"""A TRÍADE da vista 3D: os três eixos no canto de baixo à direita, girados como o modelo. Com o cursor por cima dela aparecem também os sentidos
contrários; um clique numa ponta põe aquele eixo de frente para quem olha, e um na bola do meio, a vista isométrica.

Ela se pinta com o QPainter da vista, em pixels da tela, por cima de tudo, e sai na imagem exportada."""
from __future__ import annotations

import math

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QPainter, QPen, QPolygonF

from core.geometria.camera3d import Janela, Quaternio, matriz

BOLA = "bola"
No = tuple[int, int] | str               # (o eixo, o sentido) de uma ponta, ou a BOLA
CORES = ("#c62828", "#2e7d32", "#1565c0")        # x, y e z
NOMES = ("X", "Y", "Z")
COR_BOLA, COR_BOLA_ACESA = "#4fc3f7", "#f0b429"
COMPRIMENTO = 32.0                       # [px] de um eixo no plano da tela
RAIO_BOLA, RAIO_PONTA = 6.0, 8.0         # [px]; a ponta, a parte dela que se clica
SETA, MEIA_SETA = 9.0, 4.0               # [px]: a ponta de flecha
ALEM_DA_PONTA = 9.0                      # [px] da ponta ao meio da letra
RAIO = COMPRIMENTO + ALEM_DA_PONTA + 7.0         # o do círculo que contém tudo
MARGEM = 8.0                             # [px] dela às bordas da vista
LADO_MINIMO = 3.0 * RAIO                 # numa vista menor ela não cabe, e não aparece
CONTRARIO = 0.55                         # a opacidade dos sentidos contrários


class Triade:
    def __init__(self) -> None:
        self.aceso: No | None = None     # o que está debaixo do cursor
        self.perto = False               # o cursor está por cima da tríade
        self.subida = 0.0                # [px] a mais do pé da vista: a faixa de cores, numa vista estreita, passa por baixo

    def meio(self, largura: float, altura: float) -> tuple[float, float] | None:
        if min(largura, altura - self.subida) < LADO_MINIMO:
            return None
        return largura - MARGEM - RAIO, altura - self.subida - MARGEM - RAIO

    def em(self, x: float, y: float, rotacao: Quaternio, janela: Janela) -> No | None:
        """O que há dela em (x, y); a ponta da frente ganha da de trás."""
        meio = self.meio(janela.largura, janela.altura)
        self.perto = meio is not None and math.hypot(x - meio[0], y - meio[1]) <= RAIO
        if not self.perto:
            return None
        if math.hypot(x - meio[0], y - meio[1]) <= RAIO_BOLA:
            return BOLA
        achados = []
        for eixo, sentido, px, py, fundo in _pontas(rotacao):
            longe = math.hypot(x - meio[0] - px, y - meio[1] - py)
            if longe <= RAIO_PONTA:
                achados.append((-fundo, longe, (eixo, sentido)))
        return min(achados)[2] if achados else None

    def por_cima(self, no: No | None) -> bool:
        """O cursor passou para `no`; se ela muda de aspecto."""
        antes = self._aspecto
        self.aceso = no
        self._aspecto = (no, self.perto)
        return antes != self._aspecto

    _aspecto: tuple[No | None, bool] = (None, False)

    def largar(self) -> bool:
        """O cursor saiu da vista."""
        self.perto = False
        return self.por_cima(None)

    def pintar(self, pintor: QPainter, largura: float, altura: float, rotacao: Quaternio) -> None:
        meio = self.meio(largura, altura)
        if meio is None:
            return
        pintor.save()
        pintor.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing)
        pintor.translate(*meio)
        fonte = QFont()
        fonte.setPixelSize(11)
        fonte.setBold(True)
        pintor.setFont(fonte)
        # de trás para a frente, com a bola no meio (a profundidade 0)
        pecas = [(fundo, (eixo, sentido), px, py) for eixo, sentido, px, py, fundo in _pontas(rotacao) if sentido > 0 or self.perto]
        for _fundo, no, px, py in sorted([*pecas, (0.0, BOLA, 0.0, 0.0)], key=lambda p: p[0]):
            if no == BOLA:
                self._pintar_bola(pintor)
            else:
                self._pintar_eixo(pintor, no, px, py)
        pintor.restore()

    def _pintar_bola(self, pintor: QPainter) -> None:
        pintor.setOpacity(1.0)
        pintor.setPen(QPen(QColor("white"), 1.0))
        pintor.setBrush(QColor(COR_BOLA_ACESA if self.aceso == BOLA else COR_BOLA))
        pintor.drawEllipse(QPointF(0.0, 0.0), RAIO_BOLA, RAIO_BOLA)

    def _pintar_eixo(self, pintor: QPainter, no: tuple[int, int], px: float, py: float) -> None:
        eixo, sentido = no
        aceso = self.aceso == no
        cor = QColor(COR_BOLA_ACESA if aceso else CORES[eixo])
        pintor.setOpacity(1.0 if sentido > 0 or aceso else CONTRARIO)
        comprimento = math.hypot(px, py)
        pintor.setPen(QPen(cor, 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.FlatCap))
        if comprimento > SETA:
            ux, uy = px / comprimento, py / comprimento
            base = QPointF(px - SETA * ux, py - SETA * uy)
            pintor.drawLine(QPointF(0.0, 0.0), base)
            pintor.setPen(Qt.PenStyle.NoPen)
            pintor.setBrush(cor)
            if sentido > 0:
                pintor.drawPolygon(QPolygonF([QPointF(px, py), QPointF(base.x() - MEIA_SETA * uy, base.y() + MEIA_SETA * ux),
                                              QPointF(base.x() + MEIA_SETA * uy, base.y() - MEIA_SETA * ux)]))
            else:
                pintor.drawEllipse(QPointF(px, py), MEIA_SETA, MEIA_SETA)
        else:                                                                     # de frente (ou de costas) para quem olha
            ux, uy = (px / comprimento, py / comprimento) if comprimento > 0.0 else (0.0, -1.0)
            pintor.setPen(Qt.PenStyle.NoPen)
            pintor.setBrush(cor)
            pintor.drawEllipse(QPointF(px, py), MEIA_SETA, MEIA_SETA)
        if sentido < 0 and not aceso:
            return
        texto = ("" if not self.perto else "+" if sentido > 0 else "−") + NOMES[eixo]
        lugar = QPointF(px + ALEM_DA_PONTA * ux, py + ALEM_DA_PONTA * uy)
        caixa = QRectF(lugar.x() - 14.0, lugar.y() - 8.0, 28.0, 16.0)
        for dx, dy in ((-1.0, 0.0), (1.0, 0.0), (0.0, -1.0), (0.0, 1.0)):       # o contorno claro, por cima do modelo
            pintor.setPen(QColor("white"))
            pintor.drawText(caixa.translated(dx, dy), Qt.AlignmentFlag.AlignCenter, texto)
        pintor.setPen(QColor(CORES[eixo]))
        pintor.drawText(caixa, Qt.AlignmentFlag.AlignCenter, texto)


def _pontas(rotacao: Quaternio) -> list[tuple[int, int, float, float, float]]:
    """(o eixo, o sentido, x, y [px, y para baixo], o quanto vem para a frente) das seis pontas."""
    m = matriz(rotacao)
    return [(eixo, sentido, sentido * COMPRIMENTO * float(m[0, eixo]), -sentido * COMPRIMENTO * float(m[1, eixo]), sentido * float(m[2, eixo]))
            for eixo in range(3) for sentido in (1, -1)]
