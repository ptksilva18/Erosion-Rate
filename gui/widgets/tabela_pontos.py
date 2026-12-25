"""As tabelas da janela do riser (gui/dialogs/riser.py):

  TabelaPontos  — os pontos do perfil: x, y, z [m], do topo para o fundo; Adicionar, Inserir, Remover, Importar CSV;
  TabelaCamadas — as camadas, de dentro para fora: o tipo, a espessura [mm] e como estão os dados dela (core/geometria/camadas/), que se digitam na janela de
                  uma camada (gui/dialogs/camada.py); Adicionar, Inserir, Remover, Dados da camada….

Os números são TEXTO digitado e lido por core.geometria.rota_csv.ler_numero (o ponto decimal, nada adivinhado) e
mostrados em repr, como na tabela dos nós da rota (gui/widgets/tabela_nos.py): a tabela não arredonda.
"""
from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass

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
from core.geometria.camadas import dados as dados_da_camada
from core.geometria.camadas import medidas
from core.geometria.camadas.dados import FORMAS_DO_TIPO
from core.geometria.riser import CAMADAS, CHAVES_PONTO, DADOS
from core.geometria.rota_csv import ler_numero
from gui.widgets import texto_camadas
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


COL_TIPO, COL_ESPESSURA, COL_DADOS = 0, 1, 2
PAPEL_DADOS = Qt.ItemDataRole.UserRole + 11       # os de uma camada, na célula da coluna deles


@dataclass(frozen=True, eq=False)
class _Guardados:
    """Os dados de uma camada na célula deles. Dentro de um objeto do programa: um dicionário o Qt converteria num dele, com as chaves noutra ordem."""

    bruto: dict | None


class TabelaCamadas(TabelaComBotoes):
    """`diametro`: quem sabe o D da análise de erosão de base [m]; None enquanto não há uma.

    Trocar o tipo de uma linha guarda os dados que ela tinha: voltando ao tipo de antes, eles voltam. Só saem em `ler` os que servem ao tipo à vista."""

    def __init__(self, t: Tradutor, parent: QWidget | None = None) -> None:
        super().__init__(3, False, parent)
        self.t = t
        self.diametro: Callable[[], float | None] = lambda: None
        self.ao_abrir_dados: Callable[[int], None] = lambda _linha: None
        self.botao_dados = QPushButton()
        self.layout().itemAt(1).layout().insertWidget(3, self.botao_dados)
        self.botao_dados.clicked.connect(lambda: self._abrir_dados(self.tabela.currentRow()))
        self.tabela.cellDoubleClicked.connect(lambda linha, coluna: self._abrir_dados(linha) if coluna == COL_DADOS else None)
        self.tabela.currentCellChanged.connect(lambda *_a: self._acertar_botao())
        sem_quebra(self.tabela, (COL_ESPESSURA, COL_DADOS))
        self.traduzir(t)

    def traduzir(self, t: Tradutor) -> None:
        self.t = t
        self.tabela.setHorizontalHeaderLabels([t("ui.riser.col.camada"), t("ui.riser.col.espessura"), t("ui.camada.col.dados")])
        for botao, chave in ((self.botao_adicionar, "ui.riser.adicionar_camada"),
                             (self.botao_inserir, "ui.riser.inserir_camada"),
                             (self.botao_remover, "ui.riser.remover_camada"), (self.botao_dados, "ui.camada.botao")):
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
        dela = QTableWidgetItem("")
        dela.setFlags(dela.flags() & ~Qt.ItemFlag.ItemIsEditable)
        dela.setData(PAPEL_DADOS, _Guardados(None if dado is None else dado.get(DADOS)))
        self.tabela.setItem(linha, COL_DADOS, dela)
        if dado is not None:
            caixa.setCurrentIndex(caixa.findData(dado["tipo"]))
            if dado["espessura_mm"] is not None:   # None: a pilha típica, a espessura em branco (definir_tipos)
                self.tabela.item(linha, COL_ESPESSURA).setText(repr(float(dado["espessura_mm"])))
        caixa.currentIndexChanged.connect(lambda _i: self._medir())

    def definir_tipos(self, tipos: tuple[str, ...]) -> None:
        """As camadas com estes tipos, de dentro para fora, e as espessuras EM BRANCO (o usuário as digita; uma em
        branco recusa o cálculo com o número da camada, erro.riser.celula_camada)."""
        self.definir([{"tipo": tipo, "espessura_mm": None} for tipo in tipos])

    # ---- os dados de cada camada ----------------------------------------------------------------
    def dados(self, linha: int) -> dict | None:
        """Os que servem ao tipo que a linha tem agora."""
        guardados = self.tabela.item(linha, COL_DADOS).data(PAPEL_DADOS).bruto
        return guardados if guardados is not None and guardados["forma"] in FORMAS_DO_TIPO[self.caixa(linha).currentData()] else None

    def por_dados(self, linha: int, dados: dict | None) -> None:
        self.tabela.item(linha, COL_DADOS).setData(PAPEL_DADOS, _Guardados(dados))       # a tabela avisa que mudou, e `_medir` refaz a coluna

    def lugar(self, linha: int) -> tuple[float | None, float | None]:
        """O diâmetro interno e a espessura da camada [mm]; None quando faltam a base ou uma espessura."""
        espessuras = [ler_numero(self.tabela.item(i, COL_ESPESSURA).text()) for i in range(linha + 1)]
        boas = [e if e is not None and e > 0.0 else None for e in espessuras]
        d = self.diametro()
        dentro = None if d is None or None in boas[:-1] else 1.0e3 * d + 2.0 * math.fsum(boas[:-1])
        return dentro, boas[-1]

    def _estado(self, linha: int) -> str:
        bruto, (dentro, espessura) = self.dados(linha), self.lugar(linha)
        if bruto is None:
            return self.t("ui.camada.estado.sem")
        try:
            lidos = dados_da_camada.validar(self.caixa(linha).currentData(), bruto, linha + 1)
            medida = None if dentro is None or espessura is None else medidas.medir(lidos, dentro, espessura, linha + 1)
        except ErroEntrada:
            return self.t("ui.camada.estado.recusados")
        return texto_camadas.estado(medida, self.t)

    def atualizar(self) -> None:
        """A base mudou: o diâmetro de cada camada também."""
        self._medir()

    def _abrir_dados(self, linha: int) -> None:
        if 0 <= linha < self.tabela.rowCount():
            self.ao_abrir_dados(linha)

    def _acertar_botao(self) -> None:
        self.botao_dados.setEnabled(self.tabela.currentRow() >= 0)

    def _acertar_estados(self) -> None:
        self.tabela.blockSignals(True)
        try:
            for linha in range(self.tabela.rowCount()):
                self.tabela.item(linha, COL_DADOS).setText(self._estado(linha))
        finally:
            self.tabela.blockSignals(False)

    def _medir(self) -> None:
        self._acertar_estados()
        self._acertar_botao()
        caixas = [self.caixa(i).sizeHint().width() for i in range(self.tabela.rowCount())
                  if self.caixa(i) is not None]
        if not caixas:
            modelo = CaixaEscolha()
            self._preencher(modelo)
            caixas = [modelo.sizeHint().width()]
        cabecalho = self.tabela.horizontalHeader().sectionSizeHint(COL_TIPO)
        self.tabela.setColumnWidth(COL_TIPO, max([cabecalho] + caixas))
        for coluna in (COL_ESPESSURA, COL_DADOS):
            self.tabela.setColumnWidth(coluna, largura_coluna(self.tabela, coluna))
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
            if self.dados(linha) is not None:
                camadas[-1][DADOS] = self.dados(linha)
        return camadas
