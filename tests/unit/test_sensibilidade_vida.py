"""A sensibilidade (core/dnv/sensibilidade.py) e a vida (core/dnv/vida.py): cada ponto da varredura é a MESMA conta
isolada do executor (ao bit), a grade fecha nos extremos exatos, o ponto recusado volta com a chave do erro, e as
fórmulas da vida e de F(α) refeitas À MÃO com as constantes literais da norma (tolerância 1e-12)."""
from __future__ import annotations

import dataclasses
import math

import pytest

from core.dnv import executor, sensibilidade, vida
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import COMPONENTES, MODOS_FLUIDO, Caso
from core.dnv.materiais import Ductilidade

TOL = 1e-12


def _relativo(a: float, b: float) -> float:
    return abs(a - b) / max(abs(b), 1e-300)


# ---- a grade --------------------------------------------------------------------------------------
def test_grade_extremos_exatos_e_passo():
    valores = sensibilidade.grade(0.1, 0.7, 7)
    print(f"grade {valores}")
    assert len(valores) == 7 and valores[0] == 0.1 and valores[-1] == 0.7
    for i, x in enumerate(valores):
        assert _relativo(x, 0.1 + 0.1 * i) < TOL
    assert all(a < b for a, b in zip(valores, valores[1:]))


@pytest.mark.parametrize("inicio,fim,n", [(1.0, 1.0, 5), (2.0, 1.0, 5), (0.0, 1.0, 1), (0.0, 1.0, 2002),
                                          (0.0, 1.0, True), (0.0, math.inf, 5)])
def test_grade_recusa(inicio, fim, n):
    with pytest.raises(ErroEntrada):
        sensibilidade.grade(inicio, fim, n)


# ---- a varredura ----------------------------------------------------------------------------------
@pytest.mark.parametrize("componente", COMPONENTES)
def test_cada_ponto_e_a_conta_isolada_ao_bit(componente):
    caso = Caso(componente=componente, t_fita_mm=1.0)
    comparados = 0
    for campo in sensibilidade.campos_variaveis(caso):
        atual = sensibilidade.valor_atual(caso, campo)
        valores = [atual * 0.5 if atual else 0.5, atual if atual else 1.0, atual * 1.5 if atual else 1.5]
        for ponto in sensibilidade.variar(caso, campo, valores):
            esperado_caso = dataclasses.replace(caso, **{campo: ponto.x})
            try:
                esperado = executor.calcular(esperado_caso)
            except ErroEntrada as erro:
                assert ponto.resultado is None and ponto.erro.chave == erro.chave
                continue
            assert ponto.resultado.como_dict() == esperado.como_dict(), (componente, campo, ponto.x)
            assert ponto.resultado.avisos == esperado.avisos
            comparados += 1
    print(f"{componente}: {comparados} pontos comparados ao bit")
    assert comparados >= 3


def test_ponto_do_caso_e_o_resultado_do_caso():
    caso = Caso()
    base = executor.calcular(caso)
    ponto = sensibilidade.variar(caso, "v_gs", [caso.v_gs])[0]
    assert ponto.resultado.como_dict() == base.como_dict()
    assert ponto.saida("e_ly_mm_ano") == base.e_ly_mm_ano


def test_ponto_recusado_volta_com_o_erro():
    caso = Caso(v_ls=0.0)
    pontos = sensibilidade.variar(caso, "v_gs", [0.0, 10.0])
    assert pontos[0].resultado is None and pontos[0].erro.chave == "erro.sem_escoamento"
    assert pontos[0].saida("e_lm_mm_ton") is None
    assert pontos[1].resultado is not None


def test_campos_variaveis():
    assert sensibilidade.campos_variaveis(Caso()) == ("v_ls", "v_gs", "d_p_um", "carga_areia", "d", "r")
    assert sensibilidade.campos_variaveis(Caso(componente="choke_galeria", modo_fluido="black_oil")) == (
        "q_o", "wc", "gor", "p_bara", "t_c", "d_p_um", "carga_areia", "r_galeria", "folga", "h_galeria")
    assert "alfa_solda" not in sensibilidade.campos_variaveis(Caso(componente="solda_face"))
    assert "alfa_solda" in sensibilidade.campos_variaveis(Caso(componente="solda_face", alfa_solda=45.0))
    for c in COMPONENTES:
        for m in MODOS_FLUIDO:
            caso = Caso(componente=c, modo_fluido=m)
            assert all(hasattr(caso, campo) for campo in sensibilidade.campos_variaveis(caso))
    with pytest.raises(ErroEntrada):
        sensibilidade.variar(Caso(), "m_l", [1.0])


# ---- F(α) à mão (Eq. 3.3 e 3.4, constantes literais da norma) -------------------------------------
def _f_ductil_mao(graus: float) -> float:
    a = graus * math.pi / 180.0
    s = math.sin(a)
    return 0.6 * (s + 7.2 * (s - s * s)) ** 0.6 * (1.0 - math.exp(-20.0 * a))


def test_curva_f_alfa_a_mao():
    ductil = sensibilidade.curva_f_alfa(Ductilidade.DUCTIL, 181)
    fragil = sensibilidade.curva_f_alfa(Ductilidade.FRAGIL, 181)
    assert ductil[0] == (0.0, 0.0) and ductil[-1][0] == 90.0 and len(ductil) == 181
    pior = 0.0
    for (graus, f), (_, g) in zip(ductil, fragil):
        esperado = _f_ductil_mao(graus)
        if esperado:
            pior = max(pior, _relativo(f, esperado))
        assert g == pytest.approx(2.0 * (graus * math.pi / 180.0) / math.pi, rel=TOL, abs=1e-300)
    print(f"F(α) dúctil: pior desvio relativo {pior!r} em 181 pontos")
    assert pior < TOL


def test_alfa_do_caso():
    caso = Caso(r=1.5)
    res = executor.calcular(caso)
    assert _relativo(sensibilidade.alfa_do_caso_graus(caso, res), math.degrees(math.atan(1.0 / math.sqrt(3.0)))) < TOL
    assert sensibilidade.alfa_do_caso_graus(Caso(componente="te_cego"), executor.calcular(Caso(componente="te_cego"))) is None
    sonda = Caso(componente="sonda", alfa_sonda=40.0)
    assert sensibilidade.alfa_do_caso_graus(sonda, executor.calcular(sonda)) == 40.0
    conservador = dataclasses.replace(sonda, f_conservador=True)
    assert sensibilidade.alfa_do_caso_graus(conservador, executor.calcular(conservador)) is None
    reducao = Caso(componente="reducao", alfa_reducao=25.0)
    assert sensibilidade.alfa_do_caso_graus(reducao, executor.calcular(reducao)) == 25.0


# ---- a vida ---------------------------------------------------------------------------------------
def test_vida_a_mao():
    assert vida.perda_acumulada(0.25, 8.0) == 2.0
    assert vida.vida_anos(3.0, 0.0028791934621093572) == 3.0 / 0.0028791934621093572
    assert vida.vida_anos(3.0, 0.0) is None
    curva = vida.curva_perda(0.2, 10.0, 11)
    assert curva[0] == (0.0, 0.0) and curva[-1] == (10.0, 0.2 * 10.0)
    for t, e in curva:
        assert e == 0.2 * t
    for chamada in (lambda: vida.vida_anos(0.0, 1.0), lambda: vida.vida_anos(1.0, -1.0),
                    lambda: vida.perda_acumulada(-1.0, 1.0), lambda: vida.curva_perda(1.0, 0.0)):
        with pytest.raises(ErroEntrada):
            chamada()


def test_vida_do_caso_usa_a_taxa_do_modelo():
    res = executor.calcular(Caso())
    assert vida.vida_anos(3.0, res.e_ly_mm_ano) == 3.0 / res.e_ly_mm_ano
    # E(t) com m_p constante é E_L,m × a massa que passa em t anos (Eq. 4.34/4.36): o mesmo número, por outro caminho
    m_p = res.intermediarios["m_p"].valor
    massa_ton_10 = m_p * 3600.0 * 24.0 * 365.0 * 10.0 / 1000.0
    assert _relativo(vida.perda_acumulada(res.e_ly_mm_ano, 10.0), res.e_lm_mm_ton * massa_ton_10) < TOL
