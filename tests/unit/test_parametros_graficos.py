"""Os parâmetros da aba Charts guardados na análise (GRAF-PARAMETROS-PROJETO, D-2026-12-19-7): a leitura estrita do
arquivo (core/parametros_graficos.py), a análise que os leva (sem a chave quando vazios: o arquivo de antes igual) e,
PELA TELA, o gesto do usuário que os guarda, a volta deles ao trocar de análise, depois de recalcular e ao abrir o
arquivo, o gráfico desenhado com eles, e os guardados que não valem para o caso ficando nos valores iniciais."""
from __future__ import annotations

import dataclasses
import json
from pathlib import Path

import pytest

from core import analises as an
from core import parametros_graficos as pg
from core.dnv import sensibilidade
from core.dnv.caso import Caso
from core.projeto import Projeto, carregar, salvar

ACERVO = Path(__file__).resolve().parents[1] / "baselines" / "fixture" / "casos_dnv.json"
EXEMPLO = Caso.de_dict(next(c for c in json.loads(ACERVO.read_text(encoding="utf-8"))["validacao"]
                            if c["nome"] == "secao_4_7_exemplo")["caso"])
GUARDADOS = {"campo": "v_gs", "inicio": 1.0, "fim": 30.0, "saida": "e_lm_mm_ton", "n": 30, "espessura_mm": 0.5,
             "horizonte_anos": 400.0}


# ---- o domínio --------------------------------------------------------------------------------------------------
def test_leitura_estrita():
    assert pg.validar({}) == {}
    lidos = pg.validar({"campo": "v_gs", "inicio": 1, "fim": 30, "saida": "e_mm", "n": 30, "espessura_mm": 3,
                        "horizonte_anos": 25})
    assert lidos == {"campo": "v_gs", "inicio": 1.0, "fim": 30.0, "saida": "e_mm", "n": 30, "espessura_mm": 3.0,
                     "horizonte_anos": 25.0}
    assert all(type(lidos[c]) is float for c in ("inicio", "fim", "espessura_mm", "horizonte_anos"))
    assert type(lidos["n"]) is int
    assert pg.validar({"inicio": -2.5}) == {"inicio": -2.5}   # a faixa pode ser negativa (a caixa do campo diz)
    for errado, campo in (([], "graficos"), ({"tipo": "vida"}, "graficos.tipo"), ({"campo": ""}, "graficos.campo"),
                          ({"campo": 3}, "graficos.campo"), ({"saida": "x" * 65}, "graficos.saida"),
                          ({"n": 3.0}, "graficos.n"), ({"n": True}, "graficos.n"),
                          ({"inicio": float("nan")}, "graficos.inicio"), ({"fim": "1"}, "graficos.fim"),
                          ({"fim": False}, "graficos.fim"), ({"espessura_mm": 0.0}, "graficos.espessura_mm"),
                          ({"horizonte_anos": -1.0}, "graficos.horizonte_anos"),
                          ({"horizonte_anos": float("inf")}, "graficos.horizonte_anos")):
        with pytest.raises(ValueError) as e:
            pg.validar(errado)
        assert e.value.args == (campo,), errado


def test_analise_leva_os_parametros_e_o_arquivo_de_antes_fica_igual(tmp_path):
    sem = an.nova(an.TIPO_EROSAO, EXEMPLO.para_dict())
    assert "graficos" not in sem.para_dict()
    com = an.nova(an.TIPO_EROSAO, EXEMPLO.para_dict())
    com.graficos = dict(GUARDADOS)
    assert com.para_dict()["graficos"] == GUARDADOS
    caminho = tmp_path / "p.json"
    salvar(Projeto(analises=[sem, com]), caminho)
    texto = caminho.read_text(encoding="utf-8")
    assert texto.count('"graficos"') == 1
    lido = carregar(caminho)
    assert [a.graficos for a in lido.analises] == [{}, GUARDADOS]
    assert [a.para_dict() for a in lido.analises] == [sem.para_dict(), com.para_dict()]
    copia = an.duplicar(com)
    assert copia.graficos == GUARDADOS and copia.graficos is not com.graficos
    bruto = com.para_dict()
    bruto["graficos"] = {"n": "30"}
    with pytest.raises(ValueError) as e:
        an.Analise.de_dict(bruto)
    assert e.value.args == ("erro.projeto.analise", "graficos")


# ---- pela tela ----------------------------------------------------------------------------------------------------
def _calcular_pela_tela(janela, qapp, caso: Caso) -> an.Analise:
    janela.acao_erosao.trigger()
    qapp.processEvents()
    dialogo = janela.dialogo_aberto
    dialogo.preencher(caso)
    dialogo.botao_calcular.click()
    qapp.processEvents()
    dialogo.close()
    qapp.processEvents()
    return janela.analise(dialogo.id_analise)


def _controles(painel) -> dict:
    return {"campo": painel.campo.currentData(), "inicio": painel.inicio.value(), "fim": painel.fim.value(),
            "saida": painel.saida.currentData(), "n": painel.n.value(), "espessura_mm": painel.espessura.value(),
            "horizonte_anos": painel.horizonte.value()}


def _como_o_usuario(painel) -> None:
    painel.tipo.setCurrentIndex(painel.tipo.findData("sensibilidade"))
    painel.campo.setCurrentIndex(painel.campo.findData("v_gs"))
    painel.inicio.setValue(1.0)
    painel.fim.setValue(30.0)
    painel.n.setValue(30)
    painel.saida.setCurrentIndex(painel.saida.findData("e_lm_mm_ton"))
    painel.tipo.setCurrentIndex(painel.tipo.findData("vida"))
    painel.espessura.setValue(0.5)
    painel.horizonte.setValue(400.0)


def test_parametros_guardados_pela_tela(janela_principal, qapp, tmp_path):
    j = janela_principal
    painel = j.graficos
    a = _calcular_pela_tela(j, qapp, EXEMPLO)
    caminho = tmp_path / "graficos.json"
    assert j._gravar(caminho) and not j.alterado()
    iniciais = _controles(painel)
    print("iniciais:", iniciais)
    assert (iniciais["n"], iniciais["espessura_mm"], iniciais["horizonte_anos"]) == (101, 3.0, 25.0)
    assert a.graficos == {}                                  # o programa encheu os controles: nada guardado
    _como_o_usuario(painel)
    assert a.graficos == GUARDADOS and _controles(painel) == GUARDADOS
    assert j.alterado()                                      # o * do título: há o que salvar
    assert j.estado(a) == an.CALCULADA                       # o cálculo continua válido (fora das entradas)
    # recalcular não volta aos iniciais
    j.acao_recalcular.trigger()
    qapp.processEvents()
    assert _controles(painel) == GUARDADOS and a.graficos == GUARDADOS
    # outra análise: os iniciais dela, sem guardar nada; voltar à primeira traz os dela
    b = _calcular_pela_tela(j, qapp, dataclasses.replace(EXEMPLO, componente="reducao"))
    assert j.id_selecionado == b.id and b.graficos == {}
    assert (painel.n.value(), painel.espessura.value(), painel.horizonte.value()) == (101, 3.0, 25.0)
    j.selecionar(a.id)
    qapp.processEvents()
    assert _controles(painel) == GUARDADOS and b.graficos == {}
    # a troca de língua não guarda nem desguarda
    j.definir_idioma("pt")
    qapp.processEvents()
    j.definir_idioma("en")
    qapp.processEvents()
    assert a.graficos == GUARDADOS and b.graficos == {} and _controles(painel) == GUARDADOS
    # gravar, abrir: os parâmetros voltam, e o Draw usa a faixa guardada
    assert j._gravar(caminho)
    j.abrir_arquivo(caminho)
    qapp.processEvents()
    a_lida = j.analise(a.id)
    assert a_lida.graficos == GUARDADOS and j.analise(b.id).graficos == {}
    j.selecionar(a.id)
    qapp.processEvents()
    assert _controles(painel) == GUARDADOS and not j.alterado()
    painel.tipo.setCurrentIndex(painel.tipo.findData("sensibilidade"))
    painel.desenhar()
    curva = [linha for linha in painel.tela.figura.axes[0].get_lines() if linha.get_label()
             and not linha.get_label().startswith("_")][0]
    grade = sensibilidade.grade(1.0, 30.0, 30)
    assert list(curva.get_xdata()) == grade
    assert list(curva.get_ydata()) == [p.saida("e_lm_mm_ton") for p in sensibilidade.variar(EXEMPLO, "v_gs", grade)]
    assert not j.alterado()                                  # trocar o tipo e desenhar não muda o guardado


def test_guardados_que_nao_valem_ficam_nos_iniciais(janela_principal, qapp, tmp_path):
    """Um arquivo editado à mão: o campo que o componente não tem, a faixa ao contrário, os pontos e a espessura
    fora das caixas, a saída desconhecida — cada um fica no valor inicial; o horizonte, que vale, entra."""
    j = janela_principal
    analise = an.nova(an.TIPO_EROSAO, EXEMPLO.para_dict())
    analise.graficos = {"campo": "nao_existe", "inicio": 30.0, "fim": 1.0, "saida": "e_qualquer", "n": 5000,
                        "espessura_mm": 1.0e9, "horizonte_anos": 40.0}
    limpa = an.nova(an.TIPO_EROSAO, EXEMPLO.para_dict())   # o mesmo caso, nada guardado: os valores iniciais
    caminho = tmp_path / "invalidos.json"
    salvar(Projeto(analises=[analise, limpa]), caminho)
    j.abrir_arquivo(caminho)
    qapp.processEvents()
    painel = j.graficos
    j.selecionar(limpa.id)
    qapp.processEvents()
    iniciais = _controles(painel)
    j.selecionar(analise.id)
    qapp.processEvents()
    controles = _controles(painel)
    print("iniciais:", iniciais, "· com os inválidos:", controles)
    assert (iniciais["n"], iniciais["espessura_mm"], iniciais["horizonte_anos"]) == (101, 3.0, 25.0)
    assert controles == {**iniciais, "horizonte_anos": 40.0}
    assert j.analise(analise.id).graficos == analise.graficos and not j.alterado()   # nada reescrito ao abrir
    # um campo que vale com a faixa válida entra inteiro
    analise.graficos = {"campo": "v_gs", "inicio": 2.0, "fim": 3.0}
    salvar(Projeto(analises=[analise]), caminho)
    j.abrir_arquivo(caminho)
    qapp.processEvents()
    j.selecionar(analise.id)
    qapp.processEvents()
    assert (painel.campo.currentData(), painel.inicio.value(), painel.fim.value()) == ("v_gs", 2.0, 3.0)
