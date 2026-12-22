"""AS ESTAÇÕES da malha ao longo do tubo (core/cfd/estacoes.py): a razão entre vizinhas, as obrigatórias no lugar, o número delas
contra a integral numérica de ds/h(s)."""
from __future__ import annotations

import itertools
import math

import numpy as np
import pytest

from core.cfd import estacoes
from core.cfd.estacoes import Faixa

G = 1.2
FAIXAS = [Faixa(0.0, 10.0, 0.02), Faixa(4.0, 4.5, 0.0033), Faixa(7.0, 7.4, 0.0066)]


def _h(faixas, g, s):
    """h(s) = min de h_faixa + ln(g)·distância, em cada s de um array."""
    return np.min([f.tamanho + math.log(g) * np.maximum(np.maximum(f.a - s, s - f.b), 0.0) for f in faixas], axis=0)


def _celulas(faixas, g, s):
    """∫ ds/h entre cada par de estações seguidas, pelo ponto médio, com 2000 passos em cada uma."""
    a, b = np.array(s[:-1])[:, None], np.array(s[1:])[:, None]
    u = (np.arange(2000) + 0.5) / 2000.0
    return np.mean(1.0 / _h(faixas, g, a + (b - a) * u), axis=1) * (b - a)[:, 0]


@pytest.mark.parametrize("obrigatorias", [(0.0, 10.0), (0.0, 4.0, 4.5, 10.0), (0.0, 3.999, 4.0, 4.5, 7.0, 7.4, 10.0)])
def test_as_estacoes_contam_a_integral(obrigatorias):
    s = estacoes.distribuir(FAIXAS, G, obrigatorias)
    assert set(obrigatorias) <= set(s) and s == sorted(set(s)) and len(s) - 1 == estacoes.contar(FAIXAS, G, obrigatorias)
    # entre duas obrigatórias, cada célula conta o mesmo ΔI, no máximo 1; com uma célula a menos ele passaria de 1
    conta = _celulas(FAIXAS, G, s)
    for a, b in zip(obrigatorias, obrigatorias[1:]):
        parte = conta[s.index(a):s.index(b)]
        n = len(parte)
        assert np.allclose(parte, parte[0], rtol=1e-6) and parte[0] <= 1.0 + 1e-6
        assert n == 1 or parte.sum() / (n - 1) > 1.0


@pytest.mark.parametrize("g", [1.05, 1.2, 1.5])
def test_a_razao_entre_vizinhas_nao_passa_de_g(g):
    """Num trecho sem estação obrigatória no meio, a razão entre vizinhas é no máximo g; e chega perto dele onde o tamanho cresce."""
    passos = np.diff(estacoes.distribuir(FAIXAS, g, (0.0, 10.0)))
    razao = np.maximum(passos[1:] / passos[:-1], passos[:-1] / passos[1:])
    assert razao.max() <= g * (1.0 + 1e-9)
    if g < 1.5:
        assert razao.max() > 1.0 + 0.95 * (g - 1.0)
    # no alvo, o tamanho dele; longe, o do tubo
    s = estacoes.distribuir(FAIXAS, g, (0.0, 10.0))
    no_alvo = [b - a for a, b in itertools.pairwise(s) if a >= 4.0 and b <= 4.5]
    assert no_alvo and 0.99 * 0.0033 < min(no_alvo) <= max(no_alvo) <= 0.0033 * (1.0 + 1e-9)
    assert 0.99 * 0.02 < passos[0] <= 0.02 * (1.0 + 1e-9)


def test_um_tamanho_so_da_celulas_iguais():
    s = estacoes.distribuir([Faixa(0.0, 1.0, 0.1)], G, (0.0, 1.0))
    assert len(s) == 11 and np.allclose(np.diff(s), 0.1, rtol=1e-12)      # o inteiro exato não pede uma célula a mais
    assert len(estacoes.distribuir([Faixa(0.0, 1.0, 0.0999)], G, (0.0, 1.0))) == 12
    assert estacoes.distribuir([Faixa(0.0, 1.0, 5.0)], G, (0.0, 1.0)) == [0.0, 1.0]


def test_a_ultima_celula_junto_de_uma_parede():
    """Do fundo para dentro as células crescem g vezes cada uma: a encostada na parede não passa de h1."""
    h1 = 1.0e-4
    faixas = [Faixa(0.0, 1.0, 0.02), Faixa(1.0, 1.0, estacoes.tamanho_junto_da_parede(h1, G))]
    passos = np.diff(estacoes.distribuir(faixas, G, (0.0, 1.0)))
    assert 0.9 * h1 < passos[-1] <= h1 * (1.0 + 1e-9)
    assert np.all(passos[:-1] / passos[1:] <= G * (1.0 + 1e-9)) and passos[0] <= 0.02 * (1.0 + 1e-9)
    # a distância em que o tamanho vai de um ao outro: h cresce ln(g) por metro
    assert math.isclose(estacoes.alcance(0.01, 0.02, G), 0.01 / math.log(1.2), rel_tol=1e-12)
    assert estacoes.alcance(0.02, 0.01, G) == 0.0
    assert math.isclose(estacoes.tamanho(faixas, G, 0.8), 0.02, rel_tol=1e-12)
    assert math.isclose(estacoes.tamanho(faixas, G, 0.95), h1 * math.log(1.2) / 0.2 + 0.05 * math.log(1.2), rel_tol=1e-12)
