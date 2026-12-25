"""DOS CHOQUES AO MAPA DA EROSÃO (core/cfd/disco_erosao.py, pontos_erosao.py, estudo_particulas.py, resultado_areia.py, erosao_disco.py): a
média num disco da parede contra a conta à força bruta, o erro estatístico contra repetições, os pontos quentes, os avisos e o registro."""
from __future__ import annotations

import json
import math
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from core.cfd import caso_disco, conferencia_erosao, disco_erosao, erosao_disco, erosao_impacto, estudo_particulas, pontos_erosao
from core.cfd import estudo_malha, lancamento, resultado_areia, superficie
from core.cfd.areia_no_fundo import NoFundo
from core.cfd.caso_areia import CasoAreia
from core.cfd.caso_disco import ErroRegistro
from core.cfd.dicionario import ErroFormato
from core.cfd.disco_erosao import Grade, NoDisco
from core.cfd.erosao_disco import ErosaoGravada
from core.cfd.estudo_malha import EstudoMalha, Nivel
from core.cfd.estudo_particulas import Amostra
from core.cfd.impactos import Chegadas, Impactos, Levados
from core.cfd.resultado_areia import NumerosDaErosao
from core.cfd.ricochete import CONSTANTE
from core.dnv import executor
from tests.malha_casos import D, caso
from tests.unit.test_cfd_choques import plano

TOL = 1.0e-12
NINGUEM = Chegadas(np.empty(0, dtype=np.int64), np.empty((0, 3)), np.empty(0))      # nenhum grão chegou ao alvo


# ---- quem está perto -----------------------------------------------------------------------------------------------------------------------
def test_a_grade_acha_os_que_estao_perto():
    r = np.random.default_rng(2)
    pontos, centros = r.random((600, 3)), r.random((80, 3)) * 1.6 - 0.3                 # centros também fora da caixa dos pontos
    i, j, distancia = Grade(pontos, 0.13).perto(centros)
    tudo = np.linalg.norm(centros[:, None] - pontos[None], axis=2)
    esperados = {(a, b) for a, b in zip(*np.nonzero(tudo <= 0.13))}
    assert set(zip(i.tolist(), j.tolist())) == esperados and len(i) == len(esperados) > 100
    assert np.allclose(distancia, tudo[i, j], rtol=TOL)


# ---- a área num disco -----------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("n", [3, 10, 57])
def test_a_area_num_plano_e_a_do_circulo(n):
    """π·r² longe da borda, a metade na borda e um quarto no canto, seja qual for o tamanho das faces."""
    parede, raio = plano(1.0, n), 0.11
    centros = np.array([[0.5, 0.5, 0.0], [0.31, 0.62, 0.0], [0.0, 0.5, 0.0], [1.0, 1.0, 0.0]])
    esperado = math.pi * raio ** 2 * np.array([1.0, 1.0, 0.5, 0.25])
    assert disco_erosao.areas(parede, centros, raio) == pytest.approx(esperado, rel=4.0e-3)


def test_a_area_num_tubo():
    """Num cilindro de raio R, a área a até r de um ponto da parede, por quadratura: {(a, x): 4R²·sen²(a/2) + x² ≤ r²}."""
    res = caso("tubo_reto")
    s, raio = superficie.da_malha(res.malha), 0.1 * D
    onde, _volta = s.lugares
    meio = int(np.argmin(np.abs(onde - res.dominio.linha.comprimento / 2.0)))
    a = np.linspace(0.0, 2.0 * math.asin(raio / D), 20001)
    metade = np.sqrt(np.maximum(raio ** 2 - D ** 2 * np.sin(a / 2.0) ** 2, 0.0))
    area = 4.0 * D / 2.0 * float(((metade[1:] + metade[:-1]) / 2.0 * np.diff(a)).sum())
    assert disco_erosao.areas(s, s.centros[meio:meio + 1], raio)[0] == pytest.approx(area, rel=5.0e-3)


# ---- a erosão num disco ----------------------------------------------------------------------------------------------------------------------
def _choques(n: int, semente: int = 4) -> tuple[Impactos, np.ndarray]:
    """Choques numa parede de 1 m por 1 m, com mais deles em volta de (0.5, 0.5), e o que cada um tira."""
    r = np.random.default_rng(semente)
    lugar = np.where(r.random((n, 1)) < 0.5, r.normal(0.5, 0.06, (n, 2)), r.random((n, 2))).clip(0.0, 0.999)
    posicao = np.column_stack([lugar, np.zeros(n)])
    i = Impactos(np.sort(r.integers(1, n + 1, n)), np.zeros(n, dtype=np.int64), posicao, np.full(n, 20.0), np.full(n, 0.5))
    return i, r.random(n) * 1.0e-6


def test_a_erosao_e_a_dos_choques_no_disco():
    parede, raio, (i, w) = plano(1.0, 20), 0.07, _choques(3000)
    area = disco_erosao.areas(parede, parede.centros, raio)
    m = disco_erosao.medir(parede.centros, np.arange(400), area, raio, i.posicao, w)
    perto = np.linalg.norm(parede.centros[:, None] - i.posicao[None], axis=2) <= raio
    assert np.allclose(m.erosao, (perto * w).sum(axis=1) / area, rtol=1.0e-9) and np.array_equal(m.choques, perto.sum(axis=1))
    vazio = disco_erosao.medir(parede.centros, np.arange(400), area, raio, np.empty((0, 3)), np.empty(0))
    assert not vazio.erosao.any() and not vazio.choques.any()


def test_a_erosao_num_disco_nao_depende_das_faces():
    """No mesmo ponto da parede, com ela partida em 15 ou em 45 faces de lado, o mesmo número; numa face só, o valor é o acaso dela."""
    raio, (i, w) = 0.07, _choques(3000)
    medidos, nas_faces = [], []
    for n in (15, 45):
        parede = plano(1.0, n)
        area = disco_erosao.areas(parede, parede.centros, raio)
        m = disco_erosao.medir(parede.centros, np.arange(n * n), area, raio, i.posicao, w)
        medidos.append(float(m.erosao[np.argmin(np.linalg.norm(parede.centros - [0.5, 0.5, 0.0], axis=1))]))
        qual = (np.floor(i.posicao[:, 0] * n) * n + np.floor(i.posicao[:, 1] * n)).astype(np.int64)
        nas_faces.append(float((np.bincount(qual, w, n * n) * n * n).max()))
    assert medidos[0] == pytest.approx(medidos[1], rel=6.0e-3) and nas_faces[1] > 1.2 * nas_faces[0]


def test_o_erro_estatistico_e_o_de_repetir_a_conta():
    """400 contas sorteadas de 4000 partículas, cada uma com até 3 choques no disco: o desvio padrão entre elas é o que uma só estima."""
    r, n = np.random.default_rng(9), 4000
    somas, estimados = [], []
    for _ in range(400):
        batidas = r.integers(0, 4, n) * (r.random(n) < 0.05)
        particula = np.repeat(np.arange(1, n + 1), batidas)
        w = r.exponential(1.0, len(particula))
        somas.append(w.sum())
        estimados.append(disco_erosao.desvio(particula, w, n))
    assert np.mean(estimados) == pytest.approx(np.std(somas), rel=0.1)
    # contar cada choque como um acaso à parte daria menos
    assert math.sqrt((w ** 2).sum()) < 0.9 * np.mean(estimados)
    assert disco_erosao.desvio(np.array([3]), np.array([2.0]), 1) == 0.0


# ---- os pontos quentes -----------------------------------------------------------------------------------------------------------------------
def _medida(parede, onde: dict[int, float]) -> NoDisco:
    e = np.zeros(len(parede))
    e[list(onde)] = list(onde.values())
    return NoDisco(np.arange(len(parede)), e, np.zeros(len(parede), dtype=np.int64))


def test_os_pontos_quentes_sao_os_maiores_em_volta():
    """Numa parede de 10 × 10 faces de 0.1 m, a face (a, b) é a 10·a + b."""
    parede = plano(1.0, 10)
    # 55 é o maior; 56 está a 0.1 dele, 57 a 0.2, 90 longe; 9 não chega a um décimo do maior
    m = _medida(parede, {55: 10.0, 56: 9.0, 57: 8.0, 90: 3.0, 9: 0.9})
    assert pontos_erosao.achar(parede, m, 0.15) == [55, 90], "57 perde para 56, que perde para 55"
    assert pontos_erosao.achar(parede, m, 0.05) == [55, 56, 57, 90]
    assert pontos_erosao.achar(parede, _medida(parede, {}), 0.15) == []
    # no empate vale a primeira; e nunca passam de cinco
    assert pontos_erosao.achar(parede, _medida(parede, {55: 2.0, 56: 2.0}), 0.15) == [55]
    assert pontos_erosao.achar(parede, _medida(parede, {k: 50.0 + k for k in (0, 5, 40, 45, 80, 85, 99)}), 0.15) == [99, 85, 80, 45, 40]


def test_o_que_se_diz_de_um_ponto():
    """Três partículas no disco: a 1.ª bate duas vezes. O ângulo e a velocidade são as médias pesadas pelo que cada choque tirou."""
    parede, raio = plano(1.0, 1), 0.2
    parede.__dict__["lugares"] = (np.array([1.25]), np.array([math.pi / 2.0]))                   # o plano não tem malha que os diga
    parede.__dict__["na_perna_cega"] = np.array([False])
    lugar = np.array([[0.5, 0.5, 0.0], [0.6, 0.5, 0.0], [0.5, 0.4, 0.0], [0.5, 0.5, 0.0], [0.9, 0.9, 0.0]])
    i = Impactos(np.array([1, 1, 2, 3, 3]), np.zeros(5, dtype=np.int64), lugar, np.array([10.0, 20.0, 30.0, 40.0, 99.0]),
                 np.radians([10.0, 20.0, 30.0, 40.0, 90.0]))
    w = np.array([1.0, 2.0, 3.0, 4.0, 50.0])
    area = disco_erosao.areas(parede, parede.centros, raio)
    m = disco_erosao.medir(parede.centros, np.array([0]), area, raio, lugar, w)
    p = pontos_erosao.descrever(parede, m, area, raio, 0, i, w, np.array([False, True, False, False, True]), 100)
    assert p.e_lm == pytest.approx(10.0 / (math.pi * raio ** 2), rel=4.0e-3) and p.choques == 4
    assert p.angulo == pytest.approx((10.0 + 40.0 + 90.0 + 160.0) / 10.0, rel=TOL) and p.velocidade == pytest.approx(30.0, rel=TOL)
    assert p.primeiros == pytest.approx(0.8, rel=TOL) and p.maior == pytest.approx(0.4, rel=TOL)
    assert p.erro == pytest.approx(math.sqrt(9.0 + 9.0 + 16.0 - 100.0 / 100.0) / 10.0, rel=TOL)
    assert (p.s, p.volta, p.no_alvo, p.na_perna_cega) == (1.25, 90.0, True, False) and p.lugar == (0.5, 0.5, 0.0)


# ---- o estudo de partículas --------------------------------------------------------------------------------------------------------------------
def test_o_pico_com_partes_das_particulas():
    """Cada parte é o começo da sequência, e o que cada partícula tira cresce na conta: o mesmo que lançar só aquelas."""
    parede, raio, (i, tira) = plano(1.0, 12), 0.1, _choques(6400)
    area = disco_erosao.areas(parede, parede.centros, raio)
    estudo = estudo_particulas.estudar(i, tira, parede, area, raio, 6400)
    assert [a.particulas for a in estudo] == [200, 400, 800, 1600, 3200, 6400]
    for a in estudo:
        so = i.particula <= a.particulas
        w = tira[so] * 6400 / a.particulas
        m = disco_erosao.medir(parede.centros, np.arange(144), area, raio, i.posicao[so], w)
        assert a.pico == pytest.approx(m.erosao.max(), rel=TOL)
        perto = np.linalg.norm(i.posicao[so] - parede.centros[m.erosao.argmax()], axis=1) <= raio
        assert a.erro == pytest.approx(disco_erosao.desvio(i.particula[so][perto], w[perto], a.particulas) / w[perto].sum(), rel=TOL)
    # uma parte em que nada bateu não aparece
    tarde = replace(i, particula=i.particula + 6400)
    assert [a.particulas for a in estudo_particulas.estudar(tarde, tira, parede, area, raio, 12800)] == [12800]


@pytest.mark.parametrize("estudo, sim", [
    ((Amostra(50, 1.0, 0.07), Amostra(100, 1.0, 0.05)), True), ((Amostra(50, 1.0, 0.07), Amostra(100, 1.0, 0.0501)), False),
    ((Amostra(50, 1.099, 0.07), Amostra(100, 1.0, 0.03)), True), ((Amostra(50, 1.101, 0.07), Amostra(100, 1.0, 0.03)), False),
    ((Amostra(50, 0.899, 0.07), Amostra(100, 1.0, 0.03)), False), ((Amostra(100, 1.0, 0.01),), False), ((), False)])
def test_quando_o_pico_assentou(estudo, sim):
    assert estudo_particulas.assentou(estudo, 5.0) is sim


# ---- o resultado inteiro -------------------------------------------------------------------------------------------------------------------------
def _na_curva(res, n: int = 5000, semente: int = 8) -> tuple[superficie.Superficie, Levados]:
    """Choques sorteados nas faces da curva, com a mesma velocidade, mais deles no lado de fora."""
    s, r = superficie.da_malha(res.malha), np.random.default_rng(semente)
    onde, volta = s.lugares
    chance = np.where(s.no_alvo, np.exp(-((onde - onde[s.no_alvo].mean()) / D) ** 2 - volta ** 2), 0.01) * s.areas
    face = r.choice(len(s), n, p=chance / chance.sum())
    return s, Levados(Impactos(np.sort(r.integers(1, n + 1, n)), face, s.centros[face], np.full(n, 25.0), np.full(n, 0.4)), NINGUEM)


def test_a_medida_inteira():
    res = caso("curva")
    s, levados = _na_curva(res)
    i = levados.choques
    raio = resultado_areia.raio_do_disco(res)
    assert raio == pytest.approx(0.05 * D, rel=TOL)
    area = disco_erosao.areas(s, s.centros, raio)
    n, mapa = resultado_areia.medir(res, s, area, levados, 5000, 3)
    w = erosao_impacto.calcular(i, erosao_impacto.resposta(res.caso), 5000)
    assert (n.lancadas, n.dentro, n.impactos) == (5000, 3, 5000) and 1 <= len(n.pontos) <= 5
    assert n.pico.e_lm == mapa.no_disco.max() and s.centros[mapa.no_disco.argmax()].tolist() == list(n.pico.lugar)
    assert all(a.e_lm >= b.e_lm >= 0.1 * n.pico.e_lm for a, b in zip(n.pontos, n.pontos[1:]))
    longe = [np.linalg.norm(np.subtract(a.lugar, b.lugar)) for k, a in enumerate(n.pontos) for b in n.pontos[:k]]
    assert all(x > 0.5 * D for x in longe)
    # a média é a perda em toda a parede-alvo sobre a área dela, e o mapa por face soma o que os choques tiraram
    assert n.media_alvo == pytest.approx(w[s.no_alvo[i.face]].sum() / s.areas[s.no_alvo].sum(), rel=TOL)
    assert (mapa.na_face * s.areas).sum() == pytest.approx(w.sum(), rel=TOL)
    assert n.estudo[-1].pico == n.pico.e_lm and n.estudo[-1].erro == pytest.approx(n.pico.erro, rel=1.0e-9)
    # ao longo da linha: o maior e a média em volta de cada estação, os dois do disco; a média nunca passa do maior
    a = resultado_areia.ao_longo(s, mapa)
    assert a.maior.max() == n.pico.e_lm and (a.maior >= 0.0).all() and len(a.s) == sum(t.n_ao_longo for t in res.malha.tubos)
    lado = res.malha.secao.n_volta
    k = int(np.argmax(a.media))
    faces = slice(k * lado, (k + 1) * lado)
    assert a.media[k] == pytest.approx((mapa.no_disco[faces] * s.areas[faces]).sum() / s.areas[faces].sum(), rel=TOL)
    assert (a.media <= a.maior * (1.0 + 1e-12)).all()
    assert a.s[k] == pytest.approx(s.lugares[0][faces].mean(), rel=1.0e-3)


def test_sem_choque_nenhum_nao_ha_pico():
    res = caso("curva")
    s = superficie.da_malha(res.malha)
    nada = Impactos(np.empty(0, dtype=np.int64), np.empty(0, dtype=np.int64), np.empty((0, 3)), np.empty(0), np.empty(0))
    raio = resultado_areia.raio_do_disco(res)
    n, mapa = resultado_areia.medir(res, s, disco_erosao.areas(s, s.centros, raio), Levados(nada, NINGUEM), 100, 0)
    assert n.pico is None and n.pontos == n.estudo == () and n.media_alvo == 0.0 and not mapa.no_disco.any()
    assert resultado_areia.avisos(n, res.entradas.areia, True, resultado_areia.carga(res.caso)) == []


def test_as_perdas_nas_unidades_do_programa():
    """E_L,m = 5e-7 m/kg: 0.5 mm/ton; com 0.1 ton/ano, 0.05 mm/ano; com 20 ton, 10 mm."""
    c = replace(caso("curva").caso, unidade_areia="ton_ano", carga_areia=0.1, massa_total_ton=20.0)
    p = resultado_areia.perda(5.0e-7, c)
    assert p.mm_ton == pytest.approx(0.5, rel=TOL) and p.mm_ano == pytest.approx(0.05, rel=1.0e-9) and p.mm == pytest.approx(10.0, rel=TOL)
    assert resultado_areia.perda(5.0e-7, replace(c, massa_total_ton=None)).mm is None
    # a mesma conversão da análise de baixo: a razão entre mm/ano e mm/ton é a dela
    r = executor.calcular(c)
    assert p.mm_ano / p.mm_ton == pytest.approx(r.e_ly_mm_ano / r.e_lm_mm_ton, rel=1.0e-9)


# ---- os avisos ---------------------------------------------------------------------------------------------------------------------------------------
def _numeros(**mudancas) -> NumerosDaErosao:
    ponto = {"primeiros": 0.8, "no_alvo": True, **{c: mudancas.pop(c) for c in ("primeiros", "no_alvo", "parte") if c in mudancas}}
    p = pontos_erosao.PontoErosao(1.0e-7, 0.03, 900, 1.5, 0.0, (0.0, 0.0, 0.0), na_perna_cega=False, angulo=20.0, velocidade=25.0, maior=0.01,
                                  **ponto)
    base = {"lancadas": 100_000, "dentro": 0, "impactos": 90_000, "media_alvo": 1.0e-8, "fundo": NoFundo(0.1, 9.0, 29.0), "pontos": (p,),
            "estudo": (Amostra(50_000, 1.02e-7, 0.04), Amostra(100_000, 1.0e-7, 0.03))}
    return NumerosDaErosao(**{**base, **mudancas})


@pytest.mark.parametrize("numeros, areia, inteiro, chaves", [
    ({}, {}, True, []), ({}, {}, False, ["areia_escoamento"]), ({"dentro": 100}, {}, True, []), ({"dentro": 101}, {}, True, ["areia_dentro"]),
    ({}, {"erro_pct": 2.0}, True, ["areia_nao_assentou"]), ({"primeiros": 0.5}, {}, True, []),
    # a faixa que a referência de cálculo recomenda é a das restituições constantes; os modelos medidos não as usam
    ({}, {"ricochete": CONSTANTE, "e_normal": 0.8}, True, []), ({}, {"ricochete": CONSTANTE, "e_normal": 0.9}, True, []),
    ({}, {"ricochete": CONSTANTE, "e_normal": 0.91}, True, ["restituicao"]),
    ({}, {"ricochete": CONSTANTE, "e_paralela": 0.99}, True, ["restituicao"]), ({}, {"e_normal": 0.1, "e_paralela": 0.1}, True, []),
    ({"primeiros": 0.49}, {}, True, ["ricochetes"]), ({"no_alvo": False}, {}, True, ["pico_fora"]),
    # a carcaça exata vai pelo corte inteiro, com a mesma malha: fora do alvo, o que não conta é outra coisa
    ({"no_alvo": False, "parte": "gancho"}, {}, True, ["pico_fora_na_tira"]), ({"parte": "gancho"}, {}, True, []),
    ({"fundo": NoFundo(0.5, 9.0, 29.0)}, {}, True, []), ({"fundo": NoFundo(0.501, 9.0, 29.0)}, {}, True, ["areia_no_fundo"]),
    # o do fundo já diz o que o outro diria; e ele sai mesmo sem erosão nenhuma, que é o que dá a areia que só escorrega
    ({"fundo": NoFundo(0.501, 9.0, 29.0), "primeiros": 0.0}, {}, True, ["areia_no_fundo"]),
    ({"pontos": (), "estudo": (), "fundo": NoFundo(0.9, 9.0, 29.0)}, {}, True, ["areia_no_fundo"]), ({"pontos": (), "estudo": ()}, {}, True, [])])
def test_os_avisos_da_areia(numeros, areia, inteiro, chaves):
    saida = resultado_areia.avisos(_numeros(**numeros), CasoAreia(**areia), inteiro, 0.1)
    assert [a.chave.removeprefix("aviso.cfd.") for a in saida] == chaves
    if chaves == ["areia_no_fundo"]:
        assert saida[0].params == {"parte": pytest.approx(100.0 * numeros["fundo"].parte), "v": 9.0, "u": 29.0}


def test_a_areia_demais_para_o_fluido():
    """O aviso sai acima de 0.1 kg de areia por kg de fluido, com a porcentagem, e só quando há um pico. A carga refeita à mão: 97 g/s de areia
    em ar de 1.2 kg/m³ a 30 m/s num tubo de 0.128 m."""
    c = replace(caso("curva").caso, modo_fluido="velocidades", d=0.128, v_ls=0.0, v_gs=30.0, rho_g=1.2, mu_g=1.5e-5, unidade_areia="g_s",
                carga_areia=97.0)
    carga = 0.097 / (1.2 * 30.0 * math.pi * 0.128**2 / 4.0)
    assert resultado_areia.carga(c) == pytest.approx(carga, rel=TOL)
    aviso, = resultado_areia.avisos(_numeros(), CasoAreia(), True, carga)
    assert aviso.chave == "aviso.cfd.areia_carga" and aviso.params["parte"] == pytest.approx(20.94, abs=0.01)
    assert resultado_areia.avisos(_numeros(pontos=(), estudo=()), CasoAreia(), True, carga) == []
    # e a de uma erosão gravada é a da análise de erosão que está por baixo dela
    res = caso("curva")
    chaves = [[a.chave for a in conferencia_erosao.avisos(replace(res, caso=da_base), SimpleNamespace(fim=caso_disco.CONVERGIU), GRAVADA)]
              for da_base in (res.caso, c)]
    assert "aviso.cfd.areia_carga" not in chaves[0] and "aviso.cfd.areia_carga" in chaves[1]


# ---- o registro ----------------------------------------------------------------------------------------------------------------------------------------
NIVEL = Nivel(1000, 1.0e-4, 1.0e-7, 0.03, 1.5, 0.012, True)
GRAVADA = ErosaoGravada(("2026-12-23T10:00:00+00:00", 500), "a" * 64, "b" * 64, "o solver", "2026-12-23T11:00:00+00:00", erosao_disco.ASSENTOU, 2,
                        100_000, 3, 5.0, _numeros(), EstudoMalha("c" * 64, (NIVEL, replace(NIVEL, celulas=300, inteiro=False))))


@pytest.mark.parametrize("gravada", [GRAVADA, replace(GRAVADA, estudo=None), replace(GRAVADA, numeros=_numeros(pontos=(), estudo=())),
                                     replace(GRAVADA, fim=caso_disco.INTERROMPIDO, numeros=None)])
def test_o_registro_vai_e_volta(tmp_path, gravada):
    assert erosao_disco.ler(tmp_path) is None
    erosao_disco.escrever(tmp_path, gravada)
    assert erosao_disco.ler(tmp_path) == gravada
    assert sorted(p.name for p in (tmp_path / "erosao").iterdir()) == ["erosao.json"]


@pytest.mark.parametrize("mudar", [
    lambda b: b.pop("fim"), lambda b: b.update(fim="outro"), lambda b: b.update(formato=2), lambda b: b.update(rodadas=1.5),
    lambda b: b.update(numeros=None), lambda b: b.update(fim="interrompido"), lambda b: b.update(criada="2026-12-23T11:00:00"),
    lambda b: b["escoamento"].append(1), lambda b: b["numeros"].pop("media_alvo"), lambda b: b["numeros"]["pontos"][0].update(no_alvo=1),
    lambda b: b["numeros"]["pontos"][0].update(outra=1.0), lambda b: b["numeros"]["pontos"][0].update(lugar=[1.0, 2.0]),
    lambda b: b["numeros"]["estudo"][0].update(pico="x"), lambda b: b["estudo_malha"].update(niveis=[]),
    lambda b: b["estudo_malha"]["niveis"][0].update(inteiro="sim"), lambda b: b["estudo_malha"]["niveis"][0].update(pico=0.0)])
def test_um_registro_estragado_se_recusa(tmp_path, mudar):
    erosao_disco.escrever(tmp_path, GRAVADA)
    arquivo = tmp_path / "erosao/erosao.json"
    bruto = json.loads(arquivo.read_text("utf-8"))
    mudar(bruto)
    arquivo.write_text(json.dumps(bruto), "utf-8")
    with pytest.raises(ErroRegistro):
        erosao_disco.ler(tmp_path)


@pytest.mark.parametrize("corpo", [b"", b"[]", b"\xff\xfe", b'{"formato": NaN}'])
def test_o_que_nao_e_um_registro(tmp_path, corpo):
    (tmp_path / "erosao").mkdir()
    (tmp_path / "erosao/erosao.json").write_bytes(corpo)
    with pytest.raises(ErroRegistro):
        erosao_disco.ler(tmp_path)


def test_o_mapa_vai_e_volta(tmp_path):
    mapa, arquivo = resultado_areia.MapaErosao(np.arange(5.0), np.arange(5.0) * 2.0, np.arange(5)), tmp_path / "mapa.npz"
    resultado_areia.gravar(arquivo, mapa)
    lido = resultado_areia.ler(arquivo, 5)
    assert all(np.array_equal(getattr(lido, c), getattr(mapa, c)) for c in ("no_disco", "na_face", "choques"))
    with pytest.raises(ErroFormato, match="outra malha"):
        resultado_areia.ler(arquivo, 6)
    arquivo.write_bytes(arquivo.read_bytes()[:50])
    with pytest.raises(ErroFormato):
        resultado_areia.ler(arquivo, 5)


# ---- de que análise ele é ----------------------------------------------------------------------------------------------------------------------------------
def test_a_impressao_da_medida():
    """O material e o disco pedem outra medida, dos mesmos choques; a areia por onde passa, não."""
    res = caso("curva")
    ref = resultado_areia.impressao(res)
    com = lambda **m: resultado_areia.impressao(replace(res, caso=replace(res.caso, **m)))      # noqa: E731
    assert com(material="aluminio") != ref and com(agente="barita") != ref
    assert com(d_p_um=100.0) == ref == com(carga_areia=9.0)
    outro_disco = replace(res, entradas=replace(res.entradas, areia=CasoAreia(disco_d=0.2)))
    assert resultado_areia.impressao(outro_disco) != ref


def test_o_estudo_de_malha_e_o_destas_entradas():
    res = caso("curva")
    dele = estudo_malha.impressao(lancamento.impressao(res), resultado_areia.impressao(res), res.entradas)
    g = replace(GRAVADA, estudo=EstudoMalha(dele, (NIVEL,)))
    assert conferencia_erosao.estudo_atual(res, g) and not conferencia_erosao.estudo_atual(res, GRAVADA)
    assert not conferencia_erosao.estudo_atual(res, replace(g, estudo=None))
    outra = replace(res, entradas=replace(res.entradas, areia=CasoAreia(razao_malha=2.0)))
    assert not conferencia_erosao.estudo_atual(outra, g)
    assert conferencia_erosao.celula_do_grao(res) == pytest.approx(res.malha.secao.h1 / 280.0e-6, rel=TOL)


def test_o_registro_e_as_pastas_tem_nomes_do_programa():
    assert erosao_disco.choques(Path("x"), 3) == Path("x/erosao/choques3.npz")
