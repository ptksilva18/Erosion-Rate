"""A média no tempo e o erro dela (core/cfd/media_no_tempo.py), contra sinais de que se sabe a resposta."""
import numpy as np
import pytest

from core.cfd import media_no_tempo as mt


def _com_memoria(n: int, a: float, semente: int) -> np.ndarray:
    """x_k = a·x_{k−1} + √(1 − a²)·z: variância 1, γ_k = a^k, τ = (1 + a)/(1 − a)."""
    z = np.random.default_rng(semente).standard_normal(n)
    x = np.empty(n)
    x[0] = z[0]
    for k in range(1, n):
        x[k] = a * x[k - 1] + np.sqrt(1.0 - a * a) * z[k]
    return x


def test_a_memoria_e_a_da_teoria():
    for a in (0.0, 0.5, 0.9):
        tau = np.mean([mt.memoria(_com_memoria(20_000, a, s)) for s in range(10)])
        assert tau == pytest.approx((1.0 + a) / (1.0 - a), rel=0.06), a


def test_a_memoria_e_a_da_definicao():
    """Os pares de covariâncias somados à mão, até ao primeiro que não é positivo, cada um limitado pelo de antes."""
    limitados = 0
    for semente in range(10):
        x = _com_memoria(400, 0.9, semente)
        y = x - x.mean()
        gama = [float((y[:400 - k] * y[k:]).sum()) for k in range(400)]
        soma, antes = 0.0, np.inf
        for m in range(200):
            par = (gama[2 * m] + gama[2 * m + 1]) / gama[0]
            if par <= 0.0:
                break
            limitados += par > antes
            antes = min(antes, par)
            soma += antes
        assert mt.memoria(x) == pytest.approx(2.0 * soma - 1.0, rel=1e-10)
    assert limitados > 5


def test_o_erro_da_media_e_o_que_ela_erra():
    """Em 400 sinais, o desvio padrão das médias contra a média dos erros que a conta dá."""
    medias = [mt.calcular(_com_memoria(2000, 0.8, s)) for s in range(400)]
    de_verdade = np.std([m.media for m in medias])
    assert np.sqrt(np.mean([m.erro ** 2 for m in medias])) == pytest.approx(de_verdade, rel=0.12)


def test_o_comeco_sai_da_conta():
    n = 4000
    x = 5.0 + _com_memoria(n, 0.7, 3) + 20.0 * np.exp(-np.arange(n) / 100.0)
    m = mt.calcular(x)
    assert m.assentou and 250 <= m.corte <= 900
    assert m.media == pytest.approx(5.0, abs=4.0 * m.erro)
    assert m.erro == pytest.approx(np.sqrt((1.7 / 0.3) / (n - m.corte)), rel=0.35)


def test_um_sinal_que_ainda_anda_nao_assentou():
    n = 1000
    assert not mt.calcular(np.linspace(0.0, 1.0, n) + 0.01 * _com_memoria(n, 0.5, 1)).assentou


def test_o_corte_e_o_da_definicao():
    x = _com_memoria(300, 0.6, 9) + 3.0 * np.exp(-np.arange(300) / 20.0)
    a_mao = [((x[i:] - x[i:].mean()) ** 2).sum() / (300 - i) ** 2 for i in range(151)]
    assert mt.corte(x) == int(np.argmin(a_mao))


def test_um_sinal_parado():
    m = mt.calcular(np.full(50, 7.25))
    assert m.media == 7.25 and m.erro == 0.0 and m.corte == 0 and m.assentou


def test_um_sinal_que_desliza_um_nada_conta_inteiro():
    # o corte no fim da primeira metade mandaria continuar para sempre um escoamento que já parou
    x = 3.0 + 1.0e-5 * np.linspace(0.0, 1.0, 200)
    assert not mt.calcular(x).assentou and mt.calcular(x).corte == 100
    m = mt.calcular(x, 1.0e-3)
    assert m.assentou and m.corte == 0 and m.media == pytest.approx(x.mean(), rel=1e-15) and 0.0 < m.erro < 1.0e-3 * m.media
    # um arranque fora do tolerado sai, e só ele
    x[:7] = 3.02
    assert mt.calcular(x, 1.0e-3).corte == 7 and mt.calcular(x, 1.0e-3).assentou
    # e um valor fora dele na segunda metade não se perdoa
    x[150] = 3.02
    assert mt.calcular(x, 1.0e-3) == mt.calcular(x)


def test_o_lugar_em_que_o_sinal_parou_e_o_da_definicao():
    for semente in range(20):
        x = 5.0 + 0.1 * _com_memoria(120, 0.5, semente) * np.exp(-np.arange(120) / 25.0)
        a_mao = [i for i in range(60) if np.abs(x[i:] - x[i:].mean()).max() <= 0.012 * x[i:].mean()]
        assert mt.parado(x, 0.012) == (a_mao[0] if a_mao else 60)


def test_os_intervalos_iguais_guardam_a_integral():
    rng = np.random.default_rng(0)
    tempo = np.concatenate([[0.0], np.cumsum(rng.uniform(0.5, 1.5, 400))])
    valores = np.sin(tempo / 7.0) + 2.0
    iguais = mt.uniforme(tempo, valores, 2.5)
    n = len(iguais)
    assert n == int(tempo[-1] / 2.5)
    fim = 2.5 * n
    ate = np.append(tempo[tempo < fim], fim)
    assert iguais.sum() * 2.5 == pytest.approx(np.trapezoid(np.interp(ate, tempo, valores), ate), rel=1e-13)
    assert mt.uniforme(np.array([1.0, 2.0, 4.0]), np.array([0.0, 1.0, 3.0]), 1.0) == pytest.approx([0.5, 1.5, 2.5], rel=1e-14)
