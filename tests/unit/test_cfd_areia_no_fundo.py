"""A AREIA QUE CHEGA AO ALVO PELO FUNDO DO TUBO (core/cfd/areia_no_fundo.py): onde o alvo começa, que parte da seção é o fundo, a conta com grãos postos
um a um, e o que a conta das trajetórias diz de quem chega, também de quem escorrega sem bater."""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pytest

from core.cfd import areia_no_fundo, disco_erosao, gravidade, lancamento, resultado_areia, superficie, tetraedros
from core.cfd.areia_no_fundo import NoFundo
from core.cfd.caso_areia import CasoAreia
from core.cfd.impactos import Chegadas, Impactos, Levados
from core.cfd.trajetoria import Caminhada
from tests.graos_util import FISICA, Escoamento, graos
from tests.malha_casos import D, GAS, caso, isolado

G = gravidade.G_NORMAL
DEITADO = gravidade.vetor(gravidade.DEITADO, True)
U = 29.3
SEM_CHOQUES = Impactos(np.empty(0, dtype=np.int64), np.empty(0, dtype=np.int64), np.empty((0, 3)), np.empty(0), np.empty(0))


def _na_curva(graus: list[float], raios: float | list[float] = 0.3, v: list[float] | None = None, x: float = 0.0) -> Chegadas:
    """Grãos que entram na curva, que começa na origem com o tubo em x: a tantos graus de −z para +y, a tantos diâmetros do eixo."""
    a, r = np.radians(graus), np.broadcast_to(raios, len(graus)) * D
    lugar = np.stack([np.full(len(a), x), r * np.sin(a), -r * np.cos(a)], axis=1)
    return Chegadas(np.arange(1, len(a) + 1), lugar, np.array([10.0] * len(a) if v is None else v))


@pytest.mark.parametrize("nome", ["curva", "te", "curva_te", "reducao", "tubo_reto"])
def test_a_camada_de_chegada_e_a_primeira_do_alvo(nome):
    """As células dela são uma camada só da seção, encostam na parede-alvo, e nenhuma antes delas na linha encosta. A parede-alvo de um tê começa um
    diâmetro antes do nó dele."""
    malha = caso(nome).malha
    primeira, depois = areia_no_fundo.camada_de_chegada(malha)
    assert depois - primeira == malha.secao.n_celulas
    s, t = superficie.da_malha(malha), tetraedros.da_malha(malha)
    celula, lado = np.nonzero(t.vizinhas <= tetraedros.PAREDE)
    no_alvo = s.no_alvo[tetraedros.PAREDE - t.vizinhas[celula, lado]]
    assert celula[no_alvo].min() == primeira and (celula[no_alvo] < depois).sum() == malha.secao.n_volta
    onde = np.linalg.norm(t.centros[primeira:depois].mean(axis=0) - np.array(malha.dominio.linha.ponto(malha.dominio.s0_alvo))) / D
    assert onde == pytest.approx(0.95 if nome == "te" else 0.05, abs=0.05)


@pytest.mark.parametrize("graus", [0.0, 30.0, 60.0, 85.0])
def test_o_fundo_e_o_quarto_para_onde_o_peso_puxa(graus):
    """Num tubo em x, a inclinação só tira do peso a parte que vai ao longo dele: o fundo é sempre o quarto de −z, a qualquer distância do eixo."""
    a = math.radians(graus)
    peso, malha = (-G * math.sin(a), 0.0, -G * math.cos(a)), caso("curva").malha
    for angulo, parte in ((0.0, 1.0), (44.9, 1.0), (-44.9, 1.0), (45.1, 0.0), (-45.1, 0.0), (90.0, 0.0), (134.9, 0.0), (135.1, 0.0), (180.0, 0.0)):
        for raio in (0.001, 0.49):
            assert areia_no_fundo.medir(malha, peso, U, _na_curva([angulo], raio), 1).parte == parte
        # um do outro lado do eixo desconta: o teto é o quarto oposto
        assert areia_no_fundo.medir(malha, peso, U, _na_curva([0.0, 0.0, 0.0, angulo + 180.0]), 1).parte == 3.0 - parte + (abs(angulo) > 135.0)


@pytest.mark.parametrize("sentido", [1.0, -1.0])
def test_um_tubo_em_pe_nao_tem_fundo(sentido):
    malha, chegam = caso("curva").malha, _na_curva([0.0, 10.0, 90.0])
    assert areia_no_fundo.medir(malha, (sentido * G, 0.0, 0.0), U, chegam, 3) == NoFundo(0.0, 0.0, U)
    # quase em pé: um centésimo do peso contra a parede ainda não faz um fundo, e dois fazem
    for parte, certo in ((0.009, 0.0), (0.02, 2.0 / 3.0)):
        peso = (sentido * G * math.sqrt(1.0 - parte ** 2), 0.0, -G * parte)
        assert areia_no_fundo.medir(malha, peso, U, chegam, 3).parte == pytest.approx(certo, rel=1.0e-12)


def test_a_medida_conta_os_graos_e_tira_os_do_teto():
    """Dos 10 lançados chegam 8: quatro pelo fundo, dois pelo teto e dois pelos lados. A velocidade é a dos quatro de baixo, e o quanto o grão já entrou
    na camada não conta."""
    chegam = _na_curva([0.0, 20.0, -40.0, 5.0, 180.0, 150.0, 90.0, -90.0], [0.49, 0.1, 0.3, 0.2, 0.4, 0.4, 0.4, 0.4],
                       [4.0, 8.0, 10.0, 14.0, 50.0, 50.0, 50.0, 50.0], 0.01 * D)
    malha = caso("curva").malha
    assert areia_no_fundo.medir(malha, DEITADO, U, chegam, 10) == NoFundo(pytest.approx(0.2, rel=1.0e-12), pytest.approx(9.0, rel=1.0e-12), U)
    # de cabeça para baixo, o fundo é o de cima: 2 − 4 não é uma parte, e fica zero
    assert areia_no_fundo.medir(malha, (0.0, 0.0, G), U, chegam, 10) == NoFundo(0.0, pytest.approx(50.0), U)
    assert areia_no_fundo.medir(malha, DEITADO, U, _na_curva([]), 10) == NoFundo(0.0, 0.0, U)


@pytest.mark.parametrize("posicao, parte", [(gravidade.DEITADO, 0.2), (gravidade.ENTRA_SUBINDO, 0.0), (gravidade.VIRA_PARA_CIMA, 0.0)])
def test_a_medida_da_analise_usa_a_posicao_dela(posicao, parte):
    """Dois grãos em dez no fundo de um tubo deitado (−z). Entrando para cima não há fundo; com a curva virando para cima, ele é −y."""
    res = isolado("curva", areia=CasoAreia(posicao=posicao))
    s = superficie.da_malha(res.malha)
    area = disco_erosao.areas(s, s.centros, resultado_areia.raio_do_disco(res))
    n, _mapa = resultado_areia.medir(res, s, area, Levados(SEM_CHOQUES, _na_curva([0.0, 0.0], v=[8.0, 6.0])), 10, 0)
    assert n.fundo == NoFundo(parte, pytest.approx(7.0 if parte else 0.0), pytest.approx(GAS.v_gs, rel=1.0e-12))
    # a camada que a conta das trajetórias vigia é a da malha da análise
    assert lancamento.fisica(res).chegada == areia_no_fundo.camada_de_chegada(res.malha)


def test_quem_escorrega_pelo_fundo_tambem_chega():
    """Com a restituição zero um grão pesado bate uma vez no fundo e escorrega até sair: nenhum choque perto do alvo, e todos entram nele pelo fundo. Cada
    um conta uma vez só. Os grãos são menores que o vão entre a face plana da malha e a parede, e escorregam de lado, de um lado para o outro do fundo:
    cada face os joga para cima, e isso também não é um choque."""
    malha = isolado("curva", l_montante_d=4.0).malha
    u, r, n = 20.0, 1.0e-4, 12
    e = Escoamento(malha, lambda y: 0.0 * y + u, no_eixo=u, k=None)
    tubo, camada = malha.tubos[0], 2
    centro, t, _e1, _e2 = tubo.varredura.triedros(tubo.estacoes[camada:camada + 1])[0]
    lugar = centro + (tubo.raios[0] - 2.0 * r) * np.stack([0.0 * (a := np.linspace(-0.6, 0.6, n)), np.sin(a), -np.cos(a)], axis=1)
    partem = graos(np.full(n, camada * malha.secao.n_celulas), lugar, 5.0 * t, 2.0 * r)
    f = replace(FISICA, rho=1.2, mu=1.8e-5, peso=(0.0, 0.0, -300.0), constantes=(0.0, 1.0), chegada=areia_no_fundo.camada_de_chegada(malha))
    conta = Caminhada(e.meio(r), f)
    conta.andar(partem, lambda _p, _a: None)
    chegam, i = conta.chegadas(), conta.resultado()
    assert chegam.particula.tolist() == list(range(1, n + 1))
    antes = i.posicao[:, 0] < 0.0
    assert np.bincount(i.particula[antes], minlength=n + 1)[1:].tolist() == [1] * n and i.posicao[antes, 0].max() < -2.0 * D
    comeco = np.array(malha.dominio.linha.ponto(malha.dominio.s0_alvo))
    assert np.abs((chegam.posicao - comeco) @ t).max() < 1.0e-3 * D
    assert np.allclose(np.linalg.norm((chegam.posicao - comeco)[:, 1:], axis=1), tubo.raios[0] - r, rtol=5.0e-3)
    medida = areia_no_fundo.medir(malha, f.peso, u, chegam, n)
    assert medida.parte == 1.0 and 5.0 < medida.velocidade < u
    # cada um leva a velocidade com que entrou: a conta de um só é a dele
    um = Caminhada(e.meio(r), f)
    um.andar(partem.parte(slice(3, 4)), lambda _p, _a: None)
    assert um.chegadas().velocidade[0] == chegam.velocidade[3] and np.array_equal(um.chegadas().posicao[0], chegam.posicao[3])


def test_o_registro_vai_e_volta():
    m = NoFundo(0.998, 8.71, 29.0)
    assert areia_no_fundo.de_dict(m.para_dict()) == m
    for estragado in ({**m.para_dict(), "parte": "0.9"}, {**m.para_dict(), "outra": 1.0}, {"parte": 0.9, "velocidade": 1.0}, None):
        with pytest.raises((TypeError, ValueError)):
            areia_no_fundo.de_dict(estragado)
