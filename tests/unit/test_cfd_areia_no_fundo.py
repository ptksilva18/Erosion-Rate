"""A AREIA QUE CORRE PELO FUNDO DO TUBO antes do alvo (core/cfd/areia_no_fundo.py): que faces são o fundo, contra o ângulo delas à mão, e a
conta das partículas, com choques postos um a um."""
from __future__ import annotations

import math

import numpy as np
import pytest

from core.cfd import areia_no_fundo, disco_erosao, gravidade, resultado_areia, superficie
from core.cfd.areia_no_fundo import NoFundo
from core.cfd.caso_areia import CasoAreia
from core.cfd.impactos import Impactos
from tests.malha_casos import D, GAS, caso, isolado

G = gravidade.G_NORMAL
DEITADO = gravidade.vetor(gravidade.DEITADO, True)
U = 29.3


def _curva():
    """A curva, que começa na origem com o tubo em x, e as faces do tubo reto antes dela."""
    res = caso("curva")
    s = superficie.da_malha(res.malha)
    return res, s, s.lugares[0] < res.dominio.s0_alvo - 0.2 * D


@pytest.mark.parametrize("graus", [0.0, 30.0, 60.0, 85.0])
def test_o_fundo_e_o_quarto_para_onde_o_peso_puxa(graus):
    """Num tubo em x, a inclinação só tira do peso a parte que vai ao longo dele: o fundo é sempre o quarto de −z."""
    _res, s, reto = _curva()
    a = math.radians(graus)
    fundo, teto = areia_no_fundo.fundo_e_teto(s, (-G * math.sin(a), 0.0, -G * math.cos(a)))
    volta = np.degrees(np.arctan2(s.centros[:, 1], -s.centros[:, 2]))[reto]            # o ângulo a partir de −z
    assert np.array_equal(fundo[reto], np.abs(volta) < 45.0) and np.array_equal(teto[reto], np.abs(volta) > 135.0)
    assert fundo[reto].mean() == teto[reto].mean() == 0.25


@pytest.mark.parametrize("sentido", [1.0, -1.0])
def test_um_tubo_em_pe_nao_tem_fundo(sentido):
    _res, s, reto = _curva()
    fundo, teto = areia_no_fundo.fundo_e_teto(s, (sentido * G, 0.0, 0.0))
    assert not fundo[reto].any() and not teto[reto].any()
    # depois da curva de 90° o mesmo tubo está deitado, e o fundo dele é o lado para onde o peso puxa
    depois = s.lugares[0] > s.lugares[0].max() - D
    assert fundo[depois].mean() == teto[depois].mean() == 0.25
    assert (np.sign(s.normais[fundo & depois][:, 0]) == sentido).all()


def test_o_fundo_de_uma_perna_cega_nao_e_um_lado():
    res = caso("te")
    s = superficie.da_malha(res.malha)
    fundo, teto = areia_no_fundo.fundo_e_teto(s, DEITADO)
    lados = sum(t.n_ao_longo for t in res.malha.tubos) * res.malha.secao.n_volta
    assert len(s) > lados and not fundo[lados:].any() and not teto[lados:].any() and fundo[:lados].mean() == pytest.approx(0.25, abs=0.02)


def _choques(s, reto, linhas: list[tuple[int, str, float, float]]) -> Impactos:
    """Cada linha: a partícula, o lado («z−», «z+» ou «y+»), a que distância da entrada [m] e a velocidade [m/s]."""
    para = {"z-": (0.0, 0.0, -1.0), "z+": (0.0, 0.0, 1.0), "y+": (0.0, 1.0, 0.0)}
    faces = [int(np.flatnonzero(reto)[np.argmin(np.linalg.norm(
        np.column_stack((s.lugares[0], s.normais @ para[lado]))[reto] - (onde, 1.0), axis=1))]) for _k, lado, onde, _v in linhas]
    v = np.array([(0.6 * v, 0.0, -0.8 * v) for *_resto, v in linhas])
    return Impactos(np.array([k for k, *_resto in linhas]), np.array(faces), s.centros[faces], v)


def test_a_medida_conta_particulas_e_tira_as_do_teto():
    """Das 10 lançadas: a 1, a 2, a 3 e a 4 batem no fundo nos 5 D antes do alvo (a 1 três vezes); a 5 e a 4, no teto; a 6, no lado; a 7, no fundo a
    mais de 5 D; a 8, no fundo dentro do alvo. Ficam 4 − 2 em 10, e a velocidade é a dos seis choques de baixo."""
    res, s, reto = _curva()
    s0, tudo = res.dominio.s0_alvo, s.lugares[0] < res.dominio.s0_alvo + 0.2 * D
    i = _choques(s, tudo, [(1, "z-", s0 - 4.5 * D, 4.0), (1, "z-", s0 - 3.0 * D, 8.0), (1, "z-", s0 - 1.0 * D, 6.0), (2, "z-", s0 - 2.0 * D, 10.0),
                           (3, "z-", s0 - 0.5 * D, 12.0), (4, "z-", s0 - 2.5 * D, 14.0), (4, "z+", s0 - 2.0 * D, 50.0), (5, "z+", s0 - 1.0 * D, 50.0),
                           (6, "y+", s0 - 1.0 * D, 50.0), (7, "z-", s0 - 6.0 * D, 50.0), (8, "z-", s0 + 0.15 * D, 50.0)])
    assert s.no_alvo[i.face].tolist() == [False] * 10 + [True]
    m = areia_no_fundo.medir(s, DEITADO, s0, D, U, i, 10)
    assert m == NoFundo(pytest.approx(0.2, rel=1.0e-12), pytest.approx(9.0, rel=1.0e-12), U)
    # com o tubo em pé, os mesmos choques não têm fundo
    assert areia_no_fundo.medir(s, (-G, 0.0, 0.0), s0, D, U, i, 10) == NoFundo(0.0, 0.0, U)
    # de cabeça para baixo, o fundo é o de cima: 2 − 4 não é uma parte, e fica zero
    assert areia_no_fundo.medir(s, (0.0, 0.0, G), s0, D, U, i, 10) == NoFundo(0.0, pytest.approx(50.0), U)


@pytest.mark.parametrize("posicao, parte", [(gravidade.DEITADO, 0.2), (gravidade.ENTRA_SUBINDO, 0.0), (gravidade.VIRA_PARA_CIMA, 0.0)])
def test_a_medida_da_analise_usa_a_posicao_dela(posicao, parte):
    """Dois grãos em dez no fundo de um tubo deitado (−z). Entrando para cima não há fundo; com a curva virando para cima, ele é −y."""
    res = isolado("curva", areia=CasoAreia(posicao=posicao))
    s = superficie.da_malha(res.malha)
    s0 = res.dominio.s0_alvo
    i = _choques(s, s.lugares[0] < s0 - 0.2 * D, [(1, "z-", s0 - 3.0 * D, 8.0), (2, "z-", s0 - 1.0 * D, 6.0)])
    n, _mapa = resultado_areia.medir(res, s, disco_erosao.areas(s, s.centros, resultado_areia.raio_do_disco(res)), i, 10, 0)
    assert n.fundo == NoFundo(parte, pytest.approx(7.0 if parte else 0.0), pytest.approx(GAS.v_gs, rel=1.0e-12))


def test_a_perna_cega_de_um_te_antes_do_alvo_nao_conta():
    """Um tê 2.5 D antes da curva: o fundo da perna cega dele está à mesma distância da entrada que o tubo que segue, e a areia que fica presa nela não é
    a que chega ao alvo."""
    res = caso("curva_te")
    s = superficie.da_malha(res.malha)
    s0, (onde, _volta) = res.dominio.s0_alvo, s.lugares
    fundo, _teto = areia_no_fundo.fundo_e_teto(s, DEITADO)
    antes = fundo & (onde < s0) & (onde > s0 - 5.0 * D)
    for na_cega, parte in ((True, 0.0), (False, 0.1)):
        face = np.flatnonzero(antes & (s.na_perna_cega == na_cega))[:1]
        i = Impactos(np.array([1]), face, s.centros[face], np.array([[3.0, 0.0, -4.0]]))
        assert areia_no_fundo.medir(s, DEITADO, s0, D, U, i, 10) == NoFundo(parte, pytest.approx(50.0 * parte), U)


def test_o_registro_vai_e_volta():
    m = NoFundo(0.998, 8.71, 29.0)
    assert areia_no_fundo.de_dict(m.para_dict()) == m
    for estragado in ({**m.para_dict(), "parte": "0.9"}, {**m.para_dict(), "outra": 1.0}, {"parte": 0.9, "velocidade": 1.0}, None):
        with pytest.raises((TypeError, ValueError)):
            areia_no_fundo.de_dict(estragado)
