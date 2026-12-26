"""O painel Properties: o resumo da análise selecionada na árvore do projeto (D-2026-12-18-5).

Mostra, em molduras: a análise (o tipo, o nome, o estado e o motivo de um erro), as entradas principais, os
resultados principais, os avisos do último cálculo e as dependências. Os números aparecem com as casas decimais
da tela; o valor exato (`repr`, a precisão inteira) fica na dica e no menu de contexto de cada valor
(D-2026-12-19-4). Os botões Edit… e Recalculate fazem o mesmo que os itens do menu Edit.

Por quê só o resumo, e não a edição no painel: as entradas de cada análise moram na janela dela, com as faixas, as
unidades e a validação; um segundo lugar de entrada seria uma segunda fonte de verdade. Editar campos simples aqui
fica para depois, se o dono quiser.
"""
from __future__ import annotations

from collections.abc import Sequence

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QGroupBox, QHBoxLayout, QLabel, QPushButton, QSizePolicy, QVBoxLayout, QWidget

from gui.widgets.accessible_window import alinhar_formularios, formulario, rotulo_longo
from gui.widgets.celulas import instalar_copia_rotulo
from idiomas import Tradutor

Grupo = tuple[str, Sequence[tuple[str, str]]]  # (o título da moldura, as linhas (rótulo, valor))
LETRAS_NOME = 19            # a largura da coluna dos nomes, em letras médias da fonte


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
        self.exatos: list[Grupo] = []
        self.mostrar_vazio("")

    def mostrar_vazio(self, texto: str) -> None:
        """Nada selecionado (ou a raiz do projeto): só o texto, sem botões."""
        self._limpar()
        self.grupos = []
        self.exatos = []
        self.vazio.setText(texto)
        self.vazio.setVisible(True)
        self.botao_editar.setVisible(False)
        self.botao_recalcular.setVisible(False)

    def mostrar(self, grupos: Sequence[Grupo], textos_botoes: tuple[str, str] | None = None,
                editar_ativo: bool = False, recalcular_ativo: bool = False,
                exatos: Sequence[Grupo] | None = None, t: Tradutor | None = None) -> None:
        """As molduras (uma moldura sem linhas não aparece). `textos_botoes` None = sem os botões (o projeto).

        `exatos`: as MESMAS molduras com os números em todos os dígitos (D-2026-12-19-4): cada valor mostra o texto
        de `grupos` e leva o de `exatos` na dica e no menu de contexto «Copy exact value». As duas listas têm de ter
        as mesmas linhas, na mesma ordem (ValueError, senão: um valor exato no lugar de outro seria um erro calado)."""
        self._limpar()
        self.grupos = [(titulo, list(linhas)) for titulo, linhas in grupos]
        self.exatos = ([(titulo, list(linhas)) for titulo, linhas in exatos] if exatos is not None
                       else [(titulo, list(linhas)) for titulo, linhas in self.grupos])
        if [len(l) for _, l in self.exatos] != [len(l) for _, l in self.grupos]:
            raise ValueError("as molduras exatas não correspondem às da tela")
        t = t if t is not None else Tradutor()
        self.vazio.setVisible(False)
        formularios = []
        for (titulo, linhas), (_, linhas_exatas) in zip(self.grupos, self.exatos):
            if not linhas:
                continue
            moldura = QGroupBox(titulo)
            form = formulario()
            moldura.setLayout(form)
            for (rotulo, valor), (_, valor_exato) in zip(linhas, linhas_exatas):
                campo = _valor(valor)
                instalar_copia_rotulo(campo, valor_exato, t)
                form.addRow(_nome(rotulo), campo)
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

    def valor_exato(self, titulo: str, rotulo: str) -> str | None:
        """O valor EXATO (a dica e o Copy) da linha de rótulo `rotulo` na moldura `titulo`; None se não há. O
        rótulo procurado é o da tela (o mesmo nas duas listas quando não tem número)."""
        for (grupo, linhas), (_, exatas) in zip(self.grupos, self.exatos):
            if grupo == titulo:
                for (nome, _valor_tela), (_, valor) in zip(linhas, exatas):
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


class RotuloInteiro(QLabel):
    """Um texto que quebra a linha e nunca fica mais baixo do que ele pede na largura que tem.

    O QFormLayout calcula a altura da linha com uma largura que não é sempre a que dá ao campo: com o painel na altura que o
    próprio layout pedia, 18 das 844 linhas do projeto de exemplo ficavam cortadas (BUGS.md §53). A altura na largura REAL
    entra aqui como mínimo, a cada mudança de largura ou de texto."""

    def __init__(self, texto: str) -> None:
        super().__init__(texto)
        self.setWordWrap(True)
        self.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

    def resizeEvent(self, evento) -> None:  # noqa: N802 (nome do Qt)
        super().resizeEvent(evento)
        self._pedir_altura()

    def setText(self, texto: str) -> None:  # noqa: N802 (nome do Qt)
        super().setText(texto)
        self._pedir_altura()

    def _pedir_altura(self) -> None:
        antes = self.minimumHeight()
        self.setMinimumHeight(0)              # a altura que o Qt calcula nunca é menor que o mínimo já posto: alargado, o texto não encolhia
        altura = max(self.heightForWidth(self.width()), 0)
        self.setMinimumHeight(altura)
        if altura != antes:
            self.updateGeometry()


def _nome(texto: str) -> QLabel:
    """O nome de uma linha. Um mais comprido que LETRAS_NOME quebra a linha: a coluna dos nomes tem a largura do maior deles em
    todas as molduras, e um só punha os valores fora do painel, na largura em que ele nasce."""
    rotulo = QLabel(texto)
    maximo = LETRAS_NOME * rotulo.fontMetrics().averageCharWidth()
    if rotulo.sizeHint().width() > maximo:
        rotulo = RotuloInteiro(texto)
        rotulo.setFixedWidth(maximo)
    return rotulo


def _valor(texto: str) -> QLabel:
    """O valor de uma linha: quebra na largura do painel e ESTICA até ela.

    O formulário só alarga os campos de política Expanding (ExpandingFieldsGrow); o QLabel nasce Preferred e
    ficava na largura da sua dica, estreito, e a altura pedida nessa largura passava da que a linha recebia: o
    texto aparecia cortado («Name: Route 1 —», captura da fase 3; medido em arquivos/261218_mede_propriedades.py).
    """
    rotulo = RotuloInteiro(texto)
    politica = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
    politica.setHeightForWidth(True)
    rotulo.setSizePolicy(politica)
    return rotulo
