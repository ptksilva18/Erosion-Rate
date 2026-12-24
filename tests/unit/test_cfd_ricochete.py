"""O RICOCHETE (core/cfd/ricochete.py): os polinômios publicados com os números deles refeitos à mão, a distribuição do que se sorteia e a das
facetas de uma parede áspera, e o que nenhum choque pode fazer."""
from __future__ import annotations

import math

import numpy as np
import pytest

from core.cfd import ricochete
from core.cfd.ricochete import CONSTANTE, FORDER, GRANT_TABAKOFF, MODELOS

TOL = 1.0e-12
UM = (1.0, 1.0)
N = 100_000


def _quem(n: int) -> tuple[np.ndarray, np.ndarray]:
    return np.arange(1, n + 1), np.zeros(n, dtype=np.int64)


def _chegam(beta: float, n: int, u: float = 30.0) -> tuple[np.ndarray, np.ndarray]:
    """(a velocidade, a normal para fora do fluido) de `n` choques a `beta` [rad] numa parede que não está em nenhum plano dos eixos."""
    normal, ao_longo = np.array([0.6, 0.0, 0.8]), np.array([0.8, 0.0, -0.6])
    v = u * (math.sin(beta) * normal + math.cos(beta) * ao_longo)
    return np.tile(v, (n, 1)), np.tile(normal, (n, 1))


# ---- as médias e os desvios ---------------------------------------------------------------------------------------------------------------------
def test_os_polinomios_de_grant_e_tabakoff():
    """A π/6 e a π/2, somados à mão. De frente a areia volta com um quinto da velocidade, e ao longo da parede não muda nada."""
    b = math.pi / 6.0
    e_n, e_t = ricochete.medias(GRANT_TABAKOFF, np.array([b, math.pi / 2.0]), UM)
    s_n, s_t = ricochete.desvios(GRANT_TABAKOFF, np.array([b, math.pi / 2.0]))
    assert e_n[0] == pytest.approx(0.993 - 1.76 * b + 1.56 * b ** 2 - 0.49 * b ** 3, rel=TOL)
    assert e_t[0] == pytest.approx(0.988 - 1.66 * b + 2.11 * b ** 2 - 0.67 * b ** 3, rel=TOL)
    assert s_n[0] == pytest.approx(2.15 * b - 5.02 * b ** 2 + 4.05 * b ** 3 - 1.085 * b ** 4, rel=TOL)
    assert s_t[0] == pytest.approx(-0.0005 + 0.62 * b - 0.535 * b ** 2 + 0.089 * b ** 3, rel=TOL)
    assert (e_n[0], e_t[0], s_n[0], s_t[0]) == pytest.approx((0.4288, 0.6011, 0.2493, 0.1902), abs=1.0e-4)
    assert e_n[1] == pytest.approx(0.178, abs=1.0e-3) and e_t[1] == pytest.approx(0.990, abs=1.0e-3) and s_t[1] == pytest.approx(0.0, abs=1.0e-2)


def test_os_polinomios_de_forder():
    b = np.array([0.0, math.pi / 6.0])
    e_n, e_t = ricochete.medias(FORDER, b, UM)
    x = math.pi / 6.0
    assert e_n[1] == pytest.approx(0.988 - 0.78 * x + 0.19 * x ** 2 - 0.024 * x ** 3 + 0.027 * x ** 4, rel=TOL) and e_n[0] == 0.988
    assert e_t[1] == pytest.approx(1.0 - 0.78 * x + 0.84 * x ** 2 - 0.21 * x ** 3 + 0.028 * x ** 4 - 0.022 * x ** 5, rel=TOL) and e_t[0] == 1.0
    assert all(not s.any() for modelo in (FORDER, CONSTANTE) for s in ricochete.desvios(modelo, b))


def test_de_raspao_a_perda_vai_com_a_parte_contra_a_parede():
    """Abaixo de 15°, onde não há medida: a perda ao longo da parede é a de 15° vezes tan β/tan 15°, sem salto ali e zero em β = 0."""
    b = np.radians([0.0, 1.0e-3, 5.0, 15.0 - 1.0e-9, 15.0 + 1.0e-9])
    perda = 1.0 - ricochete.medias(GRANT_TABAKOFF, b, UM)[1]
    q = math.radians(15.0)
    de_15 = 1.0 - (0.988 - 1.66 * q + 2.11 * q ** 2 - 0.67 * q ** 3)
    assert perda[0] == 0.0 and perda[1:4] == pytest.approx(de_15 * np.tan(b[1:4]) / math.tan(q), rel=1.0e-9)
    assert perda[4] == pytest.approx(perda[3], rel=1.0e-6)


@pytest.mark.parametrize("graus", [20.0, 45.0, 70.0])
def test_o_que_se_sorteia_tem_a_media_e_o_desvio_do_ensaio(graus):
    """Contra os mesmos sorteados à parte, com a mesma recusa dos que não podem ser: a média e o desvio, e com quase nada recusado, os do modelo."""
    beta = np.full(N, math.radians(graus))
    saiu = ricochete.restituicoes(GRANT_TABAKOFF, beta, UM, *_quem(N))
    medias, desvios = ricochete.medias(GRANT_TABAKOFF, beta[:1], UM), ricochete.desvios(GRANT_TABAKOFF, beta[:1])
    r = np.random.default_rng(6)
    n, t = (float(m[0]) + float(s[0]) * r.normal(size=4 * N) for m, s in zip(medias, desvios))
    podem = (n >= 0.0) & (t >= 0.0) & ((n * math.sin(beta[0])) ** 2 + (t * math.cos(beta[0])) ** 2 <= 1.0)
    for x, certo in zip(saiu, (n[podem], t[podem])):
        assert abs(x.mean() - certo.mean()) < 5.0 * certo.std() * (1.25 / N) ** 0.5 and x.std() == pytest.approx(certo.std(), rel=0.02)


@pytest.mark.parametrize("modelo", MODELOS)
def test_nenhum_grao_atravessa_a_parede_nem_ganha_velocidade(modelo):
    beta = np.linspace(0.0, math.pi / 2.0, N)
    e_n, e_t = ricochete.restituicoes(modelo, beta, (0.85, 1.0), *_quem(N))
    assert e_n.min() >= 0.0 and e_t.min() >= 0.0
    assert ((e_n * np.sin(beta)) ** 2 + (e_t * np.cos(beta)) ** 2).max() <= 1.0 + 1.0e-12


# ---- a velocidade de volta ------------------------------------------------------------------------------------------------------------------------
def test_as_restituicoes_constantes():
    v, normal = _chegam(math.radians(25.0), 3)
    volta = ricochete.voltar(CONSTANTE, v, normal, (0.6, 0.9), 0.0, *_quem(3))
    certa = 30.0 * (-0.6 * math.sin(math.radians(25.0)) * normal[0] + 0.9 * math.cos(math.radians(25.0)) * np.array([0.8, 0.0, -0.6]))
    assert volta == pytest.approx(np.tile(certa, (3, 1)), rel=TOL)


def test_a_volta_usa_o_sorteio_do_choque():
    """O e_n e o e_t que ela tem são os de `restituicoes` no mesmo grão e na mesma vez."""
    beta = math.radians(40.0)
    v, normal = _chegam(beta, 200)
    grao, vez = np.arange(11, 211), np.arange(200) % 5
    volta = ricochete.voltar(GRANT_TABAKOFF, v, normal, UM, 0.0, grao, vez)
    e_n, e_t = ricochete.restituicoes(GRANT_TABAKOFF, np.full(200, beta), UM, grao, vez)
    assert -(volta * normal).sum(axis=1) == pytest.approx(30.0 * math.sin(beta) * e_n, rel=1.0e-9)
    assert volta @ np.array([0.8, 0.0, -0.6]) == pytest.approx(30.0 * math.cos(beta) * e_t, rel=1.0e-9)
    assert e_n.std() > 0.1 and len(np.unique(e_n)) == 200


# ---- a parede áspera -----------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("graus", [0.5, 3.0, 8.0, 30.0, 90.0])
def test_as_facetas_em_que_o_grao_bate(graus):
    """A inclinação p ao longo do caminho tem a densidade da normal de desvio s vezes a área que o grão vê, sen β − p·cos β; a de través, só a da
    normal. A certa sai de uma integral feita em números."""
    beta, s = math.radians(graus), math.tan(math.radians(3.7))
    v, normal = _chegam(beta, N)
    grao, vez = _quem(N)
    faceta, vista = ricochete._faceta(v, normal, s, grao, vez, 0)
    assert np.linalg.norm(faceta, axis=1) == pytest.approx(1.0, rel=TOL) and vista.mean() > 0.3
    assert ((v * faceta).sum(axis=1)[vista] > -1.0e-9).all(), "uma faceta que o grão não vê"
    f = faceta[vista] / (faceta[vista] * normal[0]).sum(axis=1, keepdims=True)
    ao_longo = np.array([0.8, 0.0, -0.6]) if graus < 90.0 else None
    x = np.linspace(-8.0 * s, 8.0 * s, 200_001)
    densidade = np.exp(-(x / s) ** 2 / 2.0) * np.maximum(math.sin(beta) - x * math.cos(beta), 0.0)
    densidade /= densidade.sum()
    media, desvio = float(densidade @ x), math.sqrt(float(densidade @ x ** 2) - float(densidade @ x) ** 2)
    if ao_longo is None:                                   # de frente não há direção ao longo da parede: as duas são normais
        assert np.linalg.norm(f - normal[0], axis=1).std() < s and f.mean(axis=0) == pytest.approx(normal[0], abs=5.0 * s / N ** 0.5)
        return
    p, q = -(f @ ao_longo), f @ np.cross(normal[0], ao_longo)
    n = len(p)
    assert abs(p.mean() - media) < 5.0 * desvio / n ** 0.5 and p.std() == pytest.approx(desvio, rel=0.02)
    assert abs(q.mean()) < 5.0 * s / n ** 0.5 and q.std() == pytest.approx(s, rel=0.02)
    # a distribuição inteira, e não só os dois primeiros momentos
    acumulada = np.cumsum(densidade)
    assert np.abs(np.arange(1, n + 1) / n - np.interp(np.sort(p), x, acumulada)).max() < 2.0 / n ** 0.5


@pytest.mark.parametrize("modelo", MODELOS)
@pytest.mark.parametrize("graus", [0.01, 2.0, 20.0, 90.0])
def test_de_uma_parede_aspera_todos_voltam_para_o_fluido(modelo, graus):
    v, normal = _chegam(math.radians(graus), 20_000)
    volta = ricochete.voltar(modelo, v, normal, (0.85, 1.0), math.radians(3.7), *_quem(20_000))
    assert (volta * normal).sum(axis=1).max() < 0.0
    assert np.linalg.norm(volta, axis=1).max() <= 30.0 * (1.0 + 1.0e-12)


def test_a_aspereza_levanta_o_grao_que_vem_de_raspao():
    """O efeito que Sommerfeld e Huber mediram: a 2.5°, a média do ângulo de saída passa do de uma parede lisa."""
    beta = math.radians(2.5)
    v, normal = _chegam(beta, 20_000)
    saidas = []
    for graus in (0.0, 1.0, 3.7):
        volta = ricochete.voltar(CONSTANTE, v, normal, UM, math.radians(graus), *_quem(20_000))
        saidas.append(float(np.degrees(np.arcsin(-(volta * normal).sum(axis=1) / np.linalg.norm(volta, axis=1))).mean()))
    assert saidas[0] == pytest.approx(2.5, rel=1.0e-9) and saidas[0] < saidas[1] < saidas[2]
