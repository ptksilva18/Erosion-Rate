"""As tabelas da janela do riser (gui/dialogs/riser.py):

  TabelaPontos  — os pontos do perfil: x, y, z [m], do topo para o fundo; Adicionar, Inserir, Remover, Importar CSV;
  TabelaCamadas — as camadas da seção, de dentro para fora: o tipo e a espessura [mm]; Adicionar, Inserir, Remover.

Os números são TEXTO digitado e lido por core.geometria.rota_csv.ler_numero (o ponto decimal, nada adivinhado) e
mostrados em repr, como na tabela dos nós da rota (gui/widgets/tabela_nos.py): a tabela não arredonda.
"""
from __future__ import annotations

from collections.abc import Callable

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
from core.geometria.riser import CAMADAS, CHAVES_PONTO
from core.geometria.rota_csv import ler_numero
from gui.widgets.accessible_window import CaixaEscolha
from gui.widgets.colunas import largura_coluna, sem_quebra
from idiomas import Tradutor

LINHAS_MINIMAS = 6  # o mínimo FUNCIONAL de cada tabela (regra H): o cabeçalho e seis linhas à vista


def altura_minima(tabela: QTableWidget) -> int:
    return (tabela.horizontalHeader().sizeHint().height() + LINHAS_MINIMAS * tabela.verticalHeader().defaultSectionSize()
            + 2 * tabela.frameWidth())


class TabelaComBotoes(QWidget):
    """A tabela e a fileira de botões; as filhas dizem as colunas e as linhas (também a do ensaio de material:
    gui/widgets/tabela_ensaio.py)."""

    def __init__(self, colunas: int, com_importar: bool, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.tabela = QTableWidget(0, colunas)
        self.tabela.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabela.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tabela.horizontalHeader().setStretchLastSection(True)
        self.tabela.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.botao_adicionar = QPushButton()
        self.botao_inserir = QPushButton()
        self.botao_remover = QPushButton()
        self.botao_importar = QPushButton() if com_importar else None
        botoes = QHBoxLayout()
        for botao in (self.botao_adicionar, self.botao_inserir, self.botao_remover, self.botao_importar):
            if botao is not None:
                botoes.addWidget(botao)
        botoes.addStretch(1)
        coluna = QVBoxLayout(self)
        coluna.setContentsMargins(0, 0, 0, 0)
        coluna.addWidget(self.tabela, 1)
        coluna.addLayout(botoes)
        self.botao_adicionar.clicked.connect(lambda: self.inserir(self.tabela.rowCount()))
        self.botao_inserir.clicked.connect(lambda: self.inserir(max(self.tabela.currentRow(), 0)))
        self.botao_remover.clicked.connect(self.remover)
        self.ao_importar: Callable[[], None] | None = None
        if self.botao_importar is not None:
            self.botao_importar.clicked.connect(lambda: self.ao_importar() if self.ao_importar else None)
        self.tabela.itemChanged.connect(lambda _item: self._medir())

    def inserir(self, linha: int, dado: dict | None = None) -> None:
        self.tabela.blockSignals(True)
        try:
            self._montar_linha(linha, dado)
        finally:
            self.tabela.blockSignals(False)
        self.tabela.setCurrentCell(linha, 0)
        self._medir()

    def remover(self) -> None:
        linha = self.tabela.currentRow()
        if 0 <= linha < self.tabela.rowCount():
            self.tabela.removeRow(linha)
            self._medir()

    def definir(self, dados: list[dict]) -> None:
        self.tabela.blockSignals(True)
        try:
            self.tabela.setRowCount(0)
            for linha, dado in enumerate(dados):
                self._montar_linha(linha, dado)
        finally:
            self.tabela.blockSignals(False)
        self._medir()

    def _montar_linha(self, linha: int, dado: dict | None) -> None:
        raise NotImplementedError

    def _medir(self) -> None:
        raise NotImplementedError


class TabelaPontos(TabelaComBotoes):
    def __init__(self, t: Tradutor, parent: QWidget | None = None) -> None:
        super().__init__(len(CHAVES_PONTO), True, parent)
        sem_quebra(self.tabela, range(len(CHAVES_PONTO)))
        self.traduzir(t)

    def traduzir(self, t: Tradutor) -> None:
        self.t = t
        self.tabela.setHorizontalHeaderLabels([t("ui.rota.col." + e) for e in CHAVES_PONTO])
        for botao, chave in ((self.botao_adicionar, "ui.riser.adicionar_ponto"),
                             (self.botao_inserir, "ui.riser.inserir_ponto"),
                             (self.botao_remover, "ui.riser.remover_ponto"), (self.botao_importar, "ui.rota.importar")):
            botao.setText(t(chave))
        self._medir()

    def _montar_linha(self, linha: int, dado: dict | None) -> None:
        self.tabela.insertRow(linha)
        for coluna, eixo in enumerate(CHAVES_PONTO):
            self.tabela.setItem(linha, coluna, QTableWidgetItem(repr(float(dado[eixo])) if dado is not None else ""))

    def _medir(self) -> None:
        for coluna in range(len(CHAVES_PONTO)):
            self.tabela.setColumnWidth(coluna, largura_coluna(self.tabela, coluna))
        self.tabela.setMinimumHeight(altura_minima(self.tabela))

    def ler(self) -> list[dict]:
        """Os pontos como o riser os guarda (core.geometria.riser.CHAVES_PONTO); uma célula que não é um número
        decimal para a leitura (ErroEntrada com o ponto e a coluna)."""
        pontos: list[dict] = []
        for linha in range(self.tabela.rowCount()):
            ponto: dict = {}
            for coluna, eixo in enumerate(CHAVES_PONTO):
                texto = self.tabela.item(linha, coluna).text()
                valor = ler_numero(texto)
                if valor is None:
                    self.tabela.setCurrentCell(linha, coluna)   # a célula recusada fica marcada
                    raise ErroEntrada("erro.riser.celula_ponto", ponto=linha + 1, campo=eixo, texto=texto)
                ponto[eixo] = valor
            pontos.append(ponto)
        return pontos


COL_TIPO, COL_ESPESSURA = 0, 1


class TabelaCamadas(TabelaComBotoes):
    def __init__(self, t: Tradutor, parent: QWidget | None = None) -> None:
        super().__init__(2, False, parent)
        self.t = t
        sem_quebra(self.tabela, (COL_ESPESSURA,))
        self.traduzir(t)

    def traduzir(self, t: Tradutor) -> None:
        self.t = t
        self.tabela.setHorizontalHeaderLabels([t("ui.riser.col.camada"), t("ui.riser.col.espessura")])
        for botao, chave in ((self.botao_adicionar, "ui.riser.adicionar_camada"),
                             (self.botao_inserir, "ui.riser.inserir_camada"),
                             (self.botao_remover, "ui.riser.remover_camada")):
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

    def caixa(self, linha: int) -> QComboBox:
        return self.tabela.cellWidget(linha, COL_TIPO)

    def _preencher(self, caixa: QComboBox) -> None:
        for chave in CAMADAS:
            caixa.addItem(self.t("camada." + chave), chave)

    def _montar_linha(self, linha: int, dado: dict | None) -> None:
        self.tabela.insertRow(linha)
        caixa = CaixaEscolha()
        self._preencher(caixa)
        self.tabela.setCellWidget(linha, COL_TIPO, caixa)
        self.tabela.setItem(linha, COL_ESPESSURA, QTableWidgetItem(""))
        if dado is not None:
            caixa.setCurrentIndex(caixa.findData(dado["tipo"]))
            if dado["espessura_mm"] is not None:   # None: a pilha típica, a espessura em branco (definir_tipos)
                self.tabela.item(linha, COL_ESPESSURA).setText(repr(float(dado["espessura_mm"])))

    def definir_tipos(self, tipos: tuple[str, ...]) -> None:
        """As camadas com estes tipos, de dentro para fora, e as espessuras EM BRANCO (o usuário as digita; uma em
        branco recusa o cálculo com o número da camada, erro.riser.celula_camada)."""
        self.definir([{"tipo": tipo, "espessura_mm": None} for tipo in tipos])

    def _medir(self) -> None:
        caixas = [self.caixa(i).sizeHint().width() for i in range(self.tabela.rowCount())
                  if self.caixa(i) is not None]
        if not caixas:
            modelo = CaixaEscolha()
            self._preencher(modelo)
            caixas = [modelo.sizeHint().width()]
        cabecalho = self.tabela.horizontalHeader().sectionSizeHint(COL_TIPO)
        self.tabela.setColumnWidth(COL_TIPO, max([cabecalho] + caixas))
        self.tabela.setColumnWidth(COL_ESPESSURA, largura_coluna(self.tabela, COL_ESPESSURA))
        self.tabela.setMinimumHeight(altura_minima(self.tabela))

    def ler(self) -> list[dict]:
        """As camadas como o riser as guarda (core.geometria.riser.CHAVES_CAMADA), de dentro para fora."""
        camadas: list[dict] = []
        for linha in range(self.tabela.rowCount()):
            texto = self.tabela.item(linha, COL_ESPESSURA).text()
            valor = ler_numero(texto)
            if valor is None:
                self.tabela.setCurrentCell(linha, COL_ESPESSURA)
                raise ErroEntrada("erro.riser.celula_camada", camada=linha + 1, texto=texto)
            camadas.append({"tipo": self.caixa(linha).currentData(), "espessura_mm": valor})
        return camadas
