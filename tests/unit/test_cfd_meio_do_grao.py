"""O QUE O GRÃO ENCONTRA (core/cfd/meio_do_grao.py): a distância até a parede de verdade e a normal dela, e a lei de parede em toda altura. A
referência é um escoamento de que se sabe a velocidade, posto nas células da malha (tests/graos_util.py)."""
from __future__ import annotations

import functools
import math
from dataclasses import replace

import numpy as np
import pytest

from core.cfd import aceleracao, quinas, secao_malha
from core.cfd.contorno import K, OMEGA
from core.cfd.dominio import ResultadoCFD
from core.cfd.meio_do_grao import Meio, lei
from core.cfd.tetraedros import CENTRO
from core.dnv.avisos import ErroEntrada
from tests.graos_util import C_MU, E, KAPPA, NU, U_TAU, Escoamento, log, nu_w, perto_da_parede, ver
from tests.malha_casos import GROSSA, isolado

TOL = 1.0e-10
# uma primeira célula alta: nela cabe o que há entre a face plana da malha e a parede de verdade
ALTA = replace(GROSSA, y_mais=1000.0)
COMPONENTES = ("tubo_reto", "curva", "reducao", "te_cego", "solda_face")


@functools.lru_cache(maxsize=None)
def corte(componente: str) -> ResultadoCFD:
    return isolado(componente, ALTA, l_montante_d=1.0)


@functools.lru_cache(maxsize=None)
def escoa(componente: str) -> Escoamento:
    """Com a lei logarítmica de uma parede lisa; ninguém muda o que ele guarda."""
    return Escoamento(corte(componente).malha, log(), da_face=nu_w())


@functools.lru_cache(maxsize=None)
def meio(componente: str) -> Meio:
    """Para grãos do tamanho de duas das primeiras células."""
    return escoa(componente).meio(1.0e-5, 2.0 * _y_c(componente))


def _y_c(componente: str) -> float:
    return float(np.nanmin(escoa(componente).altura))


def _longe_das_quinas(componente: str, i: int, camadas: np.ndarray) -> np.ndarray:
    """As camadas do tubo `i` que não encostam no plano de nenhuma, nem numa ponta em que a curvatura da linha muda de uma vez. Num tê, a boca do
    outro tubo abre-se até meio diâmetro do encontro deles."""
    tubo, d = corte(componente).malha.tubos[i], corte(componente).caso.d
    perto = {0, tubo.n_ao_longo - 1, *(lado.camada + d for x in quinas.encontros(corte(componente).malha) for lado in (x.a, x.b) if lado.tubo == i
                                       for d in (-1, 0, 1))}
    t = tubo.varredura.triedros(tubo.estacoes)[:, 1]
    vira = np.linalg.norm(np.diff(t, axis=0), axis=1) > 1.0e-9
    perto |= {int(j) + d for j in np.flatnonzero(vira[1:] != vira[:-1]) for d in (0, 1)}
    if corte(componente).malha.tes:
        meio_dela = (tubo.estacoes[1:] + tubo.estacoes[:-1]) / 2.0
        do_encontro = tubo.estacoes[-1] - meio_dela if i == corte(componente).malha.tes[0].chega else meio_dela
        perto |= set(np.flatnonzero(do_encontro < 0.6 * d).tolist())
    return ~np.isin(camadas, sorted(perto))


def _sorteados(componente: str, i: int, de: float, ate: float, n: int = 3000):
    """(pontos longe das quinas, a altura de cada um), entre `de` e `ate` alturas do centro da primeira célula."""
    altura = np.random.default_rng(i).uniform(de, ate, n) * _y_c(componente)
    p = perto_da_parede(corte(componente).malha, i, altura, semente=i + 1)
    longe = _longe_das_quinas(componente, i, p.camada)
    assert longe.sum() > n // 3
    return type(p)(*(x[longe] for x in p)), altura[longe]


# ---- a parede de verdade ------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("componente", COMPONENTES)
def test_a_distancia_ate_a_parede_e_a_da_superficie_exata(componente):
    """Numa volta de 32 faces a parede passa 0.0024·D do meio de cada uma, quase metade da altura da primeira célula: a altura do programa erra
    cem vezes menos que isso, e a normal, décimos de grau, contra os 5.6° de meia face. No cordão, de raio 0.06·D, cabem dez células."""
    d, folga = corte(componente).caso.d, 6.0 if componente == "solda_face" else 1.0
    for i in range(len(corte(componente).malha.tubos)):
        p, altura = _sorteados(componente, i, 0.75, 1.8)
        visto = ver(meio(componente), p.celula, p.posicao)
        assert np.abs(visto.altura - altura).max() < folga * 3.0e-5 * d
        assert np.linalg.norm(visto.normal - p.normal, axis=1).max() < folga * math.radians(0.25)


def test_na_emenda_de_uma_curva_a_altura_ainda_e_a_da_parede():
    """Onde a curvatura muda de uma vez, a normal do canto é a média das duas: a altura erra um décimo do vão entre a face e a parede."""
    p, altura = _sorteados("curva", 0, 0.75, 1.8)
    p = perto_da_parede(corte("curva").malha, 0, altura, semente=9)
    assert np.abs(ver(meio("curva"), p.celula, p.posicao).altura - altura).max() < 3.0e-4 * corte("curva").caso.d


def test_a_altura_e_zero_na_parede_da_malha_e_a_do_fundo_e_a_do_plano():
    m = meio("te_cego")
    malha = corte("te_cego").malha
    n_lados = malha.secao.n_volta * sum(tubo.n_ao_longo for tubo in malha.tubos)
    fundo = slice(n_lados, len(escoa("te_cego").parede))
    assert not m.junto.altura[:n_lados, [1, 2, 5, 6]].any() and np.abs(m.junto.altura[fundo, 4:CENTRO]).max() < 1.0e-15
    parede = escoa("te_cego").parede
    normal = parede.normais[fundo][0]
    assert np.abs(parede.normais[fundo] - normal).max() < 1.0e-12 and (m.junto.normal[fundo] == parede.normais[fundo][:, None]).all()
    centros = m.tetra.centros[np.flatnonzero(np.isin(m.junto.linhas, np.arange(n_lados, len(parede))).any(axis=1))]
    assert np.sort(m.junto.altura[fundo, CENTRO]) == pytest.approx(np.sort((parede.centros[fundo][0] - centros) @ normal), rel=1.0e-9)


@pytest.mark.parametrize("componente", COMPONENTES)
def test_o_vao_e_o_maior_entre_a_face_plana_e_a_parede(componente):
    """Contra sessenta pontos da superfície exata em cima de cada face. No tubo reto ele é o de um arco: um quarto de D vezes sen²(π/n)."""
    malha, parede, m = corte(componente).malha, escoa(componente).parede, meio(componente)
    for i, tubo in enumerate(malha.tubos):
        p = perto_da_parede(malha, i, np.zeros(60 * malha.secao.n_volta * tubo.n_ao_longo), semente=3)
        face = m.junto.face[m.junto.linhas[p.celula, 0]]
        maior = np.full(len(parede), -np.inf)
        np.maximum.at(maior, face, ((p.posicao - parede.centros[face]) * parede.normais[face]).sum(axis=1))
        vistas = np.flatnonzero(np.bincount(face, minlength=len(parede)) > 30)
        razao = maior[vistas] / m.junto.vao[vistas]
        assert len(vistas) > 0.98 * len(np.unique(face)) and np.median(razao) == pytest.approx(1.0, abs=5.0e-3)
        assert 0.75 < razao.min() and razao.max() < 1.1                 # longe de 1, só nas emendas em que a curvatura muda de uma vez
    if componente == "tubo_reto":
        assert m.junto.vao == pytest.approx(corte(componente).caso.d * math.sin(math.pi / malha.secao.n_volta) ** 2 / 4.0, rel=TOL)
    if componente == "te_cego":
        fundo = slice(malha.secao.n_volta * sum(tubo.n_ao_longo for tubo in malha.tubos), len(parede))
        assert not m.junto.vao[fundo].any()


def test_a_altura_guarda_se_ate_onde_nao_se_sabe_se_um_grao_esta_encostado():
    """Numa malha de primeira célula baixa o vão passa dela. Um grão que não chega à segunda camada ainda se vê a essa altura, em qualquer lugar."""
    malha = isolado("tubo_reto", GROSSA, l_montante_d=1.0).malha
    e = Escoamento(malha, log())
    m = e.meio(1.0e-7)
    vao = float(m.junto.vao.max())
    camadas = (m.junto.linhas[:, 0] >= 0).sum() / malha.secao.n_volta / malha.tubos[0].n_ao_longo
    primeira = m.junto.altura[:len(m.junto.velocidade), [0, 3, 4, 7]].max()
    p = perto_da_parede(malha, 0, np.full(500, vao))
    face = m.junto.face[m.junto.linhas[p.celula, 0]]
    na_malha = ((p.posicao - e.parede.centros[face]) * e.parede.normais[face]).sum(axis=1) < -1.0e-3 * vao       # no meio da face, a parede dela
    altura = ver(m, p.celula[na_malha], p.posicao[na_malha]).altura
    assert camadas > 1.0 and primeira < vao and na_malha.sum() > 400 and np.abs(altura - vao).max() < 0.02 * vao


def test_so_se_guarda_a_altura_das_camadas_a_que_o_maior_grao_chega():
    e = escoa("curva")
    volta, y_c = e.malha.secao.n_volta, _y_c("curva")
    camadas = [(e.meio(1.0e-5, vezes * y_c).junto.linhas[:, 0] >= 0).sum() / volta / e.malha.tubos[0].n_ao_longo for vezes in (0.1, 2.5, 5.0)]
    assert camadas[0] == 1.0 and camadas[0] < camadas[1] < camadas[2]


def test_um_grao_maior_que_os_aneis_nao_se_calcula():
    e = escoa("curva")
    volta, aneis = e.malha.secao.n_volta, e.malha.secao.n_aneis
    pontos = e.malha.tubos[0].secoes()
    eixo = e.malha.tubos[0].varredura.triedros(e.malha.tubos[0].estacoes)[:, 0]
    borda = float((np.linalg.norm(pontos[:, :volta] - eixo[:, None], axis=2)
                   - np.linalg.norm(pontos[:, (aneis - 1) * volta:aneis * volta] - eixo[:, None], axis=2)).min())
    e.meio(1.0e-5, 0.98 * borda)
    with pytest.raises(ErroEntrada) as erro:
        e.meio(1.0e-5, 1.02 * borda)
    assert erro.value.chave == "erro.cfd.grao_grande"
    assert erro.value.params == {"raio": pytest.approx(1.02e6 * borda), "altura": pytest.approx(1.0e6 * borda, rel=5.0e-3)}


# ---- a lei de parede ----------------------------------------------------------------------------------------------------------------------------
def test_a_lei():
    """L é 1 no centro da célula, zero na parede, a reta da subcamada até onde ela cruza a logarítmica, e a reta y/y_c sem lei nenhuma."""
    excesso, lam = np.array([40.0]), np.array([math.log(E * 400.0)])
    assert lei(np.array([1.0]), excesso, lam) == 1.0 and lei(np.array([0.0]), excesso, lam) == 0.0
    assert lei(np.array([1.0e-3]), excesso, lam) == pytest.approx(0.04, rel=TOL)
    assert lei(np.array([0.2]), excesso, lam) == pytest.approx(1.0 + math.log(0.2) / lam[0], rel=TOL)
    x = np.linspace(0.0, 1.0, 10_001)
    assert (np.diff(lei(x, np.full(10_001, 40.0), np.full(10_001, lam[0]))) >= 0.0).all()
    assert np.array_equal(lei(x, np.full(10_001, 1.0), np.full(10_001, np.inf)), x)


def _embaixo_do_centro(e: Escoamento, m: Meio, n: int = 2000) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(a célula, a face, o ponto) de pontos entre o centro da primeira célula do tubo e a face da parede embaixo dele."""
    r = np.random.default_rng(4)
    face = r.integers(0, e.malha.secao.n_volta * e.malha.tubos[0].n_ao_longo, n)
    camada, j = np.divmod(face, e.malha.secao.n_volta)
    celula = camada * e.malha.secao.n_celulas + j
    a, b, c = r.uniform(0.0, 1.0, (3, n, 1))
    aresta = m.tetra.pontos[m.tetra.celulas[celula][:, [1, 5]]]        # ao longo do tubo: ela está na parede de verdade
    na_face = a * aresta[:, 0] + (1.0 - a) * aresta[:, 1]
    na_face += b ** 4 * (e.parede.centros[face] - na_face)
    return celula, face, na_face + c ** 4 * (m.tetra.centros[celula] - na_face)


@pytest.mark.parametrize("e_linha", [E, E / 20.0], ids=["lisa", "rugosa"])
def test_abaixo_do_centro_da_primeira_celula_vale_a_lei_logaritmica(e_linha):
    """Num tubo reto, a velocidade ao longo dele em toda altura é a da lei com o mesmo E, que ninguém diz ao programa: ele a tira da
    viscosidade que o solver pôs na face. Mais perto da parede que o cruzamento, vale a tensão da face, u⁺ = y⁺."""
    e = Escoamento(corte("tubo_reto").malha, log(e_linha), da_face=nu_w(e_linha))
    m = e.meio()
    celula, face, posicao = _embaixo_do_centro(e, m)
    visto = ver(m, celula, posicao)
    passa = m.junto.altura[face, CENTRO] / e.altura[celula]           # a altura que o centro tem para o solver é a em cima da face plana
    y_mais = visto.altura / passa * U_TAU / NU
    esperado = U_TAU * np.minimum(y_mais, np.maximum(np.log(np.maximum(e_linha * y_mais, 1.0e-300)) / KAPPA, 0.0))
    assert np.abs(np.linalg.norm(visto.velocidade, axis=1) - esperado).max() < 1.0e-9 * esperado.max()
    assert (y_mais < 11.0).sum() > 30 and (y_mais > 100.0).sum() > 300


@pytest.mark.parametrize("componente", ["curva", "reducao"])
def test_a_lei_vale_nas_paredes_curvas_e_ao_longo_delas(componente):
    """O mesmo até a borda da primeira célula, com a velocidade na parede de verdade: nenhuma parte dela vai contra a parede."""
    p, altura = _sorteados(componente, 0, 0.75, 1.3)
    m = meio(componente)
    visto = ver(m, p.celula, p.posicao)
    modulo, face = np.linalg.norm(visto.velocidade, axis=1), m.junto.linhas[visto.celula, 0]
    passa = m.junto.altura[face, CENTRO] / escoa(componente).altura[visto.celula]
    assert np.abs(modulo / log()(altura / passa) - 1.0).max() < 0.02
    assert np.abs((visto.velocidade * p.normal).sum(axis=1) / modulo).max() < 0.01


def test_onde_nao_ha_lei_de_parede_a_velocidade_cresce_com_a_altura():
    """Um escoamento laminar junto da parede: u = a·y, sem k nem ω."""
    e = Escoamento(corte("tubo_reto").malha, lambda y: 3000.0 * y, k=None)
    m = e.meio()
    celula, face, posicao = _embaixo_do_centro(e, m)
    visto = ver(m, celula, posicao)
    assert m.turbulencia is None and np.isinf(m.junto.lam).all()
    esperado = 3000.0 * e.altura[celula] * visto.altura / m.junto.altura[face, CENTRO]
    assert np.abs(np.linalg.norm(visto.velocidade, axis=1) - esperado).max() < TOL * esperado.max()


def test_a_parte_perpendicular_a_parede_cai_em_linha_reta():
    """O fluido que vai contra a parede: à altura y sobra a parte y/y_c dele, e não a da lei."""
    e = Escoamento(corte("tubo_reto").malha, log(), da_face=nu_w())
    n = e.malha.secao.n_volta * e.malha.tubos[0].n_ao_longo
    primeiras = np.flatnonzero(np.arange(len(e.tetra)) % e.malha.secao.n_celulas < e.malha.secao.n_volta)
    e.velocidade[primeiras] += 2.0 * e.parede.normais[:n]
    m = e.meio()
    celula, face, posicao = _embaixo_do_centro(e, m)
    visto = ver(m, celula, posicao)
    contra = (visto.velocidade * visto.normal).sum(axis=1)
    assert np.abs(contra - 2.0 * visto.altura / m.junto.altura[face, CENTRO]).max() < 0.02


def test_na_quina_nenhum_fluido_entra_na_parede_do_outro_lado():
    """O escoamento de cada lado da boca do cone acompanha a parede dele: na célula encostada nela, também junto do plano da quina."""
    m, malha = meio("reducao"), corte("reducao").malha
    volta = malha.secao.n_volta
    maior = 0.0
    for encontro in quinas.encontros(malha):
        for x in (encontro.a, encontro.b):
            faces = x.camada * volta + np.arange(volta)
            u, n = m.junto.velocidade[faces][:, [1, 2, 5, 6]], m.junto.normal[faces][:, [1, 2, 5, 6]]
            assert np.abs((u * n).sum(axis=2)).max() < 5.0e-3 * np.linalg.norm(u, axis=2).min()
        a, b = (m.junto.normal[x.camada * volta][5 if x.ponta else 1] for x in (encontro.a, encontro.b))
        maior = max(maior, math.degrees(math.acos(float(a @ b))))
    assert maior == pytest.approx(30.0, abs=0.1), "a normal da quina tem de ser a de cada lado dela"


def test_no_canto_do_fundo_valem_as_duas_paredes():
    """O fluido que corre ao longo do fundo e do lado da perna cega: nas células do canto ele para nas duas paredes, e a velocidade é perto da
    da célula de cima na face entre elas. Com a lei de uma parede só, seria o dobro."""
    e, m = escoa("te_cego"), meio("te_cego")
    dois = np.flatnonzero((m.junto.linhas >= 0).all(axis=1) & (m.junto.linhas[:, 0] < len(e.parede)))
    dois = dois[m.junto.linhas[dois, 1] < len(e.parede)]
    volta = e.malha.secao.n_volta
    assert len(dois) == volta
    r = np.random.default_rng(3)
    cantos = m.tetra.pontos[m.tetra.celulas[dois]]
    fundo, cima = cantos[:, 4:].mean(axis=1), cantos[:, :4].mean(axis=1)
    lado = cantos[:, [1, 5]].mean(axis=1)                              # na aresta da face, que está na parede de verdade
    centro = m.tetra.centros[dois]
    perto = 1.0e-4
    no_centro = np.linalg.norm(ver(m, dois, centro).velocidade, axis=1)
    assert np.abs(no_centro - np.linalg.norm(e.velocidade[dois], axis=1)).max() < TOL * no_centro.max()
    for parede in (fundo, lado):
        ali = ver(m, dois, parede + perto * (centro - parede))
        assert np.linalg.norm(ali.velocidade, axis=1).max() < 0.05 * no_centro.min()
    dentro = cima + r.uniform(-0.3, 0.3, (volta, 1)) * (lado - centro)
    para_cima = 1.0e-6 * (cima - centro)
    antes, depois = (ver(m, dois, dentro + s * para_cima) for s in (-1.0, 1.0))
    assert (antes.celula == dois).all() and (depois.celula == dois - e.malha.secao.n_celulas).all()
    assert np.abs(antes.velocidade - depois.velocidade).max() < 0.05 * no_centro.max()


# ---- longe da parede ----------------------------------------------------------------------------------------------------------------------------
def test_no_centro_de_cada_celula_o_campo_e_o_do_solver_e_nao_salta_na_face_dela():
    """Na primeira célula, em que o que se interpola é a velocidade dividida pela lei, fica um salto do tamanho do erro da malha."""
    e, m = escoa("curva"), meio("curva")
    r = np.random.default_rng(2)
    quais = r.choice(len(e.tetra), 2000, replace=False)
    visto = ver(m, quais, m.tetra.centros[quais])
    assert np.abs(visto.velocidade - e.velocidade[quais]).max() < 1.0e-9
    assert np.abs(visto.turbulencia - np.stack([e.turbulencia[K], 1.0 / (C_MU * e.turbulencia[OMEGA])], axis=1)[quais]).max() < 1.0e-9
    # dos dois lados da face de uma célula com a vizinha, o mesmo
    tem = quais[m.tetra.vizinhas[quais, 1] >= 0]
    na_face = m.tetra.pontos[m.tetra.celulas[tem][:, [4, 5, 6]]].mean(axis=1)
    lado = 1.0e-7 * (m.tetra.centros[tem] - na_face)
    a, b = ver(m, tem, na_face + lado), ver(m, tem, na_face - lado)
    primeira = tem % e.malha.secao.n_celulas < e.malha.secao.n_volta
    salto = np.linalg.norm(a.velocidade - b.velocidade, axis=1)
    assert (a.celula != b.celula).all() and salto[~primeira].max() < 1.0e-5
    assert salto[primeira].max() < 0.01 * np.linalg.norm(a.velocidade[primeira], axis=1).min()


def test_o_tempo_da_turbulencia_cai_a_zero_na_parede():
    """k/ε = 1/(C_µ·ω) vai em linha reta de zero, na parede, ao valor do centro da primeira célula; k é o mesmo."""
    e, m = escoa("tubo_reto"), meio("tubo_reto")
    celula, face, posicao = _embaixo_do_centro(e, m)
    visto = ver(m, celula, posicao)
    no_centro = 1.0 / (C_MU * e.turbulencia[OMEGA][celula])
    assert visto.turbulencia[:, 0] == pytest.approx(U_TAU ** 2 / math.sqrt(C_MU), rel=TOL)
    embaixo = ((e.parede.centros[face] - posicao) * e.parede.normais[face]).sum(axis=1) / e.altura[celula]
    assert visto.turbulencia[:, 1] == pytest.approx(no_centro * embaixo, rel=1.0e-6, abs=1.0e-15)


# ---- a aceleração -------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("vezes", [0.3, 3.0], ids=["na primeira célula", "acima dela"])
def test_a_aceleracao_usa_a_velocidade_a_altura_do_centro_do_grao(vezes, monkeypatch):
    """O que core/cfd/aceleracao.py recebe de cada face da parede: a velocidade à altura d/2, e essa altura."""
    e = Escoamento(corte("tubo_reto").malha, log(), da_face=nu_w())
    raio, recebeu = vezes * _y_c("tubo_reto"), {}
    calcular = aceleracao.calcular

    def ouvir(malha, parede, velocidade, no_raio, altura, encontros):
        recebeu.update(no_raio=no_raio, altura=altura)
        return calcular(malha, parede, velocidade, no_raio, altura, encontros)

    monkeypatch.setattr(aceleracao, "calcular", ouvir)
    e.meio(raio)
    n = e.malha.secao.n_volta * e.malha.tubos[0].n_ao_longo
    modulo = np.linalg.norm(recebeu["no_raio"][:n], axis=1)
    assert recebeu["altura"] == raio
    if vezes < 1.0:
        assert np.abs(modulo - log()(raio)).max() < TOL * modulo.max()
    else:                                                                # entre dois centros, em linha reta
        assert np.abs(modulo / log()(raio) - 1.0).max() < 0.02 and modulo.min() > log()(_y_c("tubo_reto"))


def test_a_aceleracao_na_altura_do_grao_e_a_calculada_ali():
    """O valor posto na parede é o que faz a reta até o centro da célula passar, à altura d/2, pelo da conta."""
    e = Escoamento(corte("curva").malha, log(), da_face=nu_w())
    raio = 0.5 * _y_c("curva")
    m = e.meio(raio)
    a = aceleracao.calcular(e.malha, e.parede, e.lugares.em_ordem(e.malha, e.no_solver(e.velocidade)),
                            _a_altura(e, raio), raio, quinas.encontros(e.malha))
    faces = np.arange(len(e.parede))
    camada, j = np.divmod(faces, e.malha.secao.n_volta)
    celula = camada * e.malha.secao.n_celulas + j
    y_c = e.altura[celula]
    posicao = e.parede.centros + (raio / y_c)[:, None] * (m.tetra.centros[celula] - e.parede.centros)
    visto = ver(m, celula, posicao).aceleracao
    meio_da_curva = _longe_das_quinas("curva", 0, camada)
    tamanho = np.linalg.norm(a.parede, axis=1).max()
    assert np.abs(visto - a.parede)[meio_da_curva].max() < 0.05 * tamanho and tamanho > 100.0


def _a_altura(e: Escoamento, raio: float) -> np.ndarray:
    """A velocidade da lei a essa altura em cima de cada face do lado."""
    primeiras = np.flatnonzero(np.arange(len(e.tetra)) % e.malha.secao.n_celulas < e.malha.secao.n_volta)
    u = e.velocidade[primeiras]
    return u / np.linalg.norm(u, axis=1, keepdims=True) * log()(raio)


def test_a_media_dos_cantos_da_secao_e_a_das_celulas_em_volta():
    from core.cfd import meio_do_grao
    malha = corte("te_cego").malha
    q = secao_malha.quadrilateros(malha.secao)
    constante = np.tile([1.0, 2.0, 3.0], (len(q), 1))
    assert np.abs(meio_do_grao._nos_cantos_da_secao(malha, constante) - [1.0, 2.0, 3.0]).max() < 1.0e-14
