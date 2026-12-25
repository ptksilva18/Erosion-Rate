"""A tabela do PASSO DA CARCAÇA em alguns lugares do duto (gui/dialogs/cfd_carcaca.py): a distância do começo do alvo [m] e o passo ali [mm], com
Adicionar, Inserir, Remover e Importar CSV. Os números são texto digitado e lido por core.geometria.rota_csv.ler_numero, como nas do riser
(gui/widgets/tabela_pontos.py)."""
from __future__ import annotations

from collections.abc import Sequence

from PyQt6.QtWidgets import QTableWidgetItem, QWidget

from core.cfd.caso_carcaca import CHAVES_PASSO
from core.dnv.avisos import ErroEntrada
from core.geometria.rota_csv import ler_numero
from gui.widgets.colunas import largura_coluna, sem_quebra
from gui.widgets.tabela_pontos import TabelaComBotoes, altura_minima
from idiomas import Tradutor

NO_CSV = ("s", "pitch")            # os nomes das colunas no arquivo, na ordem de CHAVES_PASSO


class TabelaPassos(TabelaComBotoes):
    def __init__(self, t: Tradutor, parent: QWidget | None = None) -> None:
        super().__init__(len(CHAVES_PASSO), True, parent)
        sem_quebra(self.tabela, range(len(CHAVES_PASSO)))
        self.tabela.setHorizontalHeaderLabels([t("ui.cfd.carcaca.col.distancia"), t("ui.cfd.carcaca.col.passo")])
        for botao, chave in ((self.botao_adicionar, "ui.cfd.carcaca.adicionar"), (self.botao_inserir, "ui.cfd.carcaca.inserir"),
                             (self.botao_remover, "ui.cfd.carcaca.remover"), (self.botao_importar, "ui.rota.importar")):
            botao.setText(t(chave))
        self._medir()

    def _montar_linha(self, linha: int, dado: dict | None) -> None:
        self.tabela.insertRow(linha)
        for coluna, chave in enumerate(CHAVES_PASSO):
            self.tabela.setItem(linha, coluna, QTableWidgetItem("" if dado is None else repr(dado[chave])))

    def _medir(self) -> None:
        for coluna in range(len(CHAVES_PASSO)):
            self.tabela.setColumnWidth(coluna, largura_coluna(self.tabela, coluna))
        self.tabela.setMinimumHeight(altura_minima(self.tabela))

    def do_csv(self, linhas: Sequence[dict[str, float]]) -> None:
        self.definir([{chave: linha[coluna] for chave, coluna in zip(CHAVES_PASSO, NO_CSV)} for linha in linhas])

    def ler(self) -> list[dict[str, float]]:
        """Como a análise os guarda; ErroEntrada com o lugar da célula que não é um número."""
        saida = []
        for linha in range(self.tabela.rowCount()):
            lugar = {}
            for coluna, chave in enumerate(CHAVES_PASSO):
                texto = self.tabela.item(linha, coluna).text()
                valor = ler_numero(texto)
                if valor is None:
                    self.tabela.setCurrentCell(linha, coluna)
                    raise ErroEntrada("erro.cfd.carcaca_texto", n=linha + 1, texto=texto)
                lugar[chave] = valor
            saida.append(lugar)
        return saida
