"""As análises do projeto (core/analises.py, D-2026-12-18-5): o registro de tipos, a validação das entradas
guardadas, o cálculo pelo registro (o MESMO número do domínio, ao bit), o estado de cada análise na sessão, a cadeia
(dependentes, ciclo) e a cópia."""
from __future__ import annotations

import math

import pytest

from core import analises as an
from core.dnv import choke_abertura, executor
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso

CHOKE = {"p1_bara": 100.0, "p2_bara": 40.0, "rho1_m": 300.0, "rho2_m": 200.0, "carga": 0.05, "unidade": "g_s"}


def _erosao(**campos) -> an.Analise:
    return an.nova(an.TIPO_EROSAO, Caso(**campos).para_dict())


def test_registro_tem_os_oito_tipos():
    """A rota (fase 3), o riser flexível (fase 4) e as quatro de 2026-12-21 (o ensaio de material, a areia pela
    sonda, a gestão de areia e o diagnóstico de choke) entraram como mais linhas do registro (D-2026-12-18-5, item
    1); com base, a rota, o riser, a sonda e a gestão."""
    assert set(an.TIPOS) == {an.TIPO_EROSAO, an.TIPO_CHOKE, an.TIPO_ROTA, an.TIPO_RISER, an.TIPO_ENSAIO,
                             an.TIPO_SONDA_INVERSA, an.TIPO_GESTAO, an.TIPO_DIAGNOSTICO} == \
        {"erosao", "choke_abertura", "rota", "riser", "ensaio_material", "sonda_inversa", "gestao_areia",
         "choke_diagnostico"}
    assert {k for k, tipo in an.TIPOS.items() if tipo.base} == {"rota", "riser", "sonda_inversa", "gestao_areia"}
    with pytest.raises(ValueError):
        an.nova("cfd", {})


def test_calculo_pelo_registro_e_o_do_dominio_ao_bit():
    """O registro não faz conta própria: o resultado é o do executor e o do choke_abertura, campo a campo."""
    caso = Caso(d=0.2)
    analise = an.nova(an.TIPO_EROSAO, caso.para_dict())
    calculo = an.calcular(analise, 1, {})
    direto = executor.calcular(caso)
    assert calculo.erro is None and calculo.versao == 1 and calculo.entradas == analise.entradas
    assert (calculo.resultado.e_lm_mm_ton, calculo.resultado.e_ly_mm_ano) == (direto.e_lm_mm_ton, direto.e_ly_mm_ano)
    assert calculo.resultado.intermediarios.keys() == direto.intermediarios.keys()
    assert all(calculo.resultado.intermediarios[k].valor == direto.intermediarios[k].valor
               for k in direto.intermediarios)
    choke = an.calcular(an.nova(an.TIPO_CHOKE, CHOKE), 2, {})
    direto_choke = choke_abertura.calcular(**CHOKE)
    assert (choke.resultado.v_c, choke.resultado.carga_g_s, choke.resultado.abertura) == \
        (direto_choke.v_c, direto_choke.carga_g_s, direto_choke.abertura)
    # V_c refeita à mão com as constantes literais: (4·(100·10^5 − 40·10^5)/(300 + 200))^0.5
    assert choke.resultado.v_c == math.sqrt(4.0 * (100.0e5 - 40.0e5) / (300.0 + 200.0))


@pytest.mark.parametrize("entradas,chave", [
    ({k: v for k, v in CHOKE.items() if k != "carga"}, "erro.analise.campo_faltando"),
    ({**CHOKE, "extra": 1}, "erro.caso_chave_desconhecida"),
    ({**CHOKE, "p1_bara": math.nan}, "erro.nao_finito"),
    ({**CHOKE, "p1_bara": math.inf}, "erro.nao_finito"),
    ({**CHOKE, "p1_bara": "100"}, "erro.nao_finito"),
    ({**CHOKE, "p1_bara": True}, "erro.nao_finito"),
    ({**CHOKE, "unidade": "lb_h"}, "erro.choke_unidade_desconhecida"),
])
def test_entradas_do_choke_recusadas(entradas, chave):
    analise = an.Analise(id="a", tipo=an.TIPO_CHOKE, entradas=entradas)
    erro = an.erro_das_entradas(analise)
    assert erro is not None and erro.chave == chave
    assert an.estado(analise, {}, {"a": analise}) == an.ERRO_ENTRADA


def test_entradas_de_tipo_errado_e_caso_invalido():
    lista = an.Analise(id="a", tipo=an.TIPO_EROSAO, entradas=[1, 2])
    assert an.erro_das_entradas(lista).chave == "erro.analise.entradas"
    calculo = an.calcular(lista, 1, {})
    assert calculo.resultado is None and calculo.erro.chave == "erro.analise.entradas"
    invalido = an.Analise(id="b", tipo=an.TIPO_EROSAO, entradas={"componente": "nao_existe"})
    assert isinstance(an.erro_das_entradas(invalido), ErroEntrada)
    assert an.estado(invalido, {}, {"b": invalido}) == an.ERRO_ENTRADA


def test_tipo_desconhecido():
    futuro = an.Analise(id="f", tipo="cfd_malha_deformavel", entradas={"celulas": 10})
    assert an.estado(futuro, {}, {"f": futuro}) == an.TIPO_DESCONHECIDO
    assert an.erro_das_entradas(futuro) is None
    with pytest.raises(KeyError):
        an.calcular(futuro, 1, {})


def test_estados_na_sessao():
    a = _erosao(d=0.2)
    por_id = {a.id: a}
    calculos: dict[str, an.Calculo] = {}
    assert an.estado(a, calculos, por_id) == an.NAO_CALCULADA
    calculos[a.id] = an.calcular(a, 1, calculos)
    assert an.estado(a, calculos, por_id) == an.CALCULADA
    a.entradas = Caso(d=0.3).para_dict()
    assert an.estado(a, calculos, por_id) == an.DESATUALIZADA
    a.entradas = Caso(d=0.2).para_dict()  # voltar às entradas do cálculo: vale de novo
    assert an.estado(a, calculos, por_id) == an.CALCULADA
    # o cálculo que o domínio recusa (P1 < P2) com as entradas atuais
    c = an.nova(an.TIPO_CHOKE, {**CHOKE, "p1_bara": 40.0, "p2_bara": 100.0})
    calculos[c.id] = an.calcular(c, 2, calculos)
    assert calculos[c.id].resultado is None and calculos[c.id].erro is not None
    assert an.estado(c, calculos, {c.id: c}) == an.ERRO_CALCULO


def test_dependencia_desatualiza_quem_esta_abaixo():
    """A cadeia: recalcular (ou mudar) a de cima deixa a de baixo desatualizada até ela ser recalculada."""
    cima = _erosao(d=0.2)
    baixo = _erosao(d=0.3)
    baixo.depende_de = [cima.id]
    por_id = {cima.id: cima, baixo.id: baixo}
    calculos: dict[str, an.Calculo] = {}
    calculos[baixo.id] = an.calcular(baixo, 1, calculos)
    assert an.estado(baixo, calculos, por_id) == an.DESATUALIZADA  # a de cima nunca foi calculada
    calculos[cima.id] = an.calcular(cima, 2, calculos)
    assert an.estado(baixo, calculos, por_id) == an.DESATUALIZADA  # calculada antes da de cima
    calculos[baixo.id] = an.calcular(baixo, 3, calculos)
    assert calculos[baixo.id].versoes_dependencias == {cima.id: 2}
    assert an.estado(baixo, calculos, por_id) == an.CALCULADA
    cima.entradas = Caso(d=0.25).para_dict()
    assert an.estado(baixo, calculos, por_id) == an.DESATUALIZADA  # a de cima mudou
    cima.entradas = Caso(d=0.2).para_dict()
    calculos[cima.id] = an.calcular(cima, 4, calculos)
    assert an.estado(baixo, calculos, por_id) == an.DESATUALIZADA  # a de cima foi recalculada


def test_cadeia_dependentes_e_ciclo():
    a, b, c, d = (an.Analise(id=x, tipo=an.TIPO_EROSAO, entradas={}) for x in "abcd")
    b.depende_de, c.depende_de = ["a"], ["b"]
    lista = [a, b, c, d]
    an.conferir_cadeia(lista)
    assert an.dependentes(lista, "a") == ["b", "c"] and an.dependentes(lista, "c") == [] \
        and an.dependentes(lista, "d") == []
    a.depende_de = ["c"]
    with pytest.raises(ValueError) as erro:
        an.conferir_cadeia(lista)
    assert erro.value.args[0] == "erro.projeto.ciclo"


def test_duplicar_e_ida_e_volta():
    original = _erosao(d=0.2)
    original.nome, original.extras = "minha", {"nota": [1]}
    copia = an.duplicar(original, {original.id})
    assert copia.id != original.id and copia.nome == "" and copia.entradas == original.entradas
    assert copia.entradas is not original.entradas and copia.extras == {"nota": [1]}
    assert an.Analise.de_dict(original.para_dict()) == original
    assert len(an.novo_id()) == 16
