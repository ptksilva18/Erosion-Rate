"""OS TEXTOS DO DESENHO 2D QUE NÃO SE COBREM (BUGS.md §53; fecha DES-ROTA-NUMEROS), na janela principal real com o projeto de exemplo: a rota e o riser
no lugar automático, sem o usuário arrastar nada; o lado livre de cada ponto; o texto no SVG do tamanho da tela; e a legenda, que não toma o lugar do
desenho numa tela pequena."""
from __future__ import annotations

import math
import re

import pytest
from PyQt6.QtCore import QLineF, QPointF, QRectF
from PyQt6.QtGui import QFontMetricsF, QPainterPath
from PyQt6.QtWidgets import QGraphicsEllipseItem, QGraphicsLineItem, QGraphicsPathItem, QGraphicsPolygonItem

from core import analises as an
from core.dnv.caso import Caso
from core.geometria.lado_livre import canto, direcao, encaixe, lado_livre, sem_sobrepor
from core.geometria.primitivas import Cota
from gui.desenhos.cena import CONTORNO_PX, FOLGA_TEXTO_PX, LARGURA_TUBO, TextoDoDesenho, _encaixe_da_cota, acertar_numeros
from gui.desenhos.vista_modelo import FRACAO_LEGENDA, MINIMO_LEGENDA, VistaModelo
from idiomas import Tradutor


def _do_exemplo(j, qapp, tipo: str):
    j.resize(1920, 1040)
    j.abrir_exemplo()
    j.selecionar(next(a.id for a in j.projeto.analises if a.tipo == tipo))
    j.recalcular_analise()
    j.abas_centrais.setCurrentIndex(0)
    qapp.processEvents()
    return j.vista_modelo


def _caixas(vista) -> dict[str, QRectF]:
    """A caixa de cada texto na tela [px], sem o contorno."""
    para_a_tela = vista.vista.viewportTransform()
    return {i.text(): i.deviceTransform(para_a_tela).mapRect(i.caixa_do_texto()) for i in vista.cena.items() if isinstance(i, TextoDoDesenho)}


def _tubos(vista) -> list[QLineF]:
    para_a_tela = vista.vista.viewportTransform()
    return [para_a_tela.map(i.line()) for i in vista.cena.items() if isinstance(i, QGraphicsLineItem) and i.pen().widthF() == LARGURA_TUBO]


def _corta(linha: QLineF, caixa: QRectF) -> bool:
    if caixa.contains(linha.p1()) or caixa.contains(linha.p2()):
        return True
    cantos = [caixa.topLeft(), caixa.topRight(), caixa.bottomRight(), caixa.bottomLeft()]
    return any(linha.intersects(QLineF(a, b))[0] == QLineF.IntersectionType.BoundedIntersection for a, b in zip(cantos, cantos[1:] + cantos[:1]))


@pytest.mark.parametrize("tipo, quantos", [(an.TIPO_ROTA, 6 + 5 + 3), (an.TIPO_RISER, 4)])
def test_nenhum_texto_por_cima_de_outro_nem_do_tubo(janela_principal, qapp, tipo, quantos):
    """Os nós, as cotas e os eixos da rota; o topo, o TDP, a altura e a distância do riser."""
    vista = _do_exemplo(janela_principal, qapp, tipo)
    caixas, tubos = _caixas(vista), _tubos(vista)
    assert len(caixas) == quantos and tubos, sorted(caixas)
    nomes = list(caixas)
    assert [(a, b) for i, a in enumerate(nomes) for b in nomes[i + 1:] if caixas[a].intersects(caixas[b])] == []
    assert [nome for nome, caixa in caixas.items() if any(_corta(tubo, caixa) for tubo in tubos)] == []


def _linhas(vista) -> list[QLineF]:
    """Todos os traços do desenho na tela: as paredes, os eixos, as trajetórias e as linhas e as setas das cotas; um arco ou uma marca, pelas cordas."""
    para_a_tela, linhas = vista.vista.viewportTransform(), []
    for item in vista.cena.items():
        if isinstance(item, QGraphicsLineItem):
            linhas.append(para_a_tela.map(item.line()))
        elif isinstance(item, (QGraphicsPathItem, QGraphicsPolygonItem, QGraphicsEllipseItem)):
            caminho = QPainterPath()
            if isinstance(item, QGraphicsPathItem):
                caminho = item.path()
            elif isinstance(item, QGraphicsPolygonItem):
                caminho.addPolygon(item.polygon())
                caminho.closeSubpath()
            else:
                caminho.addEllipse(item.rect())
            caminho = para_a_tela.map(item.sceneTransform().map(caminho))
            pontos = [caminho.pointAtPercent(k / 200.0) for k in range(201)]
            linhas += [QLineF(a, b) for a, b in zip(pontos, pontos[1:])]
    return linhas


@pytest.mark.parametrize("largura, altura", [(1040, 720), (760, 520), (2600, 1900)])
@pytest.mark.parametrize("componente", ["curva", "te_cego", "reducao", "tubo_reto", "solda_face", "solda_jusante", "sonda", "flexivel", "choke_galeria"])
def test_o_texto_de_um_componente_em_lugar_vazio(qapp, componente, largura, altura):
    """Nenhum traço passa por baixo de um texto e nenhum texto cobre outro: o R·D caía sobre a parede de dentro da curva, e num duto flexível, que é
    fino no desenho, o D e o α escreviam-se por cima das duas paredes."""
    vista = VistaModelo(Tradutor("en", 3))
    vista.resize(largura, altura)
    vista.show()
    vista.mostrar(Caso.de_dict({"componente": componente}))
    qapp.processEvents()
    caixas, linhas = _caixas(vista), _linhas(vista)
    assert caixas and len(linhas) >= 5
    nomes = list(caixas)
    assert [(a, b) for i, a in enumerate(nomes) for b in nomes[i + 1:] if caixas[a].intersects(caixas[b])] == []
    assert [nome for nome, caixa in caixas.items() if any(_corta(linha, caixa) for linha in linhas)] == []


def test_o_contorno_cobre_a_linha_que_passa_por_baixo_do_texto(qapp):
    """À volta das letras, a cor do fundo: sem o contorno, a linha encostava nelas."""
    from PyQt6.QtGui import QColor, QImage, QPainter, QPen
    from PyQt6.QtWidgets import QGraphicsScene, QGraphicsSimpleTextItem

    def vermelhos(texto: QGraphicsSimpleTextItem) -> int:
        cena = QGraphicsScene()
        linha = cena.addLine(QLineF(-20.0, 8.0, 120.0, 8.0), QPen(QColor("red"), 1.0))
        linha.setZValue(0.0)
        cena.addItem(texto)
        imagem = QImage(140, 30, QImage.Format.Format_RGB32)
        imagem.fill(QColor("white"))
        pintor = QPainter(imagem)
        cena.render(pintor, QRectF(0, 0, 140, 30), QRectF(-20, 0, 140, 30))
        pintor.end()
        return sum(imagem.pixelColor(x, y) == QColor("red") for x in range(140) for y in range(30))

    # as letras sozinhas tapam a linha só onde passam por ela; com o contorno, também à volta
    assert 0 < vermelhos(TextoDoDesenho("D = 0.100 m")) < vermelhos(QGraphicsSimpleTextItem("D = 0.100 m"))


def test_o_texto_do_svg_tem_o_tamanho_da_tela(janela_principal, qapp, tmp_path):
    """O QSvgGenerator supõe 72 pontos por polegada: o texto saía a 3/4 do tamanho, e o contorno, que é um caminho, no tamanho certo."""
    vista = _do_exemplo(janela_principal, qapp, an.TIPO_ROTA)
    vista.exportar(tmp_path / "rota.svg")
    texto = (tmp_path / "rota.svg").read_text(encoding="utf-8")
    fonte = next(i.font() for i in vista.cena.items() if isinstance(i, TextoDoDesenho))
    assert {float(v) for v in re.findall(r'<text[^>]*font-size="([^"]*)"', texto)} == {fonte.pointSizeF() * 96.0 / 72.0}
    assert texto.count("L = 10.000 m") == 1                          # o contorno não repete o texto
    assert "vector-effect" not in texto


def test_o_lado_livre():
    """A direção mais longe das linhas; o empate, a primeira a partir da direita; uma linha de comprimento zero não conta."""
    direita, cima, esquerda_, baixo = (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0), (0.0, -1.0)
    assert lado_livre([]) == direita == lado_livre([None])
    assert lado_livre([direita]) == pytest.approx(esquerda_)
    assert lado_livre([cima, esquerda_, baixo]) == pytest.approx(direita)
    assert lado_livre([direita, cima]) == pytest.approx((math.cos(math.radians(225.0)), math.sin(math.radians(225.0))))
    assert direcao((1.0, 1.0), (1.0, 1.0)) is None and direcao((0.0, 0.0), (0.0, 3.0)) == cima
    assert (encaixe(direita), encaixe(esquerda_), encaixe(cima), encaixe(baixo)) == ((0.0, 0.5), (1.0, 0.5), (0.5, 1.0), (0.5, 0.0))
    assert [canto(lado) for lado in ((0.6, 0.8), (-0.6, 0.8), (0.6, -0.8), (-0.6, -0.8))] == [(0.0, 1.0), (1.0, 1.0), (0.0, 0.0), (1.0, 0.0)]


def test_a_cota_poe_o_texto_do_lado_de_fora():
    """Do lado para onde a linha se deslocou; em cima do que mede, à direita ou por cima; a que traz o seu encaixe fica com ele."""
    def de(a, b, deslocamento, **outros) -> tuple[float, float]:
        return _encaixe_da_cota(Cota(a, b, deslocamento, "des.cota.l", 1.0, "m", **outros), deslocamento)

    assert de((0.0, 0.0), (0.0, 1.0), 0.1) == (1.0, 0.5) and de((0.0, 0.0), (0.0, 1.0), -0.1) == (0.0, 0.5)
    assert de((0.0, 0.0), (0.0, 1.0), 0.0) == (0.0, 0.5) == de((0.0, 1.0), (0.0, 0.0), 0.0)
    assert de((0.0, 0.0), (1.0, 0.0), 0.0) == (0.5, 1.0) == de((1.0, 0.0), (0.0, 0.0), 0.0)
    assert de((0.0, 0.0), (1.0, 0.0), -0.1) == (0.5, 0.0)
    assert de((0.0, 0.0), (1.0, 0.0), -0.1, encaixe=(0.25, 0.75)) == (0.25, 0.75)
    assert de((1.0, 1.0), (1.0, 1.0), 0.1) == (0.0, 0.0)


def test_sem_sobrepor():
    """O preferido quando está livre; senão o primeiro livre; e, sem nenhum livre, o que cobre menos."""
    a, b = (0.0, 0.0, 10.0, 10.0), (20.0, 0.0, 30.0, 10.0)
    assert sem_sobrepor([]) == [] and sem_sobrepor([[a, b], [a, b]]) == [0, 1]
    assert sem_sobrepor([[a], [b], [(5.0, 0.0, 15.0, 10.0), (18.0, 0.0, 22.0, 10.0)]]) == [0, 0, 1]
    assert sem_sobrepor([[a], [(10.0, 0.0, 20.0, 10.0), b]]) == [0, 0]     # encostadas não se cobrem


def test_a_caixa_do_texto_nao_conta_o_contorno(qapp):
    item = TextoDoDesenho("L = 1 m")
    assert item.boundingRect() == item.caixa_do_texto().adjusted(-CONTORNO_PX, -CONTORNO_PX, CONTORNO_PX, CONTORNO_PX)
    item.encaixar((1.0, 0.5))
    na_tela = item.transform().mapRect(item.caixa_do_texto())
    assert na_tela.right() == pytest.approx(-FOLGA_TEXTO_PX) and na_tela.center().y() == pytest.approx(0.0)
    assert item.transform().map(QPointF(0.0, 0.0)).x() < -QFontMetricsF(item.font()).horizontalAdvance("L = 1 m")


@pytest.mark.parametrize("escala", (0.5, 1.0, 4.0))
def test_o_numero_do_no_fora_do_circulo_dele_em_qualquer_escala(janela_principal, qapp, escala):
    """O círculo de um nó cresce com a escala e o texto não: na folha exportada, maior que a vista, o círculo cobria o número."""
    from PyQt6.QtWidgets import QGraphicsEllipseItem

    vista = _do_exemplo(janela_principal, qapp, an.TIPO_ROTA)
    k = vista.vista.transform().m11() * escala
    acertar_numeros(vista.cena, k)
    textos = [i for i in vista.cena.items() if isinstance(i, TextoDoDesenho) and i.raio]
    circulos = [i.sceneBoundingRect() for i in vista.cena.items() if isinstance(i, QGraphicsEllipseItem)]
    assert len(textos) == 6 and len(circulos) >= 6
    for texto in textos:
        caixa = texto.transform().mapRect(texto.caixa_do_texto()).translated(texto.pos() * k)
        for c in circulos:
            centro, raio = c.center() * k, c.width() * k / 2.0
            dx = max(caixa.left() - centro.x(), 0.0, centro.x() - caixa.right())
            dy = max(caixa.top() - centro.y(), 0.0, centro.y() - caixa.bottom())
            assert math.hypot(dx, dy) >= raio, (texto.text(), k)


@pytest.mark.parametrize("altura", (700, 1040, 1400))
def test_a_legenda_deixa_o_lugar_do_desenho(janela_principal, qapp, altura):
    """A rota tem uma linha por componente: a legenda rola a partir de FRACAO_LEGENDA do painel, e segue o tamanho da janela."""
    vista = _do_exemplo(janela_principal, qapp, an.TIPO_ROTA)
    janela_principal.resize(1600, altura)
    qapp.processEvents()
    assert MINIMO_LEGENDA <= vista.legenda.height() <= max(MINIMO_LEGENDA, FRACAO_LEGENDA * vista.height())
    if altura >= 1040:
        assert vista.vista.height() > vista.legenda.height()
