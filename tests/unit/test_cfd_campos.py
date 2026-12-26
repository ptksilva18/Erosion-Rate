"""OS CAMPOS do escoamento, do arquivo do solver aos números (core/cfd/campos.py, ordem_celulas.py, faces_parede.py,
resultado_escoamento.py, partida.py): o binário lido e escrito, o lugar de cada célula e de cada face, e as contas refeitas à mão."""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pytest

from core.cfd import campos, contorno, dicionario, faces_parede, ordem_celulas, partida, referencia, secao_malha
from core.cfd import resultado_escoamento as re_
from core.cfd.caso_escoamento import K_OMEGA_SST, LAMINAR
from core.cfd.convergencia import Convergencia
from core.cfd.dicionario import ErroFormato
from core.cfd.faces_parede import NaParede
from core.cfd.fluido import Fluido
from core.cfd.monitores import P_ENTRADA, TENSAO, VAZAO, Historico
from core.cfd.resultado_escoamento import CamposDaMalha, Faixa, NumerosDoEscoamento
from core.dnv.avisos import Aviso
from tests import malha_util
from tests.malha_casos import T2, caso, isolado, rota
from tests.unit.test_cfd_dominio import _no

TOL = 1.0e-12


# ---- o arquivo ------------------------------------------------------------------------------------------------------------------------
def _cabecalho(classe: str = "volScalarField", binario: bool = True) -> bytes:
    return dicionario.cabecalho(classe, "p", "5", binario=binario).encode()


def test_o_campo_vai_e_volta(tmp_path):
    """Os números voltam ao bit, também os que têm bytes iguais aos sinais do texto; o resto do dicionário não atrapalha."""
    engana = np.frombuffer(b";}){(;}\x01" b"nonunifo" b"\n)\n;\n}\n;", dtype="<f8")
    corpo = {"dimensions": "[0 2 -2 0 0 0 0]", "internalField": "uniform 0",
             "boundaryField": {"entrada": {"type": "mappedField", "offset": "(0.5 0 0)", "value": "uniform 3.5"},
                               "parede": {"type": "noSlip"}}}
    campos.escrever(tmp_path / "5/p", "volScalarField", corpo, engana)
    lido = campos.ler(tmp_path / "5/p")
    assert lido.dentro.tobytes() == engana.tobytes() and not lido.vetorial
    assert float(lido.paredes["entrada"]) == 3.5 and lido.paredes["parede"] is None
    # uma lista em binário que não interessa, com os mesmos bytes, antes do valor: o leitor a salta pelo tamanho dela
    lista = b"nonuniform List<scalar> 3(" + engana.tobytes() + b");\n"
    (tmp_path / "5/k").write_bytes(_cabecalho() + b"internalField uniform 1;\nboundaryField\n{\nparede\n{\ntype fixedGradient;\ngradient "
                                   + lista + b"value " + lista + b"}\n}\n")
    assert campos.ler(tmp_path / "5/k").paredes["parede"].tobytes() == engana.tobytes()
    vetor = np.random.default_rng(1).normal(size=(7, 3))
    campos.escrever(tmp_path / "5/U", "volVectorField", {**corpo, "boundaryField": {"saida": {"type": "calculated", "value": "uniform (1 2 3)"}}},
                    vetor)
    lido = campos.ler(tmp_path / "5/U")
    assert lido.vetorial and lido.dentro.tobytes() == vetor.tobytes() and lido.paredes["saida"].tolist() == [1.0, 2.0, 3.0]


def test_o_campo_igual_em_todo_lugar_e_o_de_texto(tmp_path):
    arquivo = tmp_path / "p"
    campos.escrever(tmp_path / "0/p", "volScalarField", {"dimensions": "[0 0 0 0 0 0 0]", "internalField": "uniform 2.5",
                                                        "boundaryField": {}})
    lido = campos.ler(tmp_path / "0/p")
    assert lido.dentro.shape == () and float(lido.dentro) == 2.5 and lido.paredes == {}
    arquivo.write_bytes(_cabecalho("volVectorField", binario=False) + b"""dimensions [0 1 -1 0 0 0 0];
        internalField nonuniform List<vector> 2((1 2 3) (4 5 6e-1)); // um comentario ; } com sinais
        boundaryField { parede { type calculated; outro { a ( 1 2 ); b "x;}"; } value nonuniform List<vector> 1((7 8 9)); } }""")
    lido = campos.ler(arquivo)
    assert lido.dentro.tolist() == [[1.0, 2.0, 3.0], [4.0, 5.0, 0.6]] and lido.paredes["parede"].tolist() == [[7.0, 8.0, 9.0]]


@pytest.mark.parametrize("bruto, diz", [
    (b"nada", "cabeçalho"), (_cabecalho("polyBoundaryMesh"), "não é um campo"),
    (_cabecalho().replace(b"LSB", b"MSB"), "outra arquitetura"),
    (_cabecalho() + b"internalField nonuniform List<scalar> 9(\0\0\0\0\0\0\0\0);", "sem os 9 valores"),
    (_cabecalho() + b"internalField nonuniform List<vector> 0();", "outro tipo"),
    (_cabecalho() + b"internalField nonuniform List<scalar> (1);", "sem a contagem"),
    (_cabecalho() + b"internalField uniform x;", "um número"), (_cabecalho() + b"internalField outro;", "um valor"),
    (_cabecalho() + b"internalField uniform 1", "fim do arquivo"), (_cabecalho() + b"boundaryField { }", "valores das células")])
def test_um_arquivo_estragado_diz_o_que_ele_tem(tmp_path, bruto, diz):
    (tmp_path / "p").write_bytes(bruto)
    with pytest.raises(ErroFormato, match=diz) as erro:
        campos.ler(tmp_path / "p")
    assert str(erro.value).startswith("p: ")


# ---- o lugar de cada célula e de cada face --------------------------------------------------------------------------------------------
def _centros(malha) -> list[np.ndarray]:
    """O centro de cada célula, por tubo: (células ao longo, células da seção, 3), pela topologia da malha."""
    todos = malha.pontos()[malha_util.hexaedros(malha)].mean(axis=1)
    cortes = np.cumsum([tubo.n_ao_longo * malha.secao.n_celulas for tubo in malha.tubos])
    return [parte.reshape(-1, malha.secao.n_celulas, 3) for parte in np.split(todos, cortes[:-1])]


@pytest.mark.parametrize("nome", ["curva", "te", "dois_tes", "solda_te", "reducao", "te_curva"])
def test_a_ordem_das_celulas(nome):
    """A célula que o gerador de blocos numera k, com os pontos já no lugar deles, é a que core/cfd/ordem_celulas.py diz."""
    malha = caso(nome).malha
    pontos, celulas, _regioes = malha_util.montar(malha_util.reler(referencia.dicionario_blocos(malha)))
    no_lugar = malha.pontos()[referencia.ordem_dos_pontos(malha, pontos)]
    no_solver = no_lugar[celulas].mean(axis=1)
    lugares = ordem_celulas.lugares(malha)
    arrumados = lugares.em_ordem(malha, no_solver)
    for lido, esperado in zip(arrumados, _centros(malha), strict=True):
        assert np.allclose(lido, esperado, rtol=0.0, atol=1e-12)
    assert np.array_equal(lugares.no_solver(arrumados), no_solver)


@pytest.mark.parametrize("nome", ["curva", "te", "dois_tes", "curva_te", "solda_te", "te_curva"])
def test_o_lugar_das_faces_da_parede(nome):
    """A face que o gerador de blocos põe em cada parede é a que `localizar` diz: o centro dela é o da face da malha. No fundo de uma perna
    cega a célula da borda tem duas faces na mesma parede, a do lado e a do fundo."""
    malha = caso(nome).malha
    lido = malha_util.reler(referencia.dicionario_blocos(malha))
    pontos, celulas, _regioes = malha_util.montar(lido)
    no_lugar = malha.pontos()[referencia.ordem_dos_pontos(malha, pontos)]
    dono, contorno, centros, inicio = [], {}, {}, 5                                       # cinco faces de dentro antes das paredes
    for regiao, (da_regiao, faces) in malha_util.faces_do_contorno(lido).items():
        contorno[regiao] = {"nFaces": len(da_regiao), "startFace": inicio}
        cantos = np.take_along_axis(celulas[da_regiao], malha_util.FACES[faces], axis=1)
        dono.append(da_regiao)
        centros[regiao] = no_lugar[cantos].mean(axis=1)
        inicio += len(da_regiao)
    achadas = faces_parede.localizar(malha, ordem_celulas.lugares(malha), np.concatenate([np.zeros(5, dtype=int), *dono]), contorno)
    x, y, z = (achadas.arrumar({regiao: c[:, i] for regiao, c in centros.items()}) for i in range(3))
    for i, tubo in enumerate(malha.tubos):
        p = tubo.pontos_da_parede()
        esperado = (p[:-1] + p[1:] + np.roll(p[:-1], -1, axis=1) + np.roll(p[1:], -1, axis=1)) / 4.0
        assert np.allclose(np.stack([v.lados[i] for v in (x, y, z)], axis=-1), esperado, rtol=0.0, atol=1e-12)
        if tubo.cego:
            fundo = tubo.secoes(slice(-1, None))[0][secao_malha.quadrilateros(malha.secao)].mean(axis=1)
            assert np.allclose(np.stack([v.fundos[i] for v in (x, y, z)], axis=-1), fundo, rtol=0.0, atol=1e-12)
    assert set(x.fundos) == {i for i, tubo in enumerate(malha.tubos) if tubo.cego}
    assert {regiao: faces["nFaces"] for regiao, faces in contorno.items()} == malha.n_faces_parede


def test_as_faces_da_parede_de_outra_malha():
    """Uma lista de faces que não é a desta malha não se arruma em silêncio."""
    malha = caso("te").malha
    lugares = ordem_celulas.lugares(malha)
    n = malha.n_faces_parede
    com = lambda a, b: {"parede": {"nFaces": a, "startFace": 0}, "parede_alvo": {"nFaces": b, "startFace": a}}      # noqa: E731
    with pytest.raises(ValueError, match="esperadas"):
        faces_parede.localizar(malha, lugares, np.zeros(9 ** 6, dtype=int), com(n["parede"] + 1, n["parede_alvo"]))
    with pytest.raises(ValueError, match="fora do lugar"):
        faces_parede.localizar(malha, lugares, np.zeros(9 ** 6, dtype=int), com(n["parede"], n["parede_alvo"]))
    # uma face do alvo trocada com uma de fora dele: as contagens são as mesmas
    malha = caso("curva").malha
    donos = malha_util.faces_do_contorno(malha_util.reler(referencia.dicionario_blocos(malha)))
    dono, n = np.concatenate([donos[r][0] for r in ("parede", "parede_alvo")]), malha.n_faces_parede
    faces_parede.localizar(malha, ordem_celulas.lugares(malha), dono, com(n["parede"], n["parede_alvo"]))
    dono[[0, -1]] = dono[[-1, 0]]
    with pytest.raises(ValueError, match="fora do lugar"):
        faces_parede.localizar(malha, ordem_celulas.lugares(malha), dono, com(n["parede"], n["parede_alvo"]))


def test_a_area_das_faces():
    """No tubo reto, o polígono da parede; no tê, com o fundo da perna cega; e, em toda malha, a soma das áreas do gerador de blocos."""
    malha = caso("tubo_reto").malha
    tubo, n = malha.tubos[0], malha.secao.n_volta
    raio = caso("tubo_reto").caso.d / 2.0
    corda = 2.0 * raio * math.sin(math.pi / n)
    esperado = np.diff(tubo.estacoes)[:, None] * corda * np.ones((1, n))
    assert np.allclose(faces_parede.areas(malha).lados[0], esperado, rtol=1e-9)
    te = caso("te").malha
    fundo, = faces_parede.areas(te).fundos.values()
    assert fundo.sum() == pytest.approx(n / 2.0 * raio ** 2 * math.sin(2.0 * math.pi / n), rel=1e-12)


# ---- os números, à mão ----------------------------------------------------------------------------------------------------------------
def _campos(malha, tensao, pressao, velocidade=lambda c: 20.0 + c[..., 0], y_mais=lambda c: 100.0 + c[..., 0]) -> CamposDaMalha:
    """Os campos que são contas do centro de cada célula, como se o solver os tivesse gravado."""
    centros, volta = _centros(malha), malha.secao.n_volta

    def na_parede(conta):
        return NaParede([conta(c[:, :volta]) for c in centros], {i: conta(centros[i][-1]) for i, t in enumerate(malha.tubos) if t.cego})
    return CamposDaMalha(malha, 100, [velocidade(c) for c in centros], [pressao(c) for c in centros], na_parede(pressao), na_parede(tensao),
                         na_parede(y_mais) if y_mais else None)


def _historico(p_entrada: float = 7.0, refluxo: float = 0.0) -> Historico:
    um = np.ones(1)
    return Historico(np.array([100]), {"Ux": um}, np.ones((1, 3)), p_entrada * um, um, um, um, refluxo * um)


CONTA = Convergencia(100, {"Ux": 1e-5}, {"p": 1e-4}, True, True, True)


def _fluido(**mudancas) -> Fluido:
    return Fluido(**{**dict(rho=30.0, mu=1.5e-5, d=0.0978, u=29.3, d_minimo=0.0978, modelo=K_OMEGA_SST, alfa_gas=1.0, p=None), **mudancas})


@pytest.mark.parametrize("nome", ["te", "curva", "reducao"])
def test_os_numeros(nome):
    """Cada média, face por face: as da parede-alvo com o fundo da perna cega; e o atrito, só o das células entre a entrada e o plano
    de onde ela copia."""
    conta = caso(nome)
    malha, d, l_reciclo = conta.malha, conta.caso.d, conta.comprimentos.l_reciclo
    c = _campos(malha, lambda x: 2.0 + x[..., 0] - 3.0 * x[..., 1], lambda x: 50.0 * x[..., 0] - 20.0 * x[..., 2])
    n = re_.medir(c, _fluido(d_minimo=0.0489), l_reciclo, 0.0, _historico(refluxo=0.002), CONTA)
    pontos, volta = [tubo.secoes() for tubo in malha.tubos], malha.secao.n_volta
    soma = soma_y = area_total = do_trecho = area_trecho = 0.0
    valores = []
    for i, tubo in enumerate(malha.tubos):
        for k in range(tubo.n_ao_longo):
            for j in range(volta):
                quatro = [pontos[i][k][j], pontos[i][k][(j + 1) % volta], pontos[i][k + 1][(j + 1) % volta], pontos[i][k + 1][j]]
                area = float(np.linalg.norm(malha_util.centro_e_area(np.array([quatro]))[1]))
                tau = float(c.tensao.lados[i][k, j])
                if tubo.alvo0 <= k < tubo.alvo1:
                    valores.append(tau)
                    soma, soma_y, area_total = soma + tau * area, soma_y + float(c.y_mais.lados[i][k, j]) * area, area_total + area
                if i == 0 and tubo.estacoes[k + 1] <= l_reciclo:
                    do_trecho, area_trecho = do_trecho + tau * area, area_trecho + area
        if tubo.fundo_alvo:
            for j, celula in enumerate(secao_malha.quadrilateros(malha.secao)):
                area = float(np.linalg.norm(malha_util.centro_e_area(pontos[i][-1][celula][None])[1]))
                tau = float(c.tensao.fundos[i][j])
                valores.append(tau)
                soma, soma_y, area_total = soma + tau * area, soma_y + float(c.y_mais.fundos[i][j]) * area, area_total + area
    assert malha.tubos[0].estacoes[1] <= l_reciclo <= malha.tubos[0].estacoes[-1], "o trecho de entrada é do primeiro tubo"
    assert (n.tensao_alvo.minimo, n.tensao_alvo.maximo) == (min(valores), max(valores))
    assert n.tensao_alvo.medio == pytest.approx(soma / area_total, rel=TOL) and n.y_mais_alvo.medio == pytest.approx(soma_y / area_total, rel=TOL)
    tensao = do_trecho / area_trecho
    assert n.atrito == pytest.approx(8.0 * tensao / (30.0 * 29.3 ** 2), rel=TOL)
    altura = malha.secao.h1
    assert n.y_mais_teto == pytest.approx(soma_y / area_total * (0.12 * 0.0489 / 2.0) / (altura / 2.0), rel=TOL), "y/R ≤ 0.12 no mais estreito"
    pressoes = np.concatenate([p.ravel() for p in c.pressao])
    assert n.pressao == (float(pressoes.min()), float(pressoes.max())) and n.queda == 30.0 * 7.0
    assert n.velocidade_maxima == max(float(u.max()) for u in c.velocidade)
    assert (n.iteracao, n.residuos, n.variacoes, n.refluxo, n.densidade) == (100, CONTA.residuos, CONTA.variacoes, 0.002, None)
    assert d == 0.0978


def test_a_densidade_e_o_laminar():
    """Δρ/ρ = α·(p_máx − p_mín)/P; no laminar não há y⁺ nem teto."""
    conta = caso("tubo_reto")
    c = _campos(conta.malha, lambda x: 2.0 + 0.0 * x[..., 0], lambda x: 50.0 * x[..., 0], y_mais=None)
    faixa = np.ptp(np.concatenate([p.ravel() for p in c.pressao]))
    l_reciclo = conta.comprimentos.l_reciclo
    n = re_.medir(c, _fluido(alfa_gas=0.6, p=2.0e5), l_reciclo, 0.0, _historico(), CONTA)
    assert n.densidade == pytest.approx(0.6 * faixa / 2.0e5, rel=TOL) and n.y_mais_alvo is None and n.y_mais_teto is None
    assert re_.medir(c, _fluido(alfa_gas=0.0, p=2.0e5), l_reciclo, 0.0, _historico(), CONTA).densidade is None
    # a mesma conta com outra pressão, sem medir outra vez: só a densidade muda
    for fluido in (_fluido(alfa_gas=0.6, p=5.0e4), _fluido(alfa_gas=0.6, p=None), _fluido(alfa_gas=0.0, p=2.0e5)):
        assert re_.com_o_fluido_de_agora(n, fluido) == re_.medir(c, fluido, l_reciclo, 0.0, _historico(), CONTA)
    assert re_.com_o_fluido_de_agora(n, _fluido(alfa_gas=0.6, p=5.0e4)).densidade == pytest.approx(0.6 * faixa / 5.0e4, rel=TOL)
    laminar = re_.medir(c, _fluido(modelo=LAMINAR, u=0.0092), l_reciclo, 0.0, _historico(), CONTA)
    assert laminar.atrito_tubo == pytest.approx(64.0 / (30.0 * 0.0092 * 0.0978 / 1.5e-5), rel=TOL)


def test_o_atrito_do_tubo_desenvolvido():
    """As fórmulas do docstring, com as constantes delas escritas aqui."""
    assert re_.atrito_desenvolvido(500.0, LAMINAR, 0.0) == 0.128
    assert re_.atrito_desenvolvido(3000.0, K_OMEGA_SST, 0.01) is None
    assert re_.atrito_desenvolvido(8000.0, K_OMEGA_SST, 0.0) == pytest.approx(0.3164 / 8000.0 ** 0.25, rel=1e-3)
    for re in (5.0e4, 5.0e5, 5.0e6):
        lam = re_.atrito_desenvolvido(re, K_OMEGA_SST, 0.0)
        w = re * math.sqrt(lam)
        assert 1.0 / math.sqrt(lam) == pytest.approx(1.920 * math.log10(w) - 0.475 - 7.04 / w ** 0.55, rel=1e-13), "McKeon et al. (2005)"
        for ks in (1.0e-5, 1.0e-3, 5.0e-2):
            lam = re_.atrito_desenvolvido(re, K_OMEGA_SST, ks)
            assert 1.0 / math.sqrt(lam) == pytest.approx(-2.0 * math.log10(ks / 3.7 + 2.51 / (re * math.sqrt(lam))), rel=1e-13), "Colebrook"


NUMEROS = NumerosDoEscoamento(400, {"Ux": 1e-6}, {P_ENTRADA: 1e-4, TENSAO: 2e-4, VAZAO: 0.0}, 5300.0, (-10.0, 5300.0), 18.6, Faixa(5.0, 50.0, 105.0), Faixa(120.0, 200.0, 280.0),
                              900.0, 0.0190, 0.0200, 0.02, 0.0)


def test_os_numeros_vao_e_voltam():
    assert re_.de_dict(NUMEROS.para_dict()) == NUMEROS and NUMEROS.desvio_atrito == pytest.approx(-0.05, rel=TOL)
    laminar = replace(NUMEROS, y_mais_alvo=None, y_mais_teto=None, densidade=None, atrito_tubo=None)
    assert re_.de_dict(laminar.para_dict()) == laminar and laminar.desvio_atrito is None
    certo = NUMEROS.para_dict()
    for errado in ({}, None, [], {**certo, "queda": "5300"}, {**certo, "queda": True}, {**certo, "iteracao": 4.0}, {**certo, "outro": 1.0},
                   {**certo, "pressao": [1.0]}, {**certo, "tensao_alvo": {"minimo": 1.0}}, {**certo, "residuos": {"Ux": None}},
                   {**certo, "residuos": {"Uw": 1e-6}}, {**certo, "variacoes": {P_ENTRADA: 1e-4}},
                   {**certo, "refluxo": None}, {c: v for c, v in certo.items() if c != "atrito"}):
        with pytest.raises(ValueError):
            re_.de_dict(errado)


@pytest.mark.parametrize("mudancas, esperado", [
    ({}, []),
    ({"refluxo": 1.0e-10}, []),
    ({"refluxo": 0.02}, [Aviso("aviso.cfd.refluxo", {"parte": 2.0})]),
    ({"atrito": 0.0181}, []),
    ({"atrito": 0.0170}, [Aviso("aviso.cfd.atrito", {"calculado": 0.0170, "tubo": 0.02, "desvio": 100.0 * (0.0170 / 0.02 - 1.0), "maximo": 10.0})]),
    ({"atrito": 0.0230}, [Aviso("aviso.cfd.atrito", {"calculado": 0.0230, "tubo": 0.02, "desvio": 100.0 * (0.0230 / 0.02 - 1.0), "maximo": 10.0})]),
    ({"atrito": 0.0100, "atrito_tubo": None}, []),
    ({"y_mais_alvo": Faixa(5.0, 25.0, 40.0)}, [Aviso("aviso.cfd.y_calculado_baixo", {"valor": 25.0, "minimo": 30.0})]),
    ({"y_mais_teto": 150.0}, [Aviso("aviso.cfd.y_calculado_alto", {"valor": 200.0, "teto": 150.0})]),
    ({"densidade": 0.044}, []),
    ({"densidade": 0.06}, [Aviso("aviso.cfd.densidade", {"valor": 6.0, "maximo": 100.0 * 0.3 ** 2 / 2.0})])])
def test_os_avisos_do_resultado(mudancas, esperado):
    assert re_.avisos(replace(NUMEROS, **mudancas)) == esperado


def test_ao_longo_do_tubo():
    """A média em volta do tubo, com a distância contada da entrada por todos os tubos da linha; numa curva, o que cresce de um lado e
    diminui do outro tem média zero, também onde as faces do lado de fora são mais compridas."""
    conta = caso("curva")
    malha = conta.malha
    c = _campos(malha, lambda x: 0.0 * x[..., 0], lambda x: 0.0 * x[..., 0])
    tubo, = malha.tubos
    k = np.arange(malha.secao.n_volta)
    lado = np.cos(2.0 * math.pi * k / len(k) + math.pi / len(k))          # no meio de cada face
    da_estacao = np.linspace(3.0, 9.0, tubo.n_ao_longo)
    c = replace(c, tensao=NaParede([da_estacao[:, None] + 5.0 * lado[None]], {}))
    a = re_.ao_longo(c)
    assert np.allclose(a.tensao, da_estacao, rtol=1e-12) and np.allclose(a.s, (tubo.estacoes[1:] + tubo.estacoes[:-1]) / 2.0, rtol=TOL)
    areas = faces_parede.areas(malha).lados[0]
    pela_area = (c.tensao.lados[0] * areas).sum(axis=1) / areas.sum(axis=1)
    assert np.abs(pela_area - da_estacao).max() > 0.5, "o caso não distingue as duas médias"
    # num tê, os dois tubos da linha em fila, sem a perna cega
    te = caso("te").malha
    a = re_.ao_longo(_campos(te, lambda x: 0.0 * x[..., 0] + 4.0, lambda x: 0.0 * x[..., 0]))
    chega, ramal, _cega = te.tubos
    assert len(a.s) == chega.n_ao_longo + ramal.n_ao_longo and np.all(np.diff(a.s) > 0.0) and np.allclose(a.tensao, 4.0, rtol=TOL)
    assert a.s[-1] == pytest.approx(chega.estacoes[-1] + (ramal.estacoes[-1] + ramal.estacoes[-2]) / 2.0, rel=TOL)


# ---- de uma malha a outra -------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("componente", ["curva", "te_cego"])
def test_levar_o_escoamento_a_malha_com_a_saida_mais_longe(componente):
    """Na parte que as duas têm, a célula mais perto no mesmo lugar da seção; além da saída de antes, a última seção de antes. O tubo é
    reto ali: a velocidade não gira."""
    de, para = (isolado(componente, l_jusante_d=x).malha for x in (3.0, 6.0))
    antes, depois = ordem_celulas.lugares(de), ordem_celulas.lugares(para)
    velhos, novos = _centros(de), _centros(para)
    campo_u = [np.stack([1.0 + c[..., 0], c[..., 1] ** 2, c[..., 2]], axis=-1) for c in velhos]
    levados = partida.transportar(de, para, {"p": antes.no_solver([c[..., 0] for c in velhos]), "U": antes.no_solver(campo_u)})
    p, u = (depois.em_ordem(para, levados[nome]) for nome in ("p", "U"))
    for i, (velho, novo) in enumerate(zip(velhos, novos, strict=True)):
        n = len(velho)
        quais = np.array([int(np.abs((para.tubos[i].estacoes[k] + para.tubos[i].estacoes[k + 1]) / 2.0
                                     - (de.tubos[i].estacoes[:-1] + de.tubos[i].estacoes[1:]) / 2.0).argmin()) for k in range(len(novo))])
        assert quais.max() == n - 1 and (componente == "te_cego" or np.count_nonzero(quais == n - 1) > 1)
        assert np.allclose(p[i], velho[quais][..., 0], rtol=1e-12, atol=1e-14)
        if i != 0 or componente == "te_cego":
            assert np.allclose(u[i], campo_u[i][quais], rtol=1e-9, atol=1e-9)


def test_uma_velocidade_ao_longo_do_tubo_gira_com_ele():
    """Entre duas malhas de uma curva com outras estações, a velocidade ao longo do tubo continua ao longo dele."""
    de = isolado("curva", l_jusante_d=3.0).malha
    para = isolado("curva", l_jusante_d=6.0, l_montante_d=8.5).malha
    antes, depois = ordem_celulas.lugares(de), ordem_celulas.lugares(para)

    def ao_longo(malha):
        tubo = malha.tubos[0]
        t = tubo.varredura.triedros((tubo.estacoes[1:] + tubo.estacoes[:-1]) / 2.0)[:, 1]
        return [np.repeat(t[:, None], malha.secao.n_celulas, axis=1)]
    levados = partida.transportar(de, para, {"U": antes.no_solver(ao_longo(de))})
    assert np.allclose(depois.em_ordem(para, levados["U"])[0], ao_longo(para)[0], atol=1e-12)


def test_um_te_que_so_a_saida_mais_longe_alcanca():
    """Os tubos que a malha de antes não tinha tomam a última seção dela, a da saída: a velocidade continua ao longo do tubo, que ali já
    virou, e na perna cega o fluido começa parado."""
    nos = [_no(0, 0, 0), _no(3, 0, 0, "te_cego"), _no(3, 1.0, 0, "te_cego"), _no(3, 1.0, 3)]
    de, para = (rota(nos, T2, l_jusante_d=x).malha for x in (8.0, 14.0))
    assert [len(m.tubos) for m in (de, para)] == [3, 5]
    antes, depois = ordem_celulas.lugares(de), ordem_celulas.lugares(para)

    def direcoes(tubo):
        t = tubo.varredura.triedros((tubo.estacoes[1:] + tubo.estacoes[:-1]) / 2.0)[:, 1]
        return np.repeat(t[:, None], de.secao.n_celulas, axis=1)
    p = [1000.0 * i + c[..., 0] + 3.0 * c[..., 1] for i, c in enumerate(_centros(de))]
    modulo = 5.0 + np.arange(de.secao.n_celulas) / 100.0                     # outro em cada lugar da seção
    levados = partida.transportar(de, para, {"p": antes.no_solver(p), "U": antes.no_solver([modulo[:, None] * direcoes(t) for t in de.tubos])})
    p_novo, u_novo = (depois.em_ordem(para, levados[nome]) for nome in ("p", "U"))
    da_linha, cega = para.n_na_linha - 1, para.tes[1].cega
    for novo in (da_linha, cega):
        assert np.array_equal(p_novo[novo], np.tile(p[1][-1], (para.tubos[novo].n_ao_longo, 1)))
    assert np.allclose(u_novo[da_linha], modulo[:, None] * direcoes(para.tubos[da_linha]), atol=1e-12) and np.all(u_novo[cega] == 0.0)
    assert abs(direcoes(para.tubos[da_linha])[0, 0] @ direcoes(de.tubos[1])[0, 0]) < 1e-12 and np.any(u_novo[para.tes[0].cega])


def test_outra_secao_nao_se_transporta():
    de, para = caso("curva").malha, caso("curva_y50").malha
    assert de.secao != para.secao and partida.transportar(de, para, {"p": np.zeros(de.n_celulas)}) is None


def test_os_campos_de_partida_se_escrevem_e_se_leem(tmp_path):
    """Os de core/cfd/contorno.py, com um valor por célula no lugar do de todas."""
    corpos = contorno.campos(_fluido(), (1.0, 0.0, 0.0), 0.489, 0.0)
    for nome, corpo in corpos.items():
        n = 3 if contorno.CLASSES[nome][0] == "volVectorField" else 1
        dentro = np.random.default_rng(2).normal(size=(5, 3) if n == 3 else 5)
        campos.escrever(tmp_path / "0" / nome, contorno.CLASSES[nome][0], corpo, dentro)
        assert campos.ler(tmp_path / "0" / nome).dentro.tobytes() == dentro.tobytes()
