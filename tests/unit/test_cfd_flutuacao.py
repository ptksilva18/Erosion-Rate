"""A PARTE SORTEADA DA VELOCIDADE DO FLUIDO (core/cfd/flutuacao.py): o passo exato da equação de Langevin e as duas memórias do fluido."""
from __future__ import annotations

import math
from decimal import Decimal, localcontext

import numpy as np
import pytest

from core.cfd import flutuacao


@pytest.mark.parametrize("razao", ["1e-9", "3e-6", "9.99e-4", "1.001e-3", "0.02", "0.7", "12", "1e5"])
def test_o_passo_tem_a_media_e_as_covariancias_da_solucao_exata(razao):
    """As de Gillespie (1996), em 60 algarismos. O passo é uma reta em s, no valor a que ele tende e nas duas normais: cada coeficiente sai com
    os outros a zero."""
    with localcontext() as contexto:
        contexto.prec = 60
        r = Decimal(razao)
        e = (-r).exp()
        lembra, da_media = float(e), float((1 - e) / r)
        do_fim, juntas, no_passo = float(1 - e * e), float((1 - e) ** 2 / r), float((2 * r - 3 + 4 * e - e * e) / r ** 2)
    um, zero, r = np.ones(1), np.zeros(1), np.array([float(razao)])
    fim, media = flutuacao.passo(um, zero, r, np.zeros((2, 1)))
    assert (fim[0], media[0]) == pytest.approx((lembra, da_media), rel=1.0e-9)
    fim, media = flutuacao.passo(zero, um, r, np.zeros((2, 1)))
    assert (fim[0], media[0]) == pytest.approx((-math.expm1(-float(razao)), 1.0 - da_media), rel=1.0e-6)
    (f1, m1), (f2, m2) = (flutuacao.passo(zero, zero, r, np.array(z)) for z in ([[1.0], [0.0]], [[0.0], [1.0]]))
    assert f1[0] ** 2 + f2[0] ** 2 == pytest.approx(do_fim, rel=1.0e-9)
    assert f1[0] * m1[0] + f2[0] * m2[0] == pytest.approx(juntas, rel=1.0e-9)
    assert m1[0] ** 2 + m2[0] ** 2 == pytest.approx(no_passo, rel=1.0e-9)


def test_dois_passos_seguidos_sao_um_do_dobro():
    """A variância da média em 2Δt sai dos dois passos de Δt e do que o segundo se lembra do primeiro."""
    r = np.array([0.8])

    def partes(razao):
        return [np.array(flutuacao.passo(np.zeros(1), np.zeros(1), razao, np.array(z)))[:, 0] for z in ([[1.0], [0.0]], [[0.0], [1.0]])]

    lembra = np.array(flutuacao.passo(np.ones(1), np.zeros(1), r, np.zeros((2, 1))))[:, 0]
    um = partes(r)
    dos_dois = [np.array([lembra[0] * p[0], (p[1] + lembra[1] * p[0]) / 2.0]) for p in um] + [np.array([p[0], p[1] / 2.0]) for p in um]
    assert sum(np.outer(p, p) for p in dos_dois) == pytest.approx(sum(np.outer(p, p) for p in partes(2.0 * r)), rel=1.0e-12)


def test_sem_tempo_nenhum_o_fluido_nao_se_lembra_de_nada():
    """Na parede T é zero: s sai todo do sorteio, e a média do passo é nula."""
    fim, media = flutuacao.passo(np.full(2, 3.0), np.zeros(2), np.array([np.inf, 0.0]), np.array([[0.5, 0.5], [0.7, 0.7]]))
    assert fim == pytest.approx([0.5, 3.0], abs=1.0e-9) and media == pytest.approx([0.0, 3.0], abs=1.0e-5)


def test_as_duas_memorias():
    """Quem vai com o fluido tem a dele; quem o atravessa depressa fica num redemoinho o tempo de andar o comprimento dele, e metade disso de lado."""
    sigma, t_l = np.array([0.5, 0.5, 0.5, 0.0]), np.full(4, 0.02)
    ao_longo, de_lado = flutuacao.tempos(sigma, t_l, np.array([0.0, 0.5, 5000.0, 1.0]))
    assert ao_longo[:2] == pytest.approx([0.02, 0.02 / math.sqrt(2.0)]) and de_lado[:2] == pytest.approx([0.02, 0.02 / math.sqrt(5.0)])
    assert ao_longo[2] == pytest.approx(0.5 * 0.02 / 5000.0, rel=1.0e-6) and de_lado[2] == pytest.approx(ao_longo[2] / 2.0, rel=1.0e-6)
    assert ao_longo[3] == de_lado[3] == 0.0
    assert flutuacao.DO_TEMPO == pytest.approx(0.5 * math.sqrt(1.5 * 0.09), rel=1.0e-15)


def test_a_areia_pesada_junta_se_onde_o_fluido_muda_mais_depressa():
    """Entre duas paredes, com σ igual e T a crescer de uma à outra, os grãos que voltam das duas sem perda ficam com a concentração de 1 + τ/T:
    a conta à mão, pela média de s em cada lugar, sem o que o caminho de parada curto deixa de fora."""
    tau, n, faixas = 0.05, 4000, 5
    r = np.random.default_rng(1)
    y, s, v = r.uniform(0.1, 1.0, n), r.standard_normal(n), np.zeros(n)
    dt, vistos = 0.013, np.zeros(faixas)
    for vez in range(900):
        t = 0.1 + 0.2 * (y - 0.1)
        s, media = flutuacao.passo(s, np.zeros(n), dt / t, r.standard_normal((2, n)))
        nova = media + (v - media) * math.exp(-dt / tau)
        y, v = y + (v + nova) * dt / 2.0, nova
        for parede, sai in ((0.1, y < 0.1), (1.0, y > 1.0)):
            y[sai], v[sai], s[sai] = 2.0 * parede - y[sai], -v[sai], -s[sai]
        if vez >= 200:
            vistos += np.histogram(y, faixas, (0.1, 1.0))[0]
    meio = np.linspace(0.19, 0.91, faixas)
    certo = 1.0 + tau / (0.1 + 0.2 * (meio - 0.1))
    print(vistos / vistos.mean(), certo / certo.mean())
    assert vistos / vistos.mean() == pytest.approx(certo / certo.mean(), abs=0.025) and certo[0] / certo[-1] > 1.15
