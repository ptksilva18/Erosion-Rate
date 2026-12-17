"""O painel de mensagens: os avisos do último cálculo (cada linha UMA vez) e o registro da sessão.

Por quê: um aviso repetido ensina o usuário a não ler avisos; um aviso real escondido é pior.
Só a repetição IDÊNTICA sai — nenhuma linha diferente some.
"""
from __future__ import annotations

from collections.abc import Iterable

from PyQt6.QtWidgets import QPlainTextEdit, QTabWidget, QVBoxLayout, QWidget


def linhas_unicas(linhas: Iterable[str]) -> list[str]:
    """As linhas na ordem da 1.ª aparição, sem a repetição idêntica (as vazias saem)."""
    vistas: set[str] = set()
    saida: list[str] = []
    for linha in linhas:
        texto = linha.rstrip()
        if texto and texto not in vistas:
            vistas.add(texto)
            saida.append(texto)
    return saida


class PainelMensagens(QWidget):
    """Duas abas: «Warnings» (o último cálculo, substituído a cada cálculo) e «Log» (acumula)."""

    TITULO_AVISOS = "WARNINGS (last calculation):"

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.abas = QTabWidget()
        self.avisos = QPlainTextEdit()
        self.avisos.setReadOnly(True)
        self.registro = QPlainTextEdit()
        self.registro.setReadOnly(True)
        self.abas.addTab(self.avisos, "Warnings")
        self.abas.addTab(self.registro, "Log")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.abas)

    def mostrar_avisos(self, linhas: Iterable[str]) -> list[str]:
        """Substitui os avisos pelos do último cálculo; devolve as linhas mostradas (para as réguas)."""
        unicas = linhas_unicas(linhas)
        corpo = [self.TITULO_AVISOS] + [f"- {linha}" for linha in unicas] if unicas else [self.TITULO_AVISOS, "- none"]
        self.avisos.setPlainText("\n".join(corpo))
        return unicas

    def registrar(self, texto: str) -> None:
        self.registro.appendPlainText(texto)
