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
        self.titulo_avisos = self.TITULO_AVISOS
        self.texto_nenhum = "none"
        self._ultimas: list[str] | None = None  # as linhas do último cálculo (para retraduzir o título)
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

    def definir_textos(self, titulo_avisos: str, nenhum: str, aba_avisos: str, aba_registro: str) -> None:
        """Os textos fixos do painel na língua escolhida (os avisos já mostrados mantêm o texto deles)."""
        self.titulo_avisos, self.texto_nenhum = titulo_avisos, nenhum
        self.abas.setTabText(0, aba_avisos)
        self.abas.setTabText(1, aba_registro)
        if self._ultimas is not None:
            self._escrever(self._ultimas)

    def mostrar_avisos(self, linhas: Iterable[str]) -> list[str]:
        """Substitui os avisos pelos do último cálculo; devolve as linhas mostradas (para as réguas)."""
        unicas = linhas_unicas(linhas)
        self._ultimas = unicas
        self._escrever(unicas)
        return unicas

    def _escrever(self, unicas: list[str]) -> None:
        if unicas:
            corpo = [self.titulo_avisos] + [f"- {linha}" for linha in unicas]
        else:
            corpo = [self.titulo_avisos, f"- {self.texto_nenhum}"]
        self.avisos.setPlainText("\n".join(corpo))

    def registrar(self, texto: str) -> None:
        self.registro.appendPlainText(texto)
