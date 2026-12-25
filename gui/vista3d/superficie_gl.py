"""A SUPERFÍCIE com cores suaves na vista 3D (core/geometria/suave.py). A placa de vídeo interpola o VALOR dentro de cada triângulo e só depois procura a cor
dele: interpolar as cores dos cantos dava, entre um azul e um vermelho, um roxo que não está em valor nenhum da faixa.

O que vai em cada vértice são dois números, com a e b as pontas da faixa: numa escala linear, (v − a)/(b − a) e 0; numa logarítmica, v/b e ln(b/a), e o lugar
na faixa é 1 + ln(v/b)/ln(b/a). Os dois variam a direito dentro do triângulo, como v. A tabela de cores é uma textura de uma linha, sem mistura entre duas
vizinhas. As classes nascem na primeira vez: o pyqtgraph.opengl só se importa com o OpenGL presente.
"""
from __future__ import annotations

import math
from functools import cache

import numpy as np

from core.geometria.faixa import Faixa
from core.geometria.suave import Superficie


def na_placa(superficie: Superficie, faixa: Faixa) -> np.ndarray:
    """(V, 4): o que vai em cada vértice. Os valores de fora da faixa passam das pontas: cortá-los aqui mudava os que estão entre eles e os de dentro."""
    saida = np.zeros((len(superficie.vertices), 4), dtype=np.float32)
    saida[:, 3] = 1.0
    if faixa.vazia:
        return saida
    if faixa.logaritmica:
        saida[:, 0], saida[:, 1] = superficie.valores / faixa.maximo, math.log(faixa.maximo / faixa.minimo)
    else:
        saida[:, 0] = (superficie.valores - faixa.minimo) / (faixa.maximo - faixa.minimo)
    return saida


@cache
def _programa(ambiente: float):
    from pyqtgraph.opengl import shaders
    return shaders.ShaderProgram("campo_suave", [
        shaders.VertexShader("""
            uniform mat4 u_mvp;
            uniform mat3 u_normal;
            attribute vec4 a_position;
            attribute vec3 a_normal;
            attribute vec4 a_color;
            varying vec4 v_valor;
            varying vec3 v_normal;
            void main() {
                v_normal = u_normal * a_normal;
                v_valor = a_color;
                gl_Position = u_mvp * a_position;
            }
        """),
        shaders.FragmentShader("""
            #ifdef GL_ES
            precision highp float;
            #endif
            uniform sampler2D u_cores;
            varying vec4 v_valor;
            varying vec3 v_normal;
            void main() {
                float x = v_valor.r;
                if (v_valor.g > 0.0) {
                    x = 1.0 + log(max(x, 1.0e-37)) / v_valor.g;
                }
                vec3 cor = texture2D(u_cores, vec2(clamp(x, 0.0, 1.0), 0.5)).rgb;
                float p = max(dot(normalize(v_normal), normalize(vec3(-0.3, 0.4, 1.0))), 0.0);
                gl_FragColor = vec4(cor * (%s + %s * p), 1.0);
            }
        """ % (repr(ambiente), repr(1.0 - ambiente))),
    ])


@cache
def classe_superficie():
    from OpenGL import GL
    from pyqtgraph.opengl import GLMeshItem
    from pyqtgraph.opengl.items.GLMeshItem import DirtyFlag

    class SuperficieGL(GLMeshItem):
        def __init__(self, superficie: Superficie, faixa: Faixa, tabela: np.ndarray, ambiente: float, por_dentro: bool, opcoes: dict) -> None:
            """`tabela`: (n, 3) as cores, em bytes. `por_dentro`: as normais e as faces viradas ao contrário."""
            super().__init__(shader=_programa(ambiente), glOptions=opcoes)
            self.superficie, self.faixa, self.tabela, self.por_dentro = superficie, faixa, tabela, por_dentro
            self._textura: int | None = None

        def parseMeshData(self) -> DirtyFlag:  # noqa: N802 (nome do pyqtgraph)
            if self.vertexes is not None:
                return DirtyFlag(0)
            s = self.superficie
            self.vertexes = s.vertices.astype(np.float32)
            self.normals = (-s.normais if self.por_dentro else s.normais).astype(np.float32)
            self.colors = na_placa(s, self.faixa)
            self.faces = np.ascontiguousarray(s.faces[:, ::-1] if self.por_dentro else s.faces, dtype=np.uint32)
            return DirtyFlag.POSITION | DirtyFlag.NORMAL | DirtyFlag.COLOR | DirtyFlag.FACES

        def _por_textura(self) -> None:
            if self._textura is None:
                self._textura = GL.glGenTextures(1)
                GL.glBindTexture(GL.GL_TEXTURE_2D, self._textura)
                for qual, valor in ((GL.GL_TEXTURE_MIN_FILTER, GL.GL_NEAREST), (GL.GL_TEXTURE_MAG_FILTER, GL.GL_NEAREST),
                                    (GL.GL_TEXTURE_WRAP_S, GL.GL_CLAMP_TO_EDGE), (GL.GL_TEXTURE_WRAP_T, GL.GL_CLAMP_TO_EDGE)):
                    GL.glTexParameteri(GL.GL_TEXTURE_2D, qual, valor)
                # quatro bytes por cor: uma linha de três só se lê bem com o alinhamento de um byte
                com_alfa = np.column_stack([self.tabela, np.full(len(self.tabela), 255, dtype=np.uint8)])
                GL.glTexImage2D(GL.GL_TEXTURE_2D, 0, GL.GL_RGBA, len(self.tabela), 1, 0, GL.GL_RGBA, GL.GL_UNSIGNED_BYTE, com_alfa)
            else:
                GL.glBindTexture(GL.GL_TEXTURE_2D, self._textura)

        def paint(self) -> None:
            GL.glActiveTexture(GL.GL_TEXTURE0)
            self._por_textura()
            super().paint()
            GL.glBindTexture(GL.GL_TEXTURE_2D, 0)

        def largar(self) -> None:
            """A textura dela na placa, com o contexto da vista corrente; do resto trata o Qt."""
            if self._textura is not None:
                GL.glDeleteTextures(1, [self._textura])
                self._textura = None

    return SuperficieGL
