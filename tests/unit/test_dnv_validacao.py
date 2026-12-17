"""O ORÁCULO: os casos de validação da DNV-RP-O501 — o exemplo da secção 4.7 e o Apêndice E (Tabelas E-1, E-2,
E-3, E-4 com os 12 casos, E-5) —, lidos do acervo (tests/baselines/fixture/casos_dnv.json) e rodados pelo
executor, o mesmo caminho da tela.

Dois critérios, do próprio acervo:
  arredondado — o número do programa, arredondado às casas que a norma imprime, é o número impresso;
  desvio      — |programa / impresso − 1| ≤ limite: o desvio MEDIDO de um caso em que a norma não dá todas as
                entradas (docs/MAPA_DEBITOS.md). Não é fator de ajuste: nada no modelo depende dele.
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


def test_acervo_completo():
    """O acervo tem o que as réguas prometem: 6 casos de validação, os 12 da E-4 e um canônico por componente."""
    from core.dnv.caso import COMPONENTES

    assert len(DADOS["validacao"]) == 6
    assert [linha[0] for linha in DADOS["tabela_e4"]["linhas"]] == list(range(1, 13))
    cobertos = {Caso.de_dict(c["caso"]).componente for c in DADOS["canonicos"]}
    assert cobertos == set(COMPONENTES), set(COMPONENTES) - cobertos
