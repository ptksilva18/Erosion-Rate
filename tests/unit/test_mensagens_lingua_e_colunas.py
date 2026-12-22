"""Os três ajustes do print da estrutura (BUGS.md §11), PELA TELA:
- as linhas antigas do Messages trocam de língua junto com a tela (a origem e o texto), e o nome guardado é o da
  hora da mensagem;
- as colunas curtas do Messages (a hora, a gravidade, a origem) e as colunas da grandeza e do valor da aba Model
  mostram o texto inteiro, medido como o estilo da tabela DESENHA a célula — também num estilo que imita o defeito
  visto no Windows do dono (a dica da célula que não cobre o texto e o texto recuado dentro da célula);
- o usuário arrasta a divisa de uma coluna curta e a largura dele fica; o duplo clique na divisa volta ao texto.
"""
from __future__ import annotations

from math import ceil

import pytest
from PyQt6.QtCore import QRect, QSize
from PyQt6.QtGui import QFontMetricsF
from PyQt6.QtWidgets import QProxyStyle, QStyle, QStyleFactory, QStyleOptionViewItem, QTableView

from core.dnv.caso import Caso
from core.dnv.executor import calcular
from core.geometria.desenho_componente import desenhar
from gui.widgets.formatacao import textos_avisos
from gui.widgets.mensagens import COLUNAS_CURTAS, PainelMensagens
from gui.widgets.textos import NomeAnalise, chave, lista
from idiomas import Tradutor, traduzir
from tests.unit.test_janela_rota import _abrir_rota, no

GALERIA = Caso(componente="choke_galeria")  # o caso do print do dono: a área da galeria A_g saiu «0....»
RECUO = 12  # o recuo do texto, de cada lado, no estilo que imita o Windows


class EstiloComoNoWindows(QProxyStyle):
    """O sintoma do Windows do dono, num estilo que roda aqui: a dica da célula não cobre o texto (8 px) e o
    texto é desenhado recuado dentro da célula."""

    def sizeFromContents(self, tipo, opcao, tamanho, widget=None):  # noqa: N802 (o nome é o do Qt)
        dica = super().sizeFromContents(tipo, opcao, tamanho, widget)
        return QSize(8, dica.height()) if tipo == QStyle.ContentsType.CT_ItemViewItem else dica

    def subElementRect(self, elemento, opcao, widget=None):  # noqa: N802
        retangulo = super().subElementRect(elemento, opcao, widget)
        if elemento == QStyle.SubElement.SE_ItemViewItemText:
            return retangulo.adjusted(RECUO, 0, -RECUO, 0)
        return retangulo


def _cabe(tabela: QTableView, linha: int, coluna: int) -> tuple[bool, str]:
    """A célula como o estilo a desenha: o retângulo do texto (o da célula, pelo SE_ItemViewItemText, menos as
    margens do texto) contra a largura do texto na fonte da célula. Maior = «…»."""
    indice = tabela.model().index(linha, coluna)
    opcao = QStyleOptionViewItem()
    opcao.initFrom(tabela)
    opcao.font = tabela.font()
    icone = tabela.style().pixelMetric(QStyle.PixelMetric.PM_SmallIconSize, None, tabela)   # o que a tabela dá ao delegado
    opcao.decorationSize = QSize(icone, icone)   # sem ele o ícone mede zero, e o texto parece ter o lugar dele (BUGS.md §40)
    tabela.itemDelegateForIndex(indice).initStyleOption(opcao, indice)
    celula = tabela.visualRect(indice)  # a largura da coluna menos a linha da grade: o retângulo que o Qt pinta
    assert celula.width() == tabela.columnWidth(coluna) - (1 if tabela.showGrid() else 0)
    opcao.rect = QRect(celula)
    estilo = tabela.style()
    margem = estilo.pixelMetric(QStyle.PixelMetric.PM_FocusFrameHMargin, None, tabela) + 1
    livre = estilo.subElementRect(QStyle.SubElement.SE_ItemViewItemText, opcao, tabela).width() - 2 * margem
    texto = ceil(QFontMetricsF(opcao.font).horizontalAdvance(opcao.text))
    return texto <= livre, f"«{opcao.text}» {texto} px num espaço de {livre} px (coluna {coluna}, linha {linha})"


def _estilos():
    return [None, "como_no_windows"]


def _aplicar(tabela: QTableView, estilo: str | None, guardar: list) -> None:
    if estilo == "como_no_windows":
        proxy = EstiloComoNoWindows(QStyleFactory.create("Fusion"))
        guardar.append(proxy)  # o estilo vive enquanto a tabela viver
        tabela.setStyle(proxy)


def _nova_erosao(janela, qapp, caso: Caso):
    janela.acao_erosao.trigger()
    qapp.processEvents()
    dialogo = janela.dialogo_aberto
    dialogo.preencher(caso)
    dialogo.botao_calcular.click()
    dialogo.close()
    qapp.processEvents()
    return janela.analise(dialogo.id_analise)


# ---- a língua das linhas antigas ------------------------------------------------------------------------

def test_linhas_antigas_trocam_de_lingua(janela_principal, qapp):
    """O print do dono em português: as linhas escritas em inglês ficavam em inglês (a origem e o texto)."""
    j = janela_principal
    analise = _nova_erosao(j, qapp, GALERIA)
    avisos = calcular(GALERIA).avisos
    assert avisos, "o caso da galeria precisa ter aviso — senão a régua não mede o texto dos avisos"
    em_ingles = [(m.gravidade, m.origem, m.texto) for m in j.mensagens.mensagens]
    j.definir_idioma("pt")
    pt = Tradutor("pt", j.t.casas)   # as casas da tela (D-2026-12-19-4)
    assert pt.casas == 3
    nome = traduzir("ui.analise.nome.erosao", "pt", n=1, componente=pt("componente.choke_galeria"))
    linhas = [(m.gravidade, m.origem, m.texto) for m in j.mensagens.mensagens]
    print("\n".join(map(str, linhas)))
    esperado = [("info", nome, pt("ui.log.analise_criada", nome=nome))]
    esperado += [("aviso", nome, texto) for texto in textos_avisos(avisos, pt)]
    esperado += [("info", nome, pt("ui.log.calculado", nome=nome)), ("info", "", pt("ui.log.idioma", nome="Português"))]
    assert linhas == esperado
    tabela = j.mensagens.tabela
    assert [[tabela.item(i, c).text() for c in range(4)] for i in range(tabela.rowCount())] == \
        [[m.hora, pt("ui.msg.gravidade." + m.gravidade), m.origem, m.texto] for m in j.mensagens.mensagens]
    j.definir_idioma("en")  # a volta dá, ao bit, as linhas de antes
    assert [(m.gravidade, m.origem, m.texto) for m in j.mensagens.mensagens][:len(em_ingles)] == em_ingles
    assert j.analise(analise.id) is analise


def test_o_nome_guardado_e_o_da_hora_da_mensagem(janela_principal, qapp):
    """Renomear a análise depois não muda a linha antiga; a linha do renomear diz os dois nomes, e as duas
    acompanham a língua."""
    j = janela_principal
    analise = _nova_erosao(j, qapp, GALERIA)
    j._pedir_nome = lambda atual: "Galeria do poço 3"
    j.renomear_analise()
    j.definir_idioma("es")
    es = Tradutor("es")
    automatico = traduzir("ui.analise.nome.erosao", "es", n=1, componente=es("componente.choke_galeria"))
    calculado = next(m for m in j.mensagens.mensagens if m.texto == es("ui.log.calculado", nome=automatico))
    assert calculado.origem == automatico and calculado.id_origem == analise.id
    assert j.mensagens.mensagens[-2].texto == es("ui.log.renomeada", antigo=automatico, nome="Galeria do poço 3")
    assert j.mensagens.mensagens[-2].origem == "Galeria do poço 3"
    j.definir_idioma("en")


def test_textos_guardados_dentro_de_textos(qapp):
    """O erro dentro da linha, a lista de nomes e o texto pronto (o do sistema operacional) — cada um na língua
    de agora, ou como veio."""
    painel = PainelMensagens()
    nome = NomeAnalise("", "erosao", 2, "ui.analise.tipo.erosao", "curva")
    outro = NomeAnalise("", "tipo_futuro", 1, None, None)
    painel.erro(chave("ui.log.apagar_recusado", nome=nome, dependentes=lista([nome, outro])), nome, "x")
    painel.erro(chave("ui.dlg.erro_abrir", nome="p.json", erro="[Errno 13] Permission denied"))
    for lingua in ("pt", "es", "en"):
        t = Tradutor(lingua)
        painel.traduzir(t)
        n2 = t("ui.analise.nome.erosao", n=2, componente=t("componente.curva"))
        n1 = t("ui.analise.nome.desconhecido", tipo="tipo_futuro", n=1)
        assert [(m.origem, m.texto) for m in painel.mensagens] == [
            (n2, t("ui.log.apagar_recusado", nome=n2, dependentes=f"{n2}, {n1}")),
            ("", t("ui.dlg.erro_abrir", nome="p.json", erro="[Errno 13] Permission denied"))]
    painel.deleteLater()


# ---- as colunas que não cortam ---------------------------------------------------------------------------

@pytest.mark.parametrize("estilo", _estilos())
def test_colunas_curtas_do_messages_nao_cortam(janela_principal, qapp, estilo):
    """«18:4…», «Erosion 1 — Pipe…» no print do dono: cada célula da hora, da gravidade e da origem inteira, nas
    três línguas, também no estilo que imita o Windows."""
    j = janela_principal
    guardar: list = []
    _aplicar(j.mensagens.tabela, estilo, guardar)
    _nova_erosao(j, qapp, GALERIA)
    j.abrir_choke()
    qapp.processEvents()
    dialogo = j.dialogo_aberto
    dialogo.preencher(200.0, 1.0, 1.0, 1.0, 1.0, "g_s")
    dialogo.botao_calcular.click()
    dialogo.accept()
    qapp.processEvents()
    tabela = j.mensagens.tabela
    for lingua in ("en", "pt", "es", "en"):
        j.definir_idioma(lingua)
        qapp.processEvents()
        assert tabela.rowCount() >= 5
        for linha in range(tabela.rowCount()):
            for coluna in COLUNAS_CURTAS:
                cabe, medida = _cabe(tabela, linha, coluna)
                assert cabe, f"{lingua} {estilo}: {medida}"
    assert j.mensagens.ajustadas_pelo_usuario == set()


def test_arrastar_a_divisa_fica_e_o_duplo_clique_volta(qapp):
    painel = PainelMensagens()
    painel.traduzir(Tradutor("en"))
    painel.resize(1200, 300)
    painel.show()
    painel.registrar("x", origem="Erosion 1 — Pipe bend", id_origem="a")
    qapp.processEvents()
    cabecalho = painel.tabela.horizontalHeader()
    automatica = painel.tabela.columnWidth(2)
    cabecalho.resizeSection(2, 40)  # o gesto do usuário (fora do ajuste do painel)
    painel.registrar("y", origem="Minimum choke opening 12 — a much longer name", id_origem="b")
    qapp.processEvents()
    assert painel.tabela.columnWidth(2) == 40 and painel.ajustadas_pelo_usuario == {2}
    assert painel.tabela.item(1, 2).toolTip() == "Minimum choke opening 12 — a much longer name"
    cabecalho.sectionHandleDoubleClicked.emit(2)  # o duplo clique na divisa
    qapp.processEvents()
    assert painel.ajustadas_pelo_usuario == set() and painel.tabela.columnWidth(2) > automatica
    assert all(_cabe(painel.tabela, linha, 2)[0] for linha in range(2))
    painel.limpar()  # sem linhas, a coluna volta ao cabeçalho
    assert painel.tabela.columnWidth(2) == cabecalho.sectionSizeHint(2)
    painel.close()
    painel.deleteLater()


@pytest.mark.parametrize("estilo", _estilos())
def test_nome_da_grandeza_nos_resultados_nao_corta(janela_principal, qapp, estilo):
    """Achado na conferência destes ajustes (não estava no print): na aba Results e na tabela da janela de erosão,
    a coluna da grandeza ficava em 100 px e cortava «Relative thickness loss E_L,m [mm/ton]» em «Relative …»,
    também no Linux."""
    j = janela_principal
    guardar: list = []
    _aplicar(j.resultados.tabela, estilo, guardar)
    j.acao_erosao.trigger()
    qapp.processEvents()
    dialogo = j.dialogo_aberto
    _aplicar(dialogo.tabela, estilo, guardar)
    dialogo.preencher(GALERIA)
    for lingua in ("pt", "es", "en"):
        dialogo.t = Tradutor(lingua)  # a janela de erosão escreve a tabela na língua dela
        dialogo.botao_calcular.click()
        qapp.processEvents()
        j.definir_idioma(lingua)
        j.abas_centrais.setCurrentIndex(1)
        qapp.processEvents()
        for tabela in (j.resultados.tabela, dialogo.tabela):
            assert tabela.rowCount() >= 2
            for linha in range(tabela.rowCount()):
                cabe, medida = _cabe(tabela, linha, 0)
                assert cabe, f"{lingua} {estilo}: {medida}"
    dialogo.close()


@pytest.mark.parametrize("estilo", _estilos())
def test_legenda_do_model_nao_corta(janela_principal, qapp, estilo):
    """«0....» no lugar da área da galeria A_g, e «Diâmetro interno do tubo a montant…», no print do dono em pt:
    a grandeza e o valor inteiros, nas três línguas, também no estilo que imita o Windows."""
    j = janela_principal
    j.definir_casas(None)   # todos os dígitos: o texto mais longo de cada valor é o caso que pode cortar
    guardar: list = []
    _aplicar(j.vista_modelo.legenda, estilo, guardar)
    _nova_erosao(j, qapp, GALERIA)
    j.abas_centrais.setCurrentIndex(0)
    legenda = j.vista_modelo.legenda
    itens = desenhar(GALERIA).legenda
    for lingua in ("pt", "es", "en"):
        j.definir_idioma(lingua)
        qapp.processEvents()
        assert [legenda.item(i, 1).text() for i in range(legenda.rowCount())] == [repr(x.valor) for x in itens]
        for linha in range(legenda.rowCount()):
            for coluna in (0, 1):
                cabe, medida = _cabe(legenda, linha, coluna)
                assert cabe, f"{lingua} {estilo}: {medida}"


@pytest.mark.parametrize("estilo", _estilos())
def test_legenda_com_as_cores_nao_corta(janela_principal, qapp, estilo):
    """«Nó 4 — Junta soldada — … — Perda de espessura anual …» sem o fim (BUGS.md §40): o quadradinho da cor de cada
    componente ocupa lugar na célula, e a coluna tem de contar com ele. A rota calculada, nas três línguas."""
    j = janela_principal
    guardar: list = []
    _aplicar(j.vista_modelo.legenda, estilo, guardar)
    _nova_erosao(j, qapp, Caso(componente="curva", carga_areia=2.0))
    dialogo = _abrir_rota(j, qapp)
    dialogo.nos.definir([no(0.0, 0.0, 0.0), no(5.0, 0.0, 0.0, "solda_jusante"), no(9.0, 0.0, 0.0, "sonda"), no(12.0, 0.0, 0.0)])
    dialogo.botao_calcular.click()
    dialogo.accept()
    qapp.processEvents()
    j.abas_centrais.setCurrentIndex(0)
    legenda = j.vista_modelo.legenda
    for lingua in ("pt", "es", "en"):
        j.definir_idioma(lingua)
        qapp.processEvents()
        assert sum(not legenda.item(i, 0).icon().isNull() for i in range(legenda.rowCount())) == 5   # 3 trechos e 2 nós
        for linha in range(legenda.rowCount()):
            for coluna in (0, 1):
                cabe, medida = _cabe(legenda, linha, coluna)
                assert cabe, f"{lingua} {estilo}: {medida}"
