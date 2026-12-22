"""O PERFIL DA PAREDE dos tubos da malha (core/cfd/parede.py) e o CORDÃO da solda (core/cfd/cordao.py): a forma do arco, e a borda
das camadas à distância dela de toda a parede, medida por busca nos pontos dela."""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pytest

from core.cfd import cordao as cd
from core.cfd.cordao import Cordao
from core.cfd.parede import Pedaco, juntar
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso

R = 0.05


# ---- o cordão ---------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("h, alfa", [(0.002, 60.0), (0.003, 5.0), (0.02, 90.0), (0.0005, 30.0)])
def test_o_cordao_e_um_arco_de_circulo(h, alfa):
    """Os três pontos (os dois pés e o meio) dão o círculo: raio = (b²/4 + h²)/(2·h); e a parede dele sobe do pé com α."""
    c = Cordao(h, alfa)
    a = math.radians(alfa)
    assert math.isclose(c.largura, 2.0 * h / math.tan(a / 2.0), rel_tol=1e-12)
    raio = (c.largura ** 2 / 4.0 + h * h) / (2.0 * h)
    assert math.isclose(c.raio, raio, rel_tol=1e-12) and math.isclose(c.comprimento, 2.0 * raio * a, rel_tol=1e-12)
    pontos = c.perfil(0.01)
    x, y = np.array(pontos).T
    assert x[0] == -x[-1] and math.isclose(x[-1], c.largura / 2.0, rel_tol=1e-12) and y[0] == y[-1] == 0.0
    assert math.isclose(y.max(), h, rel_tol=1e-12) and np.allclose(np.hypot(x, y + raio - h), raio, rtol=1e-9)
    assert math.isclose(math.degrees(math.atan2(y[1] - y[0], x[1] - x[0])), alfa, abs_tol=0.011)
    assert len(c.perfil(200.0)) == 3                       # sempre com o meio


def test_o_cordao_da_analise_de_erosao():
    """A altura e o ângulo são os dela, ou os dados; o ângulo que ela não tem é 60°, o padrão da análise."""
    caso = Caso(componente="solda_jusante", d=0.1, h_solda=0.003, alfa_solda=None)
    assert cd.do_caso(caso, None, None) == Cordao(0.003, 60.0)
    assert cd.do_caso(replace(caso, alfa_solda=35.0), None, None) == Cordao(0.003, 35.0)
    assert cd.do_caso(replace(caso, alfa_solda=35.0), 0.001, 80.0) == Cordao(0.001, 80.0)
    assert cd.do_caso(caso, 0.0, None) is None and cd.do_caso(replace(caso, h_solda=0.0), None, 45.0) is None
    with pytest.raises(ErroEntrada) as erro:               # os dois lados do cordão fechariam o tubo
        cd.do_caso(caso, 0.05, None)
    assert erro.value.chave == "erro.cfd.cordao_alto" and erro.value.params["h"] == 50.0


# ---- a parede ------------------------------------------------------------------------------------------------------------
def _com_cordao(c: Cordao, folga: float = 0.05):
    b = c.largura
    return juntar([Pedaco(0.0, folga, R, R), Pedaco(folga, folga + b, R, R, c), Pedaco(folga + b, 2.0 * folga + b, R, R)])


def _cone(alfa: float, raio1: float = 0.03):
    comprimento = (R - raio1) / math.tan(math.radians(alfa))
    return juntar([Pedaco(0.0, 0.05, R, R), Pedaco(0.05, 0.05 + comprimento, R, raio1),
                   Pedaco(0.05 + comprimento, 0.1 + comprimento, raio1, raio1)])


PAREDES = {"cone_30": _cone(30.0), "cone_10": _cone(10.0), "cone_60": _cone(60.0), "abre": juntar(
    [Pedaco(0.0, 0.05, 0.03, 0.03), Pedaco(0.05, 0.09, 0.03, R), Pedaco(0.09, 0.14, R, R)]),
    "cordao_60": _com_cordao(Cordao(0.003, 60.0)), "cordao_90": _com_cordao(Cordao(0.003, 90.0)),
    "cordao_20": _com_cordao(Cordao(0.002, 20.0)),
    "dois_cordoes": juntar([Pedaco(0.0, 0.05, R, R),
                            Pedaco(0.05, 0.05 + Cordao(0.002, 60.0).largura, R, R, Cordao(0.002, 60.0)),
                            Pedaco(0.05 + Cordao(0.002, 60.0).largura, 0.05 + 2.0 * Cordao(0.002, 60.0).largura, R, R,
                                   Cordao(0.002, 60.0)),
                            Pedaco(0.05 + 2.0 * Cordao(0.002, 60.0).largura, 0.12, R, R)])}


def _estacoes(parede, n):
    fim = parede.pedacos[-1].s1
    return np.array(sorted({0.0, *(x for p in parede.pedacos for x in p.dividir(n)), fim}))


@pytest.mark.parametrize("nome", PAREDES)
def test_a_borda_das_camadas_fica_a_mesma_distancia_da_parede(nome):
    """Cada ponto da borda está a e do ponto MAIS PERTO da parede. Só numa quina saliente, em que a parede foge do escoamento (o
    fim de um cone que fecha), ele passa disso: a linha vai ao cruzamento das duas paralelas, a no máximo e/cos(γ/2) do canto. A
    busca é no perfil com 100 mil pontos em cada pedaço."""
    parede = PAREDES[nome]
    s = _estacoes(parede, 60)
    e = parede.espessura_maxima(0.4 * parede.menor_raio, 0.0, float(s[-1]))
    z, r = parede.borda(s, e)
    fino = _estacoes(parede, 100_000)
    raio = parede.raio(fino)
    x = s + z
    dentro = (x >= 2.0 * e) & (x <= s[-1] - 2.0 * e)
    distancia = np.array([math.sqrt(np.min((fino - a) ** 2 + (raio - b) ** 2)) for a, b in zip(x[dentro], r[dentro])])
    saliente, folga = np.zeros(len(s), dtype=bool), 1.0
    for p, q in zip(parede.pedacos, parede.pedacos[1:]):
        giro = q.nas_pontas[0] - p.nas_pontas[1]
        if giro < 0.0:
            saliente |= np.abs(s - p.s1) <= 4.0 * e * math.tan(-giro / 2.0)
            folga = max(folga, 1.0 / math.cos(giro / 2.0))
    saliente = saliente[dentro]
    print(nome, e, np.abs(distancia[~saliente] / e - 1.0).max(), folga)
    assert e > 0.0 and np.allclose(distancia[~saliente], e, rtol=1e-6)
    assert np.all(distancia >= e * (1.0 - 1e-6)) and np.all(distancia <= e * folga * (1.0 + 1e-6))
    assert (folga > 1.0) == (nome in ("cone_10", "cone_30", "cone_60", "abre"))
    assert np.all(np.diff(x) > 0.0)                           # as linhas não se cruzam
    # longe das quinas (mais que o alcance do desvio), a linha é a normal da parede
    p0 = parede.pedacos[0]
    longe = s < p0.s1 - 3.0 * abs(parede._desvios(e)[0][1])
    assert np.all(z[longe] == 0.0) and np.allclose(r[longe], p0.raio0 - e, rtol=1e-15) and longe.any()


@pytest.mark.parametrize("nome", ["cordao_60", "cordao_20", "dois_cordoes"])
def test_o_raio_no_cordao(nome):
    """O raio da parede é o do tubo menos a altura do arco; no meio, menos h. As divisões partem o arco em partes iguais."""
    parede = PAREDES[nome]
    p = next(x for x in parede.pedacos if x.cordao is not None)
    c = p.cordao
    perfil = np.array(c.perfil(1.0))
    assert np.allclose(parede.raio((p.s0 + p.s1) / 2.0 + perfil[1:-1, 0]), R - perfil[1:-1, 1], rtol=1e-12)
    s = np.array(p.dividir(12))
    assert s[0] == p.s0 and s[-1] == p.s1 and len(s) == 13
    cordas = np.hypot(np.diff(s), np.diff(parede.raio(s)))
    assert np.allclose(cordas, 2.0 * c.raio * math.sin(c.angulo / 12.0), rtol=1e-9)
    assert math.isclose(parede.menor_raio, R - c.altura, rel_tol=1e-15) and not parede.reta
    assert parede.quinas == tuple(x.s1 for x in parede.pedacos[:-1])


def test_as_retas_seguidas_viram_uma_so():
    parede = juntar([Pedaco(0.0, 1.0, R, R), Pedaco(1.0, 2.0, R, R)])
    assert parede.reta and parede.pedacos == (Pedaco(0.0, 2.0, R, R),) and parede.quinas == ()
    assert parede.espessura_maxima(0.02, 0.0, 2.0) == 0.02
    assert len(PAREDES["cone_30"].pedacos) == 3 and not PAREDES["cone_30"].reta


def test_a_espessura_que_cabe_num_cone_curto():
    """Num cone de 1 mm de comprimento, os desvios das duas quinas, e·tan(γ/2) cada um, com três vezes eles para se desfazerem,
    cabem na parede dele: 6·e·tan(γ/2) = o comprimento dela."""
    alfa = 30.0
    parede = juntar([Pedaco(0.0, 0.05, R, R), Pedaco(0.05, 0.051, R, R - 0.001 * math.tan(math.radians(alfa))),
                     Pedaco(0.051, 0.1, R - 0.001 * math.tan(math.radians(alfa)), R - 0.001 * math.tan(math.radians(alfa)))])
    e = parede.espessura_maxima(0.025, 0.0, 0.1)
    esperada = 0.001 / math.cos(math.radians(alfa)) / (6.0 * math.tan(math.radians(alfa / 2.0)))
    assert math.isclose(e, esperada, rel_tol=1e-9)
    # as zonas inclinadas de um tê tiram espaço dos trechos das pontas: aqui sobra 0.1 mm antes do cone
    e = parede.espessura_maxima(0.025, 0.0499, 0.1)
    assert math.isclose(e, 0.0001 / (3.0 * math.tan(math.radians(alfa / 2.0))), rel_tol=1e-6)
