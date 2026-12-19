"""O cálculo de erosão PELA TELA (regra 3): a janela principal real abre Tools → Erosion calculation…, a janela
recebe o caso do acervo, o gesto Calcular roda o domínio e a régua LÊ o que a tela mostra — a tabela da janela,
os resultados da janela principal e os avisos no painel Messages —, comparando o texto ao repr do número do
domínio. Também: a tela devolve o caso ao bit (preencher → ler), o caso vai ao projeto salvo e volta, os campos
alinham entre as abas, e a troca de língua muda a tela e fica gravada."""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from PyQt6.QtCore import QPoint
from PyQt6.QtWidgets import QDoubleSpinBox

import idiomas
from core.dnv.caso import Caso
from core.dnv.executor import calcular
from gui.widgets.accessible_window import LARGURA_NUMERICA
from gui.widgets.celulas import exato
from gui.widgets.formatacao import linhas_intermediarios, linhas_saidas, textos_avisos

ACERVO = Path(__file__).resolve().parents[1] / "baselines" / "fixture" / "casos_dnv.json"
DADOS = json.loads(ACERVO.read_text(encoding="utf-8"))
CASOS = [(c["nome"], c["caso"]) for c in DADOS["validacao"] + DADOS["canonicos"]]


def _abrir(janela_principal, qapp):
    janela_principal.acao_erosao.trigger()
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


@pytest.mark.parametrize("nome,bruto", CASOS, ids=[n for n, _ in CASOS])
def test_tela_devolve_o_caso_ao_bit(janela_principal, qapp, nome, bruto):
    caso = Caso.de_dict(bruto)
    dialogo = _abrir(janela_principal, qapp)
    dialogo.preencher(caso)
    lido = dialogo.ler_caso()
    diferentes = {k: (v, getattr(lido, k)) for k, v in caso.para_dict().items() if getattr(lido, k) != v
                  and not (k == "gf_valor" and caso.arranjo not in ("fora_do_plano", "personalizado"))}
    assert diferentes == {}, f"{nome}: a tela mudou o caso: {diferentes}"
    dialogo.close()


def test_calcular_pela_tela(janela_principal, qapp):
    item = next(c for c in DADOS["validacao"] if c["nome"] == "secao_4_7_exemplo")
    caso = Caso.de_dict(item["caso"])
    dialogo = _abrir(janela_principal, qapp)
    dialogo.preencher(caso)
    dialogo.botao_calcular.click()
    qapp.processEvents()
    res = calcular(caso)
    t = janela_principal.t
    linhas = linhas_saidas(res, t) + linhas_intermediarios(res, t)
    esperado = [(n, repr(v)) for n, v in linhas]
    lido = _exata(dialogo.tabela)
    print(f"tabela da janela: {len(lido)} linhas · 1.ª {lido[0]}")
    assert lido == esperado
    assert lido[0][1] == "0.014395967310546785"  # o E_L,m da secção 4.7, como o domínio o calcula (acervo)
    # na tela, as 3 casas (D-2026-12-19-4); o valor abaixo de 0.001 em notação científica
    assert _tabela(dialogo.tabela) == [(n, t.numero(v)) for n, v in linhas]
    assert _tabela(dialogo.tabela)[0][1] == "0.014"
    # a janela principal mostra as saídas na aba Results
    painel = janela_principal.resultados
    assert painel.variavel.count() == 2
    assert _exata(painel.tabela) == [(n, repr(v)) for n, v in linhas_saidas(res, t)]
    assert _tabela(painel.tabela) == [(n, t.numero(v)) for n, v in linhas_saidas(res, t)]
    # o caso calculado foi ao projeto: uma análise de erosão com as entradas da tela, calculada e selecionada
    analises = janela_principal.projeto.analises
    assert [(a.tipo, a.entradas) for a in analises] == [("erosao", caso.para_dict())]
    assert janela_principal.id_selecionado == analises[0].id == dialogo.id_analise
    assert janela_principal.estado(analises[0]) == "calculada"
    # o Properties mostra os mesmos resultados, com o exato na dica
    titulo = t("ui.prop.grupo.resultados")
    for nome, valor in linhas_saidas(res, t):
        assert janela_principal.propriedades.valor(titulo, nome) == t.numero(valor)
        assert janela_principal.propriedades.valor_exato(titulo, nome) == repr(valor)
    dialogo.close()


def test_avisos_vao_ao_painel_messages(janela_principal, qapp):
    linha = DADOS["tabela_e4"]["linhas"][0]
    v = dict(zip(DADOS["tabela_e4"]["colunas"], linha))
    caso = Caso.de_dict(dict(DADOS["tabela_e4"]["comum"], v_ls=v["v_ls"], v_gs=v["v_gs"], rho_l=v["rho_m"],
                             rho_g=v["rho_m"], mu_l=v["mu_m"], mu_g=v["mu_m"]))
    dialogo = _abrir(janela_principal, qapp)
    dialogo.preencher(caso)
    dialogo.botao_calcular.click()
    qapp.processEvents()
    textos = textos_avisos(calcular(caso).avisos, janela_principal.t)
    assert textos, "o caso escolhido não tem aviso — a régua não provaria nada"
    analise = janela_principal.projeto.analises[0]
    nome = janela_principal.nome_analise(analise)
    painel = [(m.origem, m.id_origem, m.texto) for m in janela_principal.mensagens.mensagens if m.gravidade == "aviso"]
    print(f"avisos no painel: {painel}")
    assert painel == [(nome, analise.id, x) for x in textos]
    assert str(len(textos)) in dialogo.situacao.text()
    # os mesmos avisos no Properties
    titulo = janela_principal.t("ui.prop.grupo.avisos")
    assert [janela_principal.propriedades.valor(titulo, f"{i}.") for i in range(1, len(textos) + 1)] == textos
    dialogo.close()


def test_erro_de_entrada_aparece_na_janela(janela_principal, qapp):
    dialogo = _abrir(janela_principal, qapp)
    dialogo.preencher(Caso(componente="reducao", d=0.1, d2=0.1))
    dialogo.botao_calcular.click()
    qapp.processEvents()
    assert dialogo.resultado is None and dialogo.tabela.rowCount() == 0
    assert dialogo.situacao.text() and "⟦" not in dialogo.situacao.text()
    dialogo.close()


def test_caso_vai_ao_arquivo_e_volta(janela_principal, qapp, tmp_path):
    caso = Caso.de_dict(next(c for c in DADOS["canonicos"] if c["nome"] == "curva_black_oil")["caso"])
    dialogo = _abrir(janela_principal, qapp)
    dialogo.preencher(caso)
    dialogo.botao_calcular.click()
    qapp.processEvents()
    antes = _tabela(dialogo.tabela)
    dialogo.close()
    caminho = tmp_path / "caso.json"
    janela_principal.caminho = caminho
    janela_principal.salvar_projeto()
    janela_principal.novo_projeto()
    janela_principal.abrir_arquivo(caminho)
    qapp.processEvents()
    # abrir não recalcula: a análise volta selecionada e «não calculada»; Edit inputs… abre a janela dela
    analise = janela_principal.projeto.analises[0]
    assert janela_principal.id_selecionado == analise.id and janela_principal.estado(analise) == "nao_calculada"
    janela_principal.acao_editar.trigger()
    qapp.processEvents()
    dialogo = janela_principal.dialogo_aberto
    assert dialogo.isVisible() and dialogo.id_analise == analise.id
    assert dialogo.ler_caso() == caso
    dialogo.botao_calcular.click()
    qapp.processEvents()
    assert _tabela(dialogo.tabela) == antes
    # o cálculo foi para a MESMA análise (nenhuma nova) e ela está calculada
    assert [a.id for a in janela_principal.projeto.analises] == [analise.id]
    assert janela_principal.estado(analise) == "calculada"
    dialogo.close()


def test_campos_alinhados_em_todas_as_abas(janela_principal, qapp):
    dialogo = _abrir(janela_principal, qapp)
    dialogo.preencher(Caso(componente="flexivel", t_fita_mm=1.0))
    xs, larguras, medidos = set(), set(), 0
    abas = dialogo.abas
    for i in range(abas.count()):
        abas.setCurrentIndex(i)
        qapp.processEvents()
        for caixa in abas.currentWidget().findChildren(QDoubleSpinBox):
            if caixa.isVisible():
                xs.add(caixa.mapTo(dialogo, QPoint(0, 0)).x())
                larguras.add(caixa.width())
                medidos += 1
    print(f"{medidos} campos visíveis · x distintos {sorted(xs)} · larguras {sorted(larguras)}")
    assert medidos >= 15, "a régua mediu poucos campos — não prova o alinhamento"
    assert len(xs) == 1, f"os campos começam em {len(xs)} colunas: {sorted(xs)}"
    assert larguras == {LARGURA_NUMERICA}
    dialogo.close()


def test_troca_de_lingua(janela_principal, qapp):
    menus = lambda: [a.text().replace("&", "") for a in janela_principal.menuBar().actions()]  # noqa: E731
    assert menus() == ["File", "Edit", "View", "Tools", "Help"]
    for lingua in ("pt", "es", "en"):
        janela_principal.acoes_idioma[lingua].trigger()
        qapp.processEvents()
        tabela = idiomas.TEXTOS[lingua]
        esperado = [tabela[k].replace("&", "") for k in ("ui.menu.arquivo", "ui.menu.editar", "ui.menu.exibir",
                                                         "ui.menu.ferramentas", "ui.menu.ajuda")]
        print(f"{lingua}: {menus()}")
        assert menus() == esperado
        assert janela_principal.configuracoes.value("idioma") == lingua
        dialogo = _abrir(janela_principal, qapp)
        assert dialogo.windowTitle() == tabela["ui.ero.titulo"]
        assert dialogo.abas.tabText(0) == tabela["ui.ero.aba.componente"]
        dialogo.close()


def test_lingua_gravada_volta_na_abertura(qapp, tmp_path):
    from PyQt6.QtCore import QSettings

    from gui.main import MainWindow

    ini = str(tmp_path / "config.ini")
    primeira = MainWindow(QSettings(ini, QSettings.Format.IniFormat))
    primeira.show()
    primeira.acoes_idioma["es"].trigger()
    qapp.processEvents()
    primeira.close()
    qapp.processEvents()
    segunda = MainWindow(QSettings(ini, QSettings.Format.IniFormat))
    segunda.show()
    qapp.processEvents()
    primeiro_menu = segunda.menuBar().actions()[0].text()
    print(f"menu na reabertura: {primeiro_menu!r}")
    assert segunda.t.lingua == "es" and primeiro_menu == idiomas.TEXTOS["es"]["ui.menu.arquivo"]
    segunda.close()
    for janela in (primeira, segunda):
        janela.deleteLater()
    qapp.processEvents()
