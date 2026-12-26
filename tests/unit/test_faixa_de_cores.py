"""O MAPA E A FAIXA DE CORES dos campos do CFD (gui/desenhos/cena.py). As células se encostam sem deixar ver o fundo. Os números debaixo
da faixa têm o tamanho da tela, e ela, o do desenho: números compridos numa vista pequena encostavam uns nos outros."""
from __future__ import annotations

import math

import numpy as np
import pytest
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QGraphicsScene, QGraphicsSimpleTextItem

from core.geometria.exibicao import Exibicao
from core.geometria.faixa import Faixa
from core.geometria.primitivas import Desenho, EscalaCores, Mapa
from gui.desenhos import cena as cena_qt
from gui.desenhos import cores_campo
from idiomas import Tradutor

MINIMO, MAXIMO = -16801.7384912, 13108.2741234
LETRA_PX = 16   # a letra das réguas da vista apertada: a de cada sistema tem outro tamanho, e com uma pequena os cinco números cabem na menor vista


def _vista_com_faixa():
    from gui.desenhos.vista_modelo import VistaModelo

    v = VistaModelo(Tradutor("en"))
    v.resize(1000, 700)
    des = Desenho("campo")
    des.add(EscalaCores((0.0, 0.0), (0.2, 0.0), 0.006, Faixa(MINIMO, MAXIMO), "des.leg.cfd.pressao", "Pa"))
    v.desenho = des
    v.textos_cotas = cena_qt.desenhar(v.cena, des, v.t)
    return v


@pytest.fixture
def vista(qapp):
    v = _vista_com_faixa()
    yield v
    v.deleteLater()


@pytest.fixture
def vista_apertada(qapp):
    """Uma vista em que os cinco números não cabem lado a lado, com o tipo de letra que o sistema tiver: tem um pixel a menos que a soma das
    larguras deles e das folgas."""
    de_antes = qapp.font()
    letra = QFont(de_antes)
    letra.setPixelSize(LETRA_PX)
    qapp.setFont(letra)
    v = _vista_com_faixa()
    precisos = sum(i.boundingRect().width() for i in _numeros(v.cena)) + 4 * cena_qt.FOLGA_NUMEROS_PX
    largura = math.ceil(precisos) - 1
    v.vista.resize(largura, 200)
    assert v.vista.width() == largura                # não ficou presa no mínimo da vista
    v.vista.ajustar()
    yield v
    v.deleteLater()
    qapp.setFont(de_antes)


def _numeros(cena) -> list[cena_qt.NumeroDaFaixa]:
    return sorted((i for i in cena.items() if isinstance(i, cena_qt.NumeroDaFaixa)), key=lambda i: i.x())


def _a_vista(cena) -> list[str]:
    return [i.text() for i in _numeros(cena) if i.isVisible()]


def _folgas(cena, k: float) -> list[float]:
    """O espaço [px] entre os números vizinhos à vista."""
    lados = [(i.x() * k + i.transform().mapRect(i.boundingRect()).left(), i.x() * k + i.transform().mapRect(i.boundingRect()).right())
             for i in _numeros(cena) if i.isVisible()]
    return [b[0] - a[1] for a, b in zip(lados, lados[1:])]


def test_o_nome_que_o_usuario_deu(vista):
    """No lugar do da grandeza, com a unidade; sem unidade, só ele."""
    faixa = ((0.0, 0.0), (0.2, 0.0), 0.006, Faixa(MINIMO, MAXIMO), "des.leg.cfd.pressao")
    for unidade, nome, dito in (("Pa", "", f"{vista.t('des.leg.cfd.pressao')} [Pa]"), ("bar", "Pressão dinâmica", "Pressão dinâmica [bar]"), ("", "Cp", "Cp")):
        des = Desenho("campo")
        des.add(EscalaCores(*faixa, unidade, nome))
        cena = QGraphicsScene()
        cena_qt.desenhar(cena, des, vista.t)
        assert dito in [i.text() for i in cena.items() if isinstance(i, QGraphicsSimpleTextItem)]


def test_so_os_numeros_que_cabem(vista):
    cena, todos = vista.cena, [i.text() for i in _numeros(vista.cena)]
    assert len(todos) == 5 and todos[0] == vista.t.numero(MINIMO) and todos[-1] == vista.t.numero(MAXIMO)
    vistos = set()
    for largura_px in (1500.0, 500.0, 300.0, 200.0, 60.0):
        k = largura_px / 200.0                       # a faixa tem 0.2 m, 200 unidades da cena
        cena_qt.acertar_numeros(cena, k)
        mostrados = _a_vista(cena)
        assert mostrados in (todos, todos[::2], todos[::4])
        if mostrados != todos[::4]:                  # os dois extremos aparecem sempre
            assert min(_folgas(cena, k)) >= cena_qt.FOLGA_NUMEROS_PX - 1e-9
        vistos.add(len(mostrados))
    assert vistos == {5, 3, 2}


def test_a_roda_e_a_vista_acertam_os_numeros(vista_apertada):
    from PyQt6.QtCore import QPoint, QPointF, Qt
    from PyQt6.QtGui import QWheelEvent

    vista = vista_apertada
    antes = len(_a_vista(vista.cena))
    assert antes < 5
    centro = QPointF(vista.vista.viewport().rect().center())
    for _ in range(12):
        vista.vista.wheelEvent(QWheelEvent(centro, centro, QPoint(), QPoint(0, 120), Qt.MouseButton.NoButton,
                                           Qt.KeyboardModifier.NoModifier, Qt.ScrollPhase.NoScrollPhase, False))
    assert len(_a_vista(vista.cena)) == 5
    vista.vista.ajustar()
    assert len(_a_vista(vista.cena)) == antes


def test_a_folha_tem_a_escala_dela(vista_apertada, tmp_path):
    """Na folha exportada cabem mais números que na vista pequena; depois, a vista volta aos dela."""
    vista = vista_apertada
    na_tela, todos = _a_vista(vista.cena), [i.text() for i in _numeros(vista.cena)]
    vista.exportar(tmp_path / "faixa.svg")
    svg = (tmp_path / "faixa.svg").read_text(encoding="utf-8")
    assert all(texto in svg for texto in todos) and len(na_tela) < 5
    assert _a_vista(vista.cena) == na_tela


def test_a_faixa_da_vista_3d_se_le_sobre_o_tubo(qapp):
    """Na vista 3D o tubo passa por baixo da faixa. Com a imagem toda da cor mais escura do campo, atrás do nome, da faixa e dos números há
    uma placa branca: ali não sobra um pixel daquela cor, e fora dali ela não foi tocada."""
    from PyQt6.QtGui import QColor, QFontMetrics, QImage, QPainter

    from gui.vista3d import vista3d as v3

    escura, nome = QColor("#ff00ff").rgb(), "Tensão na parede [Pa]"
    marcas = [(i / 4.0, texto) for i, texto in enumerate(("6.750", "753.568", "1500.387", "2247.205", "2994.023"))]
    for largura, altura in ((1040, 519), (500, 400)):
        imagem = QImage(largura, altura, QImage.Format.Format_RGB32)
        imagem.fill(escura)
        pintor = QPainter(imagem)
        v3.pintar_faixa(pintor, largura, altura, nome, marcas, cores_campo.de(Exibicao()))
        fonte = QFont(pintor.font())
        medidas = QFontMetrics(fonte, imagem)
        pintor.end()
        assert fonte.pointSize() == 9
        comprimento = min(v3.LARGURA_FAIXA, v3.FRACAO_FAIXA * largura)
        alto = v3.ALTURA_FAIXA + 2.0 * v3.FOLGA_FAIXA + 2.0 * medidas.height()
        esquerda = (largura - comprimento - medidas.horizontalAdvance(marcas[0][1])) / 2.0
        direita = (largura + comprimento + medidas.horizontalAdvance(marcas[-1][1])) / 2.0
        dentro = [(x, y) for x in range(round(esquerda) + 1, round(direita) - 1)
                  for y in range(round(altura - v3.FOLGA_FAIXA - alto) + 1, round(altura - v3.FOLGA_FAIXA))
                  if imagem.pixel(x, y) == escura]
        assert not dentro, (largura, len(dentro), dentro[0])
        fora = round(altura - v3.FOLGA_FAIXA - alto - v3.FOLGA_FAIXA) - 2
        assert all(imagem.pixel(x, fora) == escura for x in range(largura)), largura
        assert imagem.pixel(2, altura - 2) == escura


def test_as_celulas_se_encostam(qapp):
    """Duas células vizinhas de cores diferentes, com o lado em comum inclinado: cada pixel tem a cor de uma delas, sem o fundo nem uma
    mistura no meio, também com as bordas do resto do desenho suavizadas."""
    from PyQt6.QtCore import QRectF, Qt
    from PyQt6.QtGui import QColor, QImage, QPainter
    from PyQt6.QtWidgets import QGraphicsScene

    n, inclina = 12, 0.37
    x, y = np.meshgrid(np.arange(n + 1.0), np.arange(n + 1.0))
    grade = np.stack([x + inclina * y, y], axis=-1) / 1000.0
    celulas = np.stack([grade[:-1, :-1], grade[:-1, 1:], grade[1:, 1:], grade[1:, :-1]], axis=2).reshape(-1, 4, 2)
    des = Desenho("campo")
    faixa = Faixa(0.0, n * n - 1.0)
    des.add(Mapa(celulas, np.arange(n * n) * 89.0 % (n * n), faixa))
    cena = QGraphicsScene()
    cena_qt.desenhar(cena, des, Tradutor("en"))
    imagem = QImage(400, 400, QImage.Format.Format_RGB32)
    imagem.fill(QColor("#ff00ff"))
    pintor = QPainter(imagem)
    pintor.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    # um retângulo todo dentro do mapa [mm, com o y para baixo]
    cena.render(pintor, QRectF(0.0, 0.0, 400.0, 400.0), QRectF(inclina * n + 0.1, -n + 0.1, n - inclina * n - 0.2, n - 0.2),
                Qt.AspectRatioMode.IgnoreAspectRatio)
    pintor.end()
    lidos = np.frombuffer(imagem.constBits().asstring(imagem.sizeInBytes()), dtype=np.uint8).reshape(-1, 4)[:, 2::-1]
    cores = {tuple(c) for c in np.unique(lidos, axis=0).tolist()}
    tabela = cores_campo.de(Exibicao())
    das_celulas = tabela.tabela[tabela.niveis(np.arange(float(n * n)), faixa)]
    assert len(cores) > 50 and cores <= {tuple(c) for c in das_celulas.tolist()}


def test_um_valor_so_tem_um_numero(vista):
    des = Desenho("campo")
    des.add(EscalaCores((0.0, 0.0), (0.2, 0.0), 0.006, Faixa(3.0, 3.0), "des.leg.cfd.pressao", "Pa"))
    cena_qt.desenhar(vista.cena, des, vista.t)
    cena_qt.acertar_numeros(vista.cena, 0.01)
    assert _a_vista(vista.cena) == [vista.t.numero(3.0)]


def test_a_paleta_do_azul_ao_vermelho():
    """As cinco cores nos quartos da faixa, e cada nível com a mesma largura."""
    c = cores_campo.Cores("azul_vermelho", 256)
    for f, cor in ((0.0, (0, 0, 255)), (0.25, (0, 255, 255)), (0.5, (0, 255, 0)), (0.75, (255, 255, 0)), (1.0, (255, 0, 0))):
        nivel = int(c.niveis(np.array([f]), Faixa(0.0, 1.0))[0])
        assert np.abs(c.tabela[nivel].astype(int) - cor).max() <= 4, f
    dez = cores_campo.Cores("azul_vermelho", 10)
    assert np.array_equal(np.bincount(dez.niveis((np.arange(1000) + 0.5) / 1000.0, Faixa(0.0, 1.0))), np.full(10, 100))
    assert [f for f, _v in dez.marcas(Faixa(0.0, 1.0))] == pytest.approx([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])          # onde uma cor acaba
    with pytest.raises(KeyError):
        cores_campo.Cores("arco_iris", 10)
