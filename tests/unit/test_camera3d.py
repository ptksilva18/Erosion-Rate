"""A câmera da vista 3D (core/geometria/camera3d.py), sem tela: o que cada gesto tem de deixar no lugar, com a projeção refeita aqui à mão."""
from __future__ import annotations

import math

import numpy as np
import pytest

from core.geometria import camera3d as c3
from core.geometria.camera3d import Camera, Janela

JANELAS = [Janela(800.0, 400.0, 60.0), Janela(300.0, 700.0, 60.0), Janela(800.0, 400.0, 60.0, True)]
SORTEIO = np.random.default_rng(20261225)


def _camera() -> Camera:
    q = SORTEIO.normal(size=4)
    return Camera(tuple(SORTEIO.uniform(-3.0, 3.0, 3).tolist()), float(SORTEIO.uniform(5.0, 20.0)), tuple((q / np.linalg.norm(q)).tolist()))


def _ponto(camera: Camera) -> tuple[float, float, float]:
    """Um à frente de quem olha."""
    return tuple((np.asarray(camera.centro) + SORTEIO.uniform(-1.5, 1.5, 3)).tolist())


def _na_tela(camera: Camera, janela: Janela, ponto) -> tuple[float, float]:
    """A projeção à mão: os três eixos da câmera tirados do quatérnio pela rotação de cada eixo do mundo (v' = q·v·q*)."""
    w, x, y, z = camera.rotacao

    def girar(v):
        # v' = v + 2w(u × v) + 2u × (u × v)
        u = np.array([x, y, z])
        t = 2.0 * np.cross(u, v)
        return np.asarray(v) + w * t + np.cross(u, t)

    q = girar(np.subtract(ponto, camera.centro))
    foco = janela.largura / 2.0 / math.tan(math.radians(janela.campo / 2.0))
    fundo = camera.distancia if janela.ortografica else camera.distancia - q[2]
    return janela.largura / 2.0 + foco * q[0] / fundo, janela.altura / 2.0 - foco * q[1] / fundo


def test_as_vistas_padrao_mostram_os_eixos_onde_se_espera():
    """De frente, o x para a direita e o z para cima, a olhar para +y; as outras em volta dela, como num desenho técnico."""
    esperadas = {c3.FRENTE: ((1, 0, 0), (0, 0, 1), (0, -1, 0)), c3.TRAS: ((-1, 0, 0), (0, 0, 1), (0, 1, 0)),
                 c3.DIREITA: ((0, 1, 0), (0, 0, 1), (1, 0, 0)), c3.ESQUERDA: ((0, -1, 0), (0, 0, 1), (-1, 0, 0)),
                 c3.CIMA: ((1, 0, 0), (0, 1, 0), (0, 0, 1)), c3.BAIXO: ((1, 0, 0), (0, -1, 0), (0, 0, -1))}
    for vista, eixos in esperadas.items():
        assert np.allclose(c3.matriz(c3.rotacao_da_vista(vista)), eixos, atol=1e-15), vista
    # o isométrico: os três eixos fazem o mesmo ângulo com quem olha, o z para cima
    direita, cima, olho = c3.matriz(c3.rotacao_da_vista(c3.ISOMETRICA))
    assert np.allclose(olho, np.array([-1.0, -1.0, 1.0]) / math.sqrt(3.0), atol=1e-15)
    assert cima[0] == pytest.approx(cima[1]) and cima[2] == pytest.approx(math.sqrt(2.0 / 3.0)) and direita[2] == pytest.approx(0.0, abs=1e-15)
    assert {c3.vista_do_eixo(e, s) for e in range(3) for s in (1, -1)} == set(c3.VISTAS) - {c3.ISOMETRICA}
    for eixo in range(3):
        for sentido in (1, -1):
            assert c3.matriz(c3.rotacao_da_vista(c3.vista_do_eixo(eixo, sentido)))[2, eixo] == pytest.approx(sentido)


def test_o_quaternio_e_a_matriz_dizem_a_mesma_rotacao():
    for _ in range(200):
        a, b = _camera().rotacao, _camera().rotacao
        assert np.allclose(c3.matriz(a) @ c3.matriz(a).T, np.eye(3), atol=1e-14) and np.linalg.det(c3.matriz(a)) == pytest.approx(1.0)
        assert np.allclose(c3.matriz(c3.produto(a, b)), c3.matriz(a) @ c3.matriz(b), atol=1e-14)
        assert np.allclose(c3.matriz(c3.de_matriz(c3.matriz(a))), c3.matriz(a), atol=1e-14)
    # meias voltas: a parte escalar é zero, e o quatérnio sai das outras
    for eixo in np.eye(3):
        meia = c3.matriz(c3.em_volta(tuple(eixo), math.pi))
        assert np.allclose(meia, 2.0 * np.outer(eixo, eixo) - np.eye(3), atol=1e-15)
        assert np.allclose(c3.matriz(c3.de_matriz(meia)), meia, atol=1e-15)
    # um quarto de volta em volta de z leva o x ao y
    assert np.allclose(c3.matriz(c3.em_volta((0.0, 0.0, 3.0), math.pi / 2.0)) @ [1.0, 0.0, 0.0], [0.0, 1.0, 0.0], atol=1e-15)


@pytest.mark.parametrize("janela", JANELAS)
def test_a_projecao_e_o_raio_dizem_o_mesmo_ponto(janela):
    for _ in range(100):
        camera = _camera()
        ponto = _ponto(camera)
        (lugar,), (fundo,) = c3.projetados(camera, janela, [ponto])
        assert lugar == pytest.approx(_na_tela(camera, janela, ponto), abs=1e-9)
        assert fundo == pytest.approx(c3.profundidade(camera, janela, ponto), rel=1e-12)
        origem, direcao = c3.raio_do_pixel(camera, janela, *lugar)
        ate = np.subtract(ponto, origem)
        assert np.linalg.norm(np.cross(ate, direcao)) < 1e-12 * 30.0 and np.linalg.norm(direcao) == pytest.approx(1.0)
        do_plano = c3.na_profundidade(camera, janela, *lugar, camera.distancia - float(c3.matriz(camera.rotacao)[2] @ np.subtract(ponto, camera.centro)))
        assert do_plano == pytest.approx(ponto, abs=1e-12)


@pytest.mark.parametrize("janela", JANELAS)
def test_o_que_cada_gesto_deixa_no_lugar(janela):
    """Girar deixa o pivô no lugar da tela; mover leva o ponto agarrado com o cursor; aproximar deixa parado o que está debaixo dele."""
    for _ in range(100):
        camera = _camera()
        ponto = _ponto(camera)
        antes = np.array(_na_tela(camera, janela, ponto))
        giro = c3.giro_livre(*SORTEIO.uniform(-400.0, 400.0, 2).tolist(), janela)
        girada = c3.girada(camera, giro, ponto)
        assert _na_tela(girada, janela, ponto) == pytest.approx(antes, abs=1e-8) and girada.distancia == camera.distancia
        assert np.allclose(c3.matriz(girada.rotacao), c3.matriz(giro) @ c3.matriz(camera.rotacao), atol=1e-13)
        dx, dy = SORTEIO.uniform(-300.0, 300.0, 2).tolist()
        movida = c3.movida(camera, dx, dy, janela, ponto)
        assert _na_tela(movida, janela, ponto) == pytest.approx(antes + (dx, dy), abs=1e-8) and movida.rotacao == camera.rotacao
        fator = float(SORTEIO.uniform(0.2, 3.0))
        perto = c3.aproximada(camera, fator, ponto)
        assert _na_tela(perto, janela, ponto) == pytest.approx(antes, abs=1e-8)
        assert perto.distancia == pytest.approx(fator * camera.distancia, rel=1e-15)
        assert c3.profundidade(perto, janela, ponto) == pytest.approx(fator * c3.profundidade(camera, janela, ponto), rel=1e-12)
    # em volta do próprio centro, ele não se mexe nem no último bit: a vista continua ajustada
    camera = _camera()
    assert c3.girada(camera, giro, camera.centro).centro == camera.centro


def test_o_giro_da_a_volta_inteira_sem_parar():
    """Arrastar sempre para baixo: o modelo dá voltas sobre si mesmo em volta da horizontal da tela, e volta ao começo. Com a elevação travada em
    90°, ele parava de cabeça para baixo."""
    janela = JANELAS[0]
    camera = inicio = Camera((0.0, 0.0, 0.0), 10.0, c3.rotacao_da_vista(c3.FRENTE))
    vistos = []
    for _ in range(80):                                        # 80 vezes 10 px: 800 px, duas alturas da vista, uma volta
        camera = c3.girada(camera, c3.giro_livre(0.0, 10.0, janela), (0.0, 0.0, 0.0))
        vistos.append(c3.matriz(camera.rotacao)[1, 2])          # quanto o z do mundo aponta para o alto da tela
    assert min(vistos) == pytest.approx(-1.0, abs=1e-12) and vistos[-1] == pytest.approx(1.0, abs=1e-12)
    assert np.allclose(c3.matriz(camera.rotacao), c3.matriz(inicio.rotacao), atol=1e-12)


def test_o_sentido_do_giro_e_o_do_arraste():
    """O ponto da frente do modelo anda para onde o cursor anda; em roda do meio, o modelo gira com o cursor."""
    janela = JANELAS[0]
    camera = Camera((0.0, 0.0, 0.0), 10.0, c3.rotacao_da_vista(c3.FRENTE))
    da_frente = (0.0, -1.0, 0.0)
    for dx, dy in ((30.0, 0.0), (-30.0, 0.0), (0.0, 30.0), (0.0, -30.0), (20.0, -25.0)):
        x, y = _na_tela(c3.girada(camera, c3.giro_livre(dx, dy, janela), (0.0, 0.0, 0.0)), janela, da_frente)
        andou = np.array([x - 400.0, y - 200.0])
        assert andou @ (dx, dy) == pytest.approx(np.linalg.norm(andou) * math.hypot(dx, dy), rel=1e-9) and np.linalg.norm(andou) > 5.0
    # 30 px do lado menor (400 px) são 13.5°
    giro = c3.giro_livre(30.0, 0.0, janela)
    assert math.degrees(2.0 * math.acos(giro[0])) == pytest.approx(13.5) and c3.giro_livre(0.0, 0.0, janela) is None
    # um quarto de volta do cursor em roda do meio, da direita para o alto
    quarto = c3.giro_na_tela((600.0, 200.0), (400.0, 0.0), janela)
    x, y = _na_tela(c3.girada(camera, quarto, (0.0, 0.0, 0.0)), janela, (1.0, 0.0, 0.0))
    assert (x, y) == pytest.approx((400.0, _na_tela(camera, janela, (0.0, 0.0, 1.0))[1]), abs=1e-9)
    # a passagem pelos 180° não dá uma volta ao contrário
    pequeno = c3.giro_na_tela((200.0, 199.0), (200.0, 201.0), janela)
    assert 2.0 * math.acos(min(1.0, pequeno[0])) < math.radians(1.0) and c3.giro_na_tela((600.0, 200.0), (700.0, 200.0), janela) is None


@pytest.mark.parametrize("janela", JANELAS)
def test_a_caixa_marcada_enche_a_vista(janela):
    camera = _camera()
    alvo = _ponto(camera)
    x, y = _na_tela(camera, janela, alvo)
    caixa = (x - 40.0, y - 10.0, x + 40.0, y + 10.0)
    perto = c3.na_caixa(camera, janela, caixa, alvo)
    assert _na_tela(perto, janela, alvo) == pytest.approx((janela.largura / 2.0, janela.altura / 2.0)) and perto.rotacao == camera.rotacao
    # o canto da caixa, na profundidade do alvo, vai para a borda da vista: a que limita
    fundo = camera.distancia - float(c3.matriz(camera.rotacao)[2] @ np.subtract(alvo, camera.centro))
    canto = c3.na_profundidade(camera, janela, x + 40.0, y + 10.0, fundo)
    cx, cy = _na_tela(perto, janela, canto)
    escala = min(janela.largura / 80.0, janela.altura / 20.0)
    assert (cx - janela.largura / 2.0, cy - janela.altura / 2.0) == pytest.approx((40.0 * escala, 10.0 * escala), rel=1e-9)


def test_o_primeiro_toque_e_o_da_face_que_se_ve():
    """Num tubo de raio 1 m, a face do lado de cá; quando só se veem as faces de costas, a do outro lado."""
    volta = np.linspace(0.0, 2.0 * math.pi, 49)
    x, y = np.cos(volta), np.sin(volta)
    pe, alto = np.stack([x, y, -np.ones(49)], axis=1), np.stack([x, y, np.ones(49)], axis=1)
    triangulos = np.concatenate([np.stack([pe[:-1], pe[1:], alto[1:]], axis=1), np.stack([pe[:-1], alto[1:], alto[:-1]], axis=1)])
    de, para = (0.0, -10.0, 0.123), (0.0, 1.0, 0.0)
    normais = np.cross(triangulos[:, 1] - triangulos[:, 0], triangulos[:, 2] - triangulos[:, 0])
    assert ((normais * triangulos.mean(axis=1)).sum(axis=1) > 0.0).all()           # as faces dele olham para fora
    perto = c3.primeiro_toque(de, para, triangulos)
    longe = c3.primeiro_toque(de, para, triangulos, so_de_costas=True)
    assert perto[1] == pytest.approx(-1.0, abs=0.02) and longe[1] == pytest.approx(1.0, abs=0.02) and perto[2] == longe[2] == 0.123
    assert c3.primeiro_toque((0.0, -10.0, 1.5), para, triangulos) is None and c3.primeiro_toque(de, para, np.empty((0, 3, 3))) is None
    # a origem no meio do tubo: em perspectiva, o que está atrás de quem olha não se vê; na ortográfica, sim
    assert c3.primeiro_toque((0.0, 0.0, 0.0), para, triangulos)[1] == pytest.approx(1.0, abs=0.02)
    assert c3.primeiro_toque((0.0, 0.0, 0.0), para, triangulos, atras=True)[1] == pytest.approx(-1.0, abs=0.02)


def test_o_ponto_da_linha_debaixo_do_cursor():
    janela = JANELAS[0]
    for _ in range(50):
        camera = _camera()
        a, b = _ponto(camera), _ponto(camera)
        meio = np.asarray(a) + 0.3 * np.subtract(b, a)                     # a fração do espaço, que na tela é outra
        x, y = _na_tela(camera, janela, meio)
        achado = c3.mais_perto_das_linhas(camera, janela, np.array([[a, b]]), x, y, 6.0)
        assert achado == pytest.approx(meio, abs=1e-9)
        assert c3.mais_perto_das_linhas(camera, janela, np.array([[a, b]]), x + 5000.0, y, 6.0) is None
    assert c3.mais_perto_das_linhas(camera, janela, np.empty((0, 2, 3)), 1.0, 1.0, 6.0) is None


def test_a_passagem_de_uma_vista_a_outra():
    """Pelo giro mais curto, com a distância na mesma razão em cada passo; no fim, a vista pedida, igual."""
    a, b = _camera(), _camera()
    assert c3.entre(a, b, 1.0) is b
    comeco, meio = c3.entre(a, b, 0.0), c3.entre(a, b, 0.5)
    assert np.allclose(c3.matriz(comeco.rotacao), c3.matriz(a.rotacao), atol=1e-12) and comeco.centro == pytest.approx(a.centro)
    assert meio.distancia == pytest.approx(math.sqrt(a.distancia * b.distancia))

    def angulo(p, q) -> float:
        return math.acos(max(-1.0, min(1.0, (np.trace(c3.matriz(p).T @ c3.matriz(q)) - 1.0) / 2.0)))

    inteiro = angulo(a.rotacao, b.rotacao)
    assert angulo(a.rotacao, meio.rotacao) == pytest.approx(inteiro / 2.0) == angulo(meio.rotacao, b.rotacao)
    # o mesmo giro com o quatérnio de sinal trocado não dá a volta pelo lado comprido
    trocada = Camera(b.centro, b.distancia, tuple(-c for c in b.rotacao))
    assert np.allclose(c3.matriz(c3.entre(a, trocada, 0.5).rotacao), c3.matriz(meio.rotacao), atol=1e-12)


def test_a_distancia_ajustada_poe_a_esfera_inteira_na_vista():
    """Raio 10 m, campo horizontal 60°, vista 800 × 400: o meio ângulo vertical é atan(tan 30°·0.5) = 16.1021°, menor que 30°, e a
    distância é 1.1·10/sen(16.1021°). Numa vista alta (400 × 800), vale o horizontal: 1.1·10/sen 30° = 22 m. Na ortográfica a esfera aparece
    com o tamanho dela: 1.1·10/tan."""
    meio_v = math.atan(math.tan(math.radians(30.0)) * 400.0 / 800.0)
    assert abs(math.degrees(meio_v) - 16.102113751986016) <= 1e-12
    assert abs(c3.distancia_ajustada(10.0, Janela(800.0, 400.0, 60.0), 1.1) - 11.0 / math.sin(meio_v)) <= 1e-12
    assert abs(c3.distancia_ajustada(10.0, Janela(400.0, 800.0, 60.0), 1.1) - 22.0) <= 1e-12
    for janela in JANELAS:
        camera = Camera((0.0, 0.0, 0.0), c3.distancia_ajustada(10.0, janela, 1.1), c3.rotacao_da_vista(c3.ISOMETRICA))
        esfera = SORTEIO.normal(size=(4000, 3))
        lugares, _fundo = c3.projetados(camera, janela, 11.0 * esfera / np.linalg.norm(esfera, axis=1)[:, None])
        # a esfera com a folga encosta na borda que limita, e não passa dela
        alcance = np.abs(lugares - (janela.largura / 2.0, janela.altura / 2.0)).max(axis=0)
        assert (alcance <= np.array([janela.largura, janela.altura]) / 2.0 + 1e-9).all()
        assert max(alcance / np.array([janela.largura, janela.altura]) * 2.0) > 0.995
