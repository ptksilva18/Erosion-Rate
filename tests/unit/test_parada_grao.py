"""A distância de parada de um grão (core/dnv/parada_grao.py) contra a integral do arrasto feita aqui por passos, e o aviso da curva em que a
Eq. 4.31 desconta uma areia que não acompanha o fluido (D-2026-12-23-3): quando ele sai, quando não sai, e onde a curva é a base de outro
componente. Os números dos ensaios publicados são os da medição `arquivos/261223_correcao_grao_curva.py` (BUGS.md §44)."""
from __future__ import annotations

import math

import pytest

from core.dnv import executor, materiais, parada_grao
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from core.dnv.componentes import choke_galeria, curva, flexivel

AVISO = "aviso.curva_correcao_grao"


def _por_passos(rho_p, d, rho, mu, u, n=20001):
    """x = ∫ v/|dv/dt| dv com o C_D escrito aqui, por Simpson em v = t³ (a raiz cúbica do Reynolds vira polinômio)."""
    def dx_dv(v):
        re = rho * v * d / mu
        cd_re = 24.0 * (1.0 + re ** (2.0 / 3.0) / 6.0) if re <= 1000.0 else 0.424 * re
        return 1.0 / (0.75 * cd_re * mu / (rho_p * d * d))          # v / [ (3/4)·C_D·ρ·v²/(ρ_p·d) ]
    corte = min(u, 1000.0 * mu / (rho * d))
    total = 0.0
    for a, b in ((0.0, corte), (corte, u)):
        if b <= a:
            continue
        t0, t1 = a ** (1.0 / 3.0), b ** (1.0 / 3.0)
        h = (t1 - t0) / (n - 1)
        soma = 0.0
        for i in range(n):
            t = t0 + i * h
            v = min(max(t ** 3, a), b)
            v = b if i == n - 1 else v
            # no começo do segundo trecho o Reynolds é o do corte, e a forma de cima vale
            soma += (1 if i in (0, n - 1) else 4 if i % 2 else 2) * dx_dv(v) * 3.0 * t * t
        total += soma * h / 3.0
    return total


@pytest.mark.parametrize("rho_p, d, rho, mu, u", [
    (2650.0, 300e-6, 1.2, 1.8e-5, 15.0),          # ar: Re_p 300, 32 diâmetros de 76.2 mm
    (2650.0, 280e-6, 30.0, 1.5e-5, 29.3),         # gás denso: Re_p 16 408, os dois regimes
    (2650.0, 250e-6, 1000.0, 1.0e-3, 5.0),        # água: Re_p 1250, os dois
    (2650.0, 20e-6, 900.0, 0.05, 0.02),           # óleo viscoso: quase Stokes, a série do arco tangente
    (2650.0, 100e-6, 900.0, 0.01, 0.84),          # óleo leve: Re_p 7.6, o arco tangente com √a·v^(1/3) = 0.8
    (2650.0, 250e-6, 1000.0, 1.0e-3, 4.0),        # o limite dos dois regimes, Re_p = 1000
])
def test_a_distancia_e_a_da_integral(rho_p, d, rho, mu, u):
    assert parada_grao.distancia(rho_p, d, rho, mu, u) == pytest.approx(_por_passos(rho_p, d, rho, mu, u), rel=1e-7)


def test_a_distancia_nos_dois_limites():
    """Num fluido que segura muito (Re_p → 0) é a de Stokes, x = τ·u; e a série e o arco tangente se encontram onde trocam."""
    tau = 2650.0 * 1e-10 / (18.0 * 100.0)
    assert parada_grao.distancia(2650.0, 1e-5, 1.0, 100.0, 1e-3) == pytest.approx(tau * 1e-3, rel=1e-6)
    # √a·v^(1/3) = 0.1 pede a·v^(2/3) = 0.01, ou Re_p = 0.06^1.5
    u = 0.06 ** 1.5 * 1.0e-3 / (1000.0 * 1.0e-4)
    antes, depois = (parada_grao.distancia(2650.0, 1.0e-4, 1000.0, 1.0e-3, u * f) for f in (1.0 - 1e-9, 1.0 + 1e-9))
    assert depois / antes == pytest.approx(1.0, rel=1e-8)


def test_uma_entrada_impossivel_se_recusa():
    for i in range(5):
        campos = [2650.0, 300e-6, 1.2, 1.8e-5, 15.0]
        campos[i] = 0.0
        with pytest.raises(ErroEntrada):
            parada_grao.distancia(*campos)


def _ensaio(v, d_p_um, carga=1.0):
    """O cotovelo dos ensaios de Vieira e outros (2016): 76.2 mm, raio 1.5 D, aço 316, ar."""
    return Caso(componente="curva", modo_fluido="velocidades", d=0.0762, r=1.5, v_ls=0.0, v_gs=v, rho_g=1.2, mu_g=1.8e-5, d_p_um=d_p_um,
                material="ss316", agente="quartzo", unidade_areia="g_s", carga_areia=carga)


@pytest.mark.parametrize("v, d_p_um, medido, reducao", [
    (11.0, 300.0, 0.161, 25.4), (15.0, 300.0, 0.393, 25.4), (11.0, 150.0, 0.0705, 50.8), (15.0, 150.0, 0.153, 50.8), (19.0, 150.0, 0.476, 7.92)])
def test_o_aviso_onde_a_formula_desconta_uma_areia_que_bate(v, d_p_um, medido, reducao):
    res = executor.calcular(_ensaio(v, d_p_um))
    (a,) = [x for x in res.avisos if x.chave == AVISO]
    assert a.params["reducao"] == pytest.approx(reducao, rel=1e-3) and a.params["reducao"] == 1.0 / res.intermediarios["G"].valor
    assert a.params["parada_d"] == pytest.approx(_por_passos(2650.0, d_p_um * 1e-6, 1.2, 1.8e-5, v) / 0.0762, rel=1e-6)
    assert 13.0 < medido / res.e_lm_mm_ton < 65.0                                    # o que o texto do aviso diz
    assert medido / (res.e_lm_mm_ton * a.params["reducao"]) < 2.6                    # sem o desconto, a fórmula fica perto do ensaio


@pytest.mark.parametrize("v, d_p_um, medido", [
    (23.0, 300.0, 0.971), (27.0, 300.0, 1.39), (23.0, 150.0, 0.386), (27.0, 150.0, 0.719), (29.0, 150.0, 0.683), (33.0, 150.0, 1.20),
    (34.0, 150.0, 1.76)])
def test_sem_desconto_nao_ha_aviso(v, d_p_um, medido):
    res = executor.calcular(_ensaio(v, d_p_um))
    assert res.intermediarios["G"].valor == 1.0 and AVISO not in {a.chave for a in res.avisos}
    assert 0.75 < medido / res.e_lm_mm_ton < 2.1


def test_o_grao_que_acompanha_o_fluido_nao_tem_aviso():
    """Num líquido o G também desconta, e com razão: o grão para antes de um diâmetro. O limite é um diâmetro, exato."""
    lento = dict(u_p=2.0, rho_m=850.0, mu_m=5.0e-3, d_p=100e-6, rho_p=2650.0)
    assert parada_grao.distancia(2650.0, 100e-6, 850.0, 5.0e-3, 2.0) < 0.1
    assert curva.avisos_da_correcao(0.05, 0.1, **lento) == []
    ar = dict(u_p=15.0, rho_m=1.2, mu_m=1.8e-5, d_p=300e-6, rho_p=2650.0)
    x = parada_grao.distancia(2650.0, 300e-6, 1.2, 1.8e-5, 15.0)
    assert curva.avisos_da_correcao(0.05, x, **ar) == []
    assert [a.params for a in curva.avisos_da_correcao(0.05, x / 1.01, **ar)] == [{"reducao": 20.0, "parada_d": pytest.approx(1.01)}]
    assert curva.avisos_da_correcao(1.0, x / 30.0, **ar) == []


def test_a_carcaca_e_a_galeria_trazem_o_aviso_da_curva():
    aco = materiais.material("aco_carbono")
    comum = dict(rho_m=1.2, mu_m=1.8e-5, d_p=300e-6, rho_p=2650.0, material=aco, k=aco.k, gf=1.0)
    carcaca = flexivel.calcular(d_min=0.0762, mbr=0.0762 * 10.0, u_p=15.0, **comum)
    galeria = choke_galeria.calcular(r_galeria=0.1, folga=0.03, h=0.1, q_m=2.0 * 0.1 * 0.03 * 10.0, **comum)
    for res in (carcaca, galeria):
        assert res.intermediarios["G"].valor < 1.0 and math.isfinite(res.e_lm_mm_ton)
        assert [a.chave for a in res.avisos].count(AVISO) == 1
