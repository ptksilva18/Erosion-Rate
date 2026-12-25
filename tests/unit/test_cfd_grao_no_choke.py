"""O GRÃO DENTRO DE UM CHOKE (core/cfd/choke/meio_choke.py) contra as paredes exatas: sem fluido e em linha reta, os grãos que chegam pela linha de entrada
batem na gaiola, no obturador atrás de uma janela meio fechada ou, por duas janelas que se olham, no corpo do outro lado; o campo do fluido que muda por igual
no espaço; e a erosão de cada parte da parede (core/cfd/erosao_por_parte.py), refeita à mão."""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pytest

from core.cfd import erosao_por_parte, meio_do_grao, ordem_celulas, resultado_areia, superficie
from core.cfd.choke import superficies
from core.cfd.impactos import Impactos
from core.cfd.trajetoria import Caminhada
from tests.graos_util import FISICA, NU, graos, ver
from tests.malha_casos import caso, choke

RAIO = 1.4e-4                                      # o do grão
NO_VACUO = replace(FISICA, rho=1.0e-9, mu=1.0e-14, constantes=(0.6, 0.8), idade_maxima=0.035)       # a 30 m/s chegam todos ao outro lado


@pytest.fixture(scope="module")
def res():
    """Duas janelas no eixo da linha de entrada, uma de cada lado do furo, com o obturador a tapar-lhes a parte de cima."""
    return choke(guarnicao={"abertura": 0.03})


def _meio(malha, velocidade: np.ndarray):
    parede = superficie.da_malha(malha)
    return meio_do_grao.montar(malha, ordem_celulas.lugares(malha), parede, velocidade, {}, np.zeros(len(parede)), NU, RAIO, RAIO), parede


def test_sem_fluido_a_esfera_encosta_nas_paredes_exatas(res):
    malha, n = res.malha, 3000
    m, eixos = malha.medidas, np.array(malha.eixos)
    meio, parede = _meio(malha, np.zeros((malha.n_celulas, 3)))
    tubo, r = malha.tubos[0], np.random.default_rng(3)
    centro, _t, e1, e2 = tubo.varredura.triedros(tubo.estacoes[:2].mean(keepdims=True))[0]
    lado = r.uniform(-0.8, 0.8, (n, 2)) / math.sqrt(2.0) * tubo.raios[0]
    partem = graos(np.full(n, malha.secao.n_celulas - 1), centro + lado[:, :1] * e1 + lado[:, 1:] * e2, 30.0 * eixos[0], 2.0 * RAIO)
    conta = Caminhada(meio, NO_VACUO)
    conta.andar(partem, lambda _a, _b: None)
    i = conta.resultado()
    quem, primeiro = np.unique(i.particula, return_index=True)
    assert np.array_equal(quem, np.arange(1, n + 1))                      # nenhum deixa de bater
    _x, y, z = malha.no_choke(partem.posicao).T
    onde, no_eixo = malha.no_choke(i.posicao[primeiro]), np.hypot(y, z - m.fileiras[0])
    # longe da borda da janela e da do obturador, em que a esfera encosta numa quina
    longe = np.abs(no_eixo - m.raio_janela) > 5.0e-3 * m.d
    na_janela = longe & (no_eixo < m.raio_janela)
    casos = {superficies.GAIOLA: (longe & (no_eixo > m.raio_janela), -np.sqrt((m.raio_gaiola + RAIO) ** 2 - y ** 2), -m.raio_gaiola),
             superficies.OBTURADOR: (na_janela & (z > m.obturador + 5.0e-3 * m.d), -np.sqrt((m.raio_furo + RAIO) ** 2 - y ** 2), -m.raio_furo),
             superficies.CORPO: (na_janela & (z < m.obturador - 5.0e-3 * m.d), np.sqrt((m.raio_corpo - RAIO) ** 2 - y ** 2), m.raio_corpo)}
    for parte, (quais, x, raio) in casos.items():
        quais = np.flatnonzero(quais)
        assert len(quais) > 100 and parede.por_parte[parte][i.face[primeiro[quais]]].all(), parte
        # o ponto em que a esfera toca o cilindro: o centro dela ali, levado ao raio da parede
        no_centro = np.stack([x, y], axis=1)[quais]
        toca = no_centro / np.linalg.norm(no_centro, axis=1, keepdims=True) * abs(raio)
        assert np.abs(onde[quais, :2] - toca).max() < 2.0e-3 * m.d and np.percentile(np.abs(onde[quais, :2] - toca), 95) < 3.0e-4 * m.d, parte
        assert np.abs(onde[quais, 2] - z[quais]).max() < 2.0e-3 * m.d, parte
        angulo = np.degrees(np.arcsin(np.abs(no_centro[:, 0]) / np.linalg.norm(no_centro, axis=1)))
        assert np.percentile(np.abs(np.degrees(i.angulo[primeiro[quais]]) - angulo), 95) < 1.0, parte
    # os que raspam a parede de uma janela antes de seguir são os que se deixaram de fora
    assert i.velocidade[primeiro[longe]] == pytest.approx(30.0, rel=1.0e-6)


@pytest.mark.parametrize("vezes", (0.0, 1.0))
def test_um_campo_igual_e_um_que_muda_por_igual(res, vezes):
    """u = b + G·x: longe das paredes, um igual em toda parte sai ele mesmo, e um que muda, com um erro que é uma parte do que muda numa célula."""
    malha = res.malha
    g, b = vezes * np.array([[3.0, -40.0, 7.0], [11.0, 5.0, -20.0], [-6.0, 13.0, -8.0]]), np.array([30.0, 1.0, -2.0])
    meio, _parede = _meio(malha, b + malha.poliedros.centros @ g.T)
    na_parede = np.zeros(malha.n_pontos, dtype=bool)
    na_parede[malha.celulas[np.flatnonzero((malha.borda < 0).any(axis=1))]] = True
    na_parede[malha.celulas[na_parede[malha.celulas].any(axis=1)]] = True
    novas = np.flatnonzero(~na_parede[malha.celulas].any(axis=1))
    novas = novas[novas >= malha.n_dos_tubos]
    assert len(novas) > 10000
    r = np.random.default_rng(5)
    quais = r.choice(novas, 600)
    cantos = malha.pontos()[malha.celulas[quais]]
    ponto = np.einsum("ni,nij->nj", r.dirichlet(np.ones(8), 600), cantos)
    visto = ver(meio, quais, ponto)
    u = b + ponto @ g.T
    assert (np.abs(visto.velocidade - u).max(axis=1) <= 0.25 * np.ptp(cantos @ g.T, axis=1).max(axis=1) + 1.0e-12).all()
    assert np.median(np.abs(visto.aceleracao - u @ g.T).max(axis=1)) <= 0.1 * np.abs(u @ g.T).max() + 1.0e-8


# ---- a erosão por parte ------------------------------------------------------------------------------------------------------------------------------
def test_a_erosao_de_cada_parte_a_mao(res):
    parede = superficie.da_malha(res.malha)
    na_gaiola, no_corpo, no_furo = (np.flatnonzero(parede.por_parte[parte])[:2] for parte in (superficies.GAIOLA, superficies.CORPO, superficies.FURO))
    face = np.array([na_gaiola[0], na_gaiola[1], na_gaiola[1], no_corpo[0], 0])                  # a última, no tubo antes do alvo
    i = Impactos(np.array([1, 1, 2, 3, 4]), face, parede.centros[face], np.full(5, 20.0), np.full(5, 0.5))
    w = np.array([1.0e-12, 2.0e-12, 4.0e-12, 8.0e-12, 1.0e-9])
    no_disco = np.zeros(len(parede))
    no_disco[[na_gaiola[1], no_corpo[1], no_furo[0]]] = 3.0e-9, 5.0e-9, 7.0e-9
    n = {parte.parte: parte for parte in erosao_por_parte.medir(parede, no_disco, i, w)}
    assert tuple(n) == superficies.PARTES
    gaiola, corpo, furo = n[superficies.GAIOLA], n[superficies.CORPO], n[superficies.FURO]
    area = parede.areas[parede.por_parte[superficies.GAIOLA]].sum()
    assert gaiola.media == pytest.approx(7.0e-12 / area, rel=1.0e-13) and (gaiola.maior, gaiola.choques) == (3.0e-9, 3)
    assert (corpo.maior, corpo.choques, furo.maior, furo.media, furo.choques) == (5.0e-9, 1, 7.0e-9, 0.0, 0)
    assert all(erosao_por_parte.de_dict(parte.para_dict()) == parte for parte in n.values())
    for estragado in ({**gaiola.para_dict(), "parte": 3}, {**gaiola.para_dict(), "choques": 1.5}, {**gaiola.para_dict(), "maior": None}):
        with pytest.raises(ValueError):
            erosao_por_parte.de_dict(estragado)


def test_sem_um_choke_nao_ha_partes():
    parede = superficie.da_malha(caso("curva").malha)
    assert parede.por_parte == {} and resultado_areia.NumerosDaErosao.__dataclass_fields__["partes"].default == ()
