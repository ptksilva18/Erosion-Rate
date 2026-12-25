"""A PAREDE QUE RECUA COM O SOLVER DE VERDADE (execucao/recuar.py), onde há um instalado: uma curva de malha pequena, em duas etapas. As partículas
pesadas num gás leve andam em linha reta: na segunda etapa, elas batem na parede gasta, tanto mais fundo quanto a primeira a gastou. Sem o solver nesta
máquina esta régua não corre, e as de test_execucao_recuar.py, sim."""
from __future__ import annotations

from dataclasses import replace
from threading import Event

import numpy as np
import pytest

from core.cfd import caso_disco, erosao_disco, impactos, recuo, recuo_disco, resultado_areia, superficie
from core.cfd.caso_recuo import CasoRecuo
from core.cfd.recuo import HORIZONTE
from execucao import recuar, simular, simular_areia
from tests.unit.test_areia_de_verdade import DOIS, R, SOLVER, D, _conta

pytestmark = pytest.mark.skipif(SOLVER is None, reason="sem o solver nesta máquina")
FUNDO = 2.0e-3              # quanto a primeira etapa gasta [m]


def test_na_segunda_etapa_os_graos_batem_na_parede_gasta(tmp_path):
    conta, pasta, nada = _conta(erro_pct=50.0), tmp_path / "caso", lambda _aviso: None
    simular.simular(simular.Pedido(conta, DOIS, False, lambda _l: conta), SOLVER, pasta, nada, Event())
    simular_areia.erodir(simular_areia.Pedido(conta, DOIS, True), pasta, nada, Event())
    parede = superficie.da_malha(conta.malha)
    taxa = recuo.ParedeDeProjeto(conta, parede).taxa(resultado_areia.ler(pasta / "erosao" / erosao_disco.MAPA, len(parede)).no_disco)
    anos = FUNDO / float(taxa.max())
    conta = replace(conta, entradas=replace(conta.entradas, recuo=CasoRecuo(True, 2.0 * anos, etapas=2)))
    antes = caso_disco.ler_escoamento(pasta)
    g = recuar.recuar(recuar.Pedido(conta, DOIS), SOLVER, pasta, nada, Event())
    primeira, segunda = g.etapas
    assert g.fim == HORIZONTE and primeira.mais_fundo.valor == pytest.approx(FUNDO, rel=1.0e-3) and caso_disco.ler_escoamento(pasta) == antes
    print(primeira, segunda, sep="\n")
    assert 0.0 < segunda.nao_ortogonal < 80.0 and segunda.nao_ortogonal != primeira.nao_ortogonal, "o verificador mediu outra malha"
    # o primeiro choque de cada grão da segunda etapa: a distância dele à parede de projeto é a profundidade que a malha mostra ali
    da_segunda = impactos.ler(erosao_disco.choques(recuar.pasta(pasta, 2), 1)).choques
    primeiro = np.concatenate(([True], da_segunda.particula[1:] != da_segunda.particula[:-1]))
    face, (x, y, z) = da_segunda.face[primeiro], da_segunda.posicao[primeiro].T
    do_eixo = np.where(x > 0.0, np.hypot(x, R * D - y) - R * D, y)
    fora = np.hypot(do_eixo, z) - D / 2.0
    campos = recuo_disco.ler_campos(pasta, 1, len(parede))
    mostrada = np.maximum(campos.fundo - campos.falta, 0.0)[face]
    fundas = mostrada > 0.5 * FUNDO
    longe = np.quantile(np.abs(fora - mostrada)[fundas], [0.5, 0.9])           # uma face da beira da cova é bem mais funda de um lado que do outro
    print(fundas.sum(), "de", len(fundas), "no fundo da cova, a", longe, "m da profundidade da face")
    assert fundas.sum() > 100 and longe[0] < 0.06 * FUNDO and longe[1] < 0.15 * FUNDO
