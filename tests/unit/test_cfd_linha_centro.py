"""A LINHA DE CENTRO exata do CFD (core/cfd/linha_centro.py, biarcos.py e tracado.py), conferida à mão: os pontos de
tangência e o centro das curvas, a catenária contra as fórmulas dela, os biarcos contra o círculo e a reta de onde os pontos
saíram, a continuidade, o recorte e a inversão. Os números de referência estão escritos aqui."""
from __future__ import annotations

import math

import pytest

from core.cfd import biarcos, tracado
from core.cfd.linha_centro import Arco, ArcoCatenaria, LinhaCentro, Reta, Segmento, acumular
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from core.geometria import riser as rg
from core.geometria import rota as rotag

TOL = 1e-12
D = 0.1


def _perto(a, b, tol=TOL):
    assert math.dist(a, b) <= tol, (a, b, math.dist(a, b))


def _no(x, y, z, componente="", r=None):
    return {"x": float(x), "y": float(y), "z": float(z), "componente": componente, "r": r}


def _rota(*nos):
    return rotag.validar({"linha": "producao", "nos": list(nos)})


def _continua(linha: LinhaCentro, cantos=(), tol=1e-9):
    """Cada peça começa onde a anterior acaba e, fora dos `cantos` (os s dos tês), na mesma direção."""
    for i in range(len(linha.segmentos) - 1):
        a, b = linha.segmentos[i].peca, linha.segmentos[i + 1].peca
        _perto(a.ponto(a.comprimento), b.ponto(0.0), tol)
        if not any(abs(linha.s[i + 1] - s) < 1e-9 for s in cantos):
            _perto(a.tangente(a.comprimento), b.tangente(0.0), tol)


def _derivada(peca, s, h=1e-5):
    a, b = peca.ponto(s - h), peca.ponto(s + h)
    return tuple((b[k] - a[k]) / (2.0 * h) for k in range(3))


# ---- as peças ----------------------------------------------------------------------------------------------------
def test_o_arco_de_90_graus_contra_o_circulo():
    """Raio 2 em volta de (0, 2, 0), saindo da origem para +x: o ponto a 30° é (2·sen 30°, 2 − 2·cos 30°)."""
    arco = Arco((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), 2.0, math.pi)
    assert arco.angulo == math.pi / 2.0
    _perto(arco.centro, (0.0, 2.0, 0.0))
    _perto(arco.ponto(2.0 * math.pi / 6.0), (1.0, 2.0 - math.sqrt(3.0), 0.0))
    _perto(arco.tangente(2.0 * math.pi / 6.0), (math.sqrt(3.0) / 2.0, 0.5, 0.0))
    _perto(arco.ponto(math.pi), (2.0, 2.0, 0.0))
    _perto(arco.normal(math.pi), (-1.0, 0.0, 0.0))
    volta = arco.invertida()
    _perto(volta.ponto(0.0), (2.0, 2.0, 0.0))
    _perto(volta.tangente(0.0), (0.0, -1.0, 0.0))
    _perto(volta.ponto(math.pi), (0.0, 0.0, 0.0))
    meio = arco.parte(1.0, 2.5)
    assert meio.comprimento == 1.5
    for s in (0.0, 0.7, 1.5):
        _perto(meio.ponto(s), arco.ponto(1.0 + s))
        _perto(meio.tangente(s), arco.tangente(1.0 + s))


def test_o_arco_quase_reto_nao_perde_a_flecha():
    """R = 1e8 m e 1 m de arco: a flecha é s²/(2R) = 5e-9 m; por R·(1 − cos φ) ela sairia com um algarismo ou nenhum."""
    arco = Arco((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), 1.0e8, 1.0)
    flecha = arco.ponto(1.0)[1]
    assert math.isclose(flecha, 5.0e-9, rel_tol=1e-12)


@pytest.mark.parametrize("sobe", [True, False])
def test_a_catenaria_pelas_formulas_dela(sobe):
    """a = 30 m: x = a·asinh(σ/a), z = √(a² + σ²) − a, R = (a² + σ²)/a, a tangente (a, σ)/√(a² + σ²); σ = 40 → a raiz é 50."""
    peca = ArcoCatenaria(30.0, (100.0, 5.0, 0.0), (-1.0, 0.0, 0.0), 0.0, 90.0)
    if not sobe:
        peca = peca.invertida()
    s = 40.0 if sobe else 50.0
    _perto(peca.ponto(s), (100.0 - 30.0 * math.asinh(4.0 / 3.0), 5.0, 20.0))
    sinal = 1.0 if sobe else -1.0
    _perto(peca.tangente(s), (sinal * -0.6, 0.0, sinal * 0.8))
    _perto(peca.normal(s), (0.8, 0.0, 0.6))
    assert math.isclose(peca.raio(s), 2500.0 / 30.0, rel_tol=TOL)
    _perto(_derivada(peca, s), peca.tangente(s), 1e-9)
    parte = peca.parte(10.0, 60.0)
    _perto(parte.ponto(s - 10.0), peca.ponto(s))
    assert parte.comprimento == 50.0


def test_a_soma_compensada_do_s():
    """Dez mil parcelas de 0.1: a soma simples erra 1.6e-10; a compensada dá 1000 ao último bit. (O laço, e não `sum`: desde o
    Python 3.12 o `sum` de floats já compensa.)"""
    s = acumular([0.1] * 10000)
    simples = 0.0
    for _ in range(10000):
        simples += 0.1
    assert len(s) == 10001 and s[-1] == 1000.0
    assert 1.0e-10 < abs(simples - 1000.0) < 2.0e-10


# ---- a rota ------------------------------------------------------------------------------------------------------
def test_a_curva_da_rota_e_o_arco_tangente():
    """R = 1.5 D, D = 0.1 m, 90°: T = R·D = 0.15 m; o centro em (4.85, 0.15), o meio do arco a 45°, 0.15·π/2 de arco."""
    tr = tracado.da_rota(_rota(_no(0, 0, 0), _no(5, 0, 0, "curva", 1.5), _no(5, 3, 0)), Caso(d=D))
    _continua(tr.linha)
    assert [type(s.peca) for s in tr.linha.segmentos] == [Reta, Arco, Reta]
    arco = tr.linha.segmentos[1].peca
    _perto(arco.centro, (4.85, 0.15, 0.0))
    _perto(arco.ponto(0.0), (4.85, 0.0, 0.0))
    _perto(arco.ponto(arco.comprimento), (5.0, 0.15, 0.0))
    meio = math.sqrt(0.5)
    _perto(arco.ponto(arco.comprimento / 2.0), (4.85 + 0.15 * meio, 0.15 - 0.15 * meio, 0.0))
    assert math.isclose(tr.linha.comprimento, 4.85 + 0.15 * math.pi / 2.0 + 2.85, rel_tol=TOL)
    (curva,) = tr.componentes
    assert (curva.chave, curva.numero, curva.item) == ("curva", 2, 1)
    assert math.isclose(curva.s0, 4.85, rel_tol=TOL)
    assert math.isclose(curva.s1 - curva.s0, 0.15 * math.pi / 2.0, rel_tol=1e-12 * 100)
    assert [item for item, _a, _b in tr.trechos] == [0, 2]


def test_a_curva_de_60_graus_fora_do_plano():
    """δ = 60° no espaço: T = R·D·tan 30°, e o arco sai na direção do trecho seguinte."""
    v = (0.5, math.sqrt(3.0) / 2.0 * 0.6, math.sqrt(3.0) / 2.0 * 0.8)   # a 60° de +x
    fim = tuple(p + 4.0 * k for p, k in zip((3.0, 0.0, 0.0), v))
    tr = tracado.da_rota(_rota(_no(0, 0, 0), _no(3, 0, 0, "curva", 5.0), _no(*fim)), Caso(d=D))
    _continua(tr.linha, tol=1e-12)
    arco = tr.linha.segmentos[1].peca
    assert math.isclose(arco.angulo, math.pi / 3.0, rel_tol=TOL)
    _perto(arco.ponto(0.0), (3.0 - 0.5 * math.tan(math.pi / 6.0), 0.0, 0.0))
    _perto(arco.tangente(arco.comprimento), v)


def test_o_te_a_solda_a_sonda_e_a_reducao_no_lugar():
    """O tê é o canto no nó com D/2 de cada lado; a solda e a sonda, um ponto; o cone tem (D1 − D2)/(2·tan 30°)."""
    tr = tracado.da_rota(_rota(_no(0, 0, 0, "solda_face"), _no(2, 0, 0, "te_cego"), _no(2, 1, 0, "sonda"),
                               _no(2, 4, 0, "reducao")), Caso(d=D, d2=0.05, alfa_reducao=30.0))
    _continua(tr.linha, cantos=(2.0,))
    lugares = {c.chave: (c.s0, c.s1, c.numero, c.item) for c in tr.componentes}
    cone = 0.025 / math.tan(math.radians(30.0))
    assert lugares["solda_face"] == (0.0, 0.0, 1, 0)
    assert lugares["te_cego"] == (pytest.approx(1.95, rel=TOL), pytest.approx(2.05, rel=TOL), 2, 2)
    assert lugares["sonda"] == (3.0, 3.0, 3, 4)
    assert lugares["reducao"][0] == 6.0 and math.isclose(lugares["reducao"][1], 6.0 + cone, rel_tol=TOL)
    assert math.isclose(tr.linha.diametro(6.0 + cone / 2.0), 0.075, rel_tol=1e-11)
    _perto(tr.linha.tangente(1.99), (1.0, 0.0, 0.0))
    _perto(tr.linha.tangente(2.0), (0.0, 1.0, 0.0))


@pytest.mark.parametrize("delta", [45.0, 60.0, 90.0, 120.0])
def test_a_boca_do_te_em_qualquer_angulo(delta):
    """Os dois cantos da boca, pelo cruzamento das paredes: a do tronco, y = r, com as duas do ramal, que passam a r do eixo
    dele. O de montante fica a `antes` do cruzamento dos eixos, nos dois tubos; o de jusante, a `fundo`."""
    rad, raio = math.radians(delta), D / 2.0
    boca = tracado.boca_do_te(D, rad)
    v, n = (math.cos(rad), math.sin(rad)), (-math.sin(rad), math.cos(rad))   # o eixo do ramal e a perpendicular dele
    for x, sinal in ((-boca.antes, 1.0), (boca.fundo, -1.0)):   # o canto (x, r) está na parede do ramal: n·(x, r) = ±r
        assert math.isclose(n[0] * x + n[1] * raio, sinal * raio, rel_tol=1e-12)
    # no eixo do ramal, os dois cantos: o tubo só é inteiro depois do mais longe
    assert math.isclose(boca.depois, max(v[0] * x + v[1] * raio for x in (-boca.antes, boca.fundo)), rel_tol=1e-12)
    if delta == 90.0:
        assert (boca.antes, boca.depois, boca.fundo) == pytest.approx((raio, raio, raio), rel=TOL)
    # na rota: o componente ocupa essa boca, e o cruzamento é o nó
    fim = (2.0 + 5.0 * v[0], 5.0 * v[1], 0.0)
    (te,) = tracado.da_rota(_rota(_no(0, 0, 0), _no(2, 0, 0, "te_cego"), _no(*fim)), Caso(d=D)).componentes
    assert (te.s0, te.s_no, te.s1) == pytest.approx((2.0 - boca.antes, 2.0, 2.0 + boca.depois), rel=TOL)


def test_uma_rota_que_nao_se_constroi_e_recusada():
    """Dois nós a 0.25 m com curvas de T = 0.15 m: faltam 0.05 m; o desenho mostra um canto, o CFD recusa e diz os nós."""
    rota = _rota(_no(0, 0, 0), _no(1, 0, 0, "curva", 1.5), _no(1, 0.25, 0, "curva", 1.5), _no(2, 0.25, 0))
    with pytest.raises(ErroEntrada) as erro:
        tracado.da_rota(rota, Caso(d=D))
    assert erro.value.chave == "erro.cfd.nao_cabe"
    assert (erro.value.params["de"], erro.value.params["ate"]) == (2, 3)
    assert math.isclose(erro.value.params["falta"], 0.05, rel_tol=1e-12 * 10)
    # a curva encostada na boca de um tê: T + D/2 = 0.20 m em 0.18 m
    rota = _rota(_no(0, 0, 0), _no(1, 0, 0, "curva", 1.5), _no(1, 0.18, 0, "te_cego"), _no(2, 0.18, 0))
    with pytest.raises(ErroEntrada):
        tracado.da_rota(rota, Caso(d=D))


def test_duas_curvas_que_tomam_o_trecho_todo():
    """T + T = 0.3 m num trecho de 0.3 m: cabe justo, sem parte reta entre elas."""
    rota = _rota(_no(0, 0, 0), _no(1, 0, 0, "curva", 1.5), _no(1, 0.3, 0, "curva", 1.5), _no(2, 0.3, 0))
    tr = tracado.da_rota(rota, Caso(d=D))
    _continua(tr.linha)
    assert [s.tipo for s in tr.linha.segmentos] == ["tubo", "curva", "curva", "tubo"]
    assert [item for item, _a, _b in tr.trechos] == [0, 4]


# ---- os pontos do riser: os biarcos --------------------------------------------------------------------------------
def test_pontos_num_circulo_devolvem_o_circulo():
    """Oito pontos com espaçamento DESIGUAL num círculo de 25 m, num plano inclinado: toda peça tem o raio 25 e o centro."""
    e1, e2 = (0.6, 0.0, 0.8), (0.0, 1.0, 0.0)
    centro = (3.0, -2.0, 7.0)
    angulos = [0.0, 0.1, 0.35, 0.4, 0.9, 1.0, 1.6, 1.75]
    pontos = [tuple(centro[k] + 25.0 * (math.cos(a) * e1[k] + math.sin(a) * e2[k]) for k in range(3)) for a in angulos]
    pecas = [p for par in biarcos.pelos_pontos(pontos) for p in par]
    for peca in pecas:
        assert isinstance(peca, Arco)
        assert math.isclose(peca.raio_curva, 25.0, rel_tol=1e-10)
        _perto(peca.centro, centro, 1e-8)
    assert math.isclose(math.fsum(p.comprimento for p in pecas), 25.0 * 1.75, rel_tol=1e-12)


def test_pontos_numa_reta_devolvem_a_reta():
    pontos = [(float(x), 2.0 * x, -1.0 * x) for x in (0, 1, 3, 3.5, 10)]
    pecas = [p for par in biarcos.pelos_pontos(pontos) for p in par]
    assert all(isinstance(p, Reta) for p in pecas)
    assert math.isclose(sum(p.comprimento for p in pecas), 10.0 * math.sqrt(6.0), rel_tol=TOL)


def test_a_linha_passa_pelos_pontos_sem_quebrar():
    """Pontos de uma parábola no espaço: a linha passa por cada um, a direção não salta, e em cada ponto interno ela é a do
    círculo pelos três pontos (perpendicular à direção do centro dele)."""
    pontos = [(float(x), 0.3 * x, 0.02 * (x - 9.0) ** 2) for x in (0, 2, 3, 6, 8, 12, 13, 18)]
    pares = biarcos.pelos_pontos(pontos)
    linha = LinhaCentro([Segmento(p, "riser", 0, D, D) for par in pares for p in par])
    _continua(linha, tol=1e-11)
    for i, p in enumerate(pontos):
        s = linha.s[2 * i]
        _perto(linha.ponto(s), p, 1e-11)
        if 0 < i < len(pontos) - 1:
            a, b, c = pontos[i - 1], p, pontos[i + 1]
            ab, ac = tuple(a[k] - b[k] for k in range(3)), tuple(c[k] - b[k] for k in range(3))
            # o centro do círculo: b + (|ac|²·(ab×n) … ) resolvido pelas duas condições 2·x·ab = |ab|² e 2·x·ac = |ac|²
            aa, cc, ac_ = sum(v * v for v in ab), sum(v * v for v in ac), sum(u * v for u, v in zip(ab, ac))
            det = aa * cc - ac_ * ac_
            u, v = (aa * cc - cc * ac_) / (2 * det), (aa * cc - aa * ac_) / (2 * det)
            para_centro = tuple(u * ab[k] + v * ac[k] for k in range(3))
            t = linha.tangente(s)
            assert abs(sum(x * y for x, y in zip(t, para_centro))) <= 1e-9 * math.hypot(*para_centro)
            assert math.isclose(math.hypot(*para_centro), rg.curvatura.raio_tres_pontos(a, b, c), rel_tol=1e-9)


def test_a_volta_sobre_si_mesma_e_recusada():
    with pytest.raises(ErroEntrada) as erro:
        biarcos.tangentes([(0.0, 0.0, 0.0), (2.0, 0.0, 0.0), (1.0, 0.0, 0.0)])
    assert erro.value.chave == "erro.cfd.riser_volta" and erro.value.params["ponto"] == 2


@pytest.mark.parametrize("sentido", ["subindo", "descendo"])
def test_o_riser_na_catenaria_exata_nos_dois_sentidos(sentido):
    e = rg.validar({"fonte": "catenaria", "pontos": [], "h": 100.0, "theta": 8.0, "passo": 5.0, "r_do_perfil": False,
                    "camadas": []})
    perfil = rg.perfil(e)
    tr = tracado.do_riser(perfil, D, sentido)
    _continua(tr.linha)
    assert len(tr.s_pontos) == len(perfil.pontos)
    assert math.isclose(tr.linha.comprimento, perfil.catenaria.comprimento, rel_tol=TOL)
    for p, s in zip(perfil.pontos, tr.s_pontos):
        _perto(tr.linha.ponto(s), (p.x, p.y, p.z), 1e-10)
        assert math.isclose(tr.linha.raio(s), p.r, rel_tol=1e-10)
    primeiro = tr.linha.ponto(0.0)
    assert math.isclose(primeiro[2], 0.0 if sentido == "subindo" else 100.0, abs_tol=1e-9)
    assert (tr.linha.tangente(1.0)[2] > 0.0) == (sentido == "subindo")


@pytest.mark.parametrize("sentido", ["subindo", "descendo"])
def test_o_riser_por_pontos_nos_dois_sentidos(sentido):
    pontos = [{"x": float(x), "y": 0.0, "z": 0.02 * (x - 40.0) ** 2} for x in range(0, 60, 4)]
    e = rg.validar({"fonte": "pontos", "pontos": pontos, "h": None, "theta": None, "passo": None, "r_do_perfil": True,
                    "camadas": []})
    tr = tracado.do_riser(rg.perfil(e), D, sentido)
    _continua(tr.linha)
    for p, s in zip(pontos, tr.s_pontos):
        _perto(tr.linha.ponto(s), (p["x"], 0.0, p["z"]), 1e-10)
    assert (tr.s_pontos[0] == 0.0) == (sentido == "descendo")


# ---- a linha inteira -------------------------------------------------------------------------------------------------
def test_o_recorte_e_a_inversao():
    tr = tracado.da_rota(_rota(_no(0, 0, 0), _no(5, 0, 0, "curva", 1.5), _no(5, 3, 0)), Caso(d=D))
    linha = tr.linha
    pedaco = LinhaCentro(linha.recortar(4.0, 4.9))
    assert math.isclose(pedaco.comprimento, 0.9, rel_tol=TOL)
    for s in (0.0, 0.5, 0.86, 0.9):
        _perto(pedaco.ponto(s), linha.ponto(4.0 + s))
    assert linha.so_retas(0.0, 4.85) and not linha.so_retas(0.0, 4.86)
    assert linha.menor_raio(0.0, 4.86) == pytest.approx(0.15, rel=TOL) and linha.menor_raio(0.0, 4.85) == math.inf
    assert [linha.dentro(s) for s in (-0.1, 0.0, 1.0, 99.0)] == [0.0, 0.0, 1.0, linha.comprimento]
    volta = linha.invertida()
    for s in (0.0, 1.0, 2.9, 5.0, linha.comprimento):
        _perto(volta.ponto(s), linha.ponto(linha.comprimento - s))
    for a, b in ((-0.1, 1.0), (1.0, 1.0), (1.0, 99.0)):
        with pytest.raises(ValueError):
            linha.recortar(a, b)
