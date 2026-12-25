"""O mouse, o teclado, a tríade e os comandos da vista 3D (gui/vista3d/), sem OpenGL: os eventos vão a um QWidget vazio e lê-se a câmera."""
from __future__ import annotations

import math

import numpy as np
import pytest
from PyQt6.QtCore import QEvent, QPoint, QPointF, QSettings, Qt
from PyQt6.QtGui import QKeyEvent, QMouseEvent, QWheelEvent
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication, QWidget

from core.geometria import camera3d as c3
from core.geometria.camera3d import Camera
from gui.vista3d import navegador as nv
from gui.vista3d import triade
from gui.vista3d.comandos import DO_MODELO, ComandosVista3D
from idiomas import Tradutor

ESQ, MEIO, DIR = Qt.MouseButton.LeftButton, Qt.MouseButton.MiddleButton, Qt.MouseButton.RightButton
SEM, CTRL, SHIFT = Qt.KeyboardModifier.NoModifier, Qt.KeyboardModifier.ControlModifier, Qt.KeyboardModifier.ShiftModifier
LARGURA, ALTURA = 800, 600


class Vista:
    """O navegador de uma vista vazia com um «modelo»: uma esfera de raio 1 no meio do mundo."""

    def __init__(self) -> None:
        self.widget = QWidget()
        self.widget.resize(LARGURA, ALTURA)
        self.postas: list[Camera] = []
        self.marcados: list = []
        self.n = nv.Navegador(self.widget, self.postas.append, self.ponto_em)
        self.n.marcou.connect(self.marcados.append)
        self.n.nova_cena((0.0, 0.0, 0.0), c3.rotacao_da_vista(c3.ISOMETRICA))
        self.n.definir(Camera((0.0, 0.0, 0.0), 6.0, c3.rotacao_da_vista(c3.FRENTE)))

    def ponto_em(self, x: float, y: float):
        o, d = (np.array(v) for v in c3.raio_do_pixel(self.n.camera, self.n.janela(), x, y))
        b, c = float(o @ d), float(o @ o) - 1.0
        return tuple((o + (-b - math.sqrt(b * b - c)) * d).tolist()) if b * b > c else None

    def mouse(self, tipo, x, y, botao=Qt.MouseButton.NoButton, teclas=SEM) -> None:
        QApplication.sendEvent(self.widget, QMouseEvent(tipo, QPointF(x, y), QPointF(x, y), botao, botao, teclas))

    def arrastar(self, botao, de, ate, teclas=SEM, passos: int = 7) -> None:
        self.mouse(QEvent.Type.MouseButtonPress, *de, botao, teclas)
        for k in range(1, passos + 1):
            self.mouse(QEvent.Type.MouseMove, de[0] + (ate[0] - de[0]) * k / passos, de[1] + (ate[1] - de[1]) * k / passos, teclas=teclas)
        self.mouse(QEvent.Type.MouseButtonRelease, *ate, botao, teclas)

    def clicar(self, botao, x, y) -> None:
        self.mouse(QEvent.Type.MouseButtonPress, x, y, botao)
        self.mouse(QEvent.Type.MouseButtonRelease, x, y, botao)

    def rodar(self, x, y, delta) -> None:
        QApplication.sendEvent(self.widget, QWheelEvent(QPointF(x, y), QPointF(x, y), QPoint(), QPoint(0, delta), Qt.MouseButton.NoButton, SEM,
                                                        Qt.ScrollPhase.NoScrollPhase, False))

    def tecla(self, tecla, teclas=SEM) -> bool:
        evento = QKeyEvent(QEvent.Type.KeyPress, tecla, teclas)
        return QApplication.sendEvent(self.widget, evento) and evento.isAccepted()

    def na_tela(self, ponto) -> tuple[float, float]:
        (lugar,), _fundo = c3.projetados(self.n.camera, self.n.janela(), [ponto])
        return tuple(lugar.tolist())


@pytest.fixture
def vista(qapp) -> Vista:
    return Vista()


def test_o_botao_do_meio_gira_em_volta_do_ponto_debaixo_do_cursor(vista):
    antes = vista.n.camera
    ponto = vista.ponto_em(450.0, 280.0)
    vista.arrastar(MEIO, (450.0, 280.0), (560.0, 200.0))
    depois = vista.n.camera
    assert vista.na_tela(ponto) == pytest.approx((450.0, 280.0), abs=1e-6) and depois.distancia == antes.distancia
    assert depois.centro != antes.centro and vista.marcados == [None, *[ponto] * 7, None]          # a marca, enquanto se gira
    # o arraste em passos é o mesmo giro que o de um passo só: o eixo não muda no caminho
    outra = Vista()
    outra.arrastar(MEIO, (450.0, 280.0), (560.0, 200.0), passos=1)
    assert np.allclose(c3.matriz(outra.n.camera.rotacao), c3.matriz(depois.rotacao), atol=1e-12)
    # fora do modelo, em volta do meio dele, que está no meio da tela: a câmera não sai da distância nem do centro
    longe = Vista()
    longe.arrastar(MEIO, (20.0, 20.0), (90.0, 60.0))
    assert longe.n.camera.centro == (0.0, 0.0, 0.0) and longe.n.camera.rotacao != antes.rotacao


def test_o_botao_esquerdo_gira_em_volta_do_centro_marcado(vista):
    """Um clique num ponto do modelo faz dele o meio da vista e o centro de giro; fora do modelo, o centro volta ao dele."""
    vista.arrastar(ESQ, (450.0, 280.0), (500.0, 300.0))
    assert vista.n.camera.centro == (0.0, 0.0, 0.0)                               # nada marcado: em volta do meio do modelo
    vista.n.definir(Camera((0.0, 0.0, 0.0), 6.0, c3.rotacao_da_vista(c3.FRENTE)))
    ponto = vista.ponto_em(450.0, 280.0)
    vista.clicar(ESQ, 450.0, 280.0)
    assert vista.n.centro_de_giro == ponto and vista.n.camera.centro == ponto
    assert vista.na_tela(ponto) == pytest.approx((400.0, 300.0)) and vista.n.camera.distancia == pytest.approx(6.0 + ponto[1])
    vista.arrastar(ESQ, (100.0, 100.0), (300.0, 180.0))
    assert vista.na_tela(ponto) == pytest.approx((400.0, 300.0))
    vista.clicar(ESQ, 15.0, 15.0)
    assert vista.n.centro_de_giro is None


def test_perto_de_um_pormenor_o_giro_nao_o_tira_da_vista(vista):
    """O meio do modelo fora da tela: gira-se em volta do que está no meio dela."""
    vista.n.definir(Camera((0.9, -0.4, 0.0), 0.05, c3.rotacao_da_vista(c3.FRENTE)))
    vista.arrastar(ESQ, (400.0, 300.0), (600.0, 400.0))
    assert vista.n.camera.centro == (0.9, -0.4, 0.0)


@pytest.mark.parametrize("botao", [MEIO, ESQ])
@pytest.mark.parametrize(("esquema", "move", "aproxima"), [(nv.CTRL_MOVE, CTRL, SHIFT), (nv.SHIFT_MOVE, SHIFT, CTRL)])
def test_os_dois_costumes_do_mouse(qapp, botao, esquema, move, aproxima):
    vista = Vista()
    vista.n.esquema = esquema
    inicio = vista.n.camera
    ponto = vista.ponto_em(450.0, 280.0)
    vista.arrastar(botao, (450.0, 280.0), (520.0, 330.0), move)
    assert vista.na_tela(ponto) == pytest.approx((520.0, 330.0)) and vista.n.camera.rotacao == inicio.rotacao
    vista.n.definir(inicio)
    vista.arrastar(botao, (450.0, 280.0), (450.0, 280.0 - ALTURA / 4.0), aproxima)
    # arrastar para cima aproxima, com o ponto parado: um quarto da altura, 8^(1/4)
    assert vista.n.camera.distancia == pytest.approx(6.0 / 8.0 ** 0.25) and vista.na_tela(ponto) == pytest.approx((450.0, 280.0))
    assert vista.n.camera.rotacao == inicio.rotacao


def test_a_roda_aproxima_com_o_que_esta_debaixo_do_cursor_parado(vista):
    ponto = vista.ponto_em(450.0, 280.0)
    vista.rodar(450.0, 280.0, 120)
    vista.rodar(450.0, 280.0, 120)
    assert vista.n.camera.distancia == pytest.approx(6.0 * 0.999 ** 240) and vista.na_tela(ponto) == pytest.approx((450.0, 280.0))
    vista.rodar(20.0, 580.0, -360)                                          # fora do modelo: o plano do meio da vista
    assert vista.n.camera.distancia == pytest.approx(6.0 * 0.999 ** -120)
    # os passos seguidos são uma vista só na lista das de antes, e o cursor noutro lugar também conta como a mesma sequência
    vista.n.anterior()
    assert vista.n.camera.distancia == 6.0 and not vista.n.tem_anterior()


def test_o_botao_direito_marca_a_regiao_ou_abre_o_menu(vista):
    pedidos = []
    vista.n.pediu_menu.connect(pedidos.append)
    ponto = vista.ponto_em(440.0, 290.0)
    vista.arrastar(DIR, (420.0, 275.0), (460.0, 305.0))
    assert vista.na_tela(ponto) == pytest.approx((400.0, 300.0), abs=1e-6) and pedidos == []
    # 40 × 30 px numa vista de 800 × 600: vinte vezes
    assert vista.n.camera.distancia == pytest.approx((6.0 + ponto[1]) / 20.0)
    assert not vista.n._faixa.isVisible()
    perto = vista.n.camera
    vista.arrastar(DIR, (400.0, 300.0), (406.0, 330.0), passos=2)                      # um risco: não é uma região
    vista.arrastar(DIR, (400.0, 595.0), (460.0, 900.0))                                 # nem a que fica fora da vista
    vista.clicar(DIR, 300.0, 200.0)
    assert vista.n.camera == perto and pedidos == [vista.widget.mapToGlobal(QPoint(300, 200))]


def test_o_teclado(vista):
    for tecla, esperada in ((Qt.Key.Key_1, c3.FRENTE), (Qt.Key.Key_2, c3.BAIXO), (Qt.Key.Key_3, c3.DIREITA), (Qt.Key.Key_7, c3.ESQUERDA),
                            (Qt.Key.Key_8, c3.CIMA), (Qt.Key.Key_9, c3.TRAS), (Qt.Key.Key_0, c3.ISOMETRICA)):
        for teclas in (SEM, Qt.KeyboardModifier.KeypadModifier):
            assert vista.tecla(tecla, teclas)
            assert vista.n.camera == Camera((0.0, 0.0, 0.0), 6.0, c3.rotacao_da_vista(esperada))
    # a vista de agora guardada na tecla 0, e a da cena de volta
    vista.tecla(Qt.Key.Key_3)
    vista.tecla(Qt.Key.Key_Period)
    vista.tecla(Qt.Key.Key_1)
    vista.tecla(Qt.Key.Key_0)
    assert vista.n.camera.rotacao == c3.rotacao_da_vista(c3.DIREITA)
    vista.tecla(Qt.Key.Key_5)
    vista.tecla(Qt.Key.Key_1)
    vista.tecla(Qt.Key.Key_0)
    assert vista.n.camera.rotacao == c3.rotacao_da_vista(c3.ISOMETRICA)
    pedidos = []
    vista.n.pediu_ajuste.connect(pedidos.append)
    assert vista.tecla(Qt.Key.Key_F7) and vista.tecla(Qt.Key.Key_Z) and vista.tecla(Qt.Key.Key_H) and pedidos == [False, False, True]
    # as teclas do programa não são dele: Ctrl + Z, uma letra qualquer
    assert not vista.tecla(Qt.Key.Key_Z, CTRL) and not vista.tecla(Qt.Key.Key_A) and pedidos == [False, False, True]


def test_as_setas(vista):
    ponto = (0.0, 0.0, 0.0)
    vista.tecla(Qt.Key.Key_Right)
    assert vista.na_tela(ponto) == pytest.approx((400.0 + 0.05 * ALTURA, 300.0))
    vista.tecla(Qt.Key.Key_Up)
    assert vista.na_tela(ponto) == pytest.approx((400.0 + 0.05 * ALTURA, 300.0 - 0.05 * ALTURA))
    vista.n.definir(Camera(ponto, 6.0, c3.rotacao_da_vista(c3.FRENTE)))
    vista.tecla(Qt.Key.Key_Right, CTRL)
    x, _y = vista.na_tela((0.0, -1.0, 0.0))                                   # o ponto da frente anda para a direita, 15°
    assert x > 401.0 and c3.matriz(vista.n.camera.rotacao)[2, 1] == pytest.approx(-math.cos(math.radians(15.0)))
    vista.n.definir(Camera(ponto, 6.0, c3.rotacao_da_vista(c3.FRENTE)))
    vista.tecla(Qt.Key.Key_Down, CTRL)
    assert vista.na_tela((0.0, -1.0, 0.0))[1] > 301.0
    # no outro costume, a da esquerda e a da direita passam pelas vistas
    vista.n.nova_cena(ponto, c3.rotacao_da_vista(c3.ISOMETRICA))
    vista.n.definir(Camera(ponto, 6.0, c3.rotacao_da_vista(c3.FRENTE)))
    vista.n.esquema = nv.SHIFT_MOVE
    vista.tecla(Qt.Key.Key_8)
    vista.tecla(Qt.Key.Key_Left)
    assert vista.n.camera.rotacao == c3.rotacao_da_vista(c3.FRENTE)
    vista.tecla(Qt.Key.Key_Right)
    assert vista.n.camera.rotacao == c3.rotacao_da_vista(c3.CIMA)


def test_a_vista_anterior_e_a_seguinte(vista):
    vistas = [vista.n.camera]
    for acao in (c3.CIMA, c3.DIREITA):
        vista.n.fazer(acao)
        vistas.append(vista.n.camera)
    vista.arrastar(MEIO, (450.0, 280.0), (560.0, 200.0))
    vistas.append(vista.n.camera)
    for esperada in reversed(vistas[:-1]):
        vista.tecla(Qt.Key.Key_4)
        assert vista.n.camera == esperada
    assert not vista.n.tem_anterior()
    vista.n.anterior()
    assert vista.n.camera == vistas[0]
    for esperada in vistas[1:]:
        vista.tecla(Qt.Key.Key_6)
        assert vista.n.camera == esperada
    vista.tecla(Qt.Key.Key_4)
    vista.n.fazer(c3.BAIXO)                                                   # um gesto novo: as de depois eram do outro caminho
    assert not vista.n.tem_seguinte() and vista.n.tem_anterior()
    # a mesma vista pedida de novo não entra na lista
    quantas = len(vista.n._de_antes)
    vista.n.fazer(c3.BAIXO)
    vista.clicar(MEIO, 450.0, 280.0)
    assert len(vista.n._de_antes) == quantas
    vista.n.nova_cena((1.0, 0.0, 0.0), c3.rotacao_da_vista(c3.ISOMETRICA))
    assert not vista.n.tem_anterior() and not vista.n.tem_seguinte()


def test_a_passagem_animada_acaba_na_vista_pedida(qapp):
    vista = Vista()
    vista.widget.show()
    qapp.processEvents()
    vista.n.fazer(c3.CIMA)
    vista.n._um_quadro(0.5)
    no_meio = vista.n.camera
    assert no_meio.rotacao not in (c3.rotacao_da_vista(c3.CIMA), c3.rotacao_da_vista(c3.FRENTE))
    # um gesto no meio dela: a vista pedida não se perde
    vista.rodar(400.0, 300.0, 120)
    assert vista.n.camera.rotacao == c3.rotacao_da_vista(c3.CIMA) and vista.n.camera.distancia < 6.0
    vista.n.fazer(c3.FRENTE)
    for _ in range(200):
        if vista.n._para is None:
            break
        QTest.qWait(10)
    assert vista.n._para is None and vista.n.camera.rotacao == c3.rotacao_da_vista(c3.FRENTE)
    vista.widget.close()


def test_o_giro_por_lugar_escolhe_o_eixo(vista):
    vista.n.giro_por_lugar = True
    janela = vista.n.janela()
    lugares = {nv.LIVRE: (400.0, 300.0), nv.VERTICAL: (10.0, 300.0), nv.HORIZONTAL: (400.0, 590.0), nv.ROLAR: (150.0, 120.0)}
    eixos = {nv.VERTICAL: 1, nv.HORIZONTAL: 0, nv.ROLAR: 2}
    for zona, lugar in lugares.items():
        assert nv.zona(*lugar, janela) == zona and not nv.cursor_do_giro(zona).pixmap().isNull()
        vista.n.definir(Camera((0.0, 0.0, 0.0), 6.0, c3.rotacao_da_vista(c3.FRENTE)))
        antes = c3.matriz(vista.n.camera.rotacao)
        vista.arrastar(MEIO, lugar, (lugar[0] + 45.0, lugar[1] - 35.0))
        giro = c3.matriz(vista.n.camera.rotacao) @ antes.T                      # nos eixos da tela
        assert not np.allclose(giro, np.eye(3), atol=1e-3)
        if zona in eixos:
            assert giro[eixos[zona], eixos[zona]] == pytest.approx(1.0, abs=1e-12), zona
        else:
            assert np.diag(giro).max() < 1.0 - 1e-4


def test_o_clique_na_triade(vista):
    """Cada ponta põe o eixo dela de frente para quem olha, e a bola, o isométrico."""
    t, janela = vista.n.triade, vista.n.janela()
    meio = t.meio(janela.largura, janela.altura)
    for eixo, sentido in ((0, 1), (1, -1), (2, 1), (0, -1), (2, -1), (1, 1)):
        vista.n.definir(Camera((0.0, 0.0, 0.0), 6.0, c3.rotacao_dos_angulos(25.0, 250.0)))
        ponta = sentido * triade.COMPRIMENTO * c3.matriz(vista.n.camera.rotacao)[:, eixo]
        x, y = meio[0] + ponta[0], meio[1] - ponta[1]
        assert t.em(x, y, vista.n.camera.rotacao, janela) == (eixo, sentido)
        vista.clicar(ESQ, x, y)
        assert c3.matriz(vista.n.camera.rotacao)[2, eixo] == pytest.approx(sentido)
    vista.clicar(ESQ, *meio)
    assert vista.n.camera.rotacao == c3.rotacao_da_vista(c3.ISOMETRICA)
    # de frente para um eixo, a ponta dele está em cima da bola: ganha a bola; e duas pontas no mesmo lugar, a da frente
    assert t.em(*meio, c3.rotacao_da_vista(c3.CIMA), janela) == triade.BOLA
    quase = c3.rotacao_dos_angulos(90.0 - math.degrees(math.asin(7.0 / triade.COMPRIMENTO)), 270.0)
    assert t.em(meio[0], meio[1] - 7.0, quase, janela) in ((2, 1), (1, 1))
    assert t.em(300.0, 300.0, quase, janela) is None and not t.perto
    # uma vista pequena demais não a tem
    assert triade.Triade().meio(120.0, 400.0) is None


def test_as_preferencias_gravam_se_e_voltam(qapp, tmp_path):
    configuracoes = QSettings(str(tmp_path / "cfg.ini"), QSettings.Format.IniFormat)
    pai = QWidget()
    comandos = ComandosVista3D(Tradutor("pt", 3), pai)
    vista = Vista()
    comandos.ligar(vista.n)
    comandos.ler(configuracoes)
    assert (vista.n.esquema, vista.n.giro_por_lugar, vista.n.ortografica) == (nv.CTRL_MOVE, False, False)        # as do começo
    mudancas = []
    comandos.mudou_preferencia.connect(lambda: mudancas.append(comandos.esquema()))
    comandos.esquemas[nv.SHIFT_MOVE].trigger()
    comandos.por_lugar.trigger()
    comandos.ortografica.trigger()
    assert mudancas == [nv.SHIFT_MOVE] * 3 and (vista.n.esquema, vista.n.giro_por_lugar, vista.n.ortografica) == (nv.SHIFT_MOVE, True, True)
    comandos.gravar(configuracoes)
    configuracoes.sync()
    outros = ComandosVista3D(Tradutor("pt", 3), pai)
    outros.ler(QSettings(str(tmp_path / "cfg.ini"), QSettings.Format.IniFormat))       # antes de haver vista: ficam para quando ela vier
    outra = Vista()
    outros.ligar(outra.n)
    assert (outra.n.esquema, outra.n.giro_por_lugar, outra.n.ortografica) == (nv.SHIFT_MOVE, True, True)
    configuracoes.setValue("vista3d/esquema", "outro")
    configuracoes.setValue("vista3d/ortografica", 7)
    outros.ler(configuracoes)
    assert outros.esquema() == nv.SHIFT_MOVE and not outros.ortografica.isChecked()


def test_os_comandos_acendem_quando_ha_o_que_fazer(qapp):
    pai = QWidget()
    comandos = ComandosVista3D(Tradutor("pt", 3), pai)
    comandos.acoes[c3.CIMA].trigger()                                          # sem vista (sem OpenGL), nada
    vista = Vista()
    comandos.ligar(vista.n)
    anterior, seguinte, do_modelo = (comandos.acoes[n] for n in (nv.VISTA_ANTERIOR, nv.VISTA_SEGUINTE, DO_MODELO))
    assert not anterior.isEnabled() and not seguinte.isEnabled() and not do_modelo.isEnabled()
    comandos.acoes[c3.CIMA].trigger()
    assert anterior.isEnabled() and vista.n.camera.rotacao == c3.rotacao_da_vista(c3.CIMA)
    anterior.trigger()
    assert not anterior.isEnabled() and seguinte.isEnabled()
    vista.clicar(ESQ, 450.0, 280.0)
    assert do_modelo.isEnabled()
    do_modelo.trigger()
    assert vista.n.centro_de_giro is None and not do_modelo.isEnabled()
    vista.clicar(ESQ, 400.0, 300.0)
    assert do_modelo.isEnabled()
    vista.clicar(ESQ, 15.0, 15.0)                                              # fora do modelo
    assert not do_modelo.isEnabled()
    # os botões da barra são as mesmas ações, com o nome e a dica na língua
    barra = comandos.barra()
    assert set(comandos.acoes[v] for v in c3.VISTAS) <= set(barra.actions())
    for lingua in ("pt", "en", "es"):
        comandos.traduzir(Tradutor(lingua, 3))
        for acao in (*comandos.acoes.values(), *comandos.esquemas.values(), comandos.por_lugar, comandos.ortografica):
            assert acao.text() and "⟦" not in acao.text() + acao.toolTip()
