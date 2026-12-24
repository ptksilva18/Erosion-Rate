"""O RISER flexível no domínio (a fase 4 da janela principal): o raio pelos três pontos e a catenária estática
refeitos À MÃO (a catenária pela forma com cosh, independente da forma pelo arco do módulo), a validação das
entradas, a conta — que é o executor da DNV-RP-O501, ao bit, com o caso da base flexível e, por escolha, o MBR
trocado pelo raio de cada ponto (D-2026-12-19-1) —, os avisos, a análise «riser» no registro e a ida e volta no
arquivo do projeto."""
from __future__ import annotations

import math
from dataclasses import replace

import pytest

from core import analises as an
from core.dnv import executor
from core.dnv import riser as rd
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from core.geometria import catenaria as cat
from core.geometria import curvatura
from core.geometria import desenho_riser as dr
from core.geometria import pontos_csv
from core.geometria import riser as rg
from core.geometria.primitivas import Circulo, Cota, Linha, Marca, Rotulo, Tubo
from core.projeto import Projeto, carregar, salvar
from idiomas import LINGUAS, TEXTOS

BASE = Caso(componente="flexivel", d=0.15, mbr=3.0, v_ls=3.0, v_gs=8.0, carga_areia=2.0, t_fita_mm=1.0)


def p(x, y, z) -> dict:
    return {"x": x, "y": y, "z": z}


PONTOS = [p(0.0, 0.0, 0.0), p(1.0, 0.0, -10.0), p(5.0, 0.0, -20.0), p(20.0, 0.0, -25.0), p(40.0, 0.0, -26.0)]
CAMADAS = [{"tipo": "carcaca", "espessura_mm": 7.0}, {"tipo": "barreira_pressao", "espessura_mm": 8.0},
           {"tipo": "capa_externa", "espessura_mm": 10.0}]


def entradas(**troca) -> dict:
    e = {"fonte": "pontos", "pontos": PONTOS, "h": None, "theta": None, "passo": None, "r_do_perfil": False,
         "camadas": CAMADAS}
    e.update(troca)
    return e


CATENARIA = entradas(fonte="catenaria", h=1000.0, theta=10.0, passo=10.0)


# ---- o raio pelos três pontos, à mão ----------------------------------------------------------------------
def test_raio_de_tres_pontos_a_mao():
    # o triângulo retângulo em (1, 1): o circuncentro é o meio da hipotenusa, R = 1
    assert curvatura.raio_tres_pontos((0.0, 0.0, 0.0), (1.0, 1.0, 0.0), (2.0, 0.0, 0.0)) == pytest.approx(
        1.0, rel=1e-15)
    # pontos sobre um círculo de raio 7 inclinado no espaço, espaçamento desigual: R = 7 em todo ponto interno
    angulos = [0.0, 0.1, 0.35, 0.36, 1.2, 2.9, 3.0]
    c, s = math.cos(0.4), math.sin(0.4)
    pontos = [(3.0 + 7.0 * math.cos(t), -2.0 + 7.0 * math.sin(t) * c, 0.5 + 7.0 * math.sin(t) * s) for t in angulos]
    raios = curvatura.raios(pontos)
    assert raios[0] is None and raios[-1] is None
    for r in raios[1:-1]:
        assert r == pytest.approx(7.0, rel=1e-12)
    # a fórmula do circunraio, abc/(4·área), com a área de Heron, num triângulo qualquer
    a_, b_, c_ = (0.0, 0.0, 0.0), (4.0, 1.0, 2.0), (7.0, -3.0, 1.0)
    la, lb, lc = math.dist(a_, b_), math.dist(b_, c_), math.dist(a_, c_)
    semi = (la + lb + lc) / 2.0
    area = math.sqrt(semi * (semi - la) * (semi - lb) * (semi - lc))
    assert curvatura.raio_tres_pontos(a_, b_, c_) == pytest.approx(la * lb * lc / (4.0 * area), rel=1e-12)


def test_raio_reto_infinito_e_pontos_iguais():
    assert curvatura.raios([(0.0, 0.0, 0.0), (1.0, 2.0, 3.0), (2.0, 4.0, 6.0)]) == [None, math.inf, None]
    assert curvatura.raios([(0.0, 0.0, 0.0), (1.0, 0.0, 0.0)]) == [None, None]
    with pytest.raises(ValueError) as erro:
        curvatura.raios([(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 0.0, 0.0)])
    assert erro.value.args == (2,)


def test_comprimento_acumulado_compensado():
    pontos = [(0.0, 0.0, 0.0), (3.0, 4.0, 0.0), (3.0, 4.0, 12.0)]
    assert curvatura.espacamentos(pontos) == [5.0, 12.0]
    assert curvatura.comprimento_acumulado(pontos) == [0.0, 5.0, 17.0]
    # 10 001 cordas de 0.1: a soma compensada é a soma exata de math.fsum
    muitos = [(0.1 * k, 0.0, 0.0) for k in range(10_002)]
    cordas = curvatura.espacamentos(muitos)
    assert curvatura.comprimento_acumulado(muitos)[-1] == math.fsum(cordas)


# ---- a catenária, à mão pela forma com cosh -----------------------------------------------------------------
@pytest.mark.parametrize("h, theta", [(1000.0, 10.0), (300.0, 7.0), (50.0, 45.0), (1500.0, 60.0)])
def test_catenaria_a_mao(h, theta):
    c = cat.resolver(h, theta)
    t = math.radians(theta)
    a = h * math.sin(t) / (1.0 - math.sin(t))
    assert c.a == pytest.approx(a, rel=1e-12)
    assert c.comprimento == pytest.approx(a / math.tan(t), rel=1e-12)
    # no topo: z(X) = a(cosh(X/a) − 1) = h e a tangente dz/dx = sinh(X/a) = cot θ
    assert c.a * (math.cosh(c.alcance / c.a) - 1.0) == pytest.approx(h, rel=1e-12)
    assert math.sinh(c.alcance / c.a) == pytest.approx(1.0 / math.tan(t), rel=1e-12)
    pontos = cat.perfil(c, 10.0)
    assert pontos[0].s == 0.0 and pontos[0].x == c.alcance                 # o topo
    assert pontos[-1].s == c.comprimento and pontos[-1].x == 0.0 and pontos[-1].z == 0.0
    assert pontos[-1].r == c.a                                              # o menor raio, no TDP, = a
    for q in pontos:
        assert q.z == pytest.approx(c.a * (math.cosh(q.x / c.a) - 1.0), rel=1e-12, abs=1e-12 * h)
        assert q.r == pytest.approx(c.a * math.cosh(q.x / c.a) ** 2, rel=1e-12)
        assert c.comprimento - q.s == pytest.approx(c.a * math.sinh(q.x / c.a), rel=1e-12, abs=1e-12 * h)
    assert min(q.r for q in pontos) == c.a
    # o raio dos três pontos sobre os pontos da catenária tende ao raio exato (o espaçamento fino)
    fino = cat.perfil(c, c.comprimento / 4000.0)
    menger = curvatura.raios([(q.x, 0.0, q.z) for q in fino])
    assert max(abs(m / q.r - 1.0) for m, q in zip(menger, fino) if m is not None) < 1e-5


def test_catenaria_passo_e_pontas():
    c = cat.resolver(50.0, 45.0)
    pontos = cat.perfil(c, 10.0)
    arcos = sorted(c.comprimento - q.s for q in pontos)
    assert arcos[:-1] == [10.0 * k for k in range(len(arcos) - 1)]   # k·passo desde o TDP …
    assert arcos[-1] == c.comprimento                                   # … e o topo exato
    assert len(cat.perfil(c, c.comprimento)) == 2


@pytest.mark.parametrize("h, theta, passo, chave", [
    (0.0, 10.0, 1.0, "erro.catenaria.altura"),
    (-5.0, 10.0, 1.0, "erro.catenaria.altura"),
    (100.0, 0.0, 1.0, "erro.catenaria.angulo"),
    (100.0, 90.0, 1.0, "erro.catenaria.angulo"),
    (100.0, float("nan"), 1.0, "erro.nao_finito"),
    (100.0, 10.0, 0.0, "erro.catenaria.passo"),
    (100.0, 10.0, 1.0e-6, "erro.catenaria.pontos_demais"),
    (100.0, 10.0, 1.0e-300, "erro.catenaria.pontos_demais"),      # antes o laço que acerta n não acabava
    (100.0, 10.0, 5.0e-324, "erro.catenaria.pontos_demais"),      # o quociente passa do maior float
    (1.0e300, 89.9999, 1.0, "erro.nao_finito"),                    # o comprimento suspenso passa dele
])
def test_catenaria_recusada(h, theta, passo, chave):
    with pytest.raises(ErroEntrada) as erro:
        cat.perfil(cat.resolver(h, theta), passo)
    assert erro.value.chave == chave


# ---- as entradas --------------------------------------------------------------------------------------------
def test_entradas_validas_e_perfil_dos_pontos():
    e = rg.validar(entradas())
    assert e.para_dict() == entradas()
    prf = rg.perfil(e)
    pts = [(q["x"], q["y"], q["z"]) for q in PONTOS]
    assert [q.numero for q in prf.pontos] == [1, 2, 3, 4, 5]
    assert [q.r for q in prf.pontos] == curvatura.raios(pts)
    assert [q.s for q in prf.pontos] == curvatura.comprimento_acumulado(pts)
    assert [q.u for q in prf.pontos] == [0.0, 1.0, 5.0, 20.0, 40.0]  # o plano x-z: u = x
    menor = prf.menor_raio
    assert menor.r == min(r for r in curvatura.raios(pts) if r is not None)
    # a catenária: u desde o topo, o TDP no fim
    prf_c = rg.perfil(rg.validar(CATENARIA))
    c = prf_c.catenaria
    assert prf_c.pontos[0].u == 0.0 and prf_c.pontos[-1].u == c.alcance and prf_c.pontos[-1].r == c.a
    assert prf_c.menor_raio is prf_c.pontos[-1]


@pytest.mark.parametrize("bruto, chave", [
    ({k: v for k, v in entradas().items() if k != "camadas"}, "erro.analise.campo_faltando"),
    ({**entradas(), "extra": 1}, "erro.caso_chave_desconhecida"),
    (entradas(fonte="cabo"), "erro.riser.fonte"),
    (entradas(r_do_perfil=1), "erro.riser.numero"),
    (entradas(pontos=PONTOS[:2]), "erro.riser.poucos_pontos"),
    (entradas(pontos={"x": 1}), "erro.riser.pontos_lista"),
    (entradas(pontos=[p(0.0, 0.0, 0.0), {"x": 1.0, "z": 0.0}, p(2.0, 0.0, 0.0)]), "erro.riser.ponto_campos"),
    (entradas(pontos=[p(0.0, 0.0, 0.0), p(1.0, 0.0, float("inf")), p(2.0, 0.0, 0.0)]), "erro.riser.numero"),
    (entradas(pontos=[p(0.0, 0.0, 0.0), p(1.0, 0.0, 0.0), p(1.0, 0.0, 0.0)]), "erro.riser.pontos_iguais"),
    (entradas(h="10"), "erro.riser.numero"),
    ({**CATENARIA, "theta": None}, "erro.riser.catenaria_campo"),
    (entradas(camadas={}), "erro.riser.camadas_lista"),
    (entradas(camadas=[{"tipo": "carcaca"}]), "erro.riser.camada_campos"),
    (entradas(camadas=[{"tipo": "aco", "espessura_mm": 1.0}]), "erro.riser.camada_tipo"),
    (entradas(camadas=[{"tipo": "carcaca", "espessura_mm": 0.0}]), "erro.riser.camada_espessura"),
    (entradas(camadas=[{"tipo": "capa_externa", "espessura_mm": 1.0}, {"tipo": "carcaca", "espessura_mm": 1.0}]),
     "erro.riser.carcaca_dentro"),
])
def test_entradas_recusadas(bruto, chave):
    with pytest.raises(ErroEntrada) as erro:
        rg.validar(bruto)
    assert erro.value.chave == chave


def test_fonte_fora_de_uso_fica_guardada():
    # a catenária em uso com os pontos antigos guardados (e válidos); os pontos em uso com a catenária guardada
    assert rg.validar({**CATENARIA, "pontos": PONTOS}).pontos == tuple((q["x"], q["y"], q["z"]) for q in PONTOS)
    assert rg.validar(entradas(h=1000.0, theta=10.0, passo=10.0)).h == 1000.0
    assert rg.validar({**CATENARIA, "pontos": []}).pontos == ()


# ---- a conta: o executor, ao bit ----------------------------------------------------------------------------
def test_padrao_e_o_mbr_de_projeto():
    res = rd.calcular(rg.validar(CATENARIA), BASE)
    referencia = executor.calcular(BASE)
    assert res.pontos == [] and res.governante is None
    assert res.resultado.e_ly_mm_ano == referencia.e_ly_mm_ano and res.resultado.e_lm_mm_ton == referencia.e_lm_mm_ton
    assert [a.chave for a in res.avisos] == [a.chave for a in referencia.avisos]  # o menor raio (a) > MBR: sem aviso


def test_padrao_avisa_o_raio_menor_que_o_mbr():
    base = replace(BASE, mbr=300.0)
    res = rd.calcular(rg.validar(entradas()), base)
    menor = res.perfil.menor_raio
    aviso = [a for a in res.avisos if a.chave == "aviso.riser.r_abaixo_mbr"]
    assert len(aviso) == 1 and aviso[0].params == {"r": menor.r, "ponto": menor.numero, "s": menor.s, "mbr": 300.0}
    assert res.resultado.e_ly_mm_ano == executor.calcular(base).e_ly_mm_ano


def test_raio_do_perfil_ponto_a_ponto():
    res = rd.calcular(rg.validar(entradas(r_do_perfil=True)), BASE)
    prf = res.perfil
    com_raio = [q for q in prf.pontos if q.r is not None and math.isfinite(q.r)]
    assert [c.ponto for c in res.pontos] == com_raio          # as pontas dos pontos ficam sem conta
    for calc in res.pontos:
        ref = executor.calcular(replace(BASE, mbr=calc.ponto.r))
        assert calc.caso == replace(BASE, mbr=calc.ponto.r)
        assert calc.resultado.e_ly_mm_ano == ref.e_ly_mm_ano and calc.resultado.e_lm_mm_ton == ref.e_lm_mm_ton
    # a perda que governa é a do menor raio
    assert res.governante.ponto is prf.menor_raio
    assert res.resultado is res.governante.resultado
    chaves = [a.chave for a in res.avisos]
    assert "aviso.riser.r_do_perfil" in chaves and "aviso.riser.catenaria_estatica" not in chaves
    assert "aviso.riser.r_acima_mbr" in chaves  # o menor raio do perfil > o MBR de 3 m


def test_raio_do_perfil_na_catenaria_e_o_aviso_dos_50_diametros():
    res = rd.calcular(rg.validar({**CATENARIA, "r_do_perfil": True}), BASE)
    assert len(res.pontos) == len(res.perfil.pontos)          # na catenária todo ponto tem raio
    assert res.governante.ponto.r == res.perfil.catenaria.a
    avisos = {a.chave: a for a in res.avisos}
    assert "aviso.riser.catenaria_estatica" in avisos and "aviso.flexivel_r_maximo" not in avisos
    acima = [q.r / BASE.d for q in res.perfil.pontos if q.r / BASE.d > 50.0]
    assert avisos["aviso.riser.r_acima_50d"].params == {"n": len(acima), "maximo": 50.0, "maior": max(acima)}


def test_caso_que_governa_reproduz_o_resultado_ao_bit():
    """O caso dos gráficos de sensibilidade, vida e F(α) com o riser selecionado: no padrão, o caso da base (o MBR de
    projeto, 3.0 m); com o raio do perfil, o caso da base com mbr = R do ponto que governa. A conta refeita com ele
    devolve o resultado que vale, ao bit."""
    padrao = rd.calcular(rg.validar(CATENARIA), BASE)
    assert padrao.caso_governante is padrao.caso_base and padrao.caso_governante.mbr == 3.0
    local = rd.calcular(rg.validar({**CATENARIA, "r_do_perfil": True}), BASE)
    a = local.perfil.catenaria.a
    assert local.caso_governante == replace(BASE, mbr=a) and local.caso_governante is local.governante.caso
    for res in (padrao, local):
        refeito = executor.calcular(res.caso_governante)
        assert refeito.e_ly_mm_ano == res.resultado.e_ly_mm_ano and refeito.e_lm_mm_ton == res.resultado.e_lm_mm_ton
        assert refeito.e_mm == res.resultado.e_mm


def test_base_que_nao_e_flexivel_e_perfil_reto():
    with pytest.raises(ErroEntrada) as erro:
        rd.calcular(rg.validar(entradas()), replace(BASE, componente="curva"))
    assert erro.value.chave == "erro.riser.base_componente"
    reto = entradas(pontos=[p(0.0, 0.0, 0.0), p(0.0, 0.0, -1.0), p(0.0, 0.0, -2.0)], r_do_perfil=True)
    with pytest.raises(ErroEntrada) as erro:
        rd.calcular(rg.validar(reto), BASE)
    assert erro.value.chave == "erro.riser.sem_raio"


# ---- a análise no registro e no arquivo -------------------------------------------------------------------
def test_analise_riser_com_base_e_ida_e_volta(tmp_path):
    base = an.nova(an.TIPO_EROSAO, BASE.para_dict())
    riser = an.nova(an.TIPO_RISER, entradas(r_do_perfil=True), nome="R-01")
    riser.depende_de = [base.id]
    por_id = {base.id: base, riser.id: riser}
    calculos = {base.id: an.calcular(base, 1, {})}
    calc = an.calcular(riser, 1, calculos, por_id)
    assert calc.erro is None
    assert calc.resultado.resultado.e_ly_mm_ano == rd.calcular(rg.validar(entradas(r_do_perfil=True)),
                                                               BASE).resultado.e_ly_mm_ano
    caminho = tmp_path / "p.json"
    salvar(Projeto(analises=[base, riser]), caminho)
    lido = carregar(caminho)
    assert [a.para_dict() for a in lido.analises] == [base.para_dict(), riser.para_dict()]
    assert an.erro_das_entradas(lido.analises[1]) is None


def test_textos_novos_nas_tres_linguas():
    chaves = [c for c in TEXTOS["en"] if c.startswith(("erro.riser.", "erro.catenaria.", "aviso.riser."))]
    assert len(chaves) >= 20
    for lingua in LINGUAS:
        for chave in chaves:
            assert chave in TEXTOS[lingua]


# ---- o CSV dos pontos --------------------------------------------------------------------------------------------
def test_csv_dos_pontos_em_qualquer_ordem_e_separador():
    linhas = "".join(f"{q['z']!r},{q['y']!r},{q['x']!r}\n" for q in PONTOS)
    assert pontos_csv.ler_csv("\ufeffZ, y ,x\n" + linhas + "\n") == PONTOS   # a marca BOM, maiúscula, espaços
    assert pontos_csv.ler_csv("x;y;z\n1.5;-2;3e2\n") == [p(1.5, -2.0, 300.0)]
    assert pontos_csv.ler_csv("x\ty\tz\n0\t0\t-1\n") == [p(0.0, 0.0, -1.0)]


@pytest.mark.parametrize("texto, chave, params", [
    ("", "erro.csv.vazio", {}),
    ("x;y\n1;2\n", "erro.csv.cabecalho", {"linha": 1, "esperado": "x, y, z"}),
    ("x;y;y\n1;2;3\n", "erro.csv.cabecalho", {"linha": 1, "esperado": "x, y, z"}),
    ("x;y;z\n1;2\n", "erro.csv.colunas", {"linha": 2, "n": 2, "esperado": 3}),
    ("x;y;z\n1;2;3,5\n", "erro.csv.numero", {"linha": 2, "coluna": "z", "texto": "3,5"}),   # vírgula decimal
    ("x,y,z\n1,2,abc\n", "erro.csv.numero", {"linha": 2, "coluna": "z", "texto": "abc"}),
    ("x;y;z\n1;2;inf\n", "erro.csv.numero", {"linha": 2, "coluna": "z", "texto": "inf"}),
])
def test_csv_dos_pontos_recusado(texto, chave, params):
    with pytest.raises(ErroEntrada) as erro:
        pontos_csv.ler_csv(texto)
    assert erro.value.chave == chave and erro.value.params == params


# ---- os desenhos -------------------------------------------------------------------------------------------------
def test_desenho_do_perfil_da_catenaria():
    prf = rg.perfil(rg.validar(CATENARIA))
    c = prf.catenaria
    des = dr.desenhar_perfil(prf)
    tubos = [q for q in des.pecas if isinstance(q, Tubo)]
    assert len(tubos) == len(prf.pontos) - 1
    # cada trecho leva o índice (desde 0) do seu ponto de BAIXO: a cor é a da perda calculada naquele ponto
    assert [(t_.a, t_.b, t_.item) for t_ in tubos] == \
        [((prf.pontos[i - 1].u, prf.pontos[i - 1].z), (prf.pontos[i].u, prf.pontos[i].z), i)
         for i in range(1, len(prf.pontos))]
    cotas = [(q.chave, q.valor, q.ident) for q in des.pecas if isinstance(q, Cota)]
    assert cotas == [("des.cota.h_riser", c.h, "cota:h"), ("des.cota.x_riser", c.alcance, "cota:x")]
    rotulos = [(q.chave, q.ponto, q.ident) for q in des.pecas if isinstance(q, Rotulo)]
    fim = (prf.pontos[-1].u, prf.pontos[-1].z)
    topo = (prf.pontos[0].u, prf.pontos[0].z)
    assert topo[0] == 0.0
    # o menor raio é o do TDP: um texto só ali (dois no mesmo ponto sairiam um em cima do outro), e a marca
    assert rotulos == [("des.riser.topo", topo, dr.IDENT_TOPO), ("des.riser.tdp_r_min", fim, dr.IDENT_FIM)]
    assert [q for q in des.pecas if isinstance(q, Rotulo)][1].campos == (("r", c.a),)
    assert [q.ponto for q in des.pecas if isinstance(q, Marca)] == [fim]
    assert [(i.chave, i.valor) for i in des.legenda] == [
        ("des.leg.riser.comprimento_arco", c.comprimento), ("des.leg.riser.a", c.a),
        ("des.leg.riser.alcance", c.alcance), ("des.leg.riser.r_min", c.a), ("des.leg.riser.s_r_min", c.comprimento)]
    assert des.notas == ["des.nota.riser_desenvolvido", "des.nota.riser_catenaria"]


def test_desenho_do_perfil_dos_pontos_e_da_secao():
    prf = rg.perfil(rg.validar(entradas()))
    des = dr.desenhar_perfil(prf)
    assert [q for q in des.pecas if isinstance(q, (Cota, Linha))] == []   # sem catenária: sem fundo nem cotas
    menor = prf.menor_raio
    assert [(i.chave, i.valor) for i in des.legenda] == [
        ("des.leg.riser.comprimento_poligonal", prf.pontos[-1].s), ("des.leg.riser.r_min", menor.r),
        ("des.leg.riser.s_r_min", menor.s)]
    assert [q.chave for q in des.pecas if isinstance(q, Rotulo)] == ["des.riser.topo", "des.riser.fim",
                                                                     "des.riser.r_min"]
    assert des.notas[-1] == "des.nota.riser_menger"
    # a seção: um círculo por camada no raio de FORA dela, as espessuras somadas (compensado) e convertidas
    camadas = rg.validar(entradas()).camadas
    sec = dr.desenhar_secao(0.15, camadas)
    raios = [q.raio for q in sec.pecas if isinstance(q, Circulo)]
    assert raios == [0.075, 0.075 + 7.0 / 1000.0, 0.075 + 15.0 / 1000.0, 0.075 + 25.0 / 1000.0]
    assert [q.estilo for q in sec.pecas if isinstance(q, Circulo)] == ["carcaca", "carcaca", "parede", "parede"]
    rotulos = [q for q in sec.pecas if isinstance(q, Rotulo)]
    assert [(q.chave, q.ident) for q in rotulos] == \
        [("camada.carcaca", "camada:1"), ("camada.barreira_pressao", "camada:2"), ("camada.capa_externa", "camada:3")]
    # cada nome ligado ao MEIO da sua camada (num raio a 20°) e posto numa coluna fora do círculo, de baixo para cima
    externo = raios[-1]
    cos20, sin20 = math.cos(math.radians(20.0)), math.sin(math.radians(20.0))
    for q, de, ate in zip(rotulos, raios[:-1], raios[1:]):
        meio = (de + ate) / 2.0
        assert q.ponto == (meio * cos20, meio * sin20)
    lugares = [(q.ponto[0] + q.afastamento[0], q.ponto[1] + q.afastamento[1]) for q in rotulos]
    assert [x for x, _ in lugares] == pytest.approx([1.3 * externo] * 3, rel=0.0, abs=1e-15)
    assert [y for _, y in lugares] == pytest.approx([-0.9 * externo, 0.0, 0.9 * externo], rel=0.0, abs=1e-15)
    assert all(x > externo for x, _ in lugares)   # fora do círculo
    um_so = [q for q in dr.desenhar_secao(0.15, camadas[:1]).pecas if isinstance(q, Rotulo)][0]
    assert um_so.ponto[1] + um_so.afastamento[1] == pytest.approx(0.0, abs=1e-16)
    assert [(i.chave, i.valor, i.unidade) for i in sec.legenda] == [
        ("camada.carcaca", 7.0, "mm"), ("camada.barreira_pressao", 8.0, "mm"), ("camada.capa_externa", 10.0, "mm"),
        ("des.leg.riser.d_min", 0.15, "m"), ("des.leg.riser.d_externo", 0.15 + 2.0 * 25.0 / 1000.0, "m")]
    assert [(i.chave, i.valor) for i in dr.desenhar_secao(0.15, ()).legenda] == [("des.leg.riser.d_min", 0.15)]
