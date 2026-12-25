"""O MOUSE E O TECLADO da vista 3D: cada gesto muda a câmera (core/geometria/camera3d.py) e nada mais. Não precisa do OpenGL: ele lê os
eventos de um QWidget qualquer, e as réguas dão-lhe um vazio.

Girar: arrastar com o botão do meio, em volta do ponto do modelo em que se apertou; ou com o esquerdo, em volta do centro de giro, que é o do
modelo até se clicar num ponto dele. Fora do modelo, o clique devolve o centro de giro ao do modelo. O giro é livre: não tem polo nem fim.
Mover e aproximar: Ctrl e Shift com o botão do meio ou com o esquerdo, e há dois costumes, contrários, entre os programas de projeto: ESQUEMAS
tem os dois. Aproximar uma região: arrastar com o botão direito. A roda aproxima, com o que está debaixo do cursor parado no lugar.
O teclado numérico dá as vistas padrão, e os outros atalhos estão em TECLAS.

No giro por lugar, o lugar em que o arraste começa escolhe o eixo (`zona`): perto do meio o giro é livre; junto dos lados, em volta da vertical da
tela; junto do alto e de baixo, em volta da horizontal; no resto, em volta do eixo que sai da tela.
"""
from __future__ import annotations

import math
import time
from collections.abc import Callable
from dataclasses import dataclass

from PyQt6.QtCore import QEvent, QObject, QPoint, QPointF, QRect, QRectF, Qt, QVariantAnimation, pyqtSignal
from PyQt6.QtGui import QCursor, QKeyEvent, QMouseEvent, QPainter, QPainterPath, QPen, QColor, QPixmap, QWheelEvent
from PyQt6.QtWidgets import QApplication, QRubberBand, QWidget

from core.geometria import camera3d as c3
from core.geometria.camera3d import Camera, Janela, Quaternio
from core.geometria.malha3d import Ponto3
from gui.vista3d.triade import BOLA, Triade

GIRAR, MOVER, APROXIMAR, CAIXA = "girar", "mover", "aproximar", "caixa"
_SEM, _CTRL, _SHIFT = Qt.KeyboardModifier.NoModifier, Qt.KeyboardModifier.ControlModifier, Qt.KeyboardModifier.ShiftModifier
CTRL_MOVE, SHIFT_MOVE = "ctrl_move", "shift_move"
# o que cada tecla faz do arraste com o botão do meio ou com o esquerdo
ESQUEMAS = {CTRL_MOVE: {_SEM: GIRAR, _CTRL: MOVER, _SHIFT: APROXIMAR}, SHIFT_MOVE: {_SEM: GIRAR, _SHIFT: MOVER, _CTRL: APROXIMAR}}
LIVRE, ROLAR, VERTICAL, HORIZONTAL = "livre", "rolar", "vertical", "horizontal"      # o eixo do giro, na tela
FAIXA_DA_BORDA = 0.08            # a largura das faixas do giro por lugar, em partes da vista
RAIO_DO_MEIO = 0.70              # o do círculo do giro livre, em metades do lado menor
PASSO_DA_RODA = 0.999            # a distância multiplica-se por isto a cada 1/120 de um passo da roda
APROXIMACAO_DA_ALTURA = 8.0      # quantas vezes mais perto fica o modelo ao arrastar a altura inteira da vista
PASSO_DA_SETA = 0.05             # o que uma seta move, em partes do lado menor da vista
GIRO_DA_SETA = math.radians(15.0)
CAIXA_MINIMA = 8                 # [px]: um retângulo menor é um clique tremido
DURACAO = 250                    # [ms] da passagem de uma vista à outra
GUARDADAS = 50                   # as vistas de antes que se guardam
SEGUIDOS = 0.7                   # [s]: passos da roda (ou setas) mais juntos que isto são uma vista só na lista das de antes
MARCA_DEPOIS_DO_CLIQUE = 1.0     # [s] à vista
VISTA_ANTERIOR, VISTA_SEGUINTE, AJUSTAR, INICIAL, PADRAO, GUARDAR = "anterior", "seguinte", "ajustar", "inicial", "padrao", "guardar"
K = Qt.Key
TECLAS = {K.Key_0: c3.ISOMETRICA, K.Key_1: c3.FRENTE, K.Key_2: c3.BAIXO, K.Key_3: c3.DIREITA, K.Key_4: VISTA_ANTERIOR, K.Key_5: PADRAO,
          K.Key_6: VISTA_SEGUINTE, K.Key_7: c3.ESQUERDA, K.Key_8: c3.CIMA, K.Key_9: c3.TRAS, K.Key_Period: GUARDAR, K.Key_Comma: GUARDAR,
          K.Key_H: INICIAL, K.Key_F7: AJUSTAR, K.Key_Z: AJUSTAR}
_SETAS = {K.Key_Left: (-1.0, 0.0), K.Key_Right: (1.0, 0.0), K.Key_Up: (0.0, -1.0), K.Key_Down: (0.0, 1.0)}


@dataclass
class _Arraste:
    botao: Qt.MouseButton
    inicio: QPointF
    ultimo: QPointF
    antes: Camera                # a do começo dele: a da lista das vistas de antes
    ponto: Ponto3 | None         # o do modelo debaixo do cursor no começo
    zona: str
    andou: bool = False


def zona(x: float, y: float, janela: Janela) -> str:
    if min(x, janela.largura - x) < FAIXA_DA_BORDA * janela.largura:
        return VERTICAL
    if min(y, janela.altura - y) < FAIXA_DA_BORDA * janela.altura:
        return HORIZONTAL
    do_meio = math.hypot(x - janela.largura / 2.0, y - janela.altura / 2.0)
    return LIVRE if do_meio <= RAIO_DO_MEIO * min(janela.largura, janela.altura) / 2.0 else ROLAR


class Navegador(QObject):
    """A câmera do widget `alvo`. `aplicar` põe-na no desenho; `ponto_em` dá o ponto do modelo que se vê em (x, y), ou None."""

    mudou = pyqtSignal()                 # um gesto do usuário acabou de mudar a câmera ou o centro de giro
    pediu_ajuste = pyqtSignal(bool)      # a cena inteira: True, na direção em que ela abriu; False, na de agora
    pediu_menu = pyqtSignal(QPoint)      # um clique com o botão direito, na posição da tela
    marcou = pyqtSignal(object)          # o ponto do giro (Ponto3) a mostrar, ou None

    def __init__(self, alvo: QWidget, aplicar: Callable[[Camera], None], ponto_em: Callable[[float, float], Ponto3 | None]) -> None:
        super().__init__(alvo)
        self.alvo, self._aplicar, self._ponto_em = alvo, aplicar, ponto_em
        self.camera = Camera((0.0, 0.0, 0.0), 1.0, c3.rotacao_da_vista(c3.ISOMETRICA))
        self.campo, self.ortografica = 60.0, False
        self.esquema, self.giro_por_lugar = CTRL_MOVE, False
        self.centro_do_modelo: Ponto3 = (0.0, 0.0, 0.0)
        self.centro_de_giro: Ponto3 | None = None                # o ponto clicado; None = o do modelo
        self.isometrica_da_cena = c3.rotacao_da_vista(c3.ISOMETRICA)
        self.isometrica = self.isometrica_da_cena                # a que a tecla 0 mostra: a da cena, ou a que o usuário guardou
        self.triade = Triade()
        self._arraste: _Arraste | None = None
        self._de_antes: list[Camera] = []
        self._de_depois: list[Camera] = []
        self._ultimo_miudo = ("", -math.inf)
        self._da_roda: tuple[QPointF, Ponto3] | None = None      # o lugar do cursor e o ponto do modelo dos passos de antes
        self._faixa: QRubberBand | None = None
        self._animacao = QVariantAnimation(self)
        self._animacao.setStartValue(0.0)
        self._animacao.setEndValue(1.0)
        self._animacao.setDuration(DURACAO)
        self._de: Camera | None = None
        self._para: Camera | None = None
        self._animacao.valueChanged.connect(self._um_quadro)
        alvo.setMouseTracking(True)
        alvo.installEventFilter(self)

    # ---- a câmera -----------------------------------------------------------------------------------------------------
    def janela(self) -> Janela:
        return Janela(float(max(1, self.alvo.width())), float(max(1, self.alvo.height())), self.campo, self.ortografica)

    def definir(self, camera: Camera) -> None:
        """A câmera nova, já, e sem entrar na lista das de antes."""
        self._parar()
        self._mostrar(camera)

    def _mostrar(self, camera: Camera) -> None:
        self.camera = camera
        self._aplicar(camera)

    def ir_para(self, camera: Camera, animar: bool = True) -> None:
        """A câmera nova por um gesto do usuário: passa-se até ela, e a de antes fica guardada."""
        self._parar()
        if camera == self.camera:
            return
        self._guardar(self.camera)
        self._andar_ate(camera, animar)

    def _andar_ate(self, camera: Camera, animar: bool) -> None:
        if animar and self.alvo.isVisible():
            self._de, self._para = self.camera, camera
            self._animacao.start()
        else:
            self._mostrar(camera)
        self.mudou.emit()

    def _um_quadro(self, fracao: float) -> None:
        if self._para is not None:
            self._mostrar(c3.entre(self._de, self._para, fracao))
            if fracao >= 1.0:
                self._para = None

    def _parar(self) -> None:
        """Acaba a passagem no fim dela: um gesto que começa no meio não perde a vista pedida."""
        if self._para is not None:
            para, self._para = self._para, None
            self._animacao.stop()
            self._mostrar(para)

    def _guardar(self, camera: Camera) -> None:
        self._de_antes = [*self._de_antes, camera][-GUARDADAS:]
        self._de_depois = []
        self._ultimo_miudo = ("", -math.inf)

    def _guardar_miudo(self, qual: str) -> bool:
        """A de antes de uma sequência de passos seguidos, e não a de cada passo; True no primeiro dela."""
        agora = time.monotonic()
        nome, quando = self._ultimo_miudo
        primeiro = nome != qual or agora - quando > SEGUIDOS
        if primeiro:
            self._guardar(self.camera)
        self._ultimo_miudo = (qual, agora)
        return primeiro

    def nova_cena(self, centro: Ponto3, isometrica: Quaternio) -> None:
        """As vistas de antes e o centro de giro eram da outra."""
        self._parar()
        self._de_antes, self._de_depois, self.centro_de_giro = [], [], None
        self.centro_do_modelo, self.isometrica_da_cena, self.isometrica = centro, isometrica, isometrica
        self._largar()
        self.mudou.emit()

    def definir_projecao(self, ortografica: bool) -> None:
        if ortografica != self.ortografica:
            self._parar()
            self.ortografica = ortografica
            self._mostrar(self.camera)

    def arrastando(self) -> bool:
        return self._arraste is not None

    # ---- as vistas ----------------------------------------------------------------------------------------------------
    def tem_anterior(self) -> bool:
        return bool(self._de_antes)

    def tem_seguinte(self) -> bool:
        return bool(self._de_depois)

    def anterior(self) -> None:
        self._parar()
        if self._de_antes:
            self._de_depois.append(self.camera)
            self._andar_ate(self._de_antes.pop(), True)

    def seguinte(self) -> None:
        self._parar()
        if self._de_depois:
            self._de_antes.append(self.camera)
            self._andar_ate(self._de_depois.pop(), True)

    def olhar_de(self, vista: str) -> None:
        """Uma das vistas de c3.VISTAS, em volta do que está no meio da tela e com a mesma aproximação."""
        rotacao = self.isometrica if vista == c3.ISOMETRICA else c3.rotacao_da_vista(vista)
        self._parar()
        self.ir_para(Camera(self.camera.centro, self.camera.distancia, rotacao))

    def fazer(self, acao: str) -> None:
        """Uma ação de TECLAS."""
        if acao in c3.VISTAS:
            self.olhar_de(acao)
        elif acao == VISTA_ANTERIOR:
            self.anterior()
        elif acao == VISTA_SEGUINTE:
            self.seguinte()
        elif acao in (AJUSTAR, INICIAL):
            self._parar()
            self.pediu_ajuste.emit(acao == INICIAL)
        elif acao == GUARDAR:
            self._parar()
            self.isometrica = self.camera.rotacao
        elif acao == PADRAO:
            self.isometrica = self.isometrica_da_cena
            self.olhar_de(c3.ISOMETRICA)

    # ---- os eventos ---------------------------------------------------------------------------------------------------
    def eventFilter(self, objeto: QObject, evento: QEvent) -> bool:  # noqa: N802 (nome do Qt)
        tratar = {QEvent.Type.MouseButtonPress: self._ao_apertar, QEvent.Type.MouseButtonDblClick: self._ao_apertar,
                  QEvent.Type.MouseMove: self._ao_andar, QEvent.Type.MouseButtonRelease: self._ao_soltar, QEvent.Type.Wheel: self._ao_rodar,
                  QEvent.Type.KeyPress: self._ao_teclar, QEvent.Type.Leave: self._ao_sair}.get(evento.type())
        if objeto is not self.alvo or tratar is None:
            return False
        return tratar(evento)

    def _ao_apertar(self, evento: QMouseEvent) -> bool:
        if self._arraste is not None:
            return True                                                   # um segundo botão no meio de um arraste
        if evento.button() not in (Qt.MouseButton.LeftButton, Qt.MouseButton.MiddleButton, Qt.MouseButton.RightButton):
            return False
        self._parar()
        lugar = evento.position()
        janela = self.janela()
        no_eixo = self.triade.em(lugar.x(), lugar.y(), self.camera.rotacao, janela)
        if no_eixo is not None and evento.button() == Qt.MouseButton.LeftButton:
            self.olhar_de(c3.ISOMETRICA if no_eixo == BOLA else c3.vista_do_eixo(*no_eixo))
            return True
        if self.triade.por_cima(None):
            self.alvo.update()
        ponto = self._ponto_em(lugar.x(), lugar.y())
        onde = zona(lugar.x(), lugar.y(), janela) if self.giro_por_lugar else LIVRE
        self._arraste = _Arraste(evento.button(), lugar, lugar, self.camera, ponto, onde)
        return True

    def _gesto(self, modificadores: Qt.KeyboardModifier) -> str:
        if self._arraste.botao == Qt.MouseButton.RightButton:
            return CAIXA
        # a tecla lê-se a cada passo: apertada ou largada no meio do arraste, ele passa a fazer a outra coisa
        return ESQUEMAS[self.esquema].get(modificadores & (_CTRL | _SHIFT), GIRAR)

    def _pivo(self) -> Ponto3:
        """O ponto que não sai do lugar no giro."""
        a = self._arraste
        if a.botao == Qt.MouseButton.MiddleButton and a.ponto is not None:
            return a.ponto
        centro = self.centro_de_giro if self.centro_de_giro is not None and a.botao == Qt.MouseButton.LeftButton else self.centro_do_modelo
        janela = self.janela()
        (lugar,), (fundo,) = c3.projetados(self.camera, janela, [centro])
        a_vista = fundo > 0.0 and 0.0 <= lugar[0] <= janela.largura and 0.0 <= lugar[1] <= janela.altura
        # perto de um pormenor, o centro do modelo está fora da tela, e girar em volta dele tirava o pormenor da vista
        return centro if a_vista else self.camera.centro

    def _ao_andar(self, evento: QMouseEvent) -> bool:
        lugar, janela = evento.position(), self.janela()
        if self._arraste is None:
            if self.triade.por_cima(self.triade.em(lugar.x(), lugar.y(), self.camera.rotacao, janela)):
                self.alvo.update()
            self.alvo.setCursor(cursor_do_giro(zona(lugar.x(), lugar.y(), janela)) if self.giro_por_lugar and self.triade.aceso is None
                                else QCursor(Qt.CursorShape.ArrowCursor))
            return True
        a = self._arraste
        if not a.andou:
            if (lugar - a.inicio).manhattanLength() < QApplication.startDragDistance():
                return True
            a.andou = True
        gesto = self._gesto(evento.modifiers())
        dx, dy = lugar.x() - a.ultimo.x(), lugar.y() - a.ultimo.y()
        de = (a.ultimo.x(), a.ultimo.y())
        a.ultimo = lugar
        if gesto == CAIXA:
            self._por_caixa(a.inicio, lugar)
            return True
        ponto = a.ponto if a.ponto is not None else self.camera.centro
        if gesto == GIRAR:
            pivo = self._pivo()
            self.marcou.emit(pivo)
            giro = {LIVRE: lambda: c3.giro_livre(dx, dy, janela), ROLAR: lambda: c3.giro_na_tela(de, (lugar.x(), lugar.y()), janela),
                    VERTICAL: lambda: c3.giro_livre(dx, 0.0, janela), HORIZONTAL: lambda: c3.giro_livre(0.0, dy, janela)}[a.zona]()
            if giro is not None:
                self._mostrar(c3.girada(self.camera, giro, pivo))
        elif gesto == MOVER:
            self.marcou.emit(None)
            self.alvo.setCursor(Qt.CursorShape.SizeAllCursor)
            self._mostrar(c3.movida(self.camera, dx, dy, janela, ponto))
        else:
            self.marcou.emit(None)
            self.alvo.setCursor(Qt.CursorShape.SizeVerCursor)
            self._mostrar(c3.aproximada(self.camera, APROXIMACAO_DA_ALTURA ** (dy / janela.altura), ponto))
        return True

    def _ao_soltar(self, evento: QMouseEvent) -> bool:
        a = self._arraste
        if a is None or evento.button() != a.botao:
            return a is not None
        self._largar()
        if a.andou:
            if a.botao == Qt.MouseButton.RightButton:
                self._aproximar_a_caixa(QRectF(a.inicio, evento.position()).normalized())
            elif self.camera != a.antes:
                self._guardar(a.antes)
                self.mudou.emit()
        elif a.botao == Qt.MouseButton.LeftButton:
            self._clicar(a.ponto)
        elif a.botao == Qt.MouseButton.RightButton:
            self.pediu_menu.emit(self.alvo.mapToGlobal(a.inicio.toPoint()))
        return True

    def _largar(self) -> None:
        self._arraste = None
        self.marcou.emit(None)
        self.alvo.setCursor(Qt.CursorShape.ArrowCursor)
        if self._faixa is not None:
            self._faixa.hide()

    def _clicar(self, ponto: Ponto3 | None) -> None:
        """Um clique num ponto do modelo faz dele o centro de giro e o meio da vista; fora do modelo, o centro de giro volta ao do modelo."""
        self.centro_de_giro = ponto
        if ponto is not None:
            self.ir_para(Camera(ponto, c3.profundidade(self.camera, self.janela(), ponto), self.camera.rotacao))
            self.marcou.emit(ponto)
        self.mudou.emit()

    def _ao_rodar(self, evento: QWheelEvent) -> bool:
        delta = evento.angleDelta().y() or evento.angleDelta().x()
        if delta and self._arraste is None:
            self._parar()
            lugar, janela = evento.position(), self.janela()
            if self._guardar_miudo("roda") or self._da_roda is None or self._da_roda[0] != lugar:
                # numa sequência de passos o ponto debaixo do cursor é o mesmo: numa malha grande, achá-lo de novo a cada um prendia a roda
                ponto = self._ponto_em(lugar.x(), lugar.y()) or c3.no_plano_do_centro(self.camera, janela, lugar.x(), lugar.y())
                self._da_roda = (QPointF(lugar), ponto)
            ponto = self._da_roda[1]
            self._mostrar(c3.aproximada(self.camera, PASSO_DA_RODA ** delta, ponto))
            self.mudou.emit()
        evento.accept()
        return True

    def _ao_teclar(self, evento: QKeyEvent) -> bool:
        tecla, teclas = evento.key(), evento.modifiers() & (_CTRL | _SHIFT | Qt.KeyboardModifier.AltModifier)
        if tecla in _SETAS:
            return self._ao_teclar_seta(tecla, teclas)
        if teclas != _SEM or tecla not in TECLAS or self._arraste is not None:
            return False
        self.fazer(TECLAS[tecla])
        return True

    def _ao_teclar_seta(self, tecla: int, teclas: Qt.KeyboardModifier) -> bool:
        x, y = _SETAS[tecla]
        if teclas == _CTRL:
            self._parar()
            self._guardar_miudo("setas_giram")
            # a seta para a direita gira o modelo para a direita, como um arraste
            self._mostrar(c3.girada(self.camera, c3.em_volta((y, x, 0.0), GIRO_DA_SETA), self.camera.centro))
        elif teclas == _SEM and self.esquema == SHIFT_MOVE and y == 0.0:
            (self.seguinte if x > 0.0 else self.anterior)()
            return True
        elif teclas == _SEM:
            self._parar()
            self._guardar_miudo("setas_movem")
            janela = self.janela()
            passo = PASSO_DA_SETA * min(janela.largura, janela.altura)
            self._mostrar(c3.movida(self.camera, passo * x, passo * y, janela, self.camera.centro))
        else:
            return False
        self.mudou.emit()
        return True

    def _ao_sair(self, _evento: QEvent) -> bool:
        if self.triade.largar():
            self.alvo.update()
        return False

    # ---- a região -----------------------------------------------------------------------------------------------------
    def _por_caixa(self, a: QPointF, b: QPointF) -> None:
        if self._faixa is None:
            self._faixa = QRubberBand(QRubberBand.Shape.Rectangle, self.alvo)
        self._faixa.setGeometry(QRect(a.toPoint(), b.toPoint()).normalized())
        self._faixa.show()

    def _aproximar_a_caixa(self, caixa: QRectF) -> None:
        caixa = caixa.intersected(QRectF(self.alvo.rect()))                 # o arraste que sai da vista marca até à borda
        if min(caixa.width(), caixa.height()) < CAIXA_MINIMA:
            return
        janela, meio = self.janela(), caixa.center()
        # a profundidade do que se vê nela: a do ponto do modelo mais perto do meio
        lugares = [(caixa.left() + caixa.width() * u, caixa.top() + caixa.height() * v) for u in (0.5, 0.25, 0.75) for v in (0.5, 0.25, 0.75)]
        achado = next((p for p in (self._ponto_em(*lugar) for lugar in lugares) if p is not None), self.camera.centro)
        alvo = c3.na_profundidade(self.camera, janela, meio.x(), meio.y(), c3.profundidade(self.camera, janela, achado))
        self.ir_para(c3.na_caixa(self.camera, janela, (caixa.left(), caixa.top(), caixa.right(), caixa.bottom()), alvo))


_CURSORES: dict[str, QCursor] = {}


def cursor_do_giro(qual: str) -> QCursor:
    """O cursor do giro por lugar: as setas em volta do eixo dele."""
    if qual not in _CURSORES:
        lado, meio = 32, 16.0
        desenho = QPixmap(lado, lado)
        desenho.fill(Qt.GlobalColor.transparent)
        pintor = QPainter(desenho)
        pintor.setRenderHint(QPainter.RenderHint.Antialiasing)
        caixas = {ROLAR: [QRectF(5, 5, 22, 22)], VERTICAL: [QRectF(3, 11, 26, 10)], HORIZONTAL: [QRectF(11, 3, 10, 26)],
                  LIVRE: [QRectF(3, 11, 26, 10), QRectF(11, 3, 10, 26)]}[qual]
        for cor, largura in (("white", 4.0), ("black", 1.6)):                  # o contorno claro: lê-se em cima de qualquer cor
            pintor.setPen(QPen(QColor(cor), largura, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            for caixa in caixas:
                arco = QPainterPath()
                arco.arcMoveTo(caixa, 60.0)
                arco.arcTo(caixa, 60.0, 300.0)
                pintor.drawPath(arco)
                fim, direcao = arco.pointAtPercent(1.0), math.radians(arco.angleAtPercent(1.0))
                for abertura in (150.0, -150.0):
                    a = direcao + math.radians(abertura)
                    pintor.drawLine(fim, QPointF(fim.x() + 5.0 * math.cos(a), fim.y() - 5.0 * math.sin(a)))
        pintor.end()
        _CURSORES[qual] = QCursor(desenho, int(meio), int(meio))
    return _CURSORES[qual]
