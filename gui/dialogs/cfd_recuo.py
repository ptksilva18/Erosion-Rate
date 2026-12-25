"""A página da PAREDE QUE RECUA na janela da análise de CFD (gui/dialogs/cfd.py): até quando a conta vai e em quantas etapas, a espessura da parede, e a
conta, com o andamento dela e o que cada etapa deu.

Como nas outras (gui/dialogs/cfd_areia.py), quem calcula é a janela principal, em segundo plano.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from PyQt6.QtWidgets import QCheckBox, QGroupBox, QPushButton, QVBoxLayout, QWidget

from core.cfd.caso_recuo import ETAPAS, FAIXAS, NUMERO, POR, CasoRecuo
from gui.dialogs.cfd_areia import TabelaFixa
from gui.tipos import linhas_recuo as linhas
from gui.widgets.accessible_window import alinhar_formularios, rotulo_longo

CASAS = 3
MENOR_ESPESSURA, MAIOR_ESPESSURA = 0.001, 1.0e4      # [mm]
LINHAS_DA_TABELA = 6                                 # as que se veem sem rolar


@dataclass(frozen=True)
class SituacaoRecuo:
    """O que a página mostra; quem a monta é a janela principal (gui/tipos/recuo_cfd.py)."""

    situacao: str = ""                     # em que pé está a conta no disco
    recado: str = ""                       # a falha, o que impede de calcular ou os avisos do resultado
    passo: str = ""                        # o do trabalho desta análise, por extenso; vazio = nenhum
    andamento: str = ""
    rodando: bool = False
    pode: bool = False                     # há um solver, uma erosão calculada e nenhum trabalho em andamento
    continuar: bool = False                # há etapas que valem, e a conta não chegou ao fim
    acabou: bool = False                   # não há mais o que fazer com o que está no disco
    etapas: tuple[tuple[Any, ...], ...] = ()       # as linhas de linhas_recuo.etapas


class PaginaDoRecuo:
    """Classe de mistura de JanelaCFD."""

    def _pagina_recuo(self) -> QWidget:
        t = self.t
        self.recuo_fn: Callable[[], SituacaoRecuo] | None = None
        self.recuar_fn: Callable[[bool], object] | None = None
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        antes = len(self.formularios)
        form = self.form_recuo = self.nova_moldura("ui.cfd.recuo.grupo.entradas", coluna)
        self.recuo_ligado = QCheckBox(t("ui.cfd.recuo.ligado_marca"))
        form.addRow(t("ui.cfd.recuo.ligado"), self.recuo_ligado)
        form.addRow(rotulo_longo(t("ui.cfd.recuo.nota_ligado")))
        self.horizonte = self.novo_numero(form, "ui.cfd.recuo.horizonte", t("unidade.ano"), CASAS, *FAIXAS["horizonte"])
        self.por_etapas = self.nova_escolha(form, "ui.cfd.recuo.por", [(por, linhas.CHAVES_POR[por]) for por in POR])
        self.linha_etapas, self.etapas = self._linha_inteira(*ETAPAS, None)
        form.addRow(t("ui.cfd.recuo.etapas"), self.linha_etapas)
        self.passo_recuo = self.novo_numero(form, "ui.cfd.recuo.passo", t("ui.cfd.recuo.unidade_passo"), CASAS, *FAIXAS["passo"])
        self.linha_maximo, self.maximo_etapas = self._linha_inteira(*ETAPAS, None)
        form.addRow(t("ui.cfd.recuo.maximo"), self.linha_maximo)
        self.espessura = self.novo_numero(form, "ui.cfd.recuo.espessura", "mm", CASAS, MENOR_ESPESSURA, MAIOR_ESPESSURA)
        self.marca_espessura = self._com_marca(self.espessura)
        form.addRow(rotulo_longo(t("ui.cfd.recuo.nota_entradas")))
        alinhar_formularios(*self.formularios[antes:])
        moldura = QGroupBox(t("ui.cfd.recuo.grupo.conta"))
        dentro = QVBoxLayout(moldura)
        self.texto_recuo = rotulo_longo("")
        dentro.addWidget(self.texto_recuo)
        self.botao_recuar = QPushButton(t("ui.cfd.recuo.recuar"))
        self.botao_recuar_do_zero = QPushButton(t("ui.cfd.sim.recomecar"))
        self.botao_parar_recuo = QPushButton(t("ui.cfd.gerar.parar"))
        dentro.addLayout(self._lado_a_lado(self.botao_recuar, self.botao_recuar_do_zero, self.botao_parar_recuo))
        self.texto_passo_recuo, self.texto_andamento_recuo, self.texto_recado_recuo = (rotulo_longo("") for _ in range(3))
        for rotulo in (self.texto_passo_recuo, self.texto_andamento_recuo, self.texto_recado_recuo):
            dentro.addWidget(rotulo)
        self.tabela_etapas = TabelaFixa(t, linhas.COLUNAS, LINHAS_DA_TABELA)
        dentro.addWidget(self.tabela_etapas)
        coluna.addWidget(moldura)
        coluna.addWidget(rotulo_longo(t("ui.cfd.recuo.nota")))
        coluna.addStretch(1)
        self.botao_recuar.clicked.connect(lambda: self._recuar(False))
        self.botao_recuar_do_zero.clicked.connect(lambda: self._recuar(True))
        self.botao_parar_recuo.clicked.connect(lambda: self.parar_fn() if self.parar_fn is not None else None)
        self.por_etapas.currentIndexChanged.connect(self._mostrar_das_etapas)
        self._mostrar_das_etapas()
        self.pagina_recuo = pagina
        self.mostrar_recuo(SituacaoRecuo())
        self.recuo_ligado.toggled.connect(lambda _ligado: self._ligar_campos_do_recuo())
        self.marca_espessura.toggled.connect(lambda _marcada: self._ligar_campos_do_recuo())
        self._ligar_campos_do_recuo()
        return pagina

    def _ligar_campos_do_recuo(self) -> None:
        ligado = self.recuo_ligado.isChecked()
        for campo in (self.horizonte, self.por_etapas, self.etapas, self.passo_recuo, self.maximo_etapas, self.marca_espessura):
            campo.setEnabled(ligado)
        self.espessura.setEnabled(ligado and self.marca_espessura.isChecked())
        self.mostrar_recuo(self.recuo)

    def _mostrar_das_etapas(self) -> None:
        """Cada maneira de fixar o tamanho das etapas tem os seus campos."""
        pelo_numero = self.por_etapas.currentData() == NUMERO
        for campo, vale in ((self.linha_etapas, pelo_numero), (self.passo_recuo.parentWidget(), not pelo_numero), (self.linha_maximo, not pelo_numero)):
            self.form_recuo.setRowVisible(campo, vale)

    def _preencher_recuo(self, e: CasoRecuo) -> None:
        self.recuo_ligado.setChecked(e.ligado)
        self.horizonte.setValue(e.horizonte)
        self.escolher(self.por_etapas, e.por)
        self.etapas.setValue(e.etapas)
        self.passo_recuo.setValue(e.passo)
        self.maximo_etapas.setValue(e.maximo)
        self.marca_espessura.setChecked(e.espessura is not None)
        if e.espessura is not None:
            self.espessura.setValue(e.espessura)

    def _ler_recuo(self) -> dict[str, Any]:
        return CasoRecuo(ligado=self.recuo_ligado.isChecked(), horizonte=self.valor(self.horizonte), por=self.por_etapas.currentData(),
                         etapas=self.etapas.value(), passo=self.valor(self.passo_recuo), maximo=self.maximo_etapas.value(),
                         espessura=self.valor(self.espessura) if self.marca_espessura.isChecked() else None).para_dict()

    def atualizar_recuo(self) -> None:
        """Como `atualizar_geracao`: só com a página à vista."""
        if self.recuo_fn is not None and self.pagina_recuo.isVisible():
            self.mostrar_recuo(self.recuo_fn())

    def _recuar(self, do_zero: bool) -> None:
        if self._calculada_com_malha(self.texto_recado_recuo) and self.recuar_fn is not None:
            self.recuar_fn(do_zero)
            self.atualizar_recuo()

    def mostrar_recuo(self, s: SituacaoRecuo) -> None:
        t, ligado = self.t, self.recuo_ligado.isChecked()
        self.recuo = s
        self.texto_recuo.setText(s.situacao)
        self.texto_passo_recuo.setText(s.passo)
        self.texto_andamento_recuo.setText(s.andamento)
        self.texto_recado_recuo.setText(s.recado)
        self.botao_recuar.setText(t("ui.cfd.sim.continuar" if s.continuar else "ui.cfd.recuo.recuar"))
        self.botao_recuar.setEnabled(ligado and s.pode and not s.acabou)
        self.botao_recuar_do_zero.setEnabled(ligado and s.pode and (s.acabou or s.continuar))
        self.botao_parar_recuo.setEnabled(s.rodando)
        self.tabela_etapas.mostrar(s.etapas)
