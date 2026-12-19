"""A ROTA no domínio (a fase 3 da janela principal): a validação dos nós e da posição dos componentes, a deflexão e o
comprimento refeitos À MÃO, a projeção isométrica refeita com as constantes literais, o desenho, a conta de cada
componente — que é o executor da DNV-RP-O501, ao bit, com o caso da base —, a análise «rota» no registro (a base
de cima na cadeia), a ida e volta no arquivo do projeto e a leitura do CSV."""
from __future__ import annotations

import json
import math
from dataclasses import replace

import pytest

from core import analises as an
from core.dnv import executor
from core.dnv import rota as rota_dnv
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from core.geometria import arranjo, isometrico
from core.geometria import rota as rg
from core.geometria.primitivas import Cota, Junta, Rotulo, Seta, Tubo
from core.geometria.rota_csv import ler_csv, ler_numero
from core.projeto import ErroProjeto, Projeto, carregar, salvar
from idiomas import LINGUAS, TEXTOS


def no(x, y, z, componente="", r=None) -> dict:
    return {"x": x, "y": y, "z": z, "componente": componente, "r": r}


# uma rota com todos os componentes que cabem: sonda no 1.º nó, curva, solda, tê cego e redução no fim
NOS = [no(0.0, 0.0, 0.0, "sonda"), no(10.0, 0.0, 0.0, "curva", 1.5), no(10.0, 4.0, 0.0, "solda_face"),
       no(10.0, 8.0, 0.0, "te_cego"), no(10.0, 8.0, -3.0, "reducao")]
ENTRADAS = {"linha": "producao", "nos": NOS}


# ---- a validação ------------------------------------------------------------------------------------------
def test_rota_valida_e_itens_na_ordem_do_escoamento():
    rota = rg.validar(ENTRADAS)
    assert rota.para_dict() == ENTRADAS
    assert [(i.tipo, i.inicio, i.fim, i.componente) for i in rg.itens(rota)] == [
        ("no", 1, 1, "sonda"), ("trecho", 1, 2, "tubo_reto"), ("no", 2, 2, "curva"), ("trecho", 2, 3, "tubo_reto"),
        ("no", 3, 3, "solda_face"), ("trecho", 3, 4, "tubo_reto"), ("no", 4, 4, "te_cego"),
        ("trecho", 4, 5, "tubo_reto"), ("no", 5, 5, "reducao")]


def _com(i: int, **troca) -> dict:
    nos = [dict(n) for n in NOS]
    nos[i].update(troca)
    return {"linha": "producao", "nos": nos}


@pytest.mark.parametrize("entradas, chave, params", [
    ({"linha": "producao"}, "erro.analise.campo_faltando", {"campo": "nos"}),
    ({**ENTRADAS, "extra": 1}, "erro.caso_chave_desconhecida", {"chaves": "extra"}),
    ({"linha": "gas_lift", "nos": NOS}, "erro.rota.linha", {"chave": "gas_lift"}),
    ({"linha": "anular", "nos": NOS[:1]}, "erro.rota.poucos_nos", {"n": 1}),
    ({"linha": "anular", "nos": [no(0.0, 0.0, 0.0), {"x": 1.0, "y": 0.0, "z": 0.0, "componente": ""}]},
     "erro.rota.no_campos", {"no": 2, "chaves": "r"}),
    (_com(2, y=float("nan")), "erro.rota.numero", None),
    (_com(2, z=True), "erro.rota.numero", {"no": 3, "campo": "z", "valor": True}),
    (_com(2, x="4"), "erro.rota.numero", {"no": 3, "campo": "x", "valor": "4"}),
    (_com(2, componente="flexivel"), "erro.rota.componente", {"no": 3, "chave": "flexivel"}),
    (_com(1, r=None), "erro.rota.r_obrigatorio", {"no": 2}),
    (_com(1, r=0.0), "erro.rota.r_positivo", {"no": 2, "valor": 0.0}),
    (_com(2, r=1.5), "erro.rota.r_sem_curva", {"no": 3}),
    (_com(2, x=10.0, y=0.0), "erro.rota.nos_iguais", {"de": 2, "ate": 3}),
    (_com(0, componente="curva", r=1.5), "erro.rota.componente_na_ponta", {"no": 1}),
    (_com(2, componente="curva", r=1.5), "erro.rota.sem_deflexao", {"no": 3}),
    (_com(1, componente="", r=None), "erro.rota.deflexao_sem_componente", {"no": 2, "delta": 90.0}),
    (_com(2, componente="reducao"), "erro.rota.reducao_no_fim", {"no": 3}),
])
def test_rota_recusada(entradas, chave, params):
    with pytest.raises(ErroEntrada) as erro:
        rg.validar(entradas)
    print(erro.value.chave, erro.value.params)
    assert erro.value.chave == chave
    if params is not None:
        assert erro.value.params == params


def test_quase_reto_e_recusado_com_o_angulo_em_repr():
    """Sem tolerância escondida: um nó alinhado só a menos do arredondamento aparece com o δ dele."""
    entradas = {"linha": "producao", "nos": [no(0.0, 0.0, 0.0), no(0.1, 0.2, 0.0), no(0.30000000000000004, 0.6, 0.0)]}
    with pytest.raises(ErroEntrada) as erro:
        rg.validar(entradas)
    delta = erro.value.params["delta"]
    print(f"δ = {delta!r}°")
    assert erro.value.chave == "erro.rota.deflexao_sem_componente" and 0.0 < delta < 1.0e-10


# ---- a geometria à mão -----------------------------------------------------------------------------------
def test_deflexao_e_comprimento_a_mao():
    assert rg.deflexao_graus((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (2.0, 0.0, 0.0)) == 0.0
    assert rg.deflexao_graus((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 5.0, 0.0)) == 90.0
    assert rg.deflexao_graus((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 0.0)) == 180.0
    assert rg.deflexao_graus((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (2.0, 1.0, 0.0)) == 45.0
    # um caso geral: δ = arccos(v1·v2 / (|v1||v2|)), com v1 = (1, 2, 2), v2 = (2, -1, 2): v1·v2 = 4, |v1| = |v2| = 3
    delta = rg.deflexao_graus((0.0, 0.0, 0.0), (1.0, 2.0, 2.0), (3.0, 1.0, 4.0))
    mao = math.acos(4.0 / 9.0) * 180.0 / math.pi
    print(f"δ = {delta!r} · à mão {mao!r}")
    assert abs(delta - mao) <= 1.0e-12 * mao
    assert rg.comprimento((1.0, 2.0, 3.0), (4.0, 6.0, 15.0)) == 13.0       # (3, 4, 12)
    rota = rg.validar(ENTRADAS)
    assert rg.comprimentos(rota) == [10.0, 4.0, 4.0, 3.0]
    assert rg.deflexoes(rota) == [None, 90.0, 0.0, 90.0, None]


def test_projecao_isometrica_com_as_constantes_literais():
    cos30 = 0.8660254037844386  # √3/2 corretamente arredondado
    assert isometrico.COS_30 == cos30 and isometrico.SIN_30 == 0.5
    for p in [(1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), (12.5, -3.25, 7.0), (-150.0, 2000.0, -1300.0)]:
        x, y, z = p
        mao = ((x - y) * cos30, z + (x + y) * 0.5)
        calc = isometrico.projetar(p)
        print(f"{p} → {calc!r}")
        assert calc == mao
    assert isometrico.projetar((1.0, 1.0, -1.0)) == (0.0, 0.0)  # a direção (1, 1, −1) cai num ponto


def test_desenho_isometrico():
    rota = rg.validar(ENTRADAS)
    des = isometrico.desenhar(rota)
    lista = rg.itens(rota)
    tubos = [p for p in des.pecas if isinstance(p, Tubo)]
    cotas = [p for p in des.pecas if isinstance(p, Cota)]
    juntas = [p for p in des.pecas if isinstance(p, Junta)]
    assert [lista[t.item] for t in tubos] == [i for i in lista if i.tipo == "trecho"]
    assert [(t.a, t.b) for t in tubos] == [(isometrico.projetar(a.ponto), isometrico.projetar(b.ponto))
                                           for a, b in zip(rota.nos, rota.nos[1:])]
    assert [c.valor for c in cotas] == [10.0, 4.0, 4.0, 3.0] and all(c.chave == "des.cota.l" for c in cotas)
    assert [lista[j.item].inicio if j.item is not None else None for j in juntas] == [1, 2, 3, 4, 5]
    # o sentido do escoamento: a seta que sai da entrada e a que chega à saída, à mão (0.25, e 0.70→0.95)
    seta = [p for p in des.pecas if isinstance(p, Seta)]
    a, b = isometrico.projetar(rota.nos[0].ponto), isometrico.projetar(rota.nos[1].ponto)
    c, d = isometrico.projetar(rota.nos[-2].ponto), isometrico.projetar(rota.nos[-1].ponto)
    assert seta == [Seta((a[0] + 0.0 * (b[0] - a[0]), a[1] + 0.0 * (b[1] - a[1])),
                         (a[0] + 0.25 * (b[0] - a[0]), a[1] + 0.25 * (b[1] - a[1]))),
                    Seta((c[0] + 0.70 * (d[0] - c[0]), c[1] + 0.70 * (d[1] - c[1])),
                         (c[0] + 0.95 * (d[0] - c[0]), c[1] + 0.95 * (d[1] - c[1])))]
    # a entrada e a saída marcadas; cada texto e cada cota com o seu nome no arranjo
    rotulos = [p for p in des.pecas if isinstance(p, Rotulo)]
    nos = [(r.chave, dict(r.campos)["n"], r.ident) for r in rotulos if r.ident.startswith("no:")]
    assert nos == [("des.rota.no_entrada", 1, "no:1"), ("des.rota.no", 2, "no:2"), ("des.rota.no", 3, "no:3"),
                   ("des.rota.no", 4, "no:4"), ("des.rota.no_saida", 5, "no:5")]
    assert [r.ident for r in rotulos if r.ident.startswith("eixo:")] == ["eixo:x", "eixo:y", "eixo:z"]
    assert [c.ident for c in cotas] == ["cota:1-2", "cota:2-3", "cota:3-4", "cota:4-5"]
    assert [(i.chave, i.valor) for i in des.legenda] == [("des.leg.rota.comprimento", 21.0)]
    assert des.notas == ["des.nota.rota_iso", "des.nota.rota_deflexao", "des.nota.rota_um_estado"]


# ---- a conta: o executor ao bit --------------------------------------------------------------------------
BASE = Caso(componente="tubo_reto", d=0.15, v_ls=3.0, v_gs=8.0, carga_areia=2.0, massa_total_ton=20.0,
            h_solda=0.003, alfa_sonda=30.0, d2=0.1, alfa_reducao=20.0)


def test_cada_componente_e_o_executor_ao_bit():
    rota = rg.validar(ENTRADAS)
    res = rota_dnv.calcular(rota, BASE)
    assert len(res.itens) == len(rg.itens(rota))
    for calculado in res.itens:
        item = calculado.item
        esperado = replace(BASE, componente=item.componente, r=1.5 if item.componente == "curva" else BASE.r)
        assert calculado.caso == esperado
        direto = executor.calcular(esperado)
        assert calculado.resultado.como_dict() == direto.como_dict()
        assert calculado.resultado.intermediarios == direto.intermediarios
        assert calculado.resultado.avisos == direto.avisos
    print([(i.item.componente, i.resultado.e_ly_mm_ano) for i in res.itens])
    taxas = [i.resultado.e_ly_mm_ano for i in res.itens]
    assert res.pior.resultado.e_ly_mm_ano == max(taxas)
    assert res.avisos == executor.sem_repeticao([a for i in res.itens for a in i.resultado.avisos])


def test_tubo_reto_da_rota_a_mao():
    """O trecho reto com as constantes literais da Eq. 4.21/4.22: U_p = V_m = V_ls + V_gs (modo velocidades)."""
    res = rota_dnv.calcular(rg.validar({"linha": "anular", "nos": [no(0.0, 0.0, 0.0), no(0.0, 0.0, 50.0)]}), BASE)
    (trecho,) = res.itens
    u = 3.0 + 8.0
    e_lm = 8.0e-10 * u ** 2.6 * 0.15 ** -2
    m_p = 2.0 * 1000.0 / (3600.0 * 24.0 * 365.0)          # 2 ton/ano em kg/s
    e_ly = 2.5e-05 * u ** 2.6 * 0.15 ** -2 * m_p
    print(f"E_L,m {trecho.resultado.e_lm_mm_ton!r} (mão {e_lm!r}) · E_L,y {trecho.resultado.e_ly_mm_ano!r} "
          f"(mão {e_ly!r})")
    assert abs(trecho.resultado.e_lm_mm_ton - e_lm) <= 1.0e-12 * e_lm
    assert abs(trecho.resultado.e_ly_mm_ano - e_ly) <= 1.0e-12 * e_ly


def test_sem_areia_perda_zero():
    res = rota_dnv.calcular(rg.validar(ENTRADAS), replace(BASE, carga_areia=0.0))
    assert all(i.resultado.e_ly_mm_ano == 0.0 for i in res.itens)


def test_base_e_componente_recusados():
    rota = rg.validar(ENTRADAS)
    with pytest.raises(ErroEntrada) as erro:
        rota_dnv.calcular(rota, replace(BASE, componente="flexivel"))
    assert (erro.value.chave, erro.value.params) == ("erro.rota.base_componente", {"componente": "flexivel"})
    with pytest.raises(ErroEntrada) as erro:  # a redução no nó 5 com D2 ≥ D: o erro do executor, dentro
        rota_dnv.calcular(rota, replace(BASE, d2=0.2))
    assert erro.value.chave == "erro.rota.item_no" and erro.value.params["no"] == 5
    assert erro.value.params["erro"].chave == "erro.reducao_d2_maior"


# ---- a análise «rota» no registro --------------------------------------------------------------------------
def test_analise_rota_precisa_da_base_calculada():
    base = an.nova(an.TIPO_EROSAO, BASE.para_dict())
    rota = an.nova(an.TIPO_ROTA, ENTRADAS)
    por_id = {base.id: base, rota.id: rota}
    calculos: dict[str, an.Calculo] = {}
    feito = an.calcular(rota, 1, calculos, por_id)
    assert feito.erro.chave == "erro.base.sem_base"
    rota.depende_de = [base.id]
    assert an.acima_para_calcular(rota, calculos, por_id) == [base.id]
    feito = an.calcular(rota, 2, calculos, por_id)
    assert feito.erro.chave == "erro.base.nao_calculada"
    calculos[base.id] = an.calcular(base, 3, calculos, por_id)
    assert an.acima_para_calcular(rota, calculos, por_id) == []
    calculos[rota.id] = an.calcular(rota, 4, calculos, por_id)
    assert calculos[rota.id].erro is None and an.estado(rota, calculos, por_id) == an.CALCULADA
    direto = rota_dnv.calcular(rg.validar(ENTRADAS), BASE)
    assert [i.resultado.como_dict() for i in calculos[rota.id].resultado.itens] == \
        [i.resultado.como_dict() for i in direto.itens]
    # a base muda: a rota fica desatualizada até ser recalculada
    base.entradas = replace(BASE, carga_areia=3.0).para_dict()
    assert an.estado(rota, calculos, por_id) == an.DESATUALIZADA
    outra = an.nova(an.TIPO_CHOKE, {})
    rota.depende_de = [outra.id]
    assert an.calcular(rota, 5, calculos, {**por_id, outra.id: outra}).erro.chave == "erro.base.tipo"
    rota.depende_de = [base.id, outra.id]
    assert an.calcular(rota, 6, calculos, {**por_id, outra.id: outra}).erro.chave == "erro.base.uma_so"


def test_projeto_com_rota_ida_e_volta(tmp_path):
    base = an.nova(an.TIPO_EROSAO, BASE.para_dict())
    rota = an.nova(an.TIPO_ROTA, ENTRADAS, nome="P-01")
    rota.depende_de = [base.id]
    projeto = Projeto(analises=[base, rota])
    caminho = tmp_path / "p.json"
    salvar(projeto, caminho)
    lido = carregar(caminho)
    assert [a.para_dict() for a in lido.analises] == [base.para_dict(), rota.para_dict()]
    assert an.erro_das_entradas(lido.analises[1]) is None
    assert "desenho" not in rota.para_dict()  # sem arranjo, a chave nem vai ao arquivo (o arquivo de antes igual)


# ---- o arranjo do desenho: onde o usuário deixou os textos e as cotas --------------------------------------
def test_arranjo_lido_e_normalizado():
    assert arranjo.validar({}) == {}
    assert arranjo.validar({"rotulos": {}, "cotas": {}}) == {}
    lido = arranjo.validar({"rotulos": {"no:1": [1, -2.5]}, "cotas": {"cota:1-2": 3}})
    assert lido == {"rotulos": {"no:1": [1.0, -2.5]}, "cotas": {"cota:1-2": 3.0}}
    assert type(lido["rotulos"]["no:1"][0]) is float and type(lido["cotas"]["cota:1-2"]) is float
    novo = arranjo.com_rotulo(lido, "eixo:x", (0.125, 0.0))
    assert novo["rotulos"] == {"no:1": [1.0, -2.5], "eixo:x": [0.125, 0.0]}
    assert "eixo:x" not in lido["rotulos"]  # o original não muda
    assert arranjo.com_cota({}, "cota:2-3", -0.75) == {"cotas": {"cota:2-3": -0.75}}


@pytest.mark.parametrize("bruto, campo", [
    ([], "desenho"),
    ({"outra": {}}, "desenho.outra"),
    ({"rotulos": []}, "desenho.rotulos"),
    ({"rotulos": {"no:1": [1.0]}}, "desenho.rotulos.no:1"),
    ({"rotulos": {"no:1": [1.0, float("nan")]}}, "desenho.rotulos.no:1"),
    ({"rotulos": {"no:1": [True, 0.0]}}, "desenho.rotulos.no:1"),
    ({"rotulos": {"": [0.0, 0.0]}}, "desenho.rotulos."),
    ({"cotas": {"cota:1-2": "1"}}, "desenho.cotas.cota:1-2"),
    ({"cotas": {"cota:1-2": float("inf")}}, "desenho.cotas.cota:1-2"),
])
def test_arranjo_recusado(bruto, campo):
    with pytest.raises(ValueError) as erro:
        arranjo.validar(bruto)
    assert erro.value.args == (campo,)


def test_arranjo_no_projeto_fora_das_entradas(tmp_path):
    base = an.nova(an.TIPO_EROSAO, BASE.para_dict())
    rota = an.nova(an.TIPO_ROTA, ENTRADAS)
    rota.depende_de = [base.id]
    rota.desenho = {"rotulos": {"no:2": [0.5, 1.25]}, "cotas": {"cota:1-2": -0.4}}
    caminho = tmp_path / "p.json"
    salvar(Projeto(analises=[base, rota]), caminho)
    lido = carregar(caminho).analises[1]
    assert lido.desenho == rota.desenho and lido.entradas == ENTRADAS and lido.extras == {}
    assert an.duplicar(lido).desenho == rota.desenho
    # o cálculo não depende do arranjo: a mesma conta, e o cálculo de antes continua valendo
    calculos = {base.id: an.calcular(base, 1, {})}
    por_id = {base.id: base, rota.id: rota}
    calculo = an.calcular(rota, 2, calculos, por_id)
    rota.desenho = {"rotulos": {"no:2": [9.0, 9.0]}}
    calculos[rota.id] = calculo
    assert an.estado(rota, calculos, por_id) == an.CALCULADA
    # um arranjo errado no arquivo: a leitura estrita recusa o projeto, com o campo
    bruto = json.loads(caminho.read_text(encoding="utf-8"))
    bruto["analises"][1]["desenho"] = {"rotulos": {"no:1": [0.0]}}
    caminho.write_text(json.dumps(bruto), encoding="utf-8")
    with pytest.raises(ErroProjeto) as erro:
        carregar(caminho)
    assert erro.value.params.get("detalhe") == "desenho"


# ---- o CSV e o número digitado ---------------------------------------------------------------------------
def test_numero_so_com_ponto_decimal():
    assert [ler_numero(t) for t in ("1.5", " -2 ", ".5", "3e-2", "1.2E+3", "10.")] == [1.5, -2.0, 0.5, 0.03,
                                                                                         1200.0, 10.0]
    assert [ler_numero(t) for t in ("1,5", "1_000", "nan", "inf", "", "1.0.0", "0x10", "1 000")] == [None] * 8


def test_csv_lido():
    texto = "\ufeffZ;X;y;Componente;R\n0;0;0;sonda;\n\n0;10;0;curva;1.5\n0;10;4;;\n"
    assert ler_csv(texto) == [no(0.0, 0.0, 0.0, "sonda"), no(10.0, 0.0, 0.0, "curva", 1.5), no(10.0, 4.0, 0.0)]
    assert ler_csv("x,y,z,component,r\n1e3,2.5,-1,,\n") == [no(1000.0, 2.5, -1.0)]


@pytest.mark.parametrize("texto, chave, params", [
    ("", "erro.csv.vazio", {}),
    ("x;y;z;r\n", "erro.csv.cabecalho", {"linha": 1, "esperado": "x, y, z, component, r"}),
    ("x;y;z;component;r\n1;2;3\n", "erro.csv.colunas", {"linha": 2, "n": 3, "esperado": 5}),
    ("x;y;z;component;r\n1,5;2;3;;\n", "erro.csv.numero", {"linha": 2, "coluna": "x", "texto": "1,5"}),
    ("x;y;z;component;r\n1;2;3;curva;abc\n", "erro.csv.numero", {"linha": 2, "coluna": "r", "texto": "abc"}),
    ("x;y;z;component;r\n1;2;3;elbow;\n", "erro.csv.componente", {"linha": 2, "texto": "elbow"}),
])
def test_csv_recusado(texto, chave, params):
    with pytest.raises(ErroEntrada) as erro:
        ler_csv(texto)
    assert (erro.value.chave, erro.value.params) == (chave, params)


def test_nome_traduzido_de_componente_nunca_e_chave():
    """O parâmetro «componente» dos textos se traduz sozinho (idiomas.traduzir); um nome JÁ traduzido passa igual
    só porque nenhum nome traduzido é também uma chave «componente.<nome>»."""
    for lingua in LINGUAS:
        tabela = TEXTOS[lingua]
        nomes = [v for k, v in tabela.items() if k.startswith("componente.")]
        assert nomes and not any("componente." + n in tabela for n in nomes), lingua
