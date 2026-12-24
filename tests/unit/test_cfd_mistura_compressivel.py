"""O FLUIDO QUE SE COMPRIME, no papel: a equação de estado e a energia da mistura (core/cfd/mistura_compressivel.py), o escoamento dela em uma dimensão
(core/cfd/em_uma_dimensao.py) e o que a escolha do fluido pede e recusa (core/cfd/fluido.py). As referências são as fórmulas fechadas do gás ideal, escritas
aqui, e as derivadas das próprias funções."""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pytest

from core.cfd import em_uma_dimensao, mistura_compressivel, partida_compressivel
from core.cfd.caso_areia import CasoAreia
from core.cfd.caso_escoamento import COMPRESSIVEL, LAMINAR, CasoEscoamento
from core.cfd.mistura_compressivel import Mistura
from tests.malha_casos import AGUA, GAS, GROSSA, isolado

AR = Mistura(p0=1.0e5, t0=300.0, r=287.0, b=0.0, cp=1004.5)                 # γ = 1.4
MOLHADA = mistura_compressivel.da_entrada(50.0e5, 320.0, 45.0, 800.0, 0.6, 2230.0, 4180.0)
G = 1.4


def _rel(x: float) -> object:
    return pytest.approx(x, rel=1.0e-9)


# ---- a mistura -------------------------------------------------------------------------------------------------------------------------------
def test_a_densidade_da_entrada_e_a_da_mistura():
    """O volume de um quilo é o do gás dele mais o do líquido dele; com outra pressão e outra temperatura, só o do gás muda."""
    assert 1.0 / MOLHADA.rho(50.0e5, 320.0) == _rel(0.6 / 45.0 + 0.4 / 800.0)
    assert 1.0 / MOLHADA.rho(25.0e5, 400.0) == _rel(0.6 / 45.0 * 2.0 * 400.0 / 320.0 + 0.4 / 800.0)
    assert MOLHADA.cp == _rel(0.6 * 2230.0 + 0.4 * 4180.0)
    seco = mistura_compressivel.da_entrada(50.0e5, 320.0, 45.0, None, 1.0, 2230.0, 4180.0)
    assert (seco.b, seco.cp) == (0.0, 2230.0) and seco.r == _rel(50.0e5 / (45.0 * 320.0))


@pytest.mark.parametrize("m", [AR, MOLHADA], ids=["ar", "molhada"])
def test_a_energia_e_o_som_saem_da_equacao_de_estado(m):
    """Sem troca de calor, dh = v·dp e c² = dp/dρ; com a pressão fixa, dh = c_p·dT."""
    for p in (m.p0, 0.6 * m.p0):
        dp, t = 1.0e-5 * p, m.t_isentropica
        dh = m.entalpia(p + dp, t(p + dp)) - m.entalpia(p - dp, t(p - dp))
        assert dh / (2.0 * dp) == pytest.approx(1.0 / m.rho(p, t(p)), rel=1.0e-8)
        d_rho = m.rho(p + dp, t(p + dp)) - m.rho(p - dp, t(p - dp))
        assert m.som(p, t(p)) ** 2 == pytest.approx(2.0 * dp / d_rho, rel=1.0e-8)
        assert m.entalpia(p, 301.0) - m.entalpia(p, 300.0) == _rel(m.cp)
    assert m.t_isentropica(m.p0) == m.t0


def _area(mach: float) -> float:
    """A/A* de um gás ideal."""
    return (2.0 / (G + 1.0) * (1.0 + (G - 1.0) / 2.0 * mach ** 2)) ** ((G + 1.0) / (2.0 * (G - 1.0))) / mach


def test_a_garganta_e_a_do_gas_ideal():
    """Mach 0.4 na entrada: a pressão em que ele chega a 1, a maior vazão por área e o estado numa área menor."""
    u0, total = 0.4 * AR.som(AR.p0, AR.t0), 1.0 + 0.2 * 0.4 ** 2
    assert AR.garganta(u0) == _rel(AR.p0 * (total / 1.2) ** 3.5) and AR.vazao_maxima(u0) == _rel(_area(0.4))
    p, mach = AR.na_area(u0, 1.3)
    assert 0.4 < mach < 1.0 and _area(mach) == _rel(_area(0.4) / 1.3) and p == _rel(AR.p0 * (total / (1.0 + 0.2 * mach ** 2)) ** 3.5)
    assert AR.na_area(u0, _area(0.4) * 1.0001) is None
    assert AR.na_area(u0, 1.0) == (_rel(AR.p0), _rel(0.4))


# ---- em uma dimensão ----------------------------------------------------------------------------------------------------------------------------------
def _fanno(mach: float) -> tuple[float, float]:
    """(λ·L*/D, p/p*) de um gás ideal num tubo com atrito."""
    a = 1.0 + (G - 1.0) / 2.0 * mach ** 2
    return ((1.0 - mach ** 2) / (G * mach ** 2) + (G + 1.0) / (2.0 * G) * math.log((G + 1.0) * mach ** 2 / (2.0 * a)),
            math.sqrt((G + 1.0) / (2.0 * a)) / mach)


def _reto(comprimento: float, n: int = 30, m: Mistura = AR, mach: float = 0.4, lamb: float = 0.02) -> em_uma_dimensao.EmLinha:
    s = np.linspace(0.0, comprimento, n)
    return em_uma_dimensao.seguir(m, mach * m.som(m.p0, m.t0), s, np.full(n, 0.1), lambda _g, _d: lamb)


def test_um_tubo_com_atrito_e_o_de_fanno():
    falta0, p0 = _fanno(0.4)
    ate = 0.9 * falta0 * 0.1 / 0.02
    linha = _reto(ate)
    assert linha.som is None
    for s, p, mach in zip(np.linspace(0.0, ate, 30), linha.p, linha.mach):
        falta, razao = _fanno(float(mach))
        assert falta0 - falta == pytest.approx(0.02 * s / 0.1, abs=1.0e-9) and p == pytest.approx(AR.p0 * razao / p0, rel=1.0e-9)
    assert linha.p_do_som == _rel(AR.p0 / p0)
    # a energia total é a mesma em toda parte
    u = linha.mach * AR.som(linha.p, linha.t)
    assert AR.entalpia(linha.p, linha.t) + u * u / 2.0 == pytest.approx(np.full(30, AR.entalpia(AR.p0, AR.t0) + u[0] ** 2 / 2.0), rel=1.0e-12)


def test_onde_o_escoamento_chega_ao_som():
    """Um tubo mais comprido do que o atrito deixa: o lugar é o de Fanno, e dali em diante a pressão não muda."""
    longe = _fanno(0.4)[0] * 0.1 / 0.02
    linha = _reto(1.5 * longe)
    assert linha.som == pytest.approx(longe, rel=1.0e-4)
    depois = np.linspace(0.0, 1.5 * longe, 30) > linha.som
    assert depois.sum() == 10 and np.ptp(linha.p[depois]) == 0.0 and linha.p[-1] == pytest.approx(linha.p_do_som, rel=0.02)


def test_sem_atrito_a_area_manda():
    """Um cone que se estreita: o estado isentrópico de cada área, também com líquido."""
    for m, mach in ((AR, 0.4), (MOLHADA, 0.35)):
        s, d = np.array([0.0, 0.05, 0.2, 0.3]), np.array([0.1, 0.1, 0.09, 0.09])
        u0 = mach * m.som(m.p0, m.t0)
        linha = em_uma_dimensao.seguir(m, u0, s, d, lambda _g, _d: 0.0)
        p, no_fim = m.na_area(u0, (0.1 / 0.09) ** 2)
        assert linha.p == pytest.approx([m.p0, m.p0, p, p], rel=1.0e-9) and linha.mach[-1] == pytest.approx(no_fim, rel=1.0e-9)


# ---- a escolha do fluido --------------------------------------------------------------------------------------------------------------------------
BASE = replace(GAS, v_gs=100.0, rho_g=45.0)


def _fluido(componente: str = "tubo_reto", base=BASE, **escoamento):
    como = dict(fluido=COMPRESSIVEL, p_bara=50.0, t_c=46.85) | escoamento
    return isolado(componente, base=base, escoamento=CasoEscoamento(**como)).fluido


def test_o_fluido_que_se_comprime_e_o_da_analise_na_entrada():
    molhado = replace(BASE, v_ls=5.0)
    f = _fluido(base=molhado)
    m, rho = f.mistura, (100.0 * 45.0 + 5.0 * 1000.0) / 105.0
    assert (m.p0, m.t0) == (50.0e5, 320.0) and m.rho(m.p0, m.t0) == _rel(rho) and f.rho == _rel(rho) and f.por_pressao == 1.0
    x = 100.0 * 45.0 / (rho * 105.0)
    assert m.cp == _rel(x * 2230.0 + (1.0 - x) * 4180.0) and f.mach == _rel(105.0 / m.som(m.p0, m.t0)) and not f.avisos
    assert _fluido(fluido="incompressivel").mistura is None and _fluido(fluido="incompressivel").por_pressao == 45.0
    # na redução vale o lugar mais estreito, sem atrito
    f = _fluido("reducao")
    assert f.mach == _rel(f.mistura.na_area(100.0, (0.0978 / 0.0762) ** 2)[1])


def test_a_temperatura_e_a_pressao_do_oleo():
    """O fluido pelas vazões de óleo, gás e água tem as duas; as informadas valem mais."""
    oleo = replace(GAS, modo_fluido="black_oil", p_bara=65.0, t_c=80.0)
    m = _fluido(base=oleo, p_bara=None, t_c=None).mistura
    assert (m.p0, m.t0) == (65.0e5, pytest.approx(353.15))
    m = _fluido(base=oleo, p_bara=60.0, t_c=70.0).mistura
    assert (m.p0, m.t0) == (60.0e5, pytest.approx(343.15))


@pytest.mark.parametrize("componente, base, mudanca, chave, params", [
    ("tubo_reto", {}, {"p_bara": None}, "compressivel_sem_pressao", {}),
    ("tubo_reto", {}, {"t_c": None}, "compressivel_sem_temperatura", {}),
    ("tubo_reto", {}, {"cp_gas": 300.0}, "compressivel_calor", {"cp": 300.0, "r": 50.0e5 / (45.0 * 320.0)}),
    ("tubo_reto", {"v_gs": 450.0}, {}, "entrada_sonica", None),
    ("reducao", {"v_gs": 300.0}, {}, "garganta_sonica", None)])
def test_o_que_se_recusa(componente, base, mudanca, chave, params):
    r = isolado(componente, base=replace(BASE, **base), escoamento=CasoEscoamento(**(dict(fluido=COMPRESSIVEL, p_bara=50.0, t_c=46.85) | mudanca)))
    assert (r.malha, r.fluido) == (None, None)
    aviso, = (a for a in r.avisos if a.chave == "aviso.cfd.sem_fluido")
    assert aviso.params["motivo"] is r.sem_malha
    assert r.sem_malha.chave == f"erro.cfd.{chave}" and (params is None or r.sem_malha.params == pytest.approx(params))


def test_so_com_liquido_a_densidade_nao_muda():
    f = _fluido(base=AGUA)
    assert f.mistura is None and [a.chave for a in f.avisos] == ["aviso.cfd.compressivel_sem_gas"]


# ---- a partida e os avisos dela ---------------------------------------------------------------------------------------------------------------------------
def _conta(componente: str, v_gs: float, v_ls: float = 0.0, **cfd):
    base = replace(GAS, v_gs=v_gs, v_ls=v_ls, rho_g=45.0, rho_l=800.0)
    return isolado(componente, base=base, escoamento=CasoEscoamento(fluido=COMPRESSIVEL, p_bara=50.0, t_c=46.85), **cfd)


def test_a_partida_da_simulacao_e_a_conta_em_uma_dimensao():
    r = _conta("te_cego", 150.0, l_montante_d=2.0)
    linha = partida_compressivel.em_linha(r.fluido, r.malha, 0.0)
    campos = partida_compressivel.campos(linha, r.malha)
    from core.cfd import ordem_celulas
    lugares = ordem_celulas.lugares(r.malha)
    for nome, da_linha in (("p", linha.p), ("T", linha.t)):
        em_ordem, lido = lugares.em_ordem(r.malha, campos[nome]), 0
        for i, (tubo, valores) in enumerate(zip(r.malha.tubos, em_ordem)):
            assert (np.ptp(valores, axis=1) == 0.0).all()                       # a mesma em toda a seção
            if i < r.malha.n_na_linha:
                do_tubo = da_linha[lido:lido + tubo.n_estacoes]
                assert valores[:, 0] == pytest.approx((do_tubo[1:] + do_tubo[:-1]) / 2.0, rel=1.0e-12)
                lido += tubo.n_estacoes
            else:                                                                # a perna cega tem o do encontro em que nasce
                te, = r.malha.tes
                assert (valores == em_ordem[te.chega][-1, 0]).all()
    assert linha.p[0] == 50.0e5 and (np.diff(linha.p) <= 0.0).all()


def test_o_aviso_de_que_falta_pouco_para_o_som():
    """As reduções da prova (BUGS.md §47): a 110 m/s a simulação passa com sobra, a 118 passa por pouco, a 125 já não passa, e a 131 nem a conta em uma
    dimensão, que só tem o atrito da parede, passa."""
    def som(v: float) -> dict:
        return {a.chave: a.params for a in _conta("reducao", v, 1.0, l_reciclo_d=2.0, l_montante_d=5.0, l_jusante_d=5.0).avisos if "som" in a.chave}

    assert not som(110.0)
    folgas = [som(v)["aviso.cfd.perto_do_som"]["folga"] for v in (118.0, 125.0)]
    assert folgas == pytest.approx([6.83, 1.61], abs=0.01)
    longe = som(131.0)["aviso.cfd.som_no_corte"]
    assert 0.0 < longe["s"] < longe["comprimento"]


def test_a_pressao_e_a_densidade_do_gas_tem_de_ser_do_mesmo_gas():
    """A massa molar sobre Z, refeita da lei do gás; fora da de um gás natural, sai um aviso, e a conta segue."""
    def conta(p_bara: float):
        return isolado("curva", GROSSA, replace(GAS, v_gs=10.0, rho_g=45.0), l_montante_d=2.0,
                       escoamento=CasoEscoamento(fluido=COMPRESSIVEL, p_bara=p_bara, t_c=46.85)).fluido

    def avisos(f) -> list[dict]:
        return [a.params for a in f.avisos if a.chave == "aviso.cfd.massa_molar"]

    do_gas = conta(50.0)
    assert do_gas.m_sobre_z == _rel(45.0 * 8314.46261815324 * 320.0 / 50.0e5) and not avisos(do_gas)      # 23.9
    for p_bara in (10.0, 200.0):                                                                          # 119.7 e 6.0
        f = conta(p_bara)
        assert avisos(f) == [{"valor": f.m_sobre_z, "minimo": 10.0, "maximo": 100.0}] and f.mistura is not None


def test_o_aviso_do_peso_do_fluido():
    """Num tubo em pé, a coluna de fluido tem a altura do corte; deitado, nenhuma. A diferença de densidade refaz-se pela equação de estado."""
    base = replace(GAS, v_gs=10.0, rho_g=1.0, v_ls=1.0, rho_l=1000.0, mu_l=1.0e-3)

    def conta(posicao: str):
        return isolado("tubo_reto", GROSSA, base, l_montante_d=60.0, areia=CasoAreia(posicao=posicao),
                       escoamento=CasoEscoamento(fluido=COMPRESSIVEL, p_bara=1.0, t_c=46.85))

    de_pe, deitado = conta("entra_subindo"), conta("deitado")
    m, rho = de_pe.fluido.mistura, de_pe.fluido.rho
    peso = rho * 9.80665 * de_pe.dominio.linha.comprimento
    embaixo = (m.rho(m.p0 * (1.0 + 1.0e-6), m.t0) - m.rho(m.p0 * (1.0 - 1.0e-6), m.t0)) / (2.0e-6 * m.p0) * peso / rho
    [aviso] = [a for a in de_pe.avisos if a.chave == "aviso.cfd.peso_do_fluido"]
    assert aviso.params == pytest.approx({"valor": 100.0 * embaixo, "maximo": 4.5}, rel=1.0e-6)
    assert not [a for a in deitado.avisos if a.chave == "aviso.cfd.peso_do_fluido"]


def test_a_conta_da_partida_no_laminar_usa_o_atrito_dele():
    base = replace(GAS, v_gs=100.0, rho_g=45.0, mu_g=0.3)                       # Re = 1467
    r = isolado("tubo_reto", replace(GROSSA, y_mais=None, h1_um=2000.0), base, l_montante_d=2.0,
                escoamento=CasoEscoamento(fluido=COMPRESSIVEL, p_bara=50.0, t_c=46.85))
    assert r.fluido.modelo == LAMINAR
    linha, m = partida_compressivel.em_linha(r.fluido, r.malha, 0.0), r.fluido.mistura
    ate = sum(float(t.estacoes[-1]) for t in r.malha.tubos)
    queda = 64.0 / r.fluido.re * ate / 0.0978 * 45.0 * 100.0 ** 2 / 2.0
    assert m.p0 - linha.p[-1] == pytest.approx(queda, rel=0.15) and m.p0 - linha.p[-1] > queda       # o fluido que se expande corre mais
