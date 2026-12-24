"""DE ONDE A AREIA PARTE E O QUE A CONTA RECEBE DELA (core/cfd/caso_areia.py, gravidade.py, injecao_areia.py, lancamento.py), com as contas
refeitas à mão."""
from __future__ import annotations

import math
from dataclasses import replace
from statistics import NormalDist

import numpy as np
import pytest

from core.cfd import caso_areia, caso_cfd, gravidade, injecao_areia, lancamento, ordem_celulas, secao_malha
from core.cfd.caso_areia import CasoAreia
from core.cfd.caso_cfd import CasoCFD
from core.cfd.caso_escoamento import LAMINAR, CasoEscoamento
from core.cfd.dominio import ResultadoCFD
from core.cfd.malha_bloco import centro_e_area
from core.cfd.ricochete import CONSTANTE, FORDER, GRANT_TABAKOFF
from core.dnv.avisos import ErroEntrada
from tests.malha_casos import AGUA, CASOS, GROSSA, caso, isolado

TOL = 1.0e-12


def _com(areia: dict | None = None, **outras) -> ResultadoCFD:
    """A curva dos ensaios, com outras entradas da areia; `outras`: na análise de erosão de baixo."""
    return isolado("curva", caso=outras, areia=CasoAreia(**(areia or {})))


# ---- as entradas ------------------------------------------------------------------------------------------------------------------------
def test_as_entradas_vao_e_voltam():
    outra = CasoAreia(80_000, 7, 2.5, 0.05, FORDER, 0.7, 0.9, 2.0, False, 0.2, 0.2, 1.3, 2.0, gravidade.VIRA_PARA_CIMA)
    for e in (CasoAreia(), outra):
        assert caso_areia.validar(e.para_dict()) == e and set(e.para_dict()) == set(caso_areia.CHAVES)
    # um projeto de antes da areia não tem a chave: ganha os valores iniciais
    antigo = {c: v for c, v in CasoCFD().para_dict().items() if c != "areia"}
    assert caso_cfd.validar(antigo).areia == CasoAreia()


def test_uma_analise_de_antes_dos_modelos_fica_como_era():
    """As restituições constantes, que eram o único ricochete, e a parede lisa; e o valor inicial de uma nova é outro."""
    antiga = {c: v for c, v in CasoAreia(e_normal=0.8).para_dict().items() if c not in ("ricochete", "aspereza")}
    lida = caso_areia.validar(antiga)
    assert (lida.ricochete, lida.aspereza, lida.e_normal) == (CONSTANTE, 0.0, 0.8) and CasoAreia().ricochete == GRANT_TABAKOFF


def test_os_valores_iniciais_sao_os_da_referencia():
    """O mínimo de partículas, σ = 0.1·d50, a restituição 1.0 ao longo da parede e entre 0.8 e 0.9 contra ela, e a mancha de 10 % do
    diâmetro, que é também o mínimo que se aceita."""
    a = CasoAreia()
    assert (a.particulas, a.espalhamento, a.e_paralela, a.disco_d, a.turbulencia) == (50_000, 0.1, 1.0, 0.1, True)
    assert 0.8 <= a.e_normal <= 0.9


@pytest.mark.parametrize("mudanca, chave", [
    ({"particulas": 49_999}, "erro.fora_do_dominio"), ({"particulas": 50_000.0}, "erro.analise.opcao"), ({"particulas": True}, "erro.analise.opcao"),
    ({"rodadas": 0}, "erro.fora_do_dominio"), ({"erro_pct": 0.0}, "erro.fora_do_dominio"), ({"erro_pct": float("nan")}, "erro.nao_finito"),
    ({"espalhamento": 0.16}, "erro.fora_do_dominio"), ({"e_normal": 1.01}, "erro.fora_do_dominio"), ({"e_paralela": -0.1}, "erro.fora_do_dominio"),
    ({"courant": 0.0}, "erro.fora_do_dominio"), ({"disco_d": 0.09}, "erro.fora_do_dominio"), ({"razao_malha": 0.9}, "erro.fora_do_dominio"),
    ({"razao_malha": 1.0, "razao_primeira": 1.0}, "erro.cfd.razoes_um"), ({"turbulencia": 1}, "erro.analise.opcao"),
    ({"posicao": "de_lado"}, "erro.analise.opcao"), ({"ricochete": "outro"}, "erro.analise.opcao"), ({"aspereza": 10.1}, "erro.fora_do_dominio"),
    ({"aspereza": -1.0}, "erro.fora_do_dominio"), ({"outra": 1}, "erro.caso_chave_desconhecida")])
def test_as_entradas_que_se_recusam(mudanca, chave):
    with pytest.raises(ErroEntrada) as erro:
        caso_areia.validar({**CasoAreia().para_dict(), **mudanca})
    assert erro.value.chave == chave


def test_uma_das_razoes_pode_ser_um():
    assert caso_areia.validar({**CasoAreia().para_dict(), "razao_malha": 1.0}).razao_primeira == 1.5


# ---- a gravidade --------------------------------------------------------------------------------------------------------------------------
def test_a_gravidade_em_cada_posicao():
    """O componente sozinho começa com o escoamento em +x e vira para +y: subir é ter a gravidade contra o x, virar para cima, contra o y."""
    g = 9.80665
    curva = {posicao: np.array(gravidade.vetor(posicao, True)) for posicao in gravidade.POSICOES}
    esperado = {"deitado": (0, 0, -g), "entra_subindo": (-g, 0, 0), "entra_descendo": (g, 0, 0), "vira_para_cima": (0, -g, 0),
                "vira_para_baixo": (0, g, 0)}
    assert set(curva) == set(esperado) and all(np.array_equal(curva[p], esperado[p]) for p in curva)
    # numa rota e num riser quem diz é a geometria deles, com o z para cima
    assert all(gravidade.vetor(posicao, False) == gravidade.vetor("deitado", True) for posicao in gravidade.POSICOES)


def test_a_gravidade_de_uma_rota_nao_muda_com_a_posicao():
    de_rota = caso("te_45")
    outra = replace(de_rota, entradas=replace(de_rota.entradas, areia=CasoAreia(posicao=gravidade.ENTRA_SUBINDO)))
    assert lancamento.peso(outra) == lancamento.peso(de_rota) == (0.0, 0.0, -9.80665)
    assert lancamento.peso(_com({"posicao": gravidade.ENTRA_SUBINDO})) == (-9.80665, 0.0, 0.0)
    linha = _com().dominio.linha
    assert np.allclose(linha.tangente(0.0), (1.0, 0.0, 0.0)) and np.allclose(linha.tangente(linha.comprimento), (0.0, 1.0, 0.0), atol=1e-9)


# ---- a sequência e os diâmetros -------------------------------------------------------------------------------------------------------------
def test_a_sequencia():
    """k = 6 é 110 na base 2, 20 na 3, 11 na 5 e 6 na 7: ao contrário e depois da vírgula, 3/8, 2/9, 6/25 e 6/7."""
    assert injecao_areia.sequencia(6, 1)[0] == pytest.approx([3 / 8, 2 / 9, 6 / 25, 6 / 7], rel=TOL)
    assert injecao_areia.sequencia(1, 4)[:, 0] == pytest.approx([1 / 2, 1 / 4, 3 / 4, 1 / 8], rel=TOL)
    longe = injecao_areia.sequencia(2 ** 30, 1)[0]
    assert longe[0] == 2.0 ** -31 and (longe > 0.0).all() and (longe < 1.0).all()
    # a rodada seguinte continua a mesma sequência
    assert np.array_equal(injecao_areia.sequencia(1, 300), np.concatenate([injecao_areia.sequencia(1, 100), injecao_areia.sequencia(101, 200)]))


@pytest.mark.parametrize("n", [1000, 1562, 50_000])
def test_qualquer_comeco_da_sequencia_se_espalha_por_igual(n):
    """Em cada direção, e em cada par delas, caixas iguais têm quase o mesmo número de termos, tão perto com 50 mil como com mil: num sorteio
    a diferença cresceria com a raiz do número deles, e com 50 mil passaria de 100."""
    u = injecao_areia.sequencia(1, n)
    for j in range(4):
        conta = np.histogram(u[:, j], 20, (0.0, 1.0))[0]
        assert np.abs(conta - n / 20).max() <= 5.0
    for a in range(4):
        for b in range(a):
            conta = np.histogram2d(u[:, a], u[:, b], 10, ((0.0, 1.0), (0.0, 1.0)))[0]
            assert np.abs(conta - n / 100).max() <= 11.0


def test_os_diametros_da_normal():
    u = np.array([0.5, NormalDist().cdf(1.0), NormalDist().cdf(-2.0)])
    assert injecao_areia.diametros(u, 280.0e-6, 0.1) == pytest.approx([280.0e-6, 308.0e-6, 224.0e-6], rel=1.0e-12)
    assert np.array_equal(injecao_areia.diametros(u, 280.0e-6, 0.0), np.full(3, 280.0e-6))
    # nas pontas o diâmetro fica a seis desvios do d50: com o maior espalhamento que se aceita, nenhum chega a zero
    pontas = injecao_areia.diametros(np.array([0.0, 1.0]), 1.0, caso_areia.FAIXAS["espalhamento"][1])
    assert pontas == pytest.approx([0.1, 1.9], rel=1.0e-6)
    d = injecao_areia.diametros(injecao_areia.sequencia(1, 50_000)[:, 3], 280.0e-6, 0.1)
    assert d.mean() == pytest.approx(280.0e-6, rel=1.0e-4) and d.std() == pytest.approx(28.0e-6, rel=1.0e-3)


# ---- de onde partem ------------------------------------------------------------------------------------------------------------------------
def _entrada(res: ResultadoCFD) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """(os cantos, os centros, as áreas, os lados para dentro) das faces da entrada."""
    q = secao_malha.quadrilateros(res.malha.secao)
    antes, depois = res.malha.tubos[0].secoes(slice(0, 2))
    centros, areas = centro_e_area(antes[q])
    return antes[q], centros, areas, depois[q] - antes[q]


def _perfil(centros: np.ndarray, raio: float) -> np.ndarray:
    """Um perfil torto, com uma velocidade diferente em cada face."""
    y = centros[:, 1] / raio
    z = centros[:, 2] / raio
    u = 10.0 * (1.0 - 0.9 * (y ** 2 + z ** 2)) * (1.0 + 0.5 * y + 0.2 * z)
    return np.stack([u, 0.1 * u, np.zeros_like(u)], axis=1)


def test_a_areia_entra_como_o_fluido():
    res, n = caso("curva"), 50_000
    cantos, centros, areas, _dentro = _entrada(res)
    u = _perfil(centros, res.caso.d / 2.0)
    p = injecao_areia.partir(res.malha, u, 1, n, 280.0e-6, 0.1)
    assert len(p.posicao) == len(p.velocidade) == len(p.diametro) == n
    # a face de cada uma é a que tem a velocidade dela
    ordem = np.argsort(u[:, 0])
    assert len(np.unique(u[:, 0])) == len(u)
    face = ordem[np.searchsorted(u[ordem, 0], p.velocidade[:, 0])]
    assert np.array_equal(u[face], p.velocidade) and np.array_equal(p.celula, face)
    vazao = (areas * u).sum(axis=1)
    parte = np.bincount(face, minlength=len(u)) / len(face)
    assert np.abs(parte - vazao / vazao.sum()).max() < 2.0e-4, "a chance de uma face não é a vazão dela"
    # dentro da face: no plano dela, um milésimo da célula para dentro, e do lado certo das quatro arestas
    normal = areas[face] / np.linalg.norm(areas[face], axis=1)[:, None]
    fundo = ((p.posicao - centros[face]) * normal).sum(axis=1)
    passo = float(res.malha.tubos[0].estacoes[1])
    assert np.allclose(fundo, 1.0e-3 * passo, rtol=1.0e-9)
    for a in range(4):
        aresta = cantos[face, (a + 1) % 4] - cantos[face, a]
        assert ((np.cross(aresta, p.posicao - cantos[face, a]) * normal).sum(axis=1) > -1.0e-15).all()
    # e em toda a seção: a vazão que passa por um lado do tubo é a parte das partículas que saem dele
    de_cima = p.posicao[:, 1] > 0.0
    assert de_cima.mean() == pytest.approx(vazao[centros[:, 1] > 0.0].sum() / vazao.sum(), abs=1.0e-3)


def test_o_lugar_dentro_da_face_e_uniforme_na_area():
    """Com a velocidade igual em toda a entrada, a parte das partículas dentro de cada raio é a parte da área, também dentro de uma face:
    a média e a variância do lugar nela são as de um quadrilátero."""
    res, n = caso("curva"), 200_000
    cantos, centros, _areas, _dentro = _entrada(res)
    p = injecao_areia.partir(res.malha, np.tile([3.0, 0.0, 0.0], (len(centros), 1)), 1, n, 1.0e-4, 0.0)
    maior = int(np.argmax(np.linalg.norm(_areas, axis=1)))
    v = cantos[maior]
    # os que caem nela, pelo lado das arestas
    x = p.posicao[:, 1:]
    dentro = np.ones(n, dtype=bool)
    sinal = np.sign(_areas[maior, 0])
    for a in range(4):
        e, w = (v[(a + 1) % 4] - v[a])[1:], x - v[a][1:]
        dentro &= sinal * (e[0] * w[:, 1] - e[1] * w[:, 0]) >= 0.0
    # uma quadratura fina do quadrilátero dá a média e a variância
    t = (np.arange(400) + 0.5) / 400
    a, b = np.meshgrid(t, t, indexing="ij")
    q = ((1 - a)[..., None] * ((1 - b)[..., None] * v[0] + b[..., None] * v[3]) + a[..., None] * ((1 - b)[..., None] * v[1] + b[..., None] * v[2]))
    du = (1 - b)[..., None] * (v[1] - v[0]) + b[..., None] * (v[2] - v[3])
    dv = (1 - a)[..., None] * (v[3] - v[0]) + a[..., None] * (v[2] - v[1])
    peso = np.linalg.norm(np.cross(du, dv), axis=-1)
    media = (q[..., 1:] * peso[..., None]).sum(axis=(0, 1)) / peso.sum()
    sigma = np.sqrt((((q[..., 1:] - media) ** 2) * peso[..., None]).sum(axis=(0, 1)) / peso.sum())
    assert dentro.sum() > 500 and np.abs(x[dentro].mean(axis=0) - media).max() < 0.03 * sigma.max()
    assert np.allclose(x[dentro].std(axis=0), sigma, rtol=0.03)


def test_onde_o_fluido_sai_nao_parte_ninguem():
    res = caso("curva")
    _cantos, centros, _areas, _dentro = _entrada(res)
    u = np.zeros((len(centros), 3))
    u[:, 0] = np.where(centros[:, 1] > 0.0, 5.0, -5.0)
    p = injecao_areia.partir(res.malha, u, 1, 5000, 1.0e-4, 0.0)
    assert (p.velocidade[:, 0] == 5.0).all()
    with pytest.raises(ValueError):
        injecao_areia.partir(res.malha, -np.abs(u), 1, 10, 1.0e-4, 0.0)


def test_a_rodada_seguinte_continua_de_onde_a_outra_parou():
    res = caso("curva")
    _cantos, centros, _areas, _dentro = _entrada(res)
    u = _perfil(centros, res.caso.d / 2.0)
    todas = injecao_areia.partir(res.malha, u, 1, 3000, 2.8e-4, 0.1)
    depois = injecao_areia.partir(res.malha, u, 1001, 2000, 2.8e-4, 0.1)
    for campo in ("numero", "celula", "posicao", "velocidade", "diametro"):
        assert np.array_equal(getattr(todas, campo)[1000:], getattr(depois, campo))


# ---- a física da conta ----------------------------------------------------------------------------------------------------------------------
def test_a_fisica_de_uma_analise():
    """O que a conta das trajetórias recebe (core/cfd/trajetoria.Fisica): o fluido e o grão da análise, a gravidade na posição dela, a areia."""
    res = _com({"ricochete": CONSTANTE, "e_normal": 0.9, "e_paralela": 0.6, "courant": 0.2, "aspereza": 3.0, "posicao": gravidade.VIRA_PARA_BAIXO},
               rho_p=2500.0)
    f = lancamento.fisica(res)
    assert (f.rho, f.mu, f.rho_p, f.u) == (res.fluido.rho, res.fluido.mu, 2500.0, res.fluido.u) and lancamento.densidade(res.caso) == 2500.0
    assert f.peso == (0.0, 9.80665, 0.0) and (f.modelo, f.constantes, f.courant) == (CONSTANTE, (0.9, 0.6), 0.2)
    assert f.aspereza == pytest.approx(math.radians(3.0), rel=TOL) and f.turbulencia
    # um grão que não sai segue-se por trinta travessias do domínio
    assert f.idade_maxima == pytest.approx(30.0 * res.dominio.linha.comprimento / res.fluido.u, rel=TOL)


def test_sem_turbulencia_o_grao_nao_se_espalha():
    laminar = isolado("tubo_reto", replace(GROSSA, h1_um=2000.0), replace(AGUA, v_ls=0.02), escoamento=CasoEscoamento(modelo=LAMINAR))
    assert laminar.entradas.areia.turbulencia and not lancamento.fisica(laminar).turbulencia
    assert not lancamento.fisica(_com({"turbulencia": False})).turbulencia


def test_os_graos_de_uma_analise():
    """Cada um na célula da entrada em que o lugar dele está, com a velocidade dela, e o maior que pode partir é o de seis desvios."""
    res = _com({"espalhamento": 0.15})
    lugares = ordem_celulas.lugares(res.malha)
    nas_celulas = [np.zeros((tubo.n_ao_longo, res.malha.secao.n_celulas, 3)) for tubo in res.malha.tubos]
    _cantos, centros, _areas, _dentro = _entrada(res)
    nas_celulas[0][0] = _perfil(centros, res.caso.d / 2.0)
    g = lancamento.graos(res, lugares.no_solver(nas_celulas), lugares, 101, 500)
    assert np.array_equal(g.numero, np.arange(101, 601)) and len(g) == 500
    assert np.array_equal(g.velocidade, nas_celulas[0][0][g.celula])
    assert np.array_equal(g.diametro, injecao_areia.diametros(injecao_areia.sequencia(101, 500)[:, 3], res.caso.d_p_um * 1.0e-6, 0.15))
    parte = g.parte(slice(100, 200))
    assert np.array_equal(parte.numero, np.arange(201, 301)) and np.array_equal(parte.posicao, g.posicao[100:200])
    assert lancamento.maior_raio(res) == pytest.approx(0.5e-6 * res.caso.d_p_um * 1.9, rel=TOL) and 2.0 * lancamento.maior_raio(res) > g.diametro.max()


def test_a_impressao_diz_o_que_muda_os_choques():
    """As entradas que mudam por onde a areia anda pedem outra simulação; o número de partículas, o que se exige do pico, o disco, o
    estudo de malha e o material da parede, não."""
    ref, constante = lancamento.impressao(_com()), lancamento.impressao(_com({"ricochete": CONSTANTE}))
    mudam = [{"espalhamento": 0.05}, {"ricochete": FORDER}, {"aspereza": 2.0}, {"turbulencia": False}, {"courant": 0.2},
             {"posicao": gravidade.ENTRA_SUBINDO}]
    assert all(lancamento.impressao(_com(m)) != ref for m in mudam) and constante != ref
    # as duas restituições só valem no modelo constante
    for m in ({"e_normal": 0.8}, {"e_paralela": 0.9}):
        assert lancamento.impressao(_com(m)) == ref and lancamento.impressao(_com({"ricochete": CONSTANTE, **m})) != constante
    assert all(lancamento.impressao(_com(**m)) != ref for m in ({"d_p_um": 200.0}, {"rho_p": 2500.0}, {"v_gs": 20.0}))
    nao = [{"particulas": 100_000}, {"rodadas": 9}, {"erro_pct": 1.0}, {"disco_d": 0.2}, {"razao_malha": 2.0}, {"razao_primeira": 2.0}]
    assert all(lancamento.impressao(_com(m)) == ref for m in nao)
    assert all(lancamento.impressao(_com(**m)) == ref for m in ({"material": "wc_dc05"}, {"carga_areia": 77.0}))


def test_os_casos_das_reguas_tem_areia():
    assert all(caso(nome).entradas.areia == CasoAreia() for nome in ("curva", "te", "reducao")) and len(CASOS) > 20
