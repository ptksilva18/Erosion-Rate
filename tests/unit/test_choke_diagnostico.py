"""A análise «diagnóstico de falha de choke» (core/dnv/choke_diagnostico.py): a matriz da Tabela 4-4 transcrita AQUI pelas
COLUNAS da tabela (o sintoma → os números das causas, lidos na página renderizada), independente do módulo, que a guarda
pelas linhas; a ordem das causas apontadas; os avisos e as entradas recusadas."""
from __future__ import annotations

import pytest

from core.dnv import choke_diagnostico as cd
from core.dnv.avisos import ErroEntrada

# a Tabela 4-4 por coluna: o número da causa na ordem das linhas; o negativo é a marca entre parênteses
COLUNAS = {"nao_abre": [1, 2, 8, 9, 10], "nao_fecha": [1, 2, 4, 9], "vazao_fechado": [2, -5, 6, 9, 10],
           "vazao_menor": [7], "vazao_maior": [2, 5, 6, 9], "vazamento": [3, 6]}
ORDEM = ("acionamento", "colapso_gaiola", "erosao_corpo", "objeto_preso", "erosao_furos", "erosao_sede",
         "entupimento_gaiola", "entupimento_equilibrio", "fratura_fragil", "areia_vedacoes")


def _calcula(*sintomas):
    return cd.calcular(cd.validar({"sintomas": list(sintomas)}))


def _nomes(res):
    return [a.causa.chave for a in res.causas]


def test_a_matriz_e_a_da_tabela():
    assert tuple(c.chave for c in cd.CAUSAS) == ORDEM and tuple(COLUNAS) == cd.SINTOMAS
    for sintoma, numeros in COLUNAS.items():
        do_modulo = [i if c.sintomas[sintoma] == cd.CERTA else -i for i, c in enumerate(cd.CAUSAS, start=1)
                     if sintoma in c.sintomas]
        assert do_modulo == numeros, sintoma


@pytest.mark.parametrize("sintoma", cd.SINTOMAS)
def test_um_sintoma_so(sintoma):
    """As causas de uma coluna, as marcas certas antes da possível, na ordem da tabela."""
    res = _calcula(sintoma)
    numeros = [n for n in COLUNAS[sintoma] if n > 0] + [-n for n in COLUNAS[sintoma] if n < 0]
    assert _nomes(res) == [ORDEM[n - 1] for n in numeros] and res.avisos == []
    assert all(a.explica_tudo and a.explicados == (sintoma,) for a in res.causas)


def test_a_ordem_pela_quantidade_de_sintomas():
    res = _calcula("vazamento", "vazao_fechado", "vazao_maior")    # a ordem marcada não importa
    assert res.sintomas == ("vazao_fechado", "vazao_maior", "vazamento")
    # 3: erosão da sede; 2 certas: colapso e fratura; 2 com uma possível: erosão dos furos; 1: corpo e vedações
    assert _nomes(res) == ["erosao_sede", "colapso_gaiola", "fratura_fragil", "erosao_furos", "erosao_corpo",
                           "areia_vedacoes"]
    colapso = res.causas[1]
    assert colapso.explicados == ("vazao_fechado", "vazao_maior") and colapso.nao_explicados == ("vazamento",)
    assert colapso.a_conferir == ("nao_abre", "nao_fecha") and not colapso.explica_tudo
    assert (res.causas[3].certos, colapso.certos) == (1, 2) and res.avisos == []


def test_nenhuma_causa_sozinha_explica_tudo():
    res = _calcula("nao_fecha", "vazamento")
    assert [a.chave for a in res.avisos] == ["aviso.diagnostico.nenhuma_explica_todos"]
    res = _calcula("vazao_menor", "vazao_maior")
    assert [a.chave for a in res.avisos] == ["aviso.diagnostico.vazoes_opostas",
                                             "aviso.diagnostico.nenhuma_explica_todos"]


def test_as_origens_de_cada_causa():
    sem = [c.chave for c in cd.CAUSAS if not c.origens]
    assert sem == ["acionamento", "areia_vedacoes"]                 # as duas linhas sem «root cause» na tabela
    por_chave = {c.chave: c.origens for c in cd.CAUSAS}
    assert por_chave["erosao_furos"] == por_chave["erosao_sede"] and len(por_chave["erosao_sede"]) == 5
    assert por_chave["entupimento_gaiola"] == ("furos_pequenos",)
    assert por_chave["objeto_preso"] == ("furos_pequenos", "limpeza_poco")    # a limpeza está no título da causa


@pytest.mark.parametrize("bruto,chave", [({}, "erro.analise.campo_faltando"),
                                         ({"sintomas": ["ruido"]}, "erro.analise.opcao"),
                                         ({"sintomas": "nao_abre"}, "erro.analise.opcao"),
                                         ({"sintomas": ["nao_abre", "nao_abre"]}, "erro.analise.opcao_repetida")])
def test_entradas_recusadas(bruto, chave):
    with pytest.raises(ErroEntrada) as erro:
        cd.validar(bruto)
    assert erro.value.chave == chave


def test_sem_sintoma_nao_ha_diagnostico():
    with pytest.raises(ErroEntrada) as erro:
        _calcula()
    assert erro.value.chave == "erro.diagnostico.sem_sintoma"
