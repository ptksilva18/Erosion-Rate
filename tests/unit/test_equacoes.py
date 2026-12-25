"""AS EQUAÇÕES DO USUÁRIO (core/equacoes/): o texto lido contra a conta do Python, as dimensões, os lugares, o que se recusa e onde está o erro, e o valor
num lugar inventado, com as médias, as somas numa região e as funções da sequência contra as contas feitas à parte."""
from __future__ import annotations

import math
from fractions import Fraction

import numpy as np
import pytest

import idiomas
from core.equacoes import avaliar, catalogo, equacao, sintaxe, tipos, unidades
from core.equacoes.avaliar import Seguidos
from core.equacoes.catalogo import NO_CAMPO, TODOS, Lugar, Variavel
from core.equacoes.equacao import Equacao
from core.equacoes.erros import ErroEquacao
from core.equacoes.unidades import dimensao

FLUIDO, PAREDE, BOCAS, INSTANTES, ITERACOES, TEMPO = Lugar
VELOCIDADE, PRESSAO = dimensao(m=1, s=-1), dimensao(1, -1, -2)
NOS_INSTANTES, CURVAS = frozenset((INSTANTES,)), frozenset((ITERACOES, TEMPO))
CATALOGO = catalogo.montar([
    Variavel("u", VELOCIDADE, NO_CAMPO | NOS_INSTANTES, "campo", vetor=True, muda=NOS_INSTANTES),
    Variavel("p", PRESSAO, NO_CAMPO | NOS_INSTANTES, "campo", muda=NOS_INSTANTES),
    Variavel("x", dimensao(m=1), NO_CAMPO | NOS_INSTANTES, "geometria"),
    Variavel("tau_w", PRESSAO, frozenset((PAREDE,)), "parede", vetor=True),
    Variavel("t", dimensao(s=1), NOS_INSTANTES | {TEMPO}, "processo", muda=NOS_INSTANTES | {TEMPO}, fixa=True),
    Variavel("iter", dimensao(), NO_CAMPO | {ITERACOES}, "processo", muda=frozenset((ITERACOES,)), fixa=True),
    Variavel("dp", PRESSAO, NO_CAMPO | CURVAS, "processo", muda=CURVAS, fixa=True),
    Variavel("rho_m", dimensao(1, -3), TODOS, "caso", fixa=True),
    Variavel("n_mat", dimensao(), TODOS, "caso", fixa=True, exato=Fraction("2.6")),
    Variavel("k", dimensao(m=2, s=-2), NO_CAMPO, "campo", falta="laminar")])


# ---- o texto ----------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("texto", [
    "1+2*3", "2*3+1", "(1+2)*3", "10-4-3", "24/4/2", "2^3^2", "-2^2", "(-2)^2", "2^-1", "-2^-2", "--3", "+-3", "2*-3", "1 - -1", "1.5e-3*2E2", ".5+5.", "7/2*3",
    "3-2+1", "2*3^2*2", "-(1+2)^2/3"])
def test_a_ordem_das_contas_e_a_de_sempre(texto):
    esperado = eval(texto.replace("^", "**"))                      # noqa: S307: os textos são os desta lista
    assert _numero(texto) == pytest.approx(esperado, rel=1.0e-15)
    assert _numero(texto.replace("^", "**").replace("*", " * ").replace(" *  * ", "**")) == pytest.approx(esperado, rel=1.0e-15)


@pytest.mark.parametrize("texto, esperado", [
    ("if(1 < 2, 10, 20)", 10.0), ("if(1 >= 2, 10, 20)", 20.0), ("if(1 == 1 and 2 != 2, 1, 0)", 0.0), ("if(1 == 2 or 2 == 2, 1, 0)", 1.0),
    ("if(not 1 > 2, 1, 0)", 1.0), ("if(not (1 < 2 and 3 < 4), 1, 0)", 0.0), ("if(1 > 2 or 1 < 2 and 3 > 4, 1, 0)", 0.0),       # o and antes do or
    ("min(3, 1, 2)", 1.0), ("max(3, 1, 2)", 3.0), ("mod(7, 3)", 1.0), ("mod(-1, 3)", 2.0), ("sign(-4)", -1.0), ("step(0)", 1.0), ("step(-1e-9)", 0.0),
    ("ln(exp(2))", 2.0), ("log10(1000)", 3.0), ("sqrt(16)", 4.0), ("abs(-3)", 3.0), ("atan2(1, -1)", 3.0 * math.pi / 4.0), ("sin(30 [deg])", 0.5),
    ("cos(0)+tan(0)+asin(0)+acos(1)+atan(0)+sinh(0)+cosh(0)+tanh(0)", 2.0), ("vector(3, 4, 12).mag", 13.0), ("vector(3, 4, 12).y", 4.0),
    ("dot(vector(1, 2, 3), vector(4, 5, 6))", 32.0), ("cross(vector(1, 0, 0), vector(0, 1, 0)).z", 1.0), ("2 × 3 ÷ 4 − 1 · 1", 0.5),
    ("1 [bar] / 1 [Pa]", 1.0e5), ("(2*vector(1, 2, 2)/3).mag", 2.0), ("1 [year] / 1 [day]", 365.0)])
def test_as_funcoes(texto, esperado):
    assert _numero(texto) == pytest.approx(esperado, rel=1.0e-15, abs=1.0e-15)


def _numero(texto: str) -> float:
    arvore = sintaxe.ler(texto)
    assert tipos.da_equacao(arvore, {}).numero
    return float(avaliar.avaliar(arvore, None, FLUIDO, {}))


# ---- as dimensões e os lugares --------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("texto, unidade, pontos, muda", [
    ("p + rho_m*u.mag^2/2", "Pa", {FLUIDO, PAREDE, BOCAS, INSTANTES}, {INSTANTES}), ("sqrt(p/rho_m)", "m/s", {FLUIDO, PAREDE, BOCAS, INSTANTES}, {INSTANTES}),
    ("tau_w.mag", "Pa", {PAREDE}, set()), ("tau_w.mag/dp", "", {PAREDE}, set()), ("dp", "Pa", set(), {ITERACOES, TEMPO}), ("dp*t", "Pa s", set(), {TEMPO}),
    ("p/dp", "", {FLUIDO, PAREDE, BOCAS}, set()), ("average(p, inlet) - average(p, outlet)", "Pa", set(), set()), ("time_average(dp)", "Pa", set(), set()),
    ("time_average(u.mag)", "m/s", {INSTANTES}, set()), ("u.mag - time_average(u.mag)", "m/s", {INSTANTES}, {INSTANTES}),
    ("grad(p).x", "Pa/m", {FLUIDO, PAREDE, BOCAS}, set()), ("div(u)", "1/s", {FLUIDO, PAREDE, BOCAS}, set()),
    ("curl(u).mag", "1/s", {FLUIDO, PAREDE, BOCAS}, set()),
    ("integral(p)", "J", set(), set()), ("integral(p, wall)", "N", set(), set()), ("integral(tau_w.x)", "N", set(), set()), ("rho_m", "kg/m^3", set(), set()),
    ("u.mag^2.6", "m^2.6 s^-2.6", {FLUIDO, PAREDE, BOCAS, INSTANTES}, {INSTANTES}),
    ("u.mag^(1/2)", "m^0.5 s^-0.5", {FLUIDO, PAREDE, BOCAS, INSTANTES}, {INSTANTES}),
    ("u.mag^-n_mat*u.mag^n_mat", "", {FLUIDO, PAREDE, BOCAS, INSTANTES}, {INSTANTES}), ("x/t", "m/s", {INSTANTES}, {INSTANTES}),
    ("iter", "", set(), {ITERACOES}),
    ("if(u.x < 0 [m/s], p, 3 [bar])", "Pa", {FLUIDO, PAREDE, BOCAS, INSTANTES}, {INSTANTES}), ("mod(iter, 2)", "", set(), {ITERACOES})])
def test_a_dimensao_e_onde_tem_valor(texto, unidade, pontos, muda):
    c = equacao.conferir(Equacao("a", texto), CATALOGO)
    assert c.nome_da_unidade == unidade and c.tipo.pontos == pontos and c.tipo.muda == muda


RECUSADAS = [
    ("", "vazia", ""), ("p +", "incompleta", "+"), ("sin(3", "falta_fechar", "("), ("p)", "fecha_a_mais", ")"), ("p, p", "virgula", ","), ("a b", "sobra", "b"),
    ("p § 2", "caractere", "§"), ("1 < 2 < 3", "comparacao_seguida", "<"), ("u.w", "parte", "w"), ("[Pa]", "unidade_solta", "[Pa]"),
    ("2 * * 3", "falta_valor", "*"),
    ("1e999", "numero_grande", "1e999"), ("3 [furlong]", "unidade", "[furlong]"), ("p + u", "vetor_com_escalar", "p + u"), ("p + x", "dimensoes", "p + x"),
    ("u", "resultado_vetor", "u"), ("p > 1 [Pa]", "resultado_logico", "p > 1 [Pa]"), ("p.x", "parte_de_escalar", "p.x"),
    ("(p > 1 [Pa]) + 1", "logico_no_lugar", "p > 1 [Pa]"),
    ("sqrt(u)", "vetor_no_lugar", "u"), ("div(p)", "escalar_no_lugar", "p"), ("if(p, 1, 2)", "falta_condicao", "p"), ("tau_w.mag*t", "lugares", "tau_w.mag*t"),
    ("average(p, inlet)*t", "lugares", "average(p, inlet)*t"), ("u.mag/u", "divide_por_vetor", "u.mag/u"), ("u*u", "dois_vetores", "u*u"),
    ("ln(p)", "com_dimensao", "p"),
    ("p^x", "com_dimensao", "x"), ("p^iter", "expoente", "iter"), ("p^(1/0)", "expoente", "1/0"), ("grad", "funcao_sem_argumentos", "grad"),
    ("wall", "regiao_solta", "wall"), ("P", "nome_parecido", "P"), ("furadeira", "nome_desconhecido", "furadeira"), ("p(3)", "variavel_chamada", "p(3)"),
    ("sinn(3)", "funcao_parecido", "sinn"), ("moer(3)", "funcao_desconhecido", "moer"), ("sin(1, 2)", "argumentos", "sin(1, 2)"),
    ("max(1)", "argumentos_entre", "max(1)"),
    ("grad(tau_w.x).x", "derivada_do_que", "tau_w.x"), ("average(t)", "regiao_do_que", "t"), ("average(p, moon)", "regiao", "moon"),
    ("average(tau_w.x, inlet)", "regiao_sem_valor", "average(tau_w.x, inlet)"), ("time_average(x)", "sequencia_do_que", "x"), ("k", "ausente_laminar", "k"),
    ("(" * 41 + "1" + ")" * 41, "funda", "("), ("1" + "+1" * 100, "funda", "1"), ("1" * 2001, "comprida", "1")]


@pytest.mark.parametrize("texto, chave, pedaco", RECUSADAS, ids=[f"{chave}-{texto[:20]}" for texto, chave, _p in RECUSADAS])
def test_o_que_se_recusa_e_onde(texto, chave, pedaco):
    with pytest.raises(ErroEquacao) as erro:
        equacao.conferir(Equacao("a", texto), CATALOGO)
    assert erro.value.chave == "erro.equacao." + chave
    a, b = erro.value.onde
    assert texto[a:b] == pedaco
    for lingua in idiomas.LINGUAS:
        dito = idiomas.traduzir(erro.value.chave, lingua, **erro.value.params)
        assert "⟦" not in dito and not dito.endswith(f" {erro.value.params}"), dito


def test_o_mais_fundo_que_se_aceita_calcula_se():
    """Um projeto recebido de outra pessoa não para o programa: o leitor recusa antes de a pilha do Python acabar."""
    fundos = ["(" * 40 + "1" + ")" * 40, "1" + "+1" * 99, "sqrt(" * 40 + "1" + ")" * 40, "-" * 40 + "1", "1" + "*1" * 99]
    assert [_numero(t) for t in fundos] == [1.0, 100.0, 1.0, 1.0, 1.0]
    d = _Dados()
    arvore = equacao.conferir(Equacao("a", "grad(" * 40 + "x" + ").x" * 40), CATALOGO).arvore
    conta, d.gradiente, pedidos = d.gradiente, lambda v, lugar: pedidos.append(lugar) or conta(v, lugar), []
    assert avaliar.avaliar(arvore, d, FLUIDO, CATALOGO).tolist() == pytest.approx(d.valores["x"].tolist())
    assert len(pedidos) == 3 * 39 + 1                                                      # cada derivada uma vez em cada lugar, e não 3^39 vezes


def test_a_unidade_em_que_se_mostra():
    c = equacao.conferir(Equacao("a", "p", "bar"), CATALOGO)
    assert (c.unidade.fator, c.nome_da_unidade) == (1.0e5, "bar")
    for unidade, chave in (("m", "outra_unidade"), ("xx", "unidade")):
        with pytest.raises(ErroEquacao) as erro:
            equacao.conferir(Equacao("a", "p", unidade), CATALOGO)
        assert erro.value.chave == "erro.equacao." + chave


@pytest.mark.parametrize("texto, fator, expoentes", [
    ("kg/m^3", 1.0, (1, -3, 0, 0)), ("Pa s", 1.0, (1, -1, -1, 0)), ("mm/ton", 1.0e-6, (-1, 1, 0, 0)), ("mm/year", 1.0e-3 / (365.0 * 86400.0), (0, 1, -1, 0)),
    ("kg/(m^2 s)", 1.0, (1, -2, -1, 0)), ("(m/s)^-2.6", 1.0, (0, Fraction("-2.6"), Fraction("2.6"), 0)), ("1/s", 1.0, (0, 0, -1, 0)),
    ("cP", 1.0e-3, (1, -1, -1, 0)),
    ("ft/min", 0.3048 / 60.0, (0, 1, -1, 0)), ("L/min", 1.0e-3 / 60.0, (0, 3, -1, 0)), ("bbl", 0.158987294928, (0, 3, 0, 0)),
    ("kJ/(kg K)", 1.0e3, (0, 2, -2, -1)), ("m**2.s-1" , 0.0, None), ("m/", 0.0, None), ("(m", 0.0, None), ("3 m", 0.0, None)])
def test_as_unidades(texto, fator, expoentes):
    if expoentes is None:
        with pytest.raises(unidades.ErroUnidade):
            unidades.ler(texto)
        return
    lida = unidades.ler(texto)
    assert lida.fator == pytest.approx(fator, rel=1.0e-15) and lida.dimensao.expoentes == tuple(map(Fraction, expoentes))
    assert unidades.ler(unidades.escrever(lida.dimensao)).dimensao == lida.dimensao            # o nome que o programa lhe dá volta a ser ela


# ---- o valor ---------------------------------------------------------------------------------------------------------------------------------------
class _Dados:
    """Cinco pontos em cada lugar, com valores ao acaso; e o gradiente de φ, que se pede com os três lugares, é inventado: (φ do fluido, 2φ, 3φ)."""

    def __init__(self, semente: int = 1) -> None:
        r = np.random.default_rng(semente)
        self.valores = {nome: r.uniform(-2.0, 5.0, (5, 3) if CATALOGO[nome].vetor else 5) for nome in ("u", "p", "x", "tau_w", "t", "iter", "dp")}
        self.valores |= {"rho_m": 7.0, "n_mat": 2.6}
        self.w = r.uniform(0.5, 1.5, 5)

    def valor(self, nome, _lugar):
        return self.valores[nome]

    def gradiente(self, valores, _lugar):
        assert set(valores) == NO_CAMPO and all(v.shape[0] == 5 for v in valores.values())
        return np.stack([k * valores[FLUIDO] for k in (1.0, 2.0, 3.0)], axis=1)

    def regiao(self, nome):
        quais = np.array([0, 2]) if nome == "inlet" else slice(None)
        return quais, self.w[quais]

    def pontos(self, _lugar):
        return 5

    def pesos(self, _lugar):
        return self.w


def _valor(texto: str, dados: _Dados, lugar: Lugar = FLUIDO, feitas=None) -> np.ndarray:
    return avaliar.avaliar(equacao.conferir(Equacao("a", texto), CATALOGO).arvore, dados, lugar, CATALOGO, feitas)


def test_o_valor_em_cada_ponto():
    d = _Dados()
    u, p, w = d.valores["u"], d.valores["p"], d.w
    for i, linha in enumerate(u.tolist()):
        modulo = math.sqrt(math.fsum(c * c for c in linha))
        assert _valor("p + rho_m*u.mag^2/2", d)[i] == pytest.approx(p[i] + 3.5 * modulo ** 2, rel=1.0e-14)
        assert _valor("u.mag^n_mat", d)[i] == pytest.approx(modulo ** 2.6, rel=1.0e-14)
        assert _valor("if(u.x > 0 [m/s], u, -2*u).z", d)[i] == (linha[2] if linha[0] > 0.0 else -2.0 * linha[2])
        assert _valor("curl(u).y", d)[i] == pytest.approx(3.0 * linha[0] - linha[2], rel=1.0e-13)           # ∂u_x/∂z − ∂u_z/∂x
        assert _valor("div(u)", d)[i] == pytest.approx(linha[0] + 2.0 * linha[1] + 3.0 * linha[2], rel=1.0e-13)
        assert _valor("grad(p*u.x).y", d)[i] == pytest.approx(2.0 * p[i] * linha[0], rel=1.0e-14)
    media = math.fsum(a * b for a, b in zip(w, p)) / math.fsum(w)
    assert float(_valor("average(p)", d)) == pytest.approx(media, rel=1.0e-14)
    assert _valor("p - average(p)", d).tolist() == pytest.approx([v - media for v in p], rel=1.0e-12)
    assert float(_valor("integral(p, inlet)", d)) == pytest.approx(w[0] * p[0] + w[2] * p[2], rel=1.0e-14)
    assert float(_valor("maximum(p, inlet)", d)) == max(p[0], p[2]) and float(_valor("minimum(p)", d)) == min(p)
    assert float(_valor("integral(3 [Pa])", d)) == pytest.approx(3.0 * math.fsum(w), rel=1.0e-14)


def test_o_que_nao_tem_valor_nao_vira_numero():
    d = _Dados()
    d.valores["p"] = np.array([-1.0, 0.0, 1.0, 4.0, math.nan])
    sem = math.nan
    esperados = {"sqrt(p)": [sem, 0.0, 1.0, 2.0, sem], "1/p": [-1.0, sem, 1.0, 0.25, sem], "ln(p/1 [Pa])": [sem, sem, 0.0, math.log(4.0), sem],
                 "if(p > 0.5 [Pa], 1, 0)": [0.0, 0.0, 1.0, 1.0, sem], "if(not p > 0.5 [Pa], 1, 0)": [1.0, 1.0, 0.0, 0.0, sem],
                 "if(p > 9 [Pa] or 1 > 0, 1, 0)": [1.0, 1.0, 1.0, 1.0, sem], "step(p)": [0.0, 1.0, 1.0, 1.0, sem],
                 "max(p, 2 [Pa])": [2.0, 2.0, 2.0, 4.0, sem]}
    for texto, valores in esperados.items():
        assert _valor(texto, d).tolist() == pytest.approx(valores, nan_ok=True), texto
    assert math.isnan(_valor("average(p)", d)) and math.isnan(_valor("maximum(p)", d))


def test_as_funcoes_da_sequencia():
    d = _Dados()
    dp, w = d.valores["dp"], d.w
    media = math.fsum(a * b for a, b in zip(w, dp)) / math.fsum(w)
    desvio = math.sqrt(math.fsum(a * (b - media) ** 2 for a, b in zip(w, dp)) / math.fsum(w))
    assert float(_valor("time_average(dp)", d, TEMPO)) == pytest.approx(media, rel=1.0e-14)
    assert float(_valor("time_std(dp)", d, TEMPO)) == pytest.approx(desvio, rel=1.0e-13)
    assert (float(_valor("time_minimum(dp)", d, TEMPO)), float(_valor("time_maximum(dp)", d, TEMPO))) == (min(dp), max(dp))
    assert _valor("dp/time_average(dp)", d, ITERACOES).tolist() == pytest.approx([v / media for v in dp], rel=1.0e-14)
    d.w = np.array([0.0, 1.0, 1.0, 0.0, 0.0])                                              # uma linha de peso zero não conta, nem nos extremos
    d.valores["dp"] = np.array([99.0, 1.0, 3.0, -99.0, math.nan])
    assert [float(_valor(f"time_{f}(dp)", d, TEMPO)) for f in ("average", "std", "minimum", "maximum")] == [2.0, 1.0, 1.0, 3.0]
    d.w = np.zeros(5)
    assert math.isnan(_valor("time_average(dp)", d, TEMPO))


def test_instante_a_instante_e_o_mesmo_que_todos_juntos():
    """Uma média dentro de outra pede duas passadas pelos instantes."""
    quadros = [_Dados(semente) for semente in range(7)]
    p = np.array([q.valores["p"] for q in quadros])
    arvore = equacao.conferir(Equacao("a", "time_average((p - time_average(p))^2)/time_std(p)^2 + time_maximum(p)/time_minimum(p)"), CATALOGO).arvore
    seguidos = Seguidos(arvore, CATALOGO)
    assert seguidos.passadas == 2
    while seguidos.passadas:
        for q in quadros:
            seguidos.somar(q, INSTANTES)
        seguidos.fechar()
    lido = avaliar.avaliar(arvore, quadros[0], INSTANTES, CATALOGO, seguidos.feitas)
    assert lido.tolist() == pytest.approx((1.0 + p.max(axis=0) / p.min(axis=0)).tolist(), rel=1.0e-12)
    feitas = {f.nome: v for f, v in seguidos.feitas.items() if f.argumentos == (sintaxe.Nome("p", onde=(0, 0)),)}
    assert feitas["time_std"].tolist() == pytest.approx(p.std(axis=0).tolist(), rel=1.0e-13)
    assert feitas["time_average"].tolist() == pytest.approx(p.mean(axis=0).tolist(), rel=1.0e-13)


def test_as_variaveis_que_ela_usa():
    arvore = sintaxe.ler("average(p*u.mag, wall) + if(x > 1 [m], grad(p).x, 0)")
    assert avaliar.variaveis(arvore) == {"p", "u", "x"}


# ---- o que se guarda ---------------------------------------------------------------------------------------------------------------------------------
def test_ida_e_volta_pelo_arquivo():
    equacoes = (Equacao("Pressão total", "p + rho_m*u.mag^2/2", "bar"), Equacao("b", "não se entende, mas fica"))
    lista = equacao.para_lista(equacoes)
    assert lista[1] == {"nome": "b", "expressao": "não se entende, mas fica"} and equacao.de_lista(lista) == equacoes


@pytest.mark.parametrize("bruto", [
    {}, [1], [{"nome": "a"}], [{"nome": "a", "expressao": "1", "cor": "2"}], [{"nome": 1, "expressao": "1"}], [{"nome": "", "expressao": "1"}],
    [{"nome": " a", "expressao": "1"}], [{"nome": "a\n", "expressao": "1"}], [{"nome": "a" * 41, "expressao": "1"}], [{"nome": "a", "expressao": "1" * 2001}],
    [{"nome": "a", "expressao": "1", "unidade": "m" * 65}], [{"nome": "a", "expressao": "1"}, {"nome": "A", "expressao": "2"}],
    [{"nome": str(i), "expressao": "1"} for i in range(51)]])
def test_um_arquivo_com_outra_forma_nao_se_le(bruto):
    with pytest.raises(ValueError, match="equacoes"):
        equacao.de_lista(bruto)


def test_uma_variavel_nao_toma_o_nome_de_outra_coisa():
    for nome in ("p", "sin", "wall"):
        with pytest.raises(ValueError, match=nome):
            catalogo.montar([Variavel("p", PRESSAO, TODOS, "campo"), Variavel(nome, PRESSAO, TODOS, "campo")])
