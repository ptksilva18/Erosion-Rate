"""O domínio das vistas da abertura mínima de choke (BUGS.md §24): os degraus da Figura 4-8, a curva V_c contra a
queda de pressão, o setor anular da malha 3D, o corte esquemático 2D e a cena 3D cortada.

Tudo conferido À MÃO: os números da tabela e da equação digitados aqui, da página renderizada, sem importar os do
projeto. As réguas da tela moram em `test_choke_vistas.py`."""
from __future__ import annotations

import math

import pytest

from core.dnv import choke_abertura as ca
from core.dnv import choke_graficos as cg
from core.dnv.avisos import ErroEntrada
from core.geometria import choke_3d, choke_corte
from core.geometria import malha3d as m
from core.geometria.primitivas import Cota, CotaAngulo, Poligono, Rotulo

# a tabela da Figura 4-8, digitada da página renderizada: (a carga em g/s, a abertura nas faixas de V_c 0–50,
# 50–100, 100–200 e 200–400 m/s)
TABELA_LIDA = ((0.005, (5.0, 5.0, 10.0, 10.0)), (0.05, (5.0, 10.0, 20.0, 20.0)), (0.5, (10.0, 20.0, 20.0, 20.0)))


# ---- os degraus, a velocidade e a curva ------------------------------------------------------------------------
@pytest.mark.parametrize("carga, aberturas", TABELA_LIDA)
def test_degraus_a_mao(carga, aberturas):
    degraus = cg.degraus(carga)
    print(carga, degraus)
    assert [(d.v_inicio, d.v_fim) for d in degraus] == [(0.0, 50.0), (50.0, 100.0), (100.0, 200.0), (200.0, 400.0)]
    assert [d.abertura for d in degraus] == list(aberturas)
    assert [d.fecha_em_cima for d in degraus] == [False, False, False, True]
    # o degrau é o que a conta dá dentro da faixa: no início (fechado) e logo abaixo do fim (aberto)
    for d in degraus:
        assert ca.abertura_minima(d.v_inicio, carga)[0] == d.abertura
        assert ca.abertura_minima(math.nextafter(d.v_fim, 0.0), carga)[0] == d.abertura


def test_degraus_nas_fronteiras_da_carga():
    """As fronteiras da carga (0.01 e 0.1 g/s) fecham embaixo: a carga na fronteira é da linha de CIMA."""
    assert [d.abertura for d in cg.degraus(0.01)] == [5.0, 10.0, 20.0, 20.0]
    assert [d.abertura for d in cg.degraus(0.1)] == [10.0, 20.0, 20.0, 20.0]
    assert [d.abertura for d in cg.degraus(math.nextafter(0.01, 0.0))] == [5.0, 5.0, 10.0, 10.0]


@pytest.mark.parametrize("p1, p2, rho1, rho2", [(100.0, 40.0, 300.0, 200.0), (50.0, 49.0, 800.0, 790.0),
                                                (30.0, 20.0, 600.0, 400.0), (300.0, 10.0, 20.0, 5.0)])
def test_velocidade_igual_ao_bit_depois_da_divisao_em_duas_funcoes(p1, p2, rho1, rho2):
    """velocidade_estrangulamento passou a chamar velocidade_por_queda: o número é o MESMO, ao bit (a expressão
    de antes, escrita aqui à mão com o fator 10^5 de bar para Pa)."""
    antes = math.sqrt(4.0 * (p1 * 1.0e5 - p2 * 1.0e5) / (rho1 + rho2))
    assert ca.velocidade_estrangulamento(p1 * 1.0e5, p2 * 1.0e5, rho1, rho2) == antes
    assert ca.calcular(p1, p2, rho1, rho2, 1.0, "g_s").v_c == antes


def test_curva_vc_a_mao():
    curva = cg.curva_vc(100.0, 300.0, 200.0, n=5)
    print(curva)
    assert [dp for dp, _ in curva] == [0.0, 25.0, 50.0, 75.0, 100.0]
    for dp, v in curva:
        assert v == pytest.approx(math.sqrt(4.0 * dp * 1.0e5 / 500.0), rel=1e-12, abs=0.0)
    assert len(cg.curva_vc(100.0, 300.0, 200.0)) == 201
    with pytest.raises(ValueError):
        cg.curva_vc(100.0, 300.0, 200.0, n=1)


def test_quedas_nas_fronteiras_a_mao():
    """P1 − P2 = V_c²·(ρ1 + ρ2)/4: com ρ1 + ρ2 = 500 kg/m³, 50 m/s → 312 500 Pa = 3.125 bar, e assim por diante."""
    quedas = cg.quedas_nas_fronteiras(300.0, 200.0)
    print(quedas)
    assert quedas == ((50.0, 3.125), (100.0, 12.5), (200.0, 50.0), (400.0, 200.0))
    for v, dp in quedas:   # a inversa devolve a velocidade
        assert ca.velocidade_por_queda(dp * 1.0e5, 300.0, 200.0) == pytest.approx(v, rel=1e-15)
    assert cg.queda_bar(100.0, 40.0) == 60.0


def test_quedas_e_curva_recusam():
    with pytest.raises(ErroEntrada):
        cg.queda_bar(40.0, 100.0)
    with pytest.raises(ErroEntrada):
        ca.velocidade_por_queda(-1.0, 300.0, 200.0)
    with pytest.raises(ErroEntrada):
        ca.queda_por_velocidade(50.0, 0.0, 200.0)


# ---- a malha cortada (o sólido de revolução) --------------------------------------------------------------------
def _volume_assinado(malha: m.Malha) -> float:
    """O volume pelo teorema da divergência: Σ a·(b × c)/6 — positivo e igual ao do sólido SÓ se a malha é fechada e
    todas as faces apontam para fora."""
    v = malha.vertices
    return sum(m.escalar(v[a], m.vetorial(v[b], v[c])) for a, b, c in malha.faces) / 6.0


@pytest.mark.parametrize("r_in, phi0, phi1", [(1.5, -45.0, 135.0), (1.5, 0.0, 360.0), (0.0, 0.0, 360.0),
                                              (0.0, -45.0, 135.0), (0.49, -10.0, 10.0)])
def test_setor_anular_fechado_e_para_fora(r_in, phi0, phi1):
    r_out, z0, z1, lados = 1.8, -1.5, 1.5, 24
    malha = m.setor_anular((0.3, -0.2), z0, z1, r_in, r_out, phi0, phi1, lados)
    passos = math.ceil((phi1 - phi0) / (360.0 / lados))
    dphi = math.radians(phi1 - phi0) / passos
    # o volume do sólido de faces planas: N fatias, cada uma a diferença de dois triângulos isósceles
    esperado = passos * 0.5 * math.sin(dphi) * (r_out ** 2 - r_in ** 2) * (z1 - z0)
    print(r_in, phi0, phi1, _volume_assinado(malha), esperado)
    assert _volume_assinado(malha) == pytest.approx(esperado, rel=1e-12)
    for x, y, z in malha.vertices:   # todo vértice na superfície verdadeira: um dos raios (ou o eixo), z0 ou z1
        r = math.hypot(x - 0.3, y + 0.2)
        assert min(abs(r - r_in), abs(r - r_out)) < 1e-12 and z in (z0, z1)


def test_setor_anular_recusa():
    for args in [((0.0, 0.0), 0.0, 1.0, 1.0, 1.0, 0.0, 90.0), ((0.0, 0.0), 1.0, 1.0, 0.0, 1.0, 0.0, 90.0),
                 ((0.0, 0.0), 0.0, 1.0, 0.0, 1.0, 0.0, 361.0), ((0.0, 0.0), 0.0, 1.0, 0.0, 1.0, 10.0, 10.0)]:
        with pytest.raises(ValueError):
            m.setor_anular(*args)


# ---- o corte 2D e a cena 3D ---------------------------------------------------------------------------------------
def test_corte_esquematico_sem_cota_com_p1_e_p2():
    des = choke_corte.desenhar(100.0, 40.0)
    assert des.componente == "choke_abertura"
    assert not [p for p in des.pecas if isinstance(p, (Cota, CotaAngulo))]   # esquema: nenhuma medida
    rotulos = {p.chave: dict(p.campos) for p in des.pecas if isinstance(p, Rotulo)}
    assert rotulos["des.choke.entrada"] == {"p1": 100.0} and rotulos["des.choke.saida"] == {"p2": 40.0}
    assert {"des.choke.corpo", "des.choke.gaiola", "des.choke.obturador", "des.choke.janelas"} <= set(rotulos)
    assert des.notas == ["des.nota.choke_esquema", "des.nota.choke_obturador"]
    # as janelas são vãos nas duas paredes da gaiola: cada parede sai em 3 pedaços
    gaiola = [p for p in des.pecas if isinstance(p, Poligono)
              and {round(abs(x), 12) for x, _ in p.pontos} == {choke_corte.R_GAIOLA_INTERNO,
                                                               choke_corte.R_GAIOLA_EXTERNO}]
    assert len(gaiola) == 2 * (len(choke_corte.JANELAS) + 1)


def test_cena_choke_cortada():
    cena = choke_3d.cena_choke(100.0, 40.0)
    assert cena.tipo == "choke" and cena.diametro is None and cena.eixos is None and cena.fundo is None
    assert {p.item for p in cena.pecas} == {choke_3d.CORPO, choke_3d.GAIOLA, choke_3d.OBTURADOR, choke_3d.JANELAS,
                                           choke_3d.LINHAS}
    # o corpo e a gaiola cortados: nenhum vértice deles na metade tirada (φ entre 135° e 315°, abertos)
    for peca in cena.pecas:
        if peca.item in (choke_3d.CORPO, choke_3d.GAIOLA, choke_3d.JANELAS):
            for x, y, _ in peca.malha.vertices:
                if math.hypot(x, y) > 1e-9:
                    phi = math.degrees(math.atan2(y, x)) % 360.0
                    assert not 135.0 + 1e-9 < phi < 315.0 - 1e-9, (peca.item, phi)
    assert choke_3d._centros_janelas() == [0.0, 45.0, 90.0]
    rotulos = {r.chave: dict(r.campos) for r in cena.rotulos}
    assert rotulos["des.choke.entrada"] == {"p1": 100.0} and rotulos["des.choke.saida"] == {"p2": 40.0}
    assert [chave for chave, _ in cena.notas] == ["des.nota.choke_esquema", "des.nota.choke_obturador",
                                                  "des3d.nota.choke_corte"]
