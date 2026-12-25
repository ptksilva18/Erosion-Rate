"""O que se guarda dos campos do CFD na análise (core/parametros_campos.py): a leitura estrita, e o arquivo de antes igual."""
from __future__ import annotations

import json

import pytest

from core import analises as an
from core import parametros_campos as pc
from core.cfd.caso_cfd import CasoCFD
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
