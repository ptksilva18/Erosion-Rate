"""As páginas da AREIA na janela da análise de CFD (gui/dialogs/cfd.py): as entradas dela, e a erosão por impacto, com o andamento da conta, os
pontos de maior erosão, o estudo de malha e o relatório.

Como na malha e no escoamento (gui/dialogs/cfd_malha.py, cfd_escoamento.py), quem calcula é a janela principal, em segundo plano.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from PyQt6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QPushButton,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)

from core.cfd import estudo_malha, pontos_erosao
from core.cfd.caso_areia import FAIXAS, INTEIROS, CasoAreia
from core.cfd.gravidade import POSICOES
from core.cfd.ricochete import CONSTANTE, MODELOS
from gui.tipos import linhas_areia as linhas
from gui.widgets import celulas
from gui.widgets.accessible_window import alinhar_formularios, rotulo_longo
from gui.widgets.caixa_numerica import CaixaNumerica
from gui.widgets.colunas import largura_coluna, sem_quebra
from gui.widgets.roda import CaixaInteira
from idiomas import Tradutor

CASAS = 3
CONSTANTES = ("e_normal", "e_paralela")          # as caixas do modelo constante
# (o grupo, os campos dele, a nota): cada campo é (o nome em CasoAreia, o rótulo, a unidade)
GRUPOS = (
    ("ui.cfd.areia.grupo.particulas", (("particulas", "ui.cfd.areia.particulas", None), ("rodadas", "ui.cfd.areia.rodadas", None),
                                       ("erro_pct", "ui.cfd.areia.erro_pct", "%"), ("espalhamento", "ui.cfd.areia.espalhamento", "")),
     "ui.cfd.areia.nota_particulas"),
    ("ui.cfd.areia.grupo.parede", (("e_normal", "ui.cfd.areia.e_normal", ""), ("e_paralela", "ui.cfd.areia.e_paralela", ""),
                                   ("aspereza", "ui.cfd.areia.aspereza", "°")), "ui.cfd.areia.nota_parede"),
    ("ui.cfd.areia.grupo.medida", (("disco_d", "ui.cfd.areia.disco_d", "D"),), "ui.cfd.areia.nota_medida"),
    ("ui.cfd.areia.grupo.estudo", (("razao_malha", "ui.cfd.areia.razao_malha", ""), ("razao_primeira", "ui.cfd.areia.razao_primeira", "")),
     "ui.cfd.areia.nota_estudo"),
)


@dataclass(frozen=True)
class SituacaoErosao:
    """O que a página da erosão mostra; quem a monta é a janela principal (gui/tipos/erosao_cfd.py)."""

    situacao: str = ""                     # em que pé está a erosão no disco
    recado: str = ""                       # a falha, o que impede de calcular ou os avisos do resultado
    passo: str = ""                        # o do trabalho desta análise, por extenso; vazio = nenhum
    andamento: str = ""
    rodando: bool = False                  # a erosão ou o estudo de malha desta análise
    pode: bool = False                     # há um escoamento calculado e nenhum trabalho em andamento
    continuar: bool = False                # há rodadas que valem, e o pico ainda não assentou ou a medida mudou
    acabou: bool = False                   # não há mais o que fazer com o que está no disco
    pontos: tuple[tuple[Any, ...], ...] = ()       # as linhas de linhas_areia.pontos
    empirico: str = ""                     # a perda do modelo empírico no alvo, por extenso
    pode_estudar: bool = False
    estudo: str = ""                       # em que pé está o estudo de malha, ou o que ele deu
    niveis: tuple[tuple[Any, ...], ...] = ()       # as linhas de linhas_areia.niveis
    pode_relatorio: bool = False


class TabelaFixa(QTableWidget):
    """Uma tabela com o tamanho de `n` linhas, cheias ou não (a regra D), e com o Copy do valor exato."""

    def __init__(self, t: Tradutor, colunas: tuple[str, ...], n: int) -> None:
        super().__init__(0, len(colunas))
        self.t = t
        self.setHorizontalHeaderLabels([t(chave) for chave in colunas])
        self.verticalHeader().setVisible(False)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.horizontalHeader().setStretchLastSection(True)
        sem_quebra(self, range(len(colunas)))
        celulas.instalar_copia(self, t)
        altura = self.horizontalHeader().sizeHint().height() + 2 * self.frameWidth() + n * self.verticalHeader().defaultSectionSize()
        self.setFixedHeight(altura + self.horizontalScrollBar().sizeHint().height())
        self._ajustar()

    def mostrar(self, dados: tuple[tuple[Any, ...], ...]) -> None:
        self.setRowCount(len(dados))
        for i, linha in enumerate(dados):
            for j, valor in enumerate(linha):
                self.setItem(i, j, celulas.celula_valor(valor, self.t))
        self._ajustar()

    def _ajustar(self) -> None:
        for coluna in range(self.columnCount() - 1):
            self.setColumnWidth(coluna, largura_coluna(self, coluna))


class PaginasDaAreia:
    """Classe de mistura de JanelaCFD."""

    # ---- as entradas -----------------------------------------------------------------------------------------------------
    def _pagina_areia(self) -> QWidget:
        t = self.t
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        antes = len(self.formularios)
        self.numeros_areia: dict[str, CaixaNumerica] = {}
        self.inteiros_areia: dict[str, CaixaInteira] = {}
        for grupo, campos, nota in GRUPOS:
            form = self.nova_moldura(grupo, coluna)
            if campos[0][0] in CONSTANTES:
                self._escolha_do_ricochete(form)
            for nome, rotulo, unidade in campos:
                if nome in INTEIROS:
                    linha, self.inteiros_areia[nome] = self._linha_inteira(*INTEIROS[nome], None)
                    form.addRow(t(rotulo), linha)
                else:
                    self.numeros_areia[nome] = self.novo_numero(form, rotulo, unidade, CASAS, *FAIXAS[nome])
            if nome == "espalhamento":
                self._campos_do_movimento(form)
            form.addRow(rotulo_longo(t(nota)))
        self.ricochete.currentIndexChanged.connect(self._mostrar_constantes)
        self._mostrar_constantes()
        alinhar_formularios(*self.formularios[antes:])
        coluna.addStretch(1)
        return pagina

    def _escolha_do_ricochete(self, form: QFormLayout) -> None:
        self.form_ricochete = form
        self.ricochete = self.nova_escolha(form, "ui.cfd.areia.ricochete", [(m, linhas.CHAVES_RICOCHETE[m]) for m in MODELOS])

    def _mostrar_constantes(self) -> None:
        """As duas restituições só valem no modelo que as usa."""
        for nome in CONSTANTES:
            self.form_ricochete.setRowVisible(self.numeros_areia[nome].parentWidget(), self.ricochete.currentData() == CONSTANTE)

    def _campos_do_movimento(self, form: QFormLayout) -> None:
        self.numeros_areia["courant"] = self.novo_numero(form, "ui.cfd.areia.courant", "", CASAS, *FAIXAS["courant"])
        self.turbulencia = QCheckBox(self.t("ui.cfd.areia.turbulencia_marca"))
        form.addRow(self.t("ui.cfd.areia.turbulencia"), self.turbulencia)
        self.form_posicao = form
        self.posicao = self.nova_escolha(form, "ui.cfd.areia.posicao", [(p, linhas.CHAVES_POSICAO[p]) for p in POSICOES])

    def _preencher_areia(self, a: CasoAreia) -> None:
        for nome, caixa in self.numeros_areia.items():
            caixa.setValue(getattr(a, nome))
        for nome, caixa in self.inteiros_areia.items():
            caixa.setValue(getattr(a, nome))
        self.turbulencia.setChecked(a.turbulencia)
        self.escolher(self.posicao, a.posicao)
        self.escolher(self.ricochete, a.ricochete)

    def _ler_areia(self) -> dict[str, Any]:
        return CasoAreia(turbulencia=self.turbulencia.isChecked(), posicao=self.posicao.currentData(), ricochete=self.ricochete.currentData(),
                         **{nome: self.valor(caixa) for nome, caixa in self.numeros_areia.items()},
                         **{nome: caixa.value() for nome, caixa in self.inteiros_areia.items()}).para_dict()

    # ---- a erosão ----------------------------------------------------------------------------------------------------------
    def _pagina_erosao(self) -> QWidget:
        t = self.t
        self.erosao_fn: Callable[[], SituacaoErosao] | None = None
        self.erodir_fn: Callable[[bool], object] | None = None
        self.estudar_fn: Callable[[], object] | None = None
        self.relatorio_fn: Callable[[], object] | None = None
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        moldura = QGroupBox(t("ui.cfd.areia.grupo.erosao"))
        dentro = QVBoxLayout(moldura)
        self.texto_erosao = rotulo_longo("")
        dentro.addWidget(self.texto_erosao)
        self.botao_erodir = QPushButton(t("ui.cfd.areia.erodir"))
        self.botao_erodir_do_zero = QPushButton(t("ui.cfd.sim.recomecar"))
        self.botao_parar_erosao = QPushButton(t("ui.cfd.gerar.parar"))
        self.botao_relatorio = QPushButton(t("ui.cfd.areia.relatorio"))
        dentro.addLayout(self._lado_a_lado(self.botao_erodir, self.botao_erodir_do_zero, self.botao_parar_erosao, self.botao_relatorio))
        self.texto_passo_erosao, self.texto_andamento_erosao, self.texto_recado_erosao = (rotulo_longo("") for _ in range(3))
        for rotulo in (self.texto_passo_erosao, self.texto_andamento_erosao, self.texto_recado_erosao):
            dentro.addWidget(rotulo)
        coluna.addWidget(moldura)
        moldura = QGroupBox(t("ui.cfd.areia.grupo.pontos"))
        dentro = QVBoxLayout(moldura)
        self.tabela_pontos = TabelaFixa(t, linhas.COLUNAS_PONTOS, pontos_erosao.MAXIMO)
        self.texto_empirico = rotulo_longo("")
        dentro.addWidget(self.tabela_pontos)
        dentro.addWidget(self.texto_empirico)
        dentro.addWidget(rotulo_longo(t("ui.cfd.areia.nota_pontos")))
        coluna.addWidget(moldura)
        moldura = QGroupBox(t("ui.cfd.areia.grupo.estudo"))
        dentro = QVBoxLayout(moldura)
        self.botao_estudar = QPushButton(t("ui.cfd.areia.estudar"))
        dentro.addLayout(self._lado_a_lado(self.botao_estudar))
        self.tabela_estudo = TabelaFixa(t, linhas.COLUNAS_ESTUDO, estudo_malha.MALHAS)
        self.texto_estudo = rotulo_longo("")
        dentro.addWidget(self.tabela_estudo)
        dentro.addWidget(self.texto_estudo)
        coluna.addWidget(moldura)
        coluna.addWidget(rotulo_longo(t("ui.cfd.areia.nota_erosao")))
        coluna.addStretch(1)
        self.botao_erodir.clicked.connect(lambda: self._erodir(False))
        self.botao_erodir_do_zero.clicked.connect(lambda: self._erodir(True))
        self.botao_parar_erosao.clicked.connect(lambda: self.parar_fn() if self.parar_fn is not None else None)
        self.botao_relatorio.clicked.connect(lambda: self.relatorio_fn() if self.relatorio_fn is not None else None)
        self.botao_estudar.clicked.connect(self._estudar)
        self.pagina_erosao = pagina
        self.mostrar_erosao(SituacaoErosao())
        return pagina

    @staticmethod
    def _lado_a_lado(*botoes: QPushButton) -> QHBoxLayout:
        fila = QHBoxLayout()
        for botao in botoes:
            fila.addWidget(botao)
        fila.addStretch(1)
        return fila

    def atualizar_erosao(self) -> None:
        """Como `atualizar_geracao`: só com a página à vista."""
        if self.erosao_fn is not None and self.pagina_erosao.isVisible():
            self.mostrar_erosao(self.erosao_fn())

    def _erodir(self, do_zero: bool) -> None:
        if self._calculada_com_malha(self.texto_recado_erosao) and self.erodir_fn is not None:
            self.erodir_fn(do_zero)
            self.atualizar_erosao()

    def _estudar(self) -> None:
        if self._calculada_com_malha(self.texto_recado_erosao) and self.estudar_fn is not None:
            self.estudar_fn()
            self.atualizar_erosao()

    def mostrar_erosao(self, s: SituacaoErosao) -> None:
        t = self.t
        self.erosao = s
        self.texto_erosao.setText(s.situacao)
        self.texto_passo_erosao.setText(s.passo)
        self.texto_andamento_erosao.setText(s.andamento)
        self.texto_recado_erosao.setText(s.recado)
        self.botao_erodir.setText(t("ui.cfd.sim.continuar" if s.continuar else "ui.cfd.areia.erodir"))
        self.botao_erodir.setEnabled(s.pode and not s.acabou)
        self.botao_erodir_do_zero.setEnabled(s.pode and (s.acabou or s.continuar))
        self.botao_parar_erosao.setEnabled(s.rodando)
        self.botao_relatorio.setEnabled(s.pode_relatorio)
        self.botao_estudar.setEnabled(s.pode_estudar)
        self.tabela_pontos.mostrar(s.pontos)
        self.texto_empirico.setText(s.empirico)
        self.tabela_estudo.mostrar(s.niveis)
        self.texto_estudo.setText(s.estudo)
