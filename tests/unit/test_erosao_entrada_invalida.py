"""Uma análise de EROSÃO com entradas que o programa não lê (um arquivo editado à mão) selecionada: as abas Model e
Charts dizem o MOTIVO, nas três línguas, e nunca «nenhuma análise de erosão selecionada» (o débito
DES-EROSAO-ENTRADA-INVALIDA, BUGS.md §30)."""
from __future__ import annotations

import json

import pytest

import idiomas
from core import analises as an
from core.dnv.caso import Caso
from gui.widgets.formatacao import texto_motivo


def _projeto(tmp_path, entradas) -> object:
    """O arquivo de um projeto com duas análises de erosão: a 1.ª com `entradas`, a 2.ª boa."""
    from core.projeto import Projeto, salvar

    boa = an.nova(an.TIPO_EROSAO, Caso().para_dict())
    ruim = an.nova(an.TIPO_EROSAO, Caso().para_dict())
    caminho = tmp_path / "editado.json"
    salvar(Projeto(analises=[ruim, boa]), caminho)
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    dados["analises"][0]["entradas"] = entradas
    caminho.write_text(json.dumps(dados), encoding="utf-8")
    return caminho


@pytest.mark.parametrize("entradas", [{"componente": "xyz"}, {"componente": "curva", "diametro": 0.1}],
                         ids=["componente", "campo"])
def test_as_abas_dizem_o_motivo(janela_principal, qapp, tmp_path, entradas):
    janela = janela_principal
    janela.abrir_arquivo(_projeto(tmp_path, entradas))
    qapp.processEvents()
    ruim, boa = janela.projeto.analises
    assert janela.id_selecionado == ruim.id and janela.estado(ruim) == an.ERRO_ENTRADA
    erro = an.erro_das_entradas(ruim)
    for lingua in idiomas.LINGUAS:
        janela.acoes_idioma[lingua].trigger()
        qapp.processEvents()
        t = janela.t
        motivo = texto_motivo(erro, t)
        titulo, grafico = janela.vista_modelo.titulo.text(), janela.graficos.situacao.text()
        print(f"{lingua}: Model «{titulo}» · Charts «{grafico}»")
        assert titulo == t("ui.des.erro", erro=motivo) and grafico == t("ui.graf.erro", erro=motivo)
        assert motivo and "⟦" not in motivo
    # o Draw não troca o motivo pelo convite de selecionar; a validação, que não depende do caso, desenha
    painel = janela.graficos
    painel.botao.click()
    assert painel.situacao.text() == grafico
    assert not janela.vista_modelo.botao_exportar.isEnabled() and janela.vista_modelo.legenda.rowCount() == 0
    painel.tipo.setCurrentIndex(painel.tipo.findData("validacao"))
    painel.botao.click()
    assert painel.validacao, "a validação não desenhou"
    # a outra análise mostra o desenho dela; sem análise selecionada, o convite volta
    janela.selecionar(boa.id)
    qapp.processEvents()
    assert janela.vista_modelo.desenho is not None and janela.graficos.caso is not None
    janela.selecionar(None)
    qapp.processEvents()
    assert janela.vista_modelo.titulo.text() == janela.t("ui.des.sem_caso")
    assert janela.graficos.situacao.text() == janela.t("ui.graf.sem_caso")
