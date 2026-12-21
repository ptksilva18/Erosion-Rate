"""A análise «ajuste de K e n» (core/dnv/ensaio_ajuste.py) refeita AQUI à mão pelo Apêndice B.10, com as constantes
literais da Tabela 3-2 para o material de comparação. Tolerância relativa 1e-12."""
from __future__ import annotations

import math

import pytest

from core.dnv import ensaio_ajuste as ea
from core.dnv.angulo import f_ductil
from core.dnv.avisos import ErroEntrada

REL = 1e-12
U, E = (20.0, 50.0, 200.0), (4.0e-6, 5.0e-5, 1.9e-3)
K_ACO, N_ACO = 2.0e-9, 2.6     # Tabela 3-2, aços


def _bruto(us=U, es=E, material="aco_carbono"):
    return {"pontos": [{"u_p": u, "e": e} for u, e in zip(us, es)], "material": material}


def _chaves(avisos):
    return [a.chave for a in avisos]


def test_ajuste_refeito_a_mao():
    res = ea.calcular(ea.validar(_bruto()))
    n1 = math.log(5.0e-5 / 4.0e-6) / math.log(50.0 / 20.0)
    n2 = math.log(1.9e-3 / 5.0e-5) / math.log(200.0 / 50.0)
    n = (n1 + n2) / 2.0
    k = (4.0e-6 / 20.0 ** n + 5.0e-5 / 50.0 ** n + 1.9e-3 / 200.0 ** n) / 3.0
    print(f"n {res.n!r} · K {res.k!r}")
    assert math.isclose(res.n, n, rel_tol=REL) and math.isclose(res.k, k, rel_tol=REL)
    assert [p.u_p for p in res.pontos] == [20.0, 50.0, 200.0] and [p.e for p in res.pontos] == list(E)
    assert math.isclose(res.pontos[0].n_local, n1, rel_tol=REL)
    assert math.isclose(res.pontos[1].n_local, n2, rel_tol=REL) and res.pontos[2].n_local is None
    for p, u, e in zip(res.pontos, U, E):
        assert math.isclose(p.ajustada, k * u ** n, rel_tol=REL)
        assert math.isclose(p.referencia, K_ACO * u ** N_ACO, rel_tol=REL)
        assert math.isclose(p.razao, e / (k * u ** n), rel_tol=REL)
        assert math.isclose(p.razao_referencia, e / (K_ACO * u ** N_ACO), rel_tol=REL)
    assert res.avisos == []


def test_a_ordem_digitada_nao_muda_a_conta():
    """O n é a média das inclinações entre velocidades VIZINHAS: as linhas vão à conta em ordem crescente."""
    certo = ea.calcular(ea.validar(_bruto()))
    trocado = ea.calcular(ea.validar(_bruto((200.0, 20.0, 50.0), (1.9e-3, 4.0e-6, 5.0e-5))))
    assert (trocado.k, trocado.n, trocado.pontos) == (certo.k, certo.n, certo.pontos)


def test_ensaio_do_proprio_material_devolve_a_tabela():
    us = (20.0, 50.0, 200.0)
    res = ea.calcular(ea.validar(_bruto(us, [2.0e-9 * u ** 2.6 for u in us])))
    assert math.isclose(res.k, 2.0e-9, rel_tol=1e-11) and math.isclose(res.n, 2.6, rel_tol=REL)
    assert all(math.isclose(p.razao, 1.0, rel_tol=1e-11) and math.isclose(p.razao_referencia, 1.0, rel_tol=REL)
               for p in res.pontos)


def test_a_perda_a_90_graus_num_ductil():
    """O que a nota da janela diz: com as perdas a 90° (F = 0.6, Eq. 3.3 com sen α = 1) o n é o mesmo e o K, 40 % mais
    baixo. O máximo do F(α) dúctil fica perto de 35°."""
    certo = ea.calcular(ea.validar(_bruto()))
    a_90 = ea.calcular(ea.validar(_bruto(es=[0.6 * e for e in E])))
    assert math.isclose(a_90.n, certo.n, rel_tol=REL) and math.isclose(a_90.k, 0.6 * certo.k, rel_tol=1e-11)
    assert math.isclose(f_ductil(math.pi / 2.0), 0.6, rel_tol=1e-12)
    maior = max(range(1, 901), key=lambda i: f_ductil(math.radians(i / 10.0))) / 10.0
    assert 34.0 < maior < 36.0 and f_ductil(math.radians(maior)) > 0.997


def test_curvas_do_grafico():
    res = ea.calcular(ea.validar(_bruto()))
    linhas = ea.curvas(res, 5)
    us = [u for u, _, _ in linhas]
    assert us[0] == 20.0 and us[-1] == 200.0
    passo = (200.0 / 20.0) ** 0.25      # 5 pontos em progressão geométrica
    assert all(math.isclose(b / a, passo, rel_tol=REL) for a, b in zip(us, us[1:]))
    for u, ajustada, referencia in linhas:
        assert math.isclose(ajustada, res.k * u ** res.n, rel_tol=REL)
        assert math.isclose(referencia, K_ACO * u ** N_ACO, rel_tol=REL)


@pytest.mark.parametrize("us,es,chaves", [
    ((20.0, 50.0), (4.0e-6, 5.0e-5), ["aviso.ensaio.poucas_velocidades"]),
    ((20.0, 50.0, 200.0), (4.0e-6, 3.0e-6, 2.0e-6), ["aviso.ensaio.n_nao_positivo"]),
    ((20.0, 50.0, 200.0), (4.0e-3, 5.0e-2, 1.9), ["aviso.ensaio.perda_alta"]),     # mg/g digitado como kg/kg
])
def test_avisos(us, es, chaves):
    assert _chaves(ea.calcular(ea.validar(_bruto(us, es))).avisos) == chaves


@pytest.mark.parametrize("bruto,chave", [
    ({"pontos": []}, "erro.analise.campo_faltando"),
    ({**_bruto(), "extra": 1}, "erro.caso_chave_desconhecida"),
    ({"pontos": [{"u_p": 20.0}], "material": "aco_carbono"}, "erro.analise.campo_faltando"),
    (_bruto(es=(4.0e-6, math.nan, 1.0e-3)), "erro.nao_finito"),
    (_bruto(us=(20.0, True, 200.0)), "erro.nao_finito"),
    (_bruto(material="kryptonita"), "erro.material_desconhecido"),
])
def test_entradas_recusadas_na_leitura(bruto, chave):
    with pytest.raises(ErroEntrada) as erro:
        ea.validar(bruto)
    assert erro.value.chave == chave


@pytest.mark.parametrize("bruto,chave", [
    (_bruto((), ()), "erro.ensaio_poucos"),
    (_bruto((20.0,), (4.0e-6,)), "erro.ensaio_poucos"),
    (_bruto((20.0, 20.0), (4.0e-6, 5.0e-6)), "erro.ensaio_velocidades_repetidas"),
    (_bruto((0.0, 20.0), (4.0e-6, 5.0e-6)), "erro.nao_positivo"),
    (_bruto((10.0, 20.0), (0.0, 5.0e-6)), "erro.nao_positivo"),
    # duas velocidades quase iguais: a inclinação passa de 10^3 e U_p^n não cabe num float
    (_bruto((100.0, 100.0001), (1.0e-6, 1.0e-5)), "erro.ensaio_expoente"),
])
def test_entradas_recusadas_na_conta(bruto, chave):
    with pytest.raises(ErroEntrada) as erro:
        ea.calcular(ea.validar(bruto))
    assert erro.value.chave == chave


@pytest.mark.parametrize("bruto", [None, [], {"pontos": 3, "material": "aco_carbono"},
                                   {"pontos": [], "material": None}, {"pontos": [7], "material": "aco_carbono"}])
def test_tipo_errado(bruto):
    with pytest.raises(TypeError):
        ea.validar(bruto)
