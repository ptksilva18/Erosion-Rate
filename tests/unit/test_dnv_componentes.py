"""Cada modelo de componente da DNV-RP-O501 (secção 4.5 a 4.12) refeito AQUI à mão, com as constantes literais
da norma, e comparado ao domínio — as três saídas (mm/ton, mm/ano, mm) e os ramos das equações (γ_c do teto,
G = 1, β < 40 e β ≥ 40, C2 < 1 e = 1, F(α) = 1 da sonda, GF da carcaça, R/D da galeria). E os erros e avisos
que cada modelo promete. Tolerância relativa 1e-12."""
from __future__ import annotations

import math

import pytest

from core.dnv import materiais
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from core.dnv.componentes import choke_galeria, curva, flexivel, reducao, solda, sonda, te_cego, tubo_reto
from core.dnv.executor import calcular

REL = 1e-12
ANO = 3600.0 * 24.0 * 365.0
C_UNIT = 1000.0 * ANO
ACO = materiais.material("aco_carbono")
WC = materiais.material("wc_cs10")


def _ductil(alfa: float) -> float:
    s = math.sin(alfa)
    return 0.6 * (s + 7.2 * (s - s * s)) ** 0.6 * (1.0 - math.exp(-20.0 * alfa))


def _c2(d_p: float, rho_m: float) -> float:
    x = 1.0e6 * d_p / (30.0 * math.sqrt(rho_m))
    return x if x < 1.0 else 1.0


def _saidas(x: float, m_p: float, massa_ton: float) -> tuple[float, float, float]:
    return x * 1.0e6, x * m_p * C_UNIT, x * massa_ton * 1000.0 * 1.0e3


def _confere(res, x: float, m_p: float, massa_ton: float) -> None:
    e_lm, e_ly, e = _saidas(x, m_p, massa_ton)
    assert math.isclose(res.e_lm_mm_ton, e_lm, rel_tol=REL), (res.e_lm_mm_ton, e_lm)
    assert math.isclose(res.e_ly_mm_ano, e_ly, rel_tol=REL), (res.e_ly_mm_ano, e_ly)
    assert math.isclose(res.e_mm, e, rel_tol=REL), (res.e_mm, e)


def _curva_a_mao(d, r, u_p, rho_m, mu_m, d_p, rho_p, mat, k, gf, c1=2.5):
    alfa = math.atan(1.0 / math.sqrt(2.0 * r))                                   # 4.28
    a = rho_m ** 2 * math.tan(alfa) * u_p * d / (rho_p * mu_m)                    # 4.29
    beta = rho_p / rho_m
    den = beta * (1.88 * math.log(a) - 6.04)
    gama_c = 0.1 if den == 0.0 else 1.0 / den                                     # 4.30
    if gama_c > 0.1 or gama_c <= 0.0:
        gama_c = 0.1
    gama = d_p / d
    g = gama / gama_c if gama < gama_c else 1.0                                   # 4.31
    a_t = math.pi * d * d / (4.0 * math.sin(alfa))                               # 4.32
    f = _ductil(alfa) if mat.ductilidade is materiais.Ductilidade.DUCTIL else 2.0 * alfa / math.pi
    return k * f * u_p ** mat.n / (mat.rho_t * a_t) * g * c1 * gf, g, gama_c


@pytest.mark.parametrize("rho_m,mu_m,d_p,mat,gf", [
    (333.3333, 3.4333e-4, 250e-6, ACO, 2.0),     # G < 1 (γ < γ_c)
    (30.0, 1.5e-5, 280e-6, ACO, 1.0),            # gás: γ_c pelo teto ou G = 1
    (900.0, 5.0e-3, 2.0e-3, ACO, 4.0),           # partícula grande: G = 1
    (333.3333, 3.4333e-4, 250e-6, WC, 3.5),      # frágil: F = 2α/π
])
def test_curva(rho_m, mu_m, d_p, mat, gf):
    d, r, u_p, rho_p, m_p, massa = 0.1, 1.5, 15.0, 2650.0, 2.0e-3, 3.0
    x, g, gama_c = _curva_a_mao(d, r, u_p, rho_m, mu_m, d_p, rho_p, mat, mat.k, gf)
    res = curva.calcular(d=d, r=r, u_p=u_p, rho_m=rho_m, mu_m=mu_m, d_p=d_p, rho_p=rho_p, material=mat, k=mat.k,
                         gf=gf, m_p=m_p, massa_p_ton=massa)
    print(f"G {g!r} · γ_c {gama_c!r} · E_L,m {res.e_lm_mm_ton!r}")
    _confere(res, x, m_p, massa)
    assert math.isclose(res.intermediarios["G"].valor, g, rel_tol=REL)
    assert math.isclose(res.intermediarios["gama_c"].valor, gama_c, rel_tol=REL)


def test_curva_gama_c_teto_e_denominador_zero():
    # A = e^(6.04/1.88) zera o denominador da 4.30: γ_c = 0.1 (o teto), sem divisão por zero
    a_zero = math.exp(6.04 / 1.88)
    assert curva.gama_critico(a_zero, 10.0) == 0.1
    assert curva.gama_critico(1.0, 10.0) == 0.1           # γ_c ≤ 0 → 0.1
    a_alto = math.exp((5.0 + 6.04) / 1.88)                # β·(1.88·ln A − 6.04) = 5 → γ_c = 0.2 > 0.1 → 0.1
    assert curva.gama_critico(a_alto, 1.0) == 0.1
    assert math.isclose(curva.gama_critico(1.0e5, 8.0), 1.0 / (8.0 * (1.88 * math.log(1.0e5) - 6.04)), rel_tol=REL)


def _te_a_mao(d, v_m, rho_m, nu_m, d_p, rho_p, mat, k, gf):
    gama, beta, re = d_p / d, rho_p / rho_m, v_m * d / nu_m
    if beta < 40.0:
        gama_c = 0.14 / beta
        c = 19.0 / math.log(re) if gama < gama_c else 0.0
        c1 = 3.0 / beta ** 0.3
    else:
        b = (math.log(re / 10000.0 + 1.0) + 1.0) ** -0.6 - 1.2
        gama_c = 0.0035 * (beta / 40.0) ** b
        c = 19.0 / math.log(re) if gama < gama_c else -0.3 * (1.0 - 1.01 ** (40.0 - beta))
        c1 = 1.0
    g = (gama / gama_c) ** c
    a_t = math.pi * d * d / 4.0
    return k * v_m ** mat.n / (mat.rho_t * a_t) * g * c1 * gf, beta, gama < gama_c


@pytest.mark.parametrize("rho_m,nu_m,d_p", [
    (333.3333, 1.03e-6, 250e-6),    # β < 40, γ ≥ γ_c (c = 0)
    (333.3333, 1.03e-6, 50e-6),     # β < 40, γ < γ_c
    (30.0, 5.0e-7, 250e-6),         # β ≥ 40, γ ≥ γ_c
    (30.0, 5.0e-7, 20e-6),          # β ≥ 40, γ < γ_c
])
def test_te_cego(rho_m, nu_m, d_p):
    d, v_m, rho_p, gf, m_p, massa = 0.1, 18.0, 2650.0, 2.0, 1.0e-3, 0.5
    x, beta, abaixo = _te_a_mao(d, v_m, rho_m, nu_m, d_p, rho_p, ACO, ACO.k, gf)
    res = te_cego.calcular(d=d, v_m=v_m, rho_m=rho_m, nu_m=nu_m, d_p=d_p, rho_p=rho_p, material=ACO, k=ACO.k,
                           gf=gf, m_p=m_p, massa_p_ton=massa)
    print(f"β {beta!r} · γ<γ_c {abaixo} · E_L,m {res.e_lm_mm_ton!r}")
    _confere(res, x, m_p, massa)
    with pytest.raises(ErroEntrada):
        te_cego.calcular(d=d, v_m=1.0e-9, rho_m=rho_m, nu_m=1.0, d_p=d_p, rho_p=rho_p, material=ACO, k=ACO.k, gf=gf)


@pytest.mark.parametrize("graus,rho_m,d_p", [(30.0, 333.3333, 250e-6), (15.0, 30.0, 280e-6), (80.0, 900.0, 5e-6)])
def test_reducao(graus, rho_m, d_p):
    d1, d2, v_m1, gf, m_p, massa = 0.2, 0.1, 4.0, 2.0, 2.0e-3, 1.0
    alfa = math.radians(graus)
    a_t = math.pi / (4.0 * math.sin(alfa)) * (d1 ** 2 - d2 ** 2)
    a_ratio = 1.0 - (d2 / d1) ** 2
    u_p = v_m1 * (d1 / d2) ** 2
    x = ACO.k * _ductil(alfa) * u_p ** ACO.n / (ACO.rho_t * a_t) * a_ratio * _c2(d_p, rho_m) * gf
    res = reducao.calcular(d1=d1, d2=d2, alfa_graus=graus, v_m1=v_m1, rho_m=rho_m, d_p=d_p, rho_p=2650.0,
                           material=ACO, k=ACO.k, gf=gf, m_p=m_p, massa_p_ton=massa)
    _confere(res, x, m_p, massa)
    assert [a.chave for a in res.avisos if a.chave == "aviso.reducao_angulo"] == []
    fora = reducao.calcular(d1=d1, d2=d2, alfa_graus=85.0, v_m1=v_m1, rho_m=rho_m, d_p=d_p, rho_p=2650.0,
                            material=ACO, k=ACO.k, gf=gf)
    assert "aviso.reducao_angulo" in [a.chave for a in fora.avisos]
    with pytest.raises(ErroEntrada):
        reducao.calcular(d1=0.1, d2=0.1, alfa_graus=30.0, v_m1=v_m1, rho_m=rho_m, d_p=d_p, rho_p=2650.0,
                         material=ACO, k=ACO.k, gf=gf)


def test_tubo_reto_4_21_4_22():
    d, u_p, m_p, massa = 0.15, 20.0, 3.0e-3, 4.0
    res = tubo_reto.calcular(d=d, u_p=u_p, m_p=m_p, massa_p_ton=massa)
    assert math.isclose(res.e_lm_mm_ton, 8.0e-10 * u_p ** 2.6 * d ** -2, rel_tol=REL)
    assert math.isclose(res.e_ly_mm_ano, 2.5e-5 * u_p ** 2.6 * d ** -2 * m_p, rel_tol=REL)
    assert math.isclose(res.e_mm, res.e_lm_mm_ton * massa, rel_tol=REL)
    # a 4.22 impressa (2.5E-05) difere da 4.21 × carga anual (2.52288E-05) em 0.9 %: as duas ficam à vista
    anual = res.intermediarios["E_Lm_x_carga_anual"].valor
    assert math.isclose(anual / res.e_ly_mm_ano, 8.0e-10 * ANO / 1000.0 / 2.5e-5, rel_tol=REL)


def test_solda_face_4_23_a_4_26():
    d, u_p, rho_m, d_p, m_p, massa = 0.1, 12.0, 400.0, 250e-6, 2.0e-3, 1.0
    for graus in (None, 30.0, 90.0):
        usado = 60.0 if graus is None else graus
        alfa = math.radians(usado)
        a_pipe = math.pi * d * d / 4.0
        x = ACO.k * _ductil(alfa) * u_p ** ACO.n * math.sin(alfa) / (ACO.rho_t * a_pipe) * _c2(d_p, rho_m)
        res = solda.face(d=d, u_p=u_p, rho_m=rho_m, d_p=d_p, material=ACO, k=ACO.k, alfa_graus=graus, m_p=m_p,
                         massa_p_ton=massa)
        _confere(res, x, m_p, massa)
        assert ("aviso.solda_angulo_padrao" in [a.chave for a in res.avisos]) is (graus is None)
    outro = solda.face(d=d, u_p=u_p, rho_m=rho_m, d_p=d_p, material=WC, k=WC.k, alfa_graus=45.0)
    assert "aviso.modelo_so_aco" in [a.chave for a in outro.avisos]


def test_solda_jusante_4_27():
    d, h, u_p, m_p, massa = 0.1, 0.003, 12.0, 2.0e-3, 1.0
    res = solda.jusante(d=d, h=h, u_p=u_p, m_p=m_p, massa_p_ton=massa)
    por_kg_s = 3.3e-2 * (7.5e-4 + h) * u_p ** 2.6 * d ** -2
    assert math.isclose(res.e_ly_mm_ano, por_kg_s * m_p, rel_tol=REL)
    # mm/ton = (mm/ano) / (ton/ano)
    assert math.isclose(res.e_lm_mm_ton, por_kg_s * m_p / (m_p * ANO / 1000.0), rel_tol=REL)
    assert math.isclose(res.e_mm, res.e_lm_mm_ton * massa, rel_tol=REL)


def test_sonda_4_58_a_4_63():
    d, graus, u_p, rho_m, d_p, m_p, massa = 0.0978, 45.0, 29.3, 30.0, 280e-6, 0.015, 2.4
    ss = materiais.material("ss316")
    alfa = math.radians(graus)
    a_t = math.pi / 4.0 * d * d / math.sin(alfa)
    for conservador, f in ((False, _ductil(alfa)), (True, 1.0)):
        x = ss.k * u_p ** ss.n * f / (a_t * ss.rho_t) * _c2(d_p, rho_m)
        res = sonda.calcular(d=d, alfa_graus=graus, u_p=u_p, rho_m=rho_m, d_p=d_p, material=ss, k=ss.k,
                             f_conservador=conservador, m_p=m_p, massa_p_ton=massa)
        _confere(res, x, m_p, massa)
    m_p_inv, avisos = sonda.vazao_areia_medida(1.5, 0.2, 10.0)
    assert math.isclose(m_p_inv, 1.5 / (0.2 * ANO / 1000.0), rel_tol=REL) and avisos == []
    _, avisos = sonda.vazao_areia_medida(1.5, 0.2, 4.9)
    assert [a.chave for a in avisos] == ["aviso.sonda_inversa_v_baixa"]


def test_flexivel_4_11():
    d, mbr, u_p, rho_m, mu_m, d_p, m_p, massa = 0.15, 2.0, 15.0, 333.3333, 3.4333e-4, 250e-6, 2.0e-3, 1.0
    x, _, _ = _curva_a_mao(d, mbr / d, u_p, rho_m, mu_m, d_p, 2650.0, ACO, ACO.k, 2.0)
    res = flexivel.calcular(d_min=d, mbr=mbr, u_p=u_p, rho_m=rho_m, mu_m=mu_m, d_p=d_p, rho_p=2650.0, material=ACO,
                            k=ACO.k, gf=2.0, gf_carcaca=2.5, espessura_fita_mm=1.2, fracao_toleravel=0.2, m_p=m_p,
                            massa_p_ton=massa)
    _confere(res, x * 2.5, m_p, massa)
    assert math.isclose(res.intermediarios["erosao_toleravel_mm"].valor, 0.24, rel_tol=REL)
    assert math.isclose(res.intermediarios["vida_anos"].valor, 0.24 / res.e_ly_mm_ano, rel_tol=REL)
    with pytest.raises(ErroEntrada):
        flexivel.calcular(d_min=d, mbr=mbr, u_p=u_p, rho_m=rho_m, mu_m=mu_m, d_p=d_p, rho_p=2650.0, material=ACO,
                          k=ACO.k, gf=2.0, gf_carcaca=1.9)
    longo = flexivel.calcular(d_min=0.1, mbr=6.0, u_p=u_p, rho_m=rho_m, mu_m=mu_m, d_p=d_p, rho_p=2650.0,
                              material=ACO, k=ACO.k, gf=2.0)
    assert "aviso.flexivel_r_maximo" in [a.chave for a in longo.avisos]


def test_choke_galeria_tabela_4_5():
    r_g, folga, h, q_m, rho_m, mu_m, d_p, m_p, massa = 0.1, 0.02, 0.1, 0.12, 300.0, 3.0e-4, 250e-6, 1.0e-3, 1.0
    a_g = 2.0 * h * folga
    u_p = 0.75 * q_m / a_g
    x, _, _ = _curva_a_mao(folga, r_g / folga, u_p, rho_m, mu_m, d_p, 2650.0, ACO, ACO.k, 1.0, c1=1.25)
    res = choke_galeria.calcular(r_galeria=r_g, folga=folga, h=h, q_m=q_m, rho_m=rho_m, mu_m=mu_m, d_p=d_p,
                                 rho_p=2650.0, material=ACO, k=ACO.k, gf=1.0, m_p=m_p, massa_p_ton=massa)
    _confere(res, x, m_p, massa)
    assert math.isclose(res.intermediarios["U_p"].valor, u_p, rel_tol=REL)
    assert "aviso.choke_incerteza" in [a.chave for a in res.avisos]


def test_executor_cada_componente_e_cada_modo():
    """O executor despacha os 9 componentes e os 3 modos de fluido, e anota o escoamento e a areia."""
    from core.dnv.caso import COMPONENTES, MODOS_FLUIDO

    for comp in COMPONENTES:
        for modo in MODOS_FLUIDO:
            caso = Caso(componente=comp, modo_fluido=modo, m_l=10.0, m_g=2.0, t_fita_mm=1.0)
            res = calcular(caso)
            assert res.componente == comp
            assert res.e_lm_mm_ton > 0.0 and res.e_ly_mm_ano > 0.0
            for chave in ("V_ls", "V_gs", "V_m", "rho_m", "mu_m", "Q_m", "m_p", "K"):
                assert chave in res.intermediarios, (comp, modo, chave)
    # agente sem densidade na Tabela 5-1 exige a do usuário; material desconhecido é recusado
    with pytest.raises(ErroEntrada):
        calcular(Caso(agente="cavaco_metalico"))
    assert calcular(Caso(agente="cavaco_metalico", rho_p=7800.0)).e_lm_mm_ton > 0.0
    with pytest.raises(ErroEntrada):
        Caso.de_dict({"componente": "curva", "inexistente": 1})
    with pytest.raises(ErroEntrada):
        Caso.de_dict({"componente": "valvula"})


def test_executor_avisos_sem_repeticao_e_ppmv():
    # 600 ppmV > 500 da Tabela 4-1 — e o aviso sai uma vez
    res = calcular(Caso(unidade_areia="ppmv", carga_areia=600.0))
    chaves = [(a.chave, a.params.get("param")) for a in res.avisos]
    assert chaves.count(("aviso.fora_tabela_4_1", "ppmv")) == 1
    assert len(chaves) == len(set(chaves))
