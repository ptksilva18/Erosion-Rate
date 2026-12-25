"""A VISTA 3D PELA TELA (a fase 5): a janela principal real calcula uma rota, a caixa ao lado do título troca o
isométrico pela vista 3D e a régua confere o que iria ao OpenGL — a cena é a do domínio (core/geometria/cena3d.py)
com o D e o D2 da base, cada vértice na cor do seu item (a mesma escala do isométrico), os textos, a legenda com o
diâmetro desenhado, as notas, a escolha lembrada ao trocar de análise. A régua roda na plataforma «offscreen», que
não cria contexto OpenGL: a vista mostra o aviso no lugar da imagem e não exporta — e a cena continua conferida. A
imagem em si fica para as capturas e para o roteiro no Windows."""
from __future__ import annotations

import dataclasses
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from PyQt6.QtCore import QEvent, QPointF, Qt
from PyQt6.QtGui import QKeyEvent, QMouseEvent
from PyQt6.QtWidgets import QApplication, QWidget

from core.cfd.cena_malha import cena_malha
from core.dnv import riser as riser_dnv
from core.dnv import rota as rota_dnv
from core.dnv.caso import Caso
from core.geometria import camera3d as c3
from core.geometria import cena3d
from core.geometria.camera3d import Camera
from core.geometria.exibicao import Exibicao
from core.geometria.faixa import Faixa
from core.geometria import riser as riser_geo
from core.geometria import rota as rg
from gui.desenhos import cores_campo, escala
from gui.desenhos.cena import COR_NEUTRA
from gui.desenhos.vista_modelo import MINIMO_VISTA, VistaModelo
from gui.vista3d import vista3d as v3
from gui.widgets import celulas
from idiomas import Tradutor
from tests.malha_casos import caso
from tests.unit.test_janela_rota import BASE, NOS, _abrir_rota, _nova_erosao


def _escolher(vista: VistaModelo, chave: str) -> None:
    caixa = vista.escolha_desenho
    caixa.setCurrentIndex(caixa.findData(chave))


def _legenda(vista: VistaModelo) -> dict[str, str]:
    """{a grandeza: o valor EXATO (repr, o da dica e do Copy)}."""
    return {vista.legenda.item(i, 0).text(): celulas.exato(vista.legenda.item(i, 1))
            for i in range(vista.legenda.rowCount())}


def _conferir_cores(dados: v3.DadosGL, cena: cena3d.Cena3D, cores: dict[int, str]) -> None:
    """Cada vértice de cada peça na cor do item da peça (ou a neutra); cada par da linha de centro idem."""
    inicio = 0
    for peca in cena.pecas:
        esperada = v3.rgba(cores.get(peca.item, COR_NEUTRA) if peca.item is not None else COR_NEUTRA)
        n = len(peca.malha.vertices)
        assert [tuple(c) for c in dados.cores_vertices[inicio:inicio + n]] == [esperada] * n
        assert [tuple(p) for p in dados.vertices[inicio:inicio + n]] == list(peca.malha.vertices)
        inicio += n
    assert inicio == len(dados.vertices)
    k = 0
    for linha in cena.linhas:
        esperada = v3.rgba(cores.get(linha.item, COR_NEUTRA) if linha.item is not None else COR_NEUTRA)
        for a, b in zip(linha.pontos, linha.pontos[1:]):
            assert tuple(dados.linhas[k]) == a and tuple(dados.linhas[k + 1]) == b
            assert tuple(dados.cores_linhas[k]) == tuple(dados.cores_linhas[k + 1]) == esperada
            k += 2
    assert k == len(dados.linhas)


def test_rota_em_3d_pela_janela(janela_principal, qapp):
    j = janela_principal
    t = j.t
    base = _nova_erosao(j, qapp, BASE)
    dialogo = _abrir_rota(j, qapp)
    dialogo.nos.definir(NOS)
    dialogo.botao_calcular.click()
    qapp.processEvents()
    id_rota = dialogo.id_analise
    dialogo.close()
    qapp.processEvents()
    vista = j.vista_modelo
    assert not vista.em_3d() and vista.titulo.text() == "Production line — isometric"
    assert [vista.escolha_desenho.itemData(i) for i in range(vista.escolha_desenho.count())] == \
        ["isometrico", "vista3d"]
    assert vista.base_rota == BASE                                 # a base chegou à vista (o D e o D2 do 3D)
    _escolher(vista, "vista3d")
    qapp.processEvents()
    assert vista.em_3d() and vista.titulo.text() == "Production line — 3D view"
    rota = rg.validar({"linha": "producao", "nos": NOS})
    res = rota_dnv.calcular(rota, BASE)
    esperada = cena3d.cena_rota(rota, BASE.d, BASE.d2)
    assert vista.cena3d == esperada                               # a cena do domínio, sem nada da tela
    assert vista.cores == escala.cores({i: c.resultado.e_ly_mm_ano for i, c in enumerate(res.itens)})
    _conferir_cores(vista.vista3d.dados, esperada, vista.cores)
    textos = [texto for _p, texto in vista.vista3d.dados.textos]
    assert textos[:4] == ["1 (inlet)", "2", "3", "4 (outlet)"] and textos[4:] == ["E (x)", "N (y)", "Up (z)"]
    # a legenda: a do isométrico e o diâmetro desenhado (o D da base), exato no Copy
    legenda = _legenda(vista)
    assert legenda[t("des3d.leg.d_rota")] == repr(BASE.d)
    assert legenda["Total route length (true length)"] == repr(25.75)
    notas = vista.notas.text().splitlines()
    assert t("des3d.nota.escala") in notas and t("des3d.nota.rota_curvas", passo=5.0) in notas
    assert t("des3d.nota.marcas") in notas and t("ui.des3d.ajuda", mover="Ctrl", aproximar="Shift") in notas
    assert t("ui.des.nota_arrastar") not in notas                 # nada se arrasta no 3D
    assert not vista.botao_restaurar.isVisibleTo(vista)
    # a aba Model não estica para baixo da área visível: a dica de tamanho da pilha é a da página à vista (a do
    # desenho 2D escondido, até 3/4 da tela, entrava na altura pedida pela aba e empurrava a legenda e as notas para
    # fora — BUGS.md §18 e). Confere-se a DICA, que decide a altura; a altura em si chega por eventos do layout em
    # cascata e a comparação dela com a área visível falhou uma vez no Windows (BUGS.md §19).
    assert vista.pilha.sizeHint() == vista.vista3d.sizeHint()
    assert vista.pilha.minimumSizeHint() == vista.vista3d.minimumSizeHint().expandedTo(MINIMO_VISTA)
    # sem OpenGL (offscreen): o aviso no lugar da imagem, e nada para exportar
    assert vista.vista3d.gl is None
    assert vista.vista3d.pilha.currentWidget() is vista.vista3d.aviso
    assert vista.vista3d.aviso.text() == t("ui.des3d.sem_opengl")
    assert not vista.botao_exportar.isEnabled()
    # a escolha é lembrada, uma em cada tipo de análise: a da base, ainda no desenho cotado, e de volta à rota, ainda em 3D
    j.selecionar(base.id)
    qapp.processEvents()
    assert not vista.em_3d() and vista.escolha_desenho.isVisibleTo(vista) and vista.escolha_desenho.currentData() == "cotado"
    j.selecionar(id_rota)
    qapp.processEvents()
    assert vista.em_3d() and vista.escolha_desenho.currentData() == "vista3d"
    # a troca de língua refaz a cena com os textos novos
    j.definir_idioma("pt")
    qapp.processEvents()
    assert vista.titulo.text() == "Linha de produção — vista 3D"
    assert [texto for _p, texto in vista.vista3d.dados.textos][0] == "1 (entrada)"
    j.definir_idioma("en")
    qapp.processEvents()
    # de volta ao isométrico
    _escolher(vista, "isometrico")
    qapp.processEvents()
    assert not vista.em_3d() and vista.cena3d is None and vista.botao_exportar.isEnabled()
    assert vista.botao_restaurar.isVisibleTo(vista)


def test_rota_em_3d_sem_base(qapp):
    vista = VistaModelo(Tradutor("en", 3))
    vista.escolhas["rota"] = "vista3d"
    rota = rg.validar({"linha": "anular", "nos": NOS})
    vista.mostrar_rota(rota, None, {}, None, None)
    assert vista.em_3d() and vista.cena3d == cena3d.cena_rota(rota, None)
    assert vista.cena3d.pecas == [] and vista.vista3d.dados.faces.shape == (0, 3)
    notas = vista.notas.text().splitlines()
    assert vista.t("des3d.nota.sem_d") in notas and vista.t("des.nota.rota_sem_cor") in notas
    assert vista.t("des3d.leg.d_rota") not in _legenda(vista)


def test_riser_em_3d(qapp):
    """O riser com camadas: o tubo no diâmetro externo, D + 2·(7 + 10) mm = 0.15 + 0.034 = 0.184 m."""
    base = Caso(componente="flexivel", d=0.15, mbr=3.0, v_ls=3.0, v_gs=8.0, carga_areia=2.0, t_fita_mm=1.0)
    entradas = riser_geo.validar({"fonte": "catenaria", "pontos": [], "h": 120.0, "theta": 12.0, "passo": 5.0,
                                  "r_do_perfil": True, "camadas": [{"tipo": "carcaca", "espessura_mm": 7.0},
                                                                   {"tipo": "capa_externa", "espessura_mm": 10.0}]})
    resultado = riser_dnv.calcular(entradas, base)
    t = Tradutor("en", 3)
    vista = VistaModelo(t)
    vista.mostrar_riser(entradas, resultado, base)
    assert [vista.escolha_desenho.itemData(i) for i in range(vista.escolha_desenho.count())] == \
        ["perfil", "secao", "corte", "camadas3d", "vista3d"]
    _escolher(vista, "vista3d")
    assert vista.em_3d() and vista.titulo.text() == "Flexible riser — 3D view"
    diametro = cena3d.diametro_riser(base.d, entradas.camadas)
    assert abs(diametro - 0.184) <= 1e-15
    assert vista.cena3d == cena3d.cena_riser(resultado.perfil, diametro)
    cores = escala.cores({c.ponto.numero - 1: c.resultado.e_ly_mm_ano for c in resultado.pontos})
    assert vista.cores == cores
    _conferir_cores(vista.vista3d.dados, vista.cena3d, cores)
    assert _legenda(vista)[t("des3d.leg.d_riser_externo")] == repr(diametro)
    assert t("des3d.nota.riser_fundo") in vista.notas.text().splitlines()
    # a seção e o perfil continuam no 2D
    _escolher(vista, "secao")
    assert not vista.em_3d() and vista.desenho.componente == "secao"


def test_perfil_2d_depois_do_3d_nao_empurra_a_legenda(janela_principal, qapp):
    """O print do dono (BUGS.md §23): o perfil do riser, de volta da vista 3D, sem a legenda e as notas embaixo — a
    aba Model esticava para baixo da área visível. A área rolável pede ao conteúdo a altura para a largura (as notas
    quebram linha), feita das DICAS de tamanho; a do desenho 2D era a da cena (com a folga do arraste, até 3/4 da
    tela). Confere-se a dica, que decide a altura (a altura assentada chega por eventos em cascata: BUGS.md §19)."""
    from PyQt6.QtWidgets import QGraphicsView

    from tests.unit.test_janela_riser import BASE as BASE_RISER
    from tests.unit.test_janela_riser import _abrir_riser, _digitar_catenaria
    from tests.unit.test_janela_riser import _nova_erosao as _nova_erosao_flexivel

    j = janela_principal
    _nova_erosao_flexivel(j, qapp, BASE_RISER)
    dialogo = _abrir_riser(j, qapp)
    _digitar_catenaria(dialogo)
    dialogo.botao_calcular.click()
    dialogo.accept()
    qapp.processEvents()
    vista = j.vista_modelo
    area = j.abas_centrais.widget(0)
    assert area.widget() is vista and not vista.em_3d() and vista.escolha_desenho.currentData() == "perfil"
    _escolher(vista, "vista3d")
    qapp.processEvents()
    assert vista.em_3d()
    _escolher(vista, "perfil")
    qapp.processEvents()
    assert not vista.em_3d() and vista.legenda.rowCount() > 0 and vista.notas.text()
    dica_da_cena = QGraphicsView.sizeHint(vista.vista)        # a dica do Qt: a da cena, que punha a legenda fora
    print("a dica da cena:", dica_da_cena, "· a do desenho:", vista.vista.sizeHint(),
          "· a altura pedida pela aba:", vista.heightForWidth(area.viewport().width()))
    assert dica_da_cena.height() > MINIMO_VISTA.height()      # a condição do defeito existe nesta cena
    assert vista.vista.sizeHint() == MINIMO_VISTA and vista.pilha.sizeHint() == MINIMO_VISTA
    # a altura que a aba pede à área rolável não carrega mais a dica da cena
    assert vista.heightForWidth(area.viewport().width()) < dica_da_cena.height()


def test_dados_marcas_e_textos(qapp):
    t = Tradutor("en", 3)
    rota = rg.validar({"linha": "producao", "nos": NOS})
    cena = cena3d.cena_rota(rota, 0.15, 0.05)
    cores = {0: "#2c7bb6", 2: "#d7191c"}                            # o item 1 (a curva do nó 2) sem cor
    dados = v3.dados(cena, cores, t)
    assert [tuple(p) for p in dados.marcas] == [m.ponto for m in cena.marcas]
    assert [tuple(c) for c in dados.cores_marcas] == [v3.rgba(cores.get(m.item, COR_NEUTRA)) for m in cena.marcas]
    # a esfera do ajuste contém a cena e os eixos (no canto de baixo de x e de y, recuados: fora da caixa da cena)
    origem, comprimento = cena.eixos
    caixa = cena.caixa()
    assert origem[0] < caixa[0][0] and origem[1] < caixa[0][1]
    minimo = (origem[0], origem[1], caixa[0][2])
    maximo = tuple(max(caixa[1][k], origem[k] + comprimento * (k == 2)) for k in range(3))
    assert dados.centro == tuple((minimo[k] + maximo[k]) / 2.0 for k in range(3))
    assert dados.raio == math.dist(minimo, maximo) / 2.0
    assert [tuple(p) for p in dados.eixos] == [origem, (origem[0] + comprimento, origem[1], origem[2]), origem,
                                               (origem[0], origem[1] + comprimento, origem[2]), origem,
                                               (origem[0], origem[1], origem[2] + comprimento)]


def test_dados_da_malha_do_cfd(qapp):
    """As faces e as linhas da malha vão ao OpenGL com os pontos dela; as do alvo na cor dele, e o ajuste mostra o alvo."""
    res = caso("te")
    cena = cena_malha(res)
    alvo = "#f0b429"
    dados = v3.dados(cena, {res.alvo.item: alvo}, Tradutor("en", 3))
    assert len(dados.faces) == 0 and len(dados.grade_triangulos) == len(dados.grade_cores) == sum(len(g.faces) for g in cena.grades)
    assert len(dados.grade_linhas) == 2 * sum(len(g.arestas) for g in cena.grades)
    inicio = 0
    for grade in cena.grades:
        fim = inicio + len(grade.faces)
        assert np.array_equal(dados.grade_triangulos[inicio:fim], grade.vertices[grade.faces])
        assert {tuple(c) for c in dados.grade_cores[inicio:fim].tolist()} == {v3.rgba(v3.COR_GRADE if grade.item is None else alvo)}
        inicio = fim
    assert (dados.centro, dados.raio) == cena.foco
    # sem malha, as três listas chegam vazias, com a forma certa
    sem = v3.dados(cena3d.cena_rota(rg.validar({"linha": "producao", "nos": NOS}), 0.15, 0.05), {}, Tradutor("en", 3))
    assert (sem.grade_triangulos.shape, sem.grade_cores.shape, sem.grade_linhas.shape) == ((0, 3, 3), (0, 4), (0, 3))


def test_dados_dos_caminhos(qapp):
    """Cada pedaço vai ao OpenGL com as duas pontas e a cor do valor dele na escala; numa cena sem eles, as listas são vazias."""
    pares = np.array([[[0.0, 0, 0], [1, 0, 0]], [[1, 0, 0], [1, 2, 0]], [[0, 0, 3], [0, 1, 3]]])
    cena = cena3d.Cena3D("cfd_campo", 0.1, trilhas=cena3d.Trilhas3D(pares, np.array([10.0, 15.0, 20.0])),
                         escala=cena3d.Escala3D(Faixa(10.0, 20.0), "des.leg.cfd.velocidade_areia", "m/s", (10.0, 20.0)))
    dados = v3.dados(cena, {}, Tradutor("en", 3))
    assert np.array_equal(dados.trilhas, pares.reshape(-1, 3))
    tabela = cores_campo.de(Exibicao())
    cores = [tabela.tabela[tabela.niveis(np.array([v]), Faixa(10.0, 20.0))[0]] / 255.0 for v in (10.0, 10.0, 15.0, 15.0, 20.0, 20.0)]
    assert np.allclose(dados.cores_trilhas[:, :3], cores) and (dados.cores_trilhas[:, 3] == 1.0).all() and len({tuple(c) for c in cores}) == 3
    assert dados.centro == (0.5, 1.0, 1.5) and dados.raio == pytest.approx(math.sqrt(1.0 + 4.0 + 9.0) / 2.0, rel=1e-12)
    sem = v3.dados(cena3d.cena_rota(rg.validar({"linha": "producao", "nos": NOS}), 0.15, 0.05), {}, Tradutor("en", 3))
    assert (sem.trilhas.shape, sem.cores_trilhas.shape, sem.frente) == ((0, 3), (0, 4), None)


def test_o_nome_da_faixa_de_cores(qapp):
    """O da grandeza ou, numa equação do usuário, o que ele lhe deu."""
    for unidade, nome, dito in (("m/s", "", "[m/s]"), ("m/s", "Minha", "Minha [m/s]"), ("", "Cp", "Cp")):
        cena = cena3d.Cena3D("cfd_campo", 0.1, trilhas=cena3d.Trilhas3D(np.zeros((1, 2, 3)), np.array([10.0])),
                             escala=cena3d.Escala3D(Faixa(10.0, 20.0), "des.leg.cfd.velocidade_areia", unidade, (10.0, 20.0), nome))
        na_faixa = v3.dados(cena, {}, Tradutor("en", 3)).faixa[0]
        assert na_faixa == dito if nome else na_faixa == f"{Tradutor('en')('des.leg.cfd.velocidade_areia')} {dito}"


def test_a_vista_ajustada_mostra_o_que_tem_de_se_ver():
    """A câmera fica a menos de 55° da frente do que se quer ver, venha ele de onde vier; sem isso, a direção do isométrico de sempre."""
    assert v3.direcao_ajustada(None) == (c3.ELEVACAO_ISOMETRICA, c3.AZIMUTE_ISOMETRICO)
    sorteio = np.random.default_rng(1).normal(size=(500, 3))
    for frente in (*np.eye(3), *-np.eye(3), *(sorteio / np.linalg.norm(sorteio, axis=1)[:, None])):
        elevacao, azimute = map(math.radians, v3.direcao_ajustada(tuple(frente.tolist())))
        camera = (math.cos(elevacao) * math.cos(azimute), math.cos(elevacao) * math.sin(azimute), math.sin(elevacao))
        assert math.degrees(math.acos(float(np.dot(camera, frente)))) < 55.0
        # a direção exata vence a outra, e volta inteira
        elevacao, azimute = map(math.radians, v3.direcao_ajustada((1.0, 0.0, 0.0), tuple(frente.tolist())))
        camera = (math.cos(elevacao) * math.cos(azimute), math.cos(elevacao) * math.sin(azimute), math.sin(elevacao))
        assert camera == pytest.approx(frente, abs=1e-12)
    # a de um canto dá a mesma câmera que o canto que `frente` escolhe
    assert v3.direcao_ajustada(None, (-1.0, 1.0, -1.0)) == pytest.approx(v3.direcao_ajustada((-0.2, 0.9, -0.1)), abs=1e-9)


def test_o_programa_divide_o_opengl_antes_de_abrir():
    """Sem isto a segunda vista 3D do processo, a do relatório, desenhava sem as linhas; e depois de a aplicação existir já é tarde. Num processo à
    parte: neste, a aplicação já existe."""
    codigo = """
import sys
import gui.main as principal
from PyQt6.QtCore import QCoreApplication, Qt

def aplicacao(_argumentos):
    sys.exit(7 if QCoreApplication.testAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts) else 8)

principal.QApplication = aplicacao
principal._identidade_windows = lambda: None
principal.main()
"""
    fim = subprocess.run([sys.executable, "-c", codigo], cwd=Path(__file__).parents[2], capture_output=True, text=True, timeout=120)
    assert fim.returncode == 7, fim.stderr


class _GLDeEnsaio(QWidget):
    """O lugar da tela do OpenGL na régua sem ele: guarda as câmeras pedidas."""

    def __init__(self) -> None:
        super().__init__()
        self.opts = {"fov": 60.0}
        self.esfera = None
        self.cameras: list[Camera] = []

    def por_camera(self, camera: Camera, _ortografica: bool) -> None:
        self.cameras.append(camera)


@pytest.fixture
def com_tela(qapp, monkeypatch):
    """Uma Vista3D com a tela de ensaio à vista e a rota mostrada."""
    vista = v3.Vista3D(Tradutor("en", 3))
    tela = _GLDeEnsaio()
    vista.gl = tela
    vista.pilha.addWidget(tela)
    vista.vigiar(tela)
    monkeypatch.setattr(vista, "_montar", lambda: None)
    tela.resize(800, 400)
    vista.resize(800, 400)
    vista.show()                                                    # escondida, o Qt adia o evento de tamanho
    vista.mostrar(cena3d.cena_rota(rg.validar({"linha": "producao", "nos": NOS}), 0.15, 0.05), {})
    qapp.processEvents()
    yield vista, tela
    vista.close()


def _mouse(tela: QWidget, tipo: QEvent.Type, x: float, y: float) -> None:
    QApplication.sendEvent(tela, QMouseEvent(tipo, QPointF(x, y), QPointF(x, y), Qt.MouseButton.LeftButton, Qt.MouseButton.LeftButton,
                                             Qt.KeyboardModifier.NoModifier))


def _distancia(vista: v3.Vista3D, largura: float, altura: float) -> float:
    return c3.distancia_ajustada(vista.dados.raio, c3.Janela(largura, altura, 60.0), v3.FOLGA)


def test_ajuste_refeito_ao_mudar_de_tamanho_ate_o_gesto(com_tela):
    """Ajustada, a vista refaz o ajuste a cada tamanho novo (a distância pela proporção nova), da direção em que se está a olhar; depois de o
    usuário mover ou aproximar, mudar de tamanho não mexe na câmera dele; ajustar volta a vigiar (BUGS.md §18 h)."""
    vista, tela = com_tela
    isometrica = c3.rotacao_da_vista(c3.ISOMETRICA)
    assert vista.ajustada and tela.cameras[-1] == Camera(vista.dados.centro, _distancia(vista, 800.0, 400.0), isometrica)
    vista.resize(1000, 250)                                         # o layout muda: o ajuste se refaz
    assert (tela.width(), tela.height()) == (1000, 250)
    assert tela.cameras[-1] == Camera(vista.dados.centro, _distancia(vista, 1000.0, 250.0), isometrica)
    # girar em volta do meio da cena não a tira da vista: ela continua ajustada, da direção nova
    vista.navegador.fazer(c3.CIMA)
    vista.navegador.definir(vista.navegador._para or vista.navegador.camera)
    vista.resize(900, 300)
    assert vista.ajustada and tela.cameras[-1] == Camera(vista.dados.centro, _distancia(vista, 900.0, 300.0), c3.rotacao_da_vista(c3.CIMA))
    for gesto in (lambda: QApplication.sendEvent(tela, QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_Left, Qt.KeyboardModifier.NoModifier)),
                  lambda: vista.navegador.definir(c3.aproximada(vista.navegador.camera, 0.5, vista.dados.centro))):
        vista.ajustar()
        gesto()
        assert not vista.ajustada
        n = len(tela.cameras)
        vista.resize(vista.width() + 10, 300)                       # a câmera do usuário fica
        assert len(tela.cameras) == n
    vista.enquadrar(animar=False)
    assert vista.ajustada and vista.navegador.tem_anterior()
    # um clique sozinho não mexe em nada
    _mouse(tela, QEvent.Type.MouseButtonPress, 5.0, 5.0)
    _mouse(tela, QEvent.Type.MouseButtonRelease, 5.0, 5.0)
    assert vista.ajustada


def test_aproximar_de_um_ponto(com_tela):
    """O ponto dado fica no meio da vista e a largura dada vai de um lado ao outro dela, da mesma direção."""
    vista, _tela = com_tela
    n = vista.navegador
    antes, ponto, largura = n.camera, tuple(vista.dados.linhas[0]), 0.31
    vista.aproximar(ponto, largura)
    direita = c3.matriz(n.camera.rotacao)[0]
    lugares, _fundo = c3.projetados(n.camera, n.janela(), [ponto, *(np.asarray(ponto) + lado * largura / 2.0 * direita for lado in (-1.0, 1.0))])
    janela = n.janela()
    assert lugares[0] == pytest.approx((janela.largura / 2.0, janela.altura / 2.0), abs=1e-6)
    assert lugares[1:, 0] == pytest.approx((0.0, janela.largura), abs=1e-6)
    assert n.camera.rotacao == antes.rotacao and not vista.ajustada


def test_a_cena_mostrada_de_novo_deixa_a_camera_onde_esta(com_tela):
    """Outra língua ou outro campo da mesma malha: a vista que o usuário achou não se perde. Outra cena abre inteira."""
    vista, tela = com_tela
    vista.navegador.definir(Camera((1.0, 2.0, 3.0), 4.0, c3.rotacao_da_vista(c3.CIMA)))
    vista.mostrar(vista.cena, {0: "#ff0000"})
    assert vista.navegador.camera == Camera((1.0, 2.0, 3.0), 4.0, c3.rotacao_da_vista(c3.CIMA))
    outros = [{**NOS[0], "x": -50.0}, *NOS[1:]]
    vista.mostrar(cena3d.cena_rota(rg.validar({"linha": "producao", "nos": outros}), 0.15, 0.05), {})
    assert vista.ajustada and vista.navegador.camera.rotacao == c3.rotacao_da_vista(c3.ISOMETRICA) and not vista.navegador.tem_anterior()


def test_o_ponto_debaixo_do_cursor(com_tela):
    """O da face mais perto de quem olha; num corte que se vê por dentro, o da parede do fundo; sem face ali, o da linha de centro; fora de tudo, nada."""
    vista, _tela = com_tela
    n = vista.navegador
    n.definir(Camera(tuple(vista.dados.vertices[0].tolist()), 2.0, n.camera.rotacao))           # de perto: o tubo é fino de longe
    (lugar,), _fundo = c3.projetados(n.camera, n.janela(), [vista.dados.linhas[0]])
    achado = vista._ponto_em(*lugar)
    olho = c3.matriz(n.camera.rotacao)[2]
    assert achado is not None and olho @ np.subtract(achado, vista.dados.linhas[0]) > 0.0       # à frente da linha de centro: a parede de cá
    vista._triangulos = np.empty((0, 3, 3))
    assert vista._ponto_em(*lugar) == pytest.approx(vista.dados.linhas[0], abs=1e-9)
    assert vista._ponto_em(lugar[0] + 300.0, lugar[1] + 150.0) is None
    # uma malha aberta: das duas faces na mesma reta, só se vê a que está de costas
    y = np.array([[-1.0, -1.0, -1.0], [1.0, 1.0, 1.0]])
    x, z = np.array([-1.0, 1.0, 0.0]), np.array([-1.0, -1.0, 2.0])
    faces = np.stack([np.stack([np.tile(x, (2, 1)), y, np.tile(z, (2, 1))], axis=-1)]).reshape(2, 3, 3)          # as normais para −y
    vista.dados = dataclasses.replace(vista.dados, grade_triangulos=np.stack([faces[0], faces[1][::-1]]), linhas=np.empty((0, 3)))
    n.definir(Camera((0.0, 0.0, 0.0), 5.0, c3.rotacao_da_vista(c3.FRENTE)))
    centro = (n.janela().largura / 2.0, n.janela().altura / 2.0)
    for por_dentro, esperado in ((False, -1.0), (True, 1.0)):
        vista.cena = dataclasses.replace(vista.cena, por_dentro=por_dentro)
        assert vista._ponto_em(*centro) == pytest.approx((0.0, esperado, 0.0), abs=1e-12)


def test_o_botao_de_ajustar_guarda_a_direcao(qapp, monkeypatch):
    """«Fit view» na aba Model: no 2D o desenho inteiro, no 3D a cena inteira, da direção em que se está; os botões da vista 3D só com ela."""
    vista = VistaModelo(Tradutor("en", 3))
    pedidos = []
    monkeypatch.setattr(vista.vista3d, "enquadrar", lambda: pedidos.append("3d"))
    monkeypatch.setattr(vista.vista, "ajustar", lambda: pedidos.append("2d"))
    vista.mostrar_rota(rg.validar({"linha": "producao", "nos": NOS}), None, {}, None, BASE)
    pedidos.clear()
    vista.botao_ajustar.click()
    assert pedidos == ["2d"] and vista.barra3d.isHidden()
    vista.escolha_desenho.setCurrentIndex(vista.escolha_desenho.findData("vista3d"))
    vista.botao_ajustar.click()
    assert pedidos == ["2d", "3d"] and vista.barra3d.isHidden()                 # sem OpenGL não há o que os botões mover
    vista.vista3d.gl = object()
    monkeypatch.setattr(vista.vista3d, "mostrar", lambda *_: None)
    vista._mostrar_3d(vista.cena3d)
    assert not vista.barra3d.isHidden()
    vista._mostrar_3d(None)
    assert vista.barra3d.isHidden()


def test_a_ajuda_diz_as_teclas_do_costume_escolhido(qapp):
    t = Tradutor("en", 3)
    vista = VistaModelo(t)
    vista.escolhas["rota"] = "vista3d"
    vista.mostrar_rota(rg.validar({"linha": "producao", "nos": NOS}), None, {}, None, BASE)
    assert t("ui.des3d.ajuda", mover="Ctrl", aproximar="Shift") in vista.notas.text()
    antes = vista.notas.text().splitlines()
    vista.vista3d.comandos.esquemas["shift_move"].trigger()
    depois = vista.notas.text().splitlines()
    assert t("ui.des3d.ajuda", mover="Shift", aproximar="Ctrl") in depois and sum(a != b for a, b in zip(antes, depois, strict=True)) == 1


def test_exportar_3d_sem_opengl_e_extensao(qapp, tmp_path: Path):
    vista = VistaModelo(Tradutor("en", 3))
    vista.escolhas["rota"] = "vista3d"
    vista.mostrar_rota(rg.validar({"linha": "producao", "nos": NOS}), None, {}, None, BASE)
    with pytest.raises(ValueError):
        vista.exportar(tmp_path / "x.svg")                           # o 3D só exporta PNG
    with pytest.raises(RuntimeError):
        vista.exportar(tmp_path / "x.png")                           # e só com OpenGL
    assert not (tmp_path / "x.png").exists()
