"""DE ONDE A AREIA PARTE E O QUE O SOLVER RECEBE DELA (core/cfd/caso_areia.py, gravidade.py, injecao_areia.py, escrita_areia.py), com as
contas refeitas à mão."""
from __future__ import annotations

import math
from dataclasses import replace
from statistics import NormalDist

import numpy as np
import pytest

from core.cfd import caso_areia, caso_cfd, dicionario, escrita_areia, gravidade, injecao_areia, ordem_celulas, secao_malha, trajetorias
from core.cfd.caso_areia import CasoAreia
from core.cfd.caso_cfd import CasoCFD
from core.cfd.caso_escoamento import LAMINAR, CasoEscoamento
from core.cfd.dominio import ResultadoCFD
from core.cfd.malha_bloco import centro_e_area
from core.dnv.avisos import ErroEntrada
from tests.malha_casos import AGUA, CASOS, GROSSA, caso, isolado

TOL = 1.0e-12


def _com(areia: dict | None = None, **outras) -> ResultadoCFD:
    """A curva dos ensaios, com outras entradas da areia; `outras`: na análise de erosão de baixo."""
    return isolado("curva", caso=outras, areia=CasoAreia(**(areia or {})))


# ---- as entradas ------------------------------------------------------------------------------------------------------------------------
def test_as_entradas_vao_e_voltam():
    outra = CasoAreia(80_000, 7, 2.5, 0.05, 0.7, 0.9, False, 0.2, 0.2, 1.3, 2.0, gravidade.VIRA_PARA_CIMA)
    for e in (CasoAreia(), outra):
        assert caso_areia.validar(e.para_dict()) == e and set(e.para_dict()) == set(caso_areia.CHAVES)
    # um projeto de antes da areia não tem a chave: ganha os valores iniciais
    antigo = {c: v for c, v in CasoCFD().para_dict().items() if c != "areia"}
    assert caso_cfd.validar(antigo).areia == CasoAreia()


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
    ({"posicao": "de_lado"}, "erro.analise.opcao"), ({"outra": 1}, "erro.caso_chave_desconhecida")])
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
    assert escrita_areia.peso(outra) == escrita_areia.peso(de_rota) == (0.0, 0.0, -9.80665)
    assert escrita_areia.peso(_com({"posicao": gravidade.ENTRA_SUBINDO})) == (-9.80665, 0.0, 0.0)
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
    assert np.array_equal(u[face], p.velocidade)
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
    for campo in ("posicao", "velocidade", "diametro"):
        assert np.array_equal(getattr(todas, campo)[1000:], getattr(depois, campo))


# ---- os arquivos ------------------------------------------------------------------------------------------------------------------------------
def _escrever(pasta, res: ResultadoCFD, n: int = 1003, processos: int = 1, **como):
    for nome in ("system", "constant"):
        (pasta / nome).mkdir(parents=True)
    _cantos, centros, _areas, _dentro = _entrada(res)
    partida = injecao_areia.partir(res.malha, _perfil(centros, res.caso.d / 2.0), 1, n, res.caso.d_p_um * 1.0e-6, res.entradas.areia.espalhamento)
    escrita_areia.escrever(pasta, res, partida, ordem_celulas.lugares(res.malha), processos, **como)
    return partida


def test_a_nuvem(tmp_path):
    res = _com({"e_normal": 0.9, "e_paralela": 0.6, "courant": 0.2}, rho_p=2500.0)
    _escrever(tmp_path, res)
    nuvem = dicionario.ler(tmp_path / "constant/kinematicCloudProperties")
    solucao, sub = nuvem["solution"], nuvem["subModels"]
    assert (solucao["coupled"], solucao["transient"]) == ("no", "yes") and solucao["maxCo"] == 0.2
    assert nuvem["constantProperties"]["rho0"] == 2500.0 == escrita_areia.densidade(res.caso)
    assert set(sub["particleForces"]) == {"sphereDrag", "gravity", "pressureGradient", "virtualMass"}
    assert sub["particleForces"]["virtualMass"]["Cvm"] == 0.5
    paredes, volta, bocas, sai = sub["localInteractionCoeffs"]["patches"]
    assert volta == {"type": "rebound", "e": 0.9, "mu": 0.4} and sai == {"type": "escape"}
    assert paredes == "(parede|parede_alvo)" and bocas == "(entrada|saida)"
    assert sub["dispersionModel"] == "stochasticDispersionRAS"
    registro = nuvem["cloudFunctions"]["impacts"]
    assert registro["maxStoredParcels"] == 2_000_000_000 and set(registro["fields"]) >= {"facei", "origId", "U", "d", "age"}


def test_sem_turbulencia_o_solver_nao_espalha(tmp_path):
    _escrever(tmp_path / "a", _com({"turbulencia": False}))
    laminar = isolado("tubo_reto", replace(GROSSA, h1_um=2000.0), replace(AGUA, v_ls=0.02), escoamento=CasoEscoamento(modelo=LAMINAR))
    _escrever(tmp_path / "b", laminar)
    for pasta in ("a", "b"):
        assert dicionario.ler(tmp_path / pasta / "constant/kinematicCloudProperties")["subModels"]["dispersionModel"] == "none"


def test_as_levas_lancam_todas_uma_vez(tmp_path):
    """Vinte levas, três passos entre duas: cada arquivo tem a parte dela, na ordem da sequência, e a leva parte no meio de um passo, para
    o arredondamento não a lançar duas vezes nem nenhuma."""
    res, n = _com(), 1003
    partida = _escrever(tmp_path, res, n)
    levas = dicionario.ler(tmp_path / "constant/kinematicCloudProperties")["subModels"]["injectionModels"]
    controle = dicionario.ler(tmp_path / "system/controlDict")
    dt = controle["deltaT"]
    assert len(levas) == 20 and dt == pytest.approx(res.dominio.linha.comprimento / res.fluido.u / 60.0, rel=TOL)
    lidas = []
    for i in range(20):
        leva = levas[f"batch{i}"]
        assert leva["type"] == "kinematicLookupTableInjection" and leva["duration"] == dt and leva["randomise"] == "no"
        assert leva["SOI"] / dt == pytest.approx(3 * i + 0.5, rel=TOL)
        linhas = (tmp_path / "constant" / leva["inputFile"].strip('"')).read_text("ascii").split("\n(\n")[1].split("\n)")[0].split("\n")
        assert 50 <= len(linhas) <= 51 and math.floor(len(linhas) * leva["parcelsPerSecond"] * dt) == len(linhas)
        lidas += [[float(x) for x in linha.replace("(", " ").replace(")", " ").split()] for linha in linhas]
    lidas = np.array(lidas)
    assert np.array_equal(lidas[:, :3], partida.posicao) and np.array_equal(lidas[:, 3:6], partida.velocidade)
    assert np.array_equal(lidas[:, 6], partida.diametro) and np.all(lidas[:, 7] == escrita_areia.densidade(res.caso))
    # o tempo máximo da rodada; os choques vão para o disco quatro vezes por travessia, e no fim, quando o programa manda
    assert controle["endTime"] == pytest.approx(30.0 * 60.0 * dt, rel=TOL) and (controle["writeInterval"], controle["purgeWrite"]) == (15, 1)
    assert controle["functions"]["stopNow"]["action"] == "writeNow"


def test_uma_corrida_de_caminhos_registra_caminhos(tmp_path):
    _escrever(tmp_path, caso("curva"), caminhos=True)
    funcoes = dicionario.ler(tmp_path / "constant/kinematicCloudProperties")["cloudFunctions"]
    assert funcoes == {"tracks": {"type": "particleTracks", "trackInterval": 1, "maxSamples": trajetorias.MAXIMO_PONTOS, "resetOnWrite": "no"}}
    controle = dicionario.ler(tmp_path / "system/controlDict")          # o caminho inteiro num arquivo só, no fim
    assert (controle["writeInterval"], controle["purgeWrite"]) == (1800, 0)


def test_a_gravidade_no_arquivo(tmp_path):
    _escrever(tmp_path, _com({"posicao": gravidade.VIRA_PARA_BAIXO}))
    assert dicionario.ler(tmp_path / "constant/g")["value"] == [0.0, 9.80665, 0.0]
    assert "[0 1 -2 0 0 0 0];" in (tmp_path / "constant/g").read_text("ascii")


def test_a_impressao_diz_o_que_muda_os_choques():
    """As entradas que mudam por onde a areia anda pedem outra simulação; o número de partículas, o que se exige do pico, o disco, o
    estudo de malha e o material da parede, não."""
    ref = escrita_areia.impressao(_com())
    mudam = [{"espalhamento": 0.05}, {"e_normal": 0.8}, {"e_paralela": 0.9}, {"turbulencia": False}, {"courant": 0.2},
             {"posicao": gravidade.ENTRA_SUBINDO}]
    assert all(escrita_areia.impressao(_com(m)) != ref for m in mudam)
    assert all(escrita_areia.impressao(_com(**m)) != ref for m in ({"d_p_um": 200.0}, {"rho_p": 2500.0}, {"v_gs": 20.0}))
    nao = [{"particulas": 100_000}, {"rodadas": 9}, {"erro_pct": 1.0}, {"disco_d": 0.2}, {"razao_malha": 2.0}, {"razao_primeira": 2.0}]
    assert all(escrita_areia.impressao(_com(m)) == ref for m in nao)
    assert all(escrita_areia.impressao(_com(**m)) == ref for m in ({"material": "wc_dc05"}, {"carga_areia": 77.0}))


def test_os_casos_das_reguas_tem_areia():
    assert all(caso(nome).entradas.areia == CasoAreia() for nome in ("curva", "te", "reducao")) and len(CASOS) > 20
