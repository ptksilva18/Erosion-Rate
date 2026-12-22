"""As páginas da MALHA na janela da análise de CFD (gui/dialogs/cfd.py): as entradas dela com o que ela vai ter, e a geração.

A janela não gera nada: ela pede à janela principal (`gerar_fn`, `parar_fn`), que é a dona do trabalho de fundo
(gui/servico_cfd.py). Fechar a janela com a malha sendo gerada não a interrompe; aberta de novo, ela mostra em que passo está.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import QCheckBox, QGroupBox, QHBoxLayout, QPushButton, QVBoxLayout, QWidget

from core.cfd.caso_malha import CAMADAS_MAXIMO, FAIXAS, CasoMalha
from gui.dialogs.analise import NUMERO_MAIS_LARGO, TabelaResumo
from gui.tipos import linhas_malha
from gui.widgets.accessible_window import LARGURA_NUMERICA, alinhar_formularios, rotulo_longo
from gui.widgets.caixa_numerica import CaixaNumerica
from gui.widgets.celulas import TradutorDuplo, dica_exata
from gui.widgets.roda import CaixaInteira

CASAS = 3
# (o campo, o rótulo): os tamanhos, em diâmetros
TAMANHOS = (("tamanho_alvo_d", "ui.cfd.malha.tamanho_alvo"), ("margem_d", "ui.cfd.malha.margem"),
            ("tamanho_componentes_d", "ui.cfd.malha.tamanho_componentes"), ("tamanho_tubo_d", "ui.cfd.malha.tamanho_tubo"))
H1_INICIAL = 100.0          # o valor mostrado enquanto a altura não é informada [µm]
CAMADAS_INICIAL = 20        # idem, o número de camadas
LINHAS_PREVISTAS = 14


@dataclass(frozen=True)
class SituacaoGeracao:
    """O que a página da geração mostra; quem a monta é a janela principal (gui/tipos/malha_cfd.py)."""

    solver: str = ""              # a instalação que vai ser usada, ou por que não há uma
    situacao: str = ""            # em que pé está a malha no disco
    pasta: str = ""               # onde ela está ou vai ficar
    existe: bool = False          # a pasta existe
    recado: str = ""              # a falha, ou o que impede de gerar
    passo: str | None = None      # o passo da geração desta análise; None = não está sendo gerada
    pode_gerar: bool = False
    pronta: bool = False          # a malha no disco é a das entradas de agora


class PaginasDaMalha:
    """Classe de mistura de JanelaCFD."""

    # ---- as entradas -------------------------------------------------------------------------------------------
    def _pagina_malha(self) -> QWidget:
        t = self.t
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        antes = len(self.formularios)
        form = self.nova_moldura("ui.cfd.malha.grupo.parede", coluna)
        self.y_mais = self.novo_numero(form, "ui.cfd.malha.y_mais", "", CASAS, *FAIXAS["y_mais"])
        self.h1 = self.novo_numero(form, "ui.cfd.malha.h1", "µm", CASAS, *FAIXAS["h1_um"])
        self.h1.setValue(H1_INICIAL)
        self.marca_h1 = self._com_marca(self.h1)
        self.marca_h1.toggled.connect(self.y_mais.setDisabled)
        self.crescimento = self.novo_numero(form, "ui.cfd.malha.crescimento", "", CASAS, *FAIXAS["crescimento"])
        linha = QWidget()
        layout = QHBoxLayout(linha)
        layout.setContentsMargins(0, 0, 0, 0)
        self.camadas = CaixaInteira()
        self.camadas.setRange(1, CAMADAS_MAXIMO)
        self.camadas.setValue(CAMADAS_INICIAL)
        self.camadas.setFixedWidth(LARGURA_NUMERICA)
        layout.addWidget(self.camadas)
        layout.addStretch(1)
        form.addRow(t("ui.cfd.malha.camadas"), linha)
        self.marca_camadas = self._com_marca(self.camadas)
        form.addRow(rotulo_longo(t("ui.cfd.malha.nota_parede")))
        form = self.nova_moldura("ui.cfd.malha.grupo.tamanhos", coluna)
        self.tamanhos: dict[str, CaixaNumerica] = {
            nome: self.novo_numero(form, rotulo, "D", CASAS, *FAIXAS[nome]) for nome, rotulo in TAMANHOS}
        form.addRow(rotulo_longo(t("ui.cfd.malha.nota_tamanhos")))
        alinhar_formularios(*self.formularios[antes:])
        self.botao_prever = QPushButton(t("ui.ero.calcular"))
        self.botao_prever.clicked.connect(self.calcular)
        coluna.addWidget(self.botao_prever, 0, Qt.AlignmentFlag.AlignLeft)
        self.tabela_malha = TabelaResumo(t, self.CABECALHOS, linhas_malha.nomes_da_prevista(t), [NUMERO_MAIS_LARGO],
                                         LINHAS_PREVISTAS)
        coluna.addWidget(self.tabela_malha, 1)
        self.situacao_malha = rotulo_longo("")
        coluna.addWidget(self.situacao_malha)
        return pagina

    def _com_marca(self, caixa: QWidget) -> QCheckBox:
        """A marca «informado» ao lado da caixa: sem ela, o programa escolhe o valor."""
        marca = QCheckBox(self.t("ui.ero.informado"))
        marca.toggled.connect(caixa.setEnabled)
        caixa.setEnabled(False)
        linha = caixa.parentWidget().layout()
        linha.insertWidget(linha.count() - 1, marca)   # antes da folga do fim
        return marca

    def _preencher_malha(self, m: CasoMalha) -> None:
        self.y_mais.setValue(m.y_mais)
        self.crescimento.setValue(m.crescimento)
        self.marca_h1.setChecked(m.h1_um is not None)
        if m.h1_um is not None:
            self.h1.setValue(m.h1_um)
        self.marca_camadas.setChecked(m.camadas is not None)
        if m.camadas is not None:
            self.camadas.setValue(m.camadas)
        for nome, caixa in self.tamanhos.items():
            caixa.setValue(getattr(m, nome))

    def _ler_malha(self) -> dict[str, Any]:
        return CasoMalha(y_mais=self.valor(self.y_mais), h1_um=self.valor(self.h1) if self.marca_h1.isChecked() else None,
                         crescimento=self.valor(self.crescimento),
                         camadas=self.camadas.value() if self.marca_camadas.isChecked() else None,
                         **{nome: self.valor(caixa) for nome, caixa in self.tamanhos.items()}).para_dict()

    def _mostrar_prevista(self) -> None:
        """O que a malha vai ter, com a conta que acabou de sair; sem conta, o motivo."""
        self.tabela_malha.setRowCount(0)
        if self.calculo is None or self.calculo.erro is not None:
            dica_exata(self.situacao_malha, self.situacao.text())
            return
        t = TradutorDuplo(self.t)
        resultado = self.calculo.resultado
        if resultado.malha is not None:
            self.tabela_malha.mostrar(linhas_malha.prevista(resultado, t), self.t)
            dica_exata(self.situacao_malha, self.situacao.text())
        else:
            (nome, motivo), = linhas_malha.prevista(resultado, t)
            dica_exata(self.situacao_malha, t("ui.cfd.malha.sem_malha_motivo", nome=nome, motivo=motivo))

    # ---- a geração ---------------------------------------------------------------------------------------------
    def _pagina_geracao(self) -> QWidget:
        t = self.t
        self.situacao_fn: Callable[[], SituacaoGeracao] | None = None
        self.gerar_fn: Callable[[], object] | None = None
        self.parar_fn: Callable[[], None] | None = None
        self.ambiente_fn: Callable[[], None] | None = None
        self.abrir_url: Callable[[QUrl], bool] = QDesktopServices.openUrl   # as réguas trocam
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)

        def moldura(chave: str) -> QVBoxLayout:
            caixa = QGroupBox(t(chave))
            dentro = QVBoxLayout(caixa)
            coluna.addWidget(caixa)
            return dentro

        dentro = moldura("ui.cfd.gerar.grupo.solver")
        self.texto_solver = rotulo_longo("")
        dentro.addWidget(self.texto_solver)
        self.botao_ambiente = QPushButton(t("ui.acao.ambiente_cfd"))
        dentro.addWidget(self.botao_ambiente, 0, Qt.AlignmentFlag.AlignLeft)
        dentro = moldura("ui.cfd.gerar.grupo.malha")
        self.texto_malha = rotulo_longo("")
        self.texto_pasta = rotulo_longo("")
        dentro.addWidget(self.texto_malha)
        dentro.addWidget(self.texto_pasta)
        botoes = QHBoxLayout()
        self.botao_gerar = QPushButton(t("ui.cfd.gerar.gerar"))
        self.botao_parar = QPushButton(t("ui.cfd.gerar.parar"))
        self.botao_pasta = QPushButton(t("ui.cfd.gerar.abrir_pasta"))
        for botao in (self.botao_gerar, self.botao_parar, self.botao_pasta):
            botoes.addWidget(botao)
        botoes.addStretch(1)
        dentro.addLayout(botoes)
        self.texto_passos = rotulo_longo("\n".join(linhas_malha.passos("", t)))
        dentro.addWidget(self.texto_passos)
        self.texto_recado = rotulo_longo("")
        dentro.addWidget(self.texto_recado)
        coluna.addWidget(rotulo_longo(t("ui.cfd.gerar.nota")))
        coluna.addStretch(1)
        self.botao_gerar.clicked.connect(self._gerar)
        self.botao_parar.clicked.connect(lambda: self.parar_fn() if self.parar_fn is not None else None)
        self.botao_ambiente.clicked.connect(lambda: self.ambiente_fn() if self.ambiente_fn is not None else None)
        self.botao_pasta.clicked.connect(self._abrir_pasta)
        self.mostrar_geracao(SituacaoGeracao())
        self.pagina_geracao = pagina
        return pagina

    def atualizar_geracao(self) -> None:
        """A página à vista pergunta à janela principal em que pé está a malha. Escondida, não pergunta: a primeira pergunta
        procura o solver nos discos."""
        if self.situacao_fn is not None and self.pagina_geracao.isVisible():
            self.mostrar_geracao(self.situacao_fn())

    def _gerar(self) -> None:
        """A malha das entradas que estão na janela: primeiro a conta com elas, depois a geração."""
        self.calcular()
        if self.calculo is None or self.calculo.erro is not None or self.calculo.resultado.malha is None:
            self.texto_recado.setText(self.situacao_malha.text())
        elif self.gerar_fn is not None:
            self.gerar_fn()
            self.atualizar_geracao()

    def _abrir_pasta(self) -> None:
        if not self.abrir_url(QUrl.fromLocalFile(self.geracao.pasta)):
            self.texto_recado.setText(self.t("ui.cfd.gerar.pasta_nao_abriu", pasta=self.geracao.pasta))

    def mostrar_geracao(self, s: SituacaoGeracao) -> None:
        self.geracao = s
        self.texto_solver.setText(s.solver)
        self.texto_malha.setText(s.situacao)
        self.texto_pasta.setText(self.t("ui.cfd.gerar.pasta", pasta=s.pasta) if s.pasta else "")
        self.texto_recado.setText(s.recado)
        self.texto_passos.setText("\n".join(linhas_malha.passos(s.passo or "", self.t, s.pronta and s.passo is None)))
        self.botao_gerar.setEnabled(s.pode_gerar)
        self.botao_parar.setEnabled(s.passo is not None)
        self.botao_pasta.setEnabled(s.existe and Path(s.pasta).is_dir())
