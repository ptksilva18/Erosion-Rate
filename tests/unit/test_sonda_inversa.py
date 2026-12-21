"""A análise «vazão de areia pela sonda» (core/dnv/sonda_inversa.py) refeita AQUI à mão pela secção 4.10 (Eq. 4.58, 4.59
e 4.63), com as constantes literais da norma; e o escalonamento do escoamento (core/dnv/escala_escoamento.py) nos três
modos de entrada do fluido. Tolerância relativa 1e-12."""
from __future__ import annotations

import dataclasses
import math

import pytest

from core.dnv import executor
from core.dnv import sonda_inversa as si
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from core.dnv.escala_escoamento import CAMPOS_VAZAO, escalar

REL = 1e-12
ANO = 3600.0 * 24.0 * 365.0
BASE = Caso(componente="sonda", d=0.15, v_ls=2.0, v_gs=12.0, rho_l=800.0, rho_g=100.0, d_p_um=100.0,
            unidade_areia="ton_ano", carga_areia=5.0, material="aco_carbono", alfa_sonda=45.0)
BLACK_OIL = Caso(componente="sonda", modo_fluido="black_oil", q_o=2000.0, wc=0.3, gor=150.0, d=0.15)
VAZOES = Caso(componente="sonda", modo_fluido="vazoes", m_l=20.0, m_g=8.0, d=0.15)


def _e_lm_a_mao(v_m: float) -> float:
    """E_L,m [mm/ton] da sonda da BASE com a velocidade v_m (a mesma mistura)."""
    rho_m = (800.0 * 2.0 + 100.0 * 12.0) / 14.0                                # 4.9
    alfa = math.pi / 4.0
    s = math.sin(alfa)
    f = 0.6 * (s + 7.2 * (s - s * s)) ** 0.6 * (1.0 - math.exp(-20.0 * alfa))   # 3.3 (dúctil)
    c2 = min(1.0, 1.0e6 * 100.0e-6 / (30.0 * math.sqrt(rho_m)))                # 4.59
    a_t = math.pi * 0.15 ** 2 / (4.0 * s)                                      # 4.58
    return 2.0e-9 * f * v_m ** 2.6 / (7800.0 * a_t) * c2 * 1.0e6


def test_a_areia_refeita_a_mao():
    res = si.calcular(si.validar({"e_medida_mm_ano": 0.8}), BASE)
    e_lm = _e_lm_a_mao(14.0)
    m_p = 0.8 / (e_lm * ANO / 1000.0)                                          # 4.63
    print(f"E_L,m {res.e_lm_mm_ton!r} mm/ton · m_p {res.m_p!r} kg/s · {res.ton_ano!r} ton/ano · {res.ppmv!r} ppmV")
    assert math.isclose(res.e_lm_mm_ton, e_lm, rel_tol=REL) and math.isclose(res.m_p, m_p, rel_tol=REL)
    assert math.isclose(res.g_s, m_p * 1000.0, rel_tol=REL)
    assert math.isclose(res.ton_ano, 0.8 / e_lm, rel_tol=REL)                  # mm/ano ÷ mm/ton
    q_m = 14.0 * math.pi * 0.15 ** 2 / 4.0
    assert math.isclose(res.ppmv, m_p / (2650.0 * q_m) * 1.0e6, rel_tol=REL)   # quartzo: 2650 kg/m³
    assert math.isclose(res.m_p_base, 5.0 * 1000.0 / ANO, rel_tol=REL)
    assert math.isclose(res.razao_base, 0.8 / e_lm / 5.0, rel_tol=REL)
    assert res.v_m == 14.0


def test_o_fechamento_volta_a_perda_medida():
    """A conta direta com a areia deduzida dá a perda que a sonda mediu, e a areia digitada na base não importa."""
    res = si.calcular(si.validar({"e_medida_mm_ano": 0.8}), BASE)
    assert math.isclose(res.fechado.e_ly_mm_ano, 0.8, rel_tol=REL)
    outra = si.calcular(si.validar({"e_medida_mm_ano": 0.8}), dataclasses.replace(BASE, carga_areia=900.0))
    assert outra.m_p == res.m_p and outra.razao_base != res.razao_base
    sem = si.calcular(si.validar({"e_medida_mm_ano": 0.8}), dataclasses.replace(BASE, carga_areia=0.0))
    assert sem.m_p == res.m_p and sem.razao_base is None


def test_o_aviso_de_ppmv_e_o_da_areia_deduzida():
    """A base tem pouca areia (nenhum aviso de ppmV); a perda medida pede muito mais, e é a deduzida que se confere."""
    assert not any(a.params.get("parametro") == "ppmv" or "ppmv" in repr(a) for a in executor.calcular(BASE).avisos)
    res = si.calcular(si.validar({"e_medida_mm_ano": 3000.0}), BASE)
    assert res.ppmv > 500.0 and any("ppmv" in repr(a) for a in res.avisos), (res.ppmv, res.avisos)


def test_aviso_abaixo_de_5_m_s():
    lenta = dataclasses.replace(BASE, v_ls=0.7, v_gs=4.2)
    avisos = si.calcular(si.validar({"e_medida_mm_ano": 0.1}), lenta).avisos
    assert "aviso.sonda_inversa_v_baixa" in [a.chave for a in avisos]
    limite = dataclasses.replace(BASE, v_ls=1.0, v_gs=4.0)   # exatamente 5 m/s: a norma só veda abaixo
    assert "aviso.sonda_inversa_v_baixa" not in [
        a.chave for a in si.calcular(si.validar({"e_medida_mm_ano": 0.1}), limite).avisos]


def test_perda_medida_zero_da_areia_zero():
    res = si.calcular(si.validar({"e_medida_mm_ano": 0}), BASE)
    assert res.m_p == 0.0 and res.ton_ano == 0.0 and res.ppmv == 0.0 and res.razao_base == 0.0


@pytest.mark.parametrize("bruto,chave", [({}, "erro.analise.campo_faltando"),
                                         ({"e_medida_mm_ano": -0.1}, "erro.negativo"),
                                         ({"e_medida_mm_ano": math.inf}, "erro.nao_finito"),
                                         ({"e_medida_mm_ano": 1.0, "x": 1}, "erro.caso_chave_desconhecida")])
def test_entradas_recusadas(bruto, chave):
    with pytest.raises(ErroEntrada) as erro:
        si.validar(bruto)
    assert erro.value.chave == chave


def test_bases_recusadas():
    entradas = si.validar({"e_medida_mm_ano": 0.1})
    with pytest.raises(ErroEntrada) as erro:
        si.calcular(entradas, Caso())
    assert erro.value.chave == "erro.sonda_inversa.base_componente" and erro.value.params == {"componente": "curva"}
    with pytest.raises(ErroEntrada) as erro:                  # sem escoamento a sonda não erode: não há o que inverter
        si.calcular(entradas, dataclasses.replace(BASE, v_ls=0.0, v_gs=0.0))
    assert erro.value.chave == "erro.sem_escoamento"


def test_curva_contra_a_velocidade():
    res = si.calcular(si.validar({"e_medida_mm_ano": 0.8}), BASE)
    curva = si.curva_velocidade(res, 28.0, 24)
    assert curva[0][0] == 5.0 and curva[-1][0] == 28.0 and len(curva) == 24
    for v, ton in curva:
        assert math.isclose(ton, 0.8 / _e_lm_a_mao(v), rel_tol=1e-11), (v, ton)
    assert si.curva_velocidade(res, 5.0) == []


@pytest.mark.parametrize("caso", [BASE, VAZOES, BLACK_OIL], ids=lambda c: c.modo_fluido)
def test_escalar_so_muda_a_velocidade(caso):
    """V_m, V_ls, V_gs e Q_m vezes o fator; ρ_m e μ_m iguais: a mistura é a mesma nos três modos."""
    antes, depois = executor.escoamento(caso), executor.escoamento(escalar(caso, 1.7))
    for nome in ("v_m", "v_ls", "v_gs", "q_m"):
        assert math.isclose(getattr(depois, nome), 1.7 * getattr(antes, nome), rel_tol=REL), nome
    for nome in ("rho_m", "mu_m"):
        assert math.isclose(getattr(depois, nome), getattr(antes, nome), rel_tol=REL), nome
    mudaram = {f.name for f in dataclasses.fields(caso) if getattr(caso, f.name) != getattr(escalar(caso, 1.7), f.name)}
    assert mudaram == set(CAMPOS_VAZAO[caso.modo_fluido])


@pytest.mark.parametrize("fator", [0.0, -1.0, math.nan])
def test_escalar_recusa(fator):
    with pytest.raises(ErroEntrada):
        escalar(BASE, fator)
