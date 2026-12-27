"""A VISTA 3D da aba Model (fase 5): a cena do domínio (core/geometria/cena3d.py) desenhada num GLViewWidget
(pyqtgraph.opengl). A tela não calcula nenhuma coordenada: ela só converte as peças em itens do OpenGL e pinta cada
uma pela cor do seu item (gui/desenhos/escala.py, a mesma dos desenhos 2D; sem conta, a cor neutra).

  - as malhas: uma só malha com a cor de cada vértice (cada peça tem os seus vértices), sombreada;
  - a linha de centro: segmentos com a largura FIXA na tela (LARGURA_LINHA px), pintados como o tubo — ela continua
    à vista quando o tubo, no diâmetro verdadeiro, fica fino demais para se ver; dentro do tubo, o tubo a esconde;
  - os caminhos das partículas do CFD: linhas finas com a cor da velocidade, dentro de um tubo aberto para o lado de quem olha;
  - as marcas dos componentes dos nós: pontos de tamanho fixo na tela; os textos; os eixos; o fundo (uma grade).

O mouse e o teclado são os de gui/vista3d/navegador.py, e as vistas padrão e as preferências, as de gui/vista3d/comandos.py. Uma cena abre
inteira, na direção do isométrico (de −x, −y e de cima: o leste para a direita, o norte para a esquerda), em perspectiva; mostrada outra vez no
mesmo lugar do mundo (outro campo da mesma malha, outra língua), a câmera fica onde o usuário a deixou.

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
from PyQt6.QtCore import QCoreApplication, QEvent, QPointF, QRectF, Qt, QTimer
from PyQt6.QtGui import QColor, QFont, QFontMetricsF, QOpenGLContext, QPainter, QPen, QVector3D, QVector4D
from PyQt6.QtWidgets import QLabel, QSizePolicy, QStackedLayout, QWidget

from core.geometria import camera3d as c3
from core.geometria.camera3d import Camera
from core.geometria.cena3d import Cena3D, Escala3D
from core.geometria.exibicao import Exibicao
from core.geometria.grade3d import Grade3D
from core.geometria.lado_livre import Caixa, sem_sobrepor
from core.geometria.malha3d import Ponto3
from gui.desenhos import cores_campo
from gui.desenhos.cena import COR_NEUTRA, COR_ROTULO, FOLGA_NUMEROS_PX
from gui.vista3d import triade
from gui.vista3d.comandos import ComandosVista3D
from gui.vista3d.navegador import MARCA_DEPOIS_DO_CLIQUE, Navegador
from gui.vista3d.superficie_gl import classe_superficie
from gui.vista3d.tela_gl import classe_pintada, classe_tela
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
FOLGA = 1.10                 # a vista ajustada deixa 10 % de folga em volta da esfera que contém a cena
LUZ_AMBIENTE = 0.45          # a fração da cor que a face recebe mesmo de lado para a luz (o resto vem da lanterna)
LARGURA_FAIXA, ALTURA_FAIXA, FOLGA_FAIXA = 420.0, 12.0, 5.0   # a faixa de cores de um campo, em pixels da tela, e
FRACAO_FAIXA = 0.6           # a parte da largura da vista que ela ocupa, no máximo
LARGURA_DAS_DUAS = LARGURA_FAIXA + 2.0 * (2.0 * triade.RAIO + 60.0)      # a da vista em que a faixa e a tríade cabem lado a lado [px]
DESLOCAMENTO_TEXTO = (8.0, -6.0)   # px na tela (para a direita, para cima) do ponto ao canto do texto: fora da marca
HALO_TEXTO = 1.5             # px do contorno branco dos textos: num tubo pintado de escuro eles não se liam
VOLTA_DO_HALO = tuple((HALO_TEXTO * math.cos(k * math.pi / 4.0), HALO_TEXTO * math.sin(k * math.pi / 4.0)) for k in range(8))
ALCANCE_DA_LINHA = 6.0       # px: um clique até aqui da linha de centro é nela, com o tubo fino demais para se acertar
COR_CENTRO_DE_GIRO, RAIO_CENTRO_DE_GIRO = "#d92d20", 4.5     # a marca do ponto em volta do qual se gira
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


def sem_opengl() -> None:
    """Antes de criar a QApplication: nenhuma vista 3D deste processo toca no OpenGL, e cada uma mostra o aviso no lugar da imagem."""
    global _GL
    _GL = False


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
    lados: list[tuple[float, float, float] | None] = field(default_factory=list)       # para onde cada texto corre (Rotulo3D.para)
    eixos: np.ndarray | None = None            # (6, 3): os três eixos aos pares
    faixa: tuple[str, list[tuple[float, str]]] | None = None    # a das cores de um campo: (o nome dele, os números dela)
    centro: tuple[float, float, float] = (0.0, 0.0, 0.0)
    raio: float = 1.0                          # o raio da esfera em volta da caixa da cena, ou o do foco dela [m]
    esfera: tuple[tuple[float, float, float], float] = ((0.0, 0.0, 0.0), 1.0)    # a que contém tudo, com foco ou sem ele
    frente: tuple[float, float, float] | None = None            # o que fica de frente ao ajustar (`direcao_ajustada`)
    olhar: tuple[float, float, float] | None = None             # a direção exata para quem olha
    tamanho_marcas: float = TAMANHO_MARCA


def dados(cena: Cena3D, cores: dict[int, str], t: Tradutor, exibicao: Exibicao = Exibicao()) -> DadosGL:
    """A cena → os arrays do OpenGL, cada peça com a cor do seu item (`cores`, a escala da perda) ou a neutra. `exibicao`: as cores de um campo do CFD."""
    do_campo = cores_campo.de(exibicao)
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
    cores_g = [_cores_da_grade(g, cores, cena.escala, do_campo) for g in cena.grades]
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
    esfera = (centro, raio)
    if cena.foco is not None:
        centro, raio = cena.foco
    return DadosGL(np.array(vertices, dtype=float).reshape(-1, 3), np.array(faces, dtype=np.int64).reshape(-1, 3),
                   np.array(cores_v, dtype=float).reshape(-1, 4), np.array(pares, dtype=float).reshape(-1, 3),
                   np.array(cores_l, dtype=float).reshape(-1, 4),
                   np.array([m.ponto for m in cena.marcas], dtype=float).reshape(-1, 3),
                   np.array([cor(m.item, COR_MARCA_SEM_ITEM) for m in cena.marcas], dtype=float).reshape(-1, 4),
                   np.concatenate([*triangulos, np.empty((0, 3, 3))]), np.concatenate([*cores_g, np.empty((0, 4))]),
                   np.concatenate([*linhas_g, np.empty((0, 3))]), *_das_trilhas(cena, do_campo),
                   textos, [r.para for r in cena.rotulos], eixos, _faixa(cena.escala, t, do_campo),
                   centro, raio if raio > 0.0 else 1.0, esfera, cena.frente, cena.olhar,
                   TAMANHO_MARCA_PEQUENA if cena.marcas_pequenas else TAMANHO_MARCA)


def _faixa(escala: Escala3D | None, t: Tradutor, do_campo: cores_campo.Cores) -> tuple[str, list[tuple[float, str]]] | None:
    if escala is None:
        return None
    nome = escala.nome or t(escala.chave)
    return f"{nome} [{escala.unidade}]" if escala.unidade else nome, [(fracao, t.numero(valor)) for fracao, valor in do_campo.marcas(escala.faixa)]


def _cores_da_grade(g: Grade3D, cores: dict[int, str], escala: Escala3D | None, do_campo: cores_campo.Cores) -> np.ndarray:
    """(M, 4): a do valor de cada triângulo ou, sem valores, a do item da grade."""
    if g.valores is None or escala is None:
        return np.tile(rgba(cores.get(g.item, COR_GRADE) if g.item is not None else COR_GRADE), (len(g.faces), 1))
    return _cores_dos_valores(g.valores, escala, do_campo)


def _cores_dos_valores(valores: np.ndarray, escala: Escala3D, do_campo: cores_campo.Cores) -> np.ndarray:
    tabela = np.column_stack([do_campo.tabela / 255.0, np.ones(do_campo.n)])
    return tabela[do_campo.niveis(valores, escala.faixa)]


def _das_trilhas(cena: Cena3D, do_campo: cores_campo.Cores) -> tuple[np.ndarray, np.ndarray]:
    """Os pontos aos pares e a cor de cada um; vazios sem elas."""
    if cena.trilhas is None:
        return np.empty((0, 3)), np.empty((0, 4))
    return cena.trilhas.pares.reshape(-1, 3), np.repeat(_cores_dos_valores(cena.trilhas.valores, cena.escala, do_campo), 2, axis=0)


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
            def __init__(self, para: tuple[float, float, float] | None, vizinhos: list[TextoAoLado], **dados) -> None:
                super().__init__(**dados)
                self.para = para
                self.vizinhos = vizinhos       # todos os textos da vista, este também
                self.lugar, self.caixa = QPointF(), (0.0, 0.0, 0.0, 0.0)
                vizinhos.append(self)

            def _para_a_esquerda(self) -> bool:
                if self.para is None:
                    return False
                projecao = self.compute_projection()
                return projecao.map(QVector3D(*self.para)).x() < projecao.map(QVector3D(*self.pos)).x()

            def _lugares(self) -> list[tuple[QPointF, Caixa]]:
                """Onde o texto pode ficar, por ordem de preferência: o começo da linha de base e a caixa das letras. Primeiro do lado dele, um pouco
                acima do ponto; depois do mesmo lado, abaixo; depois do outro lado."""
                medida = QFontMetricsF(self.font)
                largura = medida.horizontalAdvance(self.text)
                ponto = self.compute_projection().map(QVector3D(*self.pos)).toPointF()
                direita, esquerda = ponto.x() + DESLOCAMENTO_TEXTO[0], ponto.x() - DESLOCAMENTO_TEXTO[0] - largura
                acima, abaixo = ponto.y() + DESLOCAMENTO_TEXTO[1], ponto.y() - DESLOCAMENTO_TEXTO[1] + medida.capHeight()
                lados = (esquerda, direita) if self._para_a_esquerda() else (direita, esquerda)
                return [(QPointF(x, y), (x, y - medida.ascent(), x + largura, y + medida.descent())) for x in lados for y in (acima, abaixo)]

            def _distribuir(self) -> None:
                """O lugar de todos os textos com a câmera deste quadro: um texto não cobre outro («inlet» por cima de «Up (z)»)."""
                a_vista = [texto for texto in self.vizinhos if texto.text and not texto._atras()]
                lugares = [texto._lugares() for texto in a_vista]
                for texto, opcoes, k in zip(a_vista, lugares, sem_sobrepor([caixa for _, caixa in opcoes] for opcoes in lugares)):
                    texto.lugar, texto.caixa = opcoes[k]

            def align_text(self, pos: QPointF) -> QPointF:
                return QPointF(self.lugar)

            def _atras(self) -> bool:
                """Atrás de quem olha: a projeção punha o texto, espelhado, no meio da vista de perto."""
                return self.mvpMatrix().map(QVector4D(*self.pos, 1.0)).w() <= 0.0

            def paint(self) -> None:
                if self is self.vizinhos[0]:      # o primeiro que a vista pinta em cada quadro
                    self._distribuir()
                if self._atras():
                    return
                if self.text:
                    self.setupGLState()
                    pintor = QPainter(self.view())
                    pintor.setPen(QColor(COR_PLACA))
                    pintor.setFont(self.font)
                    pintor.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing)
                    for x, y in VOLTA_DO_HALO:
                        pintor.drawText(self.lugar + QPointF(x, y), self.text)
                    pintor.end()
                super().paint()

        _TEXTO = TextoAoLado
    return _TEXTO


def pintar_faixa(pintor: QPainter, largura: int, altura: int, nome: str, marcas: list[tuple[float, str]], cores: cores_campo.Cores) -> None:
    """`marcas`: (a fração da faixa, o número); os números que não cabem lado a lado saem um sim e um não. Atrás dela vai uma placa branca: o tubo passa por
    baixo, e um texto escuro sobre uma cor escura do campo não se lê."""
    fonte = QFont()
    fonte.setPointSize(9)
    pintor.setFont(fonte)
    medidas = pintor.fontMetrics()
    comprimento = min(LARGURA_FAIXA, FRACAO_FAIXA * largura)
    caixa = QRectF((largura - comprimento) / 2.0, altura - ALTURA_FAIXA - 2.0 * FOLGA_FAIXA - medidas.height(), comprimento,
                   ALTURA_FAIXA)
    marcas = _que_cabem(marcas, [medidas.horizontalAdvance(numero) for _fracao, numero in marcas], caixa.width())
    textos = [(largura / 2.0, caixa.top() - FOLGA_FAIXA - medidas.descent(), nome)]
    textos += [(caixa.left() + fracao * caixa.width(), caixa.bottom() + FOLGA_FAIXA + medidas.ascent(), numero) for fracao, numero in marcas]
    placa = QRectF(caixa)
    for x, y, texto in textos:
        avanco = medidas.horizontalAdvance(texto)
        placa = placa.united(QRectF(x - avanco / 2.0, y - medidas.ascent(), avanco, medidas.height()))
    pintor.fillRect(placa.adjusted(-FOLGA_FAIXA, -FOLGA_FAIXA, FOLGA_FAIXA, FOLGA_FAIXA), QColor(COR_PLACA))
    cores.pintar_faixa(pintor, caixa)
    pintor.setPen(QColor(COR_ROTULO))
    pintor.setBrush(Qt.BrushStyle.NoBrush)
    pintor.drawRect(caixa)
    for x, y, texto in textos:
        pintor.drawText(QPointF(x - medidas.horizontalAdvance(texto) / 2.0, y), texto)


def _que_cabem(marcas: list[tuple[float, str]], larguras: list[int], comprimento: float) -> list[tuple[float, str]]:
    ultimo = len(marcas) - 1
    for passo in range(1, ultimo):
        quais = list(range(0, ultimo + 1, passo))
        if ultimo % passo == 0 and all((marcas[b][0] - marcas[a][0]) * comprimento >= (larguras[a] + larguras[b]) / 2.0 + FOLGA_NUMEROS_PX
                                       for a, b in zip(quais, quais[1:])):
            return [marcas[i] for i in quais]
    return marcas[::max(ultimo, 1)]


def altura_da_faixa() -> float:
    """[px] A da placa dela, do pé da vista ao alto."""
    fonte = QFont()
    fonte.setPointSize(9)
    return ALTURA_FAIXA + 4.0 * FOLGA_FAIXA + 2.0 * QFontMetricsF(fonte).height()


def direcao_ajustada(frente: tuple[float, float, float] | None, olhar: tuple[float, float, float] | None = None) -> tuple[float, float]:
    """(a elevação, o azimute) da câmera em graus: a direção do isométrico ou, com `frente`, a das oito iguais a ela, uma por canto do cubo,
    que mais de frente a vê: sempre a menos de 55°. Com `olhar`, a direção dada."""
    if olhar is not None:
        x, y, z = olhar
        return math.degrees(math.atan2(z, math.hypot(x, y))), math.degrees(math.atan2(y, x)) % 360.0
    if frente is None:
        return c3.ELEVACAO_ISOMETRICA, c3.AZIMUTE_ISOMETRICO
    x, y, z = (1.0 if c >= 0.0 else -1.0 for c in frente)
    return math.copysign(c3.ELEVACAO_ISOMETRICA, z), math.degrees(math.atan2(y, x)) % 360.0


class Vista3D(QWidget):
    def __init__(self, t: Tradutor, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.t = t
        self.cena: Cena3D | None = None
        self.cores: dict[int, str] = {}
        self.exibicao = Exibicao()
        self.dados: DadosGL | None = None
        self.aviso = QLabel()
        self.aviso.setWordWrap(True)
        self.gl = None                      # a tela do OpenGL (gui/vista3d/tela_gl.py), criada só quando ele existe
        self.navegador: Navegador | None = None
        self.comandos = ComandosVista3D(t, self)
        self._ajuste: tuple[Ponto3, float] | None = None     # o centro e a distância do último ajuste (`ajustada`)
        self._centro_de_giro: Ponto3 | None = None           # o que está marcado na vista
        self._apagar_marca = QTimer(self)
        self._apagar_marca.setSingleShot(True)
        self._apagar_marca.setInterval(int(1000.0 * MARCA_DEPOIS_DO_CLIQUE))
        self._apagar_marca.timeout.connect(lambda: self._marcar_centro(None))
        self._triangulos = np.empty((0, 3, 3))               # os das peças, para achar o ponto debaixo do cursor
        self.pilha = QStackedLayout(self)
        self.pilha.addWidget(self.aviso)
        if gl_disponivel():
            self.gl = classe_tela()()
            self.gl.setBackgroundColor("w")
            self.gl.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            self.pilha.addWidget(self.gl)
            self.vigiar(self.gl)
        self.traduzir(t)

    def traduzir(self, t: Tradutor) -> None:
        """Os textos da vista; a cena se refaz quando a aba Model a mostra de novo (os textos dela vêm de `t`)."""
        self.t = t
        self.aviso.setText(t("ui.des3d.sem_opengl"))
        self.comandos.traduzir(t)

    def mostrar(self, cena: Cena3D, cores: dict[int, str], exibicao: Exibicao = Exibicao(), no_lugar: bool = False) -> None:
        """`exibicao`: as cores de um campo do CFD; `no_lugar`: é a mesma cena noutro instante, e a câmera fica, mesmo que a parede tenha saído do lugar."""
        antes = self.dados
        self.cena, self.cores, self.exibicao = cena, dict(cores), exibicao
        self.dados = d = dados(cena, self.cores, self.t, exibicao)
        self._triangulos = d.vertices[d.faces]
        if self.gl is None:
            self.pilha.setCurrentWidget(self.aviso)
            return
        self._montar()
        self.pilha.setCurrentWidget(self.gl)
        self.gl.esfera = d.esfera
        if antes is None or (not no_lugar and (antes.centro, antes.raio, antes.esfera) != (d.centro, d.raio, d.esfera)):
            self.navegador.nova_cena(d.centro, c3.rotacao_dos_angulos(*direcao_ajustada(d.frente)))
            self.ajustar()

    def _montar(self) -> None:
        import pyqtgraph.opengl as gl
        from OpenGL import GL
        vista, d = self.gl, self.dados
        vista.makeCurrent()
        for item in list(vista.items):
            if isinstance(item, classe_superficie()):
                item.largar()
            vista.removeItem(item)
        vista.doneCurrent()
        if len(d.faces):
            malha = gl.MeshData(vertexes=d.vertices, faces=d.faces, vertexColors=d.cores_vertices)
            vista.addItem(gl.GLMeshItem(meshdata=malha, smooth=True, shader=_sombra(), glOptions="opaque"))
        if len(d.grade_triangulos):
            # as faces recuadas na profundidade (o polygon offset), para as linhas da malha, que moram no mesmo lugar, saírem
            # inteiras por cima delas; as linhas passam pelo teste de profundidade: as do outro lado do tubo não aparecem
            opcoes = {GL.GL_DEPTH_TEST: True, GL.GL_BLEND: False, GL.GL_CULL_FACE: self.cena.por_dentro,
                      GL.GL_POLYGON_OFFSET_FILL: True, "glPolygonOffset": (1.0, 1.0)}
            triangulos = d.grade_triangulos
            if self.cena.por_dentro:
                # as faces viradas ao contrário: a normal passa a apontar para dentro do tubo, a lanterna ilumina o lado que se vê, e o
                # OpenGL tira as que dão as costas a quem olha, que são as da frente
                triangulos, opcoes["glCullFace"] = triangulos[:, ::-1], (GL.GL_BACK,)
            if self.cena.superficie is not None:
                vista.addItem(classe_superficie()(self.cena.superficie, self.cena.escala.faixa, cores_campo.de(self.exibicao).tabela, LUZ_AMBIENTE,
                                                  self.cena.por_dentro, opcoes))
                # as faces em que o campo não tem valor não são dela
                uma_a_uma = np.concatenate([np.full(len(g.faces), g.valores is None) for g in self.cena.grades])
            else:
                uma_a_uma = np.ones(len(triangulos), dtype=bool)
            if uma_a_uma.any():
                cores = np.repeat(d.grade_cores[uma_a_uma][:, None], 3, axis=1)
                vista.addItem(gl.GLMeshItem(meshdata=gl.MeshData(vertexes=triangulos[uma_a_uma], vertexColors=cores), smooth=False, shader=_sombra(),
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
        vizinhos: list = []
        for (ponto, texto), para in zip(d.textos, d.lados):
            vista.addItem(texto_ao_lado(para, vizinhos, pos=ponto, text=texto, color=QColor(COR_ROTULO), font=fonte))
        if d.faixa is not None:
            (nome, marcas), cores_da_faixa = d.faixa, cores_campo.de(self.exibicao)
            vista.addItem(classe_pintada()(lambda pintor, largura, altura: pintar_faixa(pintor, largura, altura, nome, marcas, cores_da_faixa)))
        vista.addItem(classe_pintada()(self._pintar_por_cima))

    def _pintar_por_cima(self, pintor: QPainter, largura: int, altura: int) -> None:
        n = self.navegador
        if self._centro_de_giro is not None:
            (lugar,), (fundo,) = c3.projetados(n.camera, n.janela(), [self._centro_de_giro])
            if fundo > 0.0:
                pintor.setPen(QPen(QColor(COR_PLACA), 1.5))
                pintor.setBrush(QColor(COR_CENTRO_DE_GIRO))
                pintor.drawEllipse(QPointF(*lugar.tolist()), RAIO_CENTRO_DE_GIRO, RAIO_CENTRO_DE_GIRO)
        n.triade.pintar(pintor, largura, altura, n.camera.rotacao)

    # ---- a câmera -----------------------------------------------------------------------------------------------------
    def vigiar(self, gl: QWidget) -> None:
        """Os gestos na vista do OpenGL movem a câmera, e mudar o tamanho dela refaz o ajuste."""
        self.navegador = Navegador(gl, self._por_camera, self._ponto_em)
        self.navegador.campo = float(gl.opts["fov"])
        self.navegador.pediu_ajuste.connect(self._ao_pedir_ajuste)
        self.navegador.marcou.connect(self._ao_marcar)
        self.comandos.ligar(self.navegador)
        gl.installEventFilter(self)

    @property
    def ajustada(self) -> bool:
        """A câmera está no meio e à distância do último ajuste, venha de que direção vier: a cena está inteira à vista."""
        return self.navegador is not None and self._ajuste == (self.navegador.camera.centro, self.navegador.camera.distancia)

    def eventFilter(self, objeto, evento) -> bool:  # noqa: N802 (nome do Qt)
        """Enquanto a vista está AJUSTADA, mudar de tamanho refaz o ajuste — a distância depende da proporção da vista, e o ajuste feito
        antes do layout final deixava o riser cortado numa vista baixa e larga (captura da janela real, fase 5; BUGS.md §18 h). Depois
        que o usuário move ou aproxima, a câmera dele fica: mudar de tamanho não a desfaz."""
        if objeto is self.gl and evento.type() == QEvent.Type.Resize and self.ajustada:
            self.enquadrar(animar=False, guardar=False)
        return super().eventFilter(objeto, evento)

    def _por_camera(self, camera: Camera) -> None:
        self.gl.por_camera(camera, self.navegador.ortografica)

    def _inteira(self, rotacao: c3.Quaternio) -> Camera:
        d, janela = self.dados, self.navegador.janela()
        camera = Camera(d.centro, c3.distancia_ajustada(d.raio, janela, FOLGA), rotacao)
        self._ajuste = (camera.centro, camera.distancia)
        # a tríade fica ao lado da faixa de cores ou, numa vista estreita, por cima dela
        self.navegador.triade.subida = altura_da_faixa() if d.faixa is not None and janela.largura < LARGURA_DAS_DUAS else 0.0
        return camera

    def ajustar(self) -> None:
        """A cena inteira, na direção em que ela abre: a do isométrico (o docstring do módulo) ou a do canto que vê o que a cena quer à frente."""
        if self.gl is not None and self.dados is not None:
            self.navegador.definir(self._inteira(c3.rotacao_dos_angulos(*direcao_ajustada(self.dados.frente, self.dados.olhar))))

    def enquadrar(self, animar: bool = True, guardar: bool = True) -> None:
        """A cena inteira, da direção em que se está a olhar."""
        if self.gl is None or self.dados is None:
            return
        camera = self._inteira(self.navegador.camera.rotacao)
        if guardar:
            self.navegador.ir_para(camera, animar)
        else:
            self.navegador.definir(camera)

    def aproximar(self, centro: Ponto3, largura: float) -> None:
        """`centro` no meio da vista e `largura` [m] de um lado ao outro dela, da direção em que se está a olhar."""
        if self.gl is not None and self.dados is not None:
            janela = self.navegador.janela()
            self.navegador.definir(Camera(centro, largura * janela.foco / janela.largura, self.navegador.camera.rotacao))

    def _ao_pedir_ajuste(self, na_direcao_do_comeco: bool) -> None:
        if na_direcao_do_comeco and self.dados is not None:
            self.navegador.ir_para(self._inteira(c3.rotacao_dos_angulos(*direcao_ajustada(self.dados.frente, self.dados.olhar))))
        else:
            self.enquadrar()

    def _ao_marcar(self, ponto: Ponto3 | None) -> None:
        self._marcar_centro(ponto)
        if ponto is not None and not self.navegador.arrastando():
            self._apagar_marca.start()
        else:
            self._apagar_marca.stop()

    def _marcar_centro(self, ponto: Ponto3 | None) -> None:
        if ponto != self._centro_de_giro:
            self._centro_de_giro = ponto
            self.gl.update()

    def _ponto_em(self, x: float, y: float) -> Ponto3 | None:
        """O ponto da cena que se vê em (x, y) da vista: o da face mais perto de quem olha ou, sem face ali, o da linha de centro."""
        if self.dados is None:
            return None
        n, d = self.navegador, self.dados
        janela = n.janela()
        origem, direcao = c3.raio_do_pixel(n.camera, janela, x, y)
        toques = [c3.primeiro_toque(origem, direcao, self._triangulos, atras=janela.ortografica),
                  c3.primeiro_toque(origem, direcao, d.grade_triangulos, so_de_costas=self.cena.por_dentro, atras=janela.ortografica)]
        achados = [p for p in toques if p is not None]
        if achados:
            return min(achados, key=lambda p: sum(u * (a - b) for u, a, b in zip(direcao, p, origem)))
        return c3.mais_perto_das_linhas(n.camera, janela, d.linhas.reshape(-1, 2, 3), x, y, ALCANCE_DA_LINHA)

    def exportar(self, caminho: Path) -> None:
        """A imagem da vista em PNG (outra extensão: ValueError; sem OpenGL: RuntimeError)."""
        if caminho.suffix.lower() != ".png":
            raise ValueError(caminho.suffix)
        if self.gl is None:
            raise RuntimeError("sem OpenGL")
        if not self.gl.grabFramebuffer().save(str(caminho)):
            raise OSError(str(caminho))
