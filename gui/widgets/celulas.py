"""Os valores numéricos das tabelas e do Properties com as casas da tela, e o valor EXATO à mão (D-2026-12-19-4).

A escolha do dono (o cartão da fase 5): a tela mostra N casas decimais (View → Decimal places, idiomas/numeros.py),
e o valor exato — o `repr`, a precisão inteira do float — fica na DICA de cada valor e no COPY. Aqui moram as peças
que fazem isso em todo lugar do mesmo jeito:

- `celula(texto, exato)` / `celula_numero(valor, t)`: a célula com o texto da tela, a dica e o valor exato guardado
  no papel `PAPEL_EXATO` (a dica só aparece quando o texto mostrado difere do exato);
- `instalar_copia(tabela, t)`: Ctrl+C e o menu de contexto «Copy exact values» copiam as células selecionadas
  (todas, sem seleção) pelo valor exato, em linhas separadas por LF e colunas por tabulação;
- `instalar_copia_rotulo(rotulo, exato, t)`: o mesmo no valor de uma linha do Properties.
Nada aqui calcula: o número vem pronto do domínio; só o texto muda.
"""
from __future__ import annotations

from PyQt6.QtCore import QPoint, Qt
from PyQt6.QtGui import QAction, QGuiApplication, QKeySequence
from PyQt6.QtWidgets import QLabel, QMenu, QTableWidget, QTableWidgetItem

from idiomas import Tradutor

PAPEL_EXATO = Qt.ItemDataRole.UserRole + 7   # o texto exato da célula (UserRole já serve a outras tabelas)


def celula(texto: str, exato: str | None = None) -> QTableWidgetItem:
    """A célula com `texto` na tela e `exato` guardado (e na dica, quando difere). `exato` None = o próprio texto."""
    item = QTableWidgetItem(texto)
    exato = texto if exato is None else exato
    item.setData(PAPEL_EXATO, exato)
    if exato != texto:
        item.setToolTip(exato)
    return item


def celula_numero(valor: float, t: Tradutor) -> QTableWidgetItem:
    """A célula de um número: as casas da tela no texto, o `repr` na dica e no Copy."""
    return celula(t.numero(valor), repr(valor))


def celula_valor(valor: float | str | tuple[str, str], t: Tradutor) -> QTableWidgetItem:
    """A célula de um valor de qualquer tipo: um número (`celula_numero`); um par (o texto da tela, o exato); um texto,
    com o exato dele quando é um TextoDuplo."""
    if isinstance(valor, tuple):
        return celula(*valor)
    if isinstance(valor, str):
        return celula(valor, exato_de(valor))
    return celula_numero(valor, t)


def exato(item: QTableWidgetItem | None) -> str:
    """O texto exato de uma célula (o mostrado, se a célula não guardou outro)."""
    if item is None:
        return ""
    guardado = item.data(PAPEL_EXATO)
    return guardado if isinstance(guardado, str) else item.text()


def texto_exato(tabela: QTableWidget, so_selecao: bool = True) -> str:
    """As células selecionadas (ou todas, sem seleção ou com `so_selecao` falso) pelo valor exato: as colunas por
    tabulação, as linhas por LF, na ordem da tabela; o retângulo que cobre a seleção, com as células de fora vazias."""
    selecionadas = {(i.row(), i.column()) for i in tabela.selectedIndexes()} if so_selecao else set()
    if selecionadas:
        linhas = sorted({r for r, _ in selecionadas})
        colunas = sorted({c for _, c in selecionadas})
    else:
        linhas = list(range(tabela.rowCount()))
        colunas = list(range(tabela.columnCount()))
        selecionadas = {(r, c) for r in linhas for c in colunas}
    saida = []
    for r in linhas:
        saida.append("\t".join(exato(tabela.item(r, c)) if (r, c) in selecionadas else "" for c in colunas))
    return "\n".join(saida) + ("\n" if saida else "")


def copiar(tabela: QTableWidget) -> str:
    texto = texto_exato(tabela)
    QGuiApplication.clipboard().setText(texto)
    return texto


def instalar_copia(tabela: QTableWidget, t: Tradutor) -> QAction:
    """Ctrl+C e o menu de contexto copiam o valor exato. Devolve a ação (o texto dela segue a língua:
    `traduzir_copia`)."""
    acao = QAction(t("ui.num.copiar_exato"), tabela)
    acao.setShortcut(QKeySequence(QKeySequence.StandardKey.Copy))
    acao.setShortcutContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
    acao.triggered.connect(lambda _marcada=False: copiar(tabela))
    tabela.addAction(acao)
    tabela.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
    tabela.customContextMenuRequested.connect(lambda posicao: _menu(tabela, acao, posicao))
    tabela.setProperty("acao_copia_exata", acao)
    return acao


def traduzir_copia(tabela: QTableWidget, t: Tradutor) -> None:
    acao = tabela.property("acao_copia_exata")
    if isinstance(acao, QAction):
        acao.setText(t("ui.num.copiar_exato"))


def _menu(tabela: QTableWidget, acao: QAction, posicao: QPoint) -> None:
    menu = QMenu(tabela)
    menu.addAction(acao)
    menu.exec(tabela.viewport().mapToGlobal(posicao))


class TextoDuplo(str):
    """Um texto da tela (com as casas escolhidas) que leva junto o mesmo texto com todos os dígitos (`exato`):
    o texto abaixo de um gráfico mostra o primeiro e põe o segundo na dica."""

    exato: str

    def __new__(cls, tela: str, exato: str) -> TextoDuplo:
        texto = super().__new__(cls, tela)
        texto.exato = exato
        return texto


def exato_de(texto: str) -> str:
    """O texto exato de um TextoDuplo; outro texto é o seu próprio exato."""
    return getattr(texto, "exato", texto)


def juntar(partes: list[str], separador: str = "\n") -> TextoDuplo:
    """As partes juntas, na tela e no exato (um `"\\n".join` que não perde o texto exato)."""
    return TextoDuplo(separador.join(partes), separador.join(exato_de(p) for p in partes))


class TradutorDuplo:
    """Um tradutor que devolve TextoDuplo: o texto com as casas da tela e, junto, com todos os dígitos. Um parâmetro
    que já é TextoDuplo (um erro dentro de uma linha) entra no exato pelo seu exato."""

    def __init__(self, t: Tradutor) -> None:
        self.t = t
        self._exato = t.exato()
        self.lingua = t.lingua
        self.casas = t.casas

    def __call__(self, chave: str, /, **params) -> TextoDuplo:
        return TextoDuplo(self.t(chave, **params), self._exato(chave, **{n: exato_de(v) if isinstance(v, str) else v
                                                                          for n, v in params.items()}))

    def numero(self, valor: float) -> str:
        return self.t.numero(valor)

    def exato(self) -> Tradutor:
        return self._exato


def dica_exata(rotulo: QLabel, texto: str) -> None:
    """O texto na tela e o exato na dica (sem dica quando são iguais)."""
    rotulo.setText(texto)
    exato = exato_de(texto)
    rotulo.setToolTip(exato if exato != texto else "")


def instalar_copia_rotulo(rotulo: QLabel, texto_exato_: str, t: Tradutor) -> None:
    """O valor de uma linha do Properties: a dica e o menu de contexto «Copy exact value» com o texto exato."""
    if texto_exato_ != rotulo.text():
        rotulo.setToolTip(texto_exato_)
    rotulo.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)

    def abrir(posicao: QPoint) -> None:
        menu = QMenu(rotulo)
        acao = menu.addAction(t("ui.num.copiar_exato"))
        acao.triggered.connect(lambda _marcada=False: QGuiApplication.clipboard().setText(texto_exato_))
        menu.exec(rotulo.mapToGlobal(posicao))

    rotulo.customContextMenuRequested.connect(abrir)
