"""O QUE O SOLVER RECEBE num fluido que se comprime (core/cfd/numerica_compressivel.py, numerica_compressivel_no_tempo.py, contorno.py e a escrita dos
arquivos): o estado que ele calcula com as propriedades dadas é o do programa, e as duas saídas, a do permanente e a do tempo, fazem o que o docstring diz."""
from __future__ import annotations

import functools
import math
import re
from dataclasses import replace

import numpy as np
import pytest

from core.cfd import campos as dos_campos
from core.cfd import caso_disco, contorno, convergencia, dicionario, escrita_escoamento, escrita_tempo, numerica, numerica_compressivel
from core.cfd import numerica_compressivel_no_tempo as no_tempo
from core.cfd import numerica_no_tempo, ordem_celulas, partida_compressivel, secao_malha
from core.cfd.caso_escoamento import COMPRESSIVEL, INCOMPRESSIVEL, K_OMEGA_SST, LAMINAR, CasoEscoamento
from core.cfd.caso_tempo import CasoTempo
from core.cfd.dominio import ResultadoCFD
from core.cfd.malha_bloco import ENTRADA, PAREDE, PAREDE_ALVO, SAIDA
from core.cfd.monitores import Historico
from tests.malha_casos import GAS, isolado

R_UNIVERSAL = 8314.462618                        # J/(kmol·K)


@functools.lru_cache(maxsize=None)
def conta(v_ls: float = 0.0, tempo: bool = False, componente: str = "tubo_reto", **mudancas) -> ResultadoCFD:
    base = replace(GAS, v_gs=100.0, v_ls=v_ls, rho_g=45.0, rho_l=800.0)
    como = dict(fluido=COMPRESSIVEL, p_bara=50.0, t_c=46.85) | mudancas
    r = isolado(componente, base=base, l_montante_d=2.0, escoamento=CasoEscoamento(**como), tempo=CasoTempo(ligado=tempo))
    assert r.malha is not None, r.sem_malha
    return r


# ---- as propriedades -------------------------------------------------------------------------------------------------------------------------
def _peng_robinson(t: float, p: float, r: float, tc: float, pc: float, omega: float) -> float:
    """Z, a maior raiz da cúbica de Peng e Robinson (1976), como o solver a escreve."""
    kapa = 0.37464 + 1.54226 * omega - 0.26992 * omega ** 2
    alfa = (1.0 + kapa * (1.0 - math.sqrt(t / tc))) ** 2
    a = alfa * 0.45724 * (r * tc) ** 2 / pc * p / (r * t) ** 2
    b = 0.0778 * r * tc / pc * p / (r * t)
    raizes = np.roots([1.0, b - 1.0, a - 2.0 * b - 3.0 * b * b, -a * b + b * b + b ** 3])
    return float(max(x.real for x in raizes if abs(x.imag) < 1.0e-9))


def test_a_equacao_do_solver_da_a_densidade_da_mistura():
    f = conta(1.0).fluido
    m, lido = f.mistura, numerica_compressivel.propriedades(f)
    assert lido["thermoType"]["equationOfState"] == "PengRobinsonGas" and m.b > 1.0e-4
    r, eq = R_UNIVERSAL / lido["mixture"]["specie"]["molWeight"], lido["mixture"]["equationOfState"]
    assert r == pytest.approx(m.r, rel=1.0e-9)
    for p, t in ((50.0e5, 320.0), (30.0e5, 290.0), (80.0e5, 400.0)):
        assert p / (_peng_robinson(t, p, r, eq["Tc"], eq["Pc"], eq["omega"]) * r * t) == pytest.approx(m.rho(p, t), rel=1.0e-7)
    termo, transporte = lido["mixture"]["thermodynamics"], lido["mixture"]["transport"]
    assert float(termo["CpCoeffs<8>"].strip("()").split()[0]) == m.cp and termo["CpCoeffs<8>"].count(" 0") == 7
    assert float(transporte["muCoeffs<8>"].strip("()").split()[0]) == f.mu


def test_so_com_gas_ele_e_ideal():
    f = conta().fluido
    lido = numerica_compressivel.propriedades(f)
    assert lido["thermoType"]["equationOfState"] == "perfectGas" and lido["mixture"]["thermodynamics"] == {"Cp": 2230.0, "Hf": 0}
    assert lido["mixture"]["transport"]["mu"] == f.mu
    assert 50.0e5 * lido["mixture"]["specie"]["molWeight"] / (R_UNIVERSAL * 320.0) == pytest.approx(45.0, rel=1.0e-9)


# ---- a numérica --------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("modelo", [K_OMEGA_SST, LAMINAR])
def test_todo_campo_transportado_tem_o_esquema_dele(modelo):
    equacoes = numerica_compressivel.equacoes(modelo)
    assert equacoes == (("U", "p", "h", "k", "omega") if modelo == K_OMEGA_SST else ("U", "p", "h"))
    parado, andando = numerica_compressivel.esquemas(modelo)["divSchemes"], no_tempo.esquemas(modelo)["divSchemes"]
    transportados = {f"div(phi,{c})" for c in (*equacoes, "K") if c != "p"}
    assert set(parado) == set(andando) == {"default", "div(((rho*nuEff)*dev2(T(grad(U)))))", *transportados}
    assert {parado[c] for c in transportados} == {numerica.CONVECCAO} and {andando[c] for c in transportados} == {"Gauss linearUpwind limited"}
    assert no_tempo.esquemas(modelo)["ddtSchemes"] == {"default": "backward"} and parado["default"] == "none"


def test_a_relaxacao_e_a_pressao_que_se_aceita():
    f = conta().fluido
    s = numerica_compressivel.solucao(CasoEscoamento(relaxacao_u=0.6, relaxacao_pc=0.25, relaxacao_k=0.4, relaxacao_rho=0.02, relaxacao_p=0.9), f)
    assert s["relaxationFactors"] == {"fields": {"p": 0.25, "rho": 0.02}, "equations": {"U": 0.6, "h": 0.4, "k": 0.4, "omega": 0.4}}
    assert (s["SIMPLE"]["pMin"], s["SIMPLE"]["pMax"]) == (pytest.approx(2.5e5), pytest.approx(150.0e5))
    t = no_tempo.solucao(f, 4)
    assert not any(conta[como] for conta in (s["SIMPLE"], t["PIMPLE"]) for como in ("consistent", "transonic"))      # perto da velocidade do som o permanente diverge com elas
    assert (t["PIMPLE"]["pMin"], t["PIMPLE"]["pMax"], t["PIMPLE"]["nOuterCorrectors"]) == (s["SIMPLE"]["pMin"], s["SIMPLE"]["pMax"], 4)
    assert set(t["solvers"]) == {"p", "pFinal", '"(U|h|k|omega)"', '"(U|h|k|omega)Final"', '"rho.*"'}
    # a do tempo não tem relaxação: num passo ela seria um erro
    assert t["relaxationFactors"] == {"equations": {'".*"': 1}}


def test_os_solvers_e_o_que_eles_medem():
    c, incompressivel = numerica_compressivel.controle(CasoEscoamento(), K_OMEGA_SST, 0), numerica.controle(CasoEscoamento(), K_OMEGA_SST, 0)
    assert (c["application"], incompressivel["application"]) == ("rhoSimpleFoam", "simpleFoam")
    assert c["functions"]["residuals"]["fields"] == "(U p h k omega)"
    assert set(c["functions"]) - set(incompressivel["functions"]) == {"outletPressure", "pressureRange"}
    assert c["functions"]["outletPressure"]["name"] == SAIDA and c["functions"]["pressureRange"]["fields"] == "(p)"
    como = (10.0, 1.0e-6, 0.4, 1.0e-3, 221)
    t, sem = no_tempo.controle(LAMINAR, *como), numerica_no_tempo.controle(LAMINAR, *como)
    assert (t["application"], sem["application"]) == ("rhoPimpleFoam", "pimpleFoam") and "outletPressure" in t["functions"]
    assert {k: v for k, v in t.items() if k not in ("application", "functions")} == {k: v for k, v in sem.items() if k not in ("application", "functions")}


# ---- as pontas ------------------------------------------------------------------------------------------------------------------------------------
def _campos(r: ResultadoCFD) -> dict:
    linha = partida_compressivel.em_linha(r.fluido, r.malha, 0.0)
    return contorno.campos(r.fluido, (1.0, 0.0, 0.0), 0.489, 0.0, linha)


def _valor(expressao: str, **nomes) -> np.ndarray:
    """A conta de uma expressão do solver, com os nomes dela."""
    return eval(expressao.strip('"').replace("deltaT()", "dt"), {"max": np.maximum, "sqrt": np.sqrt}, nomes)          # noqa: S307 — é do programa


def test_as_condicoes_do_permanente():
    r = conta(1.0)
    prontos, m = _campos(r), r.fluido.mistura
    assert set(prontos) == {"U", "p", "T", "k", "omega", "nut", "alphat"}
    assert prontos["p"]["dimensions"] == "[1 -1 -2 0 0 0 0]" and prontos["p"]["internalField"] == "uniform 5000000.0"
    entrada = prontos["T"]["boundaryField"][ENTRADA]
    assert (entrada["type"], entrada["setAverage"], float(entrada["average"])) == ("mappedField", True, 320.0)
    for parede in (PAREDE, PAREDE_ALVO):
        assert prontos["T"]["boundaryField"][parede]["type"] == "zeroGradient"
        assert prontos["alphat"]["boundaryField"][parede]["type"] == "compressible::alphatWallFunction"
    saida, linha = prontos["p"]["boundaryField"][SAIDA], partida_compressivel.em_linha(r.fluido, r.malha, 0.0)
    assert saida["type"] == "exprFixedValue" and float(saida["value"].split()[1]) == linha.p[-1] < m.p0
    # um décimo do que falta à entrada em cada volta, sem descer da pressão do som na saída
    assert _valor(saida["valueExpr"], aqui=40.0e5, la=51.0e5) == pytest.approx(39.9e5)
    assert _valor(saida["valueExpr"], aqui=linha.p_do_som, la=60.0e5) == linha.p_do_som
    assert saida["variables"] == '("aqui = weightAverage(p)" "la{patch\'entrada} = weightAverage(p)")'


def test_a_saida_no_tempo_deixa_o_som_sair():
    """A condição mista, refeita com as derivadas: ∂p/∂t + (u + c)·(∂p/∂n − G) = (p0 − p_e)/T_p, na fórmula de três níveis."""
    r = conta(1.0, True)
    f, m, linha = r.fluido, r.fluido.mistura, partida_compressivel.em_linha(r.fluido, r.malha, 0.0)
    queda = -73.0
    b = no_tempo.saida(f, r.malha, linha, 46.0e5, queda)
    assert (b["type"], b["value"], b["gradientExpr"]) == ("exprMixed", "uniform 4600000.0", '"0"')
    nomes = dict(re.findall(r'"([^"{]+?) = ([^"]+)"', b["variables"]))
    dt, u, rho, t = 2.0e-6, 105.0, m.rho(46.0e5, 316.0), 316.0
    som = _valor(nomes["som"], T=t, rho=rho)
    assert som == pytest.approx(m.som(46.0e5, 316.0), rel=1.0e-12)
    anda = _valor(nomes["anda"].replace("(U & normal())", "u"), u=u, som=som, dt=dt)
    antes, bem_antes, la, no_centro = 46.0e5, 46.02e5, 50.5e5, 46.1e5
    valor = _valor(b["valueExpr"], p_0=antes, p_0_0=bem_antes, la=la, dt=dt, anda=anda)
    parte = _valor(b["fractionExpr"], anda=anda)
    p = parte * valor + (1.0 - parte) * no_centro
    ultimo = r.malha.tubos[-1].estacoes
    meia = (ultimo[-1] - ultimo[-2]) / 2.0
    no_tempo_ = (1.5 * p - 2.0 * antes + 0.5 * bem_antes) / dt
    falta = no_tempo_ + (u + som) * (p - no_centro - queda) / meia
    assert falta == pytest.approx((m.p0 - la) / no_tempo.tempo_da_pressao(f, r.malha, linha), rel=1.0e-6)
    assert _valor(nomes["anda"].replace("(U & normal())", "u"), u=-2.0 * som, som=som, dt=dt) == 0.0           # nada entra andando


def test_a_inclinacao_do_atrito_na_saida():
    """A medida num campo: a média da última camada, com a área de cada célula, contra a saída. A da conta em uma dimensão: metade do último passo."""
    r = conta(1.0, True)
    malha, onde = r.malha, ordem_celulas.lugares(r.malha)
    ultimo = malha.n_na_linha - 1
    campo = [np.full((tubo.n_ao_longo, malha.secao.n_celulas), 47.0e5) for tubo in malha.tubos]
    anel = malha.tubos[ultimo].secoes(slice(-1, None))[0][secao_malha.quadrilateros(malha.secao)]          # (células, 4, 3)
    campo[ultimo][-1] = 46.0e5 + np.arange(malha.secao.n_celulas)
    diagonais = np.linalg.norm(np.cross(anel[:, 2] - anel[:, 0], anel[:, 3] - anel[:, 1]), axis=1) / 2.0    # a área de um quadrilátero plano
    media = float(campo[ultimo][-1] @ diagonais / diagonais.sum())
    assert abs(media - campo[ultimo][-1].mean()) > 1.0                                                    # as áreas contam
    assert no_tempo.queda_medida(malha, onde, onde.no_solver(campo), 45.9e5) == pytest.approx(45.9e5 - media, rel=1.0e-8)
    linha = partida_compressivel.em_linha(r.fluido, malha, 0.0)
    assert no_tempo.queda_na_linha(linha) == (linha.p[-1] - linha.p[-2]) / 2.0 < 0.0


def test_o_tempo_da_correcao_e_o_do_som_ou_o_da_passagem():
    r = conta(0.0, True)
    f, linha = r.fluido, partida_compressivel.em_linha(r.fluido, r.malha, 0.0)
    ate = float(r.malha.tubos[0].estacoes[-1])
    som, mach = f.mistura.som(50.0e5, 320.0), float(linha.mach[0])
    theta = ate / (som * (1.0 - mach))                          # num tubo curto o Mach quase não muda
    assert no_tempo.tempo_da_pressao(f, r.malha, linha) == pytest.approx(max(4.0 * theta, 10.0 * f.d / f.u), rel=0.03)
    devagar = replace(f, u=f.u / 100.0)
    assert no_tempo.tempo_da_pressao(devagar, r.malha, replace(linha, mach=linha.mach / 100.0)) == pytest.approx(1000.0 * f.d / f.u, rel=1.0e-12)


# ---- os arquivos ----------------------------------------------------------------------------------------------------------------------------------
def _nomes(pasta) -> set[str]:
    return {p.relative_to(pasta).as_posix() for p in pasta.rglob("*") if p.is_file()}


def test_o_que_se_escreve(tmp_path):
    r = conta(1.0)
    lugares = ordem_celulas.lugares(r.malha)
    for nome in ("constant", "system"):
        (tmp_path / nome).mkdir()
    escrita_escoamento.escrever(tmp_path, r, lugares, 1, 0, None)
    assert _nomes(tmp_path) == {*(f"0/{c}" for c in ("U", "p", "T", "k", "omega", "nut", "alphat")), "constant/thermophysicalProperties",
                                "constant/turbulenceProperties", "system/controlDict", "system/fvSchemes", "system/fvSolution"}
    assert dicionario.ler(tmp_path / "system/controlDict")["application"] == "rhoSimpleFoam"
    # a pressão e a temperatura começam nas da conta em uma dimensão, e o resto como sempre
    em_linha = partida_compressivel.campos(partida_compressivel.em_linha(r.fluido, r.malha, 0.0), r.malha)
    for nome in ("p", "T"):
        assert np.array_equal(dos_campos.ler(tmp_path / "0" / nome).dentro, em_linha[nome])
    assert dos_campos.ler(tmp_path / "0/U").dentro.shape == (3,)


def test_a_conta_no_tempo_parte_do_permanente(tmp_path):
    r = conta(1.0, True)
    caso, pasta, n = tmp_path / "caso", tmp_path / "tempo", r.malha.n_celulas
    for arquivo in escrita_tempo.ARQUIVOS_DA_MALHA:
        (caso / arquivo).parent.mkdir(parents=True, exist_ok=True)
        (caso / arquivo).write_text("a malha", "utf-8")
    valores = np.random.default_rng(3).uniform(45.0e5, 50.0e5, n)
    prontos = _campos(r)
    prontos["p"]["boundaryField"][SAIDA] = {"type": "exprFixedValue", "value": "uniform 4512345.0"}
    for nome, corpo in prontos.items():
        dos_campos.escrever(caso / "350" / nome, contorno.CLASSES[nome][0], corpo, valores if nome == "p" else None)
    onde = ordem_celulas.lugares(r.malha)
    permanente = caso_disco.EscoamentoGravado("", "", "", caso_disco.CONVERGIU, 350, (1.0e-5, 1.0, 100))
    escrita_tempo.preparar(pasta, caso, permanente, r, onde)
    assert {p.name for p in (pasta / "0").iterdir()} == {*prontos, "p_0"}          # a de dois instantes antes é o solver que a tira
    linha = partida_compressivel.em_linha(r.fluido, r.malha, 0.0)
    medida = no_tempo.queda_medida(r.malha, onde, valores, 4512345.0)
    assert f"anda*({medida!r})".encode() in (pasta / "0/p").read_bytes()
    sem_assentar = tmp_path / "sem_assentar"
    escrita_tempo.preparar(sem_assentar, caso, replace(permanente, fim=caso_disco.ESGOTOU), r, onde)
    assert f"anda*({no_tempo.queda_na_linha(linha)!r})".encode() in (sem_assentar / "0/p").read_bytes()
    for nome in ("p", "p_0"):
        lido = dos_campos.ler(pasta / "0" / nome)
        assert np.array_equal(lido.dentro, valores) and lido.paredes[SAIDA] == 4512345.0
        texto = (pasta / "0" / nome).read_bytes()
        assert b"exprMixed" in texto and b"exprFixedValue" not in texto and f"object {nome};".encode() in re.sub(rb"\s+", b" ", texto)
    assert (pasta / "0/T").read_bytes() == (caso / "350/T").read_bytes()
    (pasta / "system").mkdir(exist_ok=True)
    escrita_tempo.escrever(pasta, r, onde, 1, 100)
    assert dicionario.ler(pasta / "system/controlDict")["application"] == "rhoPimpleFoam"
    assert (pasta / "constant/thermophysicalProperties").is_file() and not (pasta / "constant/transportProperties").exists()


def test_o_espaco_no_disco():
    """Num instante o solver grava a mais: a pressão do passo anterior, a temperatura e a densidade com as delas, e a difusão turbulenta do calor. Dos
    que ficam para os grãos, a temperatura e essa difusão."""
    for modelo, a_mais, dos_graos in ((K_OMEGA_SST, 6, 2), (LAMINAR, 5, 1)):
        com, sem = conta(1.0, True, modelo=modelo), conta(1.0, True, modelo=modelo, fluido=INCOMPRESSIVEL)
        assert com.malha.n_celulas == sem.malha.n_celulas and com.fluido.modelo == modelo
        quadros = com.entradas.tempo.intervalos + 1
        por_celula = (escrita_tempo.espaco(com) - escrita_tempo.espaco(sem)) / (8.0 * com.malha.n_celulas)
        assert por_celula == pytest.approx(a_mais * (quadros + escrita_tempo.FOLGA) + dos_graos * quadros, rel=1.0e-12)


def test_a_impressao_digital():
    """O estado da entrada e os calores específicos mudam o escoamento; a relaxação, não. No incompressível nada disto conta."""
    def de(**mudancas) -> str:
        return escrita_escoamento.impressao(conta(1.0, **mudancas))

    esta = de()
    assert de(relaxacao_pc=0.5) == de(relaxacao_rho=0.5) == esta
    outras = [de(p_bara=51.0), de(t_c=50.0), de(cp_gas=2000.0), de(c_liquido=2000.0), de(fluido="incompressivel")]
    assert len({esta, *outras}) == 6
    assert de(fluido="incompressivel", t_c=50.0, cp_gas=2000.0) == outras[-1]


# ---- quando a vazão não passa -------------------------------------------------------------------------------------------------------------------------
def test_a_vazao_que_nao_passa_ve_se_pela_saida():
    """A saída parada na pressão do som e a entrada acima da pedida, subindo, em cem iterações seguidas."""
    n = 150
    zeros, p_do_som = np.zeros(n), 30.0e5
    entrada = 50.0e5 + 1.0e4 * np.arange(1, n + 1)

    def h(entrada_, saida):
        return Historico(np.arange(1, n + 1), {}, np.zeros((n, 3)), entrada_ - saida, zeros, zeros, zeros, zeros, entrada_)

    presa = functools.partial(convergencia.presa_no_som, p0=50.0e5, p_do_som=p_do_som)
    assert presa(h(entrada, np.full(n, p_do_som)))
    assert not presa(h(entrada, np.full(n, 1.001 * p_do_som)))                                  # a saída ainda pode descer
    assert not presa(h(entrada, np.where(np.arange(n) == n - 50, 1.01 * p_do_som, p_do_som)))    # ainda não são cem seguidas
    assert not presa(h(entrada[::-1], np.full(n, p_do_som)))                                     # a entrada desce para a pedida
    assert not presa(h(entrada - 2.0e6, np.full(n, p_do_som)))                                   # e já está abaixo dela
    assert not presa(h(entrada, np.full(n, p_do_som)).ate(99))
    assert not presa(replace(h(entrada, np.full(n, p_do_som)), p_absoluta=None))
