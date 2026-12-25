"""A VISTA 3D da aba Model (fase 5): a cena do domínio (core/geometria/cena3d.py) desenhada num GLViewWidget
(pyqtgraph.opengl). A tela não calcula nenhuma coordenada: ela só converte as peças em itens do OpenGL e pinta cada
uma pela cor do seu item (gui/desenhos/escala.py, a mesma dos desenhos 2D; sem conta, a cor neutra).

  - as malhas: uma só malha com a cor de cada vértice (cada peça tem os seus vértices), sombreada;
  - a linha de centro: segmentos com a largura FIXA na tela (LARGURA_LINHA px), pintados como o tubo — ela continua
    à vista quando o tubo, no diâmetro verdadeiro, fica fino demais para se ver; dentro do tubo, o tubo a esconde;
  - os caminhos das partículas do CFD: linhas finas com a cor da velocidade, dentro de um tubo aberto para o lado de quem olha;
  - as marcas dos componentes dos nós: pontos de tamanho fixo na tela; os textos; os eixos; o fundo (uma grade).

Girar: arrastar com o botão esquerdo. Mover: Ctrl + arrastar, ou o botão do meio. Aproximar: a roda. «Ajustar»
volta à vista inteira, na direção do isométrico (de −x, −y e de cima: o leste para a direita, o norte para a
esquerda), em perspectiva.

O OpenGL pode faltar (a tela sem placa de vídeo, a régua sem tela: a plataforma «offscreen» não cria contexto). A
vista então mostra o aviso no lugar do desenho, e a cena continua montada (`dados`): a régua confere os dados que
iriam ao OpenGL, não a imagem. A exportação grava PNG (a imagem da vista); a vista 3D não tem forma vetorial.
"""
from __future__ import annotations

import importlib
import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PyQt6.QtCore import QCoreApplication, QEvent, QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QOpenGLContext, QPainter, QVector3D
from PyQt6.QtWidgets import QLabel, QSizePolicy, QStackedLayout, QWidget

from core.geometria.cena3d import Cena3D, Escala3D
from core.geometria.grade3d import Grade3D
from gui.desenhos import cores_campo
from gui.desenhos.cena import COR_NEUTRA, COR_ROTULO
from idiomas import Tradutor

LARGURA_LINHA = 3.0          # a linha de centro, em pixels da tela
LARGURA_TRILHA = 1.5         # o caminho de uma partícula, idem
TAMANHO_MARCA = 11.0         # as marcas dos componentes dos nós, idem
TAMANHO_MARCA_PEQUENA = 5.0  # a de um mapa, que não pode tapar a cor que aponta
COR_MARCA_SEM_ITEM = "#1f2933"   # a marca do menor raio do riser (não é um componente)
COR_GRADE = "#dde3e9"       # as faces de uma malha do CFD fora do alvo: claras, para as linhas dela se verem
COR_LINHA_GRADE = "#323f4b"
OPACIDADE_LINHA_GRADE = 0.35   # as linhas da malha deixam ver a cor da face: numa malha fina elas cobriam o alvo inteiro
COR_EIXOS = "#7b8794"
COR_FUNDO = "#bcccdc"
COR_PLACA = "#ffffff"        # atrás da faixa de cores e em volta dos textos: a cor do fundo da vista
DIVISOES_FUNDO = 10          # as linhas da grade do fundo em cada direção
ELEVACAO = math.degrees(math.atan(1.0 / math.sqrt(2.0)))   # 35.26°: a direção (−1, −1, 1) do isométrico
AZIMUTE = 225.0
FOLGA = 1.10                 # a vista ajustada deixa 10 % de folga em volta da esfera que contém a cena
LUZ_AMBIENTE = 0.45          # a fração da cor que a face recebe mesmo de lado para a luz (o resto vem da lanterna)
LARGURA_FAIXA, ALTURA_FAIXA, FOLGA_FAIXA = 420.0, 12.0, 5.0   # a faixa de cores de um campo, em pixels da tela, e
FRACAO_FAIXA = 0.6           # a parte da largura da vista que ela ocupa, no máximo
DESLOCAMENTO_TEXTO = (8.0, -6.0)   # px na tela (para a direita, para cima) do ponto ao canto do texto: fora da marca
HALO_TEXTO = 1.5             # px do contorno branco dos textos: num tubo pintado de escuro eles não se liam
VOLTA_DO_HALO = tuple((HALO_TEXTO * math.cos(k * math.pi / 4.0), HALO_TEXTO * math.sin(k * math.pi / 4.0)) for k in range(8))
GESTOS_DO_USUARIO = frozenset({QEvent.Type.MouseButtonPress, QEvent.Type.Wheel, QEvent.Type.KeyPress})
_GL: bool | None = None      # o OpenGL desta tela (conferido uma vez)


def dividir_opengl() -> None:
    """Antes de criar a QApplication: as vistas 3D de janelas diferentes (a da aba Model e a do relatório do CFD) passam a dividir os recursos
    do OpenGL. O pyqtgraph compila os programas de desenho uma vez por processo e, sem isto, eles só existem na primeira vista: a segunda
    desenha sem as linhas e só o diz no terminal (BUGS.md §43)."""
    QCoreApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)


def gl_disponivel() -> bool:
    """Se esta tela cria um contexto OpenGL e o pyqtgraph.opengl importa (conferido uma vez por processo)."""
    global _GL
    if _GL is None:
        try:
            importlib.import_module("pyqtgraph.opengl")   # só a conferência: o pacote e o PyOpenGL instalados
        except ImportError:
            _GL = False
        else:
            _GL = QOpenGLContext().create()
    return _GL


def rgba(cor: str) -> tuple[float, float, float, float]:
    c = QColor(cor)
    return (c.redF(), c.greenF(), c.blueF(), 1.0)


@dataclass
class DadosGL:
    """O que vai ao OpenGL, já em arrays: a régua confere isto sem precisar da imagem."""

    vertices: np.ndarray                       # (N, 3) [m]
    faces: np.ndarray                          # (M, 3)
    cores_vertices: np.ndarray                 # (N, 4)
    linhas: np.ndarray                         # (2K, 3): os segmentos da linha de centro, aos pares
    cores_linhas: np.ndarray                   # (2K, 4)
    marcas: np.ndarray                         # (P, 3)
    cores_marcas: np.ndarray                   # (P, 4)
    grade_triangulos: np.ndarray               # (T, 3, 3): as faces de uma malha do CFD, cada uma com os seus vértices
    grade_cores: np.ndarray                    # (T, 4)
    grade_linhas: np.ndarray                   # (2L, 3): as linhas da malha, aos pares
    trilhas: np.ndarray                        # (2K, 3): os caminhos das partículas, aos pares
    cores_trilhas: np.ndarray                  # (2K, 4)
    textos: list[tuple[tuple[float, float, float], str]] = field(default_factory=list)
    eixos: np.ndarray | None = None            # (6, 3): os três eixos aos pares
    faixa: tuple[str, list[tuple[float, str]]] | None = None    # a das cores de um campo: (o nome dele, os números dela)
    centro: tuple[float, float, float] = (0.0, 0.0, 0.0)
    raio: float = 1.0                          # o raio da esfera em volta da caixa da cena, ou o do foco dela [m]
    frente: tuple[float, float, float] | None = None            # o que fica de frente ao ajustar (`direcao_ajustada`)
    olhar: tuple[float, float, float] | None = None             # a direção exata para quem olha
    tamanho_marcas: float = TAMANHO_MARCA


def dados(cena: Cena3D, cores: dict[int, str], t: Tradutor) -> DadosGL:
    """A cena → os arrays do OpenGL, cada peça com a cor do seu item (`cores`, a escala da perda) ou a neutra."""
    def cor(item: int | None, sem_item: str = COR_NEUTRA) -> tuple[float, float, float, float]:
        return rgba(cores.get(item, COR_NEUTRA) if item is not None else sem_item)

    vertices: list[tuple[float, float, float]] = []
    faces: list[tuple[int, int, int]] = []
    cores_v: list[tuple[float, float, float, float]] = []
    for peca in cena.pecas:
        base = len(vertices)
        vertices.extend(peca.malha.vertices)
        faces.extend((a + base, b + base, c + base) for a, b, c in peca.malha.faces)
        cores_v.extend([cor(peca.item)] * len(peca.malha.vertices))
    pares: list[tuple[float, float, float]] = []
    cores_l: list[tuple[float, float, float, float]] = []
    for linha in cena.linhas:
        c = cor(linha.item)
        for a, b in zip(linha.pontos, linha.pontos[1:]):
            pares += [a, b]
            cores_l += [c, c]
    triangulos = [g.vertices[g.faces] for g in cena.grades]
    cores_g = [_cores_da_grade(g, cores, cena.escala) for g in cena.grades]
    linhas_g = [g.vertices[g.arestas].reshape(-1, 3) for g in cena.grades]
    textos = [(r.ponto, t(r.chave, **dict(r.campos))) for r in cena.rotulos]
    eixos = None
    if cena.eixos is not None:
        o, comprimento = cena.eixos
        eixos = np.array([o, (o[0] + comprimento, o[1], o[2]), o, (o[0], o[1] + comprimento, o[2]),
                          o, (o[0], o[1], o[2] + comprimento)], dtype=float)
    # a esfera do ajuste contém a cena E os eixos: com a caixa só da cena, o ajuste numa vista baixa e larga cortava
    # os eixos embaixo (captura da janela real, fase 5; BUGS.md §18 g)
    pontos = cena.pontos() + ([tuple(p) for p in eixos.tolist()] if eixos is not None else [])
    caixa = (tuple(min(p[k] for p in pontos) for k in range(3)), tuple(max(p[k] for p in pontos) for k in range(3)))
    centro = tuple((caixa[0][k] + caixa[1][k]) / 2.0 for k in range(3))
    raio = math.dist(caixa[0], caixa[1]) / 2.0
    if cena.foco is not None:
        centro, raio = cena.foco
    return DadosGL(np.array(vertices, dtype=float).reshape(-1, 3), np.array(faces, dtype=np.int64).reshape(-1, 3),
                   np.array(cores_v, dtype=float).reshape(-1, 4), np.array(pares, dtype=float).reshape(-1, 3),
                   np.array(cores_l, dtype=float).reshape(-1, 4),
                   np.array([m.ponto for m in cena.marcas], dtype=float).reshape(-1, 3),
                   np.array([cor(m.item, COR_MARCA_SEM_ITEM) for m in cena.marcas], dtype=float).reshape(-1, 4),
                   np.concatenate([*triangulos, np.empty((0, 3, 3))]), np.concatenate([*cores_g, np.empty((0, 4))]),
                   np.concatenate([*linhas_g, np.empty((0, 3))]), *_das_trilhas(cena),
                   textos, eixos, _faixa(cena.escala, t), centro, raio if raio > 0.0 else 1.0, cena.frente, cena.olhar,
                   TAMANHO_MARCA_PEQUENA if cena.marcas_pequenas else TAMANHO_MARCA)


def _faixa(escala: Escala3D | None, t: Tradutor) -> tuple[str, list[tuple[float, str]]] | None:
    if escala is None:
        return None
    nome = f"{t(escala.chave)} [{escala.unidade}]" if escala.unidade else t(escala.chave)
    return nome, [(fracao, t.numero(valor)) for fracao, valor in cores_campo.marcas(escala.minimo, escala.maximo)]


def _cores_da_grade(g: Grade3D, cores: dict[int, str], escala: Escala3D | None) -> np.ndarray:
    """(M, 4): a do valor de cada triângulo ou, sem valores, a do item da grade."""
    if g.valores is None or escala is None:
        return np.tile(rgba(cores.get(g.item, COR_GRADE) if g.item is not None else COR_GRADE), (len(g.faces), 1))
    return _cores_dos_valores(g.valores, escala)


def _cores_dos_valores(valores: np.ndarray, escala: Escala3D) -> np.ndarray:
    tabela = np.column_stack([cores_campo.TABELA / 255.0, np.ones(cores_campo.N_CORES)])
    return tabela[cores_campo.niveis(valores, escala.minimo, escala.maximo)]


def _das_trilhas(cena: Cena3D) -> tuple[np.ndarray, np.ndarray]:
    """Os pontos aos pares e a cor de cada um; vazios sem elas."""
    if cena.trilhas is None:
        return np.empty((0, 3)), np.empty((0, 4))
    return cena.trilhas.pares.reshape(-1, 3), np.repeat(_cores_dos_valores(cena.trilhas.valores, cena.escala), 2, axis=0)


_SOMBRA = None


def _sombra():
    """O sombreamento das malhas: a luz vem de junto do observador (a «lanterna»), um pouco de cima e da esquerda,
    e a face voltada para quem olha fica clara: cor·(LUZ_AMBIENTE + (1 − LUZ_AMBIENTE)·max(n·L, 0)). O «shaded» do
    pyqtgraph ilumina por trás (a luz em (1, −1, −1) no espaço da câmera) e escurecia a face à vista até o azul quase
    virar preto (captura da fase 5): a cor é a leitura da perda, tem de se ver."""
    global _SOMBRA
    if _SOMBRA is None:
        from pyqtgraph.opengl import shaders
        _SOMBRA = shaders.ShaderProgram("erosao_lanterna", [
            shaders.VertexShader("""
                uniform mat4 u_mvp;
                uniform mat3 u_normal;
                attribute vec4 a_position;
                attribute vec3 a_normal;
                attribute vec4 a_color;
                varying vec4 v_color;
                varying vec3 v_normal;
                void main() {
                    v_normal = normalize(u_normal * a_normal);
                    v_color = a_color;
                    gl_Position = u_mvp * a_position;
                }
            """),
            shaders.FragmentShader("""
                #ifdef GL_ES
                precision mediump float;
                #endif
                varying vec4 v_color;
                varying vec3 v_normal;
                void main() {
                    float p = max(dot(normalize(v_normal), normalize(vec3(-0.3, 0.4, 1.0))), 0.0);
                    gl_FragColor = vec4(v_color.rgb * (%s + %s * p), v_color.a);
                }
            """ % (repr(LUZ_AMBIENTE), repr(1.0 - LUZ_AMBIENTE))),
        ])
    return _SOMBRA


_TEXTO = None


def _classe_texto():
    """O texto do OpenGL com o canto deslocado DESLOCAMENTO_TEXTO pixels do ponto. O GLTextItem põe o canto de baixo
    à esquerda do texto NO ponto: o texto cobria a marca do nó e o começo da linha (captura da janela real, fase 5;
    BUGS.md §18 f). O deslocamento é na tela, o mesmo em qualquer zoom; a classe nasce na primeira vez (o
    pyqtgraph.opengl só se importa com o OpenGL presente)."""
    global _TEXTO
    if _TEXTO is None:
        from pyqtgraph.opengl import GLTextItem

        class TextoAoLado(GLTextItem):
            def align_text(self, pos):
                pos = super().align_text(pos)
                pos.setX(pos.x() + DESLOCAMENTO_TEXTO[0])
                pos.setY(pos.y() + DESLOCAMENTO_TEXTO[1])
                return pos

            def paint(self) -> None:
                if self.text:
                    self.setupGLState()
                    lugar = self.align_text(self.compute_projection().map(QVector3D(*self.pos)).toPointF())
                    pintor = QPainter(self.view())
                    pintor.setPen(QColor(COR_PLACA))
                    pintor.setFont(self.font)
                    pintor.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing)
                    for x, y in VOLTA_DO_HALO:
                        pintor.drawText(lugar + QPointF(x, y), self.text)
                    pintor.end()
                super().paint()

        _TEXTO = TextoAoLado
    return _TEXTO


_FAIXA = None


def _classe_faixa():
    """A faixa de cores por cima da vista, embaixo no meio, com o tamanho dela em pixels: gira-se o tubo e ela fica. Como o texto do
    pyqtgraph, ela se pinta com o QPainter da vista, e sai na imagem exportada. A classe nasce na primeira vez (`_classe_texto`)."""
    global _FAIXA
    if _FAIXA is None:
        from OpenGL import GL
        from pyqtgraph.opengl.GLGraphicsItem import GLGraphicsItem

        class Faixa(GLGraphicsItem):
            def __init__(self, nome: str, marcas: list[tuple[float, str]]) -> None:
                super().__init__()
                self.nome, self.marcas = nome, marcas
                self.setGLOptions({GL.GL_DEPTH_TEST: False, GL.GL_BLEND: True, GL.GL_CULL_FACE: False,
                                   "glBlendFunc": (GL.GL_SRC_ALPHA, GL.GL_ONE_MINUS_SRC_ALPHA)})

            def paint(self) -> None:
                self.setupGLState()
                vista = self.view()
                pintor = QPainter(vista)
                pintor.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing)
                pintar_faixa(pintor, vista.width(), vista.height(), self.nome, self.marcas)
                pintor.end()

        _FAIXA = Faixa
    return _FAIXA


def pintar_faixa(pintor: QPainter, largura: int, altura: int, nome: str, marcas: list[tuple[float, str]]) -> None:
    """`marcas`: (a fração da faixa, o número). Atrás dela vai uma placa branca: o tubo passa por baixo, e um texto escuro sobre uma cor
    escura do campo não se lê."""
    fonte = QFont()
    fonte.setPointSize(9)
    pintor.setFont(fonte)
    medidas = pintor.fontMetrics()
    comprimento = min(LARGURA_FAIXA, FRACAO_FAIXA * largura)
    caixa = QRectF((largura - comprimento) / 2.0, altura - ALTURA_FAIXA - 2.0 * FOLGA_FAIXA - medidas.height(), comprimento,
                   ALTURA_FAIXA)
    textos = [(largura / 2.0, caixa.top() - FOLGA_FAIXA - medidas.descent(), nome)]
    textos += [(caixa.left() + fracao * caixa.width(), caixa.bottom() + FOLGA_FAIXA + medidas.ascent(), numero) for fracao, numero in marcas]
    placa = QRectF(caixa)
    for x, y, texto in textos:
        avanco = medidas.horizontalAdvance(texto)
        placa = placa.united(QRectF(x - avanco / 2.0, y - medidas.ascent(), avanco, medidas.height()))
    pintor.fillRect(placa.adjusted(-FOLGA_FAIXA, -FOLGA_FAIXA, FOLGA_FAIXA, FOLGA_FAIXA), QColor(COR_PLACA))
    pintor.setPen(QColor(COR_ROTULO))
    pintor.setBrush(cores_campo.faixa(caixa))
    pintor.drawRect(caixa)
    for x, y, texto in textos:
        pintor.drawText(QPointF(x - medidas.horizontalAdvance(texto) / 2.0, y), texto)


def distancia_ajustada(raio: float, fov_graus: float, largura: int, altura: int) -> float:
    """A distância da câmera que põe a esfera de raio `raio` inteira na vista: raio·FOLGA/sin(meio ângulo), com o
    MENOR dos dois meios ângulos (o fov do pyqtgraph é o horizontal; o vertical sai da proporção da vista)."""
    meio_h = math.radians(fov_graus) / 2.0
    meio_v = math.atan(math.tan(meio_h) * altura / largura) if largura > 0 and altura > 0 else meio_h
    return FOLGA * raio / math.sin(min(meio_h, meio_v))


def direcao_ajustada(frente: tuple[float, float, float] | None, olhar: tuple[float, float, float] | None = None) -> tuple[float, float]:
    """(a elevação, o azimute) da câmera em graus: a direção do isométrico ou, com `frente`, a das oito iguais a ela, uma por canto do cubo,
    que mais de frente a vê: sempre a menos de 55°. Com `olhar`, a direção dada."""
    if olhar is not None:
        x, y, z = olhar
        return math.degrees(math.atan2(z, math.hypot(x, y))), math.degrees(math.atan2(y, x)) % 360.0
    if frente is None:
        return ELEVACAO, AZIMUTE
    x, y, z = (1.0 if c >= 0.0 else -1.0 for c in frente)
    return math.copysign(ELEVACAO, z), math.degrees(math.atan2(y, x)) % 360.0


class Vista3D(QWidget):
    def __init__(self, t: Tradutor, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.t = t
        self.cena: Cena3D | None = None
        self.cores: dict[int, str] = {}
        self.dados: DadosGL | None = None
        self.aviso = QLabel()
        self.aviso.setWordWrap(True)
        self.gl = None                      # o GLViewWidget, criado só quando o OpenGL existe
        self.ajustada = False               # a câmera é a do «Ajustar» (nenhum gesto do usuário depois): vigiar()
        self.pilha = QStackedLayout(self)
        self.pilha.addWidget(self.aviso)
        if gl_disponivel():
            import pyqtgraph.opengl as gl
            self.gl = gl.GLViewWidget()
            self.gl.setBackgroundColor("w")
            self.gl.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            self.pilha.addWidget(self.gl)
            self.vigiar(self.gl)
        self.traduzir(t)

    def traduzir(self, t: Tradutor) -> None:
        """Os textos da vista; a cena se refaz quando a aba Model a mostra de novo (os textos dela vêm de `t`)."""
        self.t = t
        self.aviso.setText(t("ui.des3d.sem_opengl"))

    def mostrar(self, cena: Cena3D, cores: dict[int, str]) -> None:
        self.cena, self.cores = cena, dict(cores)
        self.dados = dados(cena, self.cores, self.t)
        if self.gl is None:
            self.pilha.setCurrentWidget(self.aviso)
            return
        self._montar()
        self.pilha.setCurrentWidget(self.gl)
        self.ajustar()

    def _montar(self) -> None:
        import pyqtgraph.opengl as gl
        from OpenGL import GL
        vista, d = self.gl, self.dados
        for item in list(vista.items):
            vista.removeItem(item)
        if len(d.faces):
            malha = gl.MeshData(vertexes=d.vertices, faces=d.faces, vertexColors=d.cores_vertices)
            vista.addItem(gl.GLMeshItem(meshdata=malha, smooth=True, shader=_sombra(), glOptions="opaque"))
        if len(d.grade_triangulos):
            # as faces recuadas na profundidade (o polygon offset), para as linhas da malha, que moram no mesmo lugar, saírem
            # inteiras por cima delas; as linhas passam pelo teste de profundidade: as do outro lado do tubo não aparecem
            cores = np.repeat(d.grade_cores[:, None], 3, axis=1)
            opcoes = {GL.GL_DEPTH_TEST: True, GL.GL_BLEND: False, GL.GL_CULL_FACE: self.cena.por_dentro,
                      GL.GL_POLYGON_OFFSET_FILL: True, "glPolygonOffset": (1.0, 1.0)}
            triangulos = d.grade_triangulos
            if self.cena.por_dentro:
                # as faces viradas ao contrário: a normal passa a apontar para dentro do tubo, a lanterna ilumina o lado que se vê, e o
                # OpenGL tira as que dão as costas a quem olha, que são as da frente
                triangulos, opcoes["glCullFace"] = triangulos[:, ::-1], (GL.GL_BACK,)
            vista.addItem(gl.GLMeshItem(meshdata=gl.MeshData(vertexes=triangulos, vertexColors=cores), smooth=False, shader=_sombra(),
                                        glOptions=opcoes))
        if len(d.grade_linhas):
            vista.addItem(gl.GLLinePlotItem(pos=d.grade_linhas, color=(*rgba(COR_LINHA_GRADE)[:3], OPACIDADE_LINHA_GRADE),
                                            width=1.0, mode="lines",
                                            glOptions={GL.GL_DEPTH_TEST: True, GL.GL_BLEND: True, GL.GL_CULL_FACE: False,
                                                       GL.GL_POLYGON_OFFSET_FILL: False,
                                                       "glBlendFunc": (GL.GL_SRC_ALPHA, GL.GL_ONE_MINUS_SRC_ALPHA)}))
        if len(d.trilhas):
            vista.addItem(gl.GLLinePlotItem(pos=d.trilhas, color=d.cores_trilhas, width=LARGURA_TRILHA, mode="lines", antialias=True,
                                            glOptions={GL.GL_DEPTH_TEST: True, GL.GL_BLEND: True, GL.GL_CULL_FACE: False,
                                                       "glBlendFunc": (GL.GL_SRC_ALPHA, GL.GL_ONE_MINUS_SRC_ALPHA)}))
        # as linhas e as marcas POR CIMA (sem o teste de profundidade) e misturadas pelo alfa: com o teste, o tubo de
        # um pixel cobria a linha aos pedaços (a linha pontilhada da captura da fase 5); o padrão do pyqtgraph
        # («additive») soma a cor ao fundo e, no fundo branco, a linha some. De perto a linha fica sobre o eixo do tubo.
        por_cima = {GL.GL_DEPTH_TEST: False, GL.GL_BLEND: True, GL.GL_CULL_FACE: False,
                    "glBlendFunc": (GL.GL_SRC_ALPHA, GL.GL_ONE_MINUS_SRC_ALPHA)}
        if len(d.linhas):
            vista.addItem(gl.GLLinePlotItem(pos=d.linhas, color=d.cores_linhas, width=LARGURA_LINHA, mode="lines",
                                            antialias=True, glOptions=por_cima))
        if len(d.marcas):
            vista.addItem(gl.GLScatterPlotItem(pos=d.marcas, color=d.cores_marcas, size=d.tamanho_marcas, pxMode=True,
                                               glOptions=por_cima))
        if d.eixos is not None:
            vista.addItem(gl.GLLinePlotItem(pos=d.eixos, color=rgba(COR_EIXOS), width=2.0, mode="lines",
                                            glOptions=por_cima))
        fundo = self.cena.fundo
        if fundo is not None:
            grade = gl.GLGridItem(color=QColor(COR_FUNDO))
            grade.setSize(fundo.x1 - fundo.x0, fundo.y1 - fundo.y0)
            grade.setSpacing((fundo.x1 - fundo.x0) / DIVISOES_FUNDO, (fundo.y1 - fundo.y0) / DIVISOES_FUNDO)
            grade.translate((fundo.x0 + fundo.x1) / 2.0, (fundo.y0 + fundo.y1) / 2.0, fundo.z)
            vista.addItem(grade)
        fonte = QFont()
        fonte.setPointSize(9)
        texto_ao_lado = _classe_texto()
        for ponto, texto in d.textos:
            vista.addItem(texto_ao_lado(pos=ponto, text=texto, color=QColor(COR_ROTULO), font=fonte))
        if d.faixa is not None:
            vista.addItem(_classe_faixa()(*d.faixa))

    def vigiar(self, gl: QWidget) -> None:
        """Acompanha a vista do OpenGL: enquanto ela está AJUSTADA (o «Ajustar» foi o último gesto), mudar de tamanho
        refaz o ajuste — a distância depende da proporção da vista, e o ajuste feito antes do layout final (a vista
        ainda no tamanho velho) deixava o riser cortado numa vista baixa e larga (captura da janela real, fase 5;
        BUGS.md §18 h). Depois que o usuário gira, move ou aproxima (o mouse, a roda, o teclado), a câmera dele fica:
        mudar de tamanho não a desfaz."""
        gl.installEventFilter(self)

    def eventFilter(self, objeto, evento) -> bool:  # noqa: N802 (nome do Qt)
        if objeto is self.gl:
            tipo = evento.type()
            if tipo in GESTOS_DO_USUARIO:
                self.ajustada = False
            elif tipo == QEvent.Type.Resize and self.ajustada:
                self.ajustar()
        return super().eventFilter(objeto, evento)

    def ajustar(self) -> None:
        """A vista inteira, na direção do isométrico (o docstring do módulo) ou na do canto que vê o que a cena quer à frente."""
        if self.gl is None or self.dados is None:
            return
        d = self.dados
        distancia = distancia_ajustada(d.raio, self.gl.opts["fov"], self.gl.width(), self.gl.height())
        elevacao, azimute = direcao_ajustada(d.frente, d.olhar)
        self.gl.setCameraPosition(pos=QVector3D(*d.centro), distance=distancia, elevation=elevacao, azimuth=azimute)
        self.ajustada = True

    def exportar(self, caminho: Path) -> None:
        """A imagem da vista em PNG (outra extensão: ValueError; sem OpenGL: RuntimeError)."""
        if caminho.suffix.lower() != ".png":
            raise ValueError(caminho.suffix)
        if self.gl is None:
            raise RuntimeError("sem OpenGL")
        if not self.gl.grabFramebuffer().save(str(caminho)):
            raise OSError(str(caminho))
