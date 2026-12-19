"""A abertura mínima de choke nas abas Model e Charts (BUGS.md §24). Antes, com a análise de choke selecionada, as duas
abas caíam no caso vazio da erosão e diziam «nenhuma análise de erosão selecionada» — parecia que o desenho tinha
sumido. Agora: o corte esquemático e a vista 3D do choke de gaiola na Model, os dois gráficos da Figura 4-8 na
Charts, e um tipo sem desenho nem gráfico diz qual é.

A tela é conferida pela janela principal real (regra 3): a régua seleciona a análise na árvore e LÊ o título, a
legenda (o exato, na dica e no Copy), os textos do 3D e o texto abaixo de cada gráfico. O domínio, à mão, mora em
`test_choke_dominio.py`."""
from __future__ import annotations

from core import analises as an
from core.dnv import choke_abertura as ca
from core.projeto import Projeto, salvar
from gui.graficos.painel import POR_SELECAO
from gui.widgets import celulas
from tests.unit.test_arvore_projeto import CHOKE

FORA = {"p1_bara": 300.0, "p2_bara": 10.0, "rho1_m": 20.0, "rho2_m": 5.0, "carga": 2.0, "unidade": "ton_ano"}


# ---- pela tela ------------------------------------------------------------------------------------------------------
def _novo_choke(j, qapp, entradas: dict, calcular: bool = True) -> an.Analise:
    j.acao_choke.trigger()
    qapp.processEvents()
    dialogo = j.dialogo_aberto
    dialogo.preencher(**entradas)
    if calcular:
        dialogo.botao_calcular.click()
        dialogo.close()
    else:
        dialogo.accept()
    qapp.processEvents()
    return j.analise(dialogo.id_analise)


def _legenda(vista) -> list[tuple[str, str, str]]:
    """(a grandeza, o valor EXATO — a dica e o Copy —, a unidade) de cada linha."""
    return [(vista.legenda.item(i, 0).text(), celulas.exato(vista.legenda.item(i, 1)), vista.legenda.item(i, 2).text())
            for i in range(vista.legenda.rowCount())]


def test_model_e_charts_do_choke_pela_tela(janela_principal, qapp):
    j = janela_principal
    analise = _novo_choke(j, qapp, CHOKE)
    res = ca.calcular(**CHOKE)
    t = j.t
    vista = j.vista_modelo
    assert j.id_selecionado == analise.id
    # a Model: o corte, nunca «nenhuma análise de erosão selecionada»
    assert vista.titulo.text() == t("ui.des.titulo_choke") != t("ui.des.sem_caso")
    assert vista.escolha_desenho.isVisible() and vista.escolha_desenho.currentData() == "corte"
    assert not vista.em_3d() and vista.desenho is not None and vista.botao_exportar.isEnabled()
    legenda = _legenda(vista)
    print(legenda)
    assert legenda == [(t("des.leg.choke.p1"), "100.0", "bara"), (t("des.leg.choke.p2"), "40.0", "bara"),
                       (t("des.leg.choke.rho1"), "300.0", "kg/m³"), (t("des.leg.choke.rho2"), "200.0", "kg/m³"),
                       (t("des.leg.choke.carga"), "0.05", t("unidade.g_s")),
                       (t("des.leg.choke.v_c"), repr(res.v_c), "m/s"),
                       (t("des.leg.choke.carga_g_s"), repr(res.carga_g_s), t("unidade.g_s")),
                       (t("des.leg.choke.abertura"), repr(res.abertura), "%")]
    assert vista.legenda.item(5, 1).text() == t.numero(res.v_c)          # a tela com as casas escolhidas
    assert vista.notas.text() == "\n".join([t("des.nota.choke_esquema"), t("des.nota.choke_obturador")])
    textos = {item.text() for item in vista.cena.items() if hasattr(item, "text") and callable(item.text)}
    assert t("des.choke.entrada", p1=100.0) in textos and t("des.choke.saida", p2=40.0) in textos
    # a vista 3D (os dados que iriam ao OpenGL; a régua não tem tela de OpenGL)
    vista.escolha_desenho.setCurrentIndex(vista.escolha_desenho.findData("vista3d"))
    qapp.processEvents()
    assert vista.em_3d() and vista.cena3d.tipo == "choke"
    assert vista.titulo.text() == t("ui.des.titulo_choke_3d")
    dados = vista.vista3d.dados
    assert (vista.cena3d.rotulos[0].ponto, t("des.choke.entrada", p1=100.0)) in dados.textos
    assert len(dados.faces) == sum(len(p.malha.faces) for p in vista.cena3d.pecas) > 0
    # as notas da cena e a ajuda dos gestos do CHOKE (o «Fit view» volta ao choke inteiro, não «à linha inteira»)
    assert vista.notas.text().splitlines() == [t("des.nota.choke_esquema"), t("des.nota.choke_obturador"),
                                               t("des3d.nota.choke_corte"), t("ui.des3d.ajuda_choke")]
    assert t("ui.des3d.ajuda") not in vista.notas.text()
    # a Charts: os dois gráficos do choke e a validação; abre na abertura contra V_c, desenhada
    g = j.graficos
    assert [g.tipo.itemData(i) for i in range(g.tipo.count())] == list(POR_SELECAO["choke"])
    assert g.tipo.currentData() == "choke_abertura"
    exato = t.exato()
    linhas = g.situacao.toolTip().splitlines()
    print(linhas)
    assert linhas[0] == exato("ui.graf.choke.ponto", v_c=res.v_c, carga=res.carga_g_s)
    assert linhas[1] == exato("ui.chk.faixa", abertura=res.abertura)
    assert g.situacao.text() != t("ui.graf.sem_caso")
    eixos = g.tela.figura.axes[0]
    assert [tuple(l.get_xydata()[0]) for l in eixos.lines if l.get_marker() == "D"] == [(res.v_c, res.abertura)]
    g.tipo.setCurrentIndex(g.tipo.findData("choke_vc"))
    g.desenhar()
    linhas = g.situacao.toolTip().splitlines()
    print(linhas)
    assert linhas[0] == exato("ui.graf.choke.ponto_queda", dp=60.0, v_c=res.v_c)
    assert linhas[1:5] == [exato("ui.graf.choke.cruza", v=50.0, dp=3.125), exato("ui.graf.choke.cruza", v=100.0,
                                                                                    dp=12.5),
                           exato("ui.graf.choke.cruza", v=200.0, dp=50.0),
                           exato("ui.graf.choke.nao_cruza", v=400.0, dp=200.0, p1=100.0)]
    eixos = g.tela.figura.axes[0]
    assert [tuple(l.get_xydata()[0]) for l in eixos.lines if l.get_marker() == "D"] == [(60.0, res.v_c)]
    # voltar ao mesmo choke (recalculado) mantém o gráfico escolhido
    j.acao_recalcular.trigger()
    qapp.processEvents()
    assert g.tipo.currentData() == "choke_vc"


def test_choke_acima_da_tabela_e_sem_conta(janela_principal, qapp):
    j = janela_principal
    t = j.t
    _novo_choke(j, qapp, FORA)
    res = ca.calcular(**FORA)
    assert res.abertura is None
    vista, g = j.vista_modelo, j.graficos
    assert _legenda(vista)[-1] == (t("des.leg.choke.abertura"), t("des.leg.choke.fora"), "")
    assert g.situacao.toolTip().splitlines()[1] == t.exato()("ui.chk.fora")
    eixos = g.tela.figura.axes[0]
    assert not [l for l in eixos.lines if l.get_marker() == "D"]          # nenhum ponto fora da tabela
    assert [l.get_xdata()[0] for l in eixos.lines if l.get_linestyle() == "--"] == [res.v_c]
    # um choke ainda sem conta: o desenho com as entradas e a nota; o gráfico pede o cálculo
    _novo_choke(j, qapp, CHOKE, calcular=False)
    assert vista.titulo.text() == t("ui.des.titulo_choke")
    assert len(_legenda(vista)) == 5
    assert vista.notas.text().splitlines()[-1] == t("des.nota.choke_sem_conta")
    assert g.situacao.text() == t("ui.graf.sem_choke")


def test_tipo_sem_desenho_diz_qual_e(janela_principal, qapp, tmp_path):
    """Um tipo que esta versão não lê (guardado intacto): as abas dizem que ESTA análise não tem desenho nem
    gráfico, com o nome dela — nunca «nenhuma análise de erosão selecionada»."""
    j = janela_principal
    caminho = tmp_path / "p.json"
    salvar(Projeto(analises=[an.Analise(id="a1", tipo="cfd_malha_deformavel", nome="malha",
                                        entradas={"celulas": 10})]), caminho)
    j.abrir_arquivo(caminho)
    j.selecionar("a1")
    qapp.processEvents()
    t = j.t
    assert j.vista_modelo.titulo.text() == t("ui.des.sem_desenho_tipo", tipo="cfd_malha_deformavel")
    assert j.graficos.situacao.text() == t("ui.graf.sem_grafico_tipo", tipo="cfd_malha_deformavel")
    assert [j.graficos.tipo.itemData(i) for i in range(j.graficos.tipo.count())] == ["validacao"]
