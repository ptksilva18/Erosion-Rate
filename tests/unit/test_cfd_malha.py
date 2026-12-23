"""A MALHA estruturada (core/cfd/malha_bloco.py e o que ela usa), sem o solver: fechada, com os volumes da geometria à mão, a parede
na superfície exata, a qualidade nos limites do verificador, a contagem das faces, a região do alvo e o que não se faz."""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pytest

from core.cfd import projeto_malha
from core.cfd.caso_cfd import Identidade
from core.cfd.caso_malha import CasoMalha
from core.cfd.malha_bloco import ENTRADA, PAREDE, PAREDE_ALVO, SAIDA
from tests import malha_util
from tests.malha_casos import AGUA, CASOS, GAS, GROSSA, T2, T3, D, caso, dobra, isolado, rota
from tests.unit.test_cfd_dominio import _no

R = D / 2.0


def _poligono(n: int, raio: float = R) -> tuple[float, float]:
    """(a área, ∫|x| dA) do polígono de n lados inscrito no círculo, com um vértice em x = 0 e outro em x = raio: os triângulos do
    centro a cada lado, com o centroide de cada um."""
    x = [raio * math.sin(2.0 * math.pi * j / n) for j in range(n + 1)]
    y = [raio * math.cos(2.0 * math.pi * j / n) for j in range(n + 1)]
    triangulo = raio * raio * math.sin(2.0 * math.pi / n) / 2.0
    return n * triangulo, math.fsum(triangulo * abs(x[j] + x[j + 1]) / 3.0 for j in range(n) if y[j] is not None)


# ---- a malha inteira ----------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nome", CASOS)
def test_a_malha_e_fechada_e_boa(nome):
    """As células enchem o domínio (o volume delas é o das paredes), cada uma é fechada, e a qualidade fica nos limites do
    verificador do solver, com as contas dele refeitas aqui."""
    malha = caso(nome).malha
    pontos, celulas = malha.pontos(), malha_util.hexaedros(malha)
    assert pontos.shape == (malha.n_pontos, 3) and celulas.shape == (malha.n_celulas, 8)
    assert np.array_equal(np.unique(celulas), np.arange(malha.n_pontos))          # todo ponto é de uma célula
    m = malha_util.medir(pontos, celulas)
    print(nome, malha.n_celulas, "não ortogonal", m["nao_ortogonal"].max(), "distorção", m["distorcao"].max(), "aspecto",
          m["aspecto"].max(), "menor volume", m["volumes"].min())
    assert m["volumes"].min() > 0.0 and m["fechamento"] <= 1e-15
    assert math.isclose(math.fsum(m["volumes"]), malha.volume(), rel_tol=1e-11)
    assert m["nao_ortogonal"].max() <= 70.0 and m["distorcao"].max() <= 4.0 and m["aspecto"].max() <= 1000.0
    paredes = malha.n_faces_parede
    assert m["faces_externas"] == sum(paredes.values())
    assert paredes[ENTRADA] == paredes[SAIDA] == malha.secao.n_celulas


@pytest.mark.parametrize("nome", CASOS)
def test_a_razao_entre_celulas_vizinhas(nome):
    """Ao longo de cada linha da malha a razão entre um lado e o seguinte é no máximo o crescimento pedido (1.2), onde a parede é
    lisa. No começo de uma curva o lado do intradorso encolhe de uma vez para (R − D/2)/R do da linha de centro; junto de uma quina
    da parede (o pé do cordão, a ponta do cone, o canto da boca do tê) a linha anda para o lado. A razão local ali passa do
    pedido: medida até 1.95, e 2.6 numa perna cega de 0.2 D."""
    res = caso(nome)
    razao = malha_util.maior_razao(res.malha)
    raios = [s.peca.raio(0.0) / res.caso.d for s in res.dominio.linha.segmentos]
    print(nome, razao, min(raios))
    if nome in ("tubo_reto", "riser", "solda_5"):
        assert razao <= 1.2 + 1e-9
    limite = {"te_curto": 2.7}.get(nome, 1.95)
    assert razao <= max(limite, 1.2 * min(raios) / (min(raios) - 0.5) if math.isfinite(min(raios)) else 0.0)


# a Tabela 5 do manual técnico: as entradas iniciais, num tubo de 0.0978 m
@pytest.mark.parametrize("componente, caso_, cfd, esperada", [
    ("tubo_reto", {}, {}, 1.20), ("curva", {"r": 5.0}, {}, 1.20), ("curva", {"r": 1.5}, {}, 1.51), ("curva", {"r": 0.8}, {}, 2.72),
    ("reducao", {"alfa_reducao": 30.0}, {}, 1.77), ("reducao", {"alfa_reducao": 60.0}, {}, 1.97),
    ("solda_face", {"h_solda": 0.003, "alfa_solda": 60.0}, {}, 1.67), ("te_cego", {}, {"perna_cega_d": 1.0}, 1.20),
    ("te_cego", {}, {"perna_cega_d": 0.2}, 2.18)])
def test_a_razao_com_as_entradas_iniciais(componente, caso_, cfd, esperada):
    res = isolado(componente, CasoMalha(), caso=caso_, **cfd)
    assert round(malha_util.maior_razao(res.malha), 2) == esperada


def test_a_razao_no_te_de_45_graus():
    assert round(malha_util.maior_razao(rota(dobra(45.0), T2, CasoMalha()).malha), 2) == 1.20


# as malhas do estudo (core/cfd/estudo_malha.py): a primeira célula cresce, e a da boca com ela
@pytest.mark.parametrize("muda", [{}, {"y_mais": 100.0}, {"h1_um": 400.0}, {"crescimento": 1.1}])
@pytest.mark.parametrize("alfa", [10.0, 30.0, 60.0])
def test_a_celula_na_boca_de_um_cone_e_a_primeira_da_parede(alfa, muda):
    """Dos dois lados de cada boca a célula avança ao longo do tubo a altura da primeira célula, ou um pouco menos (as células de um trecho
    são um número inteiro), e a seguinte cresce no máximo o crescimento pedido."""
    malha = isolado("reducao", replace(GROSSA, **muda), caso={"alfa_reducao": alfa}).malha
    (tubo,), h1, g = malha.tubos, malha.secao.h1, malha.secao.crescimento
    passos = np.diff(tubo.estacoes)
    bocas = [int(np.flatnonzero(tubo.estacoes == s)[0]) for s in tubo.parede.quinas]
    assert len(bocas) == 2
    for k in bocas:
        for perto, seguinte in ((passos[k - 1], passos[k - 2]), (passos[k], passos[k + 1])):
            assert 0.9 * h1 < perto <= h1 * (1.0 + 1e-9) and perto <= seguinte <= g * perto * (1.0 + 1e-9)


# ---- os volumes da geometria ----------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nome, delta, cega", [("te", 90.0, 1.0), ("te_curto", 90.0, 0.2), ("te_45", 45.0, 1.0),
                                               ("te_120", 120.0, 1.0)])
def test_o_volume_do_te(nome, delta, cega):
    """Três prismas de seção poligonal cortados pelas esquadrias. Com t = tan(δ/2), o volume até o nó é A·L menos ∫|x| de meia
    seção vezes a inclinação de cada corte: t no tronco, t e 1/t no ramal, 1/t na cega. Em tubos redondos a soma dos cortes é
    (8/3)·R³/sen δ, a metade do sólido comum a dois cilindros."""
    malha = caso(nome).malha
    dom, t = malha.dominio, math.tan(math.radians(delta) / 2.0)
    area, momento = _poligono(malha.secao.n_volta)
    fundo = R * max(1.0 / t, 0.0) + cega * D                     # a cega: do nó ao fim da boca, mais o pedido
    esperado = area * (dom.linha.comprimento + fundo) - momento / 2.0 * 2.0 * (t + 1.0 / t)
    assert math.isclose(malha.volume(), esperado, rel_tol=1e-12)
    redondo = math.pi * R * R * (dom.linha.comprimento + fundo) - 8.0 / 3.0 * R ** 3 / math.sin(math.radians(delta))
    n = malha.secao.n_volta                                       # o polígono é menor que o círculo
    assert math.isclose(malha.volume(), redondo, rel_tol=1.05 * (2.0 * math.pi / n) ** 2 / 6.0)


@pytest.mark.parametrize("nome, h, alfa", [("solda_face", 0.003, 60.0), ("solda_5", 0.003, 5.0), ("solda_alta", 0.020, 60.0)])
def test_o_volume_com_o_cordao(nome, h, alfa):
    """A parede entre duas estações é um tronco de pirâmide: Δs·(r0² + r0·r1 + r1²)/3 vezes a área do polígono de raio 1."""
    malha = caso(nome).malha
    (tubo,) = malha.tubos
    area, _ = _poligono(malha.secao.n_volta, 1.0)
    a = math.radians(alfa)
    raio = h / (1.0 - math.cos(a))
    meia = raio * math.sin(a)
    centro = malha.dominio.s0_alvo + meia
    fora = lambda s: math.sqrt(raio ** 2 - (s - centro) ** 2) - raio * math.cos(a) if abs(s - centro) < meia else 0.0   # noqa: E731
    r = np.array([R - max(fora(float(s)), 0.0) for s in tubo.estacoes])
    assert np.allclose(tubo.raios, r, rtol=1e-12)
    assert R - h <= tubo.raios.min() * (1.0 + 1e-15) and tubo.raios.min() < R - 0.99 * h
    volume = math.fsum(np.diff(tubo.estacoes) * (r[1:] ** 2 + r[1:] * r[:-1] + r[:-1] ** 2) / 3.0) * area
    assert math.isclose(malha.volume(), volume, rel_tol=1e-12)
    no_cordao = np.count_nonzero(np.abs(tubo.estacoes - centro) < meia * (1.0 + 1e-9)) - 1
    print(nome, no_cordao)
    assert no_cordao >= 12


def test_o_volume_da_reducao_e_da_curva():
    malha = caso("reducao").malha
    area, _ = _poligono(malha.secao.n_volta, 1.0)
    r2, dom = GAS.d2 / 2.0, malha.dominio
    cone = (R - r2) / math.tan(math.radians(30.0))
    esperado = area * (R * R * dom.l_montante + cone * (R * R + R * r2 + r2 * r2) / 3.0 + r2 * r2 * dom.l_jusante)
    assert math.isclose(malha.volume(), esperado, rel_tol=1e-12)
    # a curva, por Pappus: a área vezes o caminho do eixo; as cordas entre as estações tiram um pouco
    malha = caso("curva").malha
    area, _ = _poligono(malha.secao.n_volta)
    esperado = area * malha.dominio.linha.comprimento
    assert 0.9995 * esperado < malha.volume() < esperado


# ---- a parede ----------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nome", ["curva", "curva_fechada", "duas_curvas", "riser", "te", "te_45", "te_curva", "curva_te",
                                  "dois_tes"])
def test_a_parede_fica_na_superficie_exata(nome):
    """Todo ponto da parede a D/2 da linha de centro: no tubo por ela, na curva pelo toro, na catenária pela busca na linha."""
    res = caso(nome)
    malha, raio = res.malha, res.caso.d / 2.0
    for tubo in malha.tubos:
        parede, linha = tubo.pontos_da_parede(), tubo.varredura.linha
        for i, estacao in enumerate(parede[:: max(1, len(parede) // 40)]):
            k = i * max(1, len(parede) // 40)
            for p in estacao[:: max(1, len(estacao) // 8)]:
                # o ponto é perpendicular à linha num s perto do da estação: Newton em (p − c(s))·t(s) = 0
                s = float(tubo.estacoes[k])
                for _ in range(60):
                    c, t = np.array(linha.ponto(linha.dentro(s))), np.array(linha.tangente(linha.dentro(s)))
                    passo = float((p - c) @ t)
                    s = linha.dentro(s) + passo * 0.7
                    if abs(passo) < 1e-14:
                        break
                c = np.array(linha.ponto(linha.dentro(s)))
                assert abs(np.linalg.norm(p - c) - raio) <= 2e-12, (nome, k, s)


def test_o_fundo_cego_e_plano_e_a_primeira_celula_dele_e_a_da_parede():
    malha = caso("te").malha
    cega = malha.tubos[-1]
    assert cega.cego and cega.fundo_alvo and len(malha.tubos) == 3
    fundo, antes = cega.secoes(slice(-1, None))[0], cega.secoes(slice(-2, -1))[0]
    no = np.array(cega.varredura.linha.ponto(0.0))
    assert np.allclose((fundo - no)[:, 0], R + D, rtol=1e-12)            # a boca D/2 e a perna de 1 D, no sentido do tronco (+x)
    altura = (fundo - antes)[:, 0]
    assert altura.max() <= malha.celula.h1 * (1.0 + 1e-9) and altura.min() > 0.8 * malha.celula.h1


@pytest.mark.parametrize("nome", ["te", "te_45", "te_120"])
def test_os_tres_tubos_do_te_se_encontram(nome):
    """Os pontos comuns a dois tubos, calculados por cada um, são o mesmo ponto do espaço."""
    malha = caso(nome).malha
    pontos, topo = malha.pontos(), malha.topologia
    for i, tubo in enumerate(malha.tubos):
        p = tubo.secoes()
        for k in (0, tubo.n_ao_longo):
            assert np.abs(pontos[topo.numeros(i, k)] - p[k]).max() <= 1e-15 * 10.0
    # e o canto de montante da boca está a (D/2)·tan(δ/2) do nó, nos dois eixos
    delta = {"te": 90.0, "te_45": 45.0, "te_120": 120.0}[nome]
    chega = malha.tubos[0]
    recuo = (chega.pontos_da_parede()[-1] - np.array(chega.varredura.linha.ponto(chega.varredura.linha.comprimento)))[:, 0]
    assert math.isclose(recuo.min(), -R * math.tan(math.radians(delta) / 2.0), rel_tol=1e-12) and abs(recuo.max()) <= 1e-15


# ---- os tamanhos ---------------------------------------------------------------------------------------------------------------
def test_o_diametro_da_estimativa_e_o_mais_largo_do_dominio():
    """O y⁺ pedido vale onde se escoa mais devagar: numa redução é D1, e não D2; numa solda é o tubo, e não o meio do cordão. O outro
    lado, o mais estreito, dá o teto e o y⁺ que a tela mostra."""
    for nome, d_minimo in (("reducao", GAS.d2), ("solda_face", GAS.d - 0.006), ("curva", GAS.d), ("te", GAS.d)):
        c = caso(nome).malha.celula
        assert c.d == GAS.d and c.u == pytest.approx(29.3, rel=1e-14) and c.y_mais == 200.0, nome
        assert math.isclose(c.d_minimo, d_minimo, rel_tol=1e-15) and c.varia is (d_minimo != GAS.d), nome


def test_a_malha_de_uma_reducao_deixa_o_tubo_de_antes_na_regiao_da_lei_de_parede():
    """De 4 para 2 polegadas, com o y⁺ inicial: 50 no tubo de antes e perto de 190 no de depois, os dois dentro da região logarítmica.
    A redução depois do alvo também conta."""
    malha = isolado("reducao", CasoMalha(tamanho_alvo_d=0.1), caso={"d2": GAS.d / 2.0}).malha
    assert malha.celula.y_mais == 50.0 and 180.0 < malha.celula.y_mais_no_estreito < 200.0
    celula = caso("te_reducao").malha.celula
    assert celula.d == GAS.d and math.isclose(celula.d_minimo, GAS.d2, rel_tol=1e-15)


@pytest.mark.parametrize("lado, n", [(0.033, 96), (0.1, 32), (0.05, 64), (0.049, 72), (0.35, 16)])
def test_as_faces_em_volta(lado, n):
    """π/lado, no múltiplo de 8 logo acima: a corda de cada face não passa do lado pedido."""
    malha = isolado("curva", replace(GROSSA, tamanho_alvo_d=lado)).malha
    assert malha.secao.n_volta == n and n == 8 * math.ceil(math.pi / lado / 8.0)
    ao_longo, em_volta = malha.lados_do_alvo()
    assert math.isclose(em_volta, D * math.sin(math.pi / n), rel_tol=1e-9) and em_volta <= lado * D
    # no extradorso a célula é (R + D/2)/R vezes a da linha de centro
    assert ao_longo <= lado * D * (1.75 + 0.5) / 1.75 * (1.0 + 1e-9)


@pytest.mark.parametrize("nome", ["curva", "reducao", "solda_face", "tubo_reto", "duas_curvas"])
def test_a_parede_alvo_e_a_regiao_do_alvo(nome):
    malha = caso(nome).malha
    dom = malha.dominio
    (tubo,) = malha.tubos
    assert math.isclose(tubo.estacoes[tubo.alvo0], dom.s0_alvo, rel_tol=1e-9)
    assert math.isclose(tubo.estacoes[tubo.alvo1], dom.s1_alvo, rel_tol=1e-9)
    assert malha.n_faces_parede == {PAREDE_ALVO: malha.secao.n_volta * (tubo.alvo1 - tubo.alvo0),
                                    PAREDE: malha.secao.n_volta * (tubo.n_ao_longo - tubo.alvo1 + tubo.alvo0),
                                    ENTRADA: malha.secao.n_celulas, SAIDA: malha.secao.n_celulas}


def test_a_parede_alvo_do_te_tem_os_tres_tubos_e_o_fundo():
    malha = caso("te").malha
    chega, sai, cega = malha.tubos
    assert chega.alvo1 == chega.n_ao_longo > chega.alvo0 > 0 and sai.alvo0 == 0 < sai.alvo1 < sai.n_ao_longo
    assert (cega.alvo0, cega.alvo1) == (0, cega.n_ao_longo)
    assert malha.n_faces_parede[PAREDE_ALVO] == malha.secao.n_celulas + malha.secao.n_volta * (
        chega.alvo1 - chega.alvo0 + sai.alvo1 + cega.n_ao_longo)
    # um tê que não é o alvo: a perna dele é parede comum
    malha = caso("dois_tes").malha
    assert [t.fundo_alvo for t in malha.tubos if t.cego] == [True, False] and len(malha.tubos) == 5


def test_a_impressao_digital():
    """A mesma entrada dá a mesma impressão; qualquer coisa que mexe nos pontos dá outra."""
    base = isolado("curva").malha.impressao()
    assert base == caso("curva").malha.impressao() and len(base) == 64
    outras = [isolado("curva", replace(GROSSA, y_mais=51.0)), isolado("curva", replace(GROSSA, tamanho_tubo_d=0.24)),
              isolado("curva", deflexao=89.0), isolado("curva", caso={"r": 1.76}), isolado("curva", l_jusante_d=10.1),
              isolado("te_cego"), isolado("te_cego", perna_cega_d=1.1), isolado("solda_face"), isolado("solda_jusante"),
              isolado("solda_face", h_cordao=0.0031), isolado("solda_face", alfa_cordao=61.0)]
    impressoes = [r.malha.impressao() for r in outras]
    # as duas soldas têm a mesma geometria: o mesmo cordão, a mesma região, a mesma malha
    assert len({base, *impressoes}) == len(outras) and impressoes[7] == impressoes[8]


def test_a_impressao_ve_cada_numero_que_poe_os_pontos():
    """Um número do tubo mudado no último algarismo, sem mexer nos outros: a impressão é outra."""
    malha = caso("solda_te").malha

    def com(tubo) -> str:
        return replace(malha, tubos=(malha.tubos[0], tubo, *malha.tubos[2:])).impressao()

    original = malha.tubos[1]
    vistas = {malha.impressao(), com(replace(original))}
    assert len(vistas) == 1
    k = original.n_estacoes // 2
    for nome in ("estacoes", "raios", "deslocamento", "distancia"):
        tubo = replace(original, estacoes=original.estacoes.copy())
        partes = {"estacoes": tubo.estacoes, "raios": original.raios.copy(),
                  "deslocamento": original.borda_das_camadas[0].copy(), "distancia": original.borda_das_camadas[1].copy()}
        partes[nome][k] = np.nextafter(partes[nome][k], np.inf)
        tubo.__dict__.update(raios=partes["raios"], borda_das_camadas=(partes["deslocamento"], partes["distancia"]))
        vistas.add(com(tubo))
    for campo, valor in (("alvo0", original.alvo0 + 1), ("alvo1", original.alvo1 + 1), ("comeco", None), ("cego", True),
                         ("fundo_alvo", True)):
        assert getattr(original, campo) != valor
        vistas.add(com(replace(original, **{campo: valor})))
    assert len(vistas) == 10


# ---- os avisos e o que não se faz ---------------------------------------------------------------------------------------------
def _da_malha(res):
    return {a.chave.removeprefix("aviso.cfd.malha_") for a in res.avisos if a.chave.startswith("aviso.cfd.malha_")}


def test_os_avisos_da_malha():
    assert "lisa" in _da_malha(caso("flexivel")) and "lisa" not in _da_malha(caso("curva"))
    y1 = isolado("curva", replace(GROSSA, y_mais=1.0), base=AGUA)
    assert {"aspecto", "aspecto_volta", "y_baixo"} <= _da_malha(y1)
    limite = projeto_malha.ASPECTO_MAXIMO * y1.malha.celula.h1
    lados = [np.linalg.norm(np.diff(t.pontos_da_parede(), axis=0), axis=2).max() for t in y1.malha.tubos]
    assert max(lados) <= limite * (1.0 + 1e-9)                      # nenhuma célula mais comprida que o limite, na parede
    assert not {"aspecto", "aspecto_volta"} & _da_malha(caso("curva"))
    # uma curva girada em relação ao plano da outra: a simetria mais perto fica a 15° dos dois lados de 45°, que também é uma
    for giro, fora in ((30.0, 15.0), (45.0, None), (60.0, 15.0), (90.0, None)):
        g = math.radians(giro)
        res = rota([_no(0, 0, 0), _no(3, 0, 0, "curva", 1.5), _no(3, 0.8, 0, "curva", 1.5),
                    _no(3.0 + 3.0 * math.sin(g), 0.8, 3.0 * math.cos(g))], Identidade("no", 3, "curva"))
        avisos = {a.chave: a.params for a in res.avisos}
        assert ("aviso.cfd.malha_simetria" in avisos) == (fora is not None), giro
        if fora is not None:
            assert math.isclose(avisos["aviso.cfd.malha_simetria"]["angulo"], fora, rel_tol=1e-9)


def test_o_aviso_da_celula_encurtada_e_so_do_que_o_alvo_nao_refina():
    """Com h1 = 40 µm nenhuma célula passa de 38 mm na parede. A curva pede 97.8 mm: no alvo quem manda é o tamanho dele, 9.8 mm, e nada
    se encurta; numa curva fora do alvo, sim."""
    m = replace(GROSSA, h1_um=40.0, tamanho_tubo_d=0.1, tamanho_componentes_d=1.0)
    assert "aspecto" not in _da_malha(isolado("curva", m))
    duas = [_no(0, 0, 0), _no(3, 0, 0, "curva", 1.5), _no(3, 0.8, 0, "curva", 1.5), _no(3, 0.8, 3)]
    assert "aspecto" in _da_malha(rota(duas, Identidade("no", 3, "curva"), m))


def test_o_limite_dos_indices_de_32_bits():
    """12 números por célula (3 faces de 4 pontos) têm de caber em 2³¹ − 1."""
    assert projeto_malha.cabe_em_32_bits(178_956_970) and not projeto_malha.cabe_em_32_bits(178_956_971)


def _recusa(res, chave):
    assert res.malha is None and res.sem_malha.chave == "erro.cfd." + chave, res.sem_malha
    (aviso,) = [a for a in res.avisos if a.chave == "aviso.cfd.sem_malha"]
    assert aviso.params["motivo"] is res.sem_malha and res.dominio.linha.comprimento > 0.0       # o corte continua valendo
    return res.sem_malha.params


def test_o_que_nao_tem_malha():
    assert _recusa(isolado("sonda"), "malha_peca")["componente"] == "sonda"
    # a sonda fora do alvo, mas dentro do corte
    nos = [_no(0, 0, 0), _no(3, 0, 0, "curva", 1.5), _no(3, 0.8, 0, "sonda"), _no(3, 4, 0)]
    assert _recusa(rota(nos, Identidade("no", 2, "curva")), "malha_peca")["componente"] == "sonda"
    for graus in (30.0, 150.0):
        p = _recusa(rota(dobra(graus), T2), "malha_te_angulo")
        assert math.isclose(p["angulo"], graus, rel_tol=1e-9) and (p["minimo"], p["maximo"]) == (45.0, 135.0) and p["n"] == 2
    p = _recusa(isolado("curva", replace(GROSSA, h1_um=30_000.0)), "malha_h1")
    assert math.isclose(p["h"], 30.0, rel_tol=1e-12) and math.isclose(p["maximo"], 1e3 * R / 2.0, rel_tol=1e-12)
    p = _recusa(isolado("curva", replace(GROSSA, h1_um=1000.0, camadas=20)), "malha_camadas")
    assert p["n"] == 20 and math.isclose(p["espessura"], (1.2 ** 20 - 1.0) / 0.2, rel_tol=1e-12)
    p = _recusa(isolado("te_cego", CasoMalha(y_mais=0.5, tamanho_alvo_d=0.1)), "malha_aspecto_fundo")
    assert p["valor"] > p["maximo"] == 1000.0


def test_um_te_sem_espaco():
    """Dois tês a 0.11 m: entre as bocas sobram 0.11 − D = 12.2 mm, e cada zona pede 0.1 D = 9.78 mm. Faltam 7.36 mm; com
    eles, a malha existe."""
    nos = lambda y: [_no(0, 0, 0), _no(3, 0, 0, "te_cego"), _no(3, y, 0, "te_cego"), _no(3, y, 3)]   # noqa: E731
    p = _recusa(rota(nos(0.11), T2), "malha_te_perto_no")
    assert math.isclose(p["falta"], 0.2 * D - (0.11 - D), rel_tol=1e-9) and p["n"] in (2, 3)
    assert rota(nos(0.11 + p["falta"] + 1e-6), T2).malha is not None


def test_dois_tes_fora_das_linhas_da_malha():
    """O ramal do segundo tê a 30° do plano do primeiro: a dobra dele não cai numa linha da seção. A 90°, cai."""
    def girado(graus):
        g = math.radians(graus)
        return rota([_no(0, 0, 0), _no(3, 0, 0, "te_cego"), _no(3, 1, 0, "te_cego"),
                     _no(3.0 + 3.0 * math.cos(g), 1, 3.0 * math.sin(g))], T3, l_montante_d=20.0)
    p = _recusa(girado(30.0), "malha_tes_girados")
    assert math.isclose(p["angulo"], 30.0, rel_tol=1e-9)
    assert girado(90.0).malha is not None


def test_a_malha_nao_tem_limite_de_tamanho():
    """O programa roda em qualquer máquina: uma malha enorme é dimensionada e contada, e quem decide é o usuário. Só um comprimento
    ao longo do tubo que é um engano de digitação (mais de 2 milhões de células numa linha) é recusado."""
    fina = isolado("curva", CasoMalha(tamanho_alvo_d=0.004, tamanho_componentes_d=0.004, tamanho_tubo_d=0.01))
    print(fina.malha.n_celulas)
    assert fina.malha.n_celulas > 100_000_000
    grande = isolado("tubo_reto", CasoMalha(tamanho_tubo_d=0.002), l_jusante_d=5000.0)
    assert _recusa(grande, "malha_estacoes")["maximo"] == 2_000_000
