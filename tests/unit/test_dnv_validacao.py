"""O ORÁCULO: os casos de validação da DNV-RP-O501 — o exemplo da secção 4.7 e o Apêndice E (Tabelas E-1, E-2,
E-3, E-4 com os 12 casos, E-5) —, lidos do acervo (tests/baselines/fixture/casos_dnv.json) e rodados pelo
executor, o mesmo caminho da tela.

Dois critérios, do próprio acervo:
  arredondado — o número do programa, arredondado às casas que a norma imprime, é o número impresso;
  desvio      — |programa / impresso − 1| ≤ limite: o desvio MEDIDO de um caso cujo impresso não sai da edição de
                hoje. A causa está em tests/unit/test_edicao_2007.py (D-2026-12-21-8). Não é fator de ajuste: nada
                no modelo depende dele.
Cada caso imprime o valor do programa, o impresso e a razão (régua 6: o valor e o caminho da base)."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from core.dnv.caso import Caso
from core.dnv.executor import calcular

ACERVO = Path(__file__).resolve().parents[1] / "baselines" / "fixture" / "casos_dnv.json"
DADOS = json.loads(ACERVO.read_text(encoding="utf-8"))


def _casos_e4() -> list[tuple[str, dict, float, str, float | None]]:
    e4 = DADOS["tabela_e4"]
    saida = []
    for linha in e4["linhas"]:
        v = dict(zip(e4["colunas"], linha))
        bruto = dict(e4["comum"], v_ls=v["v_ls"], v_gs=v["v_gs"], rho_l=v["rho_m"], rho_g=v["rho_m"],
                     mu_l=v["mu_m"], mu_g=v["mu_m"])
        saida.append((f"E-4_caso_{v['caso']}", bruto, v["impresso_mm_ton"], v["criterio"], v["limite"]))
    return saida


def _julgar(nome: str, valor: float, impresso: float, criterio: str, casas: int | None, limite: float | None) -> None:
    razao = valor / impresso
    print(f"{nome}: programa {valor!r} · norma {impresso} · razão {razao!r} · critério {criterio} · "
          f"base {ACERVO.as_posix()}")
    if criterio == "arredondado":
        assert casas is not None
        assert abs(round(valor, casas) - impresso) < 0.5 * 10.0 ** -(casas + 3), (
            f"{nome}: {valor!r} arredondado a {casas} casas é {round(valor, casas)!r}, a norma imprime {impresso}")
    elif criterio == "desvio":
        assert limite is not None and 0.0 < limite < 0.2
        assert abs(razao - 1.0) <= limite, f"{nome}: desvio {razao - 1.0:+.4%} > {limite:.0%}"
    else:
        raise AssertionError(f"critério desconhecido no acervo: {criterio}")


@pytest.mark.parametrize("item", DADOS["validacao"], ids=[c["nome"] for c in DADOS["validacao"]])
def test_casos_da_norma(item):
    res = calcular(Caso.de_dict(item["caso"]))
    assert item["esperado"], "caso sem valor esperado não prova nada"
    for saida, esp in item["esperado"].items():
        _julgar(f"{item['nome']} {saida}", getattr(res, saida), esp["impresso"], esp["criterio"], esp.get("casas"),
                esp.get("limite"))


@pytest.mark.parametrize("nome,bruto,impresso,criterio,limite", _casos_e4(), ids=[c[0] for c in _casos_e4()])
def test_tabela_e4(nome, bruto, impresso, criterio, limite):
    caso = Caso.de_dict(bruto)
    res = calcular(caso)
    # as duas fases levam ρ_m e μ_m: a mistura (Eq. 4.9/4.10) devolve o valor da tabela
    assert abs(res.intermediarios["rho_m"].valor / bruto["rho_l"] - 1.0) < 1e-12
    _julgar(nome, res.e_lm_mm_ton, impresso, criterio, 1, limite)


# D-2026-12-18-3: os MEDIDOS, lidos na página renderizada (Tabelas E-1, E-2, E-3, E-5: E' [mm], M_p [ton], o E''
# impresso; E-4: a coluna «Measured»), escritos AQUI à mão, independentes do acervo
MEDIDOS_A_MAO = {"E-1": (0.5, 2.4, 0.21), "E-2": (0.78, 9.7, 0.1), "E-3": (0.7, 0.75, 0.93),
                 "E-5_F_alfa": (0.36, 2.4, 0.15), "E-5_F_1": (0.36, 2.4, 0.15)}
MEDIDOS_E4_A_MAO = (0.18, 0.23, 0.42, 0.25, 2.8, 6.6, 7.2, 8.0, 8.0, 10.5, 13.4, 13.3)


def test_medidos_do_acervo_contra_a_pagina():
    for item in DADOS["validacao"]:
        if item["nome"] == "secao_4_7_exemplo":
            assert "medido" not in item  # o exemplo de cálculo não é ensaio
            continue
        m = item["medido"]
        assert (m["e_mm"], m["m_p_ton"], m["impresso_mm_ton"]) == MEDIDOS_A_MAO[item["nome"]]
        # o E'' impresso é E'/M_p arredondado às casas que a norma imprime
        casas = len(repr(m["impresso_mm_ton"]).split(".")[1])
        assert round(m["e_mm"] / m["m_p_ton"], casas) == m["impresso_mm_ton"], item["nome"]
    assert tuple(DADOS["tabela_e4"]["medido_mm_ton"]) == MEDIDOS_E4_A_MAO


def test_programa_contra_o_medido():
    """O módulo da validação (o que o gráfico desenha): o medido é E'/M_p EXATO, o programa é o executor; a razão
    contra o fator 2 é um RESULTADO medido nesta sessão (arquivos/261218_medidos_apendice_e.txt), não um portão."""
    from core.dnv import validacao

    pontos = validacao.pontos(DADOS)
    assert [p.nome for p in pontos] == ["E-1", "E-2", "E-3", "E-5_F_alfa", "E-5_F_1"] + [f"E-4_{i}" for i in
                                                                                       range(1, 13)]
    for p in pontos:
        if p.grupo == "E-4":
            assert p.medido == MEDIDOS_E4_A_MAO[int(p.nome.split("_")[1]) - 1]
        else:
            e, m_p, _ = MEDIDOS_A_MAO[p.nome]
            assert p.medido == e / m_p
        print(f"{p.nome}: programa {p.programa!r} · medido {p.medido!r} · razão {p.razao!r} · "
              f"impresso/medido {p.razao_impresso!r}")
        assert p.dentro == (0.5 <= p.programa / p.medido <= 2.0)
    caso = Caso.de_dict(next(c for c in DADOS["validacao"] if c["nome"] == "E-1")["caso"])
    assert pontos[0].programa == calcular(caso).e_lm_mm_ton
    # o resultado medido nesta sessão: 13 de 17 dentro; fora: E-2 (2.12), E-3 (2.09), E-4 casos 7 (0.42) e 8 (0.47)
    assert [p.nome for p in pontos if not p.dentro] == ["E-2", "E-3", "E-4_7", "E-4_8"]


def test_acervo_completo():
    """O acervo tem o que as réguas prometem: 6 casos de validação, os 12 da E-4 e um canônico por componente."""
    from core.dnv.caso import COMPONENTES

    assert len(DADOS["validacao"]) == 6
    assert [linha[0] for linha in DADOS["tabela_e4"]["linhas"]] == list(range(1, 13))
    cobertos = {Caso.de_dict(c["caso"]).componente for c in DADOS["canonicos"]}
    assert cobertos == set(COMPONENTES), set(COMPONENTES) - cobertos
