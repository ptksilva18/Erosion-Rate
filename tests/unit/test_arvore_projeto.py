"""A árvore do projeto, o Properties e o Messages PELA TELA (D-2026-12-18-5): cada análise é uma linha da árvore,
com o nome e o estado, em cadeia; o menu Edit (e o de contexto) edita, recalcula, duplica, renomeia e apaga; o
Properties resume a análise selecionada com os números em repr; o Messages junta o registro, os avisos e os erros,
filtra, copia, exporta e, clicado, seleciona a análise de origem.

As perguntas modais (o nome, a confirmação de apagar) respondem-se pelos métodos isolados para isso."""
from __future__ import annotations

from datetime import datetime

import pytest
from PyQt6.QtWidgets import QApplication

from core import analises as an
from core.dnv import choke_abertura
from core.dnv.caso import Caso
from core.dnv.executor import calcular
from core.projeto import Projeto, salvar
from gui.widgets.mensagens import PainelMensagens

CHOKE = {"p1_bara": 100.0, "p2_bara": 40.0, "rho1_m": 300.0, "rho2_m": 200.0, "carga": 0.05, "unidade": "g_s"}


def _linhas(janela) -> list[tuple[str, str]]:
    raiz = janela.item_raiz
    return [(raiz.child(i).text(0), raiz.child(i).text(1)) for i in range(raiz.childCount())]


def _nova_erosao(janela, qapp, caso: Caso, calcular_: bool = True) -> an.Analise:
    janela.acao_erosao.trigger()
    qapp.processEvents()
    dialogo = janela.dialogo_aberto
    dialogo.preencher(caso)
    if calcular_:
        dialogo.botao_calcular.click()
        dialogo.close()
    else:
        dialogo.accept()
    qapp.processEvents()
    return janela.analise(dialogo.id_analise)


def test_uma_linha_por_analise_com_o_estado(janela_principal, qapp):
    j = janela_principal
    assert _linhas(j) == [] and j.item_raiz.text(0) == "Untitled"
    assert not any(a.isEnabled() for a in j.acoes_analise)
    a = _nova_erosao(j, qapp, Caso(d=0.2))
    b = _nova_erosao(j, qapp, Caso(componente="tubo_reto", d=0.1), calcular_=False)
    assert _linhas(j) == [("Erosion 1 — Pipe bend", "Calculated"), ("Erosion 2 — Smooth straight pipe", "Not calculated")]
    assert [x.id for x in j.projeto.analises] == [a.id, b.id] and j.id_selecionado == b.id
    assert j.windowTitle() == "Untitled[*] — Erosion Rate" and j.isWindowModified()
    # selecionar a raiz: o Properties mostra o projeto, sem botões
    j.selecionar(None)
    t = j.t
    assert j.propriedades.valor(t("ui.prop.grupo.projeto"), t("ui.prop.n_analises")) == "2"
    assert not j.propriedades.botao_editar.isVisible() and not any(x.isEnabled() for x in j.acoes_analise)


def test_properties_da_erosao_em_repr(janela_principal, qapp):
    j = janela_principal
    caso = Caso(d=0.2, v_ls=1.25, rho_p=None)
    a = _nova_erosao(j, qapp, caso)
    t = j.t
    assert t.casas == 3   # a 1.ª abertura: as 3 casas do dono (D-2026-12-19-4)
    entradas = t("ui.prop.grupo.entradas")
    lido, exato = j.propriedades.valor, j.propriedades.valor_exato
    assert lido(entradas, t("ui.campo.componente")) == t("componente.curva")
    # na tela, as 3 casas; na dica e no Copy, o repr (a precisão inteira)
    for campo, valor, unid in (("ui.campo.d", caso.d, "m"), ("ui.campo.v_ls", caso.v_ls, "m/s"),
                               ("ui.campo.r", caso.r, "D"),
                               ("ui.campo.carga", caso.carga_areia, t("unidade." + caso.unidade_areia))):
        assert lido(entradas, t(campo)) == f"{valor:.3f} {unid}"
        assert exato(entradas, t(campo)) == f"{valor!r} {unid}"
    assert lido(entradas, t("ui.campo.rho_p")) == t("ui.prop.nao_informado")
    res = calcular(caso)
    resultados = t("ui.prop.grupo.resultados")
    rotulo = f"{t('res.e_lm_mm_ton')} [mm/ton]"
    assert lido(resultados, rotulo) == t.numero(res.e_lm_mm_ton)
    assert exato(resultados, rotulo) == repr(res.e_lm_mm_ton)
    # a dica do rótulo da tela é o exato
    from PyQt6.QtWidgets import QLabel

    dicas = {r.toolTip() for r in j.propriedades.findChildren(QLabel) if not r.isHidden()}
    assert repr(res.e_lm_mm_ton) in dicas
    assert lido(t("ui.prop.grupo.analise"), t("ui.prop.estado")) == t("ui.analise.estado.calculada")
    assert lido(t("ui.prop.grupo.cadeia"), t("ui.prop.depende_de")) == t("ui.prop.nenhuma")
    assert j.propriedades.botao_editar.isEnabled() and j.propriedades.botao_recalcular.isEnabled()
    assert a.id == j.id_selecionado
    # trocar a seleção várias vezes não deixa moldura velha desenhada por baixo (o deleteLater só apaga depois)
    from PyQt6.QtWidgets import QGroupBox

    for ident in (None, a.id, None, a.id):
        j.selecionar(ident)
    qapp.processEvents()  # mostra as molduras novas; o processEvents NÃO apaga as do deleteLater
    visiveis = [g.title() for g in j.propriedades.findChildren(QGroupBox) if not g.isHidden()]
    assert visiveis == [titulo for titulo, linhas in j.propriedades.grupos if linhas]


def test_properties_do_choke(janela_principal, qapp):
    j = janela_principal
    j.acao_choke.trigger()
    qapp.processEvents()
    dialogo = j.dialogo_aberto
    dialogo.preencher(**CHOKE)
    dialogo.botao_calcular.click()
    dialogo.close()
    t = j.t
    entradas = t("ui.prop.grupo.entradas")
    assert j.propriedades.valor(entradas, t("ui.chk.p1")) == "100.000 bara"
    assert j.propriedades.valor(entradas, t("ui.chk.rho2")) == "200.000 kg/m³"
    assert j.propriedades.valor(entradas, t("ui.chk.carga")) == f"0.050 {t('unidade.g_s')}"
    assert j.propriedades.valor_exato(entradas, t("ui.chk.carga")) == f"0.05 {t('unidade.g_s')}"
    res = choke_abertura.calcular(**CHOKE)
    assert j.propriedades.valor(t("ui.prop.grupo.resultados"), t("ui.chk.res.v_c")) == t.numero(res.v_c)
    assert j.propriedades.valor_exato(t("ui.prop.grupo.resultados"), t("ui.chk.res.v_c")) == repr(res.v_c)
    # o Model e o Charts mostram o choke (antes diziam «nenhuma análise de erosão selecionada»: BUGS.md §24; o
    # conteúdo deles é conferido em tests/unit/test_choke_vistas.py)
    assert j.vista_modelo.titulo.text() == t("ui.des.titulo_choke")
    assert j.graficos.tipo.currentData() == "choke_abertura"
    assert t("ui.graf.sem_caso") not in (j.vista_modelo.titulo.text(), j.graficos.situacao.text())


@pytest.mark.parametrize("largura", [350, 260])
def test_properties_valor_longo_estica_e_nao_corta(qapp, largura):
    """Captura da fase 3: o valor longo ficava na largura da dica e a linha cortava o texto («Name: Route 1 —»).
    Cada valor estica até a borda do painel e tem a altura que pede nessa largura."""
    from PyQt6.QtWidgets import QLabel

    from gui.widgets.accessible_window import area_rolavel
    from gui.widgets.propriedades import PainelPropriedades

    painel = PainelPropriedades()
    area = area_rolavel(painel)
    area.resize(largura, 700)
    area.show()
    longo = "Intrusive erosion probe: E_L,y = 0.004921976653605193 mm/year"
    painel.mostrar([("Analysis", [("Type:", "Route"), ("Name:", "Route 1 — Production line")]),
                    ("Results", [("Node 1", longo)])], ("Edit…", "Recalculate"), True, True)
    for _ in range(3):
        qapp.processEvents()
    valores = [r for r in painel.findChildren(QLabel) if r.wordWrap() and r.isVisible()]
    assert [r.text() for r in valores] == ["Route", "Route 1 — Production line", longo]
    direita = {r.mapTo(painel, r.rect().topRight()).x() for r in valores}
    assert len(direita) == 1                      # todos vão até a mesma borda (a do formulário)
    for r in valores:
        assert r.height() >= r.heightForWidth(r.width())
    area.close()


def test_editar_pelo_duplo_clique_e_pelo_botao(janela_principal, qapp):
    j = janela_principal
    a = _nova_erosao(j, qapp, Caso(d=0.2))
    j._ao_duplo_clique(j.itens[a.id], 0)
    qapp.processEvents()
    assert j.dialogo_aberto.id_analise == a.id and j.dialogo_aberto.ler_caso() == Caso(d=0.2)
    j.dialogo_aberto.close()
    j.propriedades.botao_editar.click()
    qapp.processEvents()
    assert j.dialogo_aberto.id_analise == a.id
    j.dialogo_aberto.close()


def test_duplicar_renomear_e_apagar(janela_principal, qapp):
    j = janela_principal
    a = _nova_erosao(j, qapp, Caso(d=0.2))
    j.acao_duplicar.trigger()
    copia = j.selecionada()
    assert copia.id != a.id and copia.entradas == a.entradas and copia.nome == ""
    assert _linhas(j) == [("Erosion 1 — Pipe bend", "Calculated"), ("Erosion 2 — Pipe bend", "Not calculated")]
    j._pedir_nome = lambda atual: "  Curva da plataforma  "
    j.acao_renomear.trigger()
    assert copia.nome == "Curva da plataforma"
    j._pedir_nome = lambda atual: None  # cancelou: nada muda
    j.acao_renomear.trigger()
    assert copia.nome == "Curva da plataforma"
    j._pedir_nome = lambda atual: ""  # vazio: volta ao automático
    j.acao_renomear.trigger()
    assert copia.nome == "" and _linhas(j)[1][0] == "Erosion 2 — Pipe bend"
    j.propriedades.botao_recalcular.click()
    assert _linhas(j)[1][1] == "Calculated"
    assert j.calculos[copia.id].resultado.e_lm_mm_ton == j.calculos[a.id].resultado.e_lm_mm_ton
    perguntas = []
    j._confirmar_apagar = lambda nome: perguntas.append(nome) or False
    j.acao_apagar.trigger()
    assert len(j.projeto.analises) == 2 and perguntas == ["Erosion 2 — Pipe bend"]
    j._confirmar_apagar = lambda nome: True
    j.acao_apagar.trigger()
    assert [x.id for x in j.projeto.analises] == [a.id] and copia.id not in j.calculos
    assert j.id_selecionado == a.id


def test_cadeia_na_arvore_recalcula_e_nao_apaga_a_de_cima(janela_principal, qapp, tmp_path):
    """Uma análise que depende de outra fica debaixo dela; recalcular a de cima recalcula a de baixo; a de cima
    não se apaga enquanto houver quem dependa dela."""
    j = janela_principal
    cima = an.nova(an.TIPO_EROSAO, Caso(d=0.2).para_dict())
    baixo = an.nova(an.TIPO_EROSAO, Caso(d=0.3).para_dict())
    baixo.depende_de = [cima.id]
    caminho = tmp_path / "cadeia.json"
    salvar(Projeto(analises=[baixo, cima]), caminho)  # a ordem do arquivo não importa: a árvore segue a cadeia
    j.abrir_arquivo(caminho)
    assert j.item_raiz.childCount() == 1 and j.itens[baixo.id].parent() is j.itens[cima.id]
    j.selecionar(cima.id)
    j.acao_recalcular.trigger()
    assert j.estado(j.analise(cima.id)) == j.estado(j.analise(baixo.id)) == "calculada"
    t = j.t
    assert j.propriedades.valor(t("ui.prop.grupo.cadeia"), t("ui.prop.usada_por")) == j.nome_analise(
        j.analise(baixo.id))
    j._confirmar_apagar = lambda nome: pytest.fail("não devia perguntar")
    j.acao_apagar.trigger()
    assert len(j.projeto.analises) == 2
    assert j.mensagens.mensagens[-1].gravidade == "erro"


def test_menu_de_contexto(janela_principal, qapp):
    j = janela_principal
    a = _nova_erosao(j, qapp, Caso(d=0.2))
    j.selecionar(None)
    item = j.itens[a.id]
    j._menu_contexto(j.arvore.visualItemRect(item).center())
    assert j.id_selecionado == a.id
    assert [x.text() for x in j.menu_aberto.actions()] == [x.text() for x in j.acoes_analise]
    j.menu_aberto.close()


def test_mensagens_clicar_seleciona_a_origem(janela_principal, qapp):
    j = janela_principal
    a = _nova_erosao(j, qapp, Caso(d=0.2))
    _nova_erosao(j, qapp, Caso(d=0.3))
    assert j.id_selecionado != a.id
    painel = j.mensagens
    linha = next(i for i, m in enumerate(painel.visiveis()) if m.id_origem == a.id)
    painel.tabela.cellClicked.emit(linha, 3)
    assert j.id_selecionado == a.id


def test_mensagens_filtro_copiar_exportar(qapp, tmp_path):
    relogio = iter([datetime(2026, 12, 18, 21, 0, s) for s in range(10)])
    painel = PainelMensagens(relogio=lambda: next(relogio))
    painel.registrar("aberto")
    painel.mostrar_avisos(["aviso 1", "aviso 1", "aviso\t2"], "Erosion 1", "x")
    painel.erro("falhou\nduas linhas", "Erosion 1", "x")
    assert [m.gravidade for m in painel.visiveis()] == ["info", "aviso", "aviso", "erro"]
    painel.filtro.setCurrentIndex(painel.filtro.findData("erro"))
    assert [m.texto for m in painel.visiveis()] == ["falhou\nduas linhas"] and painel.tabela.rowCount() == 1
    texto = painel.copiar()
    assert QApplication.clipboard().text() == texto
    assert texto == "ui.msg.col.hora\tui.msg.col.gravidade\tui.msg.col.origem\tui.msg.col.texto\n" \
                    "21:00:03\tui.msg.gravidade.erro\tErosion 1\tfalhou duas linhas\n"
    painel.filtro.setCurrentIndex(painel.filtro.findData("todas"))
    destino = tmp_path / "m.txt"
    painel.exportar(destino)
    conteudo = destino.read_bytes()
    assert b"\r" not in conteudo and conteudo.decode("utf-8").count("\n") == 5
    assert "aviso 2" in conteudo.decode("utf-8")  # a tabulação dentro do texto vira espaço
    painel._escolher_destino = lambda: tmp_path / "nao_existe" / "m.txt"
    painel._exportar_pela_tela()
    assert painel.mensagens[-1].gravidade == "erro"
    painel.limpar()
    assert painel.mensagens == [] and painel.tabela.rowCount() == 0
    with pytest.raises(ValueError):
        painel.registrar("x", "grave")
    painel.deleteLater()


def test_lingua_troca_arvore_e_paineis(janela_principal, qapp):
    j = janela_principal
    _nova_erosao(j, qapp, Caso(d=0.2))
    j.definir_idioma("pt")
    assert _linhas(j) == [("Erosão 1 — Curva", "Calculada")]
    assert j.arvore.headerItem().text(0) == "Nome" and j.mensagens.botao_limpar.text() == "Limpar"
    assert j.propriedades.botao_recalcular.text() == "&Recalcular"
    j.definir_idioma("es")
    assert _linhas(j) == [("Erosión 1 — Codo", "Calculado")]
    j.definir_idioma("en")
