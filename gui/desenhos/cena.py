"""Do Desenho do domínio (core/geometria/primitivas.py, em metros, y para cima) aos itens da QGraphicsScene.

A cena trabalha em MILÍMETROS com y para baixo (o eixo do Qt): (x, y) [m] → (1000·x, −1000·y). Nenhuma coordenada
é recalculada aqui — só a troca de unidade e de sentido do eixo y. As canetas são cosméticas (a espessura em pixels
não muda com o zoom) e os textos ignoram a transformação da vista (ficam legíveis em qualquer escala). Os textos
das cotas trazem o valor em repr (a precisão total — a regra da tela) e a unidade.

Os textos e as cotas que têm `ident` (o isométrico da rota) se arrastam com o mouse quando a vista pede
(`ao_mover`): o texto (`TextoMovel`) fica preso ao seu ponto por uma linha de chamada, a linha de cota (`CotaMovel`)
só anda na perpendicular do seu tubo, com as pontas presas às do tubo. O lugar de cada um vem do arranjo da análise
(core/geometria/arranjo.py) e volta a ele ao soltar. Nenhum número do desenho muda com isso.
"""
from __future__ import annotations

import math
from collections.abc import Callable
from typing import Any

from PyQt6.QtCore import QLineF, QPointF, QRectF, Qt
from PyQt6.QtGui import QBrush, QColor, QFontMetricsF, QPainter, QPainterPath, QPainterPathStroker, QPen, QPolygonF, QTransform
from PyQt6.QtWidgets import (
    QApplication,
    QGraphicsItem,
    QGraphicsLineItem,
    QGraphicsPolygonItem,
    QGraphicsRectItem,
    QGraphicsScene,
    QGraphicsSceneMouseEvent,
    QGraphicsSimpleTextItem,
)

from core.geometria.exibicao import Exibicao
from core.geometria.lado_livre import canto, direcao, encaixe, esquerda
from core.geometria.primitivas import (
    Arco,
    Circulo,
    Cota,
    CotaAngulo,
    Desenho,
    EscalaCores,
    Junta,
    Linha,
    Mapa,
    Marca,
    Peca,
    Poligono,
    Rotulo,
    Seta,
    Tracado,
    Tubo,
)
from gui.desenhos import cores_campo, mapa_cores
from gui.desenhos.mapa_cores import MM_POR_M
from idiomas import Tradutor

# o estilo → (cor, espessura em px, padrão do traço)
ESTILOS: dict[str, tuple[str, float, Qt.PenStyle]] = {
    "parede": ("#1f2933", 2.0, Qt.PenStyle.SolidLine),
    "eixo": ("#7b8794", 1.0, Qt.PenStyle.DashDotLine),
    "trajetoria": ("#2563eb", 1.5, Qt.PenStyle.DashLine),
    "tangente": ("#7b8794", 1.0, Qt.PenStyle.DotLine),
    "erosao": ("#d92d20", 3.0, Qt.PenStyle.SolidLine),
    "carcaca": ("#8a5a2b", 3.0, Qt.PenStyle.DashLine),
    "componente": ("#1f2933", 1.5, Qt.PenStyle.SolidLine),
    "corte": ("#fbd38d", 14.0, Qt.PenStyle.SolidLine),   # a faixa por baixo do tubo: o que a análise de CFD corta
    "malha": ("#52606d", 1.0, Qt.PenStyle.SolidLine),    # as linhas da malha do CFD
    "metal": ("#52606d", 1.0, Qt.PenStyle.SolidLine),    # o das tiras de uma carcaça, em volta do fluido
    "fita": ("#7a5c2e", 1.0, Qt.PenStyle.SolidLine),     # as fitas enroladas de um duto flexível
}
FUNDOS = {"fita": "#f0dfbf"}     # o estilo → a cor de dentro de um polígono; os outros, COR_COMPONENTE
COR_COTA = "#0f766e"
COR_SETA = "#2563eb"
COR_COMPONENTE = "#cbd2d9"
COR_NEUTRA = "#52606d"  # o trecho e o nó de uma rota sem cor de perda (não calculada, ou nó sem componente)
COR_ROTULO = "#1f2933"
LARGURA_TUBO = 5.0      # px: o trecho da rota, grosso para a cor se ver
FRACAO_SETA = 0.02     # o tamanho da ponta de seta e da marca, em fração da diagonal do desenho
COR_CHAMADA = "#7b8794"  # a linha de chamada de um texto arrastado até o seu ponto
FOLGA_TEXTO_PX = 5.0     # o afastamento do texto ao seu ponto ou, se há uma marca nele, à borda dela, em pixels da tela
COR_FUNDO, CONTORNO_PX = "white", 1.5     # o contorno das letras: a cor da vista (VistaDesenho) e a largura para cada lado
FOLGA_NUMEROS_PX = 8.0   # entre dois números vizinhos da faixa de cores
AoMover = Callable[[str, str, Any], None]  # (o tipo: "rotulo" ou "cota", o ident, o novo lugar)
AoClicar = Callable[[str], None]            # (o ident do texto clicado)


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
    """O texto de uma cota com as casas decimais da tela (D-2026-12-19-4); `texto_cota_exato` dá o da dica."""
    numero = t.numero(valor) if isinstance(t, Tradutor) else repr(valor)
    return f"{t(chave)} = {numero} {unidade}".rstrip()


def texto_cota_exato(chave: str, valor: float, unidade: str, t: Tradutor) -> str:
    return f"{t(chave)} = {valor!r} {unidade}".rstrip()


def _dica_exata(item: QGraphicsSimpleTextItem, exato: str) -> None:
    """O valor exato na dica do texto, quando a tela mostra outro (as casas decimais, D-2026-12-19-4)."""
    if exato != item.text():
        item.setToolTip(exato)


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
    if isinstance(peca, (Linha, Seta, Cota, Tubo, EscalaCores)):
        return [peca.a, peca.b]
    if isinstance(peca, Mapa):
        cantos = peca.quadrilateros.reshape(-1, 2)
        return [tuple(cantos.min(axis=0).tolist()), tuple(cantos.max(axis=0).tolist())]
    if isinstance(peca, (Junta, Rotulo)):
        return [peca.ponto]
    if isinstance(peca, (Arco, Circulo)):
        cx, cy = peca.centro
        return [(cx - peca.raio, cy - peca.raio), (cx + peca.raio, cy + peca.raio)]
    if isinstance(peca, Poligono):
        return list(peca.pontos)
    if isinstance(peca, Tracado):
        return [p for linha in peca.linhas for p in linha]
    if isinstance(peca, Marca):
        return [peca.ponto]
    if isinstance(peca, CotaAngulo):
        return [peca.vertice]
    return []


ABERTURA_PONTA = math.radians(25.0)     # de cada lado do eixo da seta


def _ponta(cena: QGraphicsScene, de: QPointF, para: QPointF, tamanho: float, cor: str) -> None:
    """Uma ponta de seta em `para`, apontando de `de` para `para`."""
    angulo = math.atan2(para.y() - de.y(), para.x() - de.x())
    abertura = ABERTURA_PONTA
    p1 = QPointF(para.x() - tamanho * math.cos(angulo - abertura), para.y() - tamanho * math.sin(angulo - abertura))
    p2 = QPointF(para.x() - tamanho * math.cos(angulo + abertura), para.y() - tamanho * math.sin(angulo + abertura))
    cena.addPolygon(QPolygonF([para, p1, p2]), _caneta_cor(cor), QBrush(QColor(cor)))


class TextoDoDesenho(QGraphicsSimpleTextItem):
    """Um texto com um contorno da cor do fundo atrás das letras, por cima das linhas: uma cota de um desenho pequeno, ou um eixo que passa por baixo,
    riscava o número. O contorno é um caminho, e não o texto escrito outra vez: no SVG e no PDF exportados cada texto continua um só."""

    def __init__(self, texto: str) -> None:
        super().__init__(texto)
        self.setZValue(1.0)
        self.encaixe, self.raio = (0.0, 0.0), 0.0

    def boundingRect(self) -> QRectF:  # noqa: N802 (nome do Qt)
        return self.caixa_do_texto().adjusted(-CONTORNO_PX, -CONTORNO_PX, CONTORNO_PX, CONTORNO_PX)

    def caixa_do_texto(self) -> QRectF:
        return super().boundingRect()

    def paint(self, pintor: QPainter, opcao: Any, widget: Any = None) -> None:
        letras = QPainterPath()
        letras.addText(0.0, QFontMetricsF(self.font()).ascent(), self.font(), self.text())
        pintor.strokePath(letras, QPen(QColor(COR_FUNDO), 2.0 * CONTORNO_PX, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        super().paint(pintor, opcao, widget)

    def encaixar(self, encaixe: tuple[float, float], raio: float = 0.0) -> None:
        """O texto começa uns pixels ao lado do seu ponto, para não cobrir o que está nele (a posição continua sendo a do ponto), do lado que o encaixe
        pede (core/geometria/primitivas.py, Rotulo): (0, 0), abaixo e à direita. `raio`: o da marca que está no ponto [unidades da cena]; ela cresce
        com a escala, e o afastamento, com ela (`acertar`)."""
        self.encaixe, self.raio = encaixe, raio
        self.acertar(0.0)

    def _na_escala(self, k: float) -> QTransform:
        caixa, (fx, fy) = self.caixa_do_texto(), self.encaixe
        folga = FOLGA_TEXTO_PX + self.raio * k
        return QTransform.fromTranslate(folga * (1.0 - 2.0 * fx) - fx * caixa.width(), folga * (1.0 - 2.0 * fy) - fy * caixa.height())

    def acertar(self, k: float) -> None:
        """O lugar do texto com `k` px por unidade da cena."""
        self.setTransform(self._na_escala(k))

    def caixa_na_escala(self, k: float) -> QRectF:
        """A caixa em px, a partir do ponto, que ele terá com `k` px por unidade da cena."""
        return self._na_escala(k).mapRect(self.boundingRect())


class NumeroDaFaixa(QGraphicsSimpleTextItem):
    """Um número da faixa de cores: só aparece quando há lugar para ele (acertar_numeros)."""


def _por_texto(cena: QGraphicsScene, item: QGraphicsSimpleTextItem, onde: QPointF, cor: str) -> None:
    item.setBrush(QBrush(QColor(cor)))
    item.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations, True)
    item.setPos(onde)
    cena.addItem(item)


def _texto(cena: QGraphicsScene, texto: str, onde: QPointF, cor: str) -> TextoDoDesenho:
    item = TextoDoDesenho(texto)
    _por_texto(cena, item, onde, cor)
    return item


def _arco(rect: QRectF, inicio: float, fim: float) -> QPainterPath:
    """O arco anti-horário de `inicio` a `fim` [rad] (o y da cena é invertido: o anti-horário do desenho é o
    sentido positivo do arcTo do Qt)."""
    caminho = QPainterPath()
    caminho.arcMoveTo(rect, math.degrees(inicio))
    caminho.arcTo(rect, math.degrees(inicio), math.degrees(fim - inicio))
    return caminho


def _raio_da_marca(peca: Junta | Marca, tamanho: float) -> float:
    """O do círculo de um nó (metade, sem componente nele) ou de um ponto de erosão [unidades da cena]; `tamanho`: o de uma seta."""
    return tamanho / 4.0 if isinstance(peca, Junta) and peca.item is None else tamanho / 2.0


def desenhar(cena: QGraphicsScene, desenho: Desenho, t: Tradutor, cores: dict[int, str] | None = None,
             arranjo: dict[str, dict] | None = None, ao_mover: AoMover | None = None,
             ao_clicar: AoClicar | None = None, exibicao: Exibicao = Exibicao()) -> list[str]:
    """Põe o desenho na cena (que é limpa antes) e devolve os textos das cotas, na ordem. `cores`: a cor de cada
    componente de uma rota (a posição em core.geometria.rota.itens → a cor); o que não tem cor fica neutro.

    `arranjo` (core/geometria/arranjo.py): onde o usuário deixou os textos e as cotas que têm `ident`. Com `ao_mover`,
    esses textos e essas linhas de cota se arrastam com o mouse, e ao soltar `ao_mover(tipo, ident, valor)` recebe
    o novo lugar: ("rotulo", ident, (dx, dy) [m]) ou ("cota", ident, deslocamento [m]). `ao_clicar(ident)`: um clique num
    desses textos, sem arrastar (os números dos pontos quentes: core/cfd/desenho.py). `exibicao`: as cores de um `Mapa`."""
    cena.clear()
    tamanho = FRACAO_SETA * extensao(desenho)
    cores = cores or {}
    arranjo = arranjo or {}
    rotulos = arranjo.get("rotulos", {})
    distancias = arranjo.get("cotas", {})
    textos: list[str] = []
    raios = {peca.ponto: _raio_da_marca(peca, tamanho) for peca in desenho.pecas if isinstance(peca, (Junta, Marca))}
    for peca in desenho.pecas:
        if isinstance(peca, Tubo):
            cena.addLine(QLineF(ponto(peca.a), ponto(peca.b)), _caneta_cor(cores.get(peca.item, COR_NEUTRA),
                                                                           LARGURA_TUBO))
        elif isinstance(peca, Junta):
            c = ponto(peca.ponto)
            raio = _raio_da_marca(peca, tamanho)
            cor = cores.get(peca.item, COR_NEUTRA) if peca.item is not None else COR_NEUTRA
            cena.addEllipse(QRectF(c.x() - raio, c.y() - raio, 2 * raio, 2 * raio), _caneta_cor(COR_ROTULO),
                            QBrush(QColor(cor)))
        elif isinstance(peca, Rotulo):
            texto = t(peca.chave, **dict(peca.campos))
            automatico = list(peca.afastamento) if peca.afastamento != (0.0, 0.0) else None
            lugar = rotulos.get(peca.ident, automatico)   # o do usuário vale; senão, o automático do desenho
            if peca.ident and ao_mover is not None:
                item = _texto_movel(cena, texto, ponto(peca.ponto), COR_ROTULO, peca.ident, lugar, ao_mover,
                                    peca.encaixe, raios.get(peca.ponto, 0.0) if automatico is None else 0.0)
                item.ao_clicar = ao_clicar
            else:
                item = _texto(cena, texto, _com_deslocamento(ponto(peca.ponto), lugar), COR_ROTULO)
            if isinstance(t, Tradutor):
                _dica_exata(item, t.exato()(peca.chave, **dict(peca.campos)))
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
                            QBrush(QColor(FUNDOS.get(peca.estilo, COR_COMPONENTE))))
        elif isinstance(peca, Tracado):
            caminho = QPainterPath()
            for linha in peca.linhas:
                caminho.addPolygon(QPolygonF([ponto(p) for p in linha]))
            cena.addPath(caminho, caneta(peca.estilo))
        elif isinstance(peca, Mapa):
            mapa_cores.pintar(cena, peca, exibicao)
        elif isinstance(peca, EscalaCores):
            _escala_cores(cena, peca, t, cores_campo.de(exibicao))
        elif isinstance(peca, Seta):
            a, b = ponto(peca.a), ponto(peca.b)
            cena.addLine(QLineF(a, b), _caneta_cor(COR_SETA, 2.0))
            _ponta(cena, a, b, tamanho, COR_SETA)
        elif isinstance(peca, Marca):
            c = ponto(peca.ponto)
            raio = _raio_da_marca(peca, tamanho)
            cena.addEllipse(QRectF(c.x() - raio, c.y() - raio, 2 * raio, 2 * raio), _caneta_cor(ESTILOS["erosao"][0]),
                            QBrush(QColor(ESTILOS["erosao"][0])))
        elif isinstance(peca, Cota):
            if peca.ident:
                textos.append(_cota_movel(cena, peca, distancias.get(peca.ident, peca.deslocamento), tamanho, t,
                                          rotulos.get(peca.ident), ao_mover))
            else:
                textos.append(_cota(cena, peca, tamanho, t))
        elif isinstance(peca, CotaAngulo):
            textos.append(_cota_angulo(cena, peca, tamanho, t))
    return textos


class FaixaDeCores(QGraphicsRectItem):
    def __init__(self, caixa: QRectF, cores: cores_campo.Cores) -> None:
        super().__init__(caixa)
        self.cores = cores
        self.setPen(_caneta_cor(COR_ROTULO))

    def paint(self, pintor: QPainter, opcao: Any, widget: Any = None) -> None:
        self.cores.pintar_faixa(pintor, self.rect())
        super().paint(pintor, opcao, widget)


def _escala_cores(cena: QGraphicsScene, e: EscalaCores, t: Tradutor, cores: cores_campo.Cores) -> None:
    """A faixa de cores, com os números embaixo e a grandeza em cima."""
    a, b = ponto(e.a), ponto(e.b)
    caixa = QRectF(a.x(), a.y(), b.x() - a.x(), e.espessura * MM_POR_M)
    cena.addItem(FaixaDeCores(caixa, cores))
    for fracao, valor in cores.marcas(e.faixa):
        x = caixa.left() + fracao * caixa.width()
        cena.addLine(QLineF(x, caixa.bottom(), x, caixa.bottom() + caixa.height() / 4.0), _caneta_cor(COR_ROTULO))
        item = NumeroDaFaixa(t.numero(valor) if isinstance(t, Tradutor) else repr(valor))
        _por_texto(cena, item, QPointF(x, caixa.bottom()), COR_ROTULO)
        item.setTransform(QTransform.fromTranslate(-item.boundingRect().width() / 2.0, FOLGA_TEXTO_PX))
        _dica_exata(item, repr(valor))
    grandeza = e.nome or t(e.chave)
    nome = _texto(cena, f"{grandeza} [{e.unidade}]" if e.unidade else grandeza, QPointF(caixa.center().x(), caixa.top()), COR_ROTULO)
    nome.encaixar(encaixe((0.0, 1.0)))


def acertar_numeros(cena: QGraphicsScene, k: float) -> None:
    """Os textos com `k` px por unidade da cena: cada um fora da marca do seu ponto (TextoDoDesenho.acertar), e a faixa de cores. Deixa à vista só os números da faixa de cores que cabem lado a lado com `k` px por unidade da cena: todos, um sim e um não,
    ou os dois extremos. O tamanho do texto não muda com a escala, e o espaço entre eles, sim."""
    itens = cena.items()
    for item in itens:
        if isinstance(item, TextoDoDesenho) and item.raio:
            item.acertar(k)
    numeros = sorted((i for i in itens if isinstance(i, NumeroDaFaixa)), key=lambda i: i.x())
    ultimo = len(numeros) - 1

    def cabem(passo: int) -> bool:
        mostrados = numeros[::passo]
        return all((b.x() - a.x()) * k >= (a.boundingRect().width() + b.boundingRect().width()) / 2.0 + FOLGA_NUMEROS_PX
                   for a, b in zip(mostrados, mostrados[1:]))
    passo = next((p for p in range(1, ultimo) if ultimo % p == 0 and cabem(p)), max(ultimo, 1))
    for i, numero in enumerate(numeros):
        numero.setVisible(i % passo == 0)


def _encaixe_da_cota(cota: Cota, deslocamento: float) -> tuple[float, float]:
    """O dela ou, sem um, para fora: do lado para onde a linha se deslocou. Uma cota em cima do que mede (o D no meio do tubo) põe o texto à direita dela
    ou, na horizontal, por cima."""
    if cota.encaixe is not None:
        return cota.encaixe
    d = direcao(cota.a, cota.b)
    if d is None:
        return 0.0, 0.0
    nx, ny = esquerda(d)
    if deslocamento < 0.0 or (deslocamento == 0.0 and (nx < 0.0 or (nx == 0.0 and ny < 0.0))):
        nx, ny = -nx, -ny
    return encaixe((nx, ny))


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
    item = _texto(cena, texto, (a + b) / 2.0 if cota.texto is None else ponto(cota.texto), COR_COTA)
    # numa cota mais curta que as duas pontas dela, as setas saem da linha para os lados: o texto afasta-se da meia largura delas
    curta = comprimento * MM_POR_M < 2.0 * tamanho
    item.encaixar(_encaixe_da_cota(cota, cota.deslocamento), tamanho * math.sin(ABERTURA_PONTA) if curta else 0.0)
    _dica_exata(item, texto_cota_exato(cota.chave, cota.valor, cota.unidade, t))
    return texto


def _cota_angulo(cena: QGraphicsScene, cota: CotaAngulo, tamanho: float, t: Tradutor) -> str:
    r = cota.raio * MM_POR_M
    c = ponto(cota.vertice)
    cena.addPath(_arco(QRectF(c.x() - r, c.y() - r, 2 * r, 2 * r), cota.inicio, cota.fim), _caneta_cor(COR_COTA))
    meio = (cota.inicio + cota.fim) / 2.0
    texto = texto_cota(cota.chave, cota.valor, cota.unidade, t)
    onde = QPointF(c.x() + r * math.cos(meio), c.y() - r * math.sin(meio)) if cota.texto is None else ponto(cota.texto)
    item = _texto(cena, texto, onde, COR_COTA)
    item.encaixar(canto((math.cos(meio), math.sin(meio))) if cota.encaixe is None else cota.encaixe,      # para fora do arco
                  _raio_da_marca(Marca(cota.vertice), tamanho) if cota.texto == cota.vertice else 0.0)
    _dica_exata(item, texto_cota_exato(cota.chave, cota.valor, cota.unidade, t))
    return texto


# ---- os textos e as cotas que se arrastam (o arranjo, core/geometria/arranjo.py) -----------------------------
def _com_deslocamento(onde: QPointF, deslocamento: list[float] | None) -> QPointF:
    """O ponto da cena deslocado (dx, dy) [m] do papel (y para cima) — o lugar guardado de um texto."""
    if deslocamento is None:
        return QPointF(onde)
    return QPointF(onde.x() + deslocamento[0] * MM_POR_M, onde.y() - deslocamento[1] * MM_POR_M)


def _caneta_chamada() -> QPen:
    pen = QPen(QColor(COR_CHAMADA), 1.0, Qt.PenStyle.DashLine)
    pen.setCosmetic(True)
    return pen


class TextoMovel(TextoDoDesenho):
    """Um texto que o mouse arrasta, PRESO ao seu ponto (a âncora) por uma linha de chamada tracejada, que aparece
    quando o texto sai do lugar automático. Ao soltar (só se mudou de lugar), `ao_soltar(ident, (dx, dy))` recebe o
    deslocamento em metros do papel; `mover_ancora` leva o texto junto quando a âncora anda (o texto de uma cota).

    Com `ao_clicar`, apertar e soltar o botão esquerdo sem passar da distância de arraste do sistema é um CLIQUE: o texto
    volta ao lugar de onde saiu (a mão treme um ou dois pixels) e `ao_clicar(ident)` é chamado."""

    def __init__(self, texto: str, ancora: QPointF, cor: str, ident: str,
                 ao_soltar: Callable[[str, tuple[float, float]], None] | None,
                 encaixe: tuple[float, float] = (0.0, 0.0), raio: float = 0.0) -> None:
        super().__init__(texto)
        self.ancora = QPointF(ancora)
        self.ident = ident
        self.ao_soltar = ao_soltar
        self.ao_clicar: AoClicar | None = None
        self._ao_apertar = QPointF(ancora)
        self.chamada = QGraphicsLineItem()
        self.chamada.setPen(_caneta_chamada())
        self.chamada.setVisible(False)
        self.setBrush(QBrush(QColor(cor)))
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)
        self.encaixar(encaixe, raio)
        if ao_soltar is not None:
            self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
            self.setCursor(Qt.CursorShape.SizeAllCursor)

    def deslocamento(self) -> tuple[float, float]:
        d = self.pos() - self.ancora
        return (d.x() / MM_POR_M, -d.y() / MM_POR_M)

    def mover_ancora(self, nova: QPointF) -> None:
        d = self.pos() - self.ancora
        self.ancora = QPointF(nova)
        self.setPos(QPointF(nova.x() + d.x(), nova.y() + d.y()))
        self._chamada()

    def _chamada(self) -> None:
        d = self.pos() - self.ancora
        self.chamada.setLine(QLineF(self.ancora, self.pos()))
        self.chamada.setVisible(d.x() != 0.0 or d.y() != 0.0)

    def itemChange(self, mudanca: QGraphicsItem.GraphicsItemChange, valor: Any) -> Any:  # noqa: N802 (nome do Qt)
        if mudanca == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged:
            self._chamada()
        return super().itemChange(mudanca, valor)

    def mousePressEvent(self, evento: QGraphicsSceneMouseEvent) -> None:  # noqa: N802 (nome do Qt)
        self._ao_apertar = QPointF(self.pos())
        super().mousePressEvent(evento)

    def mouseReleaseEvent(self, evento: QGraphicsSceneMouseEvent) -> None:  # noqa: N802 (nome do Qt)
        super().mouseReleaseEvent(evento)
        if self.ao_clicar is not None and evento.button() == Qt.MouseButton.LeftButton:
            andou = evento.screenPos() - evento.buttonDownScreenPos(Qt.MouseButton.LeftButton)
            if andou.manhattanLength() < QApplication.startDragDistance():
                self.setPos(self._ao_apertar)
                self.ao_clicar(self.ident)
                return
        if self.ao_soltar is not None and self.pos() != self._ao_apertar:
            self.ao_soltar(self.ident, self.deslocamento())


def _texto_movel(cena: QGraphicsScene, texto: str, ancora: QPointF, cor: str, ident: str,
                 deslocamento: list[float] | None, ao_mover: AoMover | None,
                 encaixe: tuple[float, float] = (0.0, 0.0), raio: float = 0.0) -> TextoMovel:
    ao_soltar = (lambda i, d: ao_mover("rotulo", i, d)) if ao_mover is not None else None
    item = TextoMovel(texto, ancora, cor, ident, ao_soltar, encaixe, raio)
    cena.addItem(item.chamada)
    cena.addItem(item)
    item.setPos(_com_deslocamento(ancora, deslocamento))
    item._chamada()
    return item


class CotaMovel(QGraphicsLineItem):
    """A linha de uma cota que o mouse arrasta SÓ na perpendicular ao trecho: as pontas continuam presas às pontas do
    tubo pelas linhas de chamada da cota, e o texto anda junto (ele mesmo um TextoMovel preso ao meio da linha).
    Ao soltar (só se mudou), `ao_soltar(ident, deslocamento)` recebe a nova distância ao tubo [m], com o sinal de
    `Cota.deslocamento`. Um trecho que se projeta num ponto não tem perpendicular: a cota não se arrasta."""

    def __init__(self, cota: Cota, deslocamento: float, tamanho: float,
                 ao_soltar: Callable[[str, float], None] | None) -> None:
        ax, ay = cota.a
        bx, by = cota.b
        comprimento = math.hypot(bx - ax, by - ay)
        nx, ny = ((-(by - ay) / comprimento, (bx - ax) / comprimento) if comprimento > 0.0 else (0.0, 0.0))
        super().__init__(QLineF(ponto((ax + nx * deslocamento, ay + ny * deslocamento)),
                                ponto((bx + nx * deslocamento, by + ny * deslocamento))))
        self.ident = cota.ident
        self.ao_soltar = ao_soltar if comprimento > 0.0 else None
        self.inicial = deslocamento
        self.normal = QPointF(nx, -ny)   # a perpendicular na cena (o y da cena é invertido)
        self.tubo_a, self.tubo_b = ponto(cota.a), ponto(cota.b)
        self.largura_pega = tamanho      # a faixa em que o mouse pega a linha [mm da cena]
        self._ao_apertar = QPointF(0.0, 0.0)
        self.setPen(_caneta_cor(COR_COTA))
        a, b = self.line().p1(), self.line().p2()
        for de, para in ((b, a), (a, b)):  # as pontas de seta, filhas da linha: andam com ela
            angulo = math.atan2(para.y() - de.y(), para.x() - de.x())
            abertura = ABERTURA_PONTA
            p1 = QPointF(para.x() - tamanho * math.cos(angulo - abertura),
                         para.y() - tamanho * math.sin(angulo - abertura))
            p2 = QPointF(para.x() - tamanho * math.cos(angulo + abertura),
                         para.y() - tamanho * math.sin(angulo + abertura))
            ponta = QGraphicsPolygonItem(QPolygonF([para, p1, p2]), self)
            ponta.setPen(_caneta_cor(COR_COTA))
            ponta.setBrush(QBrush(QColor(COR_COTA)))
        self.chamada_a = QGraphicsLineItem()
        self.chamada_b = QGraphicsLineItem()
        for linha in (self.chamada_a, self.chamada_b):
            linha.setPen(_caneta_cor(COR_COTA))
        self.texto: TextoMovel | None = None
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)
        if self.ao_soltar is not None:
            self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
            self.setCursor(Qt.CursorShape.SizeAllCursor)

    def deslocamento(self) -> float:
        return self.inicial + QPointF.dotProduct(self.pos(), self.normal) / MM_POR_M

    def pontas(self) -> tuple[QPointF, QPointF]:
        return self.line().p1() + self.pos(), self.line().p2() + self.pos()

    def meio(self) -> QPointF:
        a, b = self.pontas()
        return QPointF((a.x() + b.x()) / 2.0, (a.y() + b.y()) / 2.0)

    def atualizar(self) -> None:
        a, b = self.pontas()
        self.chamada_a.setLine(QLineF(self.tubo_a, a))
        self.chamada_b.setLine(QLineF(self.tubo_b, b))
        fora = self.deslocamento() != 0.0
        self.chamada_a.setVisible(fora)
        self.chamada_b.setVisible(fora)
        if self.texto is not None:
            self.texto.mover_ancora(self.meio())

    def itemChange(self, mudanca: QGraphicsItem.GraphicsItemChange, valor: Any) -> Any:  # noqa: N802 (nome do Qt)
        if mudanca == QGraphicsItem.GraphicsItemChange.ItemPositionChange:
            passo = QPointF.dotProduct(valor, self.normal)  # só a componente perpendicular ao trecho
            return QPointF(self.normal.x() * passo, self.normal.y() * passo)
        if mudanca == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged:
            self.atualizar()
        return super().itemChange(mudanca, valor)

    def shape(self) -> QPainterPath:  # noqa: D102 — a faixa de pega, larga o bastante para o mouse
        caminho = QPainterPath(self.line().p1())
        caminho.lineTo(self.line().p2())
        tracador = QPainterPathStroker()
        tracador.setWidth(self.largura_pega)
        return tracador.createStroke(caminho)

    def boundingRect(self) -> QRectF:  # noqa: N802 (nome do Qt)
        return self.shape().boundingRect().united(super().boundingRect())

    def mousePressEvent(self, evento: QGraphicsSceneMouseEvent) -> None:  # noqa: N802 (nome do Qt)
        self._ao_apertar = QPointF(self.pos())
        super().mousePressEvent(evento)

    def mouseReleaseEvent(self, evento: QGraphicsSceneMouseEvent) -> None:  # noqa: N802 (nome do Qt)
        super().mouseReleaseEvent(evento)
        if self.ao_soltar is not None and self.pos() != self._ao_apertar:
            self.ao_soltar(self.ident, self.deslocamento())


def _cota_movel(cena: QGraphicsScene, cota: Cota, deslocamento: float, tamanho: float, t: Tradutor,
                deslocamento_texto: list[float] | None, ao_mover: AoMover | None) -> str:
    """A cota de um desenho com arranjo: a linha à distância guardada (ou a automática) e o texto no lugar guardado.
    Sem `ao_mover`, a mesma cota, parada (a exportação e a vista sem arranjo desenham igual)."""
    ao_soltar = (lambda i, d: ao_mover("cota", i, d)) if ao_mover is not None else None
    linha = CotaMovel(cota, deslocamento, tamanho, ao_soltar)
    cena.addItem(linha.chamada_a)
    cena.addItem(linha.chamada_b)
    cena.addItem(linha)
    texto = texto_cota(cota.chave, cota.valor, cota.unidade, t)
    linha.texto = _texto_movel(cena, texto, linha.meio(), COR_COTA, cota.ident, deslocamento_texto, ao_mover,
                               _encaixe_da_cota(cota, deslocamento))
    _dica_exata(linha.texto, texto_cota_exato(cota.chave, cota.valor, cota.unidade, t))
    linha.atualizar()
    return texto
