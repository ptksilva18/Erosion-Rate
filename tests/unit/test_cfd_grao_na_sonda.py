"""O GRÃO EM VOLTA DE UMA SONDA (core/cfd/sonda/meio_sonda.py, paredes.py) contra a haste exata: sem fluido, onde uma esfera encosta nela em linha reta e
para onde ricocheteia; o campo do fluido que muda por igual no espaço, que a conta tem de dar ao arredondamento; e a erosão média na face da ponta
(core/cfd/erosao_na_ponta.py), refeita à mão e sem fluido, em que os grãos que batem são os que a projeção dela vê."""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pytest

from core.cfd import erosao_na_ponta, meio_do_grao, ordem_celulas, resultado_areia, superficie
from core.cfd.impactos import Impactos
from core.cfd.trajetoria import Caminhada
from tests.graos_util import FISICA, NU, graos, ver
from tests.malha_casos import GAS, HASTE, sonda

R, D = HASTE / 2.0, GAS.d
RAIO = 1.4e-4                                      # o do grão
U = np.array([30.0, 0.0, 0.0])
NO_VACUO = replace(FISICA, rho=1.0e-9, mu=1.0e-14, constantes=(0.6, 0.8), idade_maxima=1.0)


@pytest.fixture(scope="module", params=({}, {"alfa": 20.0, "giro_haste": 90.0, "insercao_d": 0.4}), ids=("no_eixo", "rasa_de_lado"))
def res(request):
    return sonda(**request.param)


def _meio(malha, velocidade: np.ndarray, raio: float = RAIO):
    parede = superficie.da_malha(malha)
    return meio_do_grao.montar(malha, ordem_celulas.lugares(malha), parede, velocidade, {}, np.zeros(len(parede)), NU, raio, raio), parede


def _partem(malha, n: int, velocidade: np.ndarray):
    """Grãos na primeira camada do tubo, por igual na seção em frente à haste."""
    tubo, m, r = malha.tubos[0], malha.secao.n_celulas, np.random.default_rng(3)
    centro, _t, e1, e2 = tubo.varredura.triedros(tubo.estacoes[:2].mean(keepdims=True))[0]
    lado = r.uniform(-0.8, 0.8, (n, 2)) / math.sqrt(2.0) * tubo.raios[0]
    return graos(np.full(n, m - 1), centro + lado[:, :1] * e1 + lado[:, 1:] * e2, velocidade, 2.0 * RAIO)


def _primeiro_encosto(haste, p: np.ndarray, v: np.ndarray, raio: float = RAIO) -> tuple[np.ndarray, np.ndarray]:
    """(quanto a esfera anda até encostar na haste, inf quando não encosta; a normal dela ali), no referencial da haste: a distância é o
    maior passo que não a atravessa."""
    direcao, andou, normal = v / np.linalg.norm(v), np.zeros(len(p)), np.zeros_like(p)
    for _ in range(4000):
        falta, normal = haste.distancia(p + andou[:, None] * direcao)
        falta = falta - raio
        andou = np.where(andou > 4.0 * D, np.inf, andou + np.where(falta > 1.0e-13, falta, 0.0))
        andou = np.where(np.isinf(andou), 1.0e9, andou)
        if np.all((falta <= 1.0e-13) | (andou >= 1.0e9)):
            break
    return np.where(andou >= 1.0e8, np.inf, andou), normal


def _borda(haste) -> np.ndarray:
    """Pontos na da ponta, um a cada 0.01 do raio."""
    giro = np.linspace(0.0, 2.0 * math.pi, 630)
    x, z = R * np.cos(giro), R * np.sin(giro)
    return np.stack([x, haste.ponta - haste.inclinacao * x, z], axis=1)


def test_sem_fluido_a_esfera_encosta_na_haste_exata(res):
    malha, n = res.malha, 4000
    tubo = malha.tubo_da_sonda
    haste = tubo.desenho.haste
    meio, parede = _meio(malha, np.zeros((malha.n_celulas, 3)))
    partem = _partem(malha, n, U)
    conta = Caminhada(meio, NO_VACUO)
    conta.andar(partem, lambda _a, _b: None)
    i = conta.resultado()
    andou, normal = _primeiro_encosto(haste, tubo.no_referencial(partem.posicao), tubo.referencial[1] @ U)
    batem = np.flatnonzero(np.isfinite(andou))
    primeiro = np.unique(i.particula, return_index=True)
    do_grao = dict(zip((primeiro[0] - 1).tolist(), primeiro[1].tolist()))
    assert 300 < len(batem) < n
    na_haste = {k for k, j in do_grao.items() if parede.na_sonda[i.face[j]]}
    # os que encostam, e nenhum outro: só passa um que raspasse a borda da ponta a menos de 0.3 % do raio da haste
    assert na_haste <= set(batem.tolist())
    for k in set(batem.tolist()) - na_haste:
        mais_fina = _primeiro_encosto(haste, tubo.no_referencial(partem.posicao[k:k + 1]), tubo.referencial[1] @ U, RAIO - 3.0e-3 * R)[0]
        assert np.isinf(mais_fina[0]), k
    batem = np.array(sorted(na_haste))
    j = np.array([do_grao[k] for k in batem])
    centro = tubo.no_referencial(partem.posicao[batem]) + andou[batem, None] * np.array([1.0, 0.0, 0.0])
    esperado = centro - RAIO * normal[batem]                                                         # o ponto em que a esfera toca
    longe = np.abs(tubo.no_referencial(i.posicao[j]) - esperado).max(axis=1)
    # na borda, uma quina viva, a distância muda mais depressa que a malha a segue
    na_borda = np.abs((esperado[:, None] - _borda(haste))).max(axis=2).min(axis=1) < 0.05 * R
    assert longe[~na_borda].max() < 1.0e-3 * R and longe.max() < 0.06 * R and np.percentile(longe, 95) < 3.0e-4 * R
    fora = np.abs(haste.distancia(tubo.no_referencial(i.posicao[j]))[0])                             # na superfície exata
    assert fora[~na_borda].max() < 5.0e-4 * R and fora.max() < 6.0e-3 * R
    assert i.velocidade[j] == pytest.approx(30.0, rel=1.0e-6)
    angulo = np.degrees(np.arcsin(-normal[batem, 0]))
    erro = np.abs(np.degrees(i.angulo[j]) - angulo)
    assert np.percentile(erro[~na_borda], 95) < 0.5 and erro[~na_borda].max() < 3.0


@pytest.mark.parametrize("vezes", (0.0, 1.0))
def test_um_campo_igual_e_um_que_muda_por_igual(res, vezes):
    """u = b + G·x: longe das paredes, um igual em toda parte sai ele mesmo, e um que muda, com um erro que é uma parte do que muda numa célula."""
    malha = res.malha
    g, b = vezes * np.array([[3.0, -40.0, 7.0], [11.0, 5.0, -20.0], [-6.0, 13.0, -8.0]]), np.array([30.0, 1.0, -2.0])
    meio, parede = _meio(malha, b + malha.poliedros.centros @ g.T)
    # as células que entram na malha com a haste, e que não têm um canto em comum com as da parede
    na_parede = np.zeros(malha.n_pontos, dtype=bool)
    na_parede[malha.celulas[np.flatnonzero((malha.borda < 0).any(axis=1))]] = True
    for _ in range(1):
        na_parede[malha.celulas[na_parede[malha.celulas].any(axis=1)]] = True
    novas = np.flatnonzero(~na_parede[malha.celulas].any(axis=1))
    novas = novas[novas >= malha.n_dos_tubos]
    assert len(novas) > 100 and len(parede) > 0
    r = np.random.default_rng(5)
    quais = r.choice(novas, 400)
    peso = r.dirichlet(np.ones(8), 400)
    cantos = malha.pontos()[malha.celulas[quais]]
    ponto = np.einsum("ni,nij->nj", peso, cantos)
    visto = ver(meio, quais, ponto)
    u = b + ponto @ g.T
    assert (np.abs(visto.velocidade - u).max(axis=1) <= 0.25 * np.ptp(cantos @ g.T, axis=1).max(axis=1) + 1.0e-12).all()
    # o gradiente é o do solver, sem correção nas células tortas: a metade delas passa bem perto
    assert np.median(np.abs(visto.aceleracao - u @ g.T).max(axis=1)) <= 0.1 * np.abs(u @ g.T).max() + 1.0e-8


# ---- a média na face da ponta ------------------------------------------------------------------------------------------------------------------
def test_a_media_na_ponta_a_mao():
    malha = sonda().malha
    parede = superficie.da_malha(malha)
    ponta, fora = np.flatnonzero(parede.ponta.faces)[:3], int(np.flatnonzero(~parede.ponta.faces)[0])
    i = Impactos(np.array([1, 1, 2, 5]), np.array([ponta[0], ponta[1], fora, ponta[2]]), parede.centros[[ponta[0], ponta[1], fora, ponta[2]]],
                 np.array([20.0, 10.0, 30.0, 40.0]), np.radians([45.0, 30.0, 10.0, 60.0]))
    w = np.array([2.0e-12, 1.0e-12, 9.0e-12, 5.0e-12])
    n = erosao_na_ponta.medir(parede, i, w, 1000)
    area = math.pi * R ** 2 / math.cos(math.radians(45.0))
    assert n.e_lm == pytest.approx(8.0e-12 / area, rel=1.0e-13) and n.choques == 3
    # a parte da seção que a projeção da face cobre: π·r²·tan α/(π·R²); dois grãos bateram nela
    assert n.captura == pytest.approx(2 / (1000 * R ** 2 * math.tan(math.radians(45.0)) / (D / 2.0) ** 2), rel=1.0e-13)
    assert n.angulo == pytest.approx((45.0 * 2 + 30.0 + 60.0 * 5) / 8.0, rel=1.0e-13)
    assert n.velocidade == pytest.approx((20.0 * 2 + 10.0 + 40.0 * 5) / 8.0, rel=1.0e-13)
    # por grão, 3 e 5 em mil lançados: a variância de uma soma de N independentes
    esperado = math.sqrt((3.0 ** 2 + 5.0 ** 2) - 8.0 ** 2 / 1000) / 8.0
    assert n.erro == pytest.approx(esperado, rel=1.0e-3)
    assert erosao_na_ponta.de_dict(n.para_dict()) == n
    nada = erosao_na_ponta.medir(parede, i, 0.0 * w, 1000)
    assert (nada.e_lm, nada.erro, nada.choques) == (0.0, 0.0, 3)


def test_sem_uma_sonda_nao_ha_ponta():
    from tests.malha_casos import caso
    assert superficie.da_malha(caso("curva").malha).ponta is None
    assert resultado_areia.NumerosDaErosao.__dataclass_fields__["ponta"].default is None
