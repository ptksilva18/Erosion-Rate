"""A MALHA EM VOLTA DE UMA SONDA (core/cfd/sonda/) contra a geometria exata: o que falta ao tubo é a haste, os pontos da parede dela estão nela, a malha
fecha, nenhuma célula passa do que o verificador do solver aceita, e o resto do tubo fica como estava. E o que não tem malha diz por quê."""
from __future__ import annotations

import math

import numpy as np
import pytest

from core.cfd import decomposicao, ordem_celulas, partida, qualidade, superficie
from core.cfd.caso_cfd import Identidade
from core.cfd.caso_malha import CasoMalha
from core.cfd.cena import cena_cfd
from core.cfd.haste import Haste
from core.cfd.livre import medidas
from core.cfd.malha_bloco import ENTRADA, PAREDE, PAREDE_ALVO, SAIDA
from core.cfd.sonda import forma
from core.dnv.avisos import ErroEntrada
from core.geometria import cena3d
from tests import malha_util
from tests.malha_casos import GAS, HASTE, T3, rota, sonda
from tests.unit.test_cfd_dominio import _no

R, D = HASTE / 2.0, GAS.d
GROSSA = CasoMalha(h1_um=1500.0, tamanho_alvo_d=0.15, tamanho_componentes_d=0.3, tamanho_tubo_d=0.5, margem_d=0.0)
CASOS = {"no_eixo": {}, "de_lado": {"giro_haste": 90.0, "insercao_d": 0.4}, "rasa": {"alfa": 20.0}, "ingreme": {"alfa": 60.0, "d_haste": 0.008},
         "torta": {"giro_haste": 37.0, "insercao_d": 0.62}, "grossa": {"d_haste": 0.026, "alfa": 30.0}}


@pytest.fixture(scope="module")
def malhas():
    return {nome: sonda(**como).malha for nome, como in CASOS.items()}


@pytest.fixture(scope="module")
def uma(malhas):
    return malhas["no_eixo"]


def test_a_vista_3d_mostra_a_haste():
    """Num corte comprido a haste some: a vista ajustada é a do lugar dela, com o que sai do tubo e a ponta dentro."""
    res = sonda()
    cena, alvo = cena_cfd(res), next(c for c in res.dominio.componentes if c.haste is not None)
    centro, raio = cena.foco
    assert math.dist(centro, res.dominio.linha.ponto((alvo.s0 + alvo.s1) / 2.0)) < 1.0e-12 and raio == 1.5 * D
    vertices = [v for p in cena.pecas if p.tipo == cena3d.HASTE for v in p.malha.vertices]
    assert vertices and max(math.dist(v, centro) for v in vertices) < raio


def _do_que_falta(malha) -> float:
    """O volume da haste na malha em partes do exato, menos um. A parte dela dentro do tubo tem π·r²·(a altura média da parede − a do meio da ponta),
    com a parede em √(R² − z²)."""
    haste = malha.tubo_da_sonda.desenho.haste
    z = haste.raio * (2.0 * (np.arange(200000) + 0.5) / 200000 - 1.0)
    parede = float((np.sqrt((D / 2.0) ** 2 - z ** 2) * 2.0 * np.sqrt(haste.raio ** 2 - z ** 2)).mean()) * 2.0 * haste.raio
    return (malha.cheia.volume() - malha.volume()) / (parede - math.pi * haste.raio ** 2 * haste.ponta) - 1.0


def test_o_que_falta_ao_tubo_e_a_haste(uma):
    """Entre os pontos, que estão nas superfícies exatas, as faces são cordas: o que elas erram cai com o quadrado do número delas em volta."""
    fina = sonda(CasoMalha(h1_um=400.0, tamanho_alvo_d=0.04, tamanho_componentes_d=0.2, tamanho_tubo_d=0.4, margem_d=0.0)).malha
    na_grossa, na_fina = _do_que_falta(uma), _do_que_falta(fina)
    assert fina.coluna.n_em_volta == 2 * uma.coluna.n_em_volta
    assert abs(na_grossa) < 0.03 and abs(na_fina) < 0.0065 and 3.5 < na_grossa / na_fina < 5.0


@pytest.mark.parametrize("nome", CASOS)
def test_a_face_da_ponta(malhas, nome):
    malha = malhas[nome]
    haste, n = malha.tubo_da_sonda.desenho.haste, malha.coluna.n_em_volta     # um polígono de n lados tem sen(2π/n)/(2π/n) da área do círculo
    assert abs(_do_que_falta(malha)) < 0.04
    areas, f = superficie.da_malha(malha).areas[-malha.faces_da_sonda.ponta.stop:], malha.faces_da_sonda
    assert areas[f.ponta].sum() == pytest.approx(haste.area_da_ponta * math.sin(2.0 * math.pi / n) / (2.0 * math.pi / n), rel=1.0e-6)
    assert float(superficie.da_malha(malha).ponta.area) == haste.area_da_ponta


@pytest.mark.parametrize("nome", CASOS)
def test_os_pontos_da_parede_estao_nela(malhas, nome):
    malha = malhas[nome]
    tubo, f = malha.tubo_da_sonda, malha.faces_da_sonda
    haste = tubo.desenho.haste
    cantos = tubo.no_referencial(malha.cantos_das_avulsas)
    for quais in (f.lado, f.ponta):
        assert np.abs(haste.distancia(cantos[quais].reshape(-1, 3))[0]).max() < 1.0e-15 + 1.0e-13 * D
    for quais in (f.de_cima, f.de_baixo):                     # a parede do tubo
        assert np.hypot(cantos[quais][..., 1], cantos[quais][..., 2]) == pytest.approx(D / 2.0, rel=1.0e-13)
    # as normais saem do fluido: para o eixo da haste, para dentro da ponta e para fora do tubo
    p = superficie.da_malha(malha)
    normais, centros = p.normais[-f.ponta.stop:] @ tubo.referencial[1].T, tubo.no_referencial(p.centros[-f.ponta.stop:])
    assert np.all((normais[f.lado] * centros[f.lado])[:, [0, 2]].sum(axis=1) < 0.0)
    assert normais[f.ponta] == pytest.approx(np.broadcast_to(-haste.normal, (f.ponta.stop - f.ponta.start, 3)), abs=1.0e-9)
    for quais in (f.de_cima, f.de_baixo):
        assert np.all((normais[quais] * centros[quais])[:, 1:].sum(axis=1) > 0.0)


@pytest.mark.parametrize("nome", CASOS)
def test_a_qualidade(malhas, nome):
    malha = malhas[nome]
    vista = malha.poliedros
    m = malha_util.medir(malha.pontos(), malha.celulas)
    assert m["volumes"].min() > 0.0 and m["nao_ortogonal"].max() < qualidade.NAO_ORTOGONAL_MAXIMO and m["distorcao"].max() < qualidade.DISTORCAO_MAXIMA
    assert m["aspecto"].max() < qualidade.ASPECTO_MAXIMO
    # a conta pelas faces, que o programa usa, contra a das células
    assert vista.volumes == pytest.approx(m["volumes"], rel=1.0e-10)
    assert medidas.nao_ortogonalidade(vista).max() == pytest.approx(m["nao_ortogonal"].max(), abs=1.0e-6)
    assert m["faces_externas"] == sum(malha.n_faces_parede[r] for r in (PAREDE, PAREDE_ALVO, ENTRADA, SAIDA))
    # fechada: as áreas de fora somam zero
    assert np.abs(vista.areas[vista.n_dentro:].sum(axis=0)).max() < 1.0e-14


def test_uma_haste_grossa_com_celulas_finas():
    """Células de 5 µm numa haste perto dos limites: na ponta a primeira mede h1, mais o que o arco do núcleo a estica, e a malha não se torce."""
    malha = sonda(CasoMalha(h1_um=5.0, crescimento=1.4, tamanho_alvo_d=0.15, tamanho_componentes_d=0.3, tamanho_tubo_d=0.5, margem_d=0.0),
                  d_haste=0.029, alfa=47.0, insercao_d=0.58).malha
    vista, tubo = malha.poliedros, malha.tubo_da_sonda
    assert malha.secao.h1 == pytest.approx(5.0e-6, rel=1.0e-12)
    assert medidas.nao_ortogonalidade(vista).max() < qualidade.NAO_ORTOGONAL_MAXIMO
    assert vista.volumes.min() > 0.0
    # quanto cada ponto das células do meio fica abaixo do plano da ponta, ao longo da haste: zero nos quatro que estão nela
    haste = tubo.desenho.haste
    cantos = tubo.no_referencial(malha.pontos()[malha.celulas[malha.n_dos_tubos:]])
    abaixo = haste.plano(cantos[..., 0]) - cantos[..., 1]
    na_face = (np.abs(abaixo) < 1.0e-12) & (np.hypot(cantos[..., 0], cantos[..., 2]) < haste.raio * (1.0 + 1.0e-9))
    encostadas = (na_face.sum(axis=1) == 4) & (abaixo.min(axis=1) > -1.0e-12)
    f = malha.faces_da_sonda.ponta
    assert encostadas.sum() == f.stop - f.start
    altura = abaixo[encostadas][~na_face[encostadas]]
    assert 1.0 < altura.min() / 5.0e-6 and altura.max() / 5.0e-6 < 1.001 * (1.0 + math.tan(math.radians(16.0) / 2.0))


def test_o_resto_do_tubo_fica_como_estava(uma):
    """As células longe da haste são as da malha sem ela, na mesma ordem."""
    cheia, malha = uma.cheia, uma
    de_antes = cheia.pontos()[malha_util.hexaedros(cheia)[uma.ficam]]
    assert np.array_equal(malha.pontos()[malha.celulas[:malha.n_dos_tubos]], de_antes)
    assert malha.n_celulas == len(malha.celulas) and malha.n_pontos == len(malha.pontos())
    assert np.array_equal(np.unique(malha.celulas), np.arange(malha.n_pontos))
    # a parede-alvo é só a haste
    assert malha.n_faces_parede[PAREDE_ALVO] == malha.faces_da_sonda.ponta.stop - malha.faces_da_sonda.lado.start
    p = superficie.da_malha(malha)
    assert np.array_equal(np.flatnonzero(p.no_alvo), np.flatnonzero(p.ponta.faces | _do_lado(malha, len(p))))


def _do_lado(malha, n: int) -> np.ndarray:
    saida = np.zeros(n, dtype=bool)
    f = malha.faces_da_sonda
    saida[n - f.ponta.stop + f.lado.start:n - f.ponta.stop + f.lado.stop] = True
    return saida


def test_os_processos_e_a_ordem_do_solver(uma):
    lugares, maximo = ordem_celulas.lugares(uma), decomposicao.maximo(uma)
    ids = np.arange(uma.n_celulas)
    em_ordem = lugares.em_ordem(uma, ids)
    assert np.array_equal(lugares.no_solver(em_ordem), ids)
    for n in (1, 2, 7, maximo):
        quais = decomposicao.processos(uma, lugares, n)
        conta = np.bincount(quais, minlength=n)
        assert len(conta) == n and conta.min() > 0
    assert conta.sum() == uma.n_celulas
    # de uma malha para ela mesma nada muda
    x = np.random.default_rng(1).normal(size=(uma.n_celulas, 3))
    assert np.array_equal(partida.transportar(uma, uma, {"U": x})["U"], x)


def test_o_diametro_livre(uma):
    """Na estação da haste, o do círculo com a área que sobra."""
    tubo = uma.tubo_da_sonda
    haste, k = tubo.desenho.haste, int(np.argmin(np.abs(tubo.estacoes - tubo.s_haste)))
    sobra = math.pi * D ** 2 / 4.0 - float(haste.area_na_secao(np.array([tubo.estacoes[k] - tubo.s_haste]), np.array([D / 2.0]))[0])
    assert tubo.diametros_livres[k] == pytest.approx(math.sqrt(4.0 * sobra / math.pi), rel=1.0e-13)
    assert np.all(tubo.diametros_livres[np.abs(tubo.estacoes - tubo.s_haste) >= haste.raio] == D)


# ---- numa rota ---------------------------------------------------------------------------------------------------------------------------------
def _na_rota(nos, alvo, **cfd):
    return rota([_no(0, 0, 0), *nos], alvo, GROSSA, d_haste=HASTE, l_reciclo_d=0.5, l_montante_d=6.0, l_jusante_d=6.0, **cfd)


TE = [_no(3, 0, 0, "sonda"), _no(3.3, 0, 0, "te_cego"), _no(3.3, 3, 0)]


def test_com_um_te_no_corte():
    """O alvo é o tê, e a sonda está no caminho dele: ela entra de cima, a 90° do plano do tê, e a parede dela não é a do alvo."""
    malha = _na_rota(TE, T3).malha
    assert not malha.sonda_no_alvo and malha.tes and malha.n_faces_parede[PAREDE_ALVO] > 0
    p = superficie.da_malha(malha)
    assert p.ponta is not None and not p.no_alvo[p.ponta.faces].any()
    assert medidas.nao_ortogonalidade(malha.poliedros).max() < qualidade.NAO_ORTOGONAL_MAXIMO


@pytest.mark.parametrize(("nos", "alvo", "cfd", "chave"), (
    (TE, T3, {"giro_haste": 30.0}, "haste_girada"),
    ([_no(3, 0, 0, "sonda"), _no(3.14, 0, 0, "te_cego"), _no(3.14, 3, 0)], T3, {}, "haste_perto"),
    ([_no(3, 0, 0, "sonda"), _no(3.3, 0, 0, "sonda"), _no(6, 0, 0)], Identidade("no", 2, "sonda"), {}, "duas_sondas")))
def test_onde_ela_nao_cabe(nos, alvo, cfd, chave):
    res = _na_rota(nos, alvo, **cfd)
    assert res.malha is None and res.sem_malha.chave == "erro.cfd." + chave


@pytest.mark.parametrize(("como", "chave"), (
    ({"d_haste": None}, "sem_haste"), ({"alfa": 65.0}, "haste_angulo"), ({"d_haste": 0.0015}, "haste_diametro"), ({"d_haste": 0.031}, "haste_diametro"),
    ({"insercao_d": 0.3}, "haste_insercao"), ({"insercao_d": 0.75}, "haste_insercao"), ({"d_haste": 0.029, "alfa": 48.0}, "haste_angulo")))
def test_a_haste_que_a_malha_nao_comporta(como, chave):
    res = sonda(**como)
    assert res.malha is None and res.sem_malha.chave == "erro.cfd." + chave


def test_o_maior_angulo_de_uma_haste_grossa():
    """O que faz a face da ponta subir 0.16 D do meio à borda; e o que a mensagem diz serve."""
    maximo = math.degrees(math.atan(0.16 * D / 0.0145))
    with pytest.raises(ErroEntrada) as erro:
        forma.conferir(Haste(0.0145, 0.0, 48.0), D)
    assert erro.value.chave == "erro.cfd.haste_angulo" and erro.value.params["maximo"] == pytest.approx(maximo, rel=1.0e-14) and 47.0 < maximo < 47.5
    forma.conferir(Haste(0.0145, 0.0, erro.value.params["maximo"]), D)


def test_a_impressao_muda_com_a_haste(uma):
    outras = [sonda(**como).malha.impressao() for como in ({"d_haste": 0.0128}, {"insercao_d": 0.51}, {"alfa": 44.0}, {"giro_haste": 10.0})]
    assert len({uma.impressao(), *outras}) == 5 and sonda().malha.impressao() == uma.impressao()
