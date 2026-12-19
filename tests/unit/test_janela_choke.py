"""A abertura mínima de choke PELA TELA (regra 3): a janela principal real abre Tools → Minimum choke opening…, o
gesto Calcular roda o domínio e a régua LÊ o que a tela mostra — a tabela do resultado, a faixa de operação, a
célula marcada na tabela de orientação e os avisos no painel Messages —, comparando o texto ao repr do número do
domínio. Também: a entrada impossível aparece na janela, V_c acima da tabela não dá abertura, a unidade da carga
acompanha a escolha, os campos alinham e a troca de língua muda a janela."""
from __future__ import annotations

import pytest
from PyQt6.QtCore import QPoint
from PyQt6.QtWidgets import QDoubleSpinBox

import idiomas
from core.dnv import choke_abertura
from gui.widgets.accessible_window import LARGURA_NUMERICA
from gui.widgets.celulas import exato
from gui.widgets.formatacao import textos_avisos


def _abrir(janela_principal, qapp):
    janela_principal.acao_choke.trigger()
    qapp.processEvents()
    dialogo = janela_principal.dialogo_aberto
    assert dialogo is not None and dialogo.isVisible()
    return dialogo


def _tabela(tabela) -> list[tuple[str, str]]:
    """O que a tela mostra (as casas decimais escolhidas, D-2026-12-19-4)."""
    return [(tabela.item(i, 0).text(), tabela.item(i, 1).text()) for i in range(tabela.rowCount())]


def _exata(tabela) -> list[tuple[str, str]]:
    """O valor exato de cada célula (a dica e o Copy)."""
    return [(exato(tabela.item(i, 0)), exato(tabela.item(i, 1))) for i in range(tabela.rowCount())]


@pytest.mark.parametrize("entradas", [
    (100.0, 40.0, 300.0, 200.0, 0.05, "g_s"),
    (50.0, 49.0, 800.0, 790.0, 5.0e-6, "kg_s"),
    (30.0, 20.0, 600.0, 400.0, 10.0, "ton_ano"),
])
def test_calcular_pela_tela(janela_principal, qapp, entradas):
    dialogo = _abrir(janela_principal, qapp)
    dialogo.preencher(*entradas)
    assert dialogo.ler() == dict(zip(("p1_bara", "p2_bara", "rho1_m", "rho2_m", "carga", "unidade"), entradas))
    dialogo.botao_calcular.click()
    qapp.processEvents()
    res = choke_abertura.calcular(*entradas)
    t = janela_principal.t
    lido = _tabela(dialogo.tabela)
    print(f"{entradas}: {lido}")
    assert lido == [(t("ui.chk.res.v_c"), t.numero(res.v_c)), (t("ui.chk.res.carga_g_s"), t.numero(res.carga_g_s)),
                    (t("ui.chk.res.abertura"), t.numero(res.abertura))]
    exatas = [(t("ui.chk.res.v_c"), repr(res.v_c)), (t("ui.chk.res.carga_g_s"), repr(res.carga_g_s)),
              (t("ui.chk.res.abertura"), repr(res.abertura))]
    assert _exata(dialogo.tabela) == exatas
    assert dialogo.faixa.text() == t("ui.chk.faixa", abertura=res.abertura)
    assert dialogo.faixa.toolTip() == t.exato()("ui.chk.faixa", abertura=res.abertura)
    assert dialogo.celula_marcada == (res.linha, res.coluna)
    assert dialogo.guia.item(res.linha, res.coluna).text() == f"{t.numero(res.abertura)} %"
    assert exato(dialogo.guia.item(res.linha, res.coluna)) == f"{res.abertura!r} %"
    assert dialogo.guia.item(res.linha, res.coluna).font().bold()
    # o cálculo virou uma análise do projeto, calculada e selecionada, com as entradas da tela
    analises = janela_principal.projeto.analises
    assert [(a.tipo, a.entradas) for a in analises] == [("choke_abertura", dialogo.ler())]
    analise = analises[0]
    assert janela_principal.id_selecionado == analise.id and janela_principal.estado(analise) == "calculada"
    nome = janela_principal.nome_analise(analise)
    mensagens = janela_principal.mensagens.mensagens
    assert [m.texto for m in mensagens if m.gravidade == "aviso"] == textos_avisos(res.avisos, t)
    assert (mensagens[-1].texto, mensagens[-1].origem, mensagens[-1].id_origem) == \
        (t("ui.log.calculado", nome=nome), nome, analise.id)
    # a aba Results e o Properties mostram os mesmos números, com o mesmo exato
    assert _tabela(janela_principal.resultados.tabela) == lido
    assert _exata(janela_principal.resultados.tabela) == exatas
    titulo = t("ui.prop.grupo.resultados")
    assert [(r, janela_principal.propriedades.valor(titulo, r)) for r, _ in lido] == lido
    assert [(r, janela_principal.propriedades.valor_exato(titulo, r)) for r, _ in lido] == exatas
    dialogo.close()


def test_valores_iniciais_a_mao(janela_principal, qapp):
    """Os valores iniciais da janela, com V_c refeita aqui com as constantes literais."""
    dialogo = _abrir(janela_principal, qapp)
    dialogo.botao_calcular.click()
    qapp.processEvents()
    assert _exata(dialogo.tabela)[0][1] == "219.08902300206645"  # (4·(100·10^5 − 40·10^5)/(300 + 200))^0.5
    assert _tabela(dialogo.tabela)[0][1] == "219.089"             # na tela, as 3 casas
    assert dialogo.celula_marcada == (1, 3)
    dialogo.close()


def test_acima_da_tabela_nao_da_abertura(janela_principal, qapp):
    dialogo = _abrir(janela_principal, qapp)
    dialogo.preencher(200.0, 1.0, 1.0, 1.0, 1.0, "g_s")
    dialogo.botao_calcular.click()
    qapp.processEvents()
    res = choke_abertura.calcular(200.0, 1.0, 1.0, 1.0, 1.0, "g_s")
    t = janela_principal.t
    assert res.abertura is None
    assert _exata(dialogo.tabela) == [(t("ui.chk.res.v_c"), repr(res.v_c)),
                                      (t("ui.chk.res.carga_g_s"), repr(res.carga_g_s))]
    assert _tabela(dialogo.tabela) == [(t("ui.chk.res.v_c"), t.numero(res.v_c)),
                                       (t("ui.chk.res.carga_g_s"), t.numero(res.carga_g_s))]
    assert dialogo.faixa.text() == t("ui.chk.fora")
    assert dialogo.celula_marcada is None
    painel = [m.texto for m in janela_principal.mensagens.mensagens if m.gravidade == "aviso"]
    assert painel == textos_avisos(res.avisos, t)
    # no Properties, a abertura diz que não há
    titulo = t("ui.prop.grupo.resultados")
    assert janela_principal.propriedades.valor(titulo, t("ui.chk.res.abertura")) == t("ui.chk.fora")
    dialogo.close()


def test_erro_de_entrada_aparece_na_janela(janela_principal, qapp):
    dialogo = _abrir(janela_principal, qapp)
    dialogo.botao_calcular.click()
    qapp.processEvents()
    dialogo.preencher(40.0, 100.0, 300.0, 200.0, 0.05, "g_s")  # P1 < P2
    dialogo.botao_calcular.click()
    qapp.processEvents()
    assert dialogo.resultado is None and dialogo.tabela.rowCount() == 0 and dialogo.celula_marcada is None
    assert dialogo.faixa.text() == ""
    assert dialogo.situacao.text() and "⟦" not in dialogo.situacao.text()
    # o erro também vai ao painel Messages, com a análise de origem; as entradas recusadas não foram guardadas
    analise = janela_principal.projeto.analises[0]
    ultima = janela_principal.mensagens.mensagens[-1]
    assert (ultima.gravidade, ultima.texto, ultima.id_origem) == ("erro", dialogo.situacao.text(), analise.id)
    assert analise.entradas["p1_bara"] == 100.0
    dialogo.close()


def test_entradas_guardadas_voltam_na_janela(janela_principal, qapp):
    """OK guarda as entradas na análise (a dívida CHOKE-PARAMETROS-PROJETO); Edit inputs… reabre com elas; Cancel
    numa análise nova não cria nada."""
    dialogo = _abrir(janela_principal, qapp)
    dialogo.reject()
    qapp.processEvents()
    assert janela_principal.projeto.analises == []
    dialogo = _abrir(janela_principal, qapp)
    entradas = (30.0, 20.0, 600.0, 400.0, 10.0, "ton_ano")
    dialogo.preencher(*entradas)
    dialogo.accept()
    qapp.processEvents()
    analise = janela_principal.projeto.analises[0]
    esperado = dict(zip(("p1_bara", "p2_bara", "rho1_m", "rho2_m", "carga", "unidade"), entradas))
    assert analise.entradas == esperado and janela_principal.estado(analise) == "nao_calculada"
    assert janela_principal.isWindowModified()
    janela_principal.acao_editar.trigger()
    qapp.processEvents()
    dialogo = janela_principal.dialogo_aberto
    assert dialogo.id_analise == analise.id and dialogo.ler() == esperado
    dialogo.close()
    janela_principal.acao_recalcular.trigger()
    qapp.processEvents()
    assert janela_principal.estado(analise) == "calculada"
    assert janela_principal.calculos[analise.id].resultado == choke_abertura.calcular(*entradas)


def test_unidade_da_carga_acompanha_a_escolha(janela_principal, qapp):
    dialogo = _abrir(janela_principal, qapp)
    t = janela_principal.t
    for chave in choke_abertura.UNIDADES_CARGA:
        dialogo.unidade.setCurrentIndex(dialogo.unidade.findData(chave))
        qapp.processEvents()
        assert dialogo.rotulo_unidade_carga.text() == t("unidade." + chave)
    dialogo.close()


def test_campos_alinhados(janela_principal, qapp):
    dialogo = _abrir(janela_principal, qapp)
    xs = {c.mapTo(dialogo, QPoint(0, 0)).x() for c in dialogo.findChildren(QDoubleSpinBox)}
    larguras = {c.width() for c in dialogo.findChildren(QDoubleSpinBox)}
    assert len(dialogo.findChildren(QDoubleSpinBox)) == 5
    assert len(xs) == 1, f"os campos começam em {len(xs)} colunas: {sorted(xs)}"
    assert larguras == {LARGURA_NUMERICA}
    dialogo.close()


def test_troca_de_lingua(janela_principal, qapp):
    for lingua in ("pt", "es", "en"):
        janela_principal.acoes_idioma[lingua].trigger()
        qapp.processEvents()
        tabela = idiomas.TEXTOS[lingua]
        assert janela_principal.acao_choke.text() == tabela["ui.acao.choke"]
        dialogo = _abrir(janela_principal, qapp)
        assert dialogo.windowTitle() == tabela["ui.chk.titulo"]
        texto = " ".join(dialogo.guia.horizontalHeaderItem(j).text() for j in range(dialogo.guia.columnCount()))
        assert "⟦" not in texto and "400.0" in texto
        dialogo.close()
