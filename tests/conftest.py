"""Configuração comum das réguas: a GUI em modo offscreen, numa tela DECLARADA, e UMA aplicação Qt por processo."""
from __future__ import annotations

import atexit
import os
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

# A tela das réguas que rodam no próprio processo: 1920 × 1040 a 100 %, nunca a padrão do offscreen (800 × 600).
# Quem já definiu QT_QPA_PLATFORM (um depurador, outra plataforma) fica com a sua.
TELA_PADRAO = (1920, 1040, 1.0)
_ARQUIVO_TELA: Path | None = None
if "QT_QPA_PLATFORM" not in os.environ:
    from tests.harness_janelas import configurar_tela

    _ARQUIVO_TELA = configurar_tela(*TELA_PADRAO)
    # o processo que não chega a criar a QApplication (um worker só de réguas sem tela) também apaga o seu
    atexit.register(_ARQUIVO_TELA.unlink, missing_ok=True)


@pytest.fixture(scope="session")
def qapp():
    from PyQt6.QtWidgets import QApplication

    app = QApplication.instance() or QApplication([])
    if _ARQUIVO_TELA is not None:
        from tests.harness_janelas import conferir_tela

        conferir_tela(app, *TELA_PADRAO)  # a tela declarada foi aplicada — senão, nenhuma régua de tela prova nada
        _ARQUIVO_TELA.unlink(missing_ok=True)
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
