"""As casas decimais da tela (D-2026-12-19-4): «3 fica bom para tudo», a tela toda com N casas, o valor exato na
dica e no Copy, o arquivo com o número inteiro.

As réguas: a forma do número refeita À MÃO (as strings literais, nenhuma chamada de `formatar` no esperado); o
tradutor escreve os floats dos textos com as casas e deixa os inteiros e os textos; a janela principal nasce com 3,
o menu troca e grava, e cada lugar da tela mostra as casas com o exato à mão (a dica, o Copy, o Export)."""
from __future__ import annotations

import math

import pytest
from PyQt6.QtCore import QSettings
from PyQt6.QtGui import QGuiApplication

from core.dnv.avisos import Aviso
from core.dnv.caso import Caso
from core.dnv.executor import calcular
from core.projeto import carregar
from gui.widgets.celulas import exato, texto_exato
from gui.widgets.formatacao import aviso_guardado, avisos_unicos
from idiomas import Tradutor, traduzir
from idiomas.numeros import CASAS_PADRAO, formatar, validar


# ---- a forma do número ------------------------------------------------------------------------------
@pytest.mark.parametrize("valor,casas,esperado", [
    (0.014395967310546785, 3, "0.014"),   # o E_L,m da secção 4.7
    (0.0, 3, "0.000"),
    (1.0, 3, "1.000"),
    (0.001, 3, "0.001"),                  # 10^-3 exato: ainda no ponto fixo
    (0.000999, 3, "9.990e-04"),           # abaixo de 10^-3: com 3 casas fixas seria 0.001 ou 0.000
    (-2.5e-7, 3, "-2.500e-07"),
    (31536000000.0, 3, "31536000000.000"),  # grande: o ponto fixo, todos os algarismos inteiros
    (2.5, 0, "2"),                        # 0 casas: o arredondamento do Python (o binário de 2.5 é exato: par)
    (0.4, 0, "4e-01"),                    # 0 casas e |x| < 1: notação científica, nunca «0»
    (1.0 / 3.0, 10, "0.3333333333"),
    (math.inf, 3, "inf"),
    (-math.inf, 3, "-inf"),
    (0.1, None, "0.1"),                   # todos os dígitos: o repr
    (0.30000000000000004, None, "0.30000000000000004"),
])
def test_formatar_a_mao(valor, casas, esperado):
    assert formatar(valor, casas) == esperado


def test_formatar_nan():
    assert formatar(math.nan, 3) == "nan"


@pytest.mark.parametrize("ruim", [True, -1, 11, 3.0, "3"])
def test_validar_recusa(ruim):
    with pytest.raises(ValueError):
        validar(ruim)


def test_validar_aceita():
    assert [validar(c) for c in range(11)] == list(range(11)) and validar(None) is None
    assert CASAS_PADRAO == 3


def test_o_tradutor_escreve_os_floats_e_deixa_o_resto():
    t = Tradutor("en", 3)
    texto = t("aviso.choke_vc_fora", valor=412.3456789, maximo=400.0)
    assert texto == "Throttling velocity 412.346 m/s is above the guidance table (400.000 m/s)."
    assert t.exato()("aviso.choke_vc_fora", valor=412.3456789, maximo=400.0) == \
        "Throttling velocity 412.3456789 m/s is above the guidance table (400.0 m/s)."
    # o inteiro (uma contagem) e o texto passam iguais
    assert t("ui.ero.n_avisos", n=2) == traduzir("ui.ero.n_avisos", "en", n=2)
    assert Tradutor("en").casas is None   # sem casas: todos os dígitos (as janelas fora da principal)


def test_avisos_unicos_medidos_no_exato():
    """Dois avisos que só diferem além da 3.ª casa continuam dois; a repetição idêntica sai."""
    a = Aviso("aviso.choke_vc_fora", {"valor": 412.3456789, "maximo": 400.0})
    b = Aviso("aviso.choke_vc_fora", {"valor": 412.3456001, "maximo": 400.0})
    t = Tradutor("en", 3)
    unicos = avisos_unicos([a, b, a], t)
    assert len(unicos) == 2 and unicos[0] == unicos[1]   # na tela, iguais; no exato, diferentes


# ---- a janela principal -----------------------------------------------------------------------------
CASO = Caso(d=0.2, v_ls=1.25)


def _calcular(janela, qapp, caso: Caso):
    janela.acao_erosao.trigger()
    qapp.processEvents()
    dialogo = janela.dialogo_aberto
    dialogo.preencher(caso)
    dialogo.botao_calcular.click()
    qapp.processEvents()
    dialogo.close()
    return calcular(caso)


def test_nasce_com_3_e_o_menu_troca_e_grava(janela_principal, qapp, tmp_path):
    j = janela_principal
    assert j.t.casas == 3 and j.acoes_casas[3].isChecked()
    assert list(j.acoes_casas) == [*range(11), None]
    res = _calcular(j, qapp, CASO)
    tabela = j.resultados.tabela
    assert tabela.item(0, 1).text() == f"{res.e_lm_mm_ton:.3f}"
    assert exato(tabela.item(0, 1)) == tabela.item(0, 1).toolTip() == repr(res.e_lm_mm_ton)
    j.acoes_casas[5].trigger()
    qapp.processEvents()
    assert j.t.casas == 5 and tabela.item(0, 1).text() == f"{res.e_lm_mm_ton:.5f}"
    assert j.vista_modelo.t.casas == 5 and j.graficos.t.casas == 5
    assert j.configuracoes.value("casas_decimais") in (5, "5")
    j.acoes_casas[None].trigger()
    qapp.processEvents()
    assert tabela.item(0, 1).text() == repr(res.e_lm_mm_ton) and tabela.item(0, 1).toolTip() == ""
    assert j.configuracoes.value("casas_decimais") == "todas"


@pytest.mark.parametrize("gravado,esperado", [(None, 3), ("7", 7), ("todas", None), ("12", 3), ("x", 3)])
def test_a_escolha_gravada_volta(qapp, tmp_path, gravado, esperado):
    from gui.main import MainWindow

    ini = str(tmp_path / "config.ini")
    config = QSettings(ini, QSettings.Format.IniFormat)
    if gravado is not None:
        config.setValue("casas_decimais", gravado)
        config.sync()
    janela = MainWindow(QSettings(ini, QSettings.Format.IniFormat))
    try:
        assert janela.t.casas == esperado and janela.acoes_casas[esperado].isChecked()
    finally:
        janela.close()
        janela.deleteLater()
        qapp.processEvents()


def test_o_copy_das_tabelas_leva_o_exato(janela_principal, qapp):
    j = janela_principal
    res = _calcular(j, qapp, CASO)
    tabela = j.resultados.tabela
    tabela.clearSelection()
    texto = texto_exato(tabela)
    assert texto.splitlines()[0].split("\t")[1] == repr(res.e_lm_mm_ton)
    tabela.setCurrentCell(0, 1)
    acao = tabela.property("acao_copia_exata")
    acao.trigger()
    assert QGuiApplication.clipboard().text() == repr(res.e_lm_mm_ton) + "\n"
    assert acao.text() == j.t("ui.num.copiar_exato")


def test_messages_mostra_as_casas_e_copia_o_exato(janela_principal, qapp, tmp_path):
    j = janela_principal
    painel = j.mensagens
    painel.limpar()
    aviso = Aviso("aviso.choke_vc_fora", {"valor": 412.3456789, "maximo": 400.0})
    painel.mostrar_avisos([aviso_guardado(aviso)], "Choke 1", "")
    tela = "Throttling velocity 412.346 m/s is above the guidance table (400.000 m/s)."
    exato_ = "Throttling velocity 412.3456789 m/s is above the guidance table (400.0 m/s)."
    assert painel.tabela.item(0, 3).text() == tela and painel.tabela.item(0, 3).toolTip() == exato_
    assert painel.copiar().splitlines()[1].endswith("\t" + exato_)
    destino = tmp_path / "m.txt"
    painel.exportar(destino)
    assert destino.read_text(encoding="utf-8").splitlines()[1].endswith("\t" + exato_)
    j.definir_casas(1)   # as linhas antigas se escrevem de novo com as casas novas
    assert painel.tabela.item(0, 3).text() == "Throttling velocity 412.3 m/s is above the guidance table (400.0 m/s)."


def test_o_arquivo_guarda_o_numero_inteiro(janela_principal, qapp, tmp_path):
    """A escolha das casas é só da tela: o projeto salvo guarda as entradas inteiras."""
    j = janela_principal
    caso = Caso(d=0.15432, v_ls=1.25)   # 5 casas: as que o campo do D aceita (gui/widgets/campos_erosao.py)
    _calcular(j, qapp, caso)
    j.definir_casas(0)
    t = j.t
    entradas, rotulo = t("ui.prop.grupo.entradas"), t("ui.campo.d")
    assert j.propriedades.valor(entradas, rotulo) == "2e-01 m"            # 0 casas e |x| < 1: científica
    assert j.propriedades.valor_exato(entradas, rotulo) == "0.15432 m"
    destino = tmp_path / "p.json"
    assert j._gravar(destino)
    assert carregar(destino).analises[0].entradas["d"] == 0.15432
