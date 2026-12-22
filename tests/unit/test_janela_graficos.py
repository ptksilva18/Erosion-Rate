"""O desenho (aba Model) e os gráficos (aba Charts) PELA TELA (regra 3): a janela principal real calcula o caso pela
janela de erosão e a régua LÊ o que a tela mostra — as cotas e a legenda do desenho, os dados das linhas do
gráfico, o texto do ponto de operação — e compara ao repr dos números do domínio. Também: abrir um projeto desenha
o caso sem calcular, trocar de caso limpa o resultado anterior, a língua troca os textos, e a exportação grava os
três formatos."""
from __future__ import annotations

import dataclasses
import json
import math
from pathlib import Path

import pytest

from core.dnv import sensibilidade, vida
from core.dnv.caso import Caso
from core.dnv.executor import calcular
from core.geometria.desenho_componente import desenhar
from core.analises import TIPO_EROSAO, nova
from core.projeto import Projeto, salvar
from gui.widgets.celulas import exato

ACERVO = Path(__file__).resolve().parents[1] / "baselines" / "fixture" / "casos_dnv.json"
DADOS = json.loads(ACERVO.read_text(encoding="utf-8"))
EXEMPLO = Caso.de_dict(next(c for c in DADOS["validacao"] if c["nome"] == "secao_4_7_exemplo")["caso"])


def _calcular_pela_tela(janela, qapp, caso: Caso) -> None:
    janela.acao_erosao.trigger()
    qapp.processEvents()
    dialogo = janela.dialogo_aberto
    dialogo.preencher(caso)
    dialogo.botao_calcular.click()
    qapp.processEvents()
    dialogo.close()
    qapp.processEvents()


def _linhas(eixos):
    return [linha for linha in eixos.get_lines() if linha.get_label() and not linha.get_label().startswith("_")]


def test_desenho_da_curva_pela_tela(janela_principal, qapp):
    _calcular_pela_tela(janela_principal, qapp, EXEMPLO)
    vista = janela_principal.vista_modelo
    res = calcular(EXEMPLO)
    alfa = res.intermediarios["alpha_graus"].valor
    print(f"cotas na tela: {vista.textos_cotas}")
    t = janela_principal.t
    # na tela, as 3 casas (D-2026-12-19-4); na dica de cada texto, o repr
    assert f"α = {t.numero(alfa)} °" in vista.textos_cotas
    assert f"D = {t.numero(EXEMPLO.d)} m" in vista.textos_cotas
    assert f"R·D = {t.numero(EXEMPLO.r * EXEMPLO.d)} m" in vista.textos_cotas
    dicas = {item.toolTip() for item in vista.cena.items() if item.toolTip()}
    assert {f"α = {alfa!r} °", f"D = {EXEMPLO.d!r} m", f"R·D = {EXEMPLO.r * EXEMPLO.d!r} m"} <= dicas
    legenda = [(vista.legenda.item(i, 0).text(), vista.legenda.item(i, 1).text())
               for i in range(vista.legenda.rowCount())]
    legenda_exata = [(exato(vista.legenda.item(i, 0)), exato(vista.legenda.item(i, 1)))
                     for i in range(vista.legenda.rowCount())]
    assert legenda == [(t(item.chave), t.numero(item.valor)) for item in desenhar(EXEMPLO).legenda]
    assert legenda_exata == [(t(item.chave), repr(item.valor)) for item in desenhar(EXEMPLO).legenda]
    assert ("Impact angle α", repr(alfa)) in legenda_exata   # o mesmo α que a conta usou (Eq. 4.28)
    assert vista.cena.items() and vista.botao_exportar.isEnabled()


def test_sensibilidade_pela_tela(janela_principal, qapp):
    _calcular_pela_tela(janela_principal, qapp, EXEMPLO)
    painel = janela_principal.graficos
    painel.tipo.setCurrentIndex(painel.tipo.findData("sensibilidade"))
    painel.campo.setCurrentIndex(painel.campo.findData("v_gs"))
    painel.saida.setCurrentIndex(painel.saida.findData("e_lm_mm_ton"))
    painel.inicio.setValue(1.0)
    painel.fim.setValue(30.0)
    painel.n.setValue(30)
    painel.desenhar()
    qapp.processEvents()
    eixos = painel.tela.figura.axes[0]
    curva, ponto = _linhas(eixos)
    grade = sensibilidade.grade(1.0, 30.0, 30)
    esperado = [p.saida("e_lm_mm_ton") for p in sensibilidade.variar(EXEMPLO, "v_gs", grade)]
    assert list(curva.get_xdata()) == grade
    assert list(curva.get_ydata()) == esperado                     # ao bit, ponto a ponto
    base = calcular(EXEMPLO)
    assert list(ponto.get_xdata()) == [EXEMPLO.v_gs] and list(ponto.get_ydata()) == [base.e_lm_mm_ton]
    texto = painel.situacao.text()
    print(texto)
    assert "y = 0.014" in texto and f"x = {EXEMPLO.v_gs:.3f}" in texto    # as 3 casas na tela
    dica = painel.situacao.toolTip()                                      # o exato na dica
    assert f"y = {base.e_lm_mm_ton!r}" in dica and "0.014395967310546785" in dica


def test_sensibilidade_lacuna_quando_a_conta_recusa(janela_principal, qapp):
    caso = dataclasses.replace(EXEMPLO, v_ls=0.0)
    _calcular_pela_tela(janela_principal, qapp, caso)
    painel = janela_principal.graficos
    painel.tipo.setCurrentIndex(painel.tipo.findData("sensibilidade"))
    painel.campo.setCurrentIndex(painel.campo.findData("v_gs"))
    painel.inicio.setValue(0.0)
    painel.fim.setValue(10.0)
    painel.n.setValue(11)
    painel.desenhar()
    curva = _linhas(painel.tela.figura.axes[0])[0]
    assert math.isnan(curva.get_ydata()[0]) and not any(math.isnan(y) for y in curva.get_ydata()[1:])
    assert "1 of 11" in painel.situacao.text()


def test_sensibilidade_diz_os_pontos_fora_de_faixa(janela_principal, qapp):
    """Varrido até fora das velocidades do ensaio do material ou da Tabela 4-1, o gráfico diz quantos pontos são; dentro
    delas, nada (D-2026-12-22-1: a curva seguia sem dizer)."""
    t = janela_principal.t
    ensaiado = dataclasses.replace(EXEMPLO, material="usuario", mat_rho_t=7750.0, mat_k=2.1e-9, mat_n=2.5, mat_do_ensaio=True,
                                   mat_u_min=20.0, mat_u_max=200.0, v_ls=5.0)
    pontos = sensibilidade.variar(ensaiado, "v_gs", sensibilidade.grade(0.0, 30.0, 31))
    assert [p.x for p in pontos if p.fora_de_faixa] == [float(i) for i in range(15)]   # U_p = 5 + V_gs < 20 m/s
    recusado = sensibilidade.variar(dataclasses.replace(EXEMPLO, v_ls=0.0), "v_gs", [0.0])[0]
    assert recusado.resultado is None and not recusado.fora_de_faixa
    _calcular_pela_tela(janela_principal, qapp, EXEMPLO)
    painel = janela_principal.graficos
    painel.tipo.setCurrentIndex(painel.tipo.findData("sensibilidade"))
    painel.campo.setCurrentIndex(painel.campo.findData("d"))
    painel.inicio.setValue(0.5)
    painel.fim.setValue(1.5)
    painel.n.setValue(11)
    painel.desenhar()
    aviso = t("ui.graf.fora_de_faixa", n=5, total=11)   # D de 1.1 a 1.5 m, acima do 1 m da Tabela 4-1
    print(painel.situacao.text())
    assert aviso in painel.situacao.text() and "5 of 11" in aviso
    painel.fim.setValue(1.0)
    painel.desenhar()
    assert "outside a range" not in painel.situacao.text()


def test_vida_pela_tela(janela_principal, qapp):
    _calcular_pela_tela(janela_principal, qapp, EXEMPLO)
    painel = janela_principal.graficos
    painel.tipo.setCurrentIndex(painel.tipo.findData("vida"))
    painel.espessura.setValue(0.5)
    painel.horizonte.setValue(400.0)
    painel.desenhar()
    taxa = calcular(EXEMPLO).e_ly_mm_ano
    anos = vida.vida_anos(0.5, taxa)
    texto = painel.situacao.text()
    print(texto)
    t = janela_principal.t
    assert f"{t.numero(taxa)} mm/year" in texto and f"{t.numero(anos)} years" in texto
    dica = painel.situacao.toolTip()
    assert f"{taxa!r} mm/year" in dica and f"{anos!r} years" in dica
    curva, limite, linha_vida = _linhas(painel.tela.figura.axes[0])
    assert list(curva.get_ydata()) == [e for _, e in vida.curva_perda(taxa, 400.0)]
    assert list(linha_vida.get_xdata()) == [anos, anos]
    painel.horizonte.setValue(10.0)                               # a vida passa do período: sem a linha, com o texto
    painel.desenhar()
    assert len(_linhas(painel.tela.figura.axes[0])) == 2 and "beyond" in painel.situacao.text()


def test_f_alfa_pela_tela(janela_principal, qapp):
    _calcular_pela_tela(janela_principal, qapp, EXEMPLO)
    painel = janela_principal.graficos
    painel.tipo.setCurrentIndex(painel.tipo.findData("f_alfa"))
    painel.desenhar()
    res = calcular(EXEMPLO)
    curva, ponto = _linhas(painel.tela.figura.axes[0])
    assert list(ponto.get_xdata()) == [res.intermediarios["alpha_graus"].valor]
    assert list(ponto.get_ydata()) == [res.intermediarios["F_alpha"].valor]
    assert len(curva.get_xdata()) == 181
    te = dataclasses.replace(EXEMPLO, componente="te_cego")
    _calcular_pela_tela(janela_principal, qapp, te)
    painel.tipo.setCurrentIndex(painel.tipo.findData("f_alfa"))
    painel.desenhar()
    assert not _linhas(painel.tela.figura.axes[0]) and "does not use" in painel.situacao.text()


def test_validacao_pela_tela_sem_caso(janela_principal, qapp):
    """O gráfico do programa contra os ensaios medidos desenha SEM caso no projeto; a régua lê os dados das séries e
    o texto e compara ao repr do domínio (core.dnv.validacao)."""
    from core.dnv import validacao

    painel = janela_principal.graficos
    assert painel.caso is None
    painel.tipo.setCurrentIndex(painel.tipo.findData("validacao"))
    painel.botao.click()
    qapp.processEvents()
    pontos = validacao.pontos()
    t = janela_principal.t
    series = {linha.get_label(): linha for linha in _linhas(painel.tela.figura.axes[0])}
    assert list(series) == [t("ui.graf.val.igual"), t("ui.graf.val.fator"), t("ui.graf.val.impresso"),
                            t("ui.graf.val.programa")]
    programa, impresso = series[t("ui.graf.val.programa")], series[t("ui.graf.val.impresso")]
    assert list(programa.get_xdata()) == [p.medido for p in pontos]
    assert list(programa.get_ydata()) == [p.programa for p in pontos]
    assert list(impresso.get_ydata()) == [p.impresso for p in pontos]
    fator = series[t("ui.graf.val.fator")]
    assert [y / x for x, y in zip(fator.get_xdata(), fator.get_ydata())] == [2.0, 2.0]
    linhas = painel.situacao.text().splitlines()
    print("\n".join(linhas[:4]))
    assert linhas[0] == t("ui.graf.val.resumo", dentro=13, total=17, minimo=min(p.razao for p in pontos),
                          maximo=max(p.razao for p in pontos))
    e2 = next(p for p in pontos if p.nome == "E-2")
    assert linhas[2] == (t("ui.graf.val.linha", ensaio=t("ui.val.ensaio.E_2"), programa=e2.programa,
                           medido=e2.medido, razao=e2.razao, impresso=e2.impresso) + " " + t("ui.graf.val.fora"))
    assert f"{e2.razao:.3f}" in linhas[2] and "⟦" not in painel.situacao.text()
    assert f"{e2.razao!r}" in painel.situacao.toolTip().splitlines()[2]   # o exato na dica
    assert "DNV" not in painel.situacao.text()  # o nome da referência fica fora da tela (D-2026-12-18-2)
    # a língua troca e redesenha
    janela_principal.definir_idioma("pt")
    assert painel.situacao.text().splitlines()[0].startswith("13 de 17 ensaios")


def test_abrir_desenha_sem_calcular_e_troca_limpa(janela_principal, qapp, tmp_path):
    _calcular_pela_tela(janela_principal, qapp, EXEMPLO)
    assert janela_principal.resultados.tabela.rowCount() > 0
    outro = dataclasses.replace(EXEMPLO, componente="reducao")
    projeto = Projeto(analises=[nova(TIPO_EROSAO, outro.para_dict())])
    caminho = tmp_path / "p.json"
    salvar(projeto, caminho)
    janela_principal.abrir_arquivo(caminho)
    qapp.processEvents()
    assert janela_principal.vista_modelo.desenho.componente == "reducao"
    assert janela_principal.resultados.tabela.rowCount() == 0       # o resultado do caso anterior não fica
    assert janela_principal.ultimo_resultado is None
    assert not _linhas(janela_principal.graficos.tela.figura.axes[0])
    assert janela_principal.graficos.situacao.text() == "Press Draw to calculate and plot this case."
    # OK na janela da análise com o mesmo caso: o resultado fica; com outro caso, some (a análise desatualiza)
    _calcular_pela_tela(janela_principal, qapp, EXEMPLO)
    analise = janela_principal.selecionada()
    assert len(janela_principal.projeto.analises) == 2 and janela_principal.estado(analise) == "calculada"
    for caso, fica in ((EXEMPLO, True), (outro, False)):
        janela_principal.acao_editar.trigger()
        qapp.processEvents()
        dialogo = janela_principal.dialogo_aberto
        assert dialogo.id_analise == analise.id
        dialogo.preencher(caso)
        dialogo.accept()
        qapp.processEvents()
        assert (janela_principal.resultados.tabela.rowCount() > 0) is fica
        assert (janela_principal.ultimo_resultado is not None) is fica
        assert janela_principal.estado(analise) == ("calculada" if fica else "desatualizada")
    assert janela_principal.vista_modelo.desenho.componente == "reducao"


def test_lingua_troca_desenho_e_graficos(janela_principal, qapp):
    _calcular_pela_tela(janela_principal, qapp, EXEMPLO)
    janela_principal.definir_idioma("pt")
    qapp.processEvents()
    abas = [janela_principal.abas_centrais.tabText(i) for i in range(3)]
    assert abas == ["Modelo", "Resultados", "Gráficos"]
    assert janela_principal.vista_modelo.titulo.text() == "Curva — desenho cotado"
    eixos = janela_principal.graficos.tela.figura.axes[0]
    assert "[m/s]" in eixos.get_xlabel() and "Ponto de operação" in janela_principal.graficos.situacao.text()
    janela_principal.definir_idioma("es")
    assert janela_principal.graficos.botao.text() == "Dibujar"


@pytest.mark.parametrize("sufixo", [".png", ".svg", ".pdf"])
def test_exportar_desenho_e_grafico(janela_principal, qapp, tmp_path, sufixo):
    from gui.graficos.tela import exportar

    _calcular_pela_tela(janela_principal, qapp, EXEMPLO)
    desenho = tmp_path / f"desenho{sufixo}"
    janela_principal.vista_modelo.exportar(desenho)
    grafico = tmp_path / f"grafico{sufixo}"
    exportar(janela_principal.graficos.tela.figura, grafico)
    cabecalhos = {".png": b"\x89PNG", ".svg": b"<?xml", ".pdf": b"%PDF"}
    for arquivo in (desenho, grafico):
        conteudo = arquivo.read_bytes()
        print(f"{arquivo.name}: {len(conteudo)} bytes")
        assert len(conteudo) > 500 and conteudo.startswith(cabecalhos[sufixo]), arquivo
    with pytest.raises(ValueError):
        janela_principal.vista_modelo.exportar(tmp_path / "x.bmp")
    with pytest.raises(ValueError):
        exportar(janela_principal.graficos.tela.figura, tmp_path / "x.bmp")


def _texto_cabe(caixa) -> tuple[bool, str]:
    """O texto mais longo da lista cabe no campo de texto da caixa, e a caixa inteira cabe na coluna visível."""
    from PyQt6.QtCore import QPoint
    from PyQt6.QtWidgets import QStyle, QStyleOptionComboBox

    textos = [caixa.itemText(i) for i in range(caixa.count())]
    longo = max(textos, key=caixa.fontMetrics().horizontalAdvance)
    opcao = QStyleOptionComboBox()
    caixa.initStyleOption(opcao)
    campo = caixa.style().subControlRect(QStyle.ComplexControl.CC_ComboBox, opcao,
                                         QStyle.SubControl.SC_ComboBoxEditField, caixa).width()
    precisa = caixa.fontMetrics().horizontalAdvance(longo)
    painel = caixa.window().graficos
    direita = caixa.mapTo(painel.controles, QPoint(caixa.width(), 0)).x()
    visivel = painel.rolagem.viewport().width()
    medida = f"campo {campo} · texto {precisa} ({longo!r}) · borda direita {direita} · coluna {visivel}"
    return campo >= precisa and direita <= visivel, medida


def test_caixa_chart_lista_so_o_que_vale_para_a_selecao(janela_principal, qapp):
    """D-2026-12-19-3: a caixa Chart lista só os gráficos que funcionam com o que a árvore selecionou. Com uma
    análise de erosão (e sem nada), os quatro de caso; cada tipo de gráfico aparece em ao menos uma lista."""
    from gui.graficos.painel import POR_SELECAO, TIPOS
    assert {tipo for lista in POR_SELECAO.values() for tipo in lista} == set(TIPOS)
    painel = janela_principal.graficos
    assert [painel.tipo.itemData(i) for i in range(painel.tipo.count())] == list(POR_SELECAO["caso"])
    _calcular_pela_tela(janela_principal, qapp, EXEMPLO)
    assert [painel.tipo.itemData(i) for i in range(painel.tipo.count())] == \
        ["sensibilidade", "vida", "f_alfa", "validacao"]


def test_escolhas_nao_cortam_o_texto_em_nenhuma_lingua(janela_principal, qapp):
    """GRAF-ESCOLHA-CORTADA (BUGS.md §8): o dono viu «Sensibilidade a uma entrad…» na caixa «Gráfico» em pt. A
    régua troca a língua com o caso calculado e lê, em cada caixa da aba Charts, o campo de texto contra o item
    mais longo e a borda direita da caixa contra a largura visível da coluna."""
    _calcular_pela_tela(janela_principal, qapp, EXEMPLO)
    janela_principal.abas_centrais.setCurrentIndex(2)
    painel = janela_principal.graficos
    for lingua in ("en", "pt", "es", "en"):
        janela_principal.definir_idioma(lingua)
        for _ in range(3):  # a coluna segue os pedidos de layout na fila (RolagemVertical)
            qapp.processEvents()
        for nome in ("tipo", "campo", "saida"):
            caixa = getattr(painel, nome)
            assert caixa.count() > 0, f"{lingua} {nome}: a lista está vazia — a régua não mediria nada"
            cabe, medida = _texto_cabe(caixa)
            print(f"{lingua} {nome}: {medida}")
            assert cabe, f"{lingua} {nome}: {medida}"


def test_caixa_de_escolha_nao_encolhe_abaixo_do_texto(qapp):
    """A caixa de escolha mantém a largura do item mais longo num formulário mais estreito que ela: quem fica
    estreito é o formulário, nunca a caixa (o mínimo padrão do Qt, ~79 px, cortava o texto)."""
    from PyQt6.QtWidgets import QWidget

    from gui.widgets.accessible_window import LARGURA_NUMERICA, campo_escolha, formulario

    pai = QWidget()
    form = formulario()
    pai.setLayout(form)
    linha, caixa = campo_escolha(["a", "Perda de espessura relativa E_L,m [mm/ton]"])
    form.addRow("Rótulo", linha)
    pai.show()
    qapp.processEvents()
    pai.resize(120, 60)  # pede uma janela mais estreita que o rótulo e a caixa juntos
    qapp.processEvents()
    print(f"caixa {caixa.width()} · dica {caixa.sizeHint().width()} · janela {pai.width()} "
          f"(mínimo {pai.minimumSizeHint().width()})")
    assert pai.width() > 120, "a janela encolheu abaixo do formulário: a caixa não segura a largura dela"
    assert caixa.width() == caixa.sizeHint().width() >= LARGURA_NUMERICA
    assert caixa.minimumSizeHint() == caixa.sizeHint()
    caixa.clear()
    caixa.addItem("x")  # a lista curta: a caixa volta à largura dos numéricos, nunca abaixo dela
    assert caixa.sizeHint().width() == LARGURA_NUMERICA
    pai.close()


def test_caixa_de_escolha_mede_como_o_qt_sem_a_dica_guardada(qapp, monkeypatch):
    """BUGS.md §9: no Windows do dono a «Input varied», mostrada vazia e preenchida depois, ficou na dica da lista
    vazia. A caixa mede a largura ela mesma: (1) igual à de um combobox NOVO do Qt com os mesmos itens, para todas
    as listas de textos das três línguas; (2) certa mesmo com a dica do Qt presa na lista vazia (o que o dono viu)."""
    from PyQt6.QtCore import QSize
    from PyQt6.QtWidgets import QComboBox

    import idiomas
    from gui.widgets.accessible_window import LARGURA_NUMERICA, CaixaEscolha

    comparadas = 0
    for tabela in idiomas.TEXTOS.values():
        textos = list(tabela.values())
        for inicio in range(0, len(textos), 7):
            itens = textos[inicio:inicio + 7]
            caixa = CaixaEscolha()
            caixa.addItems(itens)
            novo = QComboBox()
            novo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
            novo.addItems(itens)
            assert caixa.sizeHint() == novo.sizeHint().expandedTo(QSize(LARGURA_NUMERICA, 0)), itens
            comparadas += 1
    print(f"{comparadas} listas com a mesma dica do Qt")
    assert comparadas > 100
    caixa = CaixaEscolha()
    caixa.show()
    qapp.processEvents()
    vazia = caixa.sizeHint()
    monkeypatch.setattr(QComboBox, "sizeHint", lambda self: vazia)  # a dica do Qt presa na lista vazia
    caixa.addItems(["x", "Gas–oil ratio [Sm³/Sm³]"])
    qapp.processEvents()
    precisa = caixa.fontMetrics().boundingRect("Gas–oil ratio [Sm³/Sm³]").width()
    print(f"vazia {vazia.width()} · preenchida {caixa.sizeHint().width()} · texto {precisa}")
    assert caixa.sizeHint().width() > precisa > vazia.width() - 30
    caixa.close()


def test_entrada_variada_preenchida_depois_de_mostrada_cabe(janela_principal, qapp):
    """O gesto do print do dono: a aba Charts aberta SEM caso (a «Input varied» vazia), depois um caso da galeria
    de choke em black oil e a razão gás-óleo escolhida; o texto inteiro cabe na caixa."""
    from core.dnv.caso import Caso

    janela_principal.abas_centrais.setCurrentIndex(2)
    qapp.processEvents()
    painel = janela_principal.graficos
    assert painel.campo.count() == 0
    _calcular_pela_tela(janela_principal, qapp, Caso(componente="choke_galeria", modo_fluido="black_oil"))
    painel.campo.setCurrentIndex(painel.campo.findData("gor"))
    for _ in range(3):
        qapp.processEvents()
    assert painel.campo.currentData() == "gor"
    cabe, medida = _texto_cabe(painel.campo)
    print(f"Input varied: {medida} · atual {painel.campo.currentText()!r}")
    assert cabe, medida
