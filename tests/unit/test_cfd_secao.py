"""A SEÇÃO em «O» da malha (core/cfd/secao_malha.py): os anéis, a simetria, a área, a numeração e os quatro ajudantes dela, contra
as coordenadas dos pontos."""
from __future__ import annotations

import math

import numpy as np
import pytest

from core.cfd import secao_malha as sm
from core.cfd.secao_malha import Secao

RAIO = 0.05
CASOS = [Secao(8, 1, 2, 1.0e-3, 1.2), Secao(16, 5, 4, 2.0e-4, 1.3), Secao(96, 14, 8, 2.4e-4, 1.2), Secao(24, 20, 2, 1.0e-4, 1.1)]


def _plano(s: Secao) -> np.ndarray:
    """Os pontos da seção num tubo reto de raio RAIO, montados como core/cfd/malha_tubo.py os monta."""
    f = sm.forma(s)
    fundo = sm.profundidades(s.h1, s.crescimento, s.n_camadas)
    camadas = ((RAIO - fundo)[:, None, None] * f.direcoes[None]).reshape(-1, 2)
    return np.concatenate([camadas, sm.pontos_de_dentro(s, f, RAIO - s.espessura)])


def _areas(p: np.ndarray, q: np.ndarray) -> np.ndarray:
    x, y = p[q][..., 0], p[q][..., 1]
    return 0.5 * np.sum(x * np.roll(y, -1, axis=1) - np.roll(x, -1, axis=1) * y, axis=1)


@pytest.mark.parametrize("s", CASOS, ids=lambda s: f"{s.n_volta}_{s.n_camadas}_{s.n_transicao}")
def test_a_secao_enche_o_poligono_da_parede(s):
    """As células têm área positiva (a ordem anti-horária), não se sobrepõem nem deixam buraco: a soma é a do polígono de
    n_volta lados inscrito no círculo; e cada lado de dentro é de duas células, cada lado da parede, de uma."""
    p, q = _plano(s), sm.quadrilateros(s)
    assert p.shape == (s.n_pontos, 2) and q.shape == (s.n_celulas, 4) and set(q.reshape(-1)) == set(range(s.n_pontos))
    areas = _areas(p, q)
    assert areas.min() > 0.0
    poligono = s.n_volta / 2.0 * RAIO ** 2 * math.sin(2.0 * math.pi / s.n_volta)
    assert math.isclose(areas.sum(), poligono, rel_tol=1e-12)
    lados = np.sort(np.concatenate([q[:, (i, (i + 1) % 4)] for i in range(4)]), axis=1)
    unicos, conta = np.unique(lados, axis=0, return_counts=True)
    assert conta.max() == 2 and np.count_nonzero(conta == 1) == s.n_volta
    assert np.all(unicos[conta == 1] < s.n_volta)                         # os de uma célula só são os da parede


@pytest.mark.parametrize("s", CASOS, ids=lambda s: f"{s.n_volta}_{s.n_camadas}_{s.n_transicao}")
def test_as_camadas_sao_concentricas_e_ortogonais_a_parede(s):
    p = _plano(s)
    aneis = p[:(s.n_camadas + 1) * s.n_volta].reshape(s.n_camadas + 1, s.n_volta, 2)
    raios = np.linalg.norm(aneis, axis=2)
    altura = -np.diff(raios, axis=0)
    esperada = s.h1 * s.crescimento ** np.arange(s.n_camadas)
    assert np.allclose(raios[0], RAIO, rtol=1e-15) and np.allclose(altura, esperada[:, None], rtol=1e-10)
    # cada linha é um raio do círculo: o ângulo não muda da parede à borda das camadas
    angulos = np.arctan2(aneis[..., 1], aneis[..., 0])
    assert np.abs(np.angle(np.exp(1j * (angulos - angulos[0])))).max() <= 1e-14
    passo = 2.0 * math.pi / s.n_volta
    assert np.allclose(np.angle(np.exp(1j * (angulos[0] - passo * np.arange(s.n_volta)))), 0.0, atol=1e-14)


@pytest.mark.parametrize("s", CASOS, ids=lambda s: f"{s.n_volta}_{s.n_camadas}_{s.n_transicao}")
def test_a_simetria(s):
    """Em relação a e1, a e2 e às duas diagonais: o ponto refletido é outro ponto da seção, a menos do arredondamento."""
    p = _plano(s)
    for reflexo in (p * (1, -1), p * (-1, 1), p[:, ::-1], -p[:, ::-1]):
        distancia = np.linalg.norm(reflexo[:, None] - p[None], axis=2)
        assert distancia.min(axis=1).max() <= 1e-15 * RAIO * 10.0 and len(set(distancia.argmin(axis=1))) == len(p)


@pytest.mark.parametrize("quarto", range(4))
@pytest.mark.parametrize("s", CASOS[:3], ids=lambda s: f"{s.n_volta}")
def test_os_ajudantes_da_numeracao(s, quarto):
    """`lados`, `diametro` e `espelho` só mexem em números: as coordenadas dizem se estão certos."""
    p = _plano(s)
    direcao = np.array([(1, 0), (0, 1), (-1, 0), (0, -1)][quarto], dtype=float)
    ao_longo, de_lado = p @ direcao, p @ np.array([-direcao[1], direcao[0]])
    assert np.array_equal(sm.lados(s, quarto), np.sign(ao_longo))
    d = sm.diametro(s, quarto)
    assert np.all(de_lado[d] == 0.0) and np.all(np.diff(ao_longo[d]) < 0.0)          # da parede daquele lado à oposta
    assert ao_longo[d[0]] == RAIO == -ao_longo[d[-1]] and len(d) == np.count_nonzero(de_lado == 0.0)
    e = sm.espelho(s, quarto)
    assert np.allclose(p[e] @ direcao, -ao_longo, rtol=0.0, atol=1e-16)
    assert np.allclose(p[e] @ [-direcao[1], direcao[0]], de_lado, rtol=0.0, atol=1e-16)
    assert np.array_equal(e[e], np.arange(s.n_pontos))


@pytest.mark.parametrize("n_volta, h1, g, camadas", [
    (96, 2.4e-4, 1.2, None), (32, 1.0e-3, 1.2, None), (96, 5.0e-6, 1.2, None), (48, 2.0e-4, 1.1, 8), (16, 1.0e-4, 1.5, 3)])
def test_o_tamanho_nao_salta_da_parede_ao_nucleo(n_volta, h1, g, camadas):
    """Ao longo do raio do meio do lado do núcleo, o mais comprido, as alturas crescem no máximo g de uma para a outra, das
    camadas ao núcleo; e o canto do núcleo faz 120°."""
    s = sm.dimensionar(n_volta, h1, g, RAIO, RAIO / 2.0, camadas)
    assert s.espessura <= RAIO / 2.0 and (camadas is None or s.n_camadas == camadas) and s.n_transicao >= 2
    p = _plano(s)
    raio = np.linalg.norm(p[np.arange(s.n_aneis) * n_volta], axis=1)
    altura = -np.diff(raio)
    razao = altura[1:] / altura[:-1]
    print(s, razao.max(), 1.0 / razao.min())
    assert razao.max() <= g * (1.0 + 1e-9) and razao[:s.n_camadas].min() >= (1.0 - 1e-9) / (1.0 if camadas is None else g)
    canto = p[(s.n_aneis - 1) * n_volta + n_volta // 8]
    vizinhos = [p[(s.n_aneis - 1) * n_volta + n_volta // 8 + i] - canto for i in (-1, 1)]
    # a corda do primeiro passo abre meio passo do arco: 30°/n_lado de cada lado, a menos
    angulo = math.degrees(math.acos(np.dot(*vizinhos) / np.linalg.norm(vizinhos[0]) / np.linalg.norm(vizinhos[1])))
    assert math.isclose(angulo, 120.0 - 30.0 / s.n_lado, abs_tol=1e-9)
    assert math.isclose(np.linalg.norm(canto), 0.6 * (RAIO - s.espessura), rel_tol=1e-12)


def test_as_camadas_que_nao_cabem():
    assert sm.dimensionar(32, 1.0e-3, 1.2, RAIO, 0.9e-3, None) is None
    assert sm.dimensionar(32, 1.0e-3, 1.2, RAIO, 1.0e-3, None).n_camadas == 1
    assert sm.dimensionar(32, 1.0e-3, 1.0001, RAIO, 5.0e-3, 5) is None          # 5.001 mm
    assert sm.dimensionar(32, 1.0e-3, 1.0001, RAIO, 5.002e-3, 5).n_camadas == 5
