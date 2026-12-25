"""A TELA do OpenGL da vista 3D: o GLViewWidget do pyqtgraph com a câmera do programa (core/geometria/camera3d.py), as duas projeções e o que se
pinta por cima dela em pixels da tela. As classes nascem na primeira vez: o pyqtgraph.opengl só se importa com o OpenGL presente."""
from __future__ import annotations

import math
from collections.abc import Callable
from functools import cache

import numpy as np
from PyQt6.QtGui import QMatrix4x4, QPainter, QVector3D

from core.geometria.camera3d import Camera, matriz


@cache
def classe_tela():
    from pyqtgraph.opengl import GLViewWidget

    class Tela(GLViewWidget):
        """O mouse e o teclado são do Navegador (gui/vista3d/navegador.py): ela só desenha de onde a câmera está."""

        def __init__(self) -> None:
            super().__init__(rotationMethod="quaternion")
            self.camera: Camera | None = None
            self.ortografica = False
            self.esfera = ((0.0, 0.0, 0.0), 1.0)            # (o centro, o raio) da que contém tudo o que se desenha

        def por_camera(self, camera: Camera, ortografica: bool) -> None:
            self.camera, self.ortografica = camera, ortografica
            self.opts["center"], self.opts["distance"] = QVector3D(*camera.centro), camera.distancia
            self.update()

        def viewMatrix(self) -> QMatrix4x4:  # noqa: N802 (nome do pyqtgraph)
            if self.camera is None:
                return super().viewMatrix()
            # composta em dupla precisão: a do pyqtgraph arredonda o centro e a rotação antes de os compor
            m = np.eye(4)
            m[:3, :3] = matriz(self.camera.rotacao)
            m[:3, 3] = -m[:3, :3] @ np.asarray(self.camera.centro)
            m[2, 3] -= self.camera.distancia
            return QMatrix4x4(*m.ravel().tolist())

        def projectionMatrix(self, region, viewport) -> QMatrix4x4:  # noqa: N802 (nome do pyqtgraph)
            if not self.ortografica or self.camera is None:
                return super().projectionMatrix(region, viewport)
            x0, y0, largura, altura = viewport
            meia = self.camera.distancia * math.tan(math.radians(self.opts["fov"]) / 2.0)        # [m]: a metade da largura
            por_pixel = 2.0 * meia / largura
            # nada fica atrás de quem olha: a profundidade vai de um lado ao outro da esfera que contém tudo
            centro, raio = self.esfera
            fundo = raio + math.dist(centro, self.camera.centro)
            m = QMatrix4x4()
            m.ortho((region[0] - x0 - largura / 2.0) * por_pixel, (region[0] + region[2] - x0 - largura / 2.0) * por_pixel,
                    (region[1] - y0 - altura / 2.0) * por_pixel, (region[1] + region[3] - y0 - altura / 2.0) * por_pixel,
                    self.camera.distancia - fundo, self.camera.distancia + fundo)
            return m

        def keyPressEvent(self, evento) -> None:  # noqa: N802 (nome do Qt)
            evento.ignore()                                 # as setas do pyqtgraph giram a câmera dele, e não a nossa

        def keyReleaseEvent(self, evento) -> None:  # noqa: N802 (nome do Qt)
            evento.ignore()

    return Tela


@cache
def classe_pintada():
    from OpenGL import GL
    from pyqtgraph.opengl.GLGraphicsItem import GLGraphicsItem

    class Pintada(GLGraphicsItem):
        """O que se pinta por cima da vista com o QPainter dela, em pixels da tela: gira-se o tubo e ele fica. Como o texto do pyqtgraph, sai
        na imagem exportada."""

        def __init__(self, pintar: Callable[[QPainter, int, int], None]) -> None:
            super().__init__()
            self.pintar = pintar
            self.setGLOptions({GL.GL_DEPTH_TEST: False, GL.GL_BLEND: True, GL.GL_CULL_FACE: False,
                               "glBlendFunc": (GL.GL_SRC_ALPHA, GL.GL_ONE_MINUS_SRC_ALPHA)})

        def paint(self) -> None:
            self.setupGLState()
            vista = self.view()
            pintor = QPainter(vista)
            pintor.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing)
            self.pintar(pintor, vista.width(), vista.height())
            pintor.end()

    return Pintada
