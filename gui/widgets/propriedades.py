"""O painel Properties: o resumo da análise selecionada na árvore do projeto (D-2026-12-18-5).

Mostra, em molduras: a análise (o tipo, o nome, o estado e o motivo de um erro), as entradas principais, os
resultados principais, os avisos do último cálculo e as dependências. Os números aparecem em `repr` (a precisão
inteira, como as tabelas de resultado). Os botões Edit… e Recalculate fazem o mesmo que os itens do menu Edit.

Por quê só o resumo, e não a edição no painel: as entradas de cada análise moram na janela dela, com as faixas, as
unidades e a validação; um segundo lugar de entrada seria uma segunda fonte de verdade. Editar campos simples aqui
fica para depois, se o dono quiser.
"""
from __future__ import annotations

from collections.abc import Sequence

from PyQt6.QtWidgets import QGroupBox, QHBoxLayout, QLabel, QPushButton, QSizePolicy, QVBoxLayout, QWidget

from gui.widgets.accessible_window import alinhar_formularios, formulario, rotulo_longo

Grupo = tuple[str, Sequence[tuple[str, str]]]  # (o título da moldura, as linhas (rótulo, valor))


class PainelPropriedades(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.vazio = rotulo_longo("")
        self.botao_editar = QPushButton()
        self.botao_recalcular = QPushButton()
        botoes = QHBoxLayout()
        botoes.setContentsMargins(0, 0, 0, 0)
        botoes.addWidget(self.botao_editar)
        botoes.addWidget(self.botao_recalcular)
        botoes.addStretch(1)
        self._molduras = QVBoxLayout()
        self._molduras.setContentsMargins(0, 0, 0, 0)
        coluna = QVBoxLayout(self)
        coluna.addWidget(self.vazio)
        coluna.addLayout(self._molduras)
        coluna.addLayout(botoes)
        coluna.addStretch(1)
        self.grupos: list[Grupo] = []
        self.mostrar_vazio("")

    def mostrar_vazio(self, texto: str) -> None:
        """Nada selecionado (ou a raiz do projeto): só o texto, sem botões."""
        self._limpar()
        self.grupos = []
        self.vazio.setText(texto)
        self.vazio.setVisible(True)
        self.botao_editar.setVisible(False)
        self.botao_recalcular.setVisible(False)

    def mostrar(self, grupos: Sequence[Grupo], textos_botoes: tuple[str, str] | None = None,
                editar_ativo: bool = False, recalcular_ativo: bool = False) -> None:
        """As molduras (uma moldura sem linhas não aparece). `textos_botoes` None = sem os botões (o projeto)."""
        self._limpar()
        self.grupos = [(titulo, list(linhas)) for titulo, linhas in grupos]
        self.vazio.setVisible(False)
        formularios = []
        for titulo, linhas in self.grupos:
            if not linhas:
                continue
            moldura = QGroupBox(titulo)
            form = formulario()
            moldura.setLayout(form)
            for rotulo, valor in linhas:
                form.addRow(QLabel(rotulo), _valor(valor))
            self._molduras.addWidget(moldura)
            formularios.append(form)
        if formularios:
            alinhar_formularios(*formularios)
        com_botoes = textos_botoes is not None
        self.botao_editar.setVisible(com_botoes)
        self.botao_recalcular.setVisible(com_botoes)
        if textos_botoes is not None:
            self.botao_editar.setText(textos_botoes[0])
            self.botao_recalcular.setText(textos_botoes[1])
        self.botao_editar.setEnabled(com_botoes and editar_ativo)
        self.botao_recalcular.setEnabled(com_botoes and recalcular_ativo)

    def valor(self, titulo: str, rotulo: str) -> str | None:
        """O valor mostrado na moldura `titulo` para o `rotulo` (para as réguas); None se não há."""
        for grupo, linhas in self.grupos:
            if grupo == titulo:
                for nome, valor in linhas:
                    if nome == rotulo:
                        return valor
        return None

    def _limpar(self) -> None:
        """As molduras anteriores saem JÁ da tela: o deleteLater só apaga quando o laço de eventos volta, e até lá
        a moldura velha ficaria desenhada por baixo da nova."""
        while self._molduras.count():
            item = self._molduras.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.hide()
                widget.setParent(None)
                widget.deleteLater()


def _valor(texto: str) -> QLabel:
    """O valor de uma linha: quebra na largura do painel e ESTICA até ela.

    O formulário só alarga os campos de política Expanding (ExpandingFieldsGrow); o QLabel nasce Preferred e
    ficava na largura da sua dica, estreito, e a altura pedida nessa largura passava da que a linha recebia: o
    texto aparecia cortado («Name: Route 1 —», captura da fase 3; medido em arquivos/261218_mede_propriedades.py).
    """
    rotulo = rotulo_longo(texto)
    politica = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
    politica.setHeightForWidth(True)
    rotulo.setSizePolicy(politica)
    return rotulo
