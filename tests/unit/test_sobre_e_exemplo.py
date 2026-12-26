"""Help → About e File → Open example project, pela janela principal real."""
from __future__ import annotations

import json

import pytest
from PyQt6.QtWidgets import QLabel, QMessageBox

from core import analises as an
from core.versao_modelo import MODEL_VERSION
from gui import ajuda
from gui.dialogs.sobre import LICENCA, TERCEIROS, JanelaSobre
from gui.versao import VERSAO
from idiomas import LINGUAS, Tradutor


@pytest.mark.parametrize("lingua", LINGUAS)
def test_about(janela_principal, qapp, lingua):
    """As duas versões, a independência e o endereço do código, sem o nome da referência de cálculo (D-2026-12-18-2)."""
    j = janela_principal
    j.definir_idioma(lingua)
    j.acao_sobre.trigger()
    qapp.processEvents()
    janela, t = j.janela_sobre, j.t
    assert janela.isVisible() and janela.windowTitle() == t("ui.sobre.titulo")
    linhas = janela.versoes.text().split("\n")
    assert linhas[:2] == [t("ui.sobre.versao", versao=VERSAO), t("ui.sobre.modelo", versao=MODEL_VERSION)]
    escritos = " ".join(r.text() for r in janela.findChildren(QLabel))
    assert t("ui.sobre.independencia") in escritos and "github.com/ptksilva18" in escritos and "⟦" not in escritos
    assert "DNV" not in escritos and "O501" not in escritos
    janela.reject()


def test_about_le_a_licenca_e_diz_a_que_falta(qapp, tmp_path):
    """O texto do arquivo como está; sem ele, ou se ele não se lê, a página diz qual é, e a janela abre."""
    (tmp_path / LICENCA).write_text("A LICENÇA\n\nação ≤ 1\n", encoding="utf-8")
    t = Tradutor("pt")
    janela = JanelaSobre(t, "Erosion Rate", pasta=tmp_path)
    assert janela.textos[LICENCA].toPlainText() == "A LICENÇA\n\nação ≤ 1\n"
    assert janela.textos[TERCEIROS].toPlainText() == t("ui.sobre.ausente", caminho=tmp_path / TERCEIROS)
    assert all(texto.isReadOnly() for texto in janela.textos.values())
    (tmp_path / LICENCA).write_bytes(b"\xff\xfe\x00")
    outra = JanelaSobre(t, "Erosion Rate", pasta=tmp_path)
    assert outra.textos[LICENCA].toPlainText() == t("ui.sobre.ausente", caminho=tmp_path / LICENCA)


@pytest.mark.parametrize("lingua", LINGUAS)
def test_o_projeto_de_exemplo(janela_principal, qapp, lingua):
    """O dos manuais, inteiro, com o nome na língua da tela, sem arquivo e sem alteração por salvar."""
    j = janela_principal
    j.definir_idioma(lingua)
    j.acao_exemplo.trigger()
    qapp.processEvents()
    gravado = json.loads(ajuda.ARQUIVO_EXEMPLO.read_text(encoding="utf-8"))
    assert [a.para_dict() for a in j.projeto.analises] == gravado["analises"] and len(gravado["analises"]) > 5
    assert {a.tipo for a in j.projeto.analises} == set(an.TIPOS)
    assert j.projeto.nome == j.t("ui.exemplo.nome") and j.caminho is None and not j.alterado()
    assert j.mensagens.mensagens[-1].texto == j.t("ui.log.exemplo")


def test_salvar_o_exemplo_pergunta_onde(janela_principal, tmp_path):
    """O arquivo que vem com o programa nunca é gravado por cima."""
    j = janela_principal
    antes = ajuda.ARQUIVO_EXEMPLO.read_bytes()
    j.acao_exemplo.trigger()
    pedidos = []
    j._escolher_destino = lambda: pedidos.append(1) or tmp_path / "meu.json"
    assert j.salvar_projeto() and pedidos == [1] and (tmp_path / "meu.json").is_file()
    assert ajuda.ARQUIVO_EXEMPLO.read_bytes() == antes


def test_o_exemplo_nao_apaga_o_trabalho(janela_principal, monkeypatch, tmp_path):
    """Com alterações por salvar, a pergunta de sempre; e, sem o arquivo do exemplo, o erro vai à tela e ao Messages, e o projeto aberto fica."""
    j = janela_principal
    j.projeto.nome = "meu"
    j._perguntar_descartar = lambda: QMessageBox.StandardButton.Cancel
    j.acao_exemplo.trigger()
    assert j.projeto.nome == "meu" and not j.projeto.analises
    j._perguntar_descartar = lambda: QMessageBox.StandardButton.Discard
    erros = []
    monkeypatch.setattr(QMessageBox, "critical", lambda *a: erros.append(a[2]))
    j.arquivo_exemplo = tmp_path / "nao_ha.json"
    j.acao_exemplo.trigger()
    assert j.projeto.nome == "meu" and len(erros) == 1 and j.mensagens.mensagens[-1].gravidade == "erro"
