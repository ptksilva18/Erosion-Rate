"""A caixa numérica (gui/widgets/caixa_numerica.py) PELAS TECLAS: o número digitado entra inteiro, um texto que não é um
número da faixa é recusado à vista (nunca trocado por outro em silêncio), a roda sem o foco não muda nada, e o OK não
fecha a janela com um número recusado (a regra I da JanelaAcessivel). O débito GUI-CASAS-DECIMAIS, BUGS.md §29."""
from __future__ import annotations

import math
import random

import pytest
from PyQt6.QtCore import QLocale, QPoint, QPointF, Qt
from PyQt6.QtGui import QPalette, QWheelEvent
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication, QDoubleSpinBox

import idiomas
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from core.dnv.executor import calcular
from gui.dialogs.choke import JanelaChoke
from gui.dialogs.erosao import JanelaErosao
from gui.widgets.caixa_numerica import CASAS_INTERNAS, COR_RECUSADO, CaixaNumerica, escrever, ler_texto
from gui.widgets.celulas import exato
from gui.widgets.formatacao import texto_motivo


@pytest.fixture
def sistema(qapp):
    """Troca o QLocale padrão, que a caixa lê ao nascer, e o devolve."""
    antes = QLocale()
    yield lambda nome: QLocale.setDefault(QLocale(nome))
    QLocale.setDefault(antes)


def _digitar(caixa, texto: str) -> None:
    caixa.setFocus()
    caixa.selectAll()
    QTest.keyClicks(caixa, texto)
    QTest.keyClick(caixa, Qt.Key.Key_Return)


def _rodar(widget, passo: int = -120) -> None:
    centro = QPointF(widget.width() / 2, widget.height() / 2)
    evento = QWheelEvent(centro, widget.mapToGlobal(centro), QPoint(0, 0), QPoint(0, passo),
                         Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier, Qt.ScrollPhase.NoScrollPhase, False)
    QApplication.sendEvent(widget, evento)


# ---- as funções puras -----------------------------------------------------------------------------------------
def test_ler_texto():
    ponto = {"0.2545": 0.2545, " 1e-3 ": 1e-3, "-2.": -2.0, "1.500": 1.5, "0,2545": None, "1,500": None, "1.234,5": None,
             "abc": None, "": None, "nan": None, "1e999": None, "1_000": None, "5.5 m": None}
    virgula = {**ponto, "0,2545": 0.2545, "1,500": 1.5}
    assert {k: ler_texto(k, False) for k in ponto} == ponto
    assert {k: ler_texto(k, True) for k in virgula} == virgula


def test_escrever_diz_o_numero_inteiro():
    assert [escrever(0.2545, 5), escrever(0.25451234, 5), escrever(1e-7, 5), escrever(1000.0, 3)] == [
        "0.25450", "0.25451234", "1e-07", "1000.000"]
    sorteio = random.Random(20261221)
    for _ in range(5000):
        valor = sorteio.uniform(-1.0, 1.0) * 10.0 ** sorteio.randint(-15, 12)
        for casas in (0, 3, 9):
            assert float(escrever(valor, casas)) == valor


# ---- o valor inteiro ------------------------------------------------------------------------------------------
def test_o_valor_posto_volta_ao_bit(qapp):
    """O controle do que o Qt faz com CASAS_INTERNAS casas: o arredondamento interno devolve o próprio número; a caixa
    crua com 5 casas, não (a régua veria o defeito)."""
    caixa = CaixaNumerica(5, -1.0e300, 1.0e300)
    crua = QDoubleSpinBox()
    crua.setRange(-1.0e300, 1.0e300)
    crua.setDecimals(5)
    sorteio = random.Random(29)
    valores = [sorteio.uniform(-1.0, 1.0) * 10.0 ** sorteio.randint(-300, 300) for _ in range(3000)]
    valores += [1.2345678901234567e-300, 1.7976931348623157e+290, math.pi, 0.1 + 0.2]
    diferentes = diferentes_crua = 0
    for valor in valores:
        caixa.setValue(valor)
        crua.setValue(valor)
        diferentes += caixa.value() != valor
        diferentes_crua += crua.value() != valor
    print(f"{len(valores)} valores · {diferentes} diferentes na caixa ({CASAS_INTERNAS} casas) · {diferentes_crua} na crua")
    assert diferentes == 0 and diferentes_crua > 1000


@pytest.mark.parametrize("lingua_do_sistema", ["C", "en_US", "pt_BR"])
def test_o_numero_digitado_entra_inteiro(qapp, sistema, lingua_do_sistema):
    sistema(lingua_do_sistema)
    janela = JanelaErosao(idiomas.Tradutor("pt"))
    janela.show()
    for campo, texto, valor, mostrado in (
            ("d", "0.2545", 0.2545, "0.25450"), ("d", "0.25451234", 0.25451234, "0.25451234"),
            ("d", "2.545e-1", 0.2545, "0.25450"), ("mu_l", "1.2345678901e-3", 1.2345678901e-3, "0.0012345678901"),
            ("d_p_um", "250.1234", 250.1234, "250.1234"), ("gor", "1.500", 1.5, "1.500")):
        caixa = janela.caixas[campo]
        _digitar(caixa, texto)
        print(f"{lingua_do_sistema}: {campo} «{texto}» → {caixa.value()!r}, na caixa «{caixa.text()}»")
        assert (caixa.value(), caixa.text(), caixa.recusado) == (valor, mostrado, None)
        assert caixa.toolTip() == ("" if mostrado == f"{valor:.{caixa.decimals()}f}" else repr(valor))
    janela.close()


def test_virgula_decimal_so_no_sistema_que_a_usa(qapp, sistema):
    for nome, valor, recusado in (("pt_BR", 0.2545, None), ("en_US", 0.1, "0,2545")):
        sistema(nome)
        caixa = CaixaNumerica(5, 1e-5, 100.0, 0.1)
        caixa.show()
        _digitar(caixa, "0,2545")
        assert (caixa.value(), caixa.recusado) == (valor, recusado), nome
        assert caixa.text() == ("0.25450" if recusado is None else "0,2545")   # o ponto, em qualquer sistema


# ---- a recusa -------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("texto", ["abc", "", "1.2.3", "12 m", "0", "101", "nan", "1,234.5"])
def test_texto_que_nao_vale_fica_a_vista_e_e_recusado(qapp, texto):
    caixa = CaixaNumerica(5, 1e-5, 100.0, 0.1, "ui.campo.d", idiomas.Tradutor("en"))
    caixa.show()
    if texto:
        _digitar(caixa, texto)
    else:
        caixa.setFocus()
        caixa.selectAll()
        QTest.keyClick(caixa, Qt.Key.Key_Delete)
        QTest.keyClick(caixa, Qt.Key.Key_Return)
    assert caixa.text() == texto and caixa.recusado == texto
    assert caixa.value() == 0.1, "o começo do texto recusado ficou guardado como valor"
    assert caixa.lineEdit().palette().color(QPalette.ColorRole.Text) == COR_RECUSADO
    with pytest.raises(ErroEntrada) as pego:
        caixa.ler()
    motivo = texto_motivo(pego.value, idiomas.Tradutor("en"))
    print(motivo)
    assert motivo == caixa.toolTip() and f'Inner diameter: "{texto}"' in motivo
    fora = texto in ("0", "101")
    assert pego.value.chave == ("erro.caixa.faixa" if fora else "erro.caixa.numero")
    # uma tecla que o conserta tira a marca; o valor do programa também
    _digitar(caixa, "0.3")
    assert caixa.ler() == 0.3 and caixa.toolTip() == ""
    assert caixa.lineEdit().palette().color(QPalette.ColorRole.Text) == caixa.palette().color(QPalette.ColorRole.Text)
    _digitar(caixa, "x")
    caixa.setValue(0.3)
    assert caixa.recusado is None and caixa.text() == "0.30000"


def test_setas_somam_em_decimal_e_nao_mexem_no_recusado(qapp):
    caixa = CaixaNumerica(5, 0.0, 100.0, 0.1)
    caixa.show()
    caixa.stepUp()
    assert caixa.value() == 1.1 and caixa.text() == "1.10000"
    caixa.setValue(99.5)
    caixa.stepUp()
    assert caixa.value() == 100.0
    _digitar(caixa, "9x")
    caixa.stepUp()
    assert caixa.recusado == "9x" and caixa.value() == 100.0


def test_a_roda_so_muda_a_caixa_com_o_foco(janela_principal, qapp):
    janela_principal.acao_erosao.trigger()
    qapp.processEvents()
    dialogo = janela_principal.dialogo_aberto
    d, componente = dialogo.caixas["d"], dialogo.componente
    dialogo.botao_calcular.setFocus()
    antes = (d.value(), componente.currentData())
    _rodar(d)
    _rodar(componente)
    assert (d.value(), componente.currentData()) == antes
    assert d.focusPolicy() == componente.focusPolicy() == Qt.FocusPolicy.StrongFocus   # a roda não dá o foco
    d.setFocus()
    qapp.processEvents()
    _rodar(d, 120)
    assert d.value() == antes[0] + 1.0, "com o foco, a roda continua a valer (o controle da régua)"
    # os pontos do gráfico (a contagem) e as caixas dele
    painel = janela_principal.graficos
    for caixa in (painel.n, painel.espessura):
        valor = caixa.value()
        _rodar(caixa)
        assert caixa.value() == valor and caixa.focusPolicy() == Qt.FocusPolicy.StrongFocus
    dialogo.close()


# ---- a janela de erosão e a de choke --------------------------------------------------------------------------
def test_calcular_com_numero_recusado_diz_o_campo(janela_principal, qapp):
    """O Calcular não usa o valor de antes: a janela e o Messages dizem o campo e o texto; corrigido, calcula com o
    número inteiro."""
    janela_principal.acao_erosao.trigger()
    qapp.processEvents()
    dialogo = janela_principal.dialogo_aberto
    dialogo.preencher(Caso(componente="flexivel"))
    _digitar(dialogo.caixas["d"], "0;2545")
    dialogo.botao_calcular.click()
    qapp.processEvents()
    t = janela_principal.t
    campo = t("ui.campo.d_flexivel")   # o D do flexível tem outro nome na tela
    print(dialogo.situacao.text())
    assert dialogo.resultado is None and f'{campo} "0;2545"' in dialogo.situacao.text()
    erro = [m.texto for m in janela_principal.mensagens.mensagens if m.gravidade == "erro"][-1]
    assert f'{campo} "0;2545"' in erro and janela_principal.projeto.analises == []
    _digitar(dialogo.caixas["d"], "0.25451234")
    dialogo.botao_calcular.click()
    qapp.processEvents()
    esperado = calcular(Caso(componente="flexivel", d=0.25451234))
    assert exato(dialogo.tabela.item(0, 1)) == repr(esperado.e_lm_mm_ton)
    assert janela_principal.projeto.analises[0].entradas["d"] == 0.25451234
    dialogo.close()


def test_ok_nao_fecha_com_numero_recusado(janela_principal, qapp):
    """A regra I: a janela fica aberta, na aba e na caixa do número recusado; um campo de OUTRO componente (fora de
    uso) não segura o OK; corrigido, o OK fecha e guarda."""
    janela_principal.acao_erosao.trigger()
    qapp.processEvents()
    dialogo = janela_principal.dialogo_aberto
    dialogo.preencher(Caso(componente="reducao"))
    _digitar(dialogo.caixas["d2"], "x")            # o D2 só existe na redução
    dialogo.componente.setCurrentIndex(dialogo.componente.findData("curva"))
    dialogo.abas.setCurrentIndex(2)
    _digitar(dialogo.caixas["d_p_um"], "250 um")
    dialogo.abas.setCurrentIndex(3)
    dialogo.barra.button(dialogo.barra.StandardButton.Ok).click()
    qapp.processEvents()
    assert dialogo.isVisible() and dialogo.abas.currentIndex() == 2
    assert dialogo.caixas["d_p_um"].hasFocus() and janela_principal.projeto.analises == []
    _digitar(dialogo.caixas["d_p_um"], "251.5")
    dialogo.barra.button(dialogo.barra.StandardButton.Ok).click()
    qapp.processEvents()
    assert not dialogo.isVisible()
    entradas = janela_principal.projeto.analises[0].entradas
    assert entradas["d_p_um"] == 251.5 and entradas["d2"] == Caso(componente="reducao").d2


def test_choke_com_numero_recusado(qapp):
    recebidos = []
    janela = JanelaChoke(idiomas.Tradutor("en"), None, recebidos.append)
    janela.show()
    _digitar(janela.caixas["p1"], "1oo")
    janela.botao_calcular.click()
    assert recebidos == [None] and 'Upstream pressure P1: "1oo"' in janela.situacao.text()
    _digitar(janela.caixas["p1"], "100.12345")
    janela.botao_calcular.click()
    assert janela.ler()["p1_bara"] == 100.12345 and recebidos[-1] is not None
    janela.close()


def test_grafico_com_numero_recusado(janela_principal, qapp):
    """O Draw diz o campo recusado; o guardado na análise continua o último valor aceito, inteiro."""
    from core import analises as an

    analise = an.nova(an.TIPO_EROSAO, Caso().para_dict())
    janela_principal.projeto.analises.append(analise)
    janela_principal.id_selecionado = analise.id
    janela_principal._atualizar_arvore()
    painel = janela_principal.graficos
    janela_principal.abas_centrais.setCurrentIndex(2)
    painel.tipo.setCurrentIndex(painel.tipo.findData("vida"))
    _digitar(painel.espessura, "2.123456789")
    assert analise.graficos["espessura_mm"] == 2.123456789
    _digitar(painel.espessura, "3,5 mm")
    painel.botao.click()
    qapp.processEvents()
    print(painel.situacao.text())
    assert '"3,5 mm"' in painel.situacao.text() and painel.resultado is None
    assert analise.graficos["espessura_mm"] == 2.123456789
