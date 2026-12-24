"""A página do ESCOAMENTO NO TEMPO na janela da análise de CFD (gui/dialogs/cfd.py): se a areia anda num escoamento que muda no tempo, as entradas dele e
a simulação, com o andamento dela.

Como nas outras (gui/dialogs/cfd_escoamento.py), quem simula é a janela principal, em segundo plano.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import matplotlib
from PyQt6.QtWidgets import QCheckBox, QGroupBox, QPushButton, QVBoxLayout, QWidget

from core.cfd.caso_tempo import FAIXAS, VOLTAS, CasoTempo
from core.dnv.avisos import ErroEntrada
from gui.graficos import tempo_cfd as grafico
from gui.graficos.tela import ESTILO, TelaGrafico
from gui.graficos.tempo_cfd import DadosNoTempo
from gui.tipos import linhas_tempo as linhas
from gui.widgets.accessible_window import alinhar_formularios, rotulo_longo
from gui.widgets.caixa_numerica import CaixaNumerica
from gui.widgets.celulas import TradutorDuplo, dica_exata
from gui.widgets.formatacao import texto_motivo

CASAS = 3


@dataclass(frozen=True)
class SituacaoNoTempo:
    """O que a página mostra; quem a monta é a janela principal (gui/tipos/tempo_cfd.py)."""

    situacao: str = ""                     # em que pé está o escoamento no tempo no disco
    recado: str = ""                       # a falha, o que impede de simular ou os avisos do resultado
    passo: str = ""                        # o do trabalho desta análise, por extenso; vazio = nenhum
    andamento: str = ""
    rodando: bool = False
    pode: bool = False                     # há um solver, um permanente de onde partir e nenhum trabalho em andamento
    continuar: bool = False                # o que está no disco é desta análise e ainda não acabou
    acabou: bool = False                   # o que está no disco é desta análise, e não há mais o que fazer com ele
    dados: DadosNoTempo | None = None
    versao: Any = None                     # muda quando `dados` mudam: o gráfico só se refaz então
    tamanho: str = ""                      # quanto dura D/U e quanto disco a simulação ocupa


class PaginaNoTempo:
    """Classe de mistura de JanelaCFD."""

    def _pagina_tempo(self) -> QWidget:
        t = self.t
        self.tempo_fn: Callable[[], SituacaoNoTempo] | None = None
        self.simular_tempo_fn: Callable[[bool], object] | None = None
        self.versao_no_tempo: Any = None
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        antes = len(self.formularios)
        form = self.nova_moldura("ui.cfd.tempo.grupo.entradas", coluna)
        self.tempo_ligado = QCheckBox(t("ui.cfd.tempo.ligado_marca"))
        form.addRow(t("ui.cfd.tempo.ligado"), self.tempo_ligado)
        form.addRow(rotulo_longo(t("ui.cfd.tempo.nota_ligado")))
        self.numeros_tempo: dict[str, CaixaNumerica] = {
            nome: self.novo_numero(form, rotulo, unidade, CASAS, *FAIXAS[nome]) for nome, rotulo, unidade in linhas.CAMPOS}
        linha, self.voltas = self._linha_inteira(*VOLTAS, None)
        form.addRow(t("ui.cfd.tempo.voltas"), linha)
        for caixa in (*self.numeros_tempo.values(), self.voltas):
            self.tempo_ligado.toggled.connect(caixa.setEnabled)
            caixa.setEnabled(False)
        form.addRow(rotulo_longo(t("ui.cfd.tempo.nota_entradas")))
        self.texto_tamanho = rotulo_longo("")
        form.addRow(self.texto_tamanho)
        alinhar_formularios(*self.formularios[antes:])
        moldura = QGroupBox(t("ui.cfd.tempo.grupo.simulacao"))
        dentro = QVBoxLayout(moldura)
        self.texto_tempo = rotulo_longo("")
        dentro.addWidget(self.texto_tempo)
        self.botao_simular_tempo = QPushButton(t("ui.cfd.sim.simular"))
        self.botao_recomecar_tempo = QPushButton(t("ui.cfd.sim.recomecar"))
        self.botao_parar_tempo = QPushButton(t("ui.cfd.gerar.parar"))
        dentro.addLayout(self._lado_a_lado(self.botao_simular_tempo, self.botao_recomecar_tempo, self.botao_parar_tempo))
        self.texto_passo_tempo, self.texto_andamento_tempo, self.texto_recado_tempo = (rotulo_longo("") for _ in range(3))
        for rotulo in (self.texto_passo_tempo, self.texto_andamento_tempo, self.texto_recado_tempo):
            dentro.addWidget(rotulo)
        coluna.addWidget(moldura)
        self.tela_tempo = TelaGrafico(t, com_barra=False)
        coluna.addWidget(self.tela_tempo, 1)
        coluna.addWidget(rotulo_longo(t("ui.cfd.tempo.nota")))
        self.botao_simular_tempo.clicked.connect(lambda: self._simular_tempo(False))
        self.botao_recomecar_tempo.clicked.connect(lambda: self._simular_tempo(True))
        self.botao_parar_tempo.clicked.connect(lambda: self.parar_fn() if self.parar_fn is not None else None)
        self.tempo_ligado.toggled.connect(lambda _ligado: self.mostrar_no_tempo(self.no_tempo))
        self.pagina_tempo = pagina
        self.mostrar_no_tempo(SituacaoNoTempo())
        return pagina

    def _preencher_tempo(self, e: CasoTempo) -> None:
        self.tempo_ligado.setChecked(e.ligado)
        for nome, caixa in self.numeros_tempo.items():
            caixa.setValue(getattr(e, nome))
        self.voltas.setValue(e.voltas)

    def _ler_tempo(self) -> dict[str, Any]:
        return CasoTempo(ligado=self.tempo_ligado.isChecked(), voltas=self.voltas.value(),
                         **{nome: self.valor(caixa) for nome, caixa in self.numeros_tempo.items()}).para_dict()

    def atualizar_no_tempo(self) -> None:
        """Como `atualizar_geracao`: só com a página à vista."""
        if self.tempo_fn is not None and self.pagina_tempo.isVisible():
            self.mostrar_no_tempo(self.tempo_fn())

    def _simular_tempo(self, do_zero: bool) -> None:
        if self._calculada_com_malha(self.texto_recado_tempo) and self.simular_tempo_fn is not None:
            self.simular_tempo_fn(do_zero)
            self.atualizar_no_tempo()

    def mostrar_no_tempo(self, s: SituacaoNoTempo) -> None:
        t, ligado = self.t, self.tempo_ligado.isChecked()
        self.no_tempo = s
        self.texto_tempo.setText(s.situacao)
        self.texto_passo_tempo.setText(s.passo)
        dica_exata(self.texto_andamento_tempo, s.andamento)
        self.texto_recado_tempo.setText(s.recado)
        dica_exata(self.texto_tamanho, s.tamanho)
        self.botao_simular_tempo.setText(t("ui.cfd.sim.continuar" if s.continuar else "ui.cfd.sim.simular"))
        self.botao_simular_tempo.setEnabled(ligado and s.pode and not s.acabou)
        self.botao_recomecar_tempo.setEnabled(ligado and s.pode and (s.acabou or s.continuar))
        self.botao_parar_tempo.setEnabled(s.rodando)
        if s.versao != self.versao_no_tempo:
            self.versao_no_tempo = s.versao
            self._desenhar_no_tempo(s.dados)

    def _desenhar_no_tempo(self, dados: DadosNoTempo | None) -> None:
        eixos = self.tela_tempo.eixos_novos(2)
        try:
            if dados is not None:
                with matplotlib.rc_context(ESTILO):
                    grafico.monitores(eixos, dados, TradutorDuplo(self.t))
        except ErroEntrada as erro:                 # os arquivos do caso saíram do lugar ou não se leem
            dados = None
            self.texto_recado_tempo.setText(texto_motivo(erro, self.t))
        if dados is None:
            for eixo in eixos:
                eixo.set_axis_off()
        self.tela_tempo.redesenhar()
