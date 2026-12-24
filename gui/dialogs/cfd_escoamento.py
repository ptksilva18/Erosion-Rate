"""As páginas do ESCOAMENTO na janela da análise de CFD (gui/dialogs/cfd.py): as entradas dele com o fluido que vai ser simulado, e a
simulação, com o andamento dela.

Como na malha (gui/dialogs/cfd_malha.py), quem simula é a janela principal, em segundo plano: fechar esta janela não a interrompe, e
aberta de novo ela mostra em que pé está.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import matplotlib
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)

from core.cfd import convergencia
from core.cfd.caso_escoamento import COMPRESSIVEL, FAIXAS, FLUIDOS, INTEIROS, MODELOS, CasoEscoamento
from core.cfd.fluido import PA_POR_BAR
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import KELVIN_0C
from gui.dialogs.analise import NUMERO_MAIS_LARGO, TabelaResumo
from gui.graficos import escoamento_cfd as grafico
from gui.graficos.escoamento_cfd import DadosDoEscoamento
from gui.graficos.tela import ESTILO, TelaGrafico
from gui.tipos import linhas_escoamento as linhas
from gui.widgets import celulas
from gui.widgets.accessible_window import LARGURA_NUMERICA, alinhar_formularios, rotulo_longo
from gui.widgets.caixa_numerica import CaixaNumerica
from gui.widgets.celulas import TradutorDuplo, dica_exata
from gui.widgets.colunas import largura_coluna, sem_quebra
from gui.widgets.formatacao import texto_motivo
from gui.widgets.roda import CaixaInteira
from idiomas import Tradutor

CASAS = 3
P_INICIAL = 1.0                 # o valor mostrado enquanto nem o usuário nem a base dão a pressão [bara], e
T_INICIAL = 20.0                # a temperatura [°C]
PROCESSOS_MAXIMO = 4096         # o da caixa; o da malha é conferido antes de simular
FEITO, FALTA = "✓", "○"


@dataclass(frozen=True)
class SituacaoSimulacao:
    """O que a página da simulação mostra; quem a monta é a janela principal (gui/tipos/escoamento_cfd.py)."""

    situacao: str = ""                     # em que pé está o escoamento no disco
    pasta: str = ""                        # onde ele está ou vai ficar
    recado: str = ""                       # a falha, o que impede de simular ou os avisos do resultado
    passo: str = ""                        # o do trabalho desta análise, por extenso; vazio = nenhum
    andamento: str = ""                    # a iteração, o tempo de cada uma e o que falta, no máximo
    rodando: bool = False
    pode: bool = False                     # há um solver, e nenhum trabalho em andamento
    continuar: bool = False                # o que está no disco é desta análise e ainda não acabou
    acabou: bool = False                   # o que está no disco é desta análise, e não há mais o que fazer com ele
    dados: DadosDoEscoamento | None = None
    versao: Any = None                     # muda quando `dados` mudam: o gráfico e a tabela só se refazem então
    processos: int = 1                     # com quantos se vai simular
    informados: bool = False               # o usuário os escolheu
    maquina: str = ""                      # o que o computador e a malha deixam
    medidas: str = ""                      # o que a medida deu, ou o que ela está medindo


class TabelaCriterios(QTableWidget):
    """Os critérios da convergência: o nome, quanto está, o alvo. Tem sempre o tamanho de todos eles (a regra D)."""

    def __init__(self, t: Tradutor) -> None:
        super().__init__(0, 3)
        self.setHorizontalHeaderLabels([t(c) for c in ("ui.cfd.sim.col.criterio", "ui.cfd.sim.col.agora", "ui.cfd.sim.col.alvo")])
        self.verticalHeader().setVisible(False)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.horizontalHeader().setStretchLastSection(True)
        sem_quebra(self, range(3))
        celulas.instalar_copia(self, t)
        self.mostrar([(nome, 1.2345e-05, 1.2345e-05, True) for nome in linhas.nomes_dos_criterios(t)], t)
        altura = (self.horizontalHeader().sizeHint().height() + 2 * self.frameWidth()
                  + linhas.N_CRITERIOS * self.verticalHeader().defaultSectionSize())
        self.setFixedHeight(altura + self.horizontalScrollBar().sizeHint().height())
        self.setRowCount(0)

    def mostrar(self, criterios: list[tuple[str, float | str, float | str, bool | None]], t: Tradutor) -> None:
        self.setRowCount(len(criterios))
        for i, (nome, agora, alvo, atingido) in enumerate(criterios):
            self.setItem(i, 0, celulas.celula(f"{FEITO if atingido else FALTA} {nome}"))
            self.setItem(i, 1, celulas.celula_valor(agora, t))
            self.setItem(i, 2, celulas.celula_valor(alvo, t))
        for i in range(2):                         # só cresce: a tabela se refaz a cada segundo e não pode balançar
            self.setColumnWidth(i, max(self.columnWidth(i), largura_coluna(self, i)))


class PaginasDoEscoamento:
    """Classe de mistura de JanelaCFD."""

    # ---- as entradas -----------------------------------------------------------------------------------------------------
    def _pagina_escoamento(self) -> QWidget:
        t = self.t
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        antes = len(self.formularios)
        self.numeros_escoamento: dict[str, CaixaNumerica] = {}
        self.inteiros_escoamento: dict[str, CaixaInteira] = {}

        def numero(form: QFormLayout, nome: str, rotulo: str, unidade: str = "") -> CaixaNumerica:
            self.numeros_escoamento[nome] = self.novo_numero(form, rotulo, unidade, CASAS, *FAIXAS[nome])
            return self.numeros_escoamento[nome]

        form = self.nova_moldura("ui.cfd.esc.grupo.modelo", coluna)
        self.modelo = self.nova_escolha(form, "ui.cfd.esc.modelo", [(m, linhas.CHAVES_MODELO[m]) for m in MODELOS])
        numero(form, "rugosidade_um", "ui.cfd.esc.rugosidade", "µm")
        form.addRow(rotulo_longo(t("ui.cfd.esc.nota_modelo")))
        form = self.nova_moldura("ui.cfd.esc.grupo.fluido", coluna)
        self.fluido = self.nova_escolha(form, "ui.cfd.esc.fluido", [(f, linhas.CHAVES_FLUIDO[f]) for f in FLUIDOS])
        self.pressao = numero(form, "p_bara", "ui.cfd.esc.pressao", "bara")
        self.pressao.setValue(P_INICIAL)
        self.marca_pressao = self._com_marca(self.pressao)
        self.temperatura = numero(form, "t_c", "ui.cfd.esc.temperatura", "°C")
        self.temperatura.setValue(T_INICIAL)
        self.marca_temperatura = self._com_marca(self.temperatura)
        numero(form, "cp_gas", "ui.cfd.esc.cp_gas", "J/(kg·K)")
        numero(form, "c_liquido", "ui.cfd.esc.c_liquido", "J/(kg·K)")
        form.addRow(rotulo_longo(t("ui.cfd.esc.nota_fluido")))
        form = self.nova_moldura("ui.cfd.esc.grupo.convergencia", coluna)
        numero(form, "residuo", "ui.cfd.esc.residuo")
        numero(form, "variacao_pct", "ui.cfd.esc.variacao", "%")
        self._inteiro(form, "janela", "ui.cfd.esc.janela", "ui.cfd.esc.unidade_iteracoes")
        self._inteiro(form, "iteracoes", "ui.cfd.esc.iteracoes", "ui.cfd.esc.unidade_iteracoes")
        form.addRow(rotulo_longo(t("ui.cfd.esc.nota_convergencia")))
        form = self.nova_moldura("ui.cfd.esc.grupo.relaxacao", coluna)
        numero(form, "relaxacao_u", "ui.cfd.esc.relaxacao_u")
        numero(form, "relaxacao_p", "ui.cfd.esc.relaxacao_p")
        numero(form, "relaxacao_k", "ui.cfd.esc.relaxacao_k")
        numero(form, "relaxacao_pc", "ui.cfd.esc.relaxacao_pc")
        numero(form, "relaxacao_rho", "ui.cfd.esc.relaxacao_rho")
        form.addRow(rotulo_longo(t("ui.cfd.esc.nota_relaxacao")))
        form = self.nova_moldura("ui.cfd.esc.grupo.saida", coluna)
        numero(form, "saida_passo_d", "ui.cfd.esc.saida_passo", "D")
        self._inteiro(form, "saida_tentativas", "ui.cfd.esc.saida_tentativas", None)
        form.addRow(rotulo_longo(t("ui.cfd.esc.nota_saida")))
        alinhar_formularios(*self.formularios[antes:])
        self.fluido.currentIndexChanged.connect(lambda _i: self._ligar_o_que_muda())
        self._ligar_o_que_muda()
        self.botao_fluido = QPushButton(t("ui.ero.calcular"))
        self.botao_fluido.clicked.connect(self.calcular)
        coluna.addWidget(self.botao_fluido, 0, Qt.AlignmentFlag.AlignLeft)
        nomes = linhas.nomes_do_fluido(t)
        self.tabela_fluido = TabelaResumo(t, self.CABECALHOS, nomes, [NUMERO_MAIS_LARGO], len(nomes))
        coluna.addWidget(self.tabela_fluido, 1)
        self.situacao_fluido = rotulo_longo("")
        coluna.addWidget(self.situacao_fluido)
        return pagina

    def _ligar_o_que_muda(self) -> None:
        """As entradas que só o fluido de densidade variável usa ficam apagadas no outro."""
        comprime = self.fluido.currentData() == COMPRESSIVEL
        self.marca_temperatura.setEnabled(comprime)
        self.temperatura.setEnabled(comprime and self.marca_temperatura.isChecked())
        for nome in ("cp_gas", "c_liquido", "relaxacao_pc", "relaxacao_rho"):
            self.numeros_escoamento[nome].setEnabled(comprime)
        self.numeros_escoamento["relaxacao_p"].setEnabled(not comprime)

    def _inteiro(self, form: QFormLayout, nome: str, rotulo: str, unidade: str | None) -> None:
        linha, caixa = self._linha_inteira(*INTEIROS[nome], unidade)
        form.addRow(self.t(rotulo), linha)
        self.inteiros_escoamento[nome] = caixa

    def _linha_inteira(self, minimo: int, maximo: int, unidade: str | None) -> tuple[QWidget, CaixaInteira]:
        linha = QWidget()
        layout = QHBoxLayout(linha)
        layout.setContentsMargins(0, 0, 0, 0)
        caixa = CaixaInteira()
        caixa.setRange(minimo, maximo)
        caixa.setFixedWidth(LARGURA_NUMERICA)
        layout.addWidget(caixa)
        if unidade is not None:
            layout.addWidget(rotulo_longo(self.t(unidade)))
        layout.addStretch(1)
        return linha, caixa

    def _preencher_escoamento(self, e: CasoEscoamento) -> None:
        self.escolher(self.modelo, e.modelo)
        self.marca_pressao.setChecked(e.p_bara is not None)
        self.marca_temperatura.setChecked(e.t_c is not None)
        for nome, caixa in self.numeros_escoamento.items():
            valor = getattr(e, nome)
            if valor is not None:
                caixa.setValue(valor)
        for nome, caixa in self.inteiros_escoamento.items():
            caixa.setValue(getattr(e, nome))
        self.escolher(self.fluido, e.fluido)
        self._ligar_o_que_muda()

    def _ler_escoamento(self) -> dict[str, Any]:
        lidos: dict[str, Any] = {nome: self.valor(caixa) for nome, caixa in self.numeros_escoamento.items()}
        if not self.marca_pressao.isChecked():
            lidos["p_bara"] = None
        if not self.marca_temperatura.isChecked():
            lidos["t_c"] = None
        return CasoEscoamento(modelo=self.modelo.currentData(), fluido=self.fluido.currentData(), **lidos,
                              **{nome: caixa.value() for nome, caixa in self.inteiros_escoamento.items()}).para_dict()

    def _mostrar_fluido(self) -> None:
        """O fluido e o modelo, com a conta que acabou de sair; sem conta, o motivo."""
        self.tabela_fluido.setRowCount(0)
        dica_exata(self.situacao_fluido, self.situacao.text())
        if self.calculo is None or self.calculo.erro is not None:
            return
        fluido = self.calculo.resultado.fluido
        if fluido is None:
            motivo = texto_motivo(self.calculo.resultado.sem_malha, TradutorDuplo(self.t))
            dica_exata(self.situacao_fluido, self.t("ui.cfd.malha.sem_malha_motivo", nome=self.t("ui.cfd.malha.sem_malha"), motivo=motivo))
            return
        self.tabela_fluido.mostrar(linhas.fluido(self.calculo.resultado, TradutorDuplo(self.t)), self.t)
        if not self.marca_pressao.isChecked() and fluido.p is not None:      # a da base, à vista na caixa desligada
            self.pressao.setValue(fluido.p / PA_POR_BAR)
        if not self.marca_temperatura.isChecked() and fluido.mistura is not None:
            self.temperatura.setValue(fluido.mistura.t0 - KELVIN_0C)

    # ---- a simulação --------------------------------------------------------------------------------------------------------
    def _pagina_simulacao(self) -> QWidget:
        t = self.t
        self.simulacao_fn: Callable[[], SituacaoSimulacao] | None = None
        self.simular_fn: Callable[[bool], object] | None = None
        self.medir_fn: Callable[[], object] | None = None
        self.processos_fn: Callable[[int | None], None] | None = None
        self.versao_mostrada: Any = None
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        moldura = QGroupBox(t("ui.cfd.sim.grupo.processos"))
        dentro = QVBoxLayout(moldura)
        form = QFormLayout()
        linha, self.processos = self._linha_inteira(1, PROCESSOS_MAXIMO, None)
        form.addRow(t("ui.cfd.sim.processos"), linha)
        self.marca_processos: QCheckBox = self._com_marca(self.processos)
        dentro.addLayout(form)
        self.texto_maquina = rotulo_longo("")
        dentro.addWidget(self.texto_maquina)
        self.botao_medir = QPushButton(t("ui.cfd.sim.medir"))
        dentro.addWidget(self.botao_medir, 0, Qt.AlignmentFlag.AlignLeft)
        self.texto_medidas = rotulo_longo(t("ui.cfd.sim.nota_medir"))
        dentro.addWidget(self.texto_medidas)
        coluna.addWidget(moldura)
        moldura = QGroupBox(t("ui.cfd.sim.grupo.simulacao"))
        dentro = QVBoxLayout(moldura)
        self.texto_escoamento = rotulo_longo("")
        self.texto_pasta_escoamento = rotulo_longo("")
        dentro.addWidget(self.texto_escoamento)
        dentro.addWidget(self.texto_pasta_escoamento)
        botoes = QHBoxLayout()
        self.botao_simular = QPushButton(t("ui.cfd.sim.simular"))
        self.botao_recomecar = QPushButton(t("ui.cfd.sim.recomecar"))
        self.botao_parar_simulacao = QPushButton(t("ui.cfd.gerar.parar"))
        self.botao_pasta_escoamento = QPushButton(t("ui.cfd.gerar.abrir_pasta"))
        for botao in (self.botao_simular, self.botao_recomecar, self.botao_parar_simulacao, self.botao_pasta_escoamento):
            botoes.addWidget(botao)
        botoes.addStretch(1)
        dentro.addLayout(botoes)
        self.texto_passo = rotulo_longo("")
        self.texto_andamento = rotulo_longo("")
        self.texto_recado_simulacao = rotulo_longo("")
        for rotulo in (self.texto_passo, self.texto_andamento, self.texto_recado_simulacao):
            dentro.addWidget(rotulo)
        coluna.addWidget(moldura)
        self.tabela_criterios = TabelaCriterios(t)
        coluna.addWidget(self.tabela_criterios)
        self.tela_residuos = TelaGrafico(t, com_barra=False)
        coluna.addWidget(self.tela_residuos, 1)
        coluna.addWidget(rotulo_longo(t("ui.cfd.sim.nota")))
        self.botao_simular.clicked.connect(lambda: self._simular(False))
        self.botao_recomecar.clicked.connect(lambda: self._simular(True))
        self.botao_medir.clicked.connect(self._medir)
        self.botao_parar_simulacao.clicked.connect(lambda: self.parar_fn() if self.parar_fn is not None else None)
        self.botao_pasta_escoamento.clicked.connect(self._abrir_pasta_escoamento)
        self.marca_processos.toggled.connect(lambda _ligada: self._escolheu_processos())
        self.processos.valueChanged.connect(lambda _n: self._escolheu_processos())
        self.pagina_simulacao = pagina
        self._ligar_processos = True
        self.mostrar_simulacao(SituacaoSimulacao())
        return pagina

    def atualizar_simulacao(self) -> None:
        """Como `atualizar_geracao`: só com a página à vista."""
        if self.simulacao_fn is not None and self.pagina_simulacao.isVisible():
            self.mostrar_simulacao(self.simulacao_fn())

    def _escolheu_processos(self) -> None:
        """O usuário mudou o número: ele vai às configurações do programa (e não ao projeto: é do computador)."""
        if self._ligar_processos and self.processos_fn is not None:
            self.processos_fn(self.processos.value() if self.marca_processos.isChecked() else None)
            self.atualizar_simulacao()

    def _calculada_com_malha(self, recado: QLabel) -> bool:
        """A análise calculada com as entradas que estão na janela; sem malha, o motivo em `recado`."""
        self.calcular()
        if self.calculo is None or self.calculo.erro is not None or self.calculo.resultado.malha is None:
            recado.setText(self.situacao_fluido.text())
            return False
        return True

    def _simular(self, do_zero: bool) -> None:
        if self._calculada_com_malha(self.texto_recado_simulacao) and self.simular_fn is not None:
            self.simular_fn(do_zero)
            self.atualizar_simulacao()

    def _medir(self) -> None:
        if self._calculada_com_malha(self.texto_recado_simulacao) and self.medir_fn is not None:
            self.medir_fn()
            self.atualizar_simulacao()

    def _abrir_pasta_escoamento(self) -> None:
        if not self.abrir_url(QUrl.fromLocalFile(self.simulacao.pasta)):
            self.texto_recado_simulacao.setText(self.t("ui.cfd.gerar.pasta_nao_abriu", pasta=self.simulacao.pasta))

    def mostrar_simulacao(self, s: SituacaoSimulacao) -> None:
        t = self.t
        self.simulacao = s
        self.texto_escoamento.setText(s.situacao)
        self.texto_pasta_escoamento.setText(t("ui.cfd.gerar.pasta", pasta=s.pasta) if s.pasta else "")
        self.texto_recado_simulacao.setText(s.recado)
        self.texto_passo.setText(s.passo)
        self.texto_andamento.setText(s.andamento)
        self.texto_maquina.setText(s.maquina)
        self.texto_medidas.setText(s.medidas or t("ui.cfd.sim.nota_medir"))
        self._ligar_processos = False
        self.marca_processos.setChecked(s.informados)
        self.processos.setValue(s.processos)
        self._ligar_processos = True
        self.botao_simular.setText(t("ui.cfd.sim.continuar" if s.continuar else "ui.cfd.sim.simular"))
        self.botao_simular.setEnabled(s.pode and not s.acabou)
        self.botao_recomecar.setEnabled(s.pode and (s.acabou or s.continuar))
        self.botao_medir.setEnabled(s.pode)
        self.botao_parar_simulacao.setEnabled(s.rodando)
        self.botao_pasta_escoamento.setEnabled(bool(s.pasta) and Path(s.pasta).is_dir())
        if s.versao != self.versao_mostrada:
            self.versao_mostrada = s.versao
            self._mostrar_convergencia(s.dados)

    def _mostrar_convergencia(self, dados: DadosDoEscoamento | None) -> None:
        """A tabela dos critérios e o gráfico dos resíduos."""
        t = TradutorDuplo(self.t)
        eixos = self.tela_residuos.eixos_novos()
        self.tabela_criterios.setRowCount(0)
        if dados is None:
            eixos.set_axis_off()
        else:
            try:
                h = dados.historico()
                self.tabela_criterios.mostrar(linhas.criterios(convergencia.avaliar(h, dados.caso), dados.caso, t), self.t)
                with matplotlib.rc_context(ESTILO):
                    grafico.residuos(eixos, dados.caso, h, t)
            except ErroEntrada as erro:             # os arquivos do caso saíram do lugar ou não se leem
                eixos.set_axis_off()
                self.texto_recado_simulacao.setText(texto_motivo(erro, self.t))
        self.tela_residuos.redesenhar()

    # ---- a saída alongada durante a simulação ---------------------------------------------------------------------------------
    def alongou(self, l_jusante_d: float) -> None:
        """A simulação alongou a saída e a análise já tem o comprimento novo: a caixa dela o mostra."""
        self.caixas["l_jusante_d"].setValue(l_jusante_d)
        self.marcas["l_jusante_d"].setChecked(True)
