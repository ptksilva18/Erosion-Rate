"""A CAUSA DOS DESVIOS DO APÊNDICE E (D-2026-12-21-8, D-2026-12-22-1 e -2, BUGS.md §37 a §39): três tabelas de validação da
edição de hoje (E-3, E-4 e E-5) desviam das equações de hoje. Aqui a edição anterior da norma (revisão 4.2, novembro de
2007) é refeita à mão, sem importar nada da conta do projeto, e responde a três perguntas:
  1. As equações daquela edição estão certas aqui? Sim: dão, nos 4 dígitos impressos, os 72 resultados que ela imprime do
     programa dela (Apêndice B: as janelas das versões 4.1 e 4.2 e a tabela do estudo de parâmetros).
  2. O que mudou da curva de 2007 para a de hoje? Só a F(α): trocada ela, a conta do projeto é a de 2007, a 1e-12.
  3. As tabelas do Apêndice E saem da edição de 2007? O critério: o número impresso está ao ALCANCE das entradas
     impressas, com o arredondamento delas (os cantos da caixa: a conta é monótona em cada entrada dentro dela). Nada é
     ajustado. A resposta é uma por tabela: a E-4 sai com a F(α) de 2007 e o raio nominal, a causa mais provável, mas não a
     única que serve (o caso 10 fica de causa indeterminada); a E-3 sai das duas edições; a E-5 pede a densidade de
     7800 kg/m³ que ela não imprime. As E-1 e E-2 conferem com as duas.
O programa segue a edição de hoje, e nenhuma conta dele muda por causa disto: a edição de 2007 mora só nesta régua.
As equações e as tabelas citadas são as daquela edição, lidas na página renderizada."""
from __future__ import annotations

import itertools
import json
import math
from pathlib import Path

import pytest

from core.dnv.caso import Caso
from core.dnv.executor import calcular

DADOS = json.loads((Path(__file__).resolve().parents[1] / "baselines" / "fixture" / "casos_dnv.json")
                   .read_text(encoding="utf-8"))
CASOS = {c["nome"]: c for c in DADOS["validacao"]}
E4 = {linha[0]: dict(zip(DADOS["tabela_e4"]["colunas"], linha)) for linha in DADOS["tabela_e4"]["linhas"]}

A_2007 = (9.370, 42.295, 110.864, 175.804, 170.137, 98.398, 31.211, 4.170)   # Tabela 7-1: os coeficientes da F(α)
K, N = 2.0e-9, 2.6                                                          # Tabela 7-2: o aço
RHO_T = 7800.0                                                              # Tabela 7-2: a densidade de TODOS os aços
C1, C1_41 = 2.5, 5.0                                                        # secção 8.4, passo 7: hoje e na revisão 4.1
RHO_P = 2650.0                                                              # o quartzo (Tabela 5-1 da edição de hoje)
C_UNIT = 1000.0 * 3600.0 * 24.0 * 365.0                                     # m/s → mm/ano
PASSO = 1e-12


def f_2007(alfa: float) -> float:
    """Eq. 7.2 e 7.3: o polinômio de oito termos."""
    return sum((-1) ** i * a * alfa ** (i + 1) for i, a in enumerate(A_2007))


def f_hoje(alfa: float) -> float:
    """Eq. 3.3 da edição de hoje."""
    s = math.sin(alfa)
    return 0.6 * (s + 7.2 * (s - s * s)) ** 0.6 * (1.0 - math.exp(-20.0 * alfa))


def curva(f, d, r, u, rho_m, mu_m, d_p, *, rho_p=RHO_P, rho_t=RHO_T, c1=C1) -> float:
    """Eq. 8.15 a 8.21: a perda de espessura da curva por massa de areia [mm/ton]."""
    alfa = math.atan(1.0 / math.sqrt(2.0 * r))
    beta = rho_p / rho_m
    grupo = rho_m ** 2 * math.tan(alfa) * u * d / (rho_p * mu_m)
    den = beta * (1.88 * math.log(grupo) - 6.04)
    gama_c = 1.0 / den if den > 0.0 and 1.0 / den <= 0.1 else 0.1
    g = min(1.0, (d_p / d) / gama_c)
    return K * f(alfa) * math.sin(alfa) * u ** N / (rho_t * math.pi * d * d / 4.0) * g * c1 * 1.0e6


def sonda(f_alfa, d, u, rho_m, d_p, rho_t) -> float:
    """Eq. 8.36 a 8.38, a 45° [mm/ton]."""
    c2 = min(1.0, 1.0e6 * d_p / (30.0 * math.sqrt(rho_m)))
    return K * f_alfa * u ** N * math.sin(math.pi / 4.0) / (rho_t * math.pi * d * d / 4.0) * c2 * 1.0e6


def _ao_alcance(conta, entradas, impresso: float, casas: int) -> bool:
    """Se o intervalo do número impresso toca o intervalo da conta, com cada entrada (valor, meia unidade do último
    dígito impresso) livre dentro do arredondamento dela."""
    cantos = [conta(*c) for c in itertools.product(*((v - meia, v + meia) for v, meia in entradas))]
    meio = 0.5 * 10.0 ** -casas
    toca = min(cantos) < impresso + meio and max(cantos) >= impresso - meio
    print(f"  conta {conta(*(v for v, _ in entradas))!r} · alcance [{min(cantos):.6g}, {max(cantos):.6g}] · "
          f"impresso {impresso} → {'ao alcance' if toca else 'FORA'}")
    return toca


# ---- 1. o programa que a edição de 2007 imprime ------------------------------------------------------------------
def _do_programa_de_2007(v_ls, v_gs, d, d_p, c1, c_unit=C_UNIT) -> float:
    """mm em 8760 h com as entradas da janela impressa (Figura B2): curva de 3D num tubo de 0.1 m, 800 e 100 kg/m³, 1.0E-04 e
    1.0E-05 kg/ms, areia de 2800 kg/m³ a 0.03171 g/s. Com outro D, a vazão em massa fica (o aviso da Figura B4)."""
    v_ls, v_gs = v_ls * (0.1 / d) ** 2, v_gs * (0.1 / d) ** 2
    u = v_ls + v_gs
    rho_m, mu_m = (800.0 * v_ls + 100.0 * v_gs) / u, (1.0e-4 * v_ls + 1.0e-5 * v_gs) / u
    return curva(f_2007, d, 3.0, u, rho_m, mu_m, d_p, rho_p=2800.0, c1=c1) * 1.0e-6 * 0.03171e-3 * c_unit


@pytest.mark.parametrize("versao,v_ls,d_p,c1,impresso", [("4.2 (Figura B2)", 15.0, 0.25e-3, C1, "9.405E-03"),
                                                         ("4.1 (secção B.1)", 10.0, 0.28e-3, C1_41, "8.622E-03")])
def test_a_janela_impressa_sai_das_equacoes(versao, v_ls, d_p, c1, impresso):
    conta = _do_programa_de_2007(v_ls, 2.0, 0.1, d_p, c1)
    arredondado = _do_programa_de_2007(v_ls, 2.0, 0.1, d_p, c1, 3.15e10)
    print(f"versão {versao}: conta {conta!r} · impresso {impresso} · com C_unit 3.15E10: {arredondado:.3E}")
    assert f"{conta:.3E}" == impresso
    # o C_unit impresso (3.15·10^10) é o arredondamento: o programa da norma usa o produto exato (D-2026-12-17-2)
    assert f"{arredondado:.3E}" != impresso


ESTUDO_B4 = """
0.1 7.524E-03 2.397E-05 8.283E-07 7.600E-08 1.191E-08 2.619E-09 7.274E-10
0.2 1.505E-02 4.794E-05 1.657E-06 1.520E-07 2.382E-08 5.237E-09 1.455E-09
0.3 2.257E-02 7.190E-05 2.485E-06 2.280E-07 3.573E-08 7.856E-09 2.182E-09
0.4 3.010E-02 9.587E-05 3.313E-06 3.040E-07 4.764E-08 1.047E-08 2.909E-09
0.5 3.762E-02 1.198E-04 4.141E-06 3.800E-07 5.955E-08 1.309E-08 3.637E-09
0.6 4.514E-02 1.438E-04 4.970E-06 4.560E-07 7.146E-08 1.571E-08 4.364E-09
0.7 5.267E-02 1.678E-04 5.798E-06 5.320E-07 8.337E-08 1.833E-08 5.092E-09
0.8 6.019E-02 1.917E-04 6.626E-06 6.080E-07 9.528E-08 2.095E-08 5.819E-09
0.9 6.772E-02 2.157E-04 7.455E-06 6.840E-07 1.072E-07 2.357E-08 6.546E-09
1.0 7.524E-02 2.397E-04 8.283E-06 7.600E-07 1.191E-07 2.619E-08 7.274E-09
"""   # Figura B4: d_p [mm] nas linhas, D de 0.1 a 0.7 m nas colunas; mm em 8760 h


def test_a_tabela_do_estudo_de_parametros():
    """A Figura B4, os 70 números, com o C1 da revisão 4.1 (a janela é daquela versão): sete diâmetros, dez partículas."""
    vistos = 0
    for linha in ESTUDO_B4.split("\n"):
        if not linha:
            continue
        d_p, *impressos = linha.split()
        assert len(impressos) == 7
        for i, impresso in enumerate(impressos, start=1):
            conta = _do_programa_de_2007(15.0, 2.0, i / 10.0, float(d_p) * 1.0e-3, C1_41)
            assert f"{conta:.3E}" == impresso, (d_p, i)
            vistos += 1
    print(f"{vistos} números iguais nos 4 dígitos impressos")
    assert vistos == 70


# ---- 2. o que mudou de uma edição para a outra -------------------------------------------------------------------
def _caso_e4(n: int) -> dict:
    v = E4[n]
    return dict(DADOS["tabela_e4"]["comum"], v_ls=v["v_ls"], v_gs=v["v_gs"], rho_l=v["rho_m"], rho_g=v["rho_m"],
                mu_l=v["mu_m"], mu_g=v["mu_m"])


@pytest.mark.parametrize("nome", ["secao_4_7_exemplo", "E-1", "E-2", "E-3", *(f"E-4_{n}" for n in E4)])
def test_na_curva_so_a_f_alfa_mudou(nome):
    """A conta do PROJETO (a edição de hoje), com a F(α) dela trocada pela de 2007, é a conta de 2007: o K, o n, a
    densidade do aço, o G, o C1 e a mistura são os mesmos."""
    caso = Caso.de_dict(_caso_e4(int(nome[4:])) if nome.startswith("E-4_") else CASOS[nome]["caso"])
    res = calcular(caso)
    i = {chave: x.valor for chave, x in res.intermediarios.items()}
    alfa = math.radians(i["alpha_graus"])
    argumentos = (caso.d, caso.r, i["V_m"], i["rho_m"], i["mu_m"], caso.d_p_um * 1.0e-6)
    de_2007 = curva(f_2007, *argumentos)
    print(f"{nome}: hoje {res.e_lm_mm_ton!r} · 2007 {de_2007!r} · F hoje {f_hoje(alfa)!r} · F 2007 {f_2007(alfa)!r}")
    assert math.isclose(res.e_lm_mm_ton, curva(f_hoje, *argumentos), rel_tol=PASSO)
    assert math.isclose(res.e_lm_mm_ton * f_2007(alfa) / f_hoje(alfa), de_2007, rel_tol=PASSO)


# ---- 3. as tabelas do Apêndice E ---------------------------------------------------------------------------------
def _alcanca_e4(f, n: int, u: float | None = None) -> bool:
    """O caso `n` da Tabela E-4 (D 26.5 mm, R 5D, 250 µm, GF 1); `u`: a velocidade de impacto, no lugar da V_m."""
    v = E4[n]
    entradas = ((26.5e-3, 0.05e-3), (v["v_ls"] + v["v_gs"] if u is None else u, 0.05), (v["rho_m"], 0.5),
                (v["mu_m"], 0.5e-6 if v["mu_m"] < 1.0e-4 else 0.5e-5))
    return _ao_alcance(lambda d, u_p, rho, mu: curva(f, d, 5.0, u_p, rho, mu, 250.0e-6), entradas,
                       v["impresso_mm_ton"], 1)


def test_a_tabela_e4_sai_da_edicao_de_2007():
    """Com o raio nominal, 5 diâmetros, e a F(α) de 2007, onze dos doze impressos estão ao alcance das entradas; com a de
    hoje, só os quatro primeiros. O caso 10 não sai com a V_m de 45.5 m/s em nenhuma das duas; com U = V_gs = 44.0 m/s ele
    sai na de 2007, e só nela (uma explicação possível, e não a única: `test_a_causa_do_caso_10_nao_se_determina`)."""
    pela_de_2007 = [n for n in E4 if _alcanca_e4(f_2007, n)]
    pela_de_hoje = [n for n in E4 if _alcanca_e4(f_hoje, n)]
    print(f"2007: {pela_de_2007} · hoje: {pela_de_hoje}")
    assert pela_de_2007 == [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12]
    assert pela_de_hoje == [1, 2, 3, 4]
    assert _alcanca_e4(f_2007, 10, E4[10]["v_gs"]) and not _alcanca_e4(f_hoje, 10, E4[10]["v_gs"])


MEDIDO_E4 = dict(zip(E4, DADOS["tabela_e4"]["medido_mm_ton"]))
RAZAO_E4 = dict(zip(E4, (1.6, 1.9, 1.0, 1.6, 1.3, 0.5, 0.5, 0.5, 0.5, 0.6, 0.7, 0.7)))   # a coluna calculado / medido


def _os_dois_impressos(f, n: int, r: float = 5.0) -> bool:
    """Se UMA conta ao alcance das entradas dá, ao mesmo tempo, o calculado impresso e a razão impressa dele com o medido
    (o medido também dentro do arredondamento dele: duas casas até 0.42, uma daí em diante). `r`: o raio da curva, em
    diâmetros, o mesmo em toda a tabela."""
    v, medido = E4[n], MEDIDO_E4[n]
    meia_medida = 0.005 if medido < 1.0 else 0.05
    v_m, meia_mu = v["v_ls"] + v["v_gs"], 0.5e-6 if v["mu_m"] < 1.0e-4 else 0.5e-5
    cantos = [curva(f, d, r, u, rho, mu, 250.0e-6) for d, u, rho, mu in itertools.product(
        (26.45e-3, 26.55e-3), (v_m - 0.05, v_m + 0.05), (v["rho_m"] - 0.5, v["rho_m"] + 0.5),
        (v["mu_m"] - meia_mu, v["mu_m"] + meia_mu))]
    menor, maior = max(min(cantos), v["impresso_mm_ton"] - 0.05), min(max(cantos), v["impresso_mm_ton"] + 0.05)
    return (menor < maior and menor / (medido + meia_medida) < RAZAO_E4[n] + 0.05
            and maior / (medido - meia_medida) >= RAZAO_E4[n] - 0.05)


def test_a_razao_com_o_medido_tambem_sai_da_edicao_de_2007():
    """Uma segunda coluna impressa, independente do arredondamento do calculado: com a F(α) de 2007, onze casos dão os dois
    números; com a de hoje, três (o caso 2 dá o calculado, 0.4, mas não a razão, 1.9)."""
    pela_de_2007 = [n for n in E4 if _os_dois_impressos(f_2007, n)]
    pela_de_hoje = [n for n in E4 if _os_dois_impressos(f_hoje, n)]
    print(f"2007: {pela_de_2007} · hoje: {pela_de_hoje}")
    assert pela_de_2007 == [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12]
    assert pela_de_hoje == [1, 3, 4]


def test_a_f_alfa_de_2007_e_a_causa_mais_provavel_e_nao_a_unica():
    """O raio é um só na tabela inteira (R = 5): a troca da F(α) é o MESMO fator nos doze casos, e qualquer outra coisa que
    dê um fator parecido também os explica (D-2026-12-22-2). Com a F(α) de hoje, um raio só, entre 4.42 e 4.515 diâmetros,
    dá os mesmos onze casos; o «5» impresso, sem casa decimal, vale de 4.5 a 5.5, e a ponta de 4.5 a 4.515 cabe nos dois.
    Com a F(α) de 2007 basta o raio nominal, 5. O caso 10 não sai com nenhum dos dois."""
    alfa = math.atan(1.0 / math.sqrt(10.0))
    print(f"o fator da troca, em todos os casos: {f_2007(alfa) / f_hoje(alfa)!r}")
    assert round(f_2007(alfa) / f_hoje(alfa), 4) == 1.0799
    onze = [n for n in E4 if n != 10]
    servem = {nome: [r / 1000.0 for r in range(4400, 5201, 5) if [n for n in E4 if _os_dois_impressos(f, n, r / 1000.0)] == onze]
              for nome, f in (("hoje", f_hoje), ("2007", f_2007))}
    print({nome: (raios[0], raios[-1]) for nome, raios in servem.items()})
    assert (servem["hoje"][0], servem["hoje"][-1]) == (4.42, 4.515) and 4.5 in servem["hoje"]
    assert 5.0 in servem["2007"] and 5.0 not in servem["hoje"]


def test_a_causa_do_caso_10_nao_se_determina():
    """As entradas do caso 10 fecham entre si como as dos outros: a densidade do gás que a mistura de 1.5 + 44.0 m/s pede
    está na faixa dos demais. O 6.0 impresso não é, então, um erro de ENTRADA. Duas causas o explicam: a velocidade
    do gás no lugar da mistura (6.08), ou o 6.6 da conta certa impresso como 6.0; a razão impressa, 0.6, serve às duas."""
    rho_g = {n: (v["rho_m"] * (v["v_ls"] + v["v_gs"]) - 1000.0 * v["v_ls"]) / v["v_gs"] for n, v in E4.items()}
    outros = [r for n, r in rho_g.items() if n not in (1, 10)]   # no caso 1, com V_ls alta, o arredondamento não a fixa
    print({n: round(r, 2) for n, r in rho_g.items()})
    assert min(outros) < rho_g[10] < max(outros)
    v = E4[10]
    certa, do_gas = (curva(f_2007, 26.5e-3, 5.0, u, v["rho_m"], v["mu_m"], 250.0e-6)
                     for u in (v["v_ls"] + v["v_gs"], v["v_gs"]))
    print(f"com 45.5 m/s {certa!r} · com 44.0 m/s {do_gas!r} · impresso {v['impresso_mm_ton']}")
    assert round(certa, 1) == 6.6 and v["impresso_mm_ton"] == 6.0
    assert round(certa / MEDIDO_E4[10], 1) == round(do_gas / MEDIDO_E4[10], 1) == RAZAO_E4[10]


def test_um_diametro_so_serve_aos_doze_casos():
    """A folga do arredondamento não foi usada caso a caso: um mesmo D, dentro dos 26.5 mm impressos, serve a todos (o caso
    10 com a velocidade do gás)."""
    servem = []
    for i in range(101):
        d = 26.45e-3 + 0.1e-3 * i / 100.0
        servem.append(all(
            _ao_alcance(lambda u, rho, mu: curva(f_2007, d, 5.0, u, rho, mu, 250.0e-6),
                        ((v["v_gs"] if n == 10 else v["v_ls"] + v["v_gs"], 0.05), (v["rho_m"], 0.5),
                         (v["mu_m"], 0.5e-6 if v["mu_m"] < 1.0e-4 else 0.5e-5)), v["impresso_mm_ton"], 1)
            for n, v in E4.items()))
    print(f"{sum(servem)} de 101 diâmetros servem, de {26.45 + 0.1 * servem.index(True) / 100.0:.3f} mm")
    assert any(servem)


@pytest.mark.parametrize("f", [f_2007, f_hoje])
def test_as_tabelas_e1_e_e2_conferem_com_as_duas_edicoes(f):
    """Nas curvas de 1.75D e 1.5D as duas F(α) diferem menos de 1 %: as entradas impressas dão o 0.26 e o 0.17 com as duas."""
    for tabela, impresso in (("E-1", 0.26), ("E-2", 0.17)):
        c = CASOS[tabela]["caso"]
        assert CASOS[tabela]["esperado"]["e_lm_mm_ton"]["impresso"] == impresso and c["v_ls"] == 0.0
        conta = curva(f, c["d"], c["r"], c["v_gs"], c["rho_g"], c["mu_g"], c["d_p_um"] * 1.0e-6)
        print(f"{tabela}: {conta!r} · impresso {impresso}")
        assert round(conta, 2) == impresso


@pytest.mark.parametrize("f", [f_2007, f_hoje])
def test_a_tabela_e3_esta_ao_alcance_das_duas_edicoes(f):
    """1.9 mm/ton com V de 40 a 50 m/s e D 55 mm: a 40 m/s, o arredondamento do D sozinho cobre o desvio de +2.75 % em
    qualquer das duas edições. A tabela não escolhe entre elas."""
    c = CASOS["E-3"]["caso"]
    assert (c["d"], c["v_gs"], c["rho_g"], c["mu_g"], c["r"], c["d_p_um"]) == (0.055, 40.0, 1.225, 1.0e-5, 1.5, 250.0)
    assert _ao_alcance(lambda d: curva(f, d, 1.5, 40.0, 1.225, 1.0e-5, 250.0e-6), ((55.0e-3, 0.5e-3),), 1.9, 1)


def test_a_tabela_e5_saiu_com_a_densidade_unica_do_aco_de_2007():
    """A sonda a 45°: a tabela diz ρ_t 8000 kg/m³, e com ele nem F(α) = 1, o maior valor possível, chega ao 0.16 impresso.
    Com 7800, o aço único da edição de 2007 (é o que as Tabelas E-1 e E-3 imprimem para o mesmo SS-316), F = 1 dá o 0.16; e
    F = 1 é o que a secção 8.8 daquela edição manda usar com a sonda entre 30° e 45°."""
    entradas = ((97.8e-3, 0.05e-3), (29.3, 0.05))
    def conta(f_alfa, rho_t):
        return lambda d, u: sonda(f_alfa, d, u, 30.0, 280.0e-6, rho_t)
    assert not _ao_alcance(conta(1.0, 8000.0), entradas, 0.16, 2)
    assert _ao_alcance(conta(1.0, 7800.0), entradas, 0.16, 2)
    assert round(sonda(1.0, 97.8e-3, 29.3, 30.0, 280.0e-6, 7800.0), 2) == 0.16
    assert not _ao_alcance(conta(f_hoje(math.pi / 4.0), 7800.0), entradas, 0.16, 2)
    # e o programa, com o aço de 7800 da biblioteca no lugar do da tabela, também o dá
    caso = Caso.de_dict({**CASOS["E-5_F_1"]["caso"], "material": "aco_carbono"})
    assert round(calcular(caso).e_lm_mm_ton, 2) == 0.16
