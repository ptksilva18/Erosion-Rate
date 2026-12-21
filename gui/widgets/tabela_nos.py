"""A tabela dos nós de uma rota (a janela da rota, gui/dialogs/rota.py): x, y, z [m], o componente do nó e o R da
curva [diâmetros], uma linha por nó, na ordem do escoamento (o 1.º nó é a ENTRADA, o último a SAÍDA); os botões
Adicionar, Inserir, Remover, Inverter o sentido (a ordem dos nós ao contrário) e Importar CSV.

Os números são TEXTO digitado e lido por core.geometria.rota_csv.ler_numero (o ponto decimal, nada adivinhado) e
mostrados em repr: a tabela não arredonda (uma caixa numérica de N casas cortaria a coordenada importada). O
componente escolhe-se numa caixa por linha, com os nomes traduzidos; o R só se edita na curva — trocar a curva por
outro componente limpa o R da linha, à vista (o R de outro componente seria recusado pela rota).
"""
from __future__ import annotations

from collections.abc import Callable

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QHBoxLayout,
    QPushButton,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from core.dnv.avisos import ErroEntrada
from core.geometria.rota import COMPONENTES_NO
from core.geometria.rota_csv import ler_numero
from gui.widgets.accessible_window import CaixaEscolha
from gui.widgets.colunas import largura_coluna, sem_quebra
from idiomas import Tradutor

COL_X, COL_Y, COL_Z, COL_COMPONENTE, COL_R = range(5)
COLUNAS_NUMERO = ((COL_X, "x"), (COL_Y, "y"), (COL_Z, "z"))
LINHAS_MINIMAS = 6  # o mínimo FUNCIONAL da tabela (regra H): o cabeçalho e seis nós à vista


class TabelaNos(QWidget):
    def __init__(self, t: Tradutor, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.t = t
        self.tabela = QTableWidget(0, 5)
        self.tabela.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabela.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        sem_quebra(self.tabela, (COL_X, COL_Y, COL_Z, COL_R))
        self.tabela.horizontalHeader().setStretchLastSection(True)
        self.tabela.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.botao_adicionar = QPushButton()
        self.botao_inserir = QPushButton()
        self.botao_remover = QPushButton()
        self.botao_importar = QPushButton()
        self.botao_inverter = QPushButton()
        botoes = QHBoxLayout()
        for botao in (self.botao_adicionar, self.botao_inserir, self.botao_remover, self.botao_inverter,
                      self.botao_importar):
            botoes.addWidget(botao)
        botoes.addStretch(1)
        coluna = QVBoxLayout(self)
        coluna.setContentsMargins(0, 0, 0, 0)
        coluna.addWidget(self.tabela, 1)
        coluna.addLayout(botoes)
        self.botao_adicionar.clicked.connect(lambda: self.inserir(self.tabela.rowCount()))
        self.botao_inserir.clicked.connect(lambda: self.inserir(max(self.tabela.currentRow(), 0)))
        self.botao_remover.clicked.connect(self.remover)
        self.botao_inverter.clicked.connect(self.inverter)
        self.ao_importar: Callable[[], None] | None = None
        self.botao_importar.clicked.connect(lambda: self.ao_importar() if self.ao_importar else None)
        self.tabela.itemChanged.connect(lambda _item: self._medir())  # o número digitado aparece inteiro
        self.traduzir(t)

    # ---- os textos ------------------------------------------------------------------------------
    def traduzir(self, t: Tradutor) -> None:
        self.t = t
        self.tabela.setHorizontalHeaderLabels([t("ui.rota.col.x"), t("ui.rota.col.y"), t("ui.rota.col.z"),
                                               t("ui.rota.col.componente"), t("ui.rota.col.r")])
        for botao, chave in ((self.botao_adicionar, "ui.rota.adicionar"), (self.botao_inserir, "ui.rota.inserir"),
                             (self.botao_remover, "ui.rota.remover"), (self.botao_inverter, "ui.rota.inverter"),
                             (self.botao_importar, "ui.rota.importar")):
            botao.setText(t(chave))
        for linha in range(self.tabela.rowCount()):
            caixa = self.caixa(linha)
            atual = caixa.currentData()
            caixa.blockSignals(True)
            caixa.clear()
            self._preencher(caixa)
            caixa.setCurrentIndex(caixa.findData(atual))
            caixa.blockSignals(False)
        self._medir()

    def _preencher(self, caixa: QComboBox) -> None:
        for chave in COMPONENTES_NO:
            caixa.addItem(self.t("ui.rota.sem_componente") if not chave else self.t("componente." + chave), chave)

    def _medir(self) -> None:
        """As colunas na largura do cabeçalho e do texto (BUGS.md §11); a do componente, na da caixa mais larga."""
        for coluna in (COL_X, COL_Y, COL_Z):
            self.tabela.setColumnWidth(coluna, largura_coluna(self.tabela, coluna))
        caixas = [self.caixa(i).sizeHint().width() for i in range(self.tabela.rowCount())
                  if self.caixa(i) is not None]
        if not caixas:
            modelo = CaixaEscolha()
            self._preencher(modelo)
            caixas = [modelo.sizeHint().width()]
        cabecalho = self.tabela.horizontalHeader().sectionSizeHint(COL_COMPONENTE)
        self.tabela.setColumnWidth(COL_COMPONENTE, max([cabecalho] + caixas))
        altura = (self.tabela.horizontalHeader().sizeHint().height() + LINHAS_MINIMAS
                  * self.tabela.verticalHeader().defaultSectionSize() + 2 * self.tabela.frameWidth())
        self.tabela.setMinimumHeight(altura)

    # ---- as linhas ------------------------------------------------------------------------------
    def caixa(self, linha: int) -> QComboBox:
        return self.tabela.cellWidget(linha, COL_COMPONENTE)

    def inserir(self, linha: int, no: dict | None = None) -> None:
        """Uma linha nova em `linha` (vazia, ou com o nó dado). Os sinais da tabela calam durante a montagem: a linha
        ainda sem a caixa do componente não pode ser medida (`_medir` roda uma vez, no fim)."""
        self.tabela.blockSignals(True)
        try:
            self._montar_linha(linha, no)
        finally:
            self.tabela.blockSignals(False)
        self._medir()

    def _montar_linha(self, linha: int, no: dict | None) -> None:
        self.tabela.insertRow(linha)
        for coluna in (COL_X, COL_Y, COL_Z, COL_R):
            self.tabela.setItem(linha, coluna, QTableWidgetItem(""))
        caixa = CaixaEscolha()
        self._preencher(caixa)
        self.tabela.setCellWidget(linha, COL_COMPONENTE, caixa)
        caixa.currentIndexChanged.connect(lambda _i, c=caixa: self._ao_trocar(c))
        if no is not None:
            for coluna, eixo in COLUNAS_NUMERO:
                self.tabela.item(linha, coluna).setText(repr(float(no[eixo])))
            caixa.setCurrentIndex(caixa.findData(no["componente"]))
            if no["r"] is not None:
                self.tabela.item(linha, COL_R).setText(repr(float(no["r"])))
        self._ao_trocar(caixa)
        self.tabela.setCurrentCell(linha, COL_X)

    def remover(self) -> None:
        linha = self.tabela.currentRow()
        if 0 <= linha < self.tabela.rowCount():
            self.tabela.removeRow(linha)
            self._medir()

    def inverter(self) -> None:
        """O sentido do escoamento ao contrário: a ordem dos nós invertida, cada nó com o SEU texto (as células como
        estão, mesmo uma que ainda não é número), o seu componente e o seu R. A entrada vira a saída e vice-versa; a
        posição dos componentes é conferida pela rota no Calcular (a redução, por exemplo, só vale no último nó)."""
        n = self.tabela.rowCount()
        linhas = [([self.tabela.item(i, c).text() for c, _eixo in COLUNAS_NUMERO], self.caixa(i).currentData(),
                   self.tabela.item(i, COL_R).text()) for i in range(n)]
        self.tabela.blockSignals(True)
        try:
            for i, (coordenadas, componente, r) in enumerate(reversed(linhas)):
                for (coluna, _eixo), texto in zip(COLUNAS_NUMERO, coordenadas):
                    self.tabela.item(i, coluna).setText(texto)
                caixa = self.caixa(i)
                caixa.setCurrentIndex(caixa.findData(componente))
                self._ao_trocar(caixa)   # o R editável só na curva (o sinal da caixa não vem se o índice é o mesmo)
                self.tabela.item(i, COL_R).setText(r)
        finally:
            self.tabela.blockSignals(False)
        self._medir()

    def _linha_da_caixa(self, caixa: QComboBox) -> int:
        for linha in range(self.tabela.rowCount()):
            if self.caixa(linha) is caixa:
                return linha
        return -1

    def _ao_trocar(self, caixa: QComboBox) -> None:
        linha = self._linha_da_caixa(caixa)
        if linha < 0:
            return
        item = self.tabela.item(linha, COL_R)
        curva = caixa.currentData() == "curva"
        if not curva:
            item.setText("")
        bandeiras = item.flags()
        editavel = Qt.ItemFlag.ItemIsEditable | Qt.ItemFlag.ItemIsEnabled
        item.setFlags(bandeiras | editavel if curva else bandeiras & ~editavel)

    # ---- a tela ↔ os nós ------------------------------------------------------------------------
    def definir(self, nos: list[dict]) -> None:
        self.tabela.setRowCount(0)
        for linha, no in enumerate(nos):
            self.inserir(linha, no)
        self._medir()

    def ler(self) -> list[dict]:
        """Os nós como a rota os guarda (core.geometria.rota.CHAVES_NO). Uma célula que não é um número decimal
        para a leitura (ErroEntrada com o nó e a coluna); a posição dos componentes é conferida pela rota."""
        nos: list[dict] = []
        for linha in range(self.tabela.rowCount()):
            no: dict = {}
            for coluna, eixo in COLUNAS_NUMERO:
                texto = self.tabela.item(linha, coluna).text()
                valor = ler_numero(texto)
                if valor is None:
                    self.tabela.setCurrentCell(linha, coluna)   # a célula recusada fica marcada
                    raise ErroEntrada("erro.rota.celula", no=linha + 1, campo=eixo, texto=texto)
                no[eixo] = valor
            no["componente"] = self.caixa(linha).currentData()
            texto_r = self.tabela.item(linha, COL_R).text()
            if texto_r.strip():
                r = ler_numero(texto_r)
                if r is None:
                    self.tabela.setCurrentCell(linha, COL_R)
                    raise ErroEntrada("erro.rota.celula", no=linha + 1, campo="R", texto=texto_r)
                no["r"] = r
            else:
                no["r"] = None
            nos.append(no)
        return nos
