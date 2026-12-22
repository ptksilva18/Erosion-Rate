"""O TRIEDRO que leva a seção da malha pela linha de centro (core/cfd/varredura.py): sem torcer, sem quebrar nas emendas, e o
mesmo pela conta de um s ou pela de muitos."""
from __future__ import annotations

import math

import numpy as np
import pytest

from core.cfd.varredura import Varredura
from tests.malha_casos import caso

LISOS = ["curva", "curva_fechada", "duas_curvas", "riser", "riser_fora_do_plano", "reducao"]


def _varredura(nome: str) -> Varredura:
    return caso(nome).malha.tubos[0].varredura


def _girada(v: Varredura, angulo: float) -> Varredura:
    """A mesma linha com a seção girada em volta da tangente, no começo de cada segmento."""
    c, s = math.cos(angulo), math.sin(angulo)
    inicio = []
    for seg, e1 in zip(v.linha.segmentos, v.inicio):
        inicio.append(tuple(c * np.array(e1) + s * np.cross(seg.peca.tangente(0.0), e1)))
    return Varredura(v.linha, inicio)


def _amostra(v: Varredura) -> np.ndarray:
    return np.linspace(0.0, v.linha.comprimento, 401)


@pytest.mark.parametrize("nome", LISOS)
@pytest.mark.parametrize("graus", [0.0, 30.0])
def test_o_triedro_e_perpendicular_e_nao_torce(nome, graus):
    """e1 só muda na direção da tangente: a derivada dele não tem parte em e2. Numa curva isso vale também para uma seção que não
    está alinhada com o plano dela."""
    v = _girada(_varredura(nome), math.radians(graus))
    s = _amostra(v)
    p, t, e1, e2 = (v.triedros(s)[:, k] for k in range(4))
    for a, b in ((t, e1), (t, e2), (e1, e2)):
        assert np.abs((a * b).sum(axis=1)).max() < 1e-14
    assert np.abs(np.cross(t, e1) - e2).max() < 1e-14 and np.abs(np.linalg.norm(e1, axis=1) - 1.0).max() < 1e-14
    passo = 1.0e-5 * v.linha.comprimento
    antes, depois = v.triedros(s[1:-1] - passo)[:, 2], v.triedros(s[1:-1] + passo)[:, 2]
    torcao = ((depois - antes) * e2[1:-1]).sum(axis=1)                  # o ângulo que e1 girou em volta da tangente [rad]
    curvou = np.linalg.norm(depois - antes, axis=1).max()
    print(nome, graus, "torção", np.abs(torcao).max(), "curvou", curvou)
    assert np.abs(torcao).max() <= 1e-9 + 1e-4 * curvou


@pytest.mark.parametrize("nome", LISOS)
def test_girar_a_secao_no_comeco_gira_a_mesma_coisa_em_todo_lugar(nome):
    v, angulo = _varredura(nome), math.radians(30.0)
    s = _amostra(v)
    antes, girado = v.triedros(s), _girada(v, angulo).triedros(s)
    esperado = math.cos(angulo) * antes[:, 2] + math.sin(angulo) * antes[:, 3]
    assert np.abs(girado[:, 2] - esperado).max() < 1e-13 and np.array_equal(girado[:, 0], antes[:, 0])


@pytest.mark.parametrize("nome", [*LISOS, "te", "te_curva"])
def test_as_emendas_e_a_conta_de_muitos(nome):
    """O e1 do fim de um segmento é o do começo do seguinte, e `triedros` dá o mesmo que `em`."""
    for tubo in caso(nome).malha.tubos:
        v = tubo.varredura
        emendas = list(v.linha.s)
        for s in emendas[1:-1]:
            antes, depois = v.triedros(np.array([s - 1e-9 * v.linha.comprimento, s]))
            assert np.abs(antes - depois).max() < 1e-7
        s = np.concatenate([_amostra(v), emendas])
        assert np.abs(v.triedros(s) - np.array([v.em(float(x)) for x in s])).max() < 1e-13
