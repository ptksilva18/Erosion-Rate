"""O painel de mensagens: UMA lista com tudo o que o programa diz — o registro, os avisos de cada cálculo e os
erros (de entrada, de cálculo, de arquivo) —, cada linha com a hora, a gravidade, a análise de origem e o texto.

Por quê (D-2026-12-18-5): o dono pediu «log e msg, erros etc… aqui». Um erro que aparece só dentro de uma janela
some quando ela fecha; aqui fica até o usuário limpar. Um aviso repetido ensina o usuário a não ler avisos: dentro
de um mesmo cálculo, só a repetição IDÊNTICA sai — nenhuma linha diferente some.

O texto de cada mensagem fica na língua em que foi escrito; a gravidade e os títulos acompanham a língua da tela.
Clicar numa linha que tem análise de origem avisa a janela principal (`origem_escolhida`), que seleciona a análise.
"""
from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QGuiApplication
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from gui.widgets.accessible_window import campo_escolha

INFO, AVISO, ERRO = "info", "aviso", "erro"
GRAVIDADES = (INFO, AVISO, ERRO)
TODAS = "todas"
FILTROS = (TODAS, INFO, AVISO, ERRO)
CHAVES_GRAVIDADE = {INFO: "ui.msg.gravidade.info", AVISO: "ui.msg.gravidade.aviso", ERRO: "ui.msg.gravidade.erro"}
CHAVES_FILTRO = {TODAS: "ui.msg.filtro.todas", INFO: "ui.msg.filtro.info", AVISO: "ui.msg.filtro.aviso",
                 ERRO: "ui.msg.filtro.erro"}
CHAVES_COLUNAS = ("ui.msg.col.hora", "ui.msg.col.gravidade", "ui.msg.col.origem", "ui.msg.col.texto")
COLUNA_TEXTO = 3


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


@dataclass(frozen=True)
class Mensagem:
    hora: str          # HH:MM:SS, hora local
    gravidade: str     # INFO, AVISO ou ERRO
    origem: str        # o nome da análise na hora da mensagem ("" = o programa)
    id_origem: str     # o identificador da análise ("" = nenhuma)
    texto: str


class PainelMensagens(QWidget):
    origem_escolhida = pyqtSignal(str)  # o identificador da análise da linha clicada

    def __init__(self, parent: QWidget | None = None, relogio: Callable[[], datetime] = datetime.now) -> None:
        super().__init__(parent)
        self._relogio = relogio
        self._t: Callable[..., str] = lambda chave, **_: chave
        self.mensagens: list[Mensagem] = []
        linha_filtro, self.filtro = campo_escolha([])
        self.rotulo_filtro = QLabel()
        self.botao_copiar = QPushButton()
        self.botao_exportar = QPushButton()
        self.botao_limpar = QPushButton()
        topo = QHBoxLayout()
        topo.setContentsMargins(0, 0, 0, 0)
        topo.addWidget(self.rotulo_filtro)
        topo.addWidget(linha_filtro)
        topo.addStretch(1)
        for botao in (self.botao_copiar, self.botao_exportar, self.botao_limpar):
            topo.addWidget(botao)
        self.tabela = QTableWidget(0, len(CHAVES_COLUNAS))
        self.tabela.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabela.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabela.setWordWrap(True)
        self.tabela.verticalHeader().setVisible(False)
        cabecalho = self.tabela.horizontalHeader()
        for coluna in range(COLUNA_TEXTO):
            cabecalho.setSectionResizeMode(coluna, QHeaderView.ResizeMode.ResizeToContents)
        cabecalho.setSectionResizeMode(COLUNA_TEXTO, QHeaderView.ResizeMode.Stretch)
        coluna = QVBoxLayout(self)
        coluna.setContentsMargins(0, 0, 0, 0)
        coluna.addLayout(topo)
        coluna.addWidget(self.tabela, 1)
        self.filtro.currentIndexChanged.connect(self._redesenhar)
        self.botao_copiar.clicked.connect(self.copiar)
        self.botao_limpar.clicked.connect(self.limpar)
        self.botao_exportar.clicked.connect(self._exportar_pela_tela)
        self.tabela.cellClicked.connect(self._clicou)
        self.traduzir(self._t)

    # ---- a língua -------------------------------------------------------------------------------
    def traduzir(self, t: Callable[..., str]) -> None:
        self._t = t
        self.rotulo_filtro.setText(t("ui.msg.filtro"))
        atual = self.filtro.currentData() or TODAS
        self.filtro.blockSignals(True)
        self.filtro.clear()
        for chave in FILTROS:
            self.filtro.addItem(t(CHAVES_FILTRO[chave]), chave)
        self.filtro.setCurrentIndex(FILTROS.index(atual))
        self.filtro.blockSignals(False)
        self.botao_copiar.setText(t("ui.msg.copiar"))
        self.botao_exportar.setText(t("ui.msg.exportar"))
        self.botao_limpar.setText(t("ui.msg.limpar"))
        self.tabela.setHorizontalHeaderLabels([t(c) for c in CHAVES_COLUNAS])
        self._redesenhar()

    # ---- escrever -------------------------------------------------------------------------------
    def registrar(self, texto: str, gravidade: str = INFO, origem: str = "", id_origem: str = "") -> Mensagem:
        if gravidade not in GRAVIDADES:
            raise ValueError(f"gravidade desconhecida: {gravidade!r}")
        mensagem = Mensagem(self._relogio().strftime("%H:%M:%S"), gravidade, origem, id_origem, texto)
        self.mensagens.append(mensagem)
        if self._passa(mensagem):
            self._acrescentar(mensagem)
        return mensagem

    def mostrar_avisos(self, linhas: Iterable[str], origem: str = "", id_origem: str = "") -> list[str]:
        """Os avisos de UM cálculo, cada linha uma vez; devolve as linhas registradas (para as réguas)."""
        unicas = linhas_unicas(linhas)
        for linha in unicas:
            self.registrar(linha, AVISO, origem, id_origem)
        return unicas

    def erro(self, texto: str, origem: str = "", id_origem: str = "") -> Mensagem:
        return self.registrar(texto, ERRO, origem, id_origem)

    def limpar(self) -> None:
        self.mensagens.clear()
        self._redesenhar()

    # ---- ler, copiar, exportar ----------------------------------------------------------------------
    def visiveis(self) -> list[Mensagem]:
        return [m for m in self.mensagens if self._passa(m)]

    def texto_tabulado(self, mensagens: Iterable[Mensagem] | None = None) -> str:
        """As mensagens (as visíveis, por padrão) em texto separado por tabulação, com o cabeçalho, uma por linha.
        Uma quebra de linha dentro do texto vira espaço, para cada mensagem caber em UMA linha."""
        t = self._t
        linhas = ["\t".join(t(c) for c in CHAVES_COLUNAS)]
        for m in self.visiveis() if mensagens is None else mensagens:
            campos = (m.hora, t(CHAVES_GRAVIDADE[m.gravidade]), m.origem, m.texto)
            linhas.append("\t".join(" ".join(c.split()) if "\n" in c or "\t" in c else c for c in campos))
        return "\n".join(linhas) + "\n"

    def copiar(self) -> str:
        texto = self.texto_tabulado()
        QGuiApplication.clipboard().setText(texto)
        return texto

    def exportar(self, caminho: Path) -> None:
        """Grava as mensagens visíveis em UTF-8 com quebra LF (o OSError sobe para quem chamou)."""
        Path(caminho).write_bytes(self.texto_tabulado().encode("utf-8"))

    def _escolher_destino(self) -> Path | None:
        """O diálogo do Export (isolado para as réguas)."""
        from PyQt6.QtWidgets import QFileDialog

        caminho, _ = QFileDialog.getSaveFileName(self, self._t("ui.msg.exportar_titulo"), "messages.txt",
                                                 self._t("ui.msg.exportar_filtro"))
        return Path(caminho) if caminho else None

    def _exportar_pela_tela(self) -> None:
        caminho = self._escolher_destino()
        if caminho is None:
            return
        try:
            self.exportar(caminho)
        except OSError as erro:
            self.erro(self._t("ui.msg.erro_exportar", nome=caminho.name, erro=erro))
            return
        self.registrar(self._t("ui.msg.exportado", caminho=caminho))

    # ---- a tabela -------------------------------------------------------------------------------
    def _passa(self, mensagem: Mensagem) -> bool:
        filtro = self.filtro.currentData() or TODAS
        return filtro == TODAS or mensagem.gravidade == filtro

    def _redesenhar(self) -> None:
        self.tabela.setRowCount(0)
        for mensagem in self.visiveis():
            self._acrescentar(mensagem)

    def _acrescentar(self, m: Mensagem) -> None:
        linha = self.tabela.rowCount()
        self.tabela.insertRow(linha)
        for coluna, texto in enumerate((m.hora, self._t(CHAVES_GRAVIDADE[m.gravidade]), m.origem, m.texto)):
            item = QTableWidgetItem(texto)
            item.setData(Qt.ItemDataRole.UserRole, m.id_origem)
            if coluna == COLUNA_TEXTO:
                item.setToolTip(texto)
            self.tabela.setItem(linha, coluna, item)
        self.tabela.resizeRowToContents(linha)
        self.tabela.scrollToBottom()

    def _clicou(self, linha: int, _coluna: int) -> None:
        item = self.tabela.item(linha, 0)
        ident = item.data(Qt.ItemDataRole.UserRole) if item is not None else ""
        if ident:
            self.origem_escolhida.emit(ident)
