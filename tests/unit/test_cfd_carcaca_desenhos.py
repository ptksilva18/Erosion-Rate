"""OS DESENHOS E OS NÚMEROS de uma malha com a carcaça exata: o corte pelo eixo, a seção e a vista 3D (core/cfd/carcaca/retalhos.py, plano_corte.py,
janela_malha.py, cena_malha.py) contra as células da malha e a hélice feita à parte (tests/carcaca_util.py); e o que a conta tira de um campo conhecido: a
perda de pressão pela queda, o y⁺ em cima das tiras, o disco da erosão e a parede que não recua."""
from __future__ import annotations

import dataclasses
import math
from dataclasses import replace

import numpy as np
import pytest

from core.cfd import caso_disco, cena_campos, cena_malha, conferencia_erosao, desenho_campos, desenho_malha, desenho_malha_corte, dicionario, faces_parede
from core.cfd import janela_malha as jm
from core.cfd import disco_erosao, ordem_celulas, plano_corte, recuo, retalho, secao_malha, superficie
from core.cfd import resultado_areia as ra
from core.cfd import resultado_escoamento as re_
from core.cfd.carcaca import disco_do_duto
from core.cfd.carcaca.enrolado import FAIXA, FECHO, VAO
from core.cfd.carcaca.molde import PONTA_DO_BICO
from core.cfd.caso_areia import CasoAreia
from core.cfd.contorno import PRESSAO, VELOCIDADE
from core.cfd.convergencia import Convergencia
from core.cfd.faces_parede import NaParede
from core.cfd.impactos import Impactos, Levados
from core.cfd.malha_bloco import FACES_DO_HEXAEDRO, PAREDE, PAREDE_ALVO
from core.cfd.monitores import TENSAO_PAREDE, Y_MAIS, Historico
from core.cfd.resultado_escoamento import CamposDaMalha
from core.cfd.variaveis import catalogo_cfd
from core.cfd.variaveis.malha_lida import MalhaLida
from core.cfd.variaveis.no_permanente import NoPermanente
from core.dnv.avisos import ErroEntrada
from core.equacoes import equacao
from core.equacoes.catalogo import Lugar
from core.geometria import grade3d
from core.geometria.exibicao import Exibicao
from core.geometria.primitivas import Circulo, Mapa, Poligono, Tracado
from tests import malha_util
from tests.carcaca_util import MM, Helice, R
from tests.malha_casos import DUTO, TIRA, carcaca, caso
from tests.solver_imitado import gravar_campo
from tests.unit.test_cfd_compressivel import conta as compressivel
from tests.unit.test_cfd_mapa_erosao import NINGUEM

FORMAS = {"como_e": {}, "alma_e_esquerda": {"frente": "alma", "sentido": "esquerda"}, "duas_entradas": {"entradas": 2}}
POR_CELULA = Exibicao(suave=False)
CONTA = Convergencia(100, {"Ux": 1e-5}, {"p": 1e-4}, True, True, True)


@pytest.fixture(scope="module", params=FORMAS)
def forma(request):
    res = carcaca(tira=FORMAS[request.param])
    return res, Helice(res.malha, replace(TIRA, **FORMAS[request.param]))


@pytest.fixture(scope="module")
def uma():
    return carcaca()


def _arrumar(malha, por_celula: np.ndarray) -> list[np.ndarray]:
    """O campo como o programa o guarda: por tubo, e no fim o das células que não são de tubo nenhum."""
    return ordem_celulas.lugares(malha).em_ordem(malha, por_celula)


def _na_parede(malha, sorteio: np.random.Generator) -> NaParede:
    lados = [np.where(malha.existem(i)[:, :malha.secao.n_volta], sorteio.uniform(1.0, 200.0, (tubo.n_ao_longo, malha.secao.n_volta)), np.nan)
             for i, tubo in enumerate(malha.tubos)]
    return NaParede(lados, {}, sorteio.uniform(1.0, 200.0, len(malha.cantos_das_avulsas)))


def _campos(malha) -> tuple[CamposDaMalha, np.ndarray]:
    """Cada célula e cada face com um número que não é o de nenhuma outra; e o das células, na ordem delas."""
    sorteio = np.random.default_rng(7)
    das_celulas = sorteio.uniform(1.0, 90.0, malha.n_celulas)
    em_ordem = _arrumar(malha, das_celulas)
    return CamposDaMalha(malha, 100, em_ordem, em_ordem, *(_na_parede(malha, sorteio) for _ in range(3))), das_celulas


def _pecas(desenho, tipo) -> list:
    return [p for p in desenho.pecas if isinstance(p, tipo)]


def _inteiros(pontos) -> np.ndarray:
    return np.round(np.asarray(pontos) * 1.0e9).astype(np.int64)


def _segmentos(linhas) -> list[tuple]:
    """Os lados das linhas quebradas, cada um com as pontas em ordem; os de comprimento zero saem."""
    pares = [tuple(sorted((tuple(a), tuple(b)))) for linha in linhas for a, b in zip(_inteiros(linha).tolist(), _inteiros(linha).tolist()[1:])]
    return [par for par in pares if par[0] != par[1]]


def _das_paredes(desenho) -> list[tuple]:
    return _segmentos([linha for p in _pecas(desenho, Tracado) if p.estilo in ("parede", "erosao") for linha in p.linhas])


def _beira(quadrilateros: np.ndarray) -> set[tuple]:
    """Os lados que são de um quadrilátero só."""
    vezes: dict[tuple, int] = {}
    for q in quadrilateros:
        for lado in _segmentos([[*q, q[0]]]):
            vezes[lado] = vezes.get(lado, 0) + 1
    assert max(vezes.values()) == 2, "um lado encosta em dois quadriláteros, no máximo"
    return {lado for lado, n in vezes.items() if n == 1}


def _area(q: np.ndarray) -> np.ndarray:
    """Com sinal."""
    x, y = q[..., 0], q[..., 1]
    return (x * np.roll(y, -1, axis=-1) - y * np.roll(x, -1, axis=-1)).sum(axis=-1) / 2.0


# ---- o corte pelo eixo -------------------------------------------------------------------------------------------------------------------------------------
def test_o_corte_pelo_eixo(forma):
    """Cada quadrilátero é uma face da malha que está no plano, com a média das duas células dela; juntos enchem o que fica entre as paredes, sem buraco nem
    sobra; e as paredes do alvo são o corte das tiras exatas."""
    res, exata = forma
    malha, corte = res.malha, plano_corte.do_corte(res)
    campos, das_celulas = _campos(malha)
    des = desenho_campos.desenhar_corte(res, campos, desenho_campos.VELOCIDADE, POR_CELULA)
    mapa, = _pecas(des, Mapa)
    assert corte.plano and corte.janela.com_avulsas
    centro, normal, pontos = np.array(corte.centro), np.cross(*corte.eixos), malha.pontos()
    no_plano = np.abs((pontos - centro) @ normal) < 1.0e-9
    achadas: dict[tuple, list[float]] = {}
    for face in malha_util.FACES:
        cantos = malha.celulas[:, face]
        for celula in np.flatnonzero(no_plano[cantos].all(axis=1)).tolist():
            papel = (pontos[cantos[celula]] - centro) @ corte.eixos.T
            achadas.setdefault(tuple(sorted(map(tuple, _inteiros(papel).tolist()))), []).append(float(das_celulas[celula]))
    for q, valor in zip(mapa.quadrilateros, mapa.valores):
        das_duas = achadas[tuple(sorted(map(tuple, _inteiros(q).tolist())))]
        assert valor == pytest.approx(math.fsum(das_duas) / len(das_duas), rel=1.0e-12) and len(das_duas) == 2
    # ---- sem buraco nem sobra: a beira são as paredes e as duas pontas do pedaço
    beira, paredes = _beira(mapa.quadrilateros), _das_paredes(des)
    assert len(paredes) == len(set(paredes)) and set(paredes) <= beira
    nas_pontas = beira - set(paredes)
    trechos, tubo = corte.janela.trechos(), malha.tubo_da_carcaca
    comeco, _t, _e1, _e2 = tubo.varredura.triedros(tubo.estacoes[[trechos[0][1]]])[0]
    fim, _t, _e1, _e2 = tubo.varredura.triedros(tubo.estacoes[[trechos[-1][2]]])[0]
    das_pontas = np.array([p for lado in nas_pontas for p in lado]) * 1.0e-9
    longe = [np.linalg.norm(das_pontas - (c - centro) @ corte.eixos.T, axis=1) for c in (comeco, fim)]
    assert np.minimum(*longe).max() < R + 6.0 * MM + 1.5 * exata.passo                       # na ponta, as linhas da malha seguem a hélice
    # ---- as paredes do alvo, na tira exata
    do_alvo, = (p for p in _pecas(des, Tracado) if p.estilo == "erosao")
    no_papel = np.array([p for linha in do_alvo.linhas for p in linha])
    em_3d = centro + no_papel @ corte.eixos
    s = exata.lugar(em_3d)
    no_meio = (s > exata.s0 + 1.2 * exata.passo) & (s < exata.s1 - 1.2 * exata.passo)
    bico = np.all(malha.enrolado.parede[:, 2:4] == (VAO, PONTA_DO_BICO), axis=1)           # onde o gancho encosta no fundo, a malha acaba antes
    do_bico = set(map(tuple, _inteiros(malha.cantos_das_avulsas[bico]).reshape(-1, 3).tolist()))
    na_tira = no_meio & np.array([tuple(p) not in do_bico for p in _inteiros(em_3d).tolist()])
    assert na_tira.sum() > 200 and exata.distancia(em_3d[na_tira], com_o_fundo=True).max() < 1.0e-6
    lados = {round(float(np.sign((p - exata.triedro(np.array([x]))[0][0]) @ exata.triedro(np.array([x]))[2][0]))) for p, x in zip(em_3d[no_meio], s[no_meio])}
    assert lados == {-1, 1}, "o lado de dentro e o de fora da curva"
    # ---- o desenho da malha: as mesmas faces, em linhas
    da_malha = desenho_malha_corte.desenhar_corte(res)
    linhas = set(_segmentos([linha for p in _pecas(da_malha, Tracado) for linha in p.linhas]))
    assert linhas == {lado for q in mapa.quadrilateros for lado in _segmentos([[*q, q[0]]])}
    assert _das_paredes(da_malha) == paredes


def test_o_corte_acaba_onde_a_janela_acaba(uma):
    """Um pedaço da linha com a carcaça parte-se em qualquer estação: ela toma só os anéis de fora."""
    malha = uma.malha
    n, (a0, a1) = malha.n_ao_longo, jm.do_alvo(malha)
    janela = jm.em_volta_do_alvo(malha, 25)
    assert janela.b - janela.a == 25 and janela.com_avulsas and abs((janela.a + janela.b) - (a0 + a1)) <= 1
    # as faces de três pedaços seguidos são as de todas, cada uma num deles
    pedacos = [malha.paredes_avulsas_em(jm.Janela(malha, a, b).trechos()) for a, b in ((0, janela.a), (janela.a, janela.b), (janela.b, n))]
    quais = np.concatenate([q for pedaco in pedacos for _cantos, q, _no_alvo in pedaco])
    assert np.array_equal(np.sort(quais), np.arange(len(malha.enrolado.parede)))
    for (a, b), pedaco in zip(((0, janela.a), (janela.a, janela.b), (janela.b, n)), pedacos):
        s = malha.tubo_da_carcaca.estacoes[[a, b]]
        for cantos, q, no_alvo in pedaco:
            assert np.array_equal(cantos, malha.cantos_das_avulsas[q]) and np.all(malha.avulsa_no_alvo[q] == no_alvo)
            onde = np.array([_s_do_eixo(malha, p) for p in cantos.mean(axis=1)[::7]])
            assert np.all((onde > s[0] - 6.0 * MM) & (onde < s[1] + 6.0 * MM))
    assert jm.em_volta_do_alvo(malha, 10 ** 9).inteira


def _s_do_eixo(malha, ponto: np.ndarray) -> float:
    """O s da linha de centro mais perto do ponto, por amostragem."""
    s = np.linspace(0.0, malha.dominio.linha.comprimento, 2001)
    centros = malha.tubo_da_carcaca.varredura.triedros(s)[:, 0]
    return float(s[np.linalg.norm(centros - ponto, axis=1).argmin()])


def test_o_corte_esticado_acha_o_s_de_cada_ponto():
    """Num riser que muda de plano: um ponto no plano perpendicular ao eixo em s, a menos de um raio dele, volta com o mesmo s."""
    tubo = caso("riser_fora_do_plano").malha.tubos[0]
    a, b, sorteio = 3, tubo.n_ao_longo - 3, np.random.default_rng(5)
    s = sorteio.uniform(tubo.estacoes[a], tubo.estacoes[b], 400)
    longe, volta = float(tubo.raios[0]) * np.sqrt(sorteio.uniform(0.0, 1.0, 400)), sorteio.uniform(0.0, 2.0 * math.pi, 400)
    c, _t, e1, e2 = tubo.varredura.triedros(s).transpose(1, 0, 2)
    pontos = c + (longe * np.cos(volta))[:, None] * e1 + (longe * np.sin(volta))[:, None] * e2
    assert np.abs(plano_corte._achar_s(tubo, a, b, pontos) - s).max() < 1.0e-6 * float(tubo.raios[0])


def test_as_tiras_num_corte_esticado(uma):
    """O papel leva (o s, a distância ao eixo): cada ponto das tiras volta ao lugar dele no plano do corte."""
    corte = dataclasses.replace(plano_corte.do_corte(uma), eixos=None)
    varredura = uma.malha.tubo_da_carcaca.varredura
    for r in corte.retalhos:
        papel = corte.papel_das_avulsas(r.quadrilateros).reshape(-1, 2)
        c, _t, e1, e2 = varredura.triedros(papel[:, 0]).transpose(1, 0, 2)
        de_volta = c + papel[:, 1:] * (e1 if corte.quarto % 2 == 0 else e2)
        assert np.abs(de_volta - r.quadrilateros.reshape(-1, 3)).max() < 1.0e-8


# ---- a seção -----------------------------------------------------------------------------------------------------------------------------------------------
def test_a_secao_corta_as_tiras(forma):
    """As paredes da malha fecham-se em volta, os quadriláteros enchem o que está dentro delas, cada um com o valor da célula que está ali; e a área é a do
    furo com a dos vãos. As que se desenham são as exatas (tests/unit/test_cfd_tiras_no_plano.py)."""
    res, exata = forma
    malha = res.malha
    campos, das_celulas = _campos(malha)
    des = desenho_campos.desenhar_secao(res, campos, POR_CELULA)
    mapa, = _pecas(des, Mapa)
    assert not _pecas(des, Circulo) and "des.nota.cfd_secao_carcaca" in des.notas
    i, k = jm.estacao_do_meio(malha)
    tubo = malha.tubos[i]
    centro, tangente, _e1, _e2 = tubo.varredura.triedros(tubo.estacoes[[k]])[0]
    # ---- as paredes da malha
    da_malha, = retalho.no_plano(malha, False)
    orientados = desenho_malha.no_papel(tubo, k, np.array(da_malha.do_alvo))
    paredes = _segmentos(orientados)
    assert not da_malha.parede
    vezes: dict[tuple, int] = {}
    for a, b in paredes:
        vezes[a], vezes[b] = vezes.get(a, 0) + 1, vezes.get(b, 0) + 1
    assert set(vezes.values()) == {2}, "cada ponta de um lado é a do seguinte"
    assert orientados.shape[1:] == (2, 2)
    dentro = abs(float((orientados[:, 0, 0] * orientados[:, 1, 1] - orientados[:, 1, 0] * orientados[:, 0, 1]).sum()) / 2.0)
    no_miolo = ~np.isnan(campos.velocidade[i][k])
    n_do_tubo = int(no_miolo.sum())
    area = np.abs(_area(mapa.quadrilateros[:n_do_tubo])).sum() + abs(float(_area(mapa.quadrilateros[n_do_tubo:]).sum()))
    assert area == pytest.approx(dentro, rel=1.0e-9)
    # à parte: em cada ângulo, o plano corta as tiras na cota delas ali; a área é a das cotas y(ψ) em volta
    assert dentro == pytest.approx(_area_exata(exata, _s_do_eixo(malha, centro)), rel=1.5e-3)
    # ---- as células
    papel, direita, cima = desenho_malha.no_papel_da_secao(tubo, k)
    qual = {float(v): c for c, v in enumerate(das_celulas)}
    pontos = malha.pontos()
    grandes = np.abs(_area(mapa.quadrilateros)) > 1.0e-10
    for q, valor in list(zip(mapa.quadrilateros, mapa.valores))[n_do_tubo:][::5]:
        celula = qual[float(valor)]
        assert celula >= malha.n_dos_tubos
        cantos = pontos[malha.celulas[celula]]
        meio = centro + q.mean(axis=0) @ np.array([direita, cima])
        faces, areas = malha_util.centro_e_area(cantos[FACES_DO_HEXAEDRO])
        fora = ((meio - faces) * areas).sum(axis=1) / (np.linalg.norm(areas, axis=1) + 1.0e-30)
        assert fora.max() < 0.02 * np.ptp(cantos, axis=0).max(), "o meio do pedaço está na célula que lhe dá a cor"
    assert grandes.sum() > 200
    camadas = [campos.velocidade[i][n] for n in (k - 1, k)]
    do_tubo = (camadas[0] + camadas[1])[no_miolo] / 2.0
    assert np.allclose(mapa.valores[:n_do_tubo], do_tubo, rtol=1.0e-12)
    # ---- o desenho da malha: a mesma parede, sem o círculo do tubo
    da_malha = desenho_malha.desenhar_secao(res)
    assert not _pecas(da_malha, Circulo) and _das_paredes(da_malha) == _das_paredes(des)
    assert _pecas(da_malha, Poligono) == _pecas(des, Poligono) and len(_pecas(des, Poligono)) == exata.tira.entradas


def _area_exata(exata: Helice, s: float) -> float:
    """A do fluido no plano perpendicular ao eixo em s [m²]: em cada ângulo, ∫ r dr do que fica entre a alma de uma tira e o gancho da seguinte."""
    n, m = exata.malha.secao.n_volta, exata.molhada
    fundo, passos = m.perfil.profundidade, 300
    psi, y = (np.arange(720) + 0.5) * math.pi / 360.0, (np.arange(passos) + 0.5) * fundo / passos
    c, _t, f = (v[0] for v in exata.triedro(np.array([s])))
    fora = np.cos(psi)[:, None] * f + np.sin(psi)[:, None] * exata.b
    pontos = (c + (R + y[:, None, None] * MM) * fora).reshape(-1, 3)
    # a cota x de cada altura no gancho e na alma, com a dobra dela dos dois lados
    do_gancho, da_alma = (m.linha.em(np.linspace(de, ate, 4001))[0] for de, ate in ((m.fim_do_gancho, 0.0), (m.comeco_das_partes[1], m.linha.comprimento)))
    nas_tiras = [exata.no_corte(pontos, int(exata.contra) * mais)[0] for mais in range(-2, 3)]            # na ordem em que as cotas crescem
    molhado = np.zeros(len(pontos), dtype=bool)
    for desta, da_seguinte in zip(nas_tiras, nas_tiras[1:]):
        molhado |= (desta[:, 0] > np.interp(desta[:, 1], da_alma[:, 1], da_alma[:, 0])) & (
            da_seguinte[:, 0] < np.interp(da_seguinte[:, 1], do_gancho[:, 1], do_gancho[:, 0]))
    do_vao = float(((R + y * MM)[:, None] * molhado.reshape(passos, 720)).sum()) * fundo / passos * MM * math.pi / 360.0
    return (math.pi * R * R + do_vao) * math.sin(2.0 * math.pi / n) / (2.0 * math.pi / n)


# ---- a vista 3D ----------------------------------------------------------------------------------------------------------------------------------------------
def _triangulos(grade: grade3d.Grade3D) -> tuple[np.ndarray, np.ndarray]:
    p = grade.vertices[grade.faces]
    return p.mean(axis=1), 0.5 * np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])


def test_a_vista_3d(uma):
    """As faces da vista fecham o fluido, com as normais para fora dele; as do alvo são as da parede-alvo; e a vista aberta olha do lado de dentro da curva
    para o de fora."""
    malha, cena = uma.malha, cena_malha.cena_malha(uma)
    saida = grade3d.de_quadrilateros(malha.tubos[-1].secoes(slice(-1, None))[0], secao_malha.quadrilateros(malha.secao), None)
    centro, area = (np.concatenate(v) for v in zip(*(_triangulos(g) for g in [*cena.grades, saida])))
    assert np.abs(area.sum(axis=0)).max() <= 1.0e-12 * np.linalg.norm(area, axis=1).sum()
    assert float((centro * area).sum()) / 3.0 == pytest.approx(malha.volume(), rel=2.0e-3)
    do_alvo = [g for g in cena.grades if g.item is not None]
    assert sum(len(g.faces) for g in cena.grades[:-1]) // 2 == malha.n_faces_parede[PAREDE] + malha.n_faces_parede[PAREDE_ALVO]
    assert {g.item for g in do_alvo} == {uma.alvo.item} and sum(len(g.faces) for g in do_alvo) // 2 == malha.n_faces_parede[PAREDE_ALVO]
    dom = malha.dominio
    assert cena.por_dentro and np.allclose(cena.frente, dom.linha.normal((dom.s0_alvo + dom.s1_alvo) / 2.0))
    # um pedaço dela: não passa do número de faces que se pede, e a nota diz quanto da linha ficou
    maximo = 30 * malha.faces_por_estacao
    parte = cena_malha.cena_malha(uma, maximo)
    faces = sum(len(g.faces) for g in parte.grades[:-1]) // 2
    assert 0.5 * maximo < faces <= 1.05 * maximo
    janela = jm.em_volta_do_alvo(malha, 30)
    assert dict(dict(parte.notas)["des3d.nota.cfd_malha_parte"])["desenhado"] == pytest.approx(janela.comprimento())


def test_as_cores_da_parede_em_3d(uma):
    """Cada par de triângulos leva o número da face que tem os mesmos cantos, também numa vista que só mostra um pedaço."""
    malha = uma.malha
    campos, _das_celulas = _campos(malha)
    p = malha.tubo_da_carcaca.pontos_da_parede()
    do_tubo = np.stack([p[:-1], p[1:], np.roll(p, -1, axis=1)[1:], np.roll(p, -1, axis=1)[:-1]], axis=2)
    existem = ~np.isnan(campos.tensao.lados[0])
    faces = np.concatenate([malha.cantos_das_avulsas, do_tubo[existem]])

    def cantos(quatro) -> frozenset:
        """Os da face: um triângulo tem um repetido."""
        return frozenset(map(tuple, _inteiros(quatro).tolist()))
    por_lugar = dict(zip(map(cantos, faces), [*campos.tensao.avulsas.tolist(), *campos.tensao.lados[0][existem].tolist()]))
    assert len(por_lugar) == len(faces)
    for maximo in (10 ** 9, 30 * malha.faces_por_estacao):
        cena = cena_campos.cena_campo(uma, campos, cena_campos.TENSAO, Exibicao(suave=False), maximo)
        assert cena.por_dentro
        vistas = 0
        for g in cena.grades:
            m = len(g.faces) // 2
            for a, b, valor in zip(g.faces[:m].tolist(), g.faces[m:].tolist(), g.valores[:m].tolist()):
                assert por_lugar[cantos(g.vertices[[*a, *b]])] == valor
                vistas += 1
        assert (vistas == len(faces)) == (maximo == 10 ** 9)


def _gravado(pasta, malha, y_mais: NaParede, tensao: NaParede) -> CamposDaMalha:
    """O escoamento como o solver o grava, lido de volta: só os números da parede importam."""
    caso_disco.escrever_a_malha(pasta, malha)
    da_malha = pasta / "constant/polyMesh"
    faces = faces_parede.localizar(malha, ordem_celulas.lugares(malha), dicionario.ler_rotulos(da_malha / "owner"),
                                   dicionario.ler_contorno(da_malha / "boundary"))
    quantas = {regiao: malha.n_faces_parede[regiao] for regiao in (PAREDE, PAREDE_ALVO)}
    onde = faces.arrumar({PAREDE: np.arange(quantas[PAREDE], dtype=float), PAREDE_ALVO: quantas[PAREDE] + np.arange(quantas[PAREDE_ALVO], dtype=float)})

    def na_ordem_dele(valores: NaParede) -> dict[str, np.ndarray]:
        em_fila = np.full(sum(quantas.values()), np.nan)
        for lugar, valor in ((onde.avulsas, valores.avulsas), *zip(onde.lados, valores.lados)):
            tem = np.isfinite(lugar)
            em_fila[lugar[tem].astype(np.int64)] = valor[tem]
        assert np.isfinite(em_fila).all()
        return {PAREDE: em_fila[:quantas[PAREDE]], PAREDE_ALVO: em_fila[quantas[PAREDE]:]}
    zeros = np.zeros(malha.n_celulas)
    for nome, valores in ((PRESSAO, {}), (Y_MAIS, na_ordem_dele(y_mais)), (TENSAO_PAREDE, na_ordem_dele(tensao))):
        gravar_campo(pasta / "1" / nome, "volScalarField", zeros, valores)
    gravar_campo(pasta / "1" / VELOCIDADE, "volVectorField", np.zeros((malha.n_celulas, 3)), {})
    return re_.ler(pasta, malha, 1, 1.0)


def test_o_y_mais_nao_leva_as_paredes_que_fecham_o_vao(uma, tmp_path):
    """As células delas são muito maiores: o y⁺ dali, dezenas de vezes o das tiras, deixaria o desenho todo de uma cor só. A tensão é a de todas."""
    malha = uma.malha
    fecho = malha.enrolado.parede[:, 2] == FECHO
    assert 0 < fecho.sum() < 0.05 * len(fecho)
    certos, _das_celulas = _campos(malha)
    y = replace(certos.y_mais, avulsas=np.where(fecho, 1.0e4, certos.y_mais.avulsas))
    lidos = _gravado(tmp_path, malha, y, certos.tensao)
    assert np.isnan(lidos.y_mais.avulsas[fecho]).all() and np.array_equal(lidos.y_mais.avulsas[~fecho], y.avulsas[~fecho])
    assert np.array_equal(lidos.tensao.avulsas, certos.tensao.avulsas)
    assert all(np.array_equal(lido, dado, equal_nan=True) for lido, dado in zip(lidos.y_mais.lados, y.lados))
    cena = cena_campos.cena_campo(uma, lidos, cena_campos.Y_MAIS)
    notas = [chave for chave, _campos_dela in cena.notas]
    assert cena.escala.extremos[1] <= 200.0 and "des3d.nota.cfd_fechos_do_vao" in notas and "des3d.nota.cfd_sem_valor" not in notas
    da_tensao = cena_campos.cena_campo(uma, lidos, cena_campos.TENSAO)
    assert not {"des3d.nota.cfd_fechos_do_vao", "des3d.nota.cfd_sem_valor"} & {chave for chave, _campos_dela in da_tensao.notas}
    # e numa equação do usuário: a parede é a do duto, sem elas
    dados, catalogo = NoPermanente(uma, MalhaLida(uma, tmp_path), tmp_path, 1, None, lambda: None), catalogo_cfd.do_caso(uma)
    parede = superficie.da_malha(malha)
    do_duto = np.concatenate([np.ones(len(parede) - len(fecho), dtype=bool), ~fecho])
    em_fila = np.concatenate([y.lados[t][malha.existem(t)].ravel() for t in range(len(malha.tubos))] + [y.avulsas])
    for expressao, certo in (("maximum(y_plus, wall)", em_fila[do_duto].max()),
                             ("average(y_plus, wall)", np.average(em_fila[do_duto], weights=parede.areas[do_duto])),
                             ("average(y_plus, target)", np.average(em_fila[do_duto & parede.no_alvo], weights=parede.areas[do_duto & parede.no_alvo])),
                             ("integral(y_plus/y_plus, wall)", parede.areas[do_duto].sum())):
        conferida = equacao.conferir(equacao.Equacao("nome", expressao), catalogo)
        assert equacao.valores(conferida, dados, Lugar.PAREDE, catalogo) == pytest.approx(certo, rel=1e-6), expressao
    em_cada_face = equacao.valores(equacao.conferir(equacao.Equacao("nome", "2*y_plus"), catalogo), dados, Lugar.PAREDE, catalogo)
    assert np.array_equal(np.isnan(em_cada_face), ~do_duto) and em_cada_face[do_duto] == pytest.approx(2.0 * em_fila[do_duto], rel=1e-12)


# ---- os números ----------------------------------------------------------------------------------------------------------------------------------------------
def _historico(p_absoluta: float | None = None) -> Historico:
    um = np.ones(1)
    h = Historico(np.array([100]), {"Ux": um}, np.ones((1, 3)), 7.0 * um, um, um, um, 0.0 * um)
    return h if p_absoluta is None else replace(h, p_absoluta=p_absoluta * um)


def _com_a_pressao(malha, pressao) -> CamposDaMalha:
    """`pressao(s, n)`: de cada estação e de cada célula da seção."""
    campos, _das_celulas = _campos(malha)
    tubo, n = malha.tubo_da_carcaca, malha.secao.n_celulas
    meio = (tubo.estacoes[:-1] + tubo.estacoes[1:]) / 2.0
    por_tubo = [np.where(np.isnan(campos.velocidade[0]), np.nan, pressao(meio[:, None], np.arange(n)[None])), np.full(malha.n_avulsas, 1.0e4)]
    return replace(campos, pressao=por_tubo)


def test_a_perda_de_pressao_e_a_da_queda(uma):
    """Uma pressão que cai por igual, com um desenho qualquer na seção: λ = (dp/ds)·2·D/(ρ·U²), à mão. E um λ longe do da regra prática não leva o aviso de
    um tubo liso."""
    f, malha = uma.fluido, uma.malha
    cai, da_secao = 812.5, np.random.default_rng(3).uniform(-90.0, 90.0, malha.secao.n_celulas)
    campos = _com_a_pressao(malha, lambda s, n: 5000.0 - cai * s + da_secao[n])
    # um trecho de entrada em que cabem dez tiras
    x, tubo = malha.enrolado, malha.tubo_da_carcaca
    primeira = x.encaixe.k0 + x.encaixe.liso + x.encaixe.passagem
    ate = float(tubo.estacoes[primeira + 10 * x.m + 1]) + 1.0e-6
    assert malha.tiras_na_entrada(ate) == (primeira, primeira + 10 * x.m)
    n = re_.medir(campos, f, ate, 1.0, _historico(), CONTA)
    assert n.atrito == pytest.approx(cai * 2.0 * f.d / (f.rho * f.u ** 2), rel=1.0e-9) and n.pela_queda
    assert n.atrito_tubo == pytest.approx(re_.atrito_desenvolvido(f.re, f.modelo, 1.0 / 250.0), rel=1.0e-12)
    longe = replace(n, atrito=5.0 * n.atrito_tubo)
    assert not [a for a in re_.avisos(longe) if a.chave == "aviso.cfd.atrito"]
    assert [a for a in re_.avisos(replace(longe, pela_queda=False)) if a.chave == "aviso.cfd.atrito"]


def test_a_perda_de_um_gas_que_se_expande(uma):
    """A parte da queda que só acelera o gás não é atrito: uma pressão feita com um λ conhecido devolve-o."""
    fluido = compressivel().fluido
    m, malha, lam = fluido.mistura, uma.malha, 0.09
    tubo, g2 = malha.tubo_da_carcaca, (fluido.rho * fluido.u) ** 2
    t, r = 320.0, m.r * 320.0
    # à temperatura constante, sem covolume: (p1² − p2²)/(2·r·T) = G²·(λ·L/2D + ln(p1/p2)), integrado passo a passo a partir de p0
    s = np.linspace(0.0, float(tubo.estacoes[-1]), 20001)
    p = np.empty(len(s))
    p[0] = m.p0
    for i in range(len(s) - 1):
        def desce(x: float) -> float:
            v = r / x + m.b
            return -lam / (2.0 * fluido.d) * g2 * v / (1.0 - g2 * r / x ** 2)
        meio = p[i] + desce(p[i]) * (s[i + 1] - s[i]) / 2.0
        p[i + 1] = p[i] + desce(meio) * (s[i + 1] - s[i])
    p_saida = float(p[-1])
    campos = _com_a_pressao(malha, lambda onde, _n: np.interp(onde, s, p) - p_saida)
    temperatura = [np.where(np.isnan(campos.pressao[0]), np.nan, t), np.full(malha.n_avulsas, t)]
    campos = replace(campos, temperatura=temperatura, p_saida=p_saida)
    n = re_.medir(campos, fluido, float(tubo.estacoes[-1]) / 3.0, 0.0, _historico(m.p0), CONTA)
    assert n.atrito == pytest.approx(lam, rel=2.0e-3)
    sem_a_aceleracao = re_.medir(replace(campos, temperatura=None, p_saida=None), replace(fluido, mistura=None), float(tubo.estacoes[-1]) / 3.0, 0.0,
                                 _historico(), CONTA)
    assert sem_a_aceleracao.atrito > n.atrito


def test_o_y_mais_e_so_em_cima_das_tiras(uma):
    """Dentro de um vão o fluido dá voltas: o y⁺ que se confere é o das faces de dentro das tiras. A tensão é a de todas."""
    malha = uma.malha
    campos, _das_celulas = _campos(malha)
    em_cima = malha.enrolado.parede[:, 2] == FAIXA
    assert 0 < em_cima.sum() < len(em_cima)
    y = replace(campos.y_mais, avulsas=np.where(em_cima, 90.0, 1.0e6))
    tensao = replace(campos.tensao, avulsas=np.where(em_cima, 1.0, 5.0))
    n = re_.medir(replace(campos, y_mais=y, tensao=tensao), uma.fluido, uma.comprimentos.l_reciclo, 0.0, _historico(), CONTA)
    assert (n.y_mais_alvo.minimo, n.y_mais_alvo.maximo) == (90.0, 90.0) and n.y_mais_alvo.medio == pytest.approx(90.0)
    area = faces_parede.areas(malha).avulsas * malha.avulsa_no_alvo
    esperada = float((area * np.where(em_cima, 1.0, 5.0)).sum() / area.sum())
    assert (n.tensao_alvo.minimo, n.tensao_alvo.maximo) == (1.0, 5.0) and n.tensao_alvo.medio == pytest.approx(esperada, rel=1.0e-12)


# ---- o disco da erosão e a parede que recua ------------------------------------------------------------------------------------------------------------------
def test_o_disco_da_erosao_na_tira(uma):
    """Sem um pedido, o da volta do gancho por fora, 4·r·sen(π/8); com a alma de frente, o da dobra dela. Um disco mais largo que a volta leva o aviso."""
    da_volta = 4.0 * (TIRA.r_gancho + TIRA.espessura) * math.sin(math.pi / 8.0)
    assert ra.raio_do_disco(uma) == pytest.approx(da_volta / 2.0 * MM, rel=1.0e-12) and conferencia_erosao._do_disco(uma) == []
    alma = carcaca(tira={"frente": "alma"})
    da_dobra = 4.0 * (TIRA.r_alma + TIRA.espessura) * math.sin(math.radians(TIRA.angulo_alma) / 4.0)
    assert ra.raio_do_disco(alma) == pytest.approx(da_dobra / 2.0 * MM, rel=1.0e-12)
    largo = carcaca(disco_mm=2.0)
    aviso, = conferencia_erosao._do_disco(largo)
    assert aviso.chave == "aviso.cfd.disco_na_tira" and aviso.params == {"disco": pytest.approx(2.0), "volta": pytest.approx(da_volta)}
    assert conferencia_erosao._do_disco(carcaca(disco_mm=0.5)) == []


def test_a_maior_erosao_num_disco_do_tamanho_do_duto(uma):
    """O fator que se compara com o modelo de curva sai de um disco de 10 % do diâmetro, e não do da tira: refeito à mão, choque a choque, com os mesmos."""
    parede, acaso, lancadas, r = superficie.da_malha(uma.malha), np.random.default_rng(7), 2000, 0.05 * DUTO.d
    no_alvo = np.flatnonzero(parede.no_alvo)
    do_meio = np.linalg.norm(parede.centros - parede.centros[no_alvo[len(no_alvo) // 2]], axis=1)
    # à volta de um lugar do alvo, no resto dele e longe dele: estes não contam, por mais que tirem. São quarenta grãos: cada um bate várias vezes
    faces = np.concatenate([acaso.choice(np.argsort(do_meio)[:60], 200), acaso.choice(no_alvo, 200), np.argsort(do_meio)[-20:]])
    n = len(faces)
    choques = Impactos(np.sort(acaso.integers(1, 41, n)), acaso.permutation(faces), np.empty(0), np.full(n, 25.0), np.full(n, 0.4))
    choques = replace(choques, posicao=parede.centros[choques.face])
    longe = do_meio[choques.face] >= np.sort(do_meio)[-20]
    w = np.where(longe, 1.0e3, 1.0) * acaso.uniform(1.0, 5.0, n) * 1.0e-12
    disco = disco_do_duto.preparar(uma, parede)
    medida = disco_do_duto.medir(disco, choques, w, lancadas)
    centros = parede.centros[parede.no_alvo]
    dentro = np.linalg.norm(centros[:, None] - choques.posicao, axis=2) <= r
    erosao = (dentro * w).sum(axis=1) / disco_erosao.areas(parede, centros, r)
    onde = int(np.argmax(erosao))
    assert (medida.disco, medida.e_lm, medida.choques) == (pytest.approx(2.0 * r), pytest.approx(erosao[onde], rel=1.0e-12), dentro[onde].sum())
    por_grao = np.bincount(choques.particula, dentro[onde] * w, minlength=lancadas + 1)[1:]
    assert dentro[onde].sum() > (por_grao > 0.0).sum()
    assert medida.erro == pytest.approx(math.sqrt(lancadas) * por_grao.std() / por_grao.sum(), rel=1.0e-9)
    # nos números, no registro e na impressão da medida; com o furo liso, nada muda
    area = disco_erosao.areas(parede, parede.centros, ra.raio_do_disco(uma))
    numeros, _mapa = ra.medir(uma, parede, area, Levados(choques, NINGUEM), lancadas, 0, duto=disco)
    assert numeros.no_duto is not None and numeros.no_duto.e_lm < numeros.pico.e_lm and ra.de_dict(numeros.para_dict()) == numeros
    assert disco_do_duto.medir(disco, choques, np.zeros(n), lancadas) is None
    assert ra.impressao(carcaca(areia=CasoAreia(disco_d=0.2))) != ra.impressao(uma)
    liso = caso("curva")
    assert disco_do_duto.preparar(liso, superficie.da_malha(liso.malha)) is None


def test_a_carcaca_exata_nao_recua(uma):
    """A tira gasta-se dos dois lados: a conta que move uma parede só diz que não serve."""
    with pytest.raises(ErroEntrada) as erro:
        recuo.exigir_furo_liso(uma)
    assert erro.value.chave == "erro.cfd.recuo_com_carcaca"
    recuo.exigir_furo_liso(caso("curva"))
