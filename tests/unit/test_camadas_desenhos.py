"""OS DESENHOS DAS CAMADAS por dentro (core/geometria/camadas/secoes.py, desenho_riser.py, corte_camadas.py, camadas_3d.py): a seção transversal, o
corte ao longo do duto e o 3D descascado mostram a mesma peça. As réguas medem os polígonos e a superfície: a parte da camada que eles enchem contra a
do preenchimento, um corte contra o outro, o volume pela superfície fechada, o sentido da hélice pela torção dela. Sem dados, a seção é a de antes."""
from __future__ import annotations

import math

import numpy as np
import pytest

from core.geometria import camadas_3d, corte_camadas, desenho_riser
from core.geometria import riser as riser_geo
from core.geometria.camadas import conferencia, medidas, secoes
from core.geometria.camadas import dados as dc
from core.geometria.primitivas import Circulo, Cota, Linha, Poligono, Rotulo
from core.geometria.riser import Camada
from tests import camadas_casos as casos
from tests.unit.test_camadas_do_flexivel import _dentro

MM = 1000.0


def _camadas(brutas: list[dict] | None = None) -> tuple[Camada, ...]:
    return riser_geo.validar(casos.entradas(camadas=casos.camadas() if brutas is None else brutas)).camadas


def _uma(tipo: str, bruto: dict | None, espessura: float) -> tuple[Camada, ...]:
    return (Camada(tipo, espessura, None if bruto is None else dc.validar(tipo, bruto, 1)),)


def _area(p: np.ndarray) -> float:
    x, y = p.T
    return abs(float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))) / 2.0


MEDIDAS = conferencia.medir(casos.D, _camadas()).camadas
ENROLADAS = [i for i, m in enumerate(MEDIDAS) if secoes.formas(m)]


def test_as_que_se_enrolam_tem_forma():
    assert ENROLADAS == [0, 2, 3, 4, 5, 6, 7, 8] and [len(secoes.formas(MEDIDAS[i])) for i in ENROLADAS] == [1, 1, 1, 2, 1, 2, 1, 1]
    sem_sentido = medidas.medir(dc.validar("armadura_tracao", {**casos.fios(46, "direita"), "sentido": None}, 1), 200.0, 4.0, 1)
    assert secoes.formas(sem_sentido) == ()


@pytest.mark.parametrize("i", [3, 5, 7])
def test_os_dois_cortes_enchem_o_preenchimento(i):
    """Um fio retangular: a parte de metal é a mesma em qualquer corte, b/v."""
    m = MEDIDAS[i]
    f, h = secoes.formas(m)[0], m.helices[0]
    comprimento = 7.0 * h.avanco / h.n                                # sete vãos inteiros ao longo do duto
    longo = sum(_area(p) for p in secoes.no_corte_longitudinal(f, m.dentro, comprimento))
    assert math.isclose(longo / (comprimento * m.espessura), h.largura / h.vao, rel_tol=1e-12)
    pecas = secoes.no_corte_transversal(f, m.dentro)
    assert len(pecas) == h.n
    anel = math.pi * (m.fora ** 2 - m.dentro ** 2) / 4.0
    assert math.isclose(sum(_area(p) for p in pecas) / anel, h.largura / h.vao, rel_tol=2e-3)       # as cordas de 5° são mais curtas que os arcos


@pytest.mark.parametrize("i", ENROLADAS)
def test_os_dois_cortes_mostram_a_mesma_peca(i):
    """Numa hélice, girar em volta do duto é andar ao longo dele: o que a seção tem a um ângulo, visto de trás de quem avança, o corte tem a uma
    distância, raio a raio."""
    m = MEDIDAS[i]
    raios = np.linspace(m.dentro / 2.0, m.fora / 2.0, 403)[1:-1]
    for f in secoes.formas(m):
        h = f.helice
        lado = 1.0 if h.sentido == "direita" else -1.0
        cortados = secoes.no_corte_longitudinal(f, m.dentro, 3.0 * h.avanco / h.n)
        pecas = secoes.no_corte_transversal(secoes.refinada(f, math.radians(0.05)), m.dentro)
        for a in (0.31, 1.7, 2.9, 4.4, 5.8):                          # no sentido dos ponteiros, para quem olha para onde o escoamento vai
            z = (-lado * a / (2.0 * math.pi) * h.avanco) % (h.avanco / h.n) + h.avanco / h.n
            no_corte = sum(_dentro(p, np.column_stack([np.full(len(raios), z), raios])).astype(int) for p in cortados)
            na_secao = sum(_dentro(p, np.column_stack([raios * math.cos(-a), raios * math.sin(-a)])).astype(int) for p in pecas)
            assert no_corte.max() <= 1 and no_corte.any() and np.sum(no_corte != na_secao) <= 4, (h, a)       # só em raios rentes a uma face


def test_o_perfil_em_z_enche_a_alma_e_as_duas_abas():
    m = MEDIDAS[2]
    trespasse = 15.0 - m.helices[0].vao
    area = 2.0 * trespasse * 2.6 + (14.0 - 2.0 * trespasse) * 6.2
    assert math.isclose(_area(secoes.formas(m)[0].contorno), area, rel_tol=1e-12)


def test_a_fita_e_uma_faixa_da_largura_dela_em_degraus():
    """Cada volta passa por cima da de trás: sem furo nem entrada de uma na outra, e as duas empilhadas enchem a altura do ply."""
    m = MEDIDAS[4]
    f = secoes.formas(m)[0]
    assert math.isclose(f.contorno[:, 0].max() - f.contorno[:, 0].min(), 60.0, rel_tol=1e-12)
    x = np.linspace(-1000.0, -1000.0 + f.helice.vao, 997)
    y = np.linspace(0.0, 1.0, 101)[1:-1] - 1e-7
    pontos = np.stack(np.meshgrid(x, y, indexing="ij"), axis=-1).reshape(-1, 2)
    vezes = sum(_dentro(f.contorno + (k * f.helice.vao, 0.0), pontos).astype(int) for k in range(-22, -17)).reshape(len(x), len(y))
    assert vezes.max() == 1                                            # uma volta não entra na vizinha
    empilhadas = np.array([len(np.flatnonzero(np.diff(np.concatenate([[0], coluna, [0]])) == 1)) for coluna in vezes])
    assert set(np.unique(vezes.sum(axis=1) > 0)) == {True} and empilhadas.max() == 1


def test_um_perfil_em_c_mostra_so_o_lugar_dele():
    m = medidas.medir(dc.validar("armadura_pressao", {**casos.Z, "perfil": "c"}, 1), 200.0, 6.2, 1)
    assert secoes.so_o_vao(m) and math.isclose(_area(secoes.formas(m)[0].contorno), m.helices[0].vao * 6.2, rel_tol=1e-12)
    assert "des.nota.camadas_so_vao" in corte_camadas.notas([m]) and "des.nota.camadas_so_vao" not in corte_camadas.notas(MEDIDAS)


def test_a_tira_virada_poe_a_alma_de_frente():
    """`frente`: a face que recebe o escoamento. A outra é a mesma tira, no espelho, com a linha molhada percorrida ao contrário."""
    alma = medidas.medir(dc.validar("carcaca", {**casos.TIRA, "frente": "alma"}, 1), MEDIDAS[0].dentro, 5.5, 1)
    uma, outra = secoes.molhada(MEDIDAS[0]), secoes.molhada(alma)
    assert np.allclose(outra[::-1] * (-1.0, 1.0), uma, atol=1e-12)
    f, g = secoes.formas(MEDIDAS[0])[0], secoes.formas(alma)[0]
    assert np.allclose(np.sort(g.contorno[:, 0]), np.sort(-f.contorno[:, 0]), atol=1e-12) and math.isclose(_area(f.contorno), _area(g.contorno), rel_tol=1e-12)
    # nas duas o metal fica à esquerda de quem anda pela linha que o fluido molha
    for linha, forma in ((uma, f), (outra, g)):
        i = int(np.argmax(np.linalg.norm(np.diff(linha, axis=0), axis=1)))
        passo = linha[i + 1] - linha[i]
        meio = (linha[i] + linha[i + 1]) / 2.0 + 0.3 * np.array([-passo[1], passo[0]]) / np.linalg.norm(passo)
        assert any(_dentro(forma.contorno + (k * forma.helice.vao, 0.0), meio[None])[0] for k in (-1, 0, 1))


# ---- a seção e o corte ----

def test_a_secao_sem_dados_e_a_de_antes():
    brutas = [{"tipo": c["tipo"], "espessura_mm": c["espessura_mm"]} for c in casos.camadas()]
    des = desenho_riser.desenhar_secao(casos.D, _camadas(brutas))
    assert not [i for i in des.pecas if isinstance(i, Poligono)] and des.notas == ["des.nota.secao_usuario"]
    circulos = [i for i in des.pecas if isinstance(i, Circulo)]
    assert [c.estilo for c in circulos] == ["carcaca"] * 2 + ["parede"] * 9
    raio = casos.D / 2.0
    for circulo, bruta in zip(circulos[1:], brutas):
        raio += bruta["espessura_mm"] / MM
        assert math.isclose(circulo.raio, raio, rel_tol=1e-12)


def test_a_secao_com_os_dados():
    des = desenho_riser.desenhar_secao(casos.D, _camadas())
    por_camada = {estilo: sum(isinstance(i, Poligono) and i.estilo == estilo for i in des.pecas) for estilo in ("componente", "fita")}
    assert por_camada == {"componente": 1 + 2 + 2 + 46 + 50, "fita": 2 + 2 + 2}
    finos = [i for i in des.pecas if isinstance(i, Circulo) and i.estilo == "tangente"]
    # as duas faces da carcaça desenhada e as duas divisões da barreira em subcamadas
    assert np.allclose(sorted(c.raio * MM for c in finos), [76.2, 81.7, 83.2, 88.2])
    assert des.notas == ["des.nota.secao_usuario", "des.nota.camadas_formas", "des.nota.camadas_so_espessura"]


def test_o_corte_ao_longo_do_duto():
    camadas = _camadas()
    des = corte_camadas.desenhar(casos.D, camadas)
    parede = math.fsum(c.espessura_mm for c in camadas)
    comprimento = max(4 * 16.0, 2.5 * parede)
    pontos = np.array([p for i in des.pecas if isinstance(i, Poligono) for p in i.pontos]) * MM
    assert pontos[:, 0].min() >= -1e-9 and pontos[:, 0].max() <= comprimento + 1e-9 and pontos[:, 1].min() >= -1e-9 and pontos[:, 1].max() <= parede
    cotas = {i.ident: i for i in des.pecas if isinstance(i, Cota)}
    assert math.isclose(cotas["cota:parede"].valor, parede, rel_tol=1e-12) and cotas["cota:passo"].valor == 16.0
    # cada cota vai de uma ponta à outra do que ela diz
    assert all(math.isclose(math.dist(c.a, c.b) * MM, c.valor, rel_tol=1e-12) for c in cotas.values())
    nomes = [i for i in des.pecas if isinstance(i, Rotulo)]
    assert [i.chave for i in nomes] == ["camada." + c.tipo for c in camadas]
    # cada nome liga-se ao meio da espessura da sua camada
    fora = np.cumsum([c.espessura_mm for c in camadas])
    assert np.allclose([i.ponto[1] * MM for i in nomes], fora - [c.espessura_mm / 2.0 for c in camadas], atol=1e-9)
    # as faces das camadas, na altura delas; a de dentro da carcaça não é uma linha
    faces = sorted(i.a[1] * MM for i in des.pecas if isinstance(i, Linha) and i.estilo == "parede")
    assert np.allclose(faces, np.cumsum([c.espessura_mm for c in camadas]), atol=1e-9)
    assert des.legenda[1].valor == pytest.approx(casos.D + 2.0 * parede / MM, rel=1e-12)
    # a carcaça lisa, sem os dados, volta a ter a face de dentro, e o corte não tem o passo dela
    lisa = corte_camadas.desenhar(casos.D, (Camada("carcaca", 5.5), *camadas[1:]))
    assert "cota:passo" not in {i.ident for i in lisa.pecas if isinstance(i, Cota)}
    assert min(i.a[1] for i in lisa.pecas if isinstance(i, Linha) and i.estilo == "parede") == 0.0


# ---- o 3D ----

def _volume(grades) -> float:
    """O que uma superfície fechada encerra, pela divergência; positivo com as normais para fora."""
    total = 0.0
    for g in grades:
        a, b, c = (g.vertices[g.faces[:, i]] for i in range(3))
        total += float(np.sum(np.einsum("ij,ij->i", a, np.cross(b, c)))) / 6.0
    return total


@pytest.mark.parametrize("sentido", ["direita", "esquerda"])
def test_o_volume_dos_fios_pela_superficie(sentido):
    cena = camadas_3d.cena_camadas(casos.D, _uma("armadura_tracao", casos.fios(30, sentido), 4.0))
    m = medidas.medir(dc.validar("armadura_tracao", casos.fios(30, sentido), 1), casos.D * MM, 4.0, 1)
    comprimento = camadas_3d.FRACAO * m.fora
    esperado = math.pi * (m.fora ** 2 - m.dentro ** 2) / 4.0 * comprimento * m.helices[0].preenchimento
    assert math.isclose(_volume(cena.grades) * MM ** 3, esperado, rel_tol=6e-3)                     # o passo de 7.5° em volta


@pytest.mark.parametrize("sentido", ["direita", "esquerda"])
def test_o_sentido_da_helice(sentido):
    """O giro de uma peça de um plano ao seguinte: num parafuso comum, no sentido dos ponteiros para quem olha para onde ele avança."""
    m = medidas.medir(dc.validar("armadura_tracao", casos.fios(30, sentido), 1), casos.D * MM, 4.0, 1)
    h = m.helices[0]
    z = np.array([0.0, h.avanco / 4.0])
    um_quarto = np.diff(secoes.angulos(h, np.zeros(2), z))[0]
    assert math.isclose(um_quarto, math.pi / 2.0 if sentido == "direita" else -math.pi / 2.0, rel_tol=1e-12)
    # no espaço, com o eixo em x: a torção da curva é positiva numa hélice à direita
    t = np.linspace(0.0, 0.3, 4) * h.avanco
    curva = np.stack([t, *(100.0 * f(secoes.angulos(h, np.zeros(4), t)) for f in (np.cos, np.sin))], axis=1)
    d1, d2, d3 = np.diff(curva, axis=0)[0], np.diff(curva, 2, axis=0)[0], np.diff(curva, 3, axis=0)[0]
    assert (np.linalg.det([d1, d2, d3]) > 0.0) == (sentido == "direita")


def test_as_camadas_descascadas():
    camadas = _camadas()
    cena = camadas_3d.cena_camadas(casos.D, camadas)
    assert cena.tipo == "camadas" and [r.chave for r in cena.rotulos][:len(camadas)] == ["camada." + c.tipo for c in camadas]
    assert cena.diametro == pytest.approx(casos.D + 2.0 * math.fsum(c.espessura_mm for c in camadas) / MM, rel=1e-12)
    fins, dentro = [], casos.D / 2.0
    for i, camada in enumerate(camadas):
        fora = dentro + camada.espessura_mm / MM
        dela = np.concatenate([g.vertices for g in cena.grades if g.item == i])
        raio = np.hypot(dela[:, 1], dela[:, 2])
        assert raio.min() >= dentro * (1.0 - 1e-9) and raio.max() <= fora * (1.0 + 1e-9), i           # cada uma no lugar dela
        fins.append(dela[:, 0].max())
        assert dela[:, 0].min() >= -1e-12
        dentro = fora
    pedaco = camadas_3d.FRACAO * cena.diametro
    assert np.allclose(fins, pedaco * np.arange(len(camadas), 0, -1), rtol=1e-9)                       # a de dentro é a mais comprida


def test_a_carcaca_no_furo():
    """O que se vê pela ponta aberta é a linha molhada, levada pela hélice, com a normal para o eixo."""
    cena = camadas_3d.cena_camadas(casos.D, _camadas()[:2])
    faces = [g for g in cena.grades if g.item == 0]
    x_fim = max(g.vertices[:, 0].max() for g in cena.grades if g.item == 1)
    furo = [g for g in faces if g.vertices[:, 0].max() <= x_fim + 1e-9 and np.ptp(g.vertices[:, 0]) > 0.0]
    assert len(furo) == 1
    g = furo[0]
    raio = np.hypot(g.vertices[:, 1], g.vertices[:, 2])
    assert math.isclose(raio.min(), casos.D / 2.0, rel_tol=1e-9) and math.isclose(raio.max(), casos.D / 2.0 + 4.5 / MM, rel_tol=1e-9)
    a, b, c = (g.vertices[g.faces[:, i]] for i in range(3))
    normal, meio = np.cross(b - a, c - a), (a + b + c) / 3.0
    para_o_eixo = -np.sum(normal[:, 1:] * meio[:, 1:], axis=1)
    na_face = np.isclose(np.hypot(meio[:, 1], meio[:, 2]), casos.D / 2.0, rtol=2e-3)
    assert na_face.any() and (para_o_eixo[na_face] > 0.0).all()


def test_uma_capa_em_subcamadas_e_uma_camada_lisa():
    cena = camadas_3d.cena_camadas(casos.D, _uma("barreira_pressao", casos.CAPA, 8.0))
    fins = sorted({round(float(g.vertices[:, 0].max()), 9) for g in cena.grades if np.ptp(g.vertices[:, 0]) > 0.0})
    assert np.allclose(np.array(fins) / fins[-1], [1.0 / 3.0, 2.0 / 3.0, 1.0], rtol=1e-6)
    lisa = camadas_3d.cena_camadas(casos.D, _uma("capa_externa", None, 9.0))
    fora = casos.D * MM + 18.0
    cheio = math.pi * (fora ** 2 - (casos.D * MM) ** 2) / 4.0 * camadas_3d.FRACAO * fora
    assert math.isclose(_volume(lisa.grades) * MM ** 3, cheio, rel_tol=1e-3)
