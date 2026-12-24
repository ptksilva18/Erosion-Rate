"""A MALHA CORTADA EM TETRAEDROS (core/cfd/tetraedros.py): os doze de cada célula a enchem, os vizinhos são os que têm os mesmos pontos, e a
borda é a da entrada, a da saída e a parede, com os números de core/cfd/superficie.py."""
from __future__ import annotations

import numpy as np
import pytest

from core.cfd import superficie, tetraedros
from core.cfd.malha_bloco import FACES_DO_HEXAEDRO
from core.cfd.tetraedros import AO_LADO, ENTRADA, PAREDE, POR_CELULA, SAIDA, Tetraedros
from tests import malha_util
from tests.malha_casos import caso

MALHAS = ("tubo_reto", "curva", "reducao", "te", "solda_te")


def _todos(t: Tetraedros) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(a célula, o número e os três pontos de fora de cada tetraedro da malha)."""
    celula, tetra = np.repeat(np.arange(len(t)), POR_CELULA), np.tile(np.arange(POR_CELULA), len(t))
    return celula, tetra, t.celulas[celula[:, None], t.cantos(celula, tetra)]


@pytest.mark.parametrize("nome", MALHAS)
def test_os_doze_enchem_a_celula(nome):
    """Todos com a normal do triângulo para fora da célula, e a soma deles é o volume dela, com as faces cortadas pela diagonal."""
    malha = caso(nome).malha
    t = tetraedros.da_malha(malha)
    celula, _tetra, pontos = _todos(t)
    a, b, c = (t.pontos[pontos] - t.centros[celula][:, None]).transpose(1, 0, 2)
    volume = (a * np.cross(b, c)).sum(axis=1) / 6.0
    da_celula = np.bincount(celula, volume)
    assert volume.min() > 0.0
    certo = malha_util.medir(malha.pontos(), malha_util.hexaedros(malha))["volumes"]
    assert np.abs(da_celula / certo - 1.0).max() < 0.02 and da_celula.sum() == pytest.approx(certo.sum(), rel=1.0e-3)


@pytest.mark.parametrize("nome", MALHAS)
def test_do_outro_lado_de_cada_face_esta_o_que_tem_os_mesmos_pontos(nome):
    t = tetraedros.da_malha(caso(nome).malha)
    celula, tetra, pontos = _todos(t)
    # da mesma célula: dois pontos em comum, e não o do vértice oposto
    for i in range(3):
        outro = AO_LADO[t.paridades[celula], tetra, i]
        dele = t.celulas[celula[:, None], t.cantos(celula, outro)]
        em_comum = (dele[:, :, None] == pontos[:, None, :]).any(axis=1)
        assert (em_comum.sum(axis=1) == 2).all() and not em_comum[:, i].any()
        assert np.array_equal(np.argmax(AO_LADO[t.paridades[celula], outro] == tetra[:, None], axis=1), np.argmin(
            (pontos[:, :, None] == dele[:, None, :]).any(axis=1), axis=1)), "a volta não chega a ele"
    # da célula vizinha: os três, e a volta é ele mesmo
    vizinha = t.vizinhas[celula, tetra // 2]
    dentro = vizinha >= 0
    do_outro = t.do_outro[celula, tetra][dentro].astype(np.int64)
    dele = t.celulas[vizinha[dentro][:, None], t.cantos(vizinha[dentro], do_outro)]
    assert np.array_equal(np.sort(dele, axis=1), np.sort(pontos[dentro], axis=1))
    assert np.array_equal(t.vizinhas[vizinha[dentro], do_outro // 2], celula[dentro])
    assert np.array_equal(t.do_outro[vizinha[dentro], do_outro], tetra[dentro])


@pytest.mark.parametrize("nome", MALHAS)
def test_a_borda_tem_os_numeros_da_superficie(nome):
    malha = caso(nome).malha
    t, parede = tetraedros.da_malha(malha), superficie.da_malha(malha)
    celula, lado = np.nonzero(t.vizinhas < 0)
    quais = t.vizinhas[celula, lado]
    assert (quais == ENTRADA).sum() == (quais == SAIDA).sum() == malha.secao.n_celulas
    centros = malha_util.centro_e_area(t.pontos[t.celulas[celula[:, None], FACES_DO_HEXAEDRO[lado]]])[0]
    linha = malha.tubos[0].varredura.triedros(malha.tubos[0].estacoes[:1])[0]
    assert np.abs((centros[quais == ENTRADA] - linha[0]) @ linha[1]).max() < 1.0e-12, "a entrada não está no plano da primeira estação"
    na_parede = quais <= PAREDE
    faces = PAREDE - quais[na_parede]
    assert np.array_equal(np.sort(faces), np.arange(len(parede)))
    assert np.abs(centros[na_parede] - parede.centros[faces]).max() < 1.0e-12


def test_quantas_celulas_um_vetor_atravessa():
    """Num tubo reto, um passo de uma camada ao longo dele é uma célula na terceira direção, a que vai da estação à seguinte, e nenhuma nas outras."""
    malha = caso("tubo_reto").malha
    t, m = tetraedros.da_malha(malha), malha.secao.n_celulas
    passo = np.diff(malha.tubos[0].estacoes)
    andado = t.por_celula @ np.array([1.0, 0.0, 0.0])
    camada = np.arange(len(t)) // m
    assert np.allclose(np.abs(andado[:, 2]) * passo[camada], 1.0, rtol=1.0e-9) and np.abs(andado[:, :2] * passo[camada][:, None]).max() < 1.0e-9


def test_uma_malha_que_nao_fecha_se_recusa():
    """Dois cubos encostados: com a face de dentro dita da borda, ou uma da borda dita de dentro, ela não fecha."""
    x, y, z = np.meshgrid(np.arange(3.0), np.arange(2.0), np.arange(2.0), indexing="ij")
    pontos = np.stack([x, y, z], axis=-1).reshape(-1, 3)
    n = np.arange(12).reshape(3, 2, 2)
    celulas = np.array([[n[i, 0, 0], n[i, 1, 0], n[i, 1, 1], n[i, 0, 1], n[i + 1, 0, 0], n[i + 1, 1, 0], n[i + 1, 1, 1], n[i + 1, 0, 1]] for i in (0, 1)])
    borda = np.full((2, 6), PAREDE)
    borda[0, 1] = borda[1, 0] = 0
    t = tetraedros.cortar(celulas, pontos, borda)
    assert (t.vizinhas[0, 1], t.vizinhas[1, 0]) == (1, 0) and np.allclose(t.centros, [[0.5, 0.5, 0.5], [1.5, 0.5, 0.5]])
    for onde, valor in (((0, 1), PAREDE), ((0, 0), 0)):
        errada = borda.copy()
        errada[onde] = valor
        with pytest.raises(ValueError, match="não fecha"):
            tetraedros.cortar(celulas, pontos, errada)
