"""As equações básicas da DNV-RP-O501, cada uma refeita AQUI à mão (constantes literais da norma, sem importar as
do projeto) e comparada ao domínio: F(α) (Eq. 3.3/3.4), a resposta (4.1–4.5), C2 (4.25/4.53/4.59), a mistura
(4.6–4.11), o black oil (4.12–4.18, e a coerência 4.17 × 4.9), a areia (4.19/4.20 e as unidades), o GF (Tabela 4-2),
a Tabela 4-1, as Tabelas 3-2/5-1/5-2, o ensaio (Apêndice B.10) e a abertura de choke (Figura 4-8).
Tolerância relativa 1e-12: a mesma conta em outra ordem de operações difere só no último bit."""
from __future__ import annotations

import math

import pytest

from core.dnv import agentes, angulo, areia, choke_abertura, correcao_c2, ensaio_material, materiais, resposta
from core.dnv.avisos import ErroEntrada
from core.dnv.escoamento import black_oil, estado, mistura, superficial
from core.dnv.fator_geometria import fator_geometria
from core.dnv.limites import conferir, conferir_fluido

REL = 1e-12
ANO = 3600.0 * 24.0 * 365.0


def _ductil(alfa: float) -> float:
    s = math.sin(alfa)
    return 0.6 * (s + 7.2 * (s - s * s)) ** 0.6 * (1.0 - math.exp(-20.0 * alfa))


@pytest.mark.parametrize("graus", [0.0, 1.0, 10.0, 17.548, 30.0, 45.0, 60.0, 89.9, 90.0])
def test_f_alfa_ductil_e_fragil(graus):
    a = math.radians(graus)
    assert math.isclose(angulo.f_ductil(a), _ductil(a), rel_tol=REL, abs_tol=1e-300)
    assert math.isclose(angulo.f_fragil(a), 2.0 * a / math.pi, rel_tol=REL, abs_tol=1e-300)


def test_f_alfa_limites_e_dominio():
    assert angulo.f_ductil(0.0) == 0.0 and angulo.f_fragil(0.0) == 0.0
    assert angulo.f_fragil(math.pi / 2.0) == 1.0
    # o máximo da dúctil fica perto de 1 (a curva da Figura 3-2): conferido numa malha de 0.01°
    maximo = max(angulo.f_ductil(math.radians(i / 100.0)) for i in range(0, 9001))
    print(f"máximo de F dúctil na malha: {maximo!r}")
    assert 0.99 < maximo < 1.01
    for fora in (-1e-9, math.pi / 2.0 + 1e-9, float("nan")):
        with pytest.raises(ErroEntrada):
            angulo.f_ductil(fora)
    aco, wc = materiais.material("aco_carbono"), materiais.material("wc_cs10")
    a = math.radians(30.0)
    assert angulo.f_material(a, aco) == angulo.f_ductil(a)
    assert angulo.f_material(a, wc) == angulo.f_fragil(a)


def test_resposta_4_1_a_4_5():
    k, u, n, f, rho_t, a_t, m_p, massa = 2.0e-9, 15.0, 2.6, 0.7, 7800.0, 0.0123, 3.2e-3, 1500.0
    e_mm = resposta.perda_massa_relativa(k, u, n, f)
    assert math.isclose(e_mm, 2.0e-9 * 15.0 ** 2.6 * 0.7, rel_tol=REL)
    assert math.isclose(resposta.taxa_perda_massa(e_mm, m_p), e_mm * m_p, rel_tol=REL)
    e_lm = resposta.perda_espessura_relativa(e_mm, rho_t, a_t)
    assert math.isclose(e_lm, e_mm / (rho_t * a_t), rel_tol=REL)
    assert math.isclose(resposta.taxa_perda_espessura(e_lm, m_p), e_lm * m_p, rel_tol=REL)
    assert math.isclose(resposta.perda_espessura(e_lm, massa), e_lm * massa, rel_tol=REL)
    with pytest.raises(ErroEntrada):
        resposta.perda_massa_relativa(0.0, u, n, f)


@pytest.mark.parametrize("d_p_um,rho_m,esperado", [
    (250.0, 1000.0, 250.0 / (30.0 * math.sqrt(1000.0))),   # x < 1
    (250.0, 30.0, 1.0),                                      # x = 1.52 ≥ 1
    (30.0, 1.0, 1.0),                                        # x = 1 exato → 1
    (10.0, 900.0, 10.0 / 900.0),                             # x = 0.0111…
])
def test_c2(d_p_um, rho_m, esperado):
    assert math.isclose(correcao_c2.c2(d_p_um * 1e-6, rho_m), esperado, rel_tol=REL)


def test_mistura_e_superficiais():
    d, rho_l, rho_g, mu_l, mu_g = 0.2, 820.0, 45.0, 2.0e-3, 1.4e-5
    m_l, m_g = 30.0, 4.0
    area = math.pi * d * d / 4.0
    v_ls, v_gs = m_l / (rho_l * area), m_g / (rho_g * area)
    assert math.isclose(superficial.v_ls_de_vazao_massica(m_l, rho_l, d), v_ls, rel_tol=REL)
    assert math.isclose(superficial.v_gs_de_vazao_massica(m_g, rho_g, d), v_gs, rel_tol=REL)
    rho_m = (rho_l * v_ls + rho_g * v_gs) / (v_ls + v_gs)
    mu_m = (mu_l * v_ls + mu_g * v_gs) / (v_ls + v_gs)
    e = estado.por_vazoes(d, m_l, m_g, rho_l, rho_g, mu_l, mu_g)
    assert math.isclose(e.v_m, v_ls + v_gs, rel_tol=REL) and e.u_p == e.v_m
    assert math.isclose(e.rho_m, rho_m, rel_tol=REL)
    assert math.isclose(e.mu_m, mu_m, rel_tol=REL)
    assert math.isclose(e.nu_m, mu_m / rho_m, rel_tol=REL)
    assert math.isclose(e.q_m, (v_ls + v_gs) * area, rel_tol=REL)
    # a vazão mássica total que sai do estado é a que entrou (ρ_m · Q_m = m_l + m_g)
    assert math.isclose(e.rho_m * e.q_m, m_l + m_g, rel_tol=REL)
    # fase ausente: a propriedade pode faltar; fase presente sem propriedade: recusa
    so_gas = estado.por_velocidades(0.1, 0.0, 20.0, None, 30.0, None, 1.5e-5)
    # (μ_g·V_gs)/V_gs: o mesmo valor a menos do arredondamento do último bit
    assert math.isclose(so_gas.rho_m, 30.0, rel_tol=1e-15) and math.isclose(so_gas.mu_m, 1.5e-5, rel_tol=1e-15)
    with pytest.raises(ErroEntrada):
        mistura.densidade_mistura(None, 1.0, 30.0, 20.0)
    with pytest.raises(ErroEntrada):
        estado.por_vazoes(0.1, 5.0, 0.0, None, 30.0, 1e-3, 1.5e-5)
    with pytest.raises(ErroEntrada):
        estado.por_vazoes(0.1, -1.0, 2.0, 800.0, 30.0, 1e-3, 1.5e-5)
    with pytest.raises(ErroEntrada):
        estado.por_velocidades(0.1, 0.0, 0.0, 800.0, 30.0, 1e-3, 1.5e-5)


def test_black_oil_4_12_a_4_18():
    q_o, wc, gor, p, t, d = 3000.0, 0.25, 120.0, 60.0, 333.15, 0.15
    rho_o, rho_w, mw, z, mu_o, mu_w, mu_g = 850.0, 1025.0, 19.0, 0.88, 3.0e-3, 6.0e-4, 1.3e-5
    e = black_oil.EntradaBlackOil(q_o=q_o, wc=wc, gor=gor, p_bara=p, t_k=t, d=d, mu_o=mu_o, mu_w=mu_w, mu_g=mu_g,
                                  rho_o=rho_o, rho_w=rho_w, mw=mw, z=z)
    s = black_oil.calcular(e)
    r_w = wc / (1.0 - wc)
    f_g = 1.0 * t * z / (p * 288.9)
    vol = 1.0 + r_w + gor * f_g
    q_m = q_o * vol / 86400.0
    area = math.pi / 4.0 * d * d
    rho_m = (rho_o + r_w * rho_w + gor * 1.0 * mw * 1.0e5 / (8314.0 * 288.9)) / vol
    mu_m = (mu_o + r_w * mu_w + gor * f_g * mu_g) / vol
    assert math.isclose(s.f_g, f_g, rel_tol=REL)
    assert math.isclose(s.q_m, q_m, rel_tol=REL)
    assert math.isclose(s.a_pipe, area, rel_tol=REL)
    assert math.isclose(s.v_m, q_m / area, rel_tol=REL)
    assert math.isclose(s.rho_m, rho_m, rel_tol=REL)
    assert math.isclose(s.mu_m, mu_m, rel_tol=REL)
    # Eq. 4.12/4.13 diretas
    assert math.isclose(black_oil.corte_agua(q_o, q_o * r_w), wc, rel_tol=REL)
    assert math.isclose(black_oil.razao_gas_oleo(q_o, q_o * gor), gor, rel_tol=REL)
    # coerência: a densidade do gás real é P·MW·10^5/(Z·R·T), e 4.17/4.18 são as médias 4.9/4.10 das fases
    assert math.isclose(s.rho_g, p * mw * 1.0e5 / (z * 8314.0 * t), rel_tol=REL)
    assert math.isclose(s.v_ls + s.v_gs, s.v_m, rel_tol=REL)
    assert math.isclose(mistura.densidade_mistura(s.rho_l, s.v_ls, s.rho_g, s.v_gs), s.rho_m, rel_tol=REL)
    assert math.isclose(mistura.viscosidade_mistura(s.mu_l, s.v_ls, mu_g, s.v_gs), s.mu_m, rel_tol=REL)
    with pytest.raises(ErroEntrada):
        black_oil.calcular(black_oil.EntradaBlackOil(q_o=q_o, wc=1.0, gor=gor, p_bara=p, t_k=t, d=d, mu_o=mu_o,
                                                     mu_w=mu_w, mu_g=mu_g))


def test_areia_unidades_4_19_4_20():
    rho_p, rho_m, q_m = 2650.0, 300.0, 0.25
    m_m = rho_m * q_m
    assert areia.vazao_areia("kg_s", 0.002, rho_p=rho_p, rho_m=rho_m, q_m=q_m) == 0.002
    assert math.isclose(areia.vazao_areia("g_s", 15.0, rho_p=rho_p, rho_m=rho_m, q_m=q_m), 0.015, rel_tol=REL)
    assert math.isclose(areia.vazao_areia("ton_ano", 0.1, rho_p=rho_p, rho_m=rho_m, q_m=q_m), 100.0 / ANO,
                        rel_tol=REL)
    assert math.isclose(areia.vazao_areia("ppmw", 50.0, rho_p=rho_p, rho_m=rho_m, q_m=q_m), m_m * 50.0e-6,
                        rel_tol=REL)
    m_p_v = areia.vazao_areia("ppmv", 20.0, rho_p=rho_p, rho_m=rho_m, q_m=q_m)
    assert math.isclose(m_p_v, rho_p * (m_m / rho_m) * 20.0e-6, rel_tol=REL)
    # a inversa da 4.20 devolve o ppmV
    assert math.isclose(areia.ppmv_equivalente(m_p_v, rho_p, q_m), 20.0, rel_tol=REL)
    assert areia.ppmv_equivalente(0.001, rho_p, 0.0) is None
    assert math.isclose(areia.para_ton_ano(areia.de_ton_ano(7.3)), 7.3, rel_tol=REL)
    with pytest.raises(ValueError):
        areia.vazao_areia("libras", 1.0, rho_p=rho_p, rho_m=rho_m, q_m=q_m)


def test_fator_geometria_tabela_4_2():
    assert fator_geometria("isolado") == 1.0
    assert fator_geometria("mesmo_plano") == 2.0
    assert fator_geometria("desconhecido") == 2.0
    assert fator_geometria("fora_do_plano") == 4.0
    assert fator_geometria("fora_do_plano", 3.0) == 3.0
    assert fator_geometria("personalizado", 1.7) == 1.7
    for arranjo, valor in (("fora_do_plano", 2.9), ("fora_do_plano", 4.1), ("personalizado", 0.99),
                           ("personalizado", None)):
        with pytest.raises(ErroEntrada):
            fator_geometria(arranjo, valor)


def test_tabela_4_1():
    assert conferir("d", 0.01) == [] and conferir("d", 1.0) == [] and conferir("d", None) == []
    (aviso,) = conferir("d", 1.5)
    assert aviso.chave == "aviso.fora_tabela_4_1" and aviso.params["param"] == "d" and aviso.params["valor"] == 1.5
    # a fase ausente não é conferida (gás seco com ρ_l None)
    assert conferir_fluido(0.0, 20.0, None, 30.0, None, 1.5e-5) == []
    chaves = [a.params["param"] for a in conferir_fluido(60.0, 250.0, 100.0, 700.0, 1.0, 1.0)]
    assert chaves == ["mu_g", "mu_l", "rho_g", "rho_l", "v_gs", "v_ls"]


def test_tabelas_3_2_5_1_5_2():
    assert len(materiais.TABELA_3_2) == 20 and len(set(materiais.CHAVES)) == 20
    acos = [m for m in materiais.TABELA_3_2 if materiais.e_aco(m)]
    assert [m.chave for m in acos] == ["aco_carbono", "duplex", "ss316", "liga_niquel"]
    assert {(m.k, m.n) for m in acos} == {(2.0e-09, 2.6)}
    assert [m.rho_t for m in acos] == [7800.0, 7850.0, 8000.0, 8440.0]
    aco = materiais.material("aco_carbono")
    assert agentes.k_efetivo(agentes.agente("quartzo"), aco) == 2.0e-09
    assert agentes.k_efetivo(agentes.agente("cavaco_metalico"), aco) == 2.0e-09
    assert agentes.k_efetivo(agentes.agente("calcita"), aco) == 4.0e-11
    assert agentes.k_efetivo(agentes.agente("barita"), aco) == 4.0e-11
    assert agentes.k_efetivo(agentes.agente("propante_inteiro"), aco) == 2.0e-09
    assert agentes.k_efetivo(agentes.agente("propante_triturado"), aco) == 6.0e-09
    for chave in agentes.CHAVES:   # a Tabela 5-2 inteira, com o cavaco metálico, é «erosion of steel»
        if chave != "quartzo":
            with pytest.raises(ErroEntrada):
                agentes.k_efetivo(agentes.agente(chave), materiais.material("pead"))
    assert agentes.k_efetivo(agentes.agente("quartzo"), materiais.material("pead")) == 3.5e-09
    with pytest.raises(ErroEntrada):
        materiais.material("inexistente")


def test_ensaio_apendice_b10():
    k_real, n_real = 3.7e-9, 2.45
    u = [10.0, 15.0, 22.0, 30.0]
    e = [k_real * v ** n_real for v in u]
    k, n = ensaio_material.ajustar(u, e)
    assert math.isclose(n, n_real, rel_tol=1e-12) and math.isclose(k, k_real, rel_tol=1e-12)
    # com dados reais (não exatos) o n é a média dos expoentes dos pares consecutivos, e K a média de E/u^n
    u2, e2 = [10.0, 20.0, 40.0], [1.0e-6, 6.0e-6, 3.0e-5]
    n_esp = (math.log(6.0) / math.log(2.0) + math.log(5.0) / math.log(2.0)) / 2.0
    k_esp = sum(ei / ui ** n_esp for ui, ei in zip(u2, e2)) / 3.0
    k2, n2 = ensaio_material.ajustar(u2, e2)
    assert math.isclose(n2, n_esp, rel_tol=REL) and math.isclose(k2, k_esp, rel_tol=REL)
    for args in (([10.0], [1e-6]), ([10.0, 10.0], [1e-6, 2e-6]), ([10.0, 20.0], [1e-6]), ([10.0, 20.0], [0.0, 1e-6])):
        with pytest.raises(ErroEntrada):
            ensaio_material.ajustar(*args)


def test_abertura_choke_figura_4_8():
    v_c = choke_abertura.velocidade_estrangulamento(100.0e5, 40.0e5, 300.0, 200.0)
    assert math.isclose(v_c, math.sqrt(4.0 * 60.0e5 / 500.0), rel_tol=REL)
    casos = [((0.0, 0.005), 5.0), ((49.999, 0.005), 5.0), ((50.0, 0.005), 5.0), ((100.0, 0.005), 10.0),
             ((399.0, 0.005), 10.0), ((50.0, 0.01), 10.0), ((99.9, 0.0999), 10.0), ((100.0, 0.05), 20.0),
             ((0.0, 0.1), 10.0), ((50.0, 0.5), 20.0), ((400.0, 2.0), 20.0)]
    for (vc, carga), esperado in casos:
        abertura, avisos = choke_abertura.abertura_minima(vc, carga)
        assert abertura == esperado, (vc, carga, abertura)
        assert [a.chave for a in avisos] == ["aviso.choke_exemplo"]
    abertura, avisos = choke_abertura.abertura_minima(400.01, 0.5)
    assert abertura is None and [a.chave for a in avisos] == ["aviso.choke_vc_fora"]


def test_abertura_choke_unidades_da_janela():
    """A carga em g/s a partir de kg/s e de ton/ano, refeita com as constantes literais (10^3 g/kg, 10^3 kg/ton,
    3600·24·365 s/ano), e a célula em cada linha da tabela."""
    assert choke_abertura.carga_em_g_s(0.05, "g_s") == 0.05
    assert math.isclose(choke_abertura.carga_em_g_s(2.5e-5, "kg_s"), 2.5e-5 * 1000.0, rel_tol=REL)
    for ton in (0.0, 0.31536, 1.0, 3.1536, 100.0):
        assert math.isclose(choke_abertura.carga_em_g_s(ton, "ton_ano"), ton * 1000.0 * 1000.0 / ANO,
                            rel_tol=REL, abs_tol=0.0)
    assert choke_abertura.celula(10.0, 0.0099) == (0, 0)
    assert choke_abertura.celula(150.0, 0.01) == (1, 2)
    assert choke_abertura.celula(400.0, 0.1) == (2, 3)
    assert choke_abertura.celula(400.5, 0.1) == (2, None)
    for args in (("x", 1.0), ("ppmw", 1.0)):
        with pytest.raises(ErroEntrada) as erro:
            choke_abertura.carga_em_g_s(args[1], args[0])
        assert erro.value.chave == "erro.choke_unidade_desconhecida"
    with pytest.raises(ErroEntrada):
        choke_abertura.carga_em_g_s(-1.0, "g_s")


@pytest.mark.parametrize("p1,p2,rho1,rho2,carga,unidade,linha,coluna,abertura", [
    (100.0, 40.0, 300.0, 200.0, 0.05, "g_s", 1, 3, 20.0),     # V_c = 219.089… m/s
    (50.0, 49.0, 800.0, 790.0, 5.0e-6, "kg_s", 0, 0, 5.0),    # V_c = 15.861… m/s, 0.005 g/s
    (30.0, 20.0, 600.0, 400.0, 10.0, "ton_ano", 2, 1, 20.0),  # V_c = 63.245… m/s, 0.317… g/s
    (200.0, 1.0, 1.0, 1.0, 1.0, "g_s", 2, None, None),        # V_c = 6308.7… m/s: fora da tabela
])
def test_abertura_choke_calcular_a_mao(p1, p2, rho1, rho2, carga, unidade, linha, coluna, abertura):
    res = choke_abertura.calcular(p1, p2, rho1, rho2, carga, unidade)
    v_c = math.sqrt(4.0 * (p1 * 1.0e5 - p2 * 1.0e5) / (rho1 + rho2))
    fator = {"g_s": 1.0, "kg_s": 1000.0, "ton_ano": 1000.0 * 1000.0 / ANO}[unidade]
    assert math.isclose(res.v_c, v_c, rel_tol=REL)
    assert math.isclose(res.carga_g_s, carga * fator, rel_tol=REL)
    assert (res.linha, res.coluna, res.abertura) == (linha, coluna, abertura)
    chaves = [a.chave for a in res.avisos]
    assert chaves == (["aviso.choke_exemplo"] if abertura is not None else ["aviso.choke_vc_fora"])


def test_abertura_choke_recusa_entradas_impossiveis():
    for args in ((40.0, 100.0, 300.0, 200.0, 0.05, "g_s"),    # P1 < P2
                 (0.0, 0.0, 300.0, 200.0, 0.05, "g_s"),       # P nula
                 (100.0, 40.0, 0.0, 200.0, 0.05, "g_s"),      # ρ nula
                 (100.0, 40.0, 300.0, 200.0, -0.05, "g_s")):  # carga negativa
        with pytest.raises(ErroEntrada):
            choke_abertura.calcular(*args)
    # P1 = P2: V_c = 0, a primeira coluna
    assert choke_abertura.calcular(50.0, 50.0, 300.0, 200.0, 0.05, "g_s").v_c == 0.0
