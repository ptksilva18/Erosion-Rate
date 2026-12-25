"""O zoom e o arraste do desenho 2D da aba Model ficam quando a vista muda de tamanho (DES-ZOOM-REDIMENSIONAR,
D-2026-12-19-8): enquanto a vista é a do ajuste inteiro, mudar de tamanho refaz o ajuste; depois da roda, do arraste
do fundo ou de uma tecla que rola, mudar de tamanho guarda o zoom e o ponto do centro; arrastar um texto não tira a
vista do ajuste; o «Fit view» volta a ele. Pelos gestos do Qt (QTest), na vista sozinha e na janela principal."""
from __future__ import annotations

import pytest
from PyQt6.QtCore import QPoint, QPointF, QRectF, Qt
from PyQt6.QtGui import QTransform, QWheelEvent
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QGraphicsItem, QGraphicsRectItem, QGraphicsScene, QGraphicsSimpleTextItem

from gui.desenhos.vista_modelo import FATOR_ZOOM, VistaDesenho
from tests.unit.test_janela_graficos import EXEMPLO, _calcular_pela_tela


def _roda(vista: VistaDesenho, passos: int) -> None:
    centro = QPointF(vista.viewport().rect().center())
    evento = QWheelEvent(centro, QPointF(vista.viewport().mapToGlobal(centro.toPoint())), QPoint(0, 0),
                         QPoint(0, 120 * passos), Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier,
                         Qt.ScrollPhase.NoScrollPhase, False)
    vista.wheelEvent(evento)


def _centro_na_cena(vista: VistaDesenho) -> QPointF:
    return vista.mapToScene(vista.viewport().rect().center())


def _vista(qapp) -> tuple[VistaDesenho, QGraphicsSimpleTextItem]:
    cena = QGraphicsScene()
    cena.addItem(QGraphicsRectItem(0.0, 0.0, 100.0, 50.0))
    texto = QGraphicsSimpleTextItem("texto")
    texto.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
    texto.setPos(40.0, 20.0)
    cena.addItem(texto)
    vista = VistaDesenho(cena)
    vista._cena = cena   # a vista não guarda a cena: o teste a segura viva
    vista.resize(400, 300)
    vista.show()
    qapp.processEvents()
    vista.ajustar()
    qapp.processEvents()
    return vista, texto


def test_ajustada_acompanha_o_tamanho(qapp):
    vista, _texto = _vista(qapp)
    assert vista.ajustada
    escala = vista.transform().m11()
    vista.resize(800, 600)
    qapp.processEvents()
    print("ajustada:", escala, "→", vista.transform().m11())
    assert vista.ajustada and vista.transform().m11() > escala   # o ajuste refeito no tamanho novo
    vista.close()


def test_zoom_da_roda_fica_ao_mudar_de_tamanho(qapp):
    vista, _texto = _vista(qapp)
    escala = vista.transform().m11()
    _roda(vista, 2)
    assert not vista.ajustada
    assert abs(vista.transform().m11() - escala * FATOR_ZOOM ** 2) <= 1e-12 * escala * FATOR_ZOOM ** 2
    zoom = vista.transform()
    centro = _centro_na_cena(vista)
    vista.resize(700, 500)
    qapp.processEvents()
    depois = _centro_na_cena(vista)
    print("zoom:", zoom.m11(), "→", vista.transform().m11(), "· centro", centro, "→", depois)
    assert vista.transform() == zoom                                  # o zoom ficou
    assert abs(depois.x() - centro.x()) <= 1.0 / zoom.m11() and abs(depois.y() - centro.y()) <= 1.0 / zoom.m11()
    # «Fit view»: de volta ao ajuste inteiro, e o tamanho volta a refazê-lo
    vista.ajustar()
    assert vista.ajustada
    escala = vista.transform().m11()
    vista.resize(400, 300)
    qapp.processEvents()
    assert vista.transform().m11() < escala
    vista.close()


def test_arraste_do_fundo_fica_e_o_do_texto_nao_conta(qapp):
    vista, texto = _vista(qapp)
    _roda(vista, 3)   # com zoom, a vista tem para onde rolar
    vista.ajustar()
    _roda(vista, 3)
    vista.ajustada = True   # o estado de antes do arraste: só o arraste decide abaixo
    # o texto arrastado: a vista não se move, continua ajustada
    ponto = vista.mapFromScene(texto.sceneBoundingRect().center())
    antes = vista._posicao()
    QTest.mousePress(vista.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, ponto)
    QTest.mouseMove(vista.viewport(), ponto + QPoint(30, 20))
    QTest.mouseRelease(vista.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier,
                       ponto + QPoint(30, 20))
    qapp.processEvents()
    print("texto em", texto.pos(), "· vista", antes[:2], "→", vista._posicao()[:2])
    assert texto.pos() != QPointF(40.0, 20.0) and vista._posicao() == antes and vista.ajustada
    # o fundo arrastado: a vista se move e deixa de estar ajustada; mudar de tamanho guarda o zoom
    fundo = QPoint(5, 5)
    assert vista.itemAt(fundo) is None
    QTest.mousePress(vista.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, fundo)
    QTest.mouseMove(vista.viewport(), fundo + QPoint(60, 40))
    QTest.mouseRelease(vista.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier,
                       fundo + QPoint(60, 40))
    qapp.processEvents()
    print("fundo: vista", antes[:2], "→", vista._posicao()[:2])
    assert vista._posicao()[:2] != antes[:2] and not vista.ajustada
    zoom = vista.transform()
    vista.resize(600, 450)
    qapp.processEvents()
    assert vista.transform() == zoom
    vista.close()


def test_tecla_que_rola_conta_como_gesto(qapp):
    vista, _texto = _vista(qapp)
    _roda(vista, 3)
    vista.ajustada = True
    QTest.keyClick(vista, Qt.Key.Key_Right)
    QTest.keyClick(vista, Qt.Key.Key_Down)
    qapp.processEvents()
    assert not vista.ajustada
    vista.close()


def test_zoom_fica_na_janela_principal(janela_principal, qapp):
    """A janela real: o desenho da curva com zoom, a janela muda de tamanho, o zoom fica; Fit view refaz."""
    j = janela_principal
    _calcular_pela_tela(j, qapp, EXEMPLO)
    j.abas_centrais.setCurrentIndex(0)
    qapp.processEvents()
    vista = j.vista_modelo.vista
    assert vista.ajustada
    _roda(vista, 2)
    zoom = vista.transform()
    tamanho = vista.size()
    j.resize(j.width() - 120, j.height() - 80)
    qapp.processEvents()
    print("vista:", tamanho, "→", vista.size(), "· zoom", zoom.m11(), "→", vista.transform().m11())
    assert vista.size() != tamanho                     # a vista mudou de tamanho mesmo
    assert vista.transform() == zoom
    j.vista_modelo.botao_ajustar.click()
    assert vista.ajustada and vista.transform() != zoom


def _com_textos(qapp, lado: float, textos: list[tuple[float, float, str]]) -> VistaDesenho:
    """Um desenho de `lado` × `lado`/4 e textos do tamanho da tela, cada um com o canto de cima num ponto dele, e o último à esquerda do dele."""
    cena = QGraphicsScene()
    cena.addItem(QGraphicsRectItem(0.0, 0.0, lado, lado / 4.0))
    for x, y, escrito in textos:
        texto = QGraphicsSimpleTextItem(escrito)
        texto.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations, True)
        texto.setPos(x, y)
        cena.addItem(texto)
    texto.setTransform(QTransform.fromTranslate(-texto.boundingRect().width(), 0.0))
    vista = VistaDesenho(cena)
    vista._cena = cena
    vista.resize(900, 420)
    vista.show()
    qapp.processEvents()
    vista.ajustar()
    return vista


def _na_tela(vista: VistaDesenho) -> QRectF:
    """O retângulo que o desenho e os textos ocupam [px]."""
    caixa = QRectF()
    for item in vista.scene().items():
        if item.flags() & QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations:
            r = item.transform().mapRect(item.boundingRect())
            caixa = caixa.united(r.translated(QPointF(vista.mapFromScene(item.pos()))))
        else:
            caixa = caixa.united(QRectF(vista.mapFromScene(item.sceneBoundingRect()).boundingRect()))
    return caixa


@pytest.mark.parametrize("lado", [40.0, 400.0, 40000.0])
def test_o_ajuste_conta_os_textos_do_tamanho_que_eles_tem(qapp, lado):
    """Um desenho pequeno, com um dedo de largura, ou um riser de quilômetros: o ajuste enche a mesma parte da vista, e nenhum texto sai dela."""
    vista = _com_textos(qapp, lado, [(lado, 0.0, "um nome comprido à direita"), (0.0, lado / 8.0, "à esquerda")])
    caixa, janela = _na_tela(vista), QRectF(vista.viewport().rect())
    print(lado, "escala", vista.transform().m11(), "caixa", caixa, "janela", janela)
    assert janela.adjusted(-2.0, -2.0, 2.0, 2.0).contains(caixa)
    assert max(caixa.width() / janela.width(), caixa.height() / janela.height()) > 0.8          # a folga em volta é de 8 % de cada lado
    assert abs(caixa.center().x() - janela.center().x()) < 4.0
    vista.close()


def test_textos_maiores_que_a_vista_nao_somem_com_o_desenho(qapp):
    vista = _com_textos(qapp, 100.0, [(100.0, 0.0, "um texto que não cabe em janela nenhuma " * 8), (0.0, 0.0, "x")])
    assert 100.0 * vista.transform().m11() > 0.2 * vista.viewport().width()
    vista.close()
