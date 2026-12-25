"""A HASTE DE UMA SONDA (core/cfd/haste.py) contra a superfície dela feita à mão: a distância e a normal de pontos em volta e dentro, contra a menor das
distâncias a uma nuvem de pontos da superfície; a área que ela tapa na seção, contra a soma de tiras finas; o lado por onde ela entra; e as medidas que
não fazem uma haste."""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pytest

from core.cfd import haste as da_haste
from core.cfd.haste import Haste
from core.dnv.avisos import ErroEntrada
from tests.malha_casos import GAS

R, Y = 0.7, 0.2
SONDA = replace(GAS, componente="sonda", alfa_sonda=45.0)


def _nuvem(alfa: float) -> tuple[np.ndarray, float]:
    """Pontos do lado e da ponta de uma haste de raio R, com o meio da ponta em Y, e o maior passo entre dois vizinhos."""
    tan = math.tan(math.radians(alfa))
    volta = np.linspace(0.0, 2.0 * math.pi, 901)
    x, z = R * np.cos(volta), R * np.sin(volta)
    alto = np.linspace(0.0, 6.0, 901)
    lado = np.stack([np.repeat(x, len(alto)), (Y - tan * x[:, None] + alto).ravel(), np.repeat(z, len(alto))], axis=1)
    fracao = np.linspace(0.0, 1.0, 201)[:, None]
    x, z = (fracao * x).ravel(), (fracao * z).ravel()
    return np.concatenate([lado, np.stack([x, Y - tan * x, z], axis=1)]), 6.0 / 900 / math.cos(math.radians(alfa))


@pytest.mark.parametrize("alfa", (10.0, 45.0, 75.0))
def test_a_distancia_e_a_normal(alfa):
    haste, (nuvem, passo) = Haste(R, Y, alfa), _nuvem(alfa)
    r = np.random.default_rng(1)
    p = r.uniform(-2.0, 2.0, (60, 3))
    p[:15, 2], p[15:30, 0], p[30] = 0.0, 0.0, (0.0, 1.0, 0.0)       # no plano de simetria, no eixo da elipse da borda e no eixo da haste
    d, normal = haste.distancia(p)
    perto = np.array([math.sqrt(float(((nuvem - q) ** 2).sum(axis=1).min())) for q in p])
    assert np.all(perto >= np.abs(d) - 1.0e-12)                      # nenhum ponto da superfície está mais perto
    assert np.all(perto - np.abs(d) < passo)
    # dentro: o raio cabe e o ponto está acima do plano da ponta
    dentro = (np.hypot(p[:, 0], p[:, 2]) < R) & (p[:, 1] > Y - math.tan(math.radians(alfa)) * p[:, 0])
    assert np.array_equal(d < 0.0, dentro) and 0 < dentro.sum() < len(p)
    assert np.linalg.norm(normal, axis=1) == pytest.approx(1.0, rel=1.0e-12)
    pe = p - d[:, None] * normal                                     # o pé da distância está na superfície
    assert np.abs(haste.distancia(pe)[0]).max() < 1.0e-9


def test_a_area_que_ela_tapa_na_secao():
    haste, raio = Haste(0.12, 0.03, 40.0), 0.5
    x = np.array([-0.119, -0.05, 0.0, 0.08, 0.13])
    esperada = []
    for um in x:
        w = math.sqrt(max(0.12 ** 2 - um ** 2, 0.0))
        z = (np.arange(200000) + 0.5) / 200000 * 2.0 * w - w
        esperada.append(float((np.sqrt(raio ** 2 - z ** 2) - (0.03 - math.tan(math.radians(40.0)) * um)).mean()) * 2.0 * w)
    assert haste.area_na_secao(x, np.full(5, raio)) == pytest.approx(esperada, rel=1.0e-8, abs=1.0e-15)
    assert haste.area_na_secao(x, np.full(5, raio))[-1] == 0.0       # além dela


def test_a_ponta():
    haste = Haste(0.01, 0.0, 30.0)
    assert haste.area_da_ponta == pytest.approx(math.pi * 0.01 ** 2 / math.cos(math.radians(30.0)), rel=1.0e-14)
    assert haste.sobe == pytest.approx(0.01 * math.tan(math.radians(30.0)), rel=1.0e-14)
    # α é o ângulo entre a face e o escoamento (+x): a normal dela faz 90° − α com o contrário dele
    assert -haste.normal[0] == pytest.approx(math.sin(math.radians(30.0)), rel=1.0e-14)


@pytest.mark.parametrize(("tangente", "giro", "direcao"), (
    ((1.0, 0.0, 0.0), 0.0, (0.0, 0.0, 1.0)), ((1.0, 0.0, 0.0), 90.0, (0.0, -1.0, 0.0)),     # quem olha para o leste tem o sul à direita
    ((0.0, 1.0, 0.0), 90.0, (1.0, 0.0, 0.0)), ((1.0, 0.0, 0.0), 180.0, (0.0, 0.0, -1.0)),
    ((0.0, 0.0, -1.0), 0.0, (1.0, 0.0, 0.0)), ((0.0, 0.0, -1.0), 90.0, (0.0, -1.0, 0.0)),
    ((math.sqrt(0.5), 0.0, math.sqrt(0.5)), 0.0, (-math.sqrt(0.5), 0.0, math.sqrt(0.5)))))
def test_o_lado_por_onde_ela_entra(tangente, giro, direcao):
    assert Haste(0.01, 0.0, 45.0, giro).direcao(tangente) == pytest.approx(direcao, abs=1.0e-15)


def test_do_caso():
    haste = da_haste.do_caso(SONDA, 0.0127, 0.4, 30.0)
    assert (haste.raio, haste.angulo_graus, haste.giro_graus) == (0.00635, 45.0, 30.0)
    assert haste.ponta == pytest.approx(0.1 * SONDA.d, rel=1.0e-13)
    assert da_haste.do_caso(SONDA, None, 0.4, 30.0) is None
    for caso, diametro, insercao, chave in ((SONDA, SONDA.d, 0.5, "haste_larga"), (replace(SONDA, alfa_sonda=90.0), 0.01, 0.5, "haste_sem_corte"),
                                            (SONDA, 0.0127, 0.06, "haste_fora"), (SONDA, 0.0127, 0.94, "haste_fora")):
        with pytest.raises(ErroEntrada) as erro:
            da_haste.do_caso(caso, diametro, insercao, 0.0)
        assert erro.value.chave == "erro.cfd." + chave
