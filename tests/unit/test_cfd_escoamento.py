"""O CASO DO ESCOAMENTO antes de o solver rodar (core/cfd/caso_escoamento.py, fluido.py, contorno.py, numerica.py, decomposicao.py,
escrita_escoamento.py): as entradas, o fluido, as condições de contorno e o que vai aos arquivos, com as contas refeitas à mão."""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pytest

from core.cfd import (caso_cfd, caso_escoamento, contorno, decomposicao, dicionario, escrita_escoamento, numerica, ordem_celulas)
from core.cfd import campos as dos_campos
from core.cfd import fluido as do_fluido
from core.cfd.caso_cfd import CasoCFD
from core.cfd.caso_escoamento import K_OMEGA_SST, LAMINAR, CasoEscoamento
from core.cfd.malha_bloco import ENTRADA, PAREDE, PAREDE_ALVO, SAIDA
from core.dnv.avisos import ErroEntrada
from tests.malha_casos import AGUA, GAS, GROSSA, caso, isolado

TOL = 1.0e-12
COM_ALTURA = replace(GROSSA, h1_um=2000.0)       # abaixo de Re = 4000 o y⁺ não diz a altura da primeira célula


# ---- as entradas --------------------------------------------------------------------------------------------------------------------
def test_as_entradas_vao_e_voltam():
    outra = CasoEscoamento("laminar", 50.0, 12.5, 1.0e-5, 0.2, 0.5, 0.4, 0.6, 3.0, 40, 700, 1)
    for e in (CasoEscoamento(), outra):
        assert caso_escoamento.validar(e.para_dict()) == e and set(e.para_dict()) == set(caso_escoamento.CHAVES)
    assert outra.rugosidade == pytest.approx(5.0e-5, rel=TOL) and outra.variacao == pytest.approx(0.002, rel=TOL)
    assert outra.criterios == (1.0e-5, 0.2, 40)
    # um projeto de antes do escoamento não tem a chave: ganha os valores iniciais
    antigo = {c: v for c, v in CasoCFD().para_dict().items() if c != "escoamento"}
    assert caso_cfd.validar(antigo).escoamento == CasoEscoamento()


@pytest.mark.parametrize("mudanca, chave", [
    ({"modelo": "k_epsilon"}, "erro.analise.opcao"), ({"residuo": 0.0}, "erro.fora_do_dominio"),
    ({"residuo": float("nan")}, "erro.nao_finito"), ({"residuo": True}, "erro.nao_finito"), ({"janela": 9}, "erro.fora_do_dominio"),
    ({"janela": 100.0}, "erro.analise.opcao"), ({"iteracoes": True}, "erro.analise.opcao"), ({"p_bara": 0.0}, "erro.fora_do_dominio"),
    ({"relaxacao_u": 1.01}, "erro.fora_do_dominio"), ({"relaxacao_p": 0.04}, "erro.fora_do_dominio"), ({"saida_tentativas": -1}, "erro.fora_do_dominio"),
    ({"rugosidade_um": -1.0}, "erro.fora_do_dominio"), ({"outra": 1}, "erro.caso_chave_desconhecida")])
def test_as_entradas_que_se_recusam(mudanca, chave):
    with pytest.raises(ErroEntrada) as erro:
        caso_escoamento.validar({**CasoEscoamento().para_dict(), **mudanca})
    assert erro.value.chave == chave


# ---- o fluido -----------------------------------------------------------------------------------------------------------------------
def test_o_fluido_e_o_da_analise_de_erosao():
    """O gás do ensaio: ρ, µ e U dela, e na redução o Reynolds e a velocidade do diâmetro menor."""
    f = caso("curva").fluido
    assert (f.rho, f.mu, f.d, f.u, f.modelo, f.alfa_gas, f.p) == (30.0, 1.5e-5, 0.0978, 29.3, K_OMEGA_SST, 1.0, None)
    assert f.re == pytest.approx(30.0 * 29.3 * 0.0978 / 1.5e-5, rel=TOL) and f.nu == 1.5e-5 / 30.0
    f = caso("reducao").fluido
    assert f.d_minimo == pytest.approx(0.0762, rel=TOL) and f.u_maxima == pytest.approx(29.3 * (0.0978 / 0.0762) ** 2, rel=TOL)
    assert f.re_maximo == pytest.approx(f.re * 0.0978 / 0.0762, rel=TOL)


@pytest.mark.parametrize("re, pedido, modelo, avisos", [
    (2299.0, "automatico", LAMINAR, []), (2301.0, "automatico", K_OMEGA_SST, ["turbulento_re_baixo"]),
    (3999.0, "automatico", K_OMEGA_SST, ["turbulento_re_baixo"]), (4001.0, "automatico", K_OMEGA_SST, []),
    (5000.0, "laminar", LAMINAR, ["laminar_re_alto"]), (1000.0, "k_omega_sst", K_OMEGA_SST, ["turbulento_re_baixo"]),
    (1000.0, "laminar", LAMINAR, [])])
def test_o_modelo_pelo_reynolds(re, pedido, modelo, avisos):
    base = replace(AGUA, v_ls=re * AGUA.mu_l / (AGUA.rho_l * AGUA.d))
    f = isolado("tubo_reto", COM_ALTURA, base, escoamento=CasoEscoamento(modelo=pedido)).fluido
    assert f.re == pytest.approx(re, rel=1e-9) and f.modelo == modelo
    assert [a.chave.removeprefix("aviso.cfd.") for a in f.avisos] == avisos


def test_o_modelo_numa_reducao():
    """A conta inteira tem de caber no modelo: turbulento quando a parte estreita passa de 2300, com aviso pela larga."""
    base = replace(GAS, v_ls=1.0, v_gs=0.0, mu_l=1000.0 * GAS.d / 2000.0)           # Re = 2000 na entrada, 2567 na saída
    f = isolado("reducao", COM_ALTURA, base).fluido
    assert f.modelo == K_OMEGA_SST and f.avisos[0].params["re"] == pytest.approx(2000.0, rel=1e-9)
    f = isolado("reducao", COM_ALTURA, replace(base, mu_l=1000.0 * GAS.d / 3500.0)).fluido                      # 3500 e 4492
    assert [a.chave for a in f.avisos] == ["aviso.cfd.turbulento_re_baixo"] and f.avisos[0].params["re"] == pytest.approx(3500.0, rel=1e-9)


def test_o_mach_da_mistura():
    """1/(ρ_m·c²) = α/P: com α = 0.8, ρ_m = 0.8·50 + 0.2·800 = 200 kg/m³ e P = 80 bar, c = √(80e5/(0.8·200)) = √5e4 m/s."""
    base = replace(GAS, v_ls=6.0, v_gs=24.0, rho_g=50.0, rho_l=800.0)
    f = isolado("curva", base=base, escoamento=CasoEscoamento(p_bara=80.0)).fluido
    assert f.rho == pytest.approx(200.0, rel=TOL) and f.alfa_gas == pytest.approx(0.8, rel=TOL) and f.p == 80.0e5
    assert f.mach == pytest.approx(30.0 / math.sqrt(5.0e4), rel=TOL) and not f.avisos
    # Ma = 0.3 com P = 0.8·200·30²/0.09 = 16 bar: acima dela não avisa, abaixo avisa
    assert not isolado("curva", base=base, escoamento=CasoEscoamento(p_bara=16.001)).fluido.avisos
    aviso, = isolado("curva", base=base, escoamento=CasoEscoamento(p_bara=15.999)).fluido.avisos
    assert aviso.chave == "aviso.cfd.mach" and aviso.params["mach"] > 0.3 == aviso.params["maximo"]
    # numa redução, vale a velocidade da parte estreita
    assert isolado("reducao", base=base, escoamento=CasoEscoamento(p_bara=80.0)).fluido.mach == pytest.approx(
        30.0 * (0.0978 / 0.0762) ** 2 / math.sqrt(5.0e4), rel=TOL)
    # sem a pressão e com gás, um aviso; só com líquido, o Mach não interessa
    assert [a.chave for a in isolado("curva", base=base).fluido.avisos] == ["aviso.cfd.sem_mach"]
    assert isolado("curva", base=AGUA).fluido.avisos == () and do_fluido.mach(5.0, 1000.0, 0.0, 1.0e5) == 0.0


def test_a_pressao_e_a_da_base_ou_a_informada():
    """Só o fluido pelas vazões de óleo, gás e água tem a pressão; nos outros modos o campo dela na análise de erosão não vale."""
    oleo = replace(GAS, modo_fluido="black_oil", p_bara=65.0)
    f = isolado("curva", base=oleo).fluido
    assert f.p == 65.0e5 and f.alfa_gas > 0.0 and f.mach is not None
    assert isolado("curva", base=oleo, escoamento=CasoEscoamento(p_bara=40.0)).fluido.p == 40.0e5
    assert isolado("curva", base=replace(GAS, p_bara=65.0)).fluido.p is None


# ---- as condições de contorno --------------------------------------------------------------------------------------------------------
def test_a_turbulencia_de_partida():
    """u_τ = U·√(λ/8), com o λ de Blasius: k = u_τ²/0.3 e ω = u_τ/(0.3·0.41·0.1·D)."""
    base = replace(AGUA, v_ls=0.08)                                                    # Re = 8000
    f = isolado("tubo_reto", COM_ALTURA, base).fluido
    u_tau = 0.08 * math.sqrt(0.3164 / 8.0e3 ** 0.25 / 8.0)
    p = contorno.partida(f)
    assert p.k == pytest.approx(u_tau ** 2 / 0.3, rel=TOL) and p.omega == pytest.approx(u_tau / (0.3 * 0.41 * 0.1 * 0.1), rel=TOL)
    # abaixo de Re = 4000 o λ é o de 4000: a partida só precisa de um valor
    lento = isolado("tubo_reto", COM_ALTURA, replace(AGUA, v_ls=0.03), escoamento=CasoEscoamento(modelo=K_OMEGA_SST)).fluido
    assert contorno.partida(lento).k == pytest.approx(0.03 ** 2 * 0.3164 / 4000.0 ** 0.25 / 8.0 / 0.3, rel=TOL)


def test_os_campos_de_cada_modelo():
    f, tangente = caso("curva").fluido, (0.0, 0.6, 0.8)
    prontos = contorno.campos(f, tangente, 0.489, 0.0)
    assert set(prontos) == {"U", "p", "k", "omega", "nut"}
    entrada = prontos["U"]["boundaryField"][ENTRADA]
    # a entrada copia o plano a 0.489 m, na direção do tubo, e acerta a velocidade média; a turbulência, sem acerto
    assert (entrada["type"], entrada["setAverage"]) == ("mappedField", True)
    assert np.fromstring(entrada["offset"].strip("()"), sep=" ") == pytest.approx([0.0, 0.489 * 0.6, 0.489 * 0.8], rel=TOL)
    assert np.fromstring(entrada["average"].strip("()"), sep=" ") == pytest.approx([0.0, 29.3 * 0.6, 29.3 * 0.8], rel=TOL)
    for nome in ("k", "omega"):
        assert prontos[nome]["boundaryField"][ENTRADA]["type"] == "mappedField"
        assert prontos[nome]["boundaryField"][ENTRADA]["setAverage"] is False
        assert prontos[nome]["boundaryField"][SAIDA]["type"] == "inletOutlet"
    assert prontos["p"]["boundaryField"][SAIDA] == {"type": "fixedValue", "value": "uniform 0"}
    for parede in (PAREDE, PAREDE_ALVO):
        assert [prontos[n]["boundaryField"][parede]["type"] for n in ("U", "p", "k", "omega", "nut")] == [
            "noSlip", "zeroGradient", "kqRWallFunction", "omegaWallFunction", "nutkWallFunction"]
    rugosa = contorno.campos(f, tangente, 0.489, 5.0e-5)["nut"]["boundaryField"][PAREDE_ALVO]
    altura, constante = (float(rugosa[nome].removeprefix("uniform ")) for nome in ("Ks", "Cs"))
    assert rugosa["type"] == "nutkRoughWallFunction" and altura >= 90.0 * 1.0e4 * 5.0e-5, "a lei rugosa do solver é a de Colebrook só com Ks⁺ ≥ 90"
    # 1/√λ = −2·log10(ks/(3.7·D) + 2.51/(Re·√λ)), com Re·√(λ/8) = D⁺: o que a rugosidade tira de U⁺ = √(8/λ) é (2·√8/ln 10)·ln(1 + Cs·Ks⁺)
    for d_mais, ks_mais in ((2.0e4, 10.0), (2.0e4, 60.0), (1.0e5, 400.0)):
        perda = -2.0 * math.log10(2.51 / (math.sqrt(8.0) * d_mais)) + 2.0 * math.log10(ks_mais / (3.7 * d_mais) + 2.51 / (math.sqrt(8.0) * d_mais))
        assert perda == pytest.approx(2.0 * math.log10(1.0 + constante * altura / 5.0e-5 * ks_mais), rel=1e-12)
    assert set(contorno.campos(replace(f, modelo=LAMINAR), tangente, 0.489, 5.0e-5)) == {"U", "p"}
    assert {c for corpo in prontos.values() for c in corpo["boundaryField"]} == {ENTRADA, SAIDA, PAREDE, PAREDE_ALVO}


# ---- a numérica --------------------------------------------------------------------------------------------------------------------
def test_so_o_gradiente_da_conveccao_e_limitado():
    """Com o da pressão limitado, a força dela sai menor onde o limitador age, e o resultado depende da relaxação (BUGS.md §42)."""
    for modelo, campos in ((K_OMEGA_SST, ("U", "k", "omega")), (LAMINAR, ("U",))):
        e = numerica.esquemas(modelo)
        assert e["gradSchemes"] == {"default": "Gauss linear", "limited": "cellLimited Gauss linear 1"}
        assert {c: v for c, v in e["divSchemes"].items() if c.startswith("div(phi")} == {
            f"div(phi,{c})": "bounded Gauss linearUpwind limited" for c in campos}
        assert e["divSchemes"]["default"] == "none"                 # um termo esquecido para o solver em vez de passar em silêncio


def test_a_relaxacao_e_os_alvos_dos_solvers_lineares():
    s = numerica.solucao(CasoEscoamento(residuo=1.0e-8, relaxacao_u=0.6, relaxacao_p=0.5, relaxacao_k=0.4), K_OMEGA_SST)
    assert s["relaxationFactors"] == {"fields": {"p": 0.5}, "equations": {"U": 0.6, "k": 0.4, "omega": 0.4}} and s["SIMPLE"]["consistent"] is True
    assert s["solvers"]["p"]["tolerance"] == pytest.approx(1.0e-11) and set(s["solvers"]) == {"Phi", "p", '"(U|k|omega)"'}
    assert numerica.solucao(CasoEscoamento(), LAMINAR)["relaxationFactors"]["equations"] == {"U": CasoEscoamento().relaxacao_u}


def test_o_escoamento_de_partida_se_resolve_como_a_pressao():
    """Sem o multigrade por baixo, a equação dele não convergia num corte comprido, e a conta partia de um escoamento errado (BUGS.md §43)."""
    solvers = numerica.solucao(CasoEscoamento(), K_OMEGA_SST)["solvers"]
    for nome in ("Phi", "p"):
        assert solvers[nome]["solver"] == "PCG" and solvers[nome]["preconditioner"]["preconditioner"] == "GAMG"
    assert solvers["Phi"]["relTol"] == 0.01 and solvers["p"]["relTol"] == 0.05


@pytest.mark.parametrize("iteracoes, desde, ultima", [(3000, 0, 3000), (120, 0, 150), (120, 137, 287), (50, 50, 100)])
def test_a_ultima_iteracao_e_uma_que_se_grava(iteracoes, desde, ultima):
    """O solver grava de 50 em 50 contadas de onde a corrida parte."""
    c = numerica.controle(CasoEscoamento(iteracoes=iteracoes), K_OMEGA_SST, desde)
    assert c["endTime"] == ultima and (ultima - desde) % c["writeInterval"] == 0 and c["startFrom"] == "latestTime"
    assert c["functions"]["residuals"]["fields"] == "(U p k omega)"


def test_os_arquivos_que_mandam_o_solver_acabar():
    """O da conta que convergiu só acaba: a iteração já está gravada. O do usuário grava a iteração em que o solver está."""
    f = numerica.controle(CasoEscoamento(), LAMINAR, 0)["functions"]
    assert {(f[nome]["file"], f[nome]["action"]) for nome in ("stopWhenConverged", "stopNow")} == {
        ('"<case>/CONVERGED"', "noWriteNow"), ('"<case>/STOP"', "writeNow")}


# ---- os arquivos --------------------------------------------------------------------------------------------------------------------
def _pasta(tmp_path):
    for nome in ("constant", "system"):
        (tmp_path / nome).mkdir()
    return tmp_path


def test_o_que_se_escreve(tmp_path):
    r, pasta = caso("curva"), _pasta(tmp_path)
    lugares = ordem_celulas.lugares(r.malha)
    escrita_escoamento.escrever(pasta, r, lugares, 1, 0, None)
    assert {p.relative_to(pasta).as_posix() for p in pasta.rglob("*") if p.is_file()} == {
        "0/U", "0/p", "0/k", "0/omega", "0/nut", "constant/transportProperties", "constant/turbulenceProperties", "system/controlDict",
        "system/fvSchemes", "system/fvSolution"}
    assert dicionario.ler(pasta / "constant/turbulenceProperties")["RAS"]["RASModel"] == "kOmegaSST"
    u = dos_campos.ler(pasta / "0/U")
    assert u.dentro.tolist() == [0.0, 0.0, 0.0] and u.paredes[ENTRADA] == pytest.approx([29.3, 0.0, 0.0], abs=1e-12)


def test_uma_continuacao_nao_mexe_nos_campos_e_uma_semente_os_troca(tmp_path):
    r, pasta = caso("tubo_reto"), _pasta(tmp_path)
    lugares, n = ordem_celulas.lugares(r.malha), r.malha.n_celulas
    escrita_escoamento.escrever(pasta, r, lugares, 1, 150, None)
    assert not (pasta / "0").exists()
    semente = {"U": np.random.default_rng(1).random((n, 3)), **{c: np.random.default_rng(2).random(n) for c in ("p", "k", "omega", "nut")}}
    escrita_escoamento.escrever(pasta, r, lugares, 1, 0, semente)
    for nome, valores in semente.items():
        lido = dos_campos.ler(pasta / "0" / nome)
        assert np.array_equal(lido.dentro, valores) and set(lido.paredes) == {ENTRADA, SAIDA, PAREDE, PAREDE_ALVO}


def test_a_impressao_digital_do_escoamento():
    """Muda com o que muda o resultado; o critério e a relaxação só dizem até onde e por onde a conta vai."""
    def de(caso_escoamento_: CasoEscoamento = CasoEscoamento(), **cfd) -> str:
        return escrita_escoamento.impressao(isolado("tubo_reto", escoamento=caso_escoamento_, **cfd))
    esta = de()
    for igual in (dict(residuo=1e-6), dict(variacao_pct=1.0), dict(janela=50), dict(iteracoes=100), dict(relaxacao_u=0.5),
                  dict(relaxacao_p=0.5), dict(relaxacao_k=0.5), dict(saida_passo_d=1.0), dict(saida_tentativas=0), dict(p_bara=80.0), dict(modelo=K_OMEGA_SST)):
        assert de(CasoEscoamento(**igual)) == esta, igual
    outras = [de(CasoEscoamento(rugosidade_um=1.0)), de(CasoEscoamento(modelo=LAMINAR)), de(l_reciclo_d=4.0), de(l_jusante_d=12.0),
              escrita_escoamento.impressao(isolado("tubo_reto", base=replace(GAS, mu_g=1.6e-5))),
              escrita_escoamento.impressao(isolado("tubo_reto", base=replace(GAS, rho_g=31.0)))]
    assert len({esta, *outras}) == 7


# ---- a divisão entre os processos ---------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nome", ["curva", "te"])
@pytest.mark.parametrize("n", [1, 2, 5, 13])
def test_cada_processo_leva_uma_fatia_do_tubo(nome, n):
    malha = caso(nome).malha
    lugares = ordem_celulas.lugares(malha)
    de_cada = decomposicao.processos(malha, lugares, n)
    contas = np.bincount(de_cada, minlength=n)
    assert contas.sum() == malha.n_celulas and contas.max() - contas.min() <= malha.secao.n_celulas      # a menos de uma estação
    # a mesma estação do mesmo tubo é do mesmo processo, e ele cresce ao longo do tubo
    for i, tubo in enumerate(malha.tubos):
        aqui = [set(de_cada[(lugares.tubo == i) & (lugares.estacao == k)].tolist()) for k in range(tubo.n_ao_longo)]
        assert all(len(p) == 1 for p in aqui)
        donos = [p.pop() for p in aqui]
        assert donos == sorted(donos)
    if nome == "te":                                 # a perna cega vem logo depois do tubo que chega nela
        te, = malha.tes
        assert de_cada[lugares.tubo == te.cega].min() >= de_cada[lugares.tubo == te.chega].max()
        assert de_cada[lugares.tubo == te.cega].max() <= de_cada[lugares.tubo == te.chega + 1].min()


def test_o_maximo_de_processos(tmp_path):
    malha = caso("te").malha
    maximo = decomposicao.maximo(malha)
    assert maximo == malha.n_celulas // malha.secao.n_celulas
    lugares = ordem_celulas.lugares(malha)
    assert np.all(np.bincount(decomposicao.processos(malha, lugares, maximo)) == malha.secao.n_celulas)
    for n in (0, maximo + 1):
        with pytest.raises(ValueError):
            decomposicao.processos(malha, lugares, n)
    decomposicao.escrever(_pasta(tmp_path), malha, lugares, 4)
    assert np.array_equal(dicionario.ler_rotulos(tmp_path / decomposicao.ARQUIVO), decomposicao.processos(malha, lugares, 4))
    lido = dicionario.ler(tmp_path / "system/decomposeParDict")
    assert (lido["numberOfSubdomains"], lido["method"], lido["manualCoeffs"]) == (4, "manual", {"dataFile": "decomposicao"})
