"""A CARCAÇA EXATA NA MALHA (core/cfd/carcaca/) contra a geometria feita à parte: a linha molhada da tira contra a do desenho dela
(core/geometria/camadas/tira.py), o círculo que cabe no vão e a distância à linha contra uma busca ponto a ponto, o passo que muda ao longo do duto contra a
integral somada, a folga de uma curva contra a conta à mão, os pontos da malha na hélice exata, o volume, a área e a qualidade das células. E o que não
tem malha diz por quê."""
from __future__ import annotations

import json
import math
from dataclasses import replace

import numpy as np
import pytest

from core.cfd import caso_carcaca, caso_cfd, decomposicao, dominio, faces_parede, ordem_celulas, partida, qualidade, superficie
from core.cfd.carcaca import linha, molde, vao
from core.cfd.carcaca.enrolado import FAIXA, FECHO, TAMPA, VAO
from core.cfd.carcaca.passo import Passo
from core.cfd.caso_carcaca import CasoCarcaca
from core.cfd.caso_cfd import CasoCFD
from core.cfd.livre import medidas
from core.cfd.malha_bloco import ENTRADA, PAREDE, PAREDE_ALVO, SAIDA
from core.dnv import executor
from core.dnv.avisos import ErroEntrada
from core.geometria.camadas import tira
from core.geometria.camadas.medidas import medir
from tests.carcaca_util import MM, RC, Helice, R
from tests.malha_casos import ALTURA_DA_TIRA, DUTO, TIRA, carcaca

FORMAS = {"como_e": {}, "a_esquerda": {"sentido": "esquerda"}, "alma_de_frente": {"frente": "alma"},
          "alma_e_esquerda": {"frente": "alma", "sentido": "esquerda"}, "duas_entradas": {"entradas": 2}, "alma_radial": {"angulo_alma": 90.0},
          "larga": {"passo": 16.0, "largura": 60.0, "folga": 5.0, "folga_min": 3.9, "folga_max": 6.2}}


@pytest.fixture(scope="module")
def contas():
    return {nome: carcaca(tira=muda) for nome, muda in FORMAS.items()}


@pytest.fixture(scope="module")
def uma(contas):
    return contas["como_e"].malha


def _perfil(**muda) -> tira.Perfil:
    return medir(replace(TIRA, **muda), DUTO.d / MM, ALTURA_DA_TIRA, 1).perfil


# ---- a linha que o fluido molha ----------------------------------------------------------------------------------------------------------------------------
def _amostra(trechos: linha.Linha, n: int = 40001) -> np.ndarray:
    return trechos.em(np.linspace(0.0, trechos.comprimento, n))[0]


@pytest.mark.parametrize("muda", [{}, {"angulo_alma": 90.0}, {"r_alma": 0.0, "r_fundo": 0.0}, {"r_gancho": 0.9}],
                         ids=["como_e", "radial", "viva", "gancho_todo"])
def test_a_linha_molhada_e_a_do_desenho_da_tira(muda):
    """O polígono do desenho tem os vértices nela; e as partes têm o comprimento das fórmulas do perfil."""
    perf = _perfil(**muda)
    m = linha.molhada(perf, 1.0e-7)                                                    # o do desenho vai até onde o gancho encosta
    do_desenho = tira.molhado(perf)
    # o desenho começa no lado do gancho, e acaba no da tira seguinte: um passo adiante
    for ponto in do_desenho:
        aqui = min(float(m.linha.pe(ponto[None])[0][0]), float(m.linha.pe(ponto[None] - [perf.p, 0.0])[0][0]))
        assert aqui < 2.0e-7                                                           # o do bico, que a linha não tem
    face = m.fim_do_gancho + perf.reto
    assert m.fim_do_gancho == pytest.approx(perf.raio_gancho * (math.pi - 1.0e-7) + perf.lado, rel=1.0e-14)
    assert m.fim_da_alma == pytest.approx(face + perf.raio_alma * perf.phi + perf.alma, rel=1.0e-14)
    assert m.comeco_do_fundo == pytest.approx(m.fim_da_alma + perf.raio_fundo * perf.phi, rel=1.0e-14)
    # sem saltos, e com as normais unitárias, para o fluido: na face de dentro ele está em y < 0
    s = np.linspace(0.0, m.linha.comprimento, 20001)
    pontos, normais = m.linha.em(s)
    assert np.linalg.norm(np.diff(pontos, axis=0), axis=1).max() <= s[1] * (1.0 + 1.0e-9)
    assert np.hypot(*normais.T) == pytest.approx(1.0, abs=1.0e-14)
    anda = np.gradient(pontos, axis=0)
    quais = np.linalg.norm(anda, axis=1) > 0.999 * s[1]                               # fora das quinas vivas
    assert np.abs((anda * normais).sum(axis=1)[quais]).max() < 1.0e-3 * s[1]
    (_ponto,), (normal,) = m.linha.em(m.fim_do_gancho + perf.reto / 2.0)
    assert normal == pytest.approx([0.0, -1.0], abs=1.0e-14)


def test_a_distancia_a_linha():
    m = linha.molhada(_perfil(), math.radians(30.0))
    muitos = _amostra(m.linha)
    pontos = np.random.default_rng(1).uniform([-3.0, -3.0], [14.0, 5.0], (400, 2))
    d, normal = m.linha.distancia(pontos)
    perto = np.sqrt(((pontos[:, None] - muitos[None]) ** 2).sum(axis=2))
    a_mais = perto.min(axis=1) - np.abs(d)                                            # entre dois pontos da busca, a linha passa mais perto
    assert a_mais.min() > -1.0e-12 and np.all(a_mais < (m.linha.comprimento / 80000.0) ** 2 * (1.0 / np.abs(d) + 1.0 / m.perfil.raio_fundo) + 1.0e-12)
    assert m.linha.pe(pontos)[0] == pytest.approx(np.abs(d), abs=1.0e-14)
    # andando da linha para o ponto: pela normal, salvo nos que estão além de uma ponta dela
    pe = muitos[perto.argmin(axis=1)]
    dentro = (perto.argmin(axis=1) > 0) & (perto.argmin(axis=1) < len(muitos) - 1) & (np.abs(d) > 0.05)
    assert dentro.sum() > 250 and np.abs((pontos - pe - d[:, None] * normal)[dentro]).max() < 2.0e-3


def test_a_parte_de_cada_ponto():
    perf = _perfil()
    m = linha.molhada(perf, math.radians(30.0))
    meio_da_alma = m.linha.em(m.comeco_das_partes[2] + perf.alma / 2.0)[0][0]
    pontos = np.array([[0.0, perf.profundidade / 2.0], [perf.raio_gancho + perf.reto / 2.0, 0.0], meio_da_alma, [perf.p, perf.profundidade / 2.0],
                       [perf.p - 0.2, perf.profundidade], m.linha.em(m.comeco_das_partes[1] + 0.5 * perf.raio_alma * perf.phi)[0][0]])
    assert [linha.PARTES[i] for i in m.parte(pontos)] == ["gancho", "face", "alma", "gancho", "fundo", "dobra"]


# ---- o vão -------------------------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("muda", [{}, {"angulo_alma": 90.0}, {"folga": 5.0, "folga_max": 5.5, "passo": 13.0}])
def test_a_boca_e_o_canto_do_bico(muda):
    """O círculo da boca toca as duas tiras sem atravessar nenhuma, e as tangentes nos dois pontos fazem 60°."""
    m = linha.molhada(_perfil(**muda), math.radians(30.0))
    v, passo = vao.medir(m), np.array([m.perfil.p, 0.0])
    muitos = _amostra(m.linha)
    for s_gancho, s_outro in ((v.s_b, v.s_a), (v.s_gancho, v.s_fundo)):
        t = vao.tocar(m.linha, m.perfil.p, s_gancho, m.fim_do_gancho + m.perfil.reto / 2.0)
        (b,), (n,) = m.linha.em(s_gancho)
        (a,), (outra,) = m.linha.em(s_outro)
        centro = b + passo + t.raio * n
        assert math.dist(centro, a) == pytest.approx(t.raio, rel=1.0e-9) and centro == pytest.approx(a + t.raio * outra, abs=1.0e-9)
        livre = min(float(np.linalg.norm(muitos - centro, axis=1).min()), float(np.linalg.norm(muitos + passo - centro, axis=1).min()))
        assert livre == pytest.approx(t.raio, abs=1.0e-6)
        assert t.abertura == pytest.approx(math.pi - math.acos(float(n @ outra)), abs=1.0e-9) and t.abertura <= vao.ABRE
    assert vao.tocar(m.linha, m.perfil.p, v.s_b, m.fim_do_gancho).abertura == pytest.approx(math.radians(60.0), abs=1.0e-9)
    assert v.raio == pytest.approx(vao.tocar(m.linha, m.perfil.p, v.s_gancho, m.fim_do_gancho).raio, rel=1.0e-12)


def _area(polilinha: np.ndarray) -> float:
    x, y = polilinha.T
    return abs(0.5 * float((x * np.roll(y, -1) - y * np.roll(x, -1)).sum()))


def _do_molde(m: molde.Molde) -> tuple[float, float]:
    """(a área dos quadriláteros do vão, a do lugar dele entre as linhas exatas) [mm²]."""
    v, r, passo = m.vao, m.recheio, np.array([m.vao.molhada.perfil.p, 0.0])
    areas = molde.areas(r.nos, r.quadrilateros)
    assert areas.min() > 0.0
    exata = v.molhada.linha
    volta = np.concatenate([exata.em(np.linspace(v.s_a, exata.comprimento, 20001))[0], exata.em(np.linspace(0.0, v.s_b, 20001))[0] + passo, m.moldura[-1],
                            m.moldura[m.n_faixa:-1, -1][::-1], m.moldura[m.n_faixa, :-1][::-1]])
    return float(areas.sum()), _area(volta)


@pytest.mark.parametrize("nome", FORMAS)
def test_o_molde_enche_o_vao(contas, nome):
    """Os quadriláteros cobrem o vão entre as linhas exatas; o que falta é o que as cordas cortam nos arcos, e cai com o quadrado do lado das faces."""
    grosso = contas[nome].malha.enrolado.molde
    da_malha, exata = _do_molde(grosso)
    assert da_malha == pytest.approx(exata, rel=0.02)
    lado = math.radians(5.0) * grosso.vao.molhada.perfil.raio_gancho
    fino = molde.desenhar(grosso.vao, grosso.alturas, molde.contar(grosso.vao, float(grosso.alturas[-1]), lado))
    do_fino, exata = _do_molde(fino)
    assert do_fino == pytest.approx(exata, rel=5.0e-4)
    # em cima da tira, as camadas são paralelas à parede exata, e a parede está nela
    m, exata = grosso, grosso.vao.molhada.linha
    for fileira, altura in enumerate(m.alturas):
        d, _n = exata.distancia(m.moldura[:m.n_faixa + 1, fileira])
        assert d == pytest.approx(altura, abs=1.0e-12)
    seguinte = exata.pe(m.recheio.nos - [m.vao.molhada.perfil.p, 0.0])[0]
    lados = (m.recheio.parede[:, 1, None] + np.array([0, 1])) % 4
    na_parede = np.unique(m.recheio.quadrilateros[m.recheio.parede[:, 0, None], lados][m.recheio.pedaco == molde.TIRA])
    assert np.minimum(exata.pe(m.recheio.nos)[0], seguinte)[na_parede].max() < 1.0e-12


# ---- o passo ao longo do duto ------------------------------------------------------------------------------------------------------------------------------
def test_o_passo_que_muda():
    """N(s) contra a soma de 1/P em pedaços pequenos, e o inverso dela; fora da tabela o passo é o das pontas."""
    p = Passo(10.0, 2, 55.0, ((0.1, 10.0), (0.25, 10.6), (0.4, 9.7)))
    s = np.linspace(-0.05, 0.5, 220001)
    meio = (s[1:] + s[:-1]) / 2.0
    na_mao = np.interp(meio, [0.1, 0.25, 0.4], [0.0100, 0.0106, 0.0097])
    somado = np.concatenate([[0.0], np.cumsum(np.diff(s) / na_mao)])
    n = p.tiras(s)
    assert n - n[0] == pytest.approx(somado, rel=1.0e-9, abs=1.0e-9)
    assert p.s(n) == pytest.approx(s, abs=1.0e-14)
    assert p.em(np.array([0.0, 0.175, 0.9])) == pytest.approx([0.0100, 0.0103, 0.0097], rel=1.0e-14)
    avanco, em_volta = 2 * 0.0103, math.pi * 0.055
    assert float(p.seno(0.175)) == pytest.approx(math.sin(math.atan2(em_volta, avanco)), rel=1.0e-14)
    um = Passo(10.0, 1, 55.0)
    assert float(um.tiras(0.35) - um.tiras(0.05)) == pytest.approx(30.0, rel=1.0e-12) and float(um.s(um.tiras(0.123))) == pytest.approx(0.123, rel=1.0e-14)


# ---- a malha -----------------------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nome", FORMAS)
def test_a_malha_fecha_e_tem_qualidade(contas, nome):
    malha = contas[nome].malha
    vista = malha.poliedros
    assert vista.volumes.min() > 0.0 and medidas.nao_ortogonalidade(vista).max() < 60.0 < qualidade.NAO_ORTOGONAL_MAXIMO
    assert medidas.distorcao(vista).max() < 2.0 < qualidade.DISTORCAO_MAXIMA
    assert np.abs(vista.areas[vista.n_dentro:].sum(axis=0)).max() < 1.0e-16
    de_fora = np.zeros((malha.n_celulas, 3))                                          # cada célula fecha
    np.add.at(de_fora, vista.dona, vista.areas)
    np.add.at(de_fora, vista.vizinha, -vista.areas[:vista.n_dentro])
    assert np.abs(de_fora).max() < 1.0e-17
    assert len(vista.areas) - vista.n_dentro == sum(malha.n_faces_parede[r] for r in (PAREDE, PAREDE_ALVO, ENTRADA, SAIDA))
    assert malha.n_celulas == len(malha.celulas) and np.array_equal(np.unique(malha.celulas), np.arange(malha.n_pontos))


@pytest.mark.parametrize("nome", FORMAS)
def test_os_pontos_da_parede_estao_na_helice_exata(contas, nome):
    """Na curva, cada canto das faces das tiras desenrola-se à parte: o lugar da tira dele na hélice, o plano dela e o corte."""
    exata = Helice(contas[nome].malha, replace(TIRA, **FORMAS[nome]))
    pontos = exata.da_parede()[::5]
    assert len(pontos) > 1000 and exata.distancia(pontos, com_o_fundo=True).max() < 1.0e-6


def _fora(malha) -> float:
    """O ângulo em volta do tubo do lado de fora da curva."""
    meio = (malha.dominio.s0_alvo + malha.dominio.s1_alvo) / 2.0
    _c, _t, e1, e2 = (np.array(v) for v in malha.tubo_da_carcaca.varredura.em(meio))
    n = -np.array(malha.dominio.linha.normal(meio))
    return math.atan2(float(n @ e2), float(n @ e1))


@pytest.mark.parametrize("nome", FORMAS)
def test_a_folga_abre_no_extradorso_e_fecha_no_intradorso(contas, nome):
    """À mão: de uma tira à seguinte o duto vira P/RC, e a face de dentro anda a mais ou a menos P·R/RC, medido no corte com o seno da hélice."""
    malha, forma = contas[nome].malha, replace(TIRA, **FORMAS[nome])
    em_volta = math.pi * (DUTO.d / MM + ALTURA_DA_TIRA)
    seno = em_volta / math.hypot(em_volta, forma.entradas * forma.passo)
    muda = forma.passo * R / RC * seno
    menor, maior = malha.folga
    assert (menor, maior) == (pytest.approx(forma.folga - muda, abs=5.0e-4), pytest.approx(forma.folga + muda, abs=5.0e-4))
    kappa, e, folga = malha.lugar.folgas()
    s = malha.lugar.onde(kappa, e)
    vizinha = 1.5 * forma.passo * forma.entradas * MM                                  # as duas tiras do vão estão na curva
    na_curva = (s > malha.dominio.s0_alvo + vizinha) & (s < malha.dominio.s1_alvo - vizinha)
    assert na_curva.sum() > 10
    lado = np.cos(malha.enrolado.encaixe.giro * 2.0 * math.pi * kappa / malha.secao.n_volta - _fora(malha))
    assert folga[na_curva] == pytest.approx(forma.folga + muda * lado[na_curva], abs=2.0e-3)


@pytest.mark.parametrize("nome", ["como_e", "duas_entradas", "larga"])
def test_o_volume_e_o_do_furo_mais_o_dos_vaos(contas, nome):
    """Entre dois planos do alvo com um número inteiro de passos: π·R²·L, mais o corte do vão rodado em volta do eixo (Pappus) por tira. Os polígonos da
    seção têm n lados: sen(2π/n)/(2π/n) da área do círculo, em qualquer raio."""
    malha, forma = contas[nome].malha, replace(TIRA, **FORMAS[nome])
    tubo, x = malha.tubo_da_carcaca, malha.enrolado
    k0 = x.encaixe.k0 + x.encaixe.liso + x.encaixe.passagem + 2 * x.m
    n = (x.encaixe.estacoes - 2 * (k0 - x.encaixe.k0)) // x.m
    vista, (_tubo, estacao) = malha.poliedros, malha.fora_dos_tubos
    s = malha.secao
    das_novas = vista.volumes[malha.n_dos_tubos:]
    # as novas não acabam nas estações: a soma por passo, ao longo de n deles, é a de um regime
    por_passo = np.bincount((estacao - k0) // x.m + 10_000, weights=das_novas, minlength=20_000)[10_000:10_000 + n]
    miolo = [sum(float(vista.volumes[slice(*malha.camada(malha.na_carcaca, k))].sum()) for k in range(k0 + i * x.m, k0 + (i + 1) * x.m)) for i in range(n)]
    v, perf = x.molde.vao, x.molde.vao.molhada.perfil
    exata, passo = v.molhada.linha, np.array([perf.p, 0.0])
    # o que está fora do furo (y > 0) no corte: da face de dentro de uma tira à da seguinte, e o que a ponta fechada do bico tira
    volta = np.concatenate([exata.em(np.linspace(v.molhada.fim_do_gancho, exata.comprimento, 40001))[0],
                            exata.em(np.linspace(0.0, v.molhada.fim_do_gancho, 40001))[0] + passo])
    a, b = volta, np.roll(volta, -1, axis=0)
    cruz = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    area, no_y = abs(0.5 * float(cruz.sum())), abs(float((cruz * (a[:, 1] + b[:, 1])).sum()) / 6.0)
    em_volta = math.pi * (DUTO.d / MM + ALTURA_DA_TIRA)
    seno = em_volta / math.hypot(em_volta, forma.entradas * forma.passo)
    do_vao = 2.0 * math.pi * (area * (DUTO.d / MM / 2.0) + no_y) / seno * MM ** 3
    cheio = math.pi * R * R * forma.passo * MM + do_vao
    lados = math.sin(2.0 * math.pi / s.n_volta) / (2.0 * math.pi / s.n_volta)
    assert np.mean(por_passo + np.array(miolo)) == pytest.approx(lados * cheio, rel=2.0e-3)
    assert float(tubo.estacoes[k0 + x.m] - tubo.estacoes[k0]) == pytest.approx(forma.passo * MM, rel=1.0e-9)


def test_as_areas_das_partes_da_tira():
    """No alvo cabe o arco da curva dividido pelo passo, e a área de cada parte é a que a linha molhada dá rodada em volta do eixo (Pappus), vezes esse
    número de tiras. O que as cordas tiram dos arcos é pouco com as faces de 15° que a janela propõe."""
    malha = carcaca(tamanho=caso_carcaca.TAMANHO).malha
    dom, m, parede = malha.dominio, malha.enrolado.molde.vao.molhada, superficie.da_malha(malha)
    assert sorted(parede.por_parte) == sorted(linha.PARTES)
    tiras, n = (dom.s1_alvo - dom.s0_alvo) / (TIRA.passo * MM), malha.secao.n_volta
    cordas = math.sin(math.pi / n) / (math.pi / n)
    limites, total, uma_tira = [0.0, *m.comeco_das_partes, m.linha.comprimento], 0.0, 0.0
    no_bico = np.zeros(len(parede), dtype=bool)
    no_bico[parede.n_dos_tubos:] = np.all(malha.enrolado.parede[:, 2:4] == (VAO, molde.PONTA_DO_BICO), axis=1)
    no_bico &= parede.no_alvo
    assert no_bico.any() and np.all(parede.por_parte[linha.FUNDO][no_bico])
    for i, nome in enumerate(linha.PARTES):
        s = np.linspace(limites[i], limites[i + 1], 20001)
        exata = 2.0 * math.pi * float(np.trapezoid(R + m.linha.em(s)[0][:, 1] * MM, s * MM)) * cordas
        area = float(parede.areas[parede.por_parte[nome] & ~no_bico].sum())
        assert area / exata == pytest.approx(tiras, abs=0.3)                          # as pontas do alvo cortam a hélice num passo que não é inteiro
        total, uma_tira = total + area, uma_tira + exata
    assert total / uma_tira == pytest.approx(tiras, abs=0.02)
    assert np.all(parede.no_alvo[np.concatenate([np.flatnonzero(q) for q in parede.por_parte.values()])])


def test_as_partes_sao_de_todas_as_tiras(uma):
    """A parte de uma face diz-se também fora do alvo, onde as tiras são as mesmas: o que cabe a cada parte na área delas é o de dentro dele. O que não é de uma
    tira não tem parte."""
    parede, dom, tubo, x = superficie.da_malha(uma), uma.dominio, uma.tubo_da_carcaca, uma.enrolado
    s, _volta = parede.lugares
    antes = float(uma.tubos[0].estacoes[-1]) * uma.na_carcaca
    de, ate = (antes + float(tubo.estacoes[k]) for k in (x.encaixe.k0 + x.encaixe.liso, x.encaixe.k0 + x.encaixe.estacoes - x.encaixe.liso))
    com_parte = parede.partes >= 0
    assert not com_parte[:parede.n_dos_tubos].any() and s[com_parte].min() > de and s[com_parte].max() < ate
    assert not com_parte[parede.n_dos_tubos:][np.isin(x.parede[:, 2], (TAMPA, FECHO))].any()
    fora = com_parte & (s < dom.s0_alvo - TIRA.passo * MM) & (s > de + 2.0 * TIRA.passo * MM)
    dentro = com_parte & parede.no_alvo
    assert fora.any()
    for k, nome in enumerate(linha.PARTES):
        dela = [parede.areas[q & (parede.partes == k)].sum() / parede.areas[q].sum() for q in (fora, dentro)]
        assert dela[0] == pytest.approx(dela[1], rel=0.1), nome
    for face in np.flatnonzero(com_parte)[::997].tolist():
        assert parede.parte_da_face(face) == linha.PARTES[parede.partes[face]]
    assert parede.parte_da_face(0) is None


def test_as_pontas_sao_de_furo_liso(uma):
    """A entrada e a saída são as do tubo: um círculo, com as camadas dele, e a carcaça só começa depois da passagem."""
    x, tubo = uma.enrolado, uma.tubo_da_carcaca
    parte = x.parede[:, 2]
    estacao, _angulo = uma.lugares_da_parede
    nas_pontas = (estacao < x.encaixe.k0 + x.encaixe.liso) | (estacao > x.encaixe.k0 + x.encaixe.estacoes - x.encaixe.liso)
    assert nas_pontas.sum() > 0 and set(np.unique(parte[nas_pontas]).tolist()) <= {FAIXA, TAMPA}
    cantos = uma.cantos_das_avulsas[nas_pontas & np.isin(parte, (FAIXA, TAMPA))].reshape(-1, 3)
    eixo = tubo.varredura.triedros(tubo.estacoes[[0]])[0]
    perto = np.linalg.norm(cantos - eixo[0], axis=1) < 3.0 * R
    longe = np.linalg.norm(np.cross(cantos[perto] - eixo[0], eixo[1]), axis=1)
    assert perto.sum() > 20 and longe == pytest.approx(R, rel=1.0e-9)
    vaos = estacao[(parte == VAO) | (parte == FECHO)]
    assert vaos.min() >= x.encaixe.k0 + x.encaixe.liso and vaos.max() <= x.encaixe.k0 + x.encaixe.estacoes - x.encaixe.liso


@pytest.mark.parametrize("nome", ["como_e", "alma_e_esquerda", "duas_entradas"])
def test_o_lugar_de_cada_face(contas, nome):
    """O s e o ângulo de cada face são os do centro dela na linha de centro, refeitos à parte; e, arrumadas por estação, as de uma volta ficam juntas."""
    malha, exata = contas[nome].malha, Helice(contas[nome].malha, replace(TIRA, **FORMAS[nome]))
    parede, tubo = superficie.da_malha(malha), malha.tubo_da_carcaca
    centros = parede.centros[parede.n_dos_tubos:]
    s, volta = (v[parede.n_dos_tubos:] for v in parede.lugares)
    assert s == pytest.approx(exata.lugar(centros), abs=5.0e-5)                      # do plano da estação mais perto ao do ponto, o segundo grau
    _c, _t, f = exata.triedro(exata.lugar(centros))
    angulo = np.arctan2(((centros - _c) @ exata.b), ((centros - _c) * f).sum(axis=1))
    sentido = 1.0 if float(np.cross(*(tubo.varredura.triedros(np.array([exata.s0]))[0, 2:])) @ np.cross(f[0], exata.b)) > 0.0 else -1.0
    for x in (np.cos, np.sin):
        assert x(volta - _fora(malha)) * (1.0 if x is np.cos else sentido) == pytest.approx(x(angulo), abs=2.0e-3)
    # ---- por estação: cada face uma vez, na linha do lugar dela
    linhas, = faces_parede.em_volta(malha, parede.na_parede(parede.lugares[0]))
    assert len(linhas) == tubo.n_ao_longo
    assert np.array_equal(np.sort(linhas[~np.isnan(linhas)]), np.sort(parede.lugares[0]))
    longe = np.abs(linhas - ((tubo.estacoes[:-1] + tubo.estacoes[1:]) / 2.0)[:, None])
    assert np.nanmax(longe) < 0.55 * exata.passo                                     # no fundo do vão a face está ao lado da coluna dela, dentro do passo


@pytest.mark.parametrize("nome", ["como_e", "alma_e_esquerda"])
def test_os_processos_e_a_ordem_do_solver(contas, nome):
    """Cada processo fica com um pedaço seguido do duto, com as tiras dele, e com uma parte parecida das células."""
    malha = contas[nome].malha
    lugares, ids, centros = ordem_celulas.lugares(malha), np.arange(malha.n_celulas), malha.poliedros.centros
    assert np.array_equal(lugares.no_solver(lugares.em_ordem(malha, ids)), ids)
    exata = Helice(malha, replace(TIRA, **FORMAS[nome]))
    for n in (2, 5):
        de_cada = decomposicao.processos(malha, lugares, n)
        conta = np.bincount(de_cada, minlength=n)
        assert len(conta) == n and conta.min() > 0.7 * malha.n_celulas / n and conta.sum() == malha.n_celulas
        s = [exata.lugar(centros[de_cada == i]) for i in range(n)]
        # onde um acaba o outro começa, a menos do que uma célula da hélice sai da estação dela
        assert all(np.quantile(a, 0.999) < np.quantile(b, 0.001) + 1.1 * exata.passo for a, b in zip(s, s[1:]))
    x = np.random.default_rng(1).normal(size=(malha.n_celulas, 3))
    assert partida.transportar(malha, malha, {"U": x})["U"] == pytest.approx(x, abs=1.0e-12)
    assert partida.transportar(malha, carcaca(tira=FORMAS[nome], l_jusante_d=3.0).malha, {"U": x}) is None


def test_a_impressao_ve_cada_medida(uma):
    antes = uma.impressao()
    assert carcaca().malha.impressao() == antes == carcaca(disco_mm=2.0).malha.impressao()
    for muda in ({"passo": 10.01}, {"folga": 3.01}, {"r_gancho": 0.41}, {"r_alma": 0.41}, {"angulo_alma": 75.1}, {"sentido": "esquerda"}, {"frente": "alma"}):
        assert carcaca(tira=muda).malha.impressao() != antes
    assert carcaca(passos=((0.0, 10.01),)).malha.impressao() != antes != carcaca(tamanho=30.0).malha.impressao()


def test_o_passo_da_tabela_vai_para_a_malha():
    """Os lugares contam-se do começo do alvo, e a estação de cada passo cai onde a conta à mão diz."""
    malha = carcaca(passos=((0.0, 10.0), (0.06, 10.08))).malha
    x, s0 = malha.enrolado, malha.dominio.s0_alvo
    s = malha.tubo_da_carcaca.estacoes[x.encaixe.k0 + x.encaixe.liso:x.encaixe.k0 + x.encaixe.estacoes - x.encaixe.liso + 1]
    passos = s[x.m:] - s[:-x.m]
    antes, depois = s[x.m:] < s0, s[:-x.m] > s0 + 0.06
    assert antes.any() and depois.any()
    assert passos[antes] == pytest.approx(0.010, rel=1.0e-9) and passos[depois] == pytest.approx(0.01008, rel=1.0e-9)
    no_meio = ~antes & ~depois
    assert np.all(passos[no_meio] > 0.010 * (1.0 - 1.0e-9)) and np.all(passos[no_meio] < 0.01008 * (1.0 + 1.0e-9))
    mais = malha.folga[1] - carcaca().malha.folga[1]
    assert 0.0 < mais < 0.09                                                          # a folga muda o mesmo que o passo, onde ele muda


# ---- o que não tem malha -------------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize(("como", "chave"), [
    ({"tira": {"folga_max": 3.3}}, "erro.cfd.carcaca_folga"), ({"tira": {"folga_min": 2.7}}, "erro.cfd.carcaca_folga"),
    ({"tira": {"folga": None}}, "erro.cfd.carcaca_falta"), ({"caso": {"d_p_um": 1200.0}}, "erro.cfd.carcaca_grao"),
    ({"passos": ((0.0, 14.0),)}, "erro.cfd.carcaca_folga"), ({"tamanho": 45.0, "l_montante_d": 4.0e4}, "erro.cfd.carcaca_faces")])
def test_o_que_nao_tem_malha_diz_por_que(como, chave):
    res = carcaca(**como)
    assert res.malha is None and res.sem_malha.chave == chave


def test_sem_as_medidas_nao_ha_malha_e_desligada_nada_muda(uma):
    como = {"l_montante_d": 2.0, "l_jusante_d": 2.0, "l_reciclo_d": 0.5, "deflexao": 8.0}
    sem = dominio.calcular(CasoCFD(carcaca=CasoCarcaca(exata=True), **como), DUTO, executor.calcular(DUTO))
    assert sem.malha is None and sem.sem_malha.chave == "erro.cfd.carcaca_sem_dados"
    lisa = dominio.calcular(CasoCFD(**como), DUTO, executor.calcular(DUTO))
    guardada = dominio.calcular(CasoCFD(carcaca=CasoCarcaca(False, None, ((0.0, 9.0),), 20.0, 1.0), **como), DUTO, executor.calcular(DUTO))
    assert lisa.malha.impressao() == guardada.malha.impressao() != uma.impressao()
    assert (lisa.malha.disco_da_tira, lisa.malha.aneis_das_avulsas, lisa.malha.rugosidade_equivalente) == (None, None, None)


# ---- as entradas ---------------------------------------------------------------------------------------------------------------------------------------------
def test_as_entradas_vao_e_voltam():
    entradas = carcaca(passos=((-0.2, 9.8), (0.0, 10.0)), disco_mm=1.7).entradas
    e = entradas.carcaca
    assert caso_cfd.validar(json.loads(json.dumps(entradas.para_dict()))) == entradas       # a análise guardada no projeto
    assert caso_carcaca.validar(e.para_dict()) == e
    assert caso_carcaca.validar(CasoCarcaca().para_dict()) == CasoCarcaca()


@pytest.mark.parametrize(("muda", "chave"), [
    ({"exata": 1}, "erro.analise.opcao"), ({"camada": {"tipo": "vedacao", "espessura_mm": 5.0}}, "erro.riser.camada_tipo"),
    ({"tamanho": 1.0}, "erro.fora_do_dominio"), ({"disco_mm": 0.0}, "erro.nao_positivo"), ({"disco_mm": 1.0e9}, "erro.fora_do_dominio"),
    ({"passos": {}}, "erro.analise.opcao"),
    ({"passos": [{"distancia": 0.0, "passo": 0.0}]}, "erro.cfd.carcaca_passo"),
    ({"passos": [{"distancia": 1.0, "passo": 9.0}, {"distancia": 1.0, "passo": 9.0}]}, "erro.cfd.carcaca_ordem"),
    ({"passos": [{"distancia": 1.0e9, "passo": 9.0}]}, "erro.cfd.carcaca_distancia"), ({"passos": [3.0]}, "erro.analise.opcao")])
def test_uma_entrada_impossivel_diz_qual(muda, chave):
    with pytest.raises(ErroEntrada) as erro:
        caso_carcaca.validar({**CasoCarcaca().para_dict(), **muda})
    assert erro.value.chave == chave
