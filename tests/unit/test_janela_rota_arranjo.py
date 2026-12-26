"""O DESENHO DA ROTA PELA TELA, os pedidos do dono no roteiro da fase 3: «definir entrada e saída da tubulação, além
disso, ser possível arrastar com mouse, alterar posição dos textos, dimensões de forma bem dinâmica, mas sempre
atrelado ao ponto para não ficar bagunçado».

A régua usa a janela principal real e o MOUSE de verdade (QTest no viewport da aba Model): arrasta o número de um
nó, o texto de uma cota e a linha de uma cota, e confere que cada um ficou preso ao seu ponto (a linha de chamada
vai da âncora ao texto; a linha de cota só anda na perpendicular do tubo e as pontas continuam nas pontas do tubo),
que o arranjo foi à análise sem mexer nas entradas nem no cálculo, que volta igual do arquivo, e que Reset layout
devolve tudo ao lugar automático. Também: a entrada e a saída marcadas, o botão que inverte o sentido e o arraste
do fundo, que move a vista mesmo com o desenho inteiro à vista."""
from __future__ import annotations

import math

import pytest
from PyQt6.QtCore import QPoint, QPointF, Qt
from PyQt6.QtTest import QTest

from core import analises as an
from gui.desenhos.cena import CotaMovel, TextoMovel
from tests.unit.test_janela_rota import BASE, NOS, _abrir_rota, _nova_erosao


def _rota_calculada(j, qapp):
    base = _nova_erosao(j, qapp, BASE)
    dialogo = _abrir_rota(j, qapp)
    dialogo.nos.definir(NOS)
    dialogo.botao_calcular.click()
    qapp.processEvents()
    dialogo.accept()
    qapp.processEvents()
    rota = j.analise(dialogo.id_analise)
    j.abas_centrais.setCurrentIndex(0)
    qapp.processEvents()
    return base, rota


def _textos(vista) -> dict[str, TextoMovel]:
    return {i.ident: i for i in vista.cena.items() if isinstance(i, TextoMovel)}


def _cotas(vista) -> dict[str, CotaMovel]:
    return {i.ident: i for i in vista.cena.items() if isinstance(i, CotaMovel)}


def _arrastar(qapp, viewport, de: QPoint, para: QPoint) -> None:
    """O gesto do mouse: apertar, andar em passos, soltar (o botão esquerdo)."""
    QTest.mousePress(viewport, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, de)
    passos = 8
    for k in range(1, passos + 1):
        meio = QPoint(de.x() + (para.x() - de.x()) * k // passos, de.y() + (para.y() - de.y()) * k // passos)
        QTest.mouseMove(viewport, meio)
        qapp.processEvents()
    QTest.mouseRelease(viewport, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, para)
    qapp.processEvents()


def _centro_do_texto(vista, item: TextoMovel) -> QPoint:
    """O meio do texto no viewport, onde o usuário clica: a caixa dele levada à tela pela transformação do próprio item,
    com o afastamento do ponto (TextoDoDesenho.encaixar) e sem a escala da vista. Somar meia caixa à posição do item esquecia o
    afastamento: com a fonte de verdade do Windows o «2» tem 6 px e o clique caía fora dele (BUGS.md §32)."""
    meio = item.deviceTransform(vista.vista.viewportTransform()).map(item.boundingRect().center())
    return meio.toPoint()


def test_entrada_e_saida_marcadas(janela_principal, qapp):
    j = janela_principal
    _rota_calculada(j, qapp)
    textos = _textos(j.vista_modelo)
    assert textos["no:1"].text() == "1 (inlet)" and textos["no:4"].text() == "4 (outlet)"
    assert [textos[f"no:{n}"].text() for n in (2, 3)] == ["2", "3"]
    assert all(not i.chamada.isVisible() for i in textos.values())  # tudo no lugar automático, sem chamada
    assert j.vista_modelo.botao_restaurar.isVisible() and not j.vista_modelo.botao_restaurar.isEnabled()


def test_arrastar_o_numero_do_no_preso_ao_ponto(janela_principal, qapp, tmp_path):
    j = janela_principal
    _base, rota = _rota_calculada(j, qapp)
    calculo = j.calculos[rota.id]
    entradas = rota.entradas
    assert j._gravar(tmp_path / "antes.json") and not j.isWindowModified()
    vista = j.vista_modelo
    texto = _textos(vista)["no:2"]
    ancora = QPointF(texto.ancora)
    de = _centro_do_texto(vista, texto)
    _arrastar(qapp, vista.vista.viewport(), de, QPoint(de.x() + 60, de.y() + 40))
    texto = _textos(vista)["no:2"]          # o desenho NÃO se refez: é o mesmo item
    dx, dy = texto.deslocamento()
    print("deslocamento do texto do nó 2 [m]:", (dx, dy))
    assert dx > 0.0 and dy < 0.0             # para a direita e para baixo (o y do papel sobe)
    assert texto.ancora == ancora            # a âncora é o nó: não anda
    linha = texto.chamada.line()
    assert texto.chamada.isVisible() and linha.p1() == ancora and linha.p2() == texto.pos()
    # o arranjo foi à análise; as entradas e o cálculo, intactos; o * do título acompanha
    assert rota.desenho == {"rotulos": {"no:2": [dx, dy]}}
    assert rota.entradas is entradas and j.calculos[rota.id] is calculo
    assert j.estado(rota) == an.CALCULADA and j.isWindowModified()
    assert vista.botao_restaurar.isEnabled()
    # um clique sem arrastar não muda nada
    antes = dict(rota.desenho)
    centro = _centro_do_texto(vista, texto)
    QTest.mouseClick(vista.vista.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, centro)
    qapp.processEvents()
    assert rota.desenho == antes
    # a troca de língua refaz o desenho com o texto no lugar deixado (e a entrada e a saída na língua nova)
    j.definir_idioma("pt")
    qapp.processEvents()
    textos = _textos(j.vista_modelo)
    assert textos["no:2"].deslocamento() == pytest.approx((dx, dy), rel=1.0e-12, abs=1.0e-15)
    assert textos["no:1"].text() == "1 (entrada)" and textos["no:4"].text() == "4 (saída)"
    assert rota.desenho == antes
    j.definir_idioma("en")
    qapp.processEvents()


def test_arrastar_a_linha_de_cota_so_na_perpendicular(janela_principal, qapp):
    j = janela_principal
    _base, rota = _rota_calculada(j, qapp)
    vista = j.vista_modelo
    cota = _cotas(vista)["cota:1-2"]
    inicial = cota.deslocamento()
    texto = _textos(vista)["cota:1-2"]
    assert texto.ancora == cota.meio()
    # pega a linha a um quarto do comprimento (no meio fica o texto, que se arrasta sozinho)
    a, b = cota.pontas()
    pega = vista.vista.mapFromScene(QPointF(a.x() + 0.25 * (b.x() - a.x()), a.y() + 0.25 * (b.y() - a.y())))
    assert vista.vista.itemAt(pega) is cota
    # o mouse anda na diagonal: a linha só pode andar na perpendicular do tubo
    _arrastar(qapp, vista.vista.viewport(), pega, QPoint(pega.x() + 25, pega.y() + 45))
    cota = _cotas(vista)["cota:1-2"]
    novo = cota.deslocamento()
    print("distância da cota 1-2 ao tubo [m]: antes", inicial, "depois", novo)
    assert novo != inicial
    pos = cota.pos()
    tangente = QPointF(-cota.normal.y(), cota.normal.x())
    assert abs(QPointF.dotProduct(pos, tangente)) <= 1.0e-9 * math.hypot(pos.x(), pos.y())
    # as pontas da cota presas às pontas do tubo pelas linhas de chamada; o texto andou junto
    a, b = cota.pontas()
    assert cota.chamada_a.line().p1() == cota.tubo_a and cota.chamada_a.line().p2() == a
    assert cota.chamada_b.line().p1() == cota.tubo_b and cota.chamada_b.line().p2() == b
    assert _textos(vista)["cota:1-2"].ancora == cota.meio()
    assert rota.desenho == {"cotas": {"cota:1-2": novo}}
    assert j.estado(rota) == an.CALCULADA


def test_arranjo_volta_do_arquivo_e_reset(janela_principal, qapp, tmp_path):
    j = janela_principal
    _base, rota = _rota_calculada(j, qapp)
    vista = j.vista_modelo
    texto = _textos(vista)["cota:2-3"]
    de = _centro_do_texto(vista, texto)
    _arrastar(qapp, vista.vista.viewport(), de, QPoint(de.x() - 50, de.y() + 30))
    guardado = rota.desenho
    assert set(guardado) == {"rotulos"} and set(guardado["rotulos"]) == {"cota:2-3"}
    caminho = tmp_path / "rota.json"
    assert j._gravar(caminho)
    j.abrir_arquivo(caminho)
    qapp.processEvents()
    lida = j.projeto.analises[1]
    assert lida.desenho == guardado
    j.selecionar(lida.id)
    qapp.processEvents()
    texto = _textos(j.vista_modelo)["cota:2-3"]
    assert texto.deslocamento() == pytest.approx(tuple(guardado["rotulos"]["cota:2-3"]), rel=1.0e-12, abs=1.0e-15)
    assert texto.chamada.isVisible()
    # Reset layout: o arranjo vazio, tudo no lugar automático, e o botão apagado
    j.vista_modelo.botao_restaurar.click()
    qapp.processEvents()
    assert lida.desenho == {} and "desenho" not in lida.para_dict()
    textos = _textos(j.vista_modelo)
    assert all(i.deslocamento() == (0.0, 0.0) and not i.chamada.isVisible() for i in textos.values())
    assert not j.vista_modelo.botao_restaurar.isEnabled()


def test_inverter_o_sentido(janela_principal, qapp):
    j = janela_principal
    _nova_erosao(j, qapp, BASE)
    dialogo = _abrir_rota(j, qapp)
    dialogo.nos.definir(NOS)
    dialogo.nos.tabela.item(2, 0).setText("12,5")  # uma célula ainda errada também vai junto, como está
    dialogo.nos.botao_inverter.click()
    tabela = dialogo.nos.tabela
    assert [tabela.item(i, 0).text() for i in range(4)] == ["12.5", "12,5", "12.5", "0.0"]
    assert [dialogo.nos.caixa(i).currentData() for i in range(4)] == ["", "te_cego", "curva", "sonda"]
    assert [tabela.item(i, 4).text() for i in range(4)] == ["", "", "1.5", ""]
    editavel = [bool(tabela.item(i, 4).flags() & Qt.ItemFlag.ItemIsEditable) for i in range(4)]
    assert editavel == [False, False, True, False]
    tabela.item(1, 0).setText("12.5")
    assert dialogo.ler()["nos"] == list(reversed(NOS))
    dialogo.nos.botao_inverter.click()
    assert dialogo.ler()["nos"] == NOS                # duas vezes = o original


def test_arrastar_o_fundo_move_a_vista(janela_principal, qapp):
    j = janela_principal
    _rota_calculada(j, qapp)
    vista = j.vista_modelo.vista
    barra_h, barra_v = vista.horizontalScrollBar(), vista.verticalScrollBar()
    # com o desenho inteiro à vista, ainda há para onde ir (a faixa das barras não é vazia)
    assert barra_h.maximum() > barra_h.minimum() and barra_v.maximum() > barra_v.minimum()
    antes = (barra_h.value(), barra_v.value())
    canto = QPoint(8, 8)  # o canto do viewport: fundo, sem texto nem cota
    assert vista.itemAt(canto) is None
    _arrastar(qapp, vista.viewport(), canto, QPoint(108, 58))
    assert (barra_h.value(), barra_v.value()) != antes
