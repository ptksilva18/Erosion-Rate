"""A MALHA DE UM CHOKE (core/cfd/guarnicao.py, core/cfd/choke/) contra a geometria exata: o volume do fluido e a área de cada parte da parede, os pontos nas
paredes delas, a malha fechada e dentro do que o verificador do solver aceita, e o que o programa recusa, com o valor que serve."""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pytest

from core.cfd import camada_limite, caso_choke, decomposicao, fatia, guarnicao, ordem_celulas, partida, passagem, qualidade, superficie
from core.cfd.caso_choke import CasoChoke
from core.cfd.caso_malha import CasoMalha
from core.cfd.caso_tempo import CasoTempo
from core.cfd.choke import fatias, malha_choke, obturador, projeto, superficies
from core.cfd.guarnicao import Medidas
from core.cfd.livre import medidas as qualidade_livre
from core.cfd.malha_bloco import ENTRADA, NO_JATO, PAREDE, PAREDE_ALVO, SAIDA
from core.dnv.avisos import ErroEntrada
from tests import malha_util
from tests.malha_casos import GALERIA, GUARNICAO, choke, isolado

CASOS = {"aberta": {}, "cortada": {"abertura": 0.03}, "fresta": {"abertura": 0.012, "giro": 20.0},
         "duas_fileiras": {"n_janelas": 3, "giro": 17.0, "d_janela": 0.03, "n_fileiras": 2, "passo": 0.045, "base": 0.035, "abertura": 0.068,
                           "d_saida": 0.12, "alfa_saida": 15.0}}


@pytest.fixture(scope="module")
def malhas():
    return {nome: choke(guarnicao=como).malha for nome, como in CASOS.items()}


def _medidas(**muda) -> Medidas:
    caso = {chave: muda.pop(chave) for chave in ("d", "r_galeria", "folga", "h_galeria") if chave in muda}
    return caso_choke.do_caso(replace(GALERIA, **caso), replace(GUARNICAO, **muda)).medidas


def _recusa(**muda) -> tuple[str, dict]:
    with pytest.raises(ErroEntrada) as erro:
        guarnicao.conferir(_medidas(**muda))
    return erro.value.chave, erro.value.params


# ---- as medidas --------------------------------------------------------------------------------------------------------------------------------------
def _grade(a: float, n: int = 1500) -> tuple[np.ndarray, np.ndarray, float]:
    """(y, z, a área de cada ponto) de uma grade de meios de quadrados que cobre um círculo de raio a; os de fora dele saem com z = nan."""
    meio = a * ((np.arange(n) + 0.5) / n * 2.0 - 1.0)
    y, z = np.meshgrid(meio, meio)
    return y, np.where(y * y + z * z < a * a, z, np.nan), (2.0 * a / n) ** 2


def test_o_volume_contra_uma_soma_fina():
    """A conta fechada contra a soma de colunas de fluido, com o que o obturador tapa de fora."""
    for como in CASOS.values():
        m = _medidas(**como)
        y, z, da = _grade(m.raio_janela)
        fundo = np.sqrt(m.raio_gaiola ** 2 - y ** 2) - np.sqrt(m.raio_furo ** 2 - y ** 2)
        janelas = sum(m.n_janelas * fundo[z < m.obturador - meio].sum() * da for meio in m.fileiras)
        y, z, da = _grade(m.d / 2.0)
        boca = (m.raio_corpo + m.comprimento_boca - np.sqrt(m.raio_corpo ** 2 - y ** 2))[~np.isnan(z)].sum() * da
        galeria = math.pi * (m.raio_corpo ** 2 - m.raio_gaiola ** 2) * m.altura
        furo = math.pi * m.raio_furo ** 2 * (m.obturador + m.altura / 2.0 + m.comprimento_furo)
        assert m.volume == pytest.approx(janelas + boca + galeria + furo, rel=2.0e-5)
        # a área por onde se passa
        y, z, da = _grade(m.raio_janela)
        assert m.area_aberta == pytest.approx(sum(m.n_janelas * int((z < m.obturador - meio).sum()) * da for meio in m.fileiras), rel=2.0e-4)


def test_a_abertura_da_maior_para_a_menor():
    """Do obturador fechado ao aberto, a fileira de baixo abre primeiro; entre as duas ele não abre nada."""
    como = {k: v for k, v in CASOS["duas_fileiras"].items() if k != "abertura"}
    inteira = math.pi * 0.015 ** 2 * 3
    for abertura, partes in ((0.015, (0.5, 0.0)), (0.032, (1.0, 0.0)), (0.044, (1.0, 0.0)), (0.060, (1.0, 0.5)), (0.077, (1.0, 1.0))):
        m = _medidas(**como, abertura=abertura)
        assert tuple(map(m.parte_aberta, range(2))) == pytest.approx(partes)
        assert m.area_aberta == pytest.approx(sum(partes) * inteira)


@pytest.mark.parametrize("muda, chave", [
    ({"d_furo": 0.14}, "choke_parede"), ({"h_galeria": 0.105}, "choke_entrada"), ({"r_galeria": 0.045, "folga": 0.004, "d_furo": 0.08}, "choke_entrada_larga"),
    ({"d_janela": 0.1}, "choke_janela_larga"), ({"n_janelas": 7}, "choke_janelas_juntas"), ({"n_fileiras": 2, "passo": 0.041}, "choke_fileiras_juntas"),
    ({"base": 0.022}, "choke_fora_da_galeria"), ({"abertura": 0.09}, "choke_curso")])
def test_as_pecas_que_nao_cabem(muda, chave):
    assert _recusa(**muda)[0] == "erro.cfd." + chave
    guarnicao.conferir(_medidas())


@pytest.mark.parametrize("abertura, antes, depois", [(0.0385, 38.0, 40.4), (0.04, 38.0, 40.4)])
def test_a_borda_do_obturador_rente_a_da_janela(abertura, antes, depois):
    """Na borda de cima, uma fresta ou um bico que a malha não tem como encher; com a face do obturador na borda exata da janela, as duas
    paredes encontravam-se num ponto e a célula ali não tinha altura. O programa diz as duas aberturas que servem, e elas servem."""
    chave, dados = _recusa(abertura=abertura)
    assert chave == "erro.cfd.choke_fresta" and dados["fileira"] == 1 and (dados["antes"], dados["depois"]) == pytest.approx((antes, depois), abs=1.0e-9)
    for serve in (dados["antes"], dados["depois"]):
        guarnicao.conferir(_medidas(abertura=serve / 1.0e3))


def test_quase_fechado_e_numa_fileira_de_cima():
    """Na borda de baixo da primeira fileira não há uma abertura menor que sirva: o programa diz só a menor que serve. Na de baixo da segunda há: ela fechada."""
    for abertura in (1.0e-6, 0.001, 0.0039):
        chave, dados = _recusa(abertura=abertura)
        assert chave == "erro.cfd.choke_quase_fechado" and set(dados) == {"valor", "minimo"} and dados["minimo"] == pytest.approx(4.0, abs=1.0e-9)
    guarnicao.conferir(_medidas(abertura=dados["minimo"] / 1.0e3))
    como = {k: v for k, v in CASOS["duas_fileiras"].items() if k != "abertura"}
    segunda = 1.0e3 * como["passo"]
    chave, dados = _recusa(**como, abertura=(segunda + 1.0) / 1.0e3)
    assert chave == "erro.cfd.choke_fresta" and dados["fileira"] == 2 and dados["antes"] == pytest.approx(segunda)
    for serve in (dados["antes"], dados["depois"]):
        guarnicao.conferir(_medidas(**como, abertura=serve / 1.0e3))


def test_a_segunda_fileira_fechada_rente():
    """O obturador na borda de baixo de uma fileira fecha-a por inteiro: não há bico nenhum."""
    como = {k: v for k, v in CASOS["duas_fileiras"].items() if k != "abertura"}
    m = _medidas(**como, abertura=0.045)
    guarnicao.conferir(m)
    assert m.corda(1) is None and not m.aberta(1)


def test_a_galeria_estreita_ou_larga_demais_para_as_celulas():
    """Uma folga em que não cabem seis células diz quantas cabem, em vez de a malha cair; com células menores ela serve. Numa larga demais faltam linhas para o quadrado
    da boca da entrada, e células menores também resolvem."""
    menores = CasoMalha(h1_um=500.0, tamanho_alvo_d=0.07, tamanho_tubo_d=0.35, crescimento=1.4)
    for folga in (1.0e-6, 0.001, 0.005):
        motivo = choke(caso={"folga": folga}).sem_malha
        assert motivo.chave == "erro.cfd.choke_folga_estreita"
        assert motivo.params["folga"] == pytest.approx(1.0e3 * folga) and 1 <= motivo.params["n"] < motivo.params["minimo"] == 6 and motivo.params["h"] == 1.5
    assert choke(caso={"folga": 0.1}).sem_malha.chave == "erro.cfd.choke_sem_linhas"
    for folga in (0.005, 0.1):
        assert choke(menores, caso={"folga": folga}).malha is not None


def test_o_giro_de_uma_volta_e_o_de_nenhuma():
    """As janelas estão no mesmo lugar, e a malha é a mesma; também perto da volta inteira, e com o mesmo número para cada janela."""
    inteira, nenhuma = choke(guarnicao={"giro": 360.0}).malha, choke(guarnicao={"giro": 0.0}).malha
    assert np.array_equal(inteira.pontos(), nenhuma.pontos())
    quase, antes = _medidas(giro=359.0), _medidas(giro=-1.0)
    assert quase.giro == pytest.approx(antes.giro, abs=1.0e-15) and choke(guarnicao={"giro": 359.0}).malha is not None
    for giro in (17.0, 200.0, 359.0):
        m = _medidas(giro=giro)
        for j in range(m.n_janelas):
            teta = math.radians(giro) + j * m.entre_janelas
            assert m.janela_em(np.array([-m.raio_gaiola * math.cos(teta), m.raio_gaiola * math.sin(teta), 0.0])) == (0, j)


def test_as_medidas_que_faltam():
    assert CasoChoke().faltam == ("d_furo", "n_janelas", "d_janela", "abertura", "l_furo")
    assert replace(GUARNICAO, n_fileiras=2).faltam == ("passo",)
    assert replace(GUARNICAO, d_saida=0.12).faltam == ("alfa_saida",) and replace(GUARNICAO, d_saida=0.1).faltam == ()
    with pytest.raises(ErroEntrada) as erro:
        choke(guarnicao={"d_furo": None, "l_furo": None})
    assert erro.value.chave == "erro.cfd.choke_falta" and erro.value.params == {"param": "choke_d_furo", "n": 2}


def test_as_medidas_guardadas():
    assert caso_choke.validar(GUARNICAO.para_dict()) == GUARNICAO and caso_choke.validar(CasoChoke().para_dict()) == CasoChoke()
    for chave, valor in (("d_furo", 0.0), ("n_janelas", 1), ("n_janelas", 4.0), ("n_janelas", True), ("giro", 361.0), ("alfa_saida", 90.0), ("l_furo", 101.0)):
        with pytest.raises(ErroEntrada):
            caso_choke.validar({**GUARNICAO.para_dict(), chave: valor})


# ---- a malha -----------------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nome", CASOS)
def test_a_qualidade(malhas, nome):
    malha = malhas[nome]
    v = malha.poliedros
    m = malha_util.medir(malha.pontos(), malha.celulas)
    assert m["volumes"].min() > 0.0 and m["nao_ortogonal"].max() < qualidade.NAO_ORTOGONAL_MAXIMO and m["distorcao"].max() < qualidade.DISTORCAO_MAXIMA
    assert m["aspecto"].max() < qualidade.ASPECTO_MAXIMO and m["nao_ortogonal"].max() <= malha_choke.BOA
    assert v.volumes == pytest.approx(m["volumes"], rel=1.0e-9) and qualidade_livre.nao_ortogonalidade(v).max() == pytest.approx(m["nao_ortogonal"].max(), abs=1.0e-6)
    # uma malha só: toda face de fora é de uma das regiões, e as áreas de fora somam zero
    assert m["faces_externas"] == sum(malha.n_faces_parede[r] for r in (PAREDE, PAREDE_ALVO, ENTRADA, SAIDA))
    assert np.abs(v.areas[v.n_dentro:].sum(axis=0)).max() < 1.0e-14
    assert malha.n_celulas == len(malha.celulas) and malha.n_pontos == len(malha.pontos()) and np.array_equal(np.unique(malha.celulas), np.arange(malha.n_pontos))


def _na_espessura(malha, altura: float) -> np.ndarray:
    """(células, 2): o raio de dentro e a espessura de cada célula que a reta pelo meio da primeira janela, à cota `altura`, atravessa na gaiola."""
    m = malha.medidas
    x = malha.no_choke(malha.pontos())[malha.celulas]
    r, giro = np.hypot(x[..., 0], x[..., 1]), np.arctan2(x[..., 1], -x[..., 0]) - m.janelas[0]
    lado, dela = r * np.sin(giro), np.cos(giro).min(axis=1) > 0.0
    dela &= (r.min(axis=1) > m.raio_furo - 1.0e-9) & (r.max(axis=1) < m.raio_gaiola + 1.0e-9)
    dela &= (x[..., 2].min(axis=1) < altura) & (x[..., 2].max(axis=1) >= altura)
    dela &= (lado.min(axis=1) < 1.0e-6) & (lado.max(axis=1) >= 1.0e-6)
    achadas = np.stack([r[dela].min(axis=1), np.ptp(r[dela], axis=1)], axis=1)
    return achadas[np.argsort(achadas[:, 0])]


@pytest.mark.parametrize("y_mais, camadas", [(None, 1), (200.0, 5), (50.0, 9)])
def test_a_folha_nao_deixa_celulas_finas_dentro_do_jato(malhas, y_mais, camadas):
    """Onde ela sobe pela janela não há parede, só o jato: as camadas dela tomam quase metade da célula de fora, em partes iguais, e não uma lasca dela, de que
    nascia um jato que nenhum fluido faz (BUGS.md §52)."""
    malha = malhas["cortada"] if y_mais is None else choke(CasoMalha(y_mais=y_mais, tamanho_alvo_d=0.14, tamanho_tubo_d=0.35, crescimento=1.4),
                                                           guarnicao=CASOS["cortada"]).malha
    m = malha.medidas
    assert len(obturador.profundidades(m, malha.blocos)) - 1 == camadas
    topo = m.fileiras[0] + m.raio_janela
    r, espessura = _na_espessura(malha, m.obturador + 0.55 * (topo - m.obturador)).T
    da_gaiola = -np.diff(malha.blocos.na_gaiola)
    no_meio = (r > m.raio_furo + 0.35 * (m.raio_gaiola - m.raio_furo)) & (r < m.raio_gaiola - 0.35 * (m.raio_gaiola - m.raio_furo))
    fina = espessura[no_meio].min()
    dela = np.unique(np.round(r[np.isclose(espessura, fina, rtol=1.0e-3)], 9))
    assert len(dela) == camadas and camadas * fina == pytest.approx(0.45 * da_gaiola[obturador.onde_sobe(malha.blocos) - 1], rel=1.0e-3)
    assert espessura[no_meio].max() < 21.0 * fina


@pytest.mark.parametrize("nome", CASOS)
def test_o_volume_do_corpo(malhas, nome):
    """O das células do corpo contra o exato, com os bolsos das janelas tapadas, que a malha tem."""
    malha = malhas[nome]
    m = malha.medidas
    y, z, da = _grade(m.raio_janela)
    fundo = np.sqrt(m.raio_gaiola ** 2 - y ** 2) - np.sqrt(m.raio_furo ** 2 - y ** 2)
    bolsos = sum(m.n_janelas * fundo[z >= m.obturador - meio].sum() * da for meio in m.fileiras)
    assert malha.poliedros.volumes[malha.n_dos_tubos:].sum() == pytest.approx(m.volume + bolsos, rel=4.0e-3)


def _areas(m: Medidas) -> dict[str, float]:
    """As exatas de cada parte da parede do corpo. As bocas num cilindro de raio r tiram dele ∫ 2·√(a² − y²)·r/√(r² − y²) dy."""
    def boca(a: float, r: float, corda: float = 1.0) -> float:
        y, z, da = _grade(a)
        return float((r / np.sqrt(r ** 2 - y ** 2))[z < corda * a].sum() * da)

    def parede_da_janela(corda: tuple[float, float]) -> float:
        """A do furo de uma janela, entre as duas alturas, na espessura da gaiola."""
        t = (np.arange(200000) + 0.5) / 200000 * 2.0 * math.pi
        y, z = m.raio_janela * np.cos(t), m.raio_janela * np.sin(t)
        dentro = (z > corda[0] * m.raio_janela) & (z < corda[1] * m.raio_janela)
        return float(((np.sqrt(m.raio_gaiola ** 2 - y ** 2) - np.sqrt(m.raio_furo ** 2 - y ** 2)) * dentro).mean()) * 2.0 * math.pi * m.raio_janela

    a, n = m.raio_janela, m.n_janelas
    cordas = [float(np.clip((m.obturador - z) / a, -1.0, 1.0)) for z in m.fileiras]
    y, z, da = _grade(m.d / 2.0)
    t = (np.arange(200000) + 0.5) / 200000 * 2.0 * math.pi
    entrada = math.pi * m.d * (m.raio_corpo + m.comprimento_boca - float(np.sqrt(m.raio_corpo ** 2 - (m.d / 2.0 * np.cos(t)) ** 2).mean()))
    return {superficies.ENTRADA: entrada,
            superficies.CORPO: 2.0 * math.pi * m.raio_corpo * m.altura - boca(m.d / 2.0, m.raio_corpo) + 2.0 * math.pi * (m.raio_corpo ** 2 - m.raio_gaiola ** 2),
            superficies.GAIOLA: 2.0 * math.pi * m.raio_gaiola * m.altura - n * m.n_fileiras * boca(a, m.raio_gaiola),
            superficies.JANELAS: n * m.n_fileiras * parede_da_janela((-1.0, 1.0)),
            superficies.OBTURADOR: math.pi * m.raio_furo ** 2 + sum(n * (boca(a, m.raio_furo) - boca(a, m.raio_furo, c)) for c in cordas),
            superficies.FURO: 2.0 * math.pi * m.raio_furo * (m.obturador - m.fim_do_furo) - sum(n * boca(a, m.raio_furo, c) for c in cordas)}


@pytest.mark.parametrize("nome", CASOS)
def test_cada_parte_da_parede(malhas, nome):
    malha = malhas[nome]
    m, p = malha.medidas, superficie.da_malha(malha)
    do_corpo = np.arange(len(p)) >= p.n_dos_tubos
    exatas = _areas(m)
    assert tuple(p.por_parte) == superficies.PARTES == tuple(exatas)
    for parte, exata in exatas.items():
        faces = p.por_parte[parte] & do_corpo
        assert p.areas[faces].sum() == pytest.approx(exata, rel=0.02), parte
    # todos os cantos estão na parede exata da parte deles
    cantos = malha.no_choke(malha.cantos_das_avulsas)
    for i, pedaco in enumerate(superficies.pedacos(m)):
        dele = cantos[malha.pedacos_das_avulsas == i]
        if len(dele):
            assert pedaco.longe(dele).max() < 1.0e-12 * m.raio_corpo
    # o cone e o começo da linha de saída são do alvo, e vão com o furo
    assert np.array_equal(np.logical_or.reduce(list(p.por_parte.values())), p.no_alvo)
    assert sum(faces.sum() for faces in p.por_parte.values()) == p.no_alvo.sum()


@pytest.mark.parametrize("nome", CASOS)
def test_as_normais_saem_do_fluido(malhas, nome):
    malha = malhas[nome]
    p, m = superficie.da_malha(malha), malha.medidas
    x, normal = malha.no_choke(p.centros[p.n_dos_tubos:]), p.normais[p.n_dos_tubos:] @ np.array(malha.eixos).T
    raio = np.hypot(x[:, 0], x[:, 1])
    para_fora = (normal[:, :2] * x[:, :2]).sum(axis=1) / raio
    quais = {parte: faces[p.n_dos_tubos:] for parte, faces in p.por_parte.items()}
    assert np.all(para_fora[quais[superficies.GAIOLA]] < -0.99) and np.all(para_fora[quais[superficies.FURO]] > 0.99)
    no_cilindro = quais[superficies.CORPO] & (np.abs(normal[:, 2]) < 0.5)
    assert np.all(para_fora[no_cilindro] > 0.98)
    face_do_obturador = quais[superficies.OBTURADOR] & (np.abs(normal[:, 2]) > 0.5)
    assert np.all(normal[face_do_obturador, 2] > 0.999) and p.areas[p.n_dos_tubos:][face_do_obturador].sum() == pytest.approx(math.pi * m.raio_furo ** 2, rel=0.02)


def test_o_escoamento_de_partida(malhas):
    """Nas janelas abertas, a vazão passa pela área delas; na galeria a pressão é a do fim da entrada, e no furo, a do lugar dele."""
    malha = malhas["cortada"]
    m = malha.medidas
    x = malha.corpo.pontos[malha.corpo.celulas].mean(axis=1)
    tubo, camada = malha.fora_dos_tubos
    raio = np.hypot(x[:, 0], x[:, 1])
    assert len(tubo) == malha.n_avulsas and set(np.unique(tubo)) == {NO_JATO, 0, 1}
    nas_janelas = tubo == NO_JATO
    assert np.all((raio[nas_janelas] > m.raio_furo - 0.01 * m.d) & (raio[nas_janelas] < m.raio_gaiola) & (x[nas_janelas, 2] < m.obturador))
    assert np.all(raio[tubo == 1] < m.raio_furo) and np.all(camada[tubo == 0] == malha.k_entrada) and camada[tubo == 1].max() < malha.tubos[1].n_ao_longo
    assert malha.gargalo.d == pytest.approx(math.sqrt(4.0 * m.area_aberta / math.pi))


def test_os_processos_e_a_ordem_do_solver(malhas):
    malha = malhas["aberta"]
    lugares, maximo = ordem_celulas.lugares(malha), decomposicao.maximo(malha)
    ids = np.arange(malha.n_celulas)
    assert np.array_equal(lugares.no_solver(lugares.em_ordem(malha, ids)), ids)
    for n in (1, 2, 7, maximo):
        conta = np.bincount(decomposicao.processos(malha, lugares, n), minlength=n)
        assert len(conta) == n and conta.min() > 0.4 * malha.n_celulas / n and conta.sum() == malha.n_celulas
    x = np.random.default_rng(1).normal(size=(malha.n_celulas, 3))
    assert np.array_equal(partida.transportar(malha, malha, {"U": x})["U"], x)


def test_a_impressao_ve_cada_medida(malhas):
    antes = malhas["aberta"].impressao()
    assert choke().malha.impressao() == antes
    for muda in ({"abertura": 0.046}, {"giro": 1.0}, {"l_furo": 0.051}, {"d_janela": 0.0399}, {"base": 0.0605}, {"d_furo": 0.1001}):
        assert choke(guarnicao=muda).malha.impressao() != antes


# ---- os cortes ---------------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nome", CASOS)
def test_a_area_que_um_corte_mostra(malhas, nome):
    """Pelo eixo da gaiola e pelo meio da primeira fileira: a área dos polígonos contra a exata do fluido no plano."""
    malha = malhas[nome]
    m, corpo = malha.medidas, malha.corpo
    f = fatia.cortar(corpo.pontos, corpo.celulas, np.zeros(3), np.array([0.0, 1.0, 0.0]))
    # em Y = 0: a galeria dos dois lados, a boca, o furo e, de cada janela que o plano corta, a largura dela no lugar em que ele passa
    exata = 2.0 * m.folga * m.altura + m.comprimento_boca * m.d + 2.0 * m.raio_furo * (m.obturador - m.fim_do_furo)
    x = np.linspace(m.raio_furo, m.raio_gaiola, 4001)
    x = (x[1:] + x[:-1]) / 2.0
    for theta in m.janelas:
        for lado in (0.0, math.pi):                     # o plano passa a x·sen(θ) do eixo da janela
            if math.cos(theta - lado) > 0.0:
                de_lado = x * abs(math.sin(theta - lado))
                exata += m.n_fileiras * float(2.0 * np.sqrt(np.maximum(m.raio_janela ** 2 - de_lado ** 2, 0.0)).mean()) * (m.raio_gaiola - m.raio_furo)
    assert _area(f, 1) == pytest.approx(exata, rel=5.0e-3)
    z = fatias.altura_da_secao(m)
    f = fatia.cortar(corpo.pontos, corpo.celulas, np.array([0.0, 0.0, z]), np.array([0.0, 0.0, 1.0]))
    meia = math.sqrt(m.raio_janela ** 2 - (z - m.fileiras[0]) ** 2)
    y = np.linspace(-meia, meia, 4001)
    da_janela = float((np.sqrt(m.raio_gaiola ** 2 - y ** 2) - np.sqrt(m.raio_furo ** 2 - y ** 2)).mean()) * 2.0 * meia
    lado = math.sqrt(m.d ** 2 / 4.0 - z ** 2)
    y = np.linspace(-lado, lado, 4001)
    boca = float((m.raio_corpo + m.comprimento_boca - np.sqrt(m.raio_corpo ** 2 - y ** 2)).mean()) * 2.0 * lado
    exata = math.pi * (m.raio_corpo ** 2 - m.raio_gaiola ** 2 + m.raio_furo ** 2) + m.n_janelas * da_janela + boca
    assert _area(f, 2) == pytest.approx(exata, rel=5.0e-3)


def _area(f: fatia.Fatia, normal: int) -> float:
    """A dos polígonos, perpendiculares ao eixo `normal`."""
    q, _celula = f.quadrilateros()
    a = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1])[:, normal] / 2.0
    assert np.all(a > -1.0e-12) or np.all(a < 1.0e-12)          # todos no mesmo sentido
    return float(np.abs(a).sum())


def test_o_corte_segue_as_paredes(malhas):
    """Os lados que a fatia diz que são da parede estão nas paredes exatas, e os do meio da malha contam-se uma vez."""
    malha = malhas["cortada"]
    dela, = fatias.no_plano(malha, True)
    lados = malha.no_choke(np.array(dela.do_alvo))
    longe = np.min([pedaco.longe(lados) for pedaco in superficies.pedacos(malha.medidas)], axis=0)
    assert len(lados) > 100 and longe.max() < 0.01 * malha.medidas.d


def test_a_primeira_celula_das_janelas(malhas):
    """O y⁺ pedido vale também nas janelas, em que o fluido vai mais depressa: a altura vai com 1/u_τ, e não desce de um quarto da das outras paredes."""
    m, celula = malhas["aberta"].medidas, malhas["aberta"].celula
    rho, mu = 240.0, 5.0e-5
    q = 29.3 * math.pi * 0.1 ** 2 / 4.0
    v = q / (4.0 * math.pi * 0.04 ** 2 / 4.0)                                  # as quatro inteiras
    u_tau = [u * math.sqrt(camada_limite.fator_atrito(rho * u * d / mu) / 8.0) for u, d in ((29.3, 0.1), (v, 0.04))]
    assert projeto.razao_das_janelas(m, celula, 50.0, q, rho, mu) == pytest.approx(u_tau[0] / u_tau[1], rel=1.0e-9)
    assert projeto.razao_das_janelas(malhas["fresta"].medidas, celula, 50.0, q, rho, mu) == 1.0 / projeto.RAZAO_MAXIMA
    assert projeto.razao_das_janelas(m, celula, 50.0, 0.01 * q, rho, 1000.0 * mu) == 1.0          # nas janelas ele não é turbulento


@pytest.mark.parametrize("nome, razao", [("aberta", 0.6179), ("fresta", 0.25)])
def test_a_altura_dela_na_malha(malhas, nome, razao):
    malha = malhas[nome]
    m, v = malha.medidas, malha.poliedros
    fora = np.arange(v.n_dentro, v.n_faces)
    c = malha.no_choke(v.centros_das_faces[fora])
    r, theta = np.hypot(c[:, 0], c[:, 1]), np.arctan2(c[:, 1], -c[:, 0])
    na_parede = np.zeros(len(fora), dtype=bool)
    for da_janela in m.janelas:
        do_eixo = np.hypot(r * np.sin(theta - da_janela), c[:, 2] - m.fileiras[0])
        no_cilindro = (np.cos(theta - da_janela) > 0.0) & (np.abs(do_eixo - m.raio_janela) < 0.01 * m.raio_janela)
        na_parede |= no_cilindro & (r > 1.1 * m.raio_furo) & (r < 0.95 * m.raio_gaiola)
    assert na_parede.sum() > 100
    faces = fora[na_parede]
    altura = v.volumes[v.dona[faces]] / np.linalg.norm(v.areas[faces], axis=1)
    h = 0.0015 * razao                                                         # numa parede redonda por dentro o volume é h·(1 − h/(2·r)) por área
    assert np.median(altura) == pytest.approx(h * (1.0 - h / (2.0 * m.raio_janela)), rel=0.02)


@pytest.mark.parametrize("nome", CASOS)
def test_a_passagem_conta_o_corpo(malhas, nome):
    """O tempo de atravessar é o volume todo da malha pela vazão."""
    conta = choke(guarnicao=CASOS[nome])
    assert passagem.em_du(conta.dominio, 0.1) == pytest.approx(4.0 * malhas[nome].poliedros.volumes.sum() / (math.pi * 0.1 ** 3), rel=5.0e-3)


def test_um_choke_anda_sempre_no_tempo_e_avisa_da_quebra():
    for ligado in (False, True):
        conta = choke(tempo=CasoTempo(ligado=ligado))
        assert conta.entradas.tempo == CasoTempo(ligado=True)
        assert [a.params for a in conta.avisos if a.chave == "aviso.cfd.choke_quebra"] == [{}]
    outro = isolado("curva", tempo=CasoTempo(ligado=False))
    assert not outro.entradas.tempo.ligado and not any(a.chave == "aviso.cfd.choke_quebra" for a in outro.avisos)


@pytest.mark.parametrize("janela, avisa", [(100.0, True), (299.9, True), (300.0, False), (500.0, False)])
def test_uma_janela_curta_num_choke_avisa(janela, avisa):
    """O pico de um choke muda mais de uma janela de 100 D/U para outra do que o erro entre os pedaços dela diz (BUGS.md §55); num tubo, não."""
    tempo = CasoTempo(ligado=True, janela=janela, duracao=1000.0)
    achados = [a.params for a in choke(tempo=tempo).avisos if a.chave == "aviso.cfd.choke_janela"]
    assert achados == ([{"janela": janela, "longa": 300.0}] if avisa else [])
    assert not any(a.chave == "aviso.cfd.choke_janela" for a in isolado("curva", tempo=tempo).avisos)
