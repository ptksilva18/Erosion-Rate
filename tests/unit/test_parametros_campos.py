"""O que se guarda dos campos do CFD na análise (core/parametros_campos.py): a leitura estrita, e o arquivo de antes igual."""
from __future__ import annotations

import json
from dataclasses import replace

import pytest

from core import analises as an
from core import parametros_campos as pc
from core.cfd.caso_cfd import CasoCFD
from core.equacoes.equacao import Equacao
from core.geometria.faixa import FaixaPedida
from core.projeto import Projeto, carregar, salvar


def test_leitura_estrita():
    assert pc.validar({}) == pc.validar({"faixas": {}}) == {}
    lidos = pc.validar({"faixas": {"campo_pressao": {"minimo": 1, "maximo": 2.5}, "campo_tensao": {"logaritmica": True},
                                   "campo_secao": {"logaritmica": False}, "campo_velocidade": {"minimo": None}}})
    assert lidos == {"faixas": {"campo_pressao": {"minimo": 1.0, "maximo": 2.5}, "campo_tensao": {"logaritmica": True}}}
    assert type(lidos["faixas"]["campo_pressao"]["minimo"]) is float
    for errado, campo in (([], "campos"), ({"cores": {}}, "campos.cores"), ({"faixas": []}, "campos.faixas"), ({"faixas": {"": {}}}, "campos.faixas."),
                          ({"faixas": {"x" * 65: {}}}, "campos.faixas." + "x" * 65), ({"faixas": {"a": 3}}, "campos.faixas.a")):
        with pytest.raises(ValueError) as e:
            pc.validar(errado)
        assert e.value.args == (campo,), errado
    for faixa, onde in (({"meio": 1.0}, ""), ({"minimo": "1"}, ".minimo"), ({"minimo": True}, ".minimo"), ({"maximo": float("nan")}, ".maximo"),
                        ({"maximo": float("inf")}, ".maximo"), ({"logaritmica": 1}, ".logaritmica"), ({"minimo": 2.0, "maximo": 2.0}, ".maximo"),
                        ({"minimo": 0.0, "logaritmica": True}, ".minimo"), ({"maximo": -1.0, "logaritmica": True}, ".maximo")):
        with pytest.raises(ValueError) as e:
            pc.validar({"faixas": {"a": faixa}})
        assert e.value.args == ("campos.faixas.a" + onde,), faixa


def test_por_e_tirar():
    pedida = FaixaPedida(minimo=-1.0, maximo=4.0)
    um = pc.com_faixa({}, "campo_pressao", pedida)
    assert pc.faixa_de(um, "campo_pressao") == pedida and pc.faixa_de(um, "campo_tensao") == FaixaPedida() == pc.faixa_de({}, "campo_pressao")
    dois = pc.com_faixa(um, "campo_tensao", FaixaPedida(logaritmica=True))
    assert um == {"faixas": {"campo_pressao": {"minimo": -1.0, "maximo": 4.0}}} and len(dois["faixas"]) == 2          # o de antes não muda
    assert pc.com_faixa(pc.com_faixa(dois, "campo_pressao", FaixaPedida()), "campo_tensao", FaixaPedida()) == {}


def test_a_analise_leva_os_campos_e_o_arquivo_de_antes_fica_igual(tmp_path):
    sem, com = an.nova("cfd", CasoCFD().para_dict()), an.nova("cfd", CasoCFD().para_dict())
    com.campos = {"faixas": {"campo_pressao": {"maximo": 4.0}}}
    assert "campos" not in sem.para_dict() and com.para_dict()["campos"] == com.campos
    caminho = tmp_path / "p.erate"
    salvar(Projeto(analises=[sem, com]), caminho)
    assert caminho.read_text(encoding="utf-8").count('"campos"') == 1
    assert [a.campos for a in carregar(caminho).analises] == [{}, com.campos]
    bruto = json.loads(caminho.read_text(encoding="utf-8"))
    bruto["analises"][1]["campos"]["faixas"]["campo_pressao"]["maximo"] = "muito"
    caminho.write_text(json.dumps(bruto), encoding="utf-8")
    with pytest.raises(ValueError, match="campos"):
        carregar(caminho)


# ---- as equações -----------------------------------------------------------------------------------------------------------------------------------
UMA, OUTRA = Equacao("Pressão dinâmica", "0.5*rho*u.mag^2", "kPa"), Equacao("Vorticidade", "curl(u).mag")


def test_as_equacoes_leem_se_e_gravam_se():
    assert pc.validar({"equacoes": []}) == {} and pc.equacoes_de({}) == ()
    escritas = [{"nome": UMA.nome, "expressao": UMA.expressao, "unidade": "kPa"}, {"nome": OUTRA.nome, "expressao": OUTRA.expressao}]
    lidos = pc.validar({"equacoes": [escritas[0], {**escritas[1], "unidade": ""}]})
    assert lidos == {"equacoes": escritas} and pc.equacoes_de(lidos) == (UMA, OUTRA)
    # uma que esta versão não entende fica como está
    estranha = {"nome": "de amanhã", "expressao": "q_novo +"}
    assert pc.validar({"equacoes": [estranha]}) == {"equacoes": [estranha]}
    for errada, campo in (({}, "campos.equacoes"), ([{"nome": "a"}], "campos.equacoes.0"), ([escritas[0], escritas[0]], "campos.equacoes.1.nome"),
                          ([{"nome": "a", "expressao": 3}], "campos.equacoes.0.expressao")):
        with pytest.raises(ValueError) as e:
            pc.validar({"equacoes": errada})
        assert e.value.args == (campo,), errada


def test_a_faixa_de_cores_vai_com_a_equacao():
    """Quem muda de nome leva a faixa dos seus desenhos, duas que trocam de nome trocam as faixas, e a de uma apagada não fica."""
    faixa, dela, campo = FaixaPedida(minimo=1.0), pc.do_desenho("corte", UMA.nome), FaixaPedida(maximo=3.0)
    campos = pc.com_faixa(pc.com_equacoes({}, (UMA, OUTRA), {}), dela, faixa)
    campos = pc.com_faixa(pc.com_faixa(campos, "campo_pressao", campo), pc.do_desenho("parede", OUTRA.nome), campo)
    assert dela == "equacao_corte:Pressão dinâmica"
    ficaram = {UMA.nome: UMA.nome, OUTRA.nome: OUTRA.nome}
    assert pc.com_equacoes(campos, (UMA, OUTRA), ficaram) == campos
    nova = replace(UMA, nome="q")
    trocado = pc.com_equacoes(campos, (nova, OUTRA), {"q": UMA.nome, OUTRA.nome: OUTRA.nome})
    assert pc.equacoes_de(trocado) == (nova, OUTRA) and set(trocado["faixas"]) == {"equacao_corte:q", "campo_pressao", "equacao_parede:Vorticidade"}
    assert pc.faixa_de(trocado, "equacao_corte:q") == faixa
    trocadas = pc.com_equacoes(campos, (replace(UMA, nome=OUTRA.nome), replace(OUTRA, nome=UMA.nome)), {OUTRA.nome: UMA.nome, UMA.nome: OUTRA.nome})
    assert set(trocadas["faixas"]) == {"equacao_corte:Vorticidade", "campo_pressao", "equacao_parede:Pressão dinâmica"}
    # apagada e escrita de novo com o mesmo nome, é outra
    assert set(pc.com_equacoes(campos, (UMA, OUTRA), {OUTRA.nome: OUTRA.nome})["faixas"]) == {"campo_pressao", "equacao_parede:Vorticidade"}
    assert pc.com_equacoes(campos, (), {}) == {"faixas": {"campo_pressao": {"maximo": 3.0}}} and "equacoes" in campos
