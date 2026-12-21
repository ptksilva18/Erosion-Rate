"""A janela-modelo: copie a FORMA (a peça, as molduras, os formulários alinhados, a rolagem), não o conteúdo.

As réguas da tela abrem esta janela pela janela principal (Tools → Example dialog…) e provam os
invariantes da peça. A página «General» é ALTA de propósito (mais alta que a menor área útil prevista,
1366 × 728 a 125 % = 582 px lógicos): assim a régua prova os dois caminhos — numa tela grande a janela
nasce inteira; na pequena, nasce presa à área útil e a página rola. Quando o projeto tiver a sua primeira
janela de verdade, ela entra na régua ao lado desta.
"""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QGroupBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from gui.widgets.accessible_window import (
    JanelaAcessivel,
    alinhar_formularios,
    campo_escolha,
    campo_numerico,
    formulario,
    rotulo_longo,
)

# (a moldura, ((o nome, o valor, a unidade, as casas decimais), …))
GRUPOS = (
    ("Geometry", (
        ("Length", 1000.0, "m", 2),
        ("Inner diameter", 0.1, "m", 4),
        ("Outer diameter", 0.12, "m", 4),
        ("Roughness", 4.5e-05, "m", 6),
        ("Inclination", 90.0, "deg", 2),
    )),
    ("Conditions", (
        ("Pressure", 100.0, "bar", 2),
        ("Temperature", 60.0, "°C", 2),
        ("Flow rate", 500.0, "m³/d", 2),
        ("Ambient temperature", 4.0, "°C", 2),
    )),
    ("Numerics", (
        ("Tolerance", 1e-06, "", 8),
        ("Maximum iterations", 50.0, "", 0),
        ("Step", 10.0, "m", 2),
    )),
)


class JanelaExemplo(JanelaAcessivel):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__("Example", parent)
        # aba 1 — molduras com formulários: rótulos numa coluna (a MESMA em todas as molduras), os numéricos na
        # mesma largura, a unidade à direita
        geral = QWidget()
        coluna_geral = QVBoxLayout(geral)
        self.campos = {}
        self.formularios = []
        for titulo, campos in GRUPOS:
            moldura = QGroupBox(titulo)
            form = formulario()
            moldura.setLayout(form)
            for nome, valor, unidade, decimais in campos:
                linha, caixa = campo_numerico(valor, unidade, decimais=decimais, rotulo=f"{nome}:")
                form.addRow(f"{nome}:", linha)
                self.campos[nome] = caixa
            if titulo == "Numerics":
                linha, self.modelo = campo_escolha(["Model A", "Model B"])
                form.addRow("Model:", linha)
            self.formularios.append(form)
            coluna_geral.addWidget(moldura)
        alinhar_formularios(*self.formularios)
        coluna_geral.addWidget(rotulo_longo("Long notes wrap to the window width instead of widening the window."))
        coluna_geral.addStretch(1)
        self.adicionar_aba(geral, "General")
        # aba 2 — um cálculo que enche uma tabela e escreve avisos: a janela NÃO pode mudar de tamanho
        resultados = QWidget()
        coluna = QVBoxLayout(resultados)
        self.botao_calcular = QPushButton("Calculate")
        coluna.addWidget(self.botao_calcular, 0, Qt.AlignmentFlag.AlignLeft)
        self.tabela = QTableWidget(0, 2)
        self.tabela.setHorizontalHeaderLabels(["Position", "Value"])
        self.tabela.setMinimumHeight(160)  # o mínimo FUNCIONAL: uma tabela nunca colapsa a 0 px
        coluna.addWidget(self.tabela, 1)
        self.avisos = rotulo_longo("")
        coluna.addWidget(self.avisos)
        self.botao_calcular.clicked.connect(self.calcular)
        self.adicionar_aba(resultados, "Results")

    def calcular(self) -> None:
        linhas = 60
        self.tabela.setRowCount(linhas)
        for i in range(linhas):
            self.tabela.setItem(i, 0, QTableWidgetItem(str(i)))
            self.tabela.setItem(i, 1, QTableWidgetItem(f"{self.campos['Pressure'].value() * (1 + i / 100):.4f}"))
        self.avisos.setText(
            "- Example warning: a long line that must wrap inside the page and never widen the window, "
            "however long the text produced by the calculation turns out to be."
        )
