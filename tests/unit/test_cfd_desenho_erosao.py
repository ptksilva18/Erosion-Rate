"""A EROSÃO DESENHADA: o mapa e os caminhos em 3D (core/cfd/cena_erosao.py) e os três gráficos (gui/graficos/erosao_cfd.py), cada cor, cada ponto e
cada linha de texto contra os números de onde saem."""
from __future__ import annotations

import functools
from dataclasses import replace

import numpy as np
import pytest
from matplotlib.figure import Figure

from core.cfd import cena_erosao, disco_erosao, estudo_malha, resultado_areia
from core.cfd.erosao_disco import ASSENTOU, ErosaoGravada
from core.cfd.estudo_malha import EstudoMalha, Nivel
from core.cfd.trajetorias import Trajetorias
from core.dnv.componentes import saidas
from core.geometria.cena3d import Cena3D
from core.geometria.faixa import Faixa
from gui.graficos import erosao_cfd as graficos
from gui.graficos.erosao_cfd import DadosDaErosao
from gui.widgets.celulas import TradutorDuplo, exato_de
from idiomas import Tradutor
from tests.malha_casos import caso
from tests.unit.test_cfd_mapa_erosao import _na_curva

T = TradutorDuplo(Tradutor("pt"))


@functools.cache
def _medida(nome: str = "curva"):
    """(a conta, a parede, os números, o mapa) com choques sorteados."""
    res = caso(nome)
    parede, i = _na_curva(res, 20_000)
    numeros, mapa = resultado_areia.medir(res, parede, disco_erosao.areas(parede, parede.centros, resultado_areia.raio_do_disco(res)), i, 20_000, 0)
    return res, parede, numeros, mapa


def _dados(nome: str = "curva", niveis: tuple[Nivel, ...] | None = None, atual: bool = True, **mudancas) -> DadosDaErosao:
    res, parede, numeros, mapa = _medida(nome)
    numeros = replace(numeros, **mudancas)
    gravada = ErosaoGravada(("2026-12-23T10:00:00+00:00", 500), "a" * 64, "b" * 64, "o solver", "2026-12-23T11:00:00+00:00", ASSENTOU, 1, 20_000, 0, 5.0,
                            numeros, None if niveis is None else EstudoMalha("c" * 64, niveis))
    return DadosDaErosao(res, gravada, atual, lambda: (parede, mapa), lambda: None)


def _eixos():
    figura = Figure(figsize=(8, 5))
    return figura.add_subplot()


# ---- o mapa -------------------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nome", ["curva", "te"])
def test_o_mapa_leva_a_erosao_de_cada_face(nome):
    """Cada triângulo tem o valor do disco em volta do centro da face dele, em mm/ton, e o mais claro da escala é o pico da tabela."""
    res, parede, numeros, mapa = _medida(nome)
    cena = cena_erosao.cena_mapa(res, parede, mapa, numeros.pontos)
    por_lugar = dict(zip(map(_lugar, parede.cantos.mean(axis=1)), saidas.mm_por_ton(mapa.no_disco).tolist()))
    vistos = set()
    for g in cena.grades:
        n = len(g.faces) // 2
        assert np.array_equal(g.valores[:n], g.valores[n:]) and len(g.arestas) == 0
        for a, b, valor in zip(g.faces[:n], g.faces[n:], g.valores[:n].tolist()):
            lugar = _lugar(g.vertices[sorted({*a.tolist(), *b.tolist()})].mean(axis=0))
            assert por_lugar[lugar] == valor
            vistos.add(lugar)
    assert vistos == set(por_lugar)
    assert (cena.escala.faixa.maximo, cena.escala.chave, cena.escala.unidade) == (saidas.mm_por_ton(numeros.pico.e_lm), "des.leg.cfd.erosao", "mm/ton")
    # os pontos numerados, na ordem da tabela, e o maior à vista
    assert [m.ponto for m in cena.marcas] == [p.lugar for p in numeros.pontos]
    numerados = [r for r in cena.rotulos if r.chave == "des.cfd.ponto_erosao"]
    assert [(r.ponto, dict(r.campos)["n"]) for r in numerados] == [(p.lugar, k) for k, p in enumerate(numeros.pontos, start=1)]
    assert cena.frente == tuple(parede.normais[int(mapa.no_disco.argmax())].tolist())
    assert [c for c, _p in cena.notas] == ["des3d.nota.cfd_mapa", "des.nota.cfd_suave", "des3d.nota.cfd_mapa_pontos"] and dict(cena.notas[0][1]) == {"d": 0.1}


def _lugar(p: np.ndarray) -> tuple[int, ...]:
    return tuple(np.round(p * 1e8).astype(int).tolist())


def test_o_mapa_sem_erosao():
    res, parede, _numeros, mapa = _medida()
    cena = cena_erosao.cena_mapa(res, parede, replace(mapa, no_disco=np.zeros(len(parede))), ())
    assert cena.escala.extremos == (0.0, 0.0) and cena.escala.faixa.vazia and not cena.marcas and cena.frente is None
    assert [c for c, _p in cena.notas] == ["des3d.nota.cfd_mapa", "des.nota.cfd_suave"]


# ---- os caminhos ---------------------------------------------------------------------------------------------------------------------------------------
def test_os_caminhos():
    """Cada pedaço liga dois pontos seguidos da mesma partícula, com a velocidade média das pontas; nenhum liga uma partícula à outra."""
    pontos = np.array([[0, 0, 0], [1, 0, 0], [2, 1, 0], [5, 5, 5], [6, 5, 5], [7, 7, 7], [8, 7, 7], [9, 7, 8]], dtype=float) * 0.01
    v = np.array([10.0, 12.0, 20.0, 3.0, 5.0, 30.0, 40.0, 44.0])
    cena = cena_erosao.cena_caminhos(caso("curva"), Trajetorias(pontos, v, np.array([0, 3, 5, 8])))
    esperado = [(0, 1), (1, 2), (3, 4), (5, 6), (6, 7)]
    assert np.array_equal(cena.trilhas.pares, [[pontos[a], pontos[b]] for a, b in esperado])
    assert cena.trilhas.valores.tolist() == [11.0, 16.0, 4.0, 35.0, 42.0]
    assert (*cena.escala.extremos, cena.escala.unidade) == (4.0, 42.0, "m/s") and cena.escala.faixa == Faixa(4.0, 42.0)
    assert cena.por_dentro and all(g.valores is None for g in cena.grades) and cena.notas[0] == ("des3d.nota.cfd_caminhos", (("n", 3),))
    # a caixa da cena tem os caminhos também quando eles são tudo o que há nela
    so_eles = Cena3D("cfd_campo", 1.0, trilhas=cena.trilhas).pontos()
    assert np.array_equal(np.min(so_eles, axis=0), pontos.min(axis=0)) and np.array_equal(np.max(so_eles, axis=0), pontos.max(axis=0))


# ---- ao longo do tubo ------------------------------------------------------------------------------------------------------------------------------------
def test_a_erosao_ao_longo_do_tubo():
    d, eixos = _dados(), _eixos()
    a, numeros = resultado_areia.ao_longo(*d.mapa()), d.gravada.numeros
    # a perda do empírico perto da do CFD: a linha dele cabe no gráfico (longe, ver test_o_empirico_longe_nao_achata_as_curvas)
    d = replace(d, conta=replace(d.conta, alvo=replace(d.conta.alvo, e_lm_mm_ton=2.0 * saidas.mm_por_ton(numeros.pico.e_lm))))
    texto = graficos.ao_longo(eixos, d, T)
    maior, media, empirico, *pontos = eixos.lines
    assert np.array_equal(maior.get_xdata(), a.s) and np.array_equal(maior.get_ydata(), saidas.mm_por_ton(a.maior))
    assert np.array_equal(media.get_ydata(), saidas.mm_por_ton(a.media)) and empirico.get_ydata()[0] == d.conta.alvo.e_lm_mm_ton
    assert [(p.get_xdata()[0], p.get_ydata()[0]) for p in pontos] == [(p.s, saidas.mm_por_ton(p.e_lm)) for p in numeros.pontos]
    assert [x.get_text() for x in eixos.texts] == [str(k) for k in range(1, len(numeros.pontos) + 1)]
    faixa, = eixos.patches
    assert (faixa.get_x(), faixa.get_x() + faixa.get_width()) == pytest.approx((d.conta.dominio.s0_alvo, d.conta.dominio.s1_alvo), rel=1e-12)
    pico = saidas.mm_por_ton(numeros.pico.e_lm)
    assert repr(pico) in exato_de(texto) and repr(pico / d.conta.alvo.e_lm_mm_ton) in exato_de(texto) and eixos.get_ylim()[0] == 0.0


def test_um_alvo_que_e_um_ponto_e_a_perna_cega():
    """No tê o alvo é a emenda, uma linha; e um ponto na perna cega, que não está na linha de centro, diz-se no texto."""
    d = _dados("te")
    pontos = d.gravada.numeros.pontos
    na_cega = tuple(replace(p, na_perna_cega=k == 0) for k, p in enumerate(pontos))
    d, eixos = _dados("te", pontos=na_cega), _eixos()
    texto = graficos.ao_longo(eixos, d, T)
    assert T("ui.graf.cfd.erosao_na_cega", pontos="1") in texto
    assert [x.get_text() for x in eixos.texts] == [str(k) for k in range(2, len(pontos) + 1)]


@pytest.mark.parametrize("desenhar", [graficos.ao_longo, graficos.particulas])
def test_sem_erosao_nenhuma(desenhar):
    eixos = _eixos()
    assert T("ui.cfd.areia.sem_erosao") in desenhar(eixos, _dados(pontos=(), estudo=()), T)


# ---- as partículas ------------------------------------------------------------------------------------------------------------------------------------------
def test_o_pico_com_cada_vez_mais_particulas():
    d, eixos = _dados(), _eixos()
    texto = graficos.particulas(eixos, d, T)
    estudo = d.gravada.numeros.estudo
    barra, = eixos.containers
    linha, _pontas, (hastes,) = barra
    assert linha.get_xdata().tolist() == [a.particulas for a in estudo] and linha.get_ydata().tolist() == [saidas.mm_por_ton(a.pico) for a in estudo]
    for a, haste in zip(estudo, hastes.get_segments()):
        assert haste[:, 1] == pytest.approx([saidas.mm_por_ton(a.pico * (1.0 - a.erro)), saidas.mm_por_ton(a.pico * (1.0 + a.erro))], rel=1e-12)
    faixa, = eixos.patches
    ultimo = saidas.mm_por_ton(estudo[-1].pico)
    assert (faixa.get_y(), faixa.get_y() + faixa.get_height()) == pytest.approx((0.95 * ultimo, 1.05 * ultimo), rel=1e-12)
    assert all(str(a.particulas) in texto and repr(100.0 * a.erro) in exato_de(texto) for a in estudo)


# ---- o estudo de malha --------------------------------------------------------------------------------------------------------------------------------------
def _niveis(picos=(1.00e-6, 0.95e-6, 0.86e-6), erro=0.01) -> tuple[Nivel, ...]:
    return tuple(Nivel(n, h, pico, erro, 1.0, 0.01, True) for n, h, pico in zip((800_000, 237_037, 70_233), (1.0e-4, 1.5e-4, 2.25e-4), picos))


def test_o_estudo_de_malha():
    d, eixos = _dados(niveis=_niveis()), _eixos()
    texto = graficos.malha(eixos, d, T)
    conta = estudo_malha.roache(_niveis())
    picos, incerteza = eixos.containers
    assert picos[0].get_xdata() == pytest.approx([1.0, 1.5, 2.25], rel=1e-4) and picos[0].get_ydata() == pytest.approx([1.0, 0.95, 0.86], rel=1e-12)
    (de, ate), = incerteza[2][0].get_segments()
    assert (de[1], ate[1]) == pytest.approx((1.0 - conta.indice, 1.0 + conta.indice), rel=1e-12)
    estrela, = [x for x in eixos.lines if x.get_marker() == "*"]
    assert (estrela.get_xdata()[0], estrela.get_ydata()[0]) == (0.0, saidas.mm_por_ton(conta.extrapolado))
    assert repr(100.0 * conta.indice) in exato_de(texto) and repr(conta.ordem) in exato_de(texto)


@pytest.mark.parametrize("picos, parecidas", [((1.0e-6, 1.1e-6, 1.05e-6), True), ((1.00e-6, 0.95e-6, 0.86e-6), False)])
def test_sem_a_conta_de_roache_ha_a_dispersao(picos, parecidas):
    """Quando o pico vai e volta, ou quando a primeira célula e as outras crescem de maneiras diferentes, só se diz quanto ele muda."""
    d, eixos = _dados(niveis=_niveis(picos)), _eixos()
    if not parecidas:
        areia = replace(d.conta.entradas.areia, razao_primeira=1.2)
        d = replace(d, conta=replace(d.conta, entradas=replace(d.conta.entradas, areia=areia)))
    texto = graficos.malha(eixos, d, T)
    assert T("ui.cfd.areia.estudo.dispersao", valor=100.0 * estudo_malha.dispersao(_niveis(picos))) in texto
    assert len(eixos.containers) == 1 and not [x for x in eixos.lines if x.get_marker() == "*"] and eixos.get_xlim()[0] == 0.0


def test_o_estudo_pela_metade_no_ruido_e_de_outras_entradas():
    duas = graficos.malha(_eixos(), _dados(niveis=_niveis()[:2]), T)
    assert "95" in exato_de(duas) and T("ui.cfd.areia.estudo.no_ruido") not in duas and len(graficos.do_estudo(_dados(niveis=_niveis()[:2]), T)) == 0
    assert T("ui.cfd.areia.estudo.no_ruido") in graficos.malha(_eixos(), _dados(niveis=_niveis(erro=0.05)), T)
    for d in (_dados(), _dados(niveis=_niveis(), atual=False)):
        eixos = _eixos()
        assert graficos.malha(eixos, d, T) == T("ui.graf.cfd.sem_estudo_malha") and not eixos.axison
