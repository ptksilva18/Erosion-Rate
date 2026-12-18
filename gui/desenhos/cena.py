"""Do Desenho do domínio (core/geometria/primitivas.py, em metros, y para cima) aos itens da QGraphicsScene.

A cena trabalha em MILÍMETROS com y para baixo (o eixo do Qt): (x, y) [m] → (1000·x, −1000·y). Nenhuma coordenada
é recalculada aqui — só a troca de unidade e de sentido do eixo y. As canetas são cosméticas (a espessura em pixels
não muda com o zoom) e os textos ignoram a transformação da vista (ficam legíveis em qualquer escala). Os textos
das cotas trazem o valor em repr (a precisão total — a regra da tela) e a unidade.
"""
from __future__ import annotations

import math

from PyQt6.QtCore import QLineF, QPointF, QRectF, Qt
from PyQt6.QtGui import QBrush, QColor, QPainterPath, QPen, QPolygonF
from PyQt6.QtWidgets import QGraphicsItem, QGraphicsScene, QGraphicsSimpleTextItem

from core.geometria.primitivas import (
    Arco,
    Circulo,
    Cota,
    CotaAngulo,
    Desenho,
    Junta,
    Linha,
    Marca,
    Peca,
    Poligono,
    Rotulo,
    Seta,
    Tubo,
)
from idiomas import Tradutor

MM_POR_M = 1000.0
# o estilo → (cor, espessura em px, padrão do traço)
ESTILOS: dict[str, tuple[str, float, Qt.PenStyle]] = {
    "parede": ("#1f2933", 2.0, Qt.PenStyle.SolidLine),
    "eixo": ("#7b8794", 1.0, Qt.PenStyle.DashDotLine),
    "trajetoria": ("#2563eb", 1.5, Qt.PenStyle.DashLine),
    "tangente": ("#7b8794", 1.0, Qt.PenStyle.DotLine),
    "erosao": ("#d92d20", 3.0, Qt.PenStyle.SolidLine),
    "carcaca": ("#8a5a2b", 3.0, Qt.PenStyle.DashLine),
    "componente": ("#1f2933", 1.5, Qt.PenStyle.SolidLine),
}
COR_COTA = "#0f766e"
COR_SETA = "#2563eb"
COR_COMPONENTE = "#cbd2d9"
COR_NEUTRA = "#52606d"  # o trecho e o nó de uma rota sem cor de perda (não calculada, ou nó sem componente)
COR_ROTULO = "#1f2933"
LARGURA_TUBO = 5.0      # px: o trecho da rota, grosso para a cor se ver
FRACAO_SETA = 0.02     # o tamanho da ponta de seta e da marca, em fração da diagonal do desenho


def ponto(p: tuple[float, float]) -> QPointF:
    return QPointF(p[0] * MM_POR_M, -p[1] * MM_POR_M)


def caneta(estilo: str) -> QPen:
    cor, largura, padrao = ESTILOS[estilo]
    pen = QPen(QColor(cor), largura, padrao)
    pen.setCosmetic(True)
    return pen


def _caneta_cor(cor: str, largura: float = 1.0) -> QPen:
    pen = QPen(QColor(cor), largura)
    pen.setCosmetic(True)
    return pen


def texto_cota(chave: str, valor: float, unidade: str, t: Tradutor) -> str:
    return f"{t(chave)} = {valor!r} {unidade}".rstrip()


def extensao(desenho: Desenho) -> float:
    """A diagonal [mm] da caixa que contém todos os pontos do desenho (para o tamanho das pontas de seta)."""
    xs: list[float] = []
    ys: list[float] = []
    for peca in desenho.pecas:
        for x, y in _pontos(peca):
            xs.append(x)
            ys.append(y)
    if not xs:
        return 1.0
    return max(math.hypot(max(xs) - min(xs), max(ys) - min(ys)) * MM_POR_M, 1.0e-9)


def _pontos(peca: Peca) -> list[tuple[float, float]]:
    if isinstance(peca, (Linha, Seta, Cota, Tubo)):
        return [peca.a, peca.b]
    if isinstance(peca, (Junta, Rotulo)):
        return [peca.ponto]
    if isinstance(peca, (Arco, Circulo)):
        cx, cy = peca.centro
        return [(cx - peca.raio, cy - peca.raio), (cx + peca.raio, cy + peca.raio)]
    if isinstance(peca, Poligono):
        return list(peca.pontos)
    if isinstance(peca, Marca):
        return [peca.ponto]
    if isinstance(peca, CotaAngulo):
        return [peca.vertice]
    return []


def _ponta(cena: QGraphicsScene, de: QPointF, para: QPointF, tamanho: float, cor: str) -> None:
    """Uma ponta de seta em `para`, apontando de `de` para `para`."""
    angulo = math.atan2(para.y() - de.y(), para.x() - de.x())
    abertura = math.radians(25.0)
    p1 = QPointF(para.x() - tamanho * math.cos(angulo - abertura), para.y() - tamanho * math.sin(angulo - abertura))
    p2 = QPointF(para.x() - tamanho * math.cos(angulo + abertura), para.y() - tamanho * math.sin(angulo + abertura))
    cena.addPolygon(QPolygonF([para, p1, p2]), _caneta_cor(cor), QBrush(QColor(cor)))


def _texto(cena: QGraphicsScene, texto: str, onde: QPointF, cor: str) -> QGraphicsSimpleTextItem:
    item = cena.addSimpleText(texto)
    item.setBrush(QBrush(QColor(cor)))
    item.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations, True)
    item.setPos(onde)
    return item


def _arco(rect: QRectF, inicio: float, fim: float) -> QPainterPath:
    """O arco anti-horário de `inicio` a `fim` [rad] (o y da cena é invertido: o anti-horário do desenho é o
    sentido positivo do arcTo do Qt)."""
    caminho = QPainterPath()
    caminho.arcMoveTo(rect, math.degrees(inicio))
    caminho.arcTo(rect, math.degrees(inicio), math.degrees(fim - inicio))
    return caminho


def desenhar(cena: QGraphicsScene, desenho: Desenho, t: Tradutor, cores: dict[int, str] | None = None) -> list[str]:
    """Põe o desenho na cena (que é limpa antes) e devolve os textos das cotas, na ordem. `cores`: a cor de cada
    componente de uma rota (a posição em core.geometria.rota.itens → a cor); o que não tem cor fica neutro."""
    cena.clear()
    tamanho = FRACAO_SETA * extensao(desenho)
    cores = cores or {}
    textos: list[str] = []
    for peca in desenho.pecas:
        if isinstance(peca, Tubo):
            cena.addLine(QLineF(ponto(peca.a), ponto(peca.b)), _caneta_cor(cores.get(peca.item, COR_NEUTRA),
                                                                           LARGURA_TUBO))
        elif isinstance(peca, Junta):
            c = ponto(peca.ponto)
            raio = (tamanho if peca.item is not None else tamanho / 2.0) / 2.0
            cor = cores.get(peca.item, COR_NEUTRA) if peca.item is not None else COR_NEUTRA
            cena.addEllipse(QRectF(c.x() - raio, c.y() - raio, 2 * raio, 2 * raio), _caneta_cor(COR_ROTULO),
                            QBrush(QColor(cor)))
        elif isinstance(peca, Rotulo):
            _texto(cena, t(peca.chave, **dict(peca.campos)), ponto(peca.ponto), COR_ROTULO)
        elif isinstance(peca, Linha):
            cena.addLine(QLineF(ponto(peca.a), ponto(peca.b)), caneta(peca.estilo))
        elif isinstance(peca, Arco):
            r = peca.raio * MM_POR_M
            c = ponto(peca.centro)
            cena.addPath(_arco(QRectF(c.x() - r, c.y() - r, 2 * r, 2 * r), peca.inicio, peca.fim), caneta(peca.estilo))
        elif isinstance(peca, Circulo):
            r = peca.raio * MM_POR_M
            c = ponto(peca.centro)
            cena.addEllipse(QRectF(c.x() - r, c.y() - r, 2 * r, 2 * r), caneta(peca.estilo))
        elif isinstance(peca, Poligono):
            cena.addPolygon(QPolygonF([ponto(p) for p in peca.pontos]), caneta(peca.estilo),
                            QBrush(QColor(COR_COMPONENTE)))
        elif isinstance(peca, Seta):
            a, b = ponto(peca.a), ponto(peca.b)
            cena.addLine(QLineF(a, b), _caneta_cor(COR_SETA, 2.0))
            _ponta(cena, a, b, tamanho, COR_SETA)
        elif isinstance(peca, Marca):
            c = ponto(peca.ponto)
            raio = tamanho / 2.0
            cena.addEllipse(QRectF(c.x() - raio, c.y() - raio, 2 * raio, 2 * raio), _caneta_cor(ESTILOS["erosao"][0]),
                            QBrush(QColor(ESTILOS["erosao"][0])))
        elif isinstance(peca, Cota):
            textos.append(_cota(cena, peca, tamanho, t))
        elif isinstance(peca, CotaAngulo):
            textos.append(_cota_angulo(cena, peca, tamanho, t))
    return textos


def _cota(cena: QGraphicsScene, cota: Cota, tamanho: float, t: Tradutor) -> str:
    ax, ay = cota.a
    bx, by = cota.b
    comprimento = math.hypot(bx - ax, by - ay)
    nx, ny = ((-(by - ay) / comprimento, (bx - ax) / comprimento) if comprimento > 0.0 else (0.0, 0.0))
    a = ponto((ax + nx * cota.deslocamento, ay + ny * cota.deslocamento))
    b = ponto((bx + nx * cota.deslocamento, by + ny * cota.deslocamento))
    pen = _caneta_cor(COR_COTA)
    cena.addLine(QLineF(a, b), pen)
    if cota.deslocamento != 0.0:
        cena.addLine(QLineF(ponto(cota.a), a), pen)
        cena.addLine(QLineF(ponto(cota.b), b), pen)
    _ponta(cena, b, a, tamanho, COR_COTA)
    _ponta(cena, a, b, tamanho, COR_COTA)
    texto = texto_cota(cota.chave, cota.valor, cota.unidade, t)
    _texto(cena, texto, QPointF((a.x() + b.x()) / 2.0, (a.y() + b.y()) / 2.0), COR_COTA)
    return texto


def _cota_angulo(cena: QGraphicsScene, cota: CotaAngulo, tamanho: float, t: Tradutor) -> str:
    r = cota.raio * MM_POR_M
    c = ponto(cota.vertice)
    cena.addPath(_arco(QRectF(c.x() - r, c.y() - r, 2 * r, 2 * r), cota.inicio, cota.fim), _caneta_cor(COR_COTA))
    meio = (cota.inicio + cota.fim) / 2.0
    texto = texto_cota(cota.chave, cota.valor, cota.unidade, t)
    _texto(cena, texto, QPointF(c.x() + r * math.cos(meio), c.y() - r * math.sin(meio)), COR_COTA)
    return texto
