"""A tabela dos pontos do ensaio de material (gui/dialogs/ensaio_material.py): a velocidade de impacto U_p [m/s] e a
perda E [kg/kg], com Adicionar, Inserir e Remover. Os números são TEXTO digitado, lido por ler_numero (o ponto decimal,
nada adivinhado), e aparecem em repr, como nas tabelas do riser (gui/widgets/tabela_pontos.py)."""
from __future__ import annotations

from PyQt6.QtWidgets import QTableWidgetItem, QWidget

from core.dnv.avisos import ErroEntrada
from core.dnv.ensaio_ajuste import CHAVES_PONTO
from core.geometria.rota_csv import ler_numero
from gui.widgets.colunas import largura_coluna, sem_quebra
from gui.widgets.tabela_pontos import TabelaComBotoes, altura_minima
from idiomas import Tradutor

COLUNAS = {"u_p": "ui.ens.col.u_p", "e": "ui.ens.col.e"}
SIMBOLOS = {"u_p": "U_p", "e": "E"}   # o campo citado na recusa: o mesmo nas três línguas


class TabelaEnsaio(TabelaComBotoes):
    def __init__(self, t: Tradutor, parent: QWidget | None = None) -> None:
        super().__init__(len(CHAVES_PONTO), False, parent)
        sem_quebra(self.tabela, range(len(CHAVES_PONTO)))
        self.tabela.setHorizontalHeaderLabels([t(COLUNAS[chave]) for chave in CHAVES_PONTO])
        for botao, chave in ((self.botao_adicionar, "ui.ens.adicionar"), (self.botao_inserir, "ui.ens.inserir"),
                             (self.botao_remover, "ui.ens.remover")):
            botao.setText(t(chave))
        self._medir()

    def _montar_linha(self, linha: int, dado: dict | None) -> None:
        """`dado`: um ponto; um valor None (as velocidades propostas de uma análise nova) deixa a célula em branco."""
        self.tabela.insertRow(linha)
        for coluna, chave in enumerate(CHAVES_PONTO):
            valor = dado[chave] if dado is not None else None
            self.tabela.setItem(linha, coluna, QTableWidgetItem("" if valor is None else repr(float(valor))))

    def _medir(self) -> None:
        for coluna in range(len(CHAVES_PONTO)):
            self.tabela.setColumnWidth(coluna, largura_coluna(self.tabela, coluna))
        self.tabela.setMinimumHeight(altura_minima(self.tabela))

    def ler(self) -> list[dict]:
        """Os pontos como a análise os guarda; uma célula que não é número para a leitura (ErroEntrada com a linha)."""
        pontos: list[dict] = []
        for linha in range(self.tabela.rowCount()):
            ponto: dict = {}
            for coluna, chave in enumerate(CHAVES_PONTO):
                texto = self.tabela.item(linha, coluna).text()
                valor = ler_numero(texto)
                if valor is None:
                    self.tabela.setCurrentCell(linha, coluna)   # a célula recusada fica marcada
                    raise ErroEntrada("erro.ensaio.celula", linha=linha + 1, campo=SIMBOLOS[chave], texto=texto)
                ponto[chave] = valor
            pontos.append(ponto)
        return pontos
