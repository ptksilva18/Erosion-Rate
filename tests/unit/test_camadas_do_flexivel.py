"""OS DADOS DAS CAMADAS de um duto flexível (core/geometria/camadas/): o que se guarda e o que se recusa ao ler, as contas de cada forma refeitas à
mão no cilindro desenrolado, o perfil da tira da carcaça medido na linha desenhada, e os avisos do que não bate entre camadas. Nenhum dado muda a
conta da erosão."""
from __future__ import annotations

import copy
import json
import math
from dataclasses import replace

import numpy as np
import pytest

import idiomas
from core.dnv import riser as riser_dnv
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from core.geometria import riser as riser_geo
from core.geometria.camadas import conferencia, medidas, numeros, tira
from core.geometria.camadas import dados as dc
from core.geometria.riser import EntradasRiser
from tests import camadas_casos as casos

BASE = Caso(componente="flexivel", d=casos.D, mbr=3.0, v_ls=3.0, v_gs=8.0, carga_areia=2.0, t_fita_mm=1.0)
DENTRO = 1000.0 * casos.D


def _medir(tipo: str, bruto: dict, dentro: float = 200.0, espessura: float = 4.0) -> medidas.Medida:
    return medidas.medir(dc.validar(tipo, bruto, 1), dentro, espessura, 1)


def _recusa(funcao, *args) -> ErroEntrada:
    with pytest.raises(ErroEntrada) as erro:
        funcao(*args)
    texto = idiomas.traduzir(erro.value.chave, "pt", **erro.value.params)
    assert "⟦" not in texto and "{" not in texto, texto
    return erro.value


# ---- o arquivo ----

def test_uma_camada_sem_dados_grava_se_como_antes():
    sem = casos.entradas(camadas=[{"tipo": c["tipo"], "espessura_mm": c["espessura_mm"]} for c in casos.camadas()])
    assert json.dumps(riser_geo.validar(sem).para_dict()) == json.dumps(sem)


def test_os_dados_vao_e_voltam_inteiros():
    com = casos.entradas()
    lidas = riser_geo.validar(json.loads(json.dumps(com)))
    assert [type(c.dados) for c in lidas.camadas] == [dc.Tira, dc.Extrudada, dc.Perfis, dc.Perfis, dc.Fitas, dc.Fios, dc.Fitas, dc.Fios, dc.Fitas, type(None)]
    assert json.dumps(lidas.para_dict()) == json.dumps(com)
    assert riser_geo.validar(json.loads(json.dumps(lidas.para_dict()))) == lidas


def test_cada_forma_tem_um_nome_em_cada_campo():
    """O que a tela e as mensagens escrevem de cada dado existe nas três línguas."""
    for lingua in idiomas.LINGUAS:
        textos = idiomas.TEXTOS[lingua]
        for classe, campos in dc.CAMPOS.items():
            assert all("param." + dc.param(classe, campo.chave) in textos for campo in campos), (lingua, classe)
            assert {campo.chave for campo in campos} | ({dc.PARTES[classe][0]} if classe in dc.PARTES else set()) == set(classe.__dataclass_fields__)
        assert all("ui.camada.conta." + chave in textos for chave in numeros.CHAVES)


@pytest.mark.parametrize(("tipo", "bruto", "muda", "chave"), [
    ("carcaca", casos.TIRA, {"passo": 0.0}, "erro.camada.fora"), ("carcaca", casos.TIRA, {"passo": 10001.0}, "erro.camada.fora"),
    ("carcaca", casos.TIRA, {"passo": math.nan}, "erro.camada.valor"), ("carcaca", casos.TIRA, {"passo": True}, "erro.camada.valor"),
    ("carcaca", casos.TIRA, {"passo": "16"}, "erro.camada.valor"), ("carcaca", casos.TIRA, {"entradas": 1.0}, "erro.camada.valor"),
    ("carcaca", casos.TIRA, {"entradas": 0}, "erro.camada.fora"), ("carcaca", casos.TIRA, {"angulo_alma": 90.5}, "erro.camada.fora"),
    ("carcaca", casos.TIRA, {"sentido": "acima"}, "erro.camada.valor"), ("carcaca", casos.TIRA, {"sentido": ["direita"]}, "erro.camada.valor"),
    ("carcaca", casos.TIRA, {"material": "x" * 121}, "erro.camada.valor"), ("carcaca", casos.TIRA, {"material": None}, "erro.camada.valor"),
    ("carcaca", casos.TIRA, {"forma": "fios"}, "erro.camada.valor"), ("carcaca", casos.TIRA, {"forma": None}, "erro.camada.valor"),
    ("carcaca", casos.TIRA, {"outra": 1.0}, "erro.riser.camada_campos"), ("armadura_tracao", casos.fios(46, "direita"), {"angulo": 90.0}, "erro.camada.fora"),
    ("barreira_pressao", casos.CAPA, {"subcamadas": [{"espessura": 0.0, "material": ""}]}, "erro.camada.fora"),
    ("barreira_pressao", casos.CAPA, {"subcamadas": [{"espessura": 1.0}]}, "erro.riser.camada_campos"),
    ("barreira_pressao", casos.CAPA, {"subcamadas": [1.0]}, "erro.riser.camada_campos"),
    ("barreira_pressao", casos.CAPA, {"subcamadas": {}}, "erro.camada.valor"),
    ("barreira_pressao", casos.CAPA, {"subcamadas": [{"espessura": 1.0, "material": ""}] * 101}, "erro.camada.valor"),
    ("antiflambagem", casos.fitas(("direita",), ""), {"fibras": -90.0}, "erro.camada.fora"),
    ("antiflambagem", casos.fitas(("direita",), ""), {"tecido": "sarja"}, "erro.camada.valor")])
def test_o_que_se_recusa_ao_ler(tipo, bruto, muda, chave):
    dc.validar(tipo, bruto, 3)
    erro = _recusa(dc.validar, tipo, {**bruto, **muda}, 3)
    assert erro.chave == chave and erro.params["camada"] == 3


def test_um_campo_a_menos_ou_dados_que_nao_sao_um_dicionario():
    bruto = {chave: valor for chave, valor in casos.TIRA.items() if chave != "passo"}
    assert _recusa(dc.validar, "carcaca", bruto, 1).params["chaves"] == "passo"
    assert _recusa(dc.validar, "carcaca", [1.0], 1).chave == "erro.riser.camada_campos"


# ---- o que se enrola ----

def test_a_helice_no_cilindro_desenrolado():
    """46 fios de 12 mm a 30° no diâmetro médio de 204 mm: as retas paralelas na faixa de largura π·204."""
    h = _medir("armadura_tracao", casos.fios(46, "direita")).helices[0]
    volta, phi = math.pi * 204.0, math.radians(30.0)
    assert h.d_medio == 204.0 and h.angulo == 30.0 and h.sentido == "direita"
    assert math.isclose(h.avanco, volta / math.tan(phi), rel_tol=1e-12)
    assert math.isclose(h.vao, volta / 46 * math.cos(phi), rel_tol=1e-12) and math.isclose(h.vao, h.avanco * math.sin(phi) / 46, rel_tol=1e-12)
    assert math.isclose(h.preenchimento, 12.0 * 46 / math.cos(phi) / volta, rel_tol=1e-12)          # a parte da volta que os fios cortados ocupam
    assert math.isclose(h.abertura, h.vao - 12.0, rel_tol=1e-12)


def test_o_angulo_e_o_avanco_tem_de_bater():
    volta = math.pi * 204.0
    so_avanco = _medir("armadura_tracao", casos.fios(40, "direita", angulo=None, avanco=volta / math.tan(math.radians(31.7)))).helices[0]
    assert math.isclose(so_avanco.angulo, 31.7, rel_tol=1e-12)
    # com os dois vale o avanço, até à décima de grau de um ângulo arredondado
    dentro = _medir("armadura_tracao", casos.fios(46, "direita", angulo=30.0, avanco=volta / math.tan(math.radians(30.09)))).helices[0]
    assert math.isclose(dentro.angulo, 30.09, rel_tol=1e-12)
    erro = _recusa(_medir, "armadura_tracao", casos.fios(46, "direita", angulo=30.0, avanco=volta / math.tan(math.radians(30.11))))
    assert erro.chave == "erro.camada.angulo_avanco" and math.isclose(erro.params["outro"], 30.11, rel_tol=1e-9)


def test_os_fios_que_nao_cabem_na_volta():
    cabem = math.floor(math.pi * 204.0 * math.cos(math.radians(30.0)) / 12.0)
    assert _medir("armadura_tracao", casos.fios(cabem, "direita")).helices[0].abertura > 0.0
    assert _recusa(_medir, "armadura_tracao", casos.fios(cabem + 1, "direita")).chave == "erro.camada.nao_cabem"


def test_o_perfil_que_se_intertrava():
    """Duas entradas com o avanço de 20 mm em 200 + 6.2 mm: o vão é o avanço de uma ao da outra, na perpendicular a elas."""
    m = _medir("armadura_pressao", casos.Z, 200.0, 6.2)
    h = m.helices[0]
    phi = math.atan(math.pi * 206.2 / 20.0)
    assert math.isclose(math.radians(h.angulo), phi, rel_tol=1e-12) and math.isclose(h.vao, 10.0 * math.sin(phi), rel_tol=1e-12)
    trespasse = 14.0 + 1.0 - 10.0 * math.sin(phi)
    assert math.isclose(next(n.valor for n in numeros.numeros(m) if n.chave == "trespasse"), trespasse, rel_tol=1e-12)
    # mais que a metade do perfil, ou nada, não é intertravar; e duas abas não passam da altura
    assert _recusa(_medir, "armadura_pressao", {**casos.Z, "largura": 18.5}, 200.0, 6.2).chave == "erro.camada.trespasse"
    assert _recusa(_medir, "armadura_pressao", {**casos.Z, "largura": 8.9}, 200.0, 6.2).chave == "erro.camada.trespasse"
    assert _recusa(_medir, "armadura_pressao", {**casos.Z, "aba": 3.2}, 200.0, 6.2).params["maximo"] == 3.1


def test_o_perfil_retangular_pela_folga():
    """Com a largura e a folga, o ângulo sai do vão: n·(b + g) = π·D·cos φ."""
    bruto = casos.perfis("retangular", avanco=None, folga=1.0)
    h = _medir("armadura_pressao", bruto, 200.0, 5.0).helices[0]
    assert math.isclose(2 * 15.0, math.pi * 205.0 * math.cos(math.radians(h.angulo)), rel_tol=1e-12)
    assert _recusa(_medir, "armadura_pressao", {**bruto, "angulo": h.angulo + 0.2}, 200.0, 5.0).chave == "erro.camada.angulo_largura"
    assert _medir("armadura_pressao", {**bruto, "angulo": h.angulo + 0.05}, 200.0, 5.0).helices[0].angulo == h.angulo + 0.05
    assert _recusa(_medir, "armadura_pressao", {**bruto, "n": 50}, 200.0, 5.0).chave == "erro.camada.nao_cabem"


def test_as_fitas_de_cada_ply():
    """O diâmetro médio de cada ply, o ângulo pela sobreposição, e a espessura média pelo volume das fitas numa volta."""
    m = _medir("fita_antidesgaste", casos.fitas(("direita", "esquerda"), "PA"), 200.0, 2.0)
    assert [h.d_medio for h in m.helices] == [201.0, 203.0] and [h.sentido for h in m.helices] == ["direita", "esquerda"]
    media = 0.0
    for h in m.helices:
        assert math.isclose(h.vao, 52.0, rel_tol=1e-12) and math.isclose(math.cos(math.radians(h.angulo)), 52.0 / (math.pi * h.d_medio), rel_tol=1e-12)
        comprida = math.hypot(math.pi * h.d_medio, h.avanco)                         # o de uma volta da fita
        media += 60.0 * 0.5 * comprida / (math.pi * h.d_medio * h.avanco)
    esperada, maior = medidas.espessura_das_fitas(m.dados, m.helices)
    assert math.isclose(esperada, media, rel_tol=1e-12) and maior == 2 * 2 * 0.5
    # com a sobreposição maior que a metade da largura empilham-se três
    tres = _medir("fita_antidesgaste", casos.fitas(("direita",), "PA", sobreposicao=35.0), 200.0, 2.0)
    assert medidas.espessura_das_fitas(tres.dados, tres.helices)[1] == 1.5
    assert _recusa(_medir, "fita_antidesgaste", casos.fitas(("direita",), "PA", sobreposicao=60.0), 200.0, 2.0).chave == "erro.camada.sobreposicao"


def test_as_fibras_com_o_eixo_do_duto():
    """A direção da fibra: a da fita, com a hélice de cada lado, girada do ângulo dela no plano da fita."""
    bruto = casos.fitas(("direita", "esquerda"), "aramida", tecido="plano", fibras=20.0)
    m = _medir("antiflambagem", bruto, 200.0, 2.0)
    for h, lado in zip(m.helices, (1.0, -1.0)):
        fita = np.array([math.cos(math.radians(h.angulo)), lado * math.sin(math.radians(h.angulo))])        # ao longo do duto e em volta dele
        c, s = math.cos(math.radians(20.0)), math.sin(math.radians(20.0))
        urdume = np.array([[c, -s], [s, c]]) @ fita
        for direcao, angulo in zip((urdume, np.array([-urdume[1], urdume[0]])), medidas.fibras(m.dados, h)):
            assert -90.0 <= angulo <= 90.0
            assert abs(direcao[0] * math.sin(math.radians(angulo)) - direcao[1] * math.cos(math.radians(angulo))) < 1e-12
    unidirecional = dc.validar("antiflambagem", {**bruto, "tecido": "unidirecional"}, 1)
    assert len(medidas.fibras(unidirecional, m.helices[0])) == 1 and medidas.fibras(replace(unidirecional, fibras=None), m.helices[0]) == ()


def test_o_que_falta_diz_se_pelo_nome():
    assert _medir("armadura_tracao", {**casos.fios(46, "direita"), "n": None, "angulo": None}).faltam == ("n", "angulo")
    assert _medir("armadura_tracao", {**casos.fios(46, "direita"), "sentido": None}).faltam == ("sentido",)       # as contas saem; o desenho espera
    assert _medir("armadura_tracao", {**casos.fios(46, "direita"), "sentido": None}).helices
    assert _medir("armadura_pressao", {**casos.Z, "aba": None, "folga": None}).faltam == ("aba", "folga")
    assert _medir("antiflambagem", casos.fitas((), "x")).faltam == ("plies",)
    assert _medir("antiflambagem", casos.fitas(("direita",), "x", sobreposicao=None)).faltam == ("sobreposicao",)
    so_passo = _medir("carcaca", {**casos.TIRA, "r_alma": None, "largura": None}, DENTRO, 5.5)
    assert so_passo.faltam == ("r_alma", "largura") and so_passo.helices and so_passo.perfil is None
    assert _medir("carcaca", {**casos.TIRA, "passo": None}, DENTRO, 5.5).helices == ()
    assert _medir("barreira_pressao", {"forma": "extrudada", "material": "", "subcamadas": [{"espessura": None, "material": ""}]}).faltam == ("subcamadas",)


def test_as_subcamadas_somam_a_espessura():
    assert _medir("barreira_pressao", casos.CAPA, 200.0, 8.0).faltam == ()
    assert _recusa(_medir, "barreira_pressao", casos.CAPA, 200.0, 8.1).params["soma"] == 8.0


# ---- a tira da carcaça ----

def _tira(**muda) -> medidas.Medida:
    return _medir("carcaca", {**casos.TIRA, **muda}, DENTRO, 5.5)


def _alma(linha: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Os dois pontos do trecho reto da alma na linha molhada: o passo que mais sobe."""
    passos = np.diff(linha, axis=0)
    i = max(range(len(passos)), key=lambda i: passos[i, 1])
    return linha[i], linha[i + 1]


@pytest.mark.parametrize("muda", [{}, {"angulo_alma": 90.0}, {"angulo_alma": 60.0, "folga": 3.5}, {"r_gancho": 0.0, "r_alma": 0.0, "r_fundo": 0.0},
                                  {"entradas": 2}])
def test_a_linha_molhada_da_carcaca(muda):
    m = _tira(**muda)
    linha, bruto = tira.molhado(m.perfil), {**casos.TIRA, **muda}
    p = bruto["passo"] * math.sin(math.atan(math.pi * (DENTRO + 5.5) / (bruto["passo"] * bruto["entradas"])))
    rg = bruto["r_gancho"] + 1.0
    assert np.allclose(linha[0], (0.0, rg), atol=1e-12) and np.allclose(linha[-1], (p, rg), atol=1e-12)          # do gancho de uma tira ao da seguinte
    assert linha[:, 1].min() >= -1e-12 and math.isclose(linha[:, 1].max(), 4.5, rel_tol=1e-12)                    # da face de dentro ao fundo do vão, H − t
    # a folga: da alma, prolongada até à face de dentro, ao gancho seguinte; e o ângulo da alma
    (x0, y0), (x1, y1) = _alma(linha)
    phi = math.atan2(y1 - y0, x1 - x0)
    assert math.isclose(math.degrees(phi), bruto["angulo_alma"], rel_tol=1e-9)
    assert math.isclose(p - (x0 - y0 / math.tan(phi)), bruto["folga"], rel_tol=1e-9)
    assert math.isclose(math.hypot(x1 - x0, y1 - y0), m.perfil.alma, rel_tol=1e-9)
    # sem quina nenhuma onde há um raio: a direção muda, no máximo, o passo de um arco; só o bico do gancho com o fundo dobra para trás
    passos = np.diff(linha, axis=0)
    passos = passos[np.linalg.norm(passos, axis=1) > 1e-9]
    giro = np.degrees(np.arctan2(passos[:, 1], passos[:, 0]))
    dobras = np.abs((np.diff(giro) + 180.0) % 360.0 - 180.0)
    if min(bruto["r_gancho"], bruto["r_alma"], bruto["r_fundo"]) > 0.0:
        assert np.sum(dobras > 6.5) == 1 and dobras.max() > 170.0
    # a mesma, de uma tira só: o fim da linha, um passo atrás, é a primeira volta do gancho dela, e o resto vai até ao fundo
    da_tira = tira.molhado_da_tira(m.perfil)
    do_fundo = np.flatnonzero(np.isclose(linha[:, 1], linha[:, 1].max(), atol=1e-12))
    bico, comeco = int(do_fundo[-1]), int(do_fundo[-2])
    esperada = np.concatenate([linha[bico:-1] - (p, 0.0), linha[:comeco + 1]])
    assert da_tira.shape == esperada.shape and np.allclose(da_tira, esperada, atol=1e-12)


def _dentro(poligono: np.ndarray, pontos: np.ndarray) -> np.ndarray:
    """Por raios: quais dos pontos estão dentro."""
    a, b = poligono, np.roll(poligono, -1, axis=0)
    x, y = pontos[:, None, 0], pontos[:, None, 1]
    cruza = (a[:, 1] > y) != (b[:, 1] > y)
    with np.errstate(divide="ignore", invalid="ignore"):
        onde = a[:, 0] + (y - a[:, 1]) * (b[:, 0] - a[:, 0]) / (b[:, 1] - a[:, 1])
    return np.sum(cruza & (x < onde), axis=1) % 2 == 1


@pytest.mark.parametrize("muda", [{}, {"angulo_alma": 90.0}, {"angulo_alma": 60.0, "folga": 3.5}, {"largura": 60.0}])
def test_a_tira_dobra_a_largura_dada_e_nao_entra_na_vizinha(muda):
    m = _tira(**muda)
    largura = muda.get("largura", 44.0)
    desenvolvida = tira.largura_desenvolvida(m.perfil, m.escondido) + m.escondido.sobra
    assert largura * (1.0 - 2e-3) < desenvolvida <= largura * (1.0 + 1e-12)                     # as cordas dos arcos são mais curtas que eles
    um, outro = tira.lados(m.perfil, m.escondido)
    assert np.allclose(np.linalg.norm(um - outro, axis=1), 1.0, rtol=1e-9)                      # a espessura, em todo o comprimento
    contorno = np.concatenate([um, outro[::-1]])
    # a tira é rígida: da folga menor à maior, a vizinha anda ao longo do duto sem entrar nela
    for folga in (casos.TIRA["folga_min"], m.perfil.folga, casos.TIRA["folga_max"]):
        vizinha = contorno + (m.perfil.p + folga - m.perfil.folga, 0.0)
        encolhida = 0.5 * (um + outro) + 0.5 * (1.0 - 1e-6) * np.stack([um - outro, outro - um])      # as faces, um nada para dentro do metal
        assert not _dentro(vizinha, encolhida.reshape(-1, 2)).any(), folga


def test_a_folga_do_gancho_encostado_na_alma():
    """A menor folga que se aceita é a que encosta: o gancho da tira seguinte, deslocado até ela, toca a reta da alma num ponto só."""
    m = _tira()
    g_c, linha = m.perfil.folga_encostada, tira.molhado(m.perfil)
    (x0, y0), (x1, y1) = _alma(linha)
    gancho = linha[linha[:, 0] >= m.perfil.p - 1e-12] + (g_c - m.perfil.folga, 0.0)
    n = np.array([y1 - y0, x0 - x1]) / math.hypot(x1 - x0, y1 - y0)                              # a normal da alma, para o vão
    distancias = (gancho - (x0, y0)) @ n
    # 3°, a metade do passo de um arco desenhado, é quanto o ponto de contato fica entre dois vértices
    assert 0.0 <= distancias.min() + 1e-12 < 1.8 * (1.0 - math.cos(math.radians(3.0))) + 1e-9
    assert _tira(folga_min=g_c).perfil is not None
    assert _recusa(lambda: _tira(folga_min=g_c * 0.999)).chave == "erro.camada.tira_encosta"


@pytest.mark.parametrize(("chave", "campo", "muda"), [("erro.camada.tira_passo", "passo", {"passo": 5.0}),
                                                     ("erro.camada.tira_largura", "largura", {"largura": 20.0})])
def test_o_minimo_que_a_mensagem_diz_e_o_que_se_aceita(chave, campo, muda):
    erro = _recusa(lambda: _tira(**muda))
    assert erro.chave == chave
    minimo = erro.params["minimo"]
    if campo == "passo":                                    # o seno da hélice muda um nada com o passo: o mínimo é o do passo pedido
        assert _tira(passo=minimo * 1.002).perfil is not None and _recusa(lambda: _tira(passo=minimo * 0.998)).chave == chave
    else:
        assert _tira(largura=minimo * (1.0 + 1e-9)).escondido.braco >= 0.0 and _recusa(lambda: _tira(largura=minimo * 0.999)).chave == chave


def test_a_altura_e_as_dobras_da_carcaca():
    altura = _recusa(lambda: _medir("carcaca", casos.TIRA, DENTRO, 4.0))
    assert altura.chave == "erro.camada.tira_altura" and altura.params["minimo"] == 2.0 * 0.8 + 3.0
    reta = {**casos.TIRA, "r_alma": 2.5, "r_fundo": 2.5, "angulo_alma": 90.0}
    dobras = _recusa(lambda: _medir("carcaca", reta, DENTRO, 5.5))
    assert dobras.chave == "erro.camada.tira_dobras" and math.isclose(dobras.params["minimo"], 1.0 + 3.5 + 2.5, rel_tol=1e-12)
    folgas = _recusa(lambda: _tira(folga=5.0))
    assert folgas.chave == "erro.camada.tira_folgas" and (folgas.params["minimo"], folgas.params["maximo"]) == (2.0, 4.5)


# ---- as camadas juntas ----

def _riser(camadas: list[dict]) -> EntradasRiser:
    return riser_geo.validar(casos.entradas(camadas=camadas))


def _avisos(camadas: list[dict]) -> dict[str, dict]:
    return {a.chave: a.params for a in riser_dnv.calcular(_riser(camadas), BASE).avisos if a.chave.startswith("aviso.camada")}


def test_cada_camada_comeca_onde_a_de_dentro_acaba():
    juntas = conferencia.medir(casos.D, _riser(casos.camadas()).camadas)
    assert juntas.recusas == () and [m.faltam for m in juntas.camadas] == [()] * 10
    dentro = DENTRO
    for m, bruta in zip(juntas.camadas, casos.camadas()):
        assert math.isclose(m.dentro, dentro, rel_tol=1e-12) and m.espessura == bruta["espessura_mm"]
        dentro += 2.0 * bruta["espessura_mm"]


def test_os_dados_nao_mudam_a_conta_da_erosao():
    com = casos.camadas()
    sem = [{"tipo": c["tipo"], "espessura_mm": c["espessura_mm"]} for c in com]
    a, b = (riser_dnv.calcular(_riser(c), BASE) for c in (com, sem))
    assert a.resultado == b.resultado and a.base == b.base and a.perfil == b.perfil
    assert [x.chave for x in a.avisos] == [x.chave for x in b.avisos] and _avisos(com) == {}


def test_os_avisos_do_que_nao_bate():
    mesmas = casos.camadas()
    mesmas[7]["dados"]["sentido"] = "direita"
    assert _avisos(mesmas) == {"aviso.camada.mesmo_sentido": {"dentro": 6, "fora": 8}}
    outra_tira = casos.camadas()
    outra_tira[0]["dados"]["espessura"] = 1.1
    assert _avisos(outra_tira) == {"aviso.camada.tira_base": {"camada": 1, "tira": 1.1, "base": 1.0}}
    fina = casos.camadas()
    fina[4]["espessura_mm"] = 0.9                                                  # menos que as duas fitas de 0.5 mm dela
    assert _avisos(fina)["aviso.camada.espessura_fitas"]["minimo"] == 1.0 and _avisos(fina)["aviso.camada.espessura_fitas"]["maximo"] == 2.0
    recusada = casos.camadas()
    recusada[5]["dados"]["n"] = 70
    aviso = _avisos(recusada)["aviso.camada.recusada"]
    assert aviso["camada"] == 6 and aviso["erro"].chave == "erro.camada.nao_cabem"
    # a recusada fica no lugar dela, só com a espessura, e as de fora não se mexem
    medida = conferencia.medir(casos.D, _riser(recusada).camadas).camadas
    assert medida[5].dados is None and medida[6].dentro == conferencia.medir(casos.D, _riser(casos.camadas()).camadas).camadas[6].dentro


def test_uma_armadura_sem_dados_no_meio_nao_acusa_as_vizinhas():
    camadas = casos.camadas()
    camadas[7]["dados"]["sentido"] = "direita"
    camadas.insert(6, {"tipo": "armadura_tracao", "espessura_mm": 4.0})
    camadas[8]["dados"] = copy.deepcopy(casos.fios(48, "direita"))
    assert "aviso.camada.mesmo_sentido" not in _avisos(camadas)
