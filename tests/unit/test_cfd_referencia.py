"""O DESENHO DE REFERÊNCIA (core/cfd/referencia.py), montado aqui como o gerador de blocos do solver o monta: cada bloco repartido em
células iguais, e os pontos que coincidem, um só. Depois de reconhecidos, os pontos e as células têm de ser os da malha."""
from __future__ import annotations

import numpy as np
import pytest

from core.cfd import referencia
from core.cfd.malha_bloco import PAREDE, PAREDE_ALVO, REGIOES, Malha
from tests import malha_util
from tests.malha_casos import caso


@pytest.mark.parametrize("nome", ["curva", "tubo_reto", "solda_face", "te", "te_45", "dois_tes", "te_curva", "curva_te"])
def test_o_desenho_montado_e_a_malha(nome):
    malha: Malha = caso(nome).malha
    pontos, celulas, regioes = malha_util.montar(malha_util.reler(referencia.dicionario_blocos(malha)))
    assert pontos.shape == (malha.n_pontos, 3) and len(celulas) == malha.n_celulas
    # o gerador numera como quer: aqui, embaralhado
    ordem = np.random.default_rng(7).permutation(len(pontos))
    inversa = np.argsort(ordem)
    numero = referencia.ordem_dos_pontos(malha, pontos[ordem])
    assert np.array_equal(np.sort(numero), np.arange(malha.n_pontos))
    # as mesmas células, com os cantos na mesma ordem (o volume de cada uma continua positivo depois de os pontos mudarem)
    achadas = numero[inversa[celulas]]
    esperadas = malha_util.hexaedros(malha)
    assert np.array_equal(achadas[np.lexsort(achadas.T)], esperadas[np.lexsort(esperadas.T)])
    # e o volume do desenho é positivo em toda célula: o gerador não reclama de bloco virado
    assert malha_util.medir(pontos, celulas)["volumes"].min() > 0.0
    # as regiões do contorno cobrem todas as faces de fora, uma vez
    assert list(regioes) == list(REGIOES)
    area = sum(np.linalg.norm(malha_util.centro_e_area(f)[1], axis=1).sum() for f in regioes.values())
    chaves = np.sort(celulas[:, malha_util.FACES], axis=-1).reshape(-1, 4)
    _u, primeira, conta = np.unique(chaves, axis=0, return_index=True, return_counts=True)
    fora = pontos[celulas[:, malha_util.FACES].reshape(-1, 4)[primeira[conta == 1]]]             # as de uma célula só
    assert area == pytest.approx(np.linalg.norm(malha_util.centro_e_area(fora)[1], axis=1).sum(), rel=1e-9)
    assert len(fora) == sum(malha.n_faces_parede.values())
    # e todas olham para fora: a casca que elas fecham tem o volume dos blocos (o gerador aceita uma ao contrário sem reclamar)
    centros, areas = (np.concatenate(x) for x in zip(*(malha_util.centro_e_area(f) for f in regioes.values())))
    volume = malha_util.medir(pontos, celulas)["volumes"].sum()
    assert (centros * areas).sum() / 3.0 == pytest.approx(volume, rel=1e-9) and np.abs(areas.sum(axis=0)).max() < 1e-9 * area


def test_as_regioes_do_desenho():
    """O tipo de cada região, e quantos blocos dão nela: oito em volta de cada tubo em cada trecho entre dois níveis."""
    regioes = malha_util.regioes(referencia.dicionario_blocos(caso("te").malha))
    assert {n: r["type"] for n, r in regioes.items()} == {"entrada": "patch", "saida": "patch", PAREDE: "wall", PAREDE_ALVO: "wall"}
    # o alvo: um trecho em cada um dos três tubos, e os 20 quadrados do fundo; o resto: um trecho no que chega e um no que sai
    assert len(regioes[PAREDE_ALVO]["faces"]) == 3 * 8 + 20 and len(regioes[PAREDE]["faces"]) == 2 * 8
    assert len(regioes["entrada"]["faces"]) == len(regioes["saida"]["faces"]) == 20


def test_pontos_que_nao_sao_os_do_desenho():
    malha = caso("curva").malha
    pontos, _celulas, _regioes = malha_util.montar(malha_util.reler(referencia.dicionario_blocos(malha)))
    with pytest.raises(ValueError, match="esperados"):
        referencia.ordem_dos_pontos(malha, pontos[1:])
    torto = pontos.copy()
    torto[100] += 0.01
    with pytest.raises(ValueError):
        referencia.ordem_dos_pontos(malha, torto)
    repetido = pontos.copy()
    repetido[100] = repetido[101]
    with pytest.raises(ValueError):
        referencia.ordem_dos_pontos(malha, repetido)
    with pytest.raises(ValueError):                         # os de outra malha com o mesmo número de pontos: em outra escala
        referencia.ordem_dos_pontos(malha, 1.1 * pontos)
