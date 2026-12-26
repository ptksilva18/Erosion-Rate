"""Configuração comum das réguas: a GUI em modo offscreen, numa tela DECLARADA, e UMA aplicação Qt por processo."""
from __future__ import annotations

import atexit
import os
import sys
import traceback
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from tests.harness_janelas import (  # noqa: E402 (depois do sys.path)
    TELA_PADRAO,
    VARIAVEL_PLATAFORMA,
    aplicar_fonte,
    conferir_tela,
    configurar_tela,
    tela_e_das_reguas,
)

# A tela das réguas que rodam no próprio processo: 1920 × 1040 a 100 %, nunca a padrão do offscreen (800 × 600).
# As fontes do offscreen vão junto (no Windows ele não as acha sozinho: BUGS.md §32).
# Quem já definiu QT_QPA_PLATFORM (um depurador, outra plataforma) fica com a sua.
# Na corrida paralela o processo principal lê este arquivo primeiro: ele declara a tela, e os «workers» herdam a
# variável e o arquivo dela, que só o principal apaga, ao sair (os workers já acabaram).
if VARIAVEL_PLATAFORMA not in os.environ:
    atexit.register(configurar_tela(*TELA_PADRAO).unlink, missing_ok=True)


@pytest.fixture(scope="session")
def qapp():
    from PyQt6.QtWidgets import QApplication

    app = QApplication.instance() or QApplication([])
    if tela_e_das_reguas():
        conferir_tela(app, *TELA_PADRAO)  # a tela declarada foi aplicada — senão, nenhuma régua de tela prova nada
        aplicar_fonte(app)                # no Windows, a fonte do programa (a prova: test_fonte_das_reguas.py)
    yield app
    app.processEvents()


@pytest.fixture(autouse=True)
def _pergunta_de_descartar_respondida(monkeypatch):
    """A pergunta «salvar as alterações?» (MainWindow.pode_descartar) é um diálogo MODAL: no offscreen ninguém o
    responde e a régua travaria ao fechar uma janela com um caso calculado. Toda régua responde «Descartar»; a
    régua da própria pergunta (test_persistencia.py) troca a resposta na instância."""
    from PyQt6.QtWidgets import QMessageBox

    from gui.main import MainWindow

    monkeypatch.setattr(MainWindow, "_perguntar_descartar", lambda self: QMessageBox.StandardButton.Discard)


@pytest.fixture(autouse=True)
def _nenhum_erro_num_gesto(_pergunta_de_descartar_respondida, monkeypatch):
    """Um erro dentro do que um gesto chama (um botão, uma caixa, um relógio) não chega à régua: o Qt entrega-o ao `sys.excepthook`, o do pyqtgraph
    escreve-o no terminal, e a régua seguia verde. Aqui a régua em que ele acontece cai, com ele."""
    erros: list[str] = []
    monkeypatch.setattr(sys, "excepthook", lambda tipo, erro, onde: erros.append("".join(traceback.format_exception(tipo, erro, onde))))
    yield
    assert not erros, "\n".join(erros)


@pytest.fixture
def janela_principal(qapp, tmp_path):
    """A janela principal real, com as configurações num arquivo temporário (nunca as do usuário)."""
    from PyQt6.QtCore import QSettings

    from gui.main import MainWindow

    janela = MainWindow(QSettings(str(tmp_path / "config.ini"), QSettings.Format.IniFormat))
    janela.show()
    qapp.processEvents()
    yield janela
    if janela.dialogo_aberto is not None:
        janela.dialogo_aberto.close()
    janela.close()
    janela.deleteLater()
    qapp.processEvents()
