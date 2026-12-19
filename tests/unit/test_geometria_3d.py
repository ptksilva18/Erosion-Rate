"""A GEOMETRIA da vista 3D (a fase 5 da janela principal), conferida À MÃO: cada vértice na superfície verdadeira (a
distância ao eixo de cada trecho, ao centro da esfera), a mitra sem fresta (o anel de emenda a r dos DOIS eixos e no
plano bissetor), as faces para fora, o arco da curva tangente aos trechos com o raio R·D (os pontos de tangência e o
centro refeitos com números escritos aqui), a regra da curva que não cabe, os itens das peças (as mesmas posições
dos desenhos 2D) e a cena do riser. Tolerância 1e-12 (relativa ao tamanho da cena)."""
from __future__ import annotations

import math

import pytest

from core.geometria import cena3d as c3
from core.geometria import malha3d as m
from core.geometria import riser as rg
from core.geometria import rota as rotag

TOL = 1e-12


def _dist_reta(x, a, w) -> float:
    """A distância do ponto x à reta por a com a direção unitária w: |(x − a) × w|."""
    d = (x[0] - a[0], x[1] - a[1], x[2] - a[2])
    cruz = (d[1] * w[2] - d[2] * w[1], d[2] * w[0] - d[0] * w[2], d[0] * w[1] - d[1] * w[0])
    return math.sqrt(cruz[0] ** 2 + cruz[1] ** 2 + cruz[2] ** 2)


def _normal(malha, face):
    a, b, c = (malha.vertices[i] for i in face)
    u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
    v = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
    return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])


def _centro_face(malha, face):
    return tuple(sum(malha.vertices[i][k] for i in face) / 3.0 for k in range(3))


def _para_fora_do_eixo(malha, a, w) -> bool:
    """Toda face com a normal apontando para longe do eixo (a reta por a com a direção w)."""
    for face in malha.faces:
        g = _centro_face(malha, face)
        d = (g[0] - a[0], g[1] - a[1], g[2] - a[2])
        t = d[0] * w[0] + d[1] * w[1] + d[2] * w[2]
        radial = (d[0] - t * w[0], d[1] - t * w[1], d[2] - t * w[2])
        n = _normal(malha, face)
        if n[0] * radial[0] + n[1] * radial[1] + n[2] * radial[2] <= 0.0:
            return False
    return True


# ---- as malhas -------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("w", [(1.0, 0.0, 0.0), (0.0, 0.0, -1.0), (0.6, 0.8, 0.0), (1 / 3, -2 / 3, 2 / 3)])
def test_base_ortonormal_destra(w):
    u, v = m.base_ortonormal(w)
    for x, y, esperado in ((u, u, 1.0), (v, v, 1.0), (u, v, 0.0), (u, w, 0.0), (v, w, 0.0)):
        assert abs(sum(a * b for a, b in zip(x, y)) - esperado) <= TOL
    cruz = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    assert all(abs(a - b) <= TOL for a, b in zip(cruz, w))   # u × v = w


def test_tronco_cilindro_e_cone():
    a, b = (1.0, 2.0, 3.0), (1.0, 2.0, 7.0)              # o eixo vertical de 4 m
    cil = m.tronco(a, b, 0.5, 0.5, lados=12)
    assert len(cil.vertices) == 24 and len(cil.faces) == 24
    for x in cil.vertices[:12]:
        assert abs(_dist_reta(x, a, (0.0, 0.0, 1.0)) - 0.5) <= TOL and x[2] == 3.0
    for x in cil.vertices[12:]:
        assert abs(_dist_reta(x, a, (0.0, 0.0, 1.0)) - 0.5) <= TOL and x[2] == 7.0
    assert _para_fora_do_eixo(cil, a, (0.0, 0.0, 1.0))
    cone = m.tronco(a, b, 0.5, 0.25, lados=12)
    assert all(abs(_dist_reta(x, a, (0.0, 0.0, 1.0)) - 0.25) <= TOL for x in cone.vertices[12:])
    assert _para_fora_do_eixo(cone, a, (0.0, 0.0, 1.0))


def test_esfera_e_disco():
    centro = (10.0, -4.0, 2.5)
    esf = m.esfera(centro, 0.3, lados=16, paralelos=8)
    assert len(esf.vertices) == 2 + 7 * 16 and len(esf.faces) == 2 * 16 * 7
    assert all(abs(math.dist(x, centro) - 0.3) <= TOL for x in esf.vertices)
    for face in esf.faces:   # para fora: a normal no sentido do centro da face menos o centro da esfera
        g = _centro_face(esf, face)
        n = _normal(esf, face)
        assert sum(n[k] * (g[k] - centro[k]) for k in range(3)) > 0.0
    dis = m.disco(centro, (0.0, 1.0, 0.0), 0.3, lados=16)
    assert all(_normal(dis, f)[1] > 0.0 for f in dis.faces)
    assert all(abs(math.dist(x, centro) - 0.3) <= TOL and x[1] == -4.0 for x in dis.vertices[1:])


def test_tubo_varrido_mitra_sem_fresta():
    """Dois trechos com 60° de deflexão no plano xy: o anel de emenda está a r dos dois eixos e no plano bissetor."""
    p0, p1 = (0.0, 0.0, 0.0), (4.0, 0.0, 0.0)
    p2 = (4.0 + 3.0 * 0.5, 3.0 * math.sqrt(3.0) / 2.0, 0.0)     # 3 m a 60° de +x
    r = 0.2
    pecas = m.tubo_varrido([p0, p1, p2], r, lados=24)
    assert len(pecas) == 2
    w_a, w_b = (1.0, 0.0, 0.0), (0.5, math.sqrt(3.0) / 2.0, 0.0)
    primeiro, segundo = pecas
    for x in primeiro.vertices[:24]:          # a ponta de entrada: no plano x = 0 e a r do eixo
        assert x[0] == 0.0 and abs(_dist_reta(x, p0, w_a) - r) <= TOL
    bissetor = (math.cos(math.radians(30.0)), math.sin(math.radians(30.0)), 0.0)  # (w_a + w_b)/|…| à mão
    for x in primeiro.vertices[24:]:          # o anel da mitra
        assert abs(_dist_reta(x, p0, w_a) - r) <= TOL
        assert abs(_dist_reta(x, p1, w_b) - r) <= TOL
        assert abs(sum((x[k] - p1[k]) * bissetor[k] for k in range(3))) <= TOL
    assert segundo.vertices[:24] == primeiro.vertices[24:]   # o mesmo anel nos dois trechos (sem fresta)
    for x in segundo.vertices[24:]:           # a ponta de saída: perpendicular ao 2.º trecho
        assert abs(_dist_reta(x, p1, w_b) - r) <= TOL
        assert abs(sum((x[k] - p2[k]) * w_b[k] for k in range(3))) <= TOL
    for k in range(24):                       # cada aresta longitudinal é uma geratriz: paralela ao trecho
        a, b = segundo.vertices[k], segundo.vertices[24 + k]
        assert _dist_reta(b, a, w_b) <= TOL
    assert _para_fora_do_eixo(primeiro, p0, w_a) and _para_fora_do_eixo(segundo, p1, w_b)


def test_tubo_varrido_recusa():
    with pytest.raises(ValueError):
        m.tubo_varrido([(0.0, 0.0, 0.0)], 0.1)
    with pytest.raises(ValueError):
        m.tubo_varrido([(0.0, 0.0, 0.0), (1.0, 0.0, 0.0)], 0.0)
    with pytest.raises(ValueError):           # 120° de deflexão: acima da mitra
        m.tubo_varrido([(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.5, math.sqrt(3.0) / 2.0, 0.0)], 0.1)
    with pytest.raises(ValueError):           # dois pontos iguais
        m.tubo_varrido([(0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (1.0, 0.0, 0.0)], 0.1)


# ---- o arco da curva ------------------------------------------------------------------------------------------
def test_arco_de_90_graus_a_mao():
    """Vértice na origem, chega por +x e sai por +y, R = 2 m: T = 2·tan 45° = 2, tangências em (−2, 0, 0) e
    (0, 2, 0), centro (−2, 2, 0); 18 cordas de 5°; o ponto do meio (θ = 45°) em (−2 + √2, 2 − √2, 0)."""
    pontos = c3.arco((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), 2.0, 2.0, 90.0)
    assert len(pontos) == 19
    assert pontos[0] == (-2.0, 0.0, 0.0) and pontos[-1] == (0.0, 2.0, 0.0)
    assert all(abs(math.dist(x, (-2.0, 2.0, 0.0)) - 2.0) <= TOL and x[2] == 0.0 for x in pontos)
    meio = pontos[9]
    assert abs(meio[0] - (-2.0 + math.sqrt(2.0))) <= TOL and abs(meio[1] - (2.0 - math.sqrt(2.0))) <= TOL
    cordas = [math.dist(a, b) for a, b in zip(pontos, pontos[1:])]
    assert max(cordas) - min(cordas) <= TOL                  # cordas iguais
    assert abs(cordas[0] - 2.0 * 2.0 * math.sin(math.radians(2.5))) <= TOL   # a corda de 5°: 2R·sin(2.5°)


def no(x, y, z, componente="", r=None) -> dict:
    return {"x": x, "y": y, "z": z, "componente": componente, "r": r}


def rota(*nos, linha="producao"):
    return rotag.validar({"linha": linha, "nos": list(nos)})


def test_tangentes_e_curva_que_nao_cabe():
    """D = 0.2 m. Nó 2: curva R = 1.5 D a 90° → T = 1.5·0.2·tan 45° = 0.3 m. Nó 3: curva R = 5 D a 90° → T = 1 m.
    O trecho 2–3 tem 1.2 m < 0.3 + 1 = 1.3: as DUAS não cabem (a regra simétrica); com 1.3 m, as duas cabem (≤)."""
    curta = rota(no(0, 0, 0), no(10, 0, 0, "curva", 1.5), no(10, 1.2, 0, "curva", 5.0), no(0, 1.2, 0))
    tangentes, nao = c3.tangentes_das_curvas(curta, 0.2)
    assert tangentes == {} and nao == [2, 3]
    justa = rota(no(0, 0, 0), no(10, 0, 0, "curva", 1.5), no(10, 1.5, 0, "curva", 5.0), no(0, 1.5, 0))
    tangentes, nao = c3.tangentes_das_curvas(justa, 0.2)
    assert nao == [] and abs(tangentes[2] - 0.3) <= TOL and abs(tangentes[3] - 1.0) <= TOL
    cena = c3.cena_rota(curta, 0.2)
    assert ("des3d.nota.nao_cabem", (("nos", "2, 3"),)) in cena.notas
    juntas = [pc for pc in cena.pecas if pc.tipo == c3.JUNTA]
    lista = rotag.itens(curta)
    assert [lista[pc.item].inicio for pc in juntas] == [2, 3]       # as esferas com o item da curva do nó
    assert all(lista[pc.item].componente == "curva" for pc in juntas)


def test_cena_rota_com_curva_que_cabe():
    """Nós (0,0,0) → (10,0,0) curva R = 3 D → (10,6,0), D = 0.2: T = 3·0.2·tan 45° = 0.6. Itens: o trecho 1–2 (0),
    a curva do nó 2 (1), o trecho 2–3 (2). O 1.º tubo vai de x = 0 a x = 9.4; o arco, centro (9.4, 0.6, 0)."""
    r_ = rota(no(0, 0, 0), no(10, 0, 0, "curva", 3.0), no(10, 6, 0))
    cena = c3.cena_rota(r_, 0.2)
    assert cena.diametro == 0.2
    tubos = [pc for pc in cena.pecas if pc.tipo == c3.TUBO]
    curvas = [pc for pc in cena.pecas if pc.tipo == c3.CURVA]
    assert [pc.item for pc in tubos] == [0, 2] and len(curvas) == 18 and {pc.item for pc in curvas} == {1}
    for x in tubos[0].malha.vertices:
        assert abs(_dist_reta(x, (0.0, 0.0, 0.0), (1.0, 0.0, 0.0)) - 0.1) <= TOL
    assert {x[0] for x in tubos[0].malha.vertices[:24]} == {0.0}
    # o anel da tangência é a mitra com a 1.ª corda do arco (2.5° de deflexão: a corda de 5° sai a meio ângulo):
    # o centro dele é o ponto de tangência (9.4, 0, 0) e ele fica no plano de normal a 1.25° de +x
    fim = tubos[0].malha.vertices[24:]
    assert all(abs(sum(x[k] for x in fim) / 24.0 - (9.4, 0.0, 0.0)[k]) <= TOL for k in range(3))
    normal = (math.cos(math.radians(1.25)), math.sin(math.radians(1.25)), 0.0)
    assert all(abs((x[0] - 9.4) * normal[0] + x[1] * normal[1]) <= TOL for x in fim)
    for x in tubos[1].malha.vertices:
        assert abs(_dist_reta(x, (10.0, 0.0, 0.0), (0.0, 1.0, 0.0)) - 0.1) <= TOL
    inicio = tubos[1].malha.vertices[:24]
    assert all(abs(sum(x[k] for x in inicio) / 24.0 - (10.0, 0.6, 0.0)[k]) <= TOL for k in range(3))
    assert all(x[1] == 6.0 for x in tubos[1].malha.vertices[24:])
    centro_linha = [p for linha in cena.linhas if linha.item == 1 for p in linha.pontos]
    assert all(abs(math.dist(p, (9.4, 0.6, 0.0)) - 0.6) <= TOL for p in centro_linha)
    assert [linha.item for linha in cena.linhas] == [0, 1, 2]
    assert cena.linhas[0].pontos[0] == (0.0, 0.0, 0.0) and cena.linhas[-1].pontos[-1] == (10.0, 6.0, 0.0)
    assert [(rot.chave, rot.campos) for rot in cena.rotulos[:3]] == [
        ("des.rota.no_entrada", (("n", 1),)), ("des.rota.no", (("n", 2),)), ("des.rota.no_saida", (("n", 3),))]
    assert [mc.item for mc in cena.marcas] == [1]
    assert ("des3d.nota.rota_curvas", (("passo", 5.0),)) in cena.notas
    assert not any(chave == "des3d.nota.nao_cabem" for chave, _ in cena.notas)


def test_cena_rota_te_solda_reducao():
    """Solda no nó 1, tê cego no nó 2 (canto), sonda no nó 3 (reto), redução no nó 4; D = 0.1, D2 = 0.05."""
    r_ = rota(no(0, 0, 0, "solda_face"), no(5, 0, 0, "te_cego"), no(5, 0, 3, "sonda"), no(5, 0, 6, "reducao"))
    cena = c3.cena_rota(r_, 0.1, 0.05)
    lista = rotag.itens(r_)
    por_tipo = {}
    for pc in cena.pecas:
        por_tipo.setdefault(pc.tipo, []).append(pc)
    assert [lista[pc.item].componente for pc in por_tipo[c3.JUNTA]] == ["te_cego"]
    assert all(abs(math.dist(x, (5.0, 0.0, 0.0)) - 0.05) <= TOL for x in por_tipo[c3.JUNTA][0].malha.vertices)
    toco = por_tipo[c3.TOCO][0].malha                    # o lado fechado: 1 D adiante na direção que chega (+x)
    assert all(abs(x[0] - 5.1) <= TOL for x in toco.vertices[24:])
    assert lista[por_tipo[c3.TAMPA][0].item].componente == "te_cego"
    colares = por_tipo[c3.COLAR]
    assert sorted({lista[pc.item].componente for pc in colares}) == ["solda_face", "sonda"] and len(colares) == 6
    colar_sonda = [pc.malha for pc in colares if lista[pc.item].componente == "sonda"][0]
    assert all(abs(_dist_reta(x, (5.0, 0.0, 0.0), (0.0, 0.0, 1.0)) - 1.25 * 0.05) <= TOL
               for x in colar_sonda.vertices)
    reducao = por_tipo[c3.REDUCAO][0].malha              # de D/2 a D2/2 em 1 D, para cima
    assert all(abs(_dist_reta(x, (5.0, 0.0, 6.0), (0.0, 0.0, 1.0)) - 0.025) <= TOL and abs(x[2] - 6.1) <= TOL
               for x in reducao.vertices[24:])
    # os itens: solda (0), trecho 1–2 (1), tê (2), trecho 2–3 (3), sonda (4), trecho 3–4 (5), redução (6)
    assert [pc.item for pc in por_tipo[c3.TUBO]] == [1, 3, 5]
    assert ("des3d.nota.marcas", ()) in cena.notas
    with pytest.raises(ValueError):
        c3.cena_rota(r_, 0.1)                            # a redução sem o D2


def test_cena_rota_sem_diametro():
    r_ = rota(no(0, 0, 0), no(10, 0, 0, "curva", 3.0), no(10, 6, 2))
    cena = c3.cena_rota(r_, None)
    assert cena.pecas == [] and [ln.pontos for ln in cena.linhas] == [((0, 0, 0), (10, 0, 0)), ((10, 0, 0), (10, 6, 2))]
    assert ("des3d.nota.sem_d", ()) in cena.notas
    assert cena.caixa() == ((0, 0, 0), (10, 6, 2))
    origem, comprimento = cena.eixos               # os eixos a 15 % da diagonal, recuados em x e em y
    assert abs(comprimento - 0.15 * math.sqrt(100 + 36 + 4)) <= TOL
    assert origem == (-comprimento, -comprimento, 0)


# ---- o riser ---------------------------------------------------------------------------------------------------
def _perfil_catenaria():
    return rg.perfil(rg.validar({"fonte": "catenaria", "pontos": [], "h": 100.0, "theta": 10.0, "passo": 5.0,
                                 "r_do_perfil": False, "camadas": []}))


def test_cena_riser_catenaria():
    perfil = _perfil_catenaria()
    cena = c3.cena_riser(perfil, 0.3)
    pontos = [(q.x, q.y, q.z) for q in perfil.pontos]
    tubos = [pc for pc in cena.pecas if pc.tipo == c3.TUBO]
    assert [pc.item for pc in tubos] == list(range(1, len(pontos)))   # o ponto de baixo de cada trecho
    for i, pc in enumerate(tubos, start=1):                          # todo vértice a r do eixo do seu trecho
        a, b = pontos[i - 1], pontos[i]
        w = tuple((b[k] - a[k]) / math.dist(a, b) for k in range(3))
        assert all(abs(_dist_reta(x, a, w) - 0.15) <= 1e-12 * 100.0 for x in pc.malha.vertices)
    assert cena.fundo is not None and cena.fundo.z == 0.0
    caixa = cena.caixa()
    assert cena.fundo.x0 < min(p[0] for p in pontos) and cena.fundo.x1 > max(p[0] for p in pontos)
    assert caixa[0][2] <= 0.0
    assert [r.chave for r in cena.rotulos[:2]] == ["des.riser.topo", "des.riser.tdp_r_min"]
    assert cena.rotulos[1].campos == (("r", perfil.menor_raio.r),)
    assert cena.marcas == [c3.Marca3D(pontos[-1], None)]
    assert ("des3d.nota.riser_fundo", ()) in cena.notas


def test_diametro_riser_a_mao():
    """D = 0.15 m e camadas de 7, 8 e 10 mm: 0.15 + 2·25/1000 = 0.2 m; sem camadas, o próprio D."""
    camadas = (rg.Camada("carcaca", 7.0), rg.Camada("barreira_pressao", 8.0), rg.Camada("capa_externa", 10.0))
    assert abs(c3.diametro_riser(0.15, camadas) - 0.2) <= 1e-15
    assert c3.diametro_riser(0.15, ()) == 0.15


def test_cena_riser_pontos_sem_diametro():
    perfil = rg.perfil(rg.validar({"fonte": "pontos", "pontos": [
        {"x": 0.0, "y": 0.0, "z": 0.0}, {"x": 1.0, "y": 0.0, "z": -10.0}, {"x": 5.0, "y": 2.0, "z": -20.0},
        {"x": 20.0, "y": 3.0, "z": -25.0}], "h": None, "theta": None, "passo": None, "r_do_perfil": True,
        "camadas": []}))
    cena = c3.cena_riser(perfil, None)
    assert cena.pecas == [] and cena.fundo is None
    assert [ln.item for ln in cena.linhas] == [1, 2, 3]
    assert ("des3d.nota.sem_d", ()) in cena.notas
    assert cena.rotulos[0].chave == "des.riser.topo"


def test_cena_riser_junta_redonda_acima_da_mitra():
    """Um ponto com 120° de deflexão: o tubo é cortado ali e a esfera de raio r leva o item do trecho que chega."""
    perfil = rg.perfil(rg.validar({"fonte": "pontos", "pontos": [
        {"x": 0.0, "y": 0.0, "z": 0.0}, {"x": 10.0, "y": 0.0, "z": 0.0},
        {"x": 5.0, "y": 0.0, "z": 5.0 * math.sqrt(3.0)}], "h": None, "theta": None, "passo": None,
        "r_do_perfil": False, "camadas": []}))
    cena = c3.cena_riser(perfil, 0.2)
    juntas = [pc for pc in cena.pecas if pc.tipo == c3.JUNTA]
    assert [pc.item for pc in juntas] == [1]
    assert all(abs(math.dist(x, (10.0, 0.0, 0.0)) - 0.1) <= TOL for x in juntas[0].malha.vertices)
    assert [pc.item for pc in cena.pecas if pc.tipo == c3.TUBO] == [1, 2]
