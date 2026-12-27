"""A janela principal. Rodar: `python -m gui.main`.

O leiaute (docs/ARQUITETURA.md, «A janela principal»):
  menu (File · Edit · View · Tools · Help) e barra de ferramentas;
  à esquerda, o dock «Project»: a árvore do projeto, com UMA linha por análise (o nome e o estado), em cadeia —
  uma análise que depende de outra fica debaixo dela (core/analises.py, D-2026-12-18-5);
  no centro, as abas de trabalho da análise SELECIONADA — «Model» (o desenho cotado do componente, gui/desenhos/),
  «Results» (a variável escolhida num combobox + a tabela dos valores) e «Charts» (sensibilidade, vida e F(α),
  gui/graficos/);
  à direita, o dock «Properties»: o resumo da análise selecionada (o tipo, o estado, as entradas, os resultados, os
  avisos, a cadeia) com os botões Edit inputs… e Recalculate (gui/widgets/propriedades.py);
  embaixo, o dock «Messages»: UMA lista com o registro, os avisos e os erros, cada linha com a hora, a gravidade e a
  análise de origem; filtra, copia, exporta; clicar numa linha seleciona a análise (gui/widgets/mensagens.py);
  a barra de estado (o projeto, as unidades, o estado; enquanto uma malha do CFD é gerada, o passo dela e o botão Stop).
Os docks movem-se, empilham-se e fecham-se; a geometria grava-se ao sair e volta ao abrir. Sem
geometria gravada, a janela nasce em 85 % da área útil, centrada. O mínimo cabe na menor área útil
prevista (1366 × 728 a 125 %).

A língua (português, inglês, espanhol) escolhe-se em View → Language e grava-se nas configurações; todo texto
da tela vem de idiomas/ (D-2026-12-17-2). Os nomes internos dos docks e da barra (o saveState) são fixos,
independentes da língua — senão o leiaute gravado se perderia ao trocar de língua.

As análises: Tools → New … cria uma (ela entra no projeto no primeiro Calcular ou no OK); o menu Edit, o menu de
contexto da árvore e o duplo clique editam, recalculam, duplicam, renomeiam e apagam a análise selecionada. Os
cálculos valem só na sessão (`calculos`): abrir um projeto nunca recalcula, e o estado de cada análise diz se o
cálculo dela ainda corresponde às entradas (e às análises de que depende).
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

from PyQt6.QtCore import QByteArray, QPoint, QSettings, QSize, Qt, QTimer, QUrl
from PyQt6.QtGui import QAction, QActionGroup, QCloseEvent, QDesktopServices, QGuiApplication, QKeySequence
from PyQt6.QtWidgets import (
    QApplication,
    QComboBox,
    QDockWidget,
    QFileDialog,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMessageBox,
    QTableWidget,
    QTabWidget,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from core import analises as an
from core.analises import Analise, Calculo
from core.dnv import materiais
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from core.dnv.choke_abertura import Abertura
from core.dnv.resultado import Resultado
from core.dnv.riser import ResultadoRiser
from core.geometria import riser as riser_geo
from core.geometria import rota as rota_geo
from core.projeto import EXTENSAO, FORMATO, ErroProjeto, Projeto, carregar, salvar
from core.projeto import texto as texto_projeto
from gui import ajuda
from gui.desenhos.vista_modelo import VistaModelo
from gui.dialogs.analise import JanelaAnalise
from gui.dialogs.choke import JanelaChoke
from gui.dialogs.erosao import JanelaErosao
from gui.dialogs.riser import JanelaRiser
from gui.dialogs.riser import linhas_situacao as linhas_situacao_riser
from gui.dialogs.rota import JanelaRota, linhas_situacao
from gui.dialogs.sobre import JanelaSobre
from gui.graficos.painel import PainelGraficos
from gui.icones.na_janela import IconesDaJanela
from gui.tipos.equacoes_cfd import EquacoesCFD
from gui.tipos.erosao_cfd import ErosaoCFD
from gui.tipos.escoamento_cfd import EscoamentoCFD
from gui.tipos.malha_cfd import MalhaCFD
from gui.tipos.principal import AnalisesPorDefinicao
from gui.tipos.recuo_cfd import RecuoCFD
from gui.tipos.registro import DEFINICOES
from gui.tipos.tempo_cfd import TempoCFD
from gui.vista3d import escolha_gl
from gui.widgets import campos_erosao as ce
from gui.widgets import celulas
from gui.widgets import icones
from gui.widgets.accessible_window import area_rolavel
from gui.widgets.colunas import largura_coluna, sem_quebra
from gui.widgets.formatacao import (
    SAIDAS,
    aviso_guardado,
    avisos_unicos,
    erro_guardado,
    linhas_intermediarios,
    linhas_rota,
    linhas_saidas,
    texto_motivo,
    unidade,
)
from gui.widgets.mensagens import AVISO, PainelMensagens
from gui.widgets.propriedades import PainelPropriedades
from gui.widgets import texto_camadas
from gui.widgets import textos as tx
from idiomas import LINGUAS, NOMES, PADRAO, Tradutor
from idiomas import numeros

TITULO = "Erosion Rate"  # o nome do programa
ORGANIZACAO = "Erosion Rate"  # a chave das configurações gravadas
MINIMO_PRINCIPAL = QSize(800, 500)
FRACAO_INICIAL = 0.85
FRACAO_LATERAL = 0.18   # a largura inicial dos docks Project e Properties
LARGURA_DO_ICONE = 24    # px que o ícone de cada análise toma na árvore: o dock Project tem-nos a mais, e a coluna do estado não se corta
FRACAO_MENSAGENS = 0.22 # a altura inicial do dock Messages — a área de trabalho é a MAIOR
ID_WINDOWS = "ErosionRate.ErosionRate"  # o AppUserModelID: a barra de tarefas do Windows mostra o ícone do programa
ABERTA_MS = 1000  # a janela que fica este tempo aberta abriu: a placa de vídeo não precisa de outra prova na próxima vez
PAPEL_ID = Qt.ItemDataRole.UserRole # o identificador da análise guardado no item da árvore
COLUNA_NOME, COLUNA_ESTADO = 0, 1
CASAS_TODAS = "todas"  # o valor gravado de «todos os dígitos» nas configurações (o número de casas vai como inteiro)

# as chaves de texto (literais: a régua dos idiomas as varre)
CHAVES_ESTADO = {
    an.NAO_CALCULADA: "ui.analise.estado.nao_calculada",
    an.CALCULADA: "ui.analise.estado.calculada",
    an.DESATUALIZADA: "ui.analise.estado.desatualizada",
    an.ERRO_ENTRADA: "ui.analise.estado.erro_entrada",
    an.ERRO_CALCULO: "ui.analise.estado.erro_calculo",
    an.TIPO_DESCONHECIDO: "ui.analise.estado.tipo_desconhecido",
}
CHAVES_TIPO = {an.TIPO_EROSAO: "ui.analise.tipo.erosao", an.TIPO_CHOKE: "ui.analise.tipo.choke_abertura",
               an.TIPO_ROTA: "ui.analise.tipo.rota", an.TIPO_RISER: "ui.analise.tipo.riser",
               **{d.tipo: d.chave_tipo for d in DEFINICOES.values()}}
# as entradas da abertura de choke no Properties: (a chave, o rótulo, a unidade; None = a unidade da carga)
LINHAS_CHOKE = (("p1_bara", "ui.chk.p1", "bara"), ("p2_bara", "ui.chk.p2", "bara"),
                ("rho1_m", "ui.chk.rho1", "kg/m³"), ("rho2_m", "ui.chk.rho2", "kg/m³"), ("carga", "ui.chk.carga", None))

Celula = float | str | tuple[str, str]           # um número, um texto, ou (o texto da tela, o texto exato)
Series = dict[str, list[tuple[Celula, Celula]]]  # as seções da aba Results: o título → as linhas (o nome, o valor)
JanelaEntradas = JanelaErosao | JanelaChoke | JanelaRota | JanelaRiser | JanelaAnalise  # as janelas de uma análise


class PainelResultados(QWidget):
    """Os resultados prontos e selecionáveis: escolhe-se a variável no combobox, a tabela mostra os valores.
    A 1.ª coluna é a posição (número) ou o nome da grandeza (texto); a 2.ª, o valor com as casas decimais da tela,
    o exato (repr) na dica e no Copy (gui/widgets/celulas.py, D-2026-12-19-4). Um valor também pode ser texto (o que
    limita a areia, a causa de uma falha)."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._series: Series = {}
        self.t = Tradutor()  # as casas decimais da tela (a janela principal dá o seu em `definir_tradutor`)
        self.variavel = QComboBox()
        self.tabela = QTableWidget(0, 2)
        self.tabela.setHorizontalHeaderLabels(["Position", "Value"])
        self.tabela.horizontalHeader().setStretchLastSection(True)
        sem_quebra(self.tabela, (0,))  # o nome da grandeza inteiro (BUGS.md §11); o valor fica com a sobra
        self.rotulo_variavel = QLabel("Variable:")
        topo = QHBoxLayout()
        topo.addWidget(self.rotulo_variavel)
        topo.addWidget(self.variavel, 1)
        coluna = QVBoxLayout(self)
        coluna.addLayout(topo)
        coluna.addWidget(self.tabela, 1)
        self.variavel.currentTextChanged.connect(self._mostrar)
        celulas.instalar_copia(self.tabela, self.t)

    def definir_tradutor(self, t: Tradutor) -> None:
        """A língua e as casas decimais novas: a tabela se escreve de novo (os valores guardados são os exatos)."""
        self.t = t
        celulas.traduzir_copia(self.tabela, t)
        self._mostrar(self.variavel.currentText())

    def definir(self, series: Series, cabecalhos: tuple[str, str] | None = None) -> None:
        self._series = dict(series)
        if cabecalhos is not None:
            self.tabela.setHorizontalHeaderLabels(list(cabecalhos))
        self.variavel.blockSignals(True)
        self.variavel.clear()
        self.variavel.addItems(list(self._series))
        self.variavel.blockSignals(False)
        self._mostrar(self.variavel.currentText())

    def trocar(self, series: Series) -> None:
        """Os valores novos de algumas das seções que já lá estão: a que se vê continua à vista."""
        self._series = {**self._series, **{nome: linhas for nome, linhas in series.items() if nome in self._series}}
        if self.variavel.currentText() in series:
            self._mostrar(self.variavel.currentText())

    def escolher(self, nome: str) -> None:
        self.variavel.setCurrentIndex(max(self.variavel.findText(nome), 0))

    def _mostrar(self, nome: str) -> None:
        pontos = self._series.get(nome, [])
        self.tabela.setRowCount(len(pontos))
        for i, (x, y) in enumerate(pontos):
            self.tabela.setItem(i, 0, celulas.celula_valor(x, self.t))
            self.tabela.setItem(i, 1, celulas.celula_valor(y, self.t))
        self.tabela.setColumnWidth(0, largura_coluna(self.tabela, 0))


class MainWindow(IconesDaJanela, AnalisesPorDefinicao,MalhaCFD, EscoamentoCFD, TempoCFD, ErosaoCFD, RecuoCFD, EquacoesCFD, QMainWindow):
    """A janela principal. As análises de gui/tipos/ (o ensaio de material, a areia pela sonda, a gestão de areia, o
    diagnóstico de choke, a preparação do CFD) entram pela classe de mistura AnalisesPorDefinicao (gui/tipos/principal.py);
    a malha, o escoamento e a erosão do CFD, que um programa de fora faz em segundo plano, pela MalhaCFD (gui/tipos/malha_cfd.py), pela
    EscoamentoCFD (gui/tipos/escoamento_cfd.py), pela TempoCFD (gui/tipos/tempo_cfd.py), pela ErosaoCFD (gui/tipos/erosao_cfd.py),
    pela RecuoCFD (gui/tipos/recuo_cfd.py) e pela EquacoesCFD (gui/tipos/equacoes_cfd.py)."""

    def __init__(self, configuracoes: QSettings | None = None) -> None:
        super().__init__()
        self.configuracoes = configuracoes or QSettings(ORGANIZACAO, TITULO)
        lingua = self.configuracoes.value("idioma", PADRAO)
        self.t = Tradutor(lingua if isinstance(lingua, str) else PADRAO, self._casas_gravadas())
        self.projeto = Projeto()
        self.caminho: Path | None = None
        self.dialogo_aberto: JanelaEntradas | None = None
        self.calculos: dict[str, Calculo] = {}  # os cálculos da sessão, por análise (não vão ao arquivo)
        self._versao = 0  # cresce a cada cálculo da sessão (core.analises.Calculo.versao)
        self.id_selecionado: str | None = None  # a análise selecionada na árvore (None = o projeto)
        self._chave_vistas: tuple | None = None  # o que o Model e o Charts mostram (para não refazer à toa)
        self.itens: dict[str, QTreeWidgetItem] = {}
        self._salvo = texto_projeto(self.projeto)  # o texto da última gravação: alterado = diferente dele
        # o menu Help: a pasta dos manuais e quem abre o PDF (o leitor do sistema); as réguas trocam os dois
        self.pasta_manuais = ajuda.PASTA_MANUAIS
        self.arquivo_exemplo = ajuda.ARQUIVO_EXEMPLO
        self.abrir_url = QDesktopServices.openUrl
        self.setMinimumSize(MINIMO_PRINCIPAL)
        self.setDockOptions(
            QMainWindow.DockOption.AnimatedDocks
            | QMainWindow.DockOption.AllowNestedDocks
            | QMainWindow.DockOption.AllowTabbedDocks
        )
        # o centro: as abas de trabalho
        self.abas_centrais = QTabWidget()
        self.abas_centrais.setDocumentMode(True)
        self.vista_modelo = VistaModelo(self.t)
        self.resultados = PainelResultados()
        self.resultados.definir_tradutor(self.t)
        self.graficos = PainelGraficos(self.t)
        # o desenho e os gráficos têm um mínimo funcional (regra H): dentro de uma rolagem, para não forçar o
        # mínimo da janela principal acima da menor tela prevista
        self.abas_centrais.addTab(area_rolavel(self.vista_modelo), "Model")
        self.abas_centrais.addTab(self.resultados, "Results")
        self.abas_centrais.addTab(area_rolavel(self.graficos), "Charts")
        self.setCentralWidget(self.abas_centrais)
        # os docks
        self.arvore = QTreeWidget()
        self.arvore.setColumnCount(2)
        cabecalho = self.arvore.header()
        # as colunas no tamanho do texto (nenhum nome cortado com «…»); num dock estreito, a árvore rola na horizontal
        cabecalho.setStretchLastSection(False)
        cabecalho.setSectionResizeMode(COLUNA_NOME, QHeaderView.ResizeMode.ResizeToContents)
        cabecalho.setSectionResizeMode(COLUNA_ESTADO, QHeaderView.ResizeMode.ResizeToContents)
        self.arvore.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.item_raiz = QTreeWidgetItem(self.arvore, [""])
        self.dock_projeto = self._dock("dock_project", self.arvore, Qt.DockWidgetArea.LeftDockWidgetArea)
        self.propriedades = PainelPropriedades()
        self.dock_propriedades = self._dock(
            "dock_properties", area_rolavel(self.propriedades), Qt.DockWidgetArea.RightDockWidgetArea
        )
        self.mensagens = PainelMensagens()
        self.dock_mensagens = self._dock("dock_messages", self.mensagens, Qt.DockWidgetArea.BottomDockWidgetArea)
        # os menus, a barra de ferramentas e a barra de estado
        self._menus()
        self._criar_malha_cfd()
        self.estado_projeto = QLabel()
        self.estado_unidades = QLabel()
        self.statusBar().addPermanentWidget(self.estado_projeto)
        self.statusBar().addPermanentWidget(self.estado_unidades)
        self.arvore.currentItemChanged.connect(self._ao_mudar_item)
        self.arvore.itemDoubleClicked.connect(self._ao_duplo_clique)
        self.arvore.customContextMenuRequested.connect(self._menu_contexto)
        self.propriedades.botao_editar.clicked.connect(self.editar_analise)
        self.propriedades.botao_recalcular.clicked.connect(self.recalcular_analise)
        self.mensagens.origem_escolhida.connect(self.selecionar)
        self._traduzir()
        self._restaurar_geometria()

    # ---- montagem -------------------------------------------------------------------------------
    def _dock(self, nome_interno: str, widget: QWidget, area: Qt.DockWidgetArea) -> QDockWidget:
        dock = QDockWidget(self)
        dock.setObjectName(nome_interno)  # o saveState precisa do nome — fixo, independente da língua
        dock.setWidget(widget)
        self.addDockWidget(area, dock)
        return dock

    def _acao(self, gatilho, atalho: QKeySequence.StandardKey | None = None) -> QAction:
        acao = QAction(self)
        if atalho is not None:
            acao.setShortcut(QKeySequence(atalho))
        acao.triggered.connect(gatilho)
        return acao

    def _menus(self) -> None:
        barra = self.menuBar()
        self.menu_arquivo = barra.addMenu("")
        self.acao_novo = self._acao(self.novo_projeto, QKeySequence.StandardKey.New)
        self.acao_abrir = self._acao(self.abrir_projeto, QKeySequence.StandardKey.Open)
        self.acao_salvar = self._acao(self.salvar_projeto, QKeySequence.StandardKey.Save)
        self.acao_salvar_como = self._acao(self.salvar_projeto_como, QKeySequence.StandardKey.SaveAs)
        self.acao_sair = self._acao(self.close, QKeySequence.StandardKey.Quit)
        self.acao_exemplo = self._acao(self.abrir_exemplo)
        for acao in (self.acao_novo, self.acao_abrir, self.acao_exemplo, self.acao_salvar, self.acao_salvar_como):
            self.menu_arquivo.addAction(acao)
        self.menu_arquivo.addSeparator()
        self.menu_arquivo.addAction(self.acao_sair)
        # Edit: as ações sobre a análise selecionada (as mesmas do menu de contexto da árvore). Os atalhos F2 e
        # Delete valem só com o foco na árvore — fora dela, Delete apaga texto, não uma análise.
        self.menu_editar = barra.addMenu("")
        self.acao_editar = self._acao(self.editar_analise)
        self.acao_recalcular = self._acao(self.recalcular_analise)
        self.acao_recalcular.setShortcut(QKeySequence(Qt.Key.Key_F5))
        self.acao_duplicar = self._acao(self.duplicar_analise)
        self.acao_renomear = self._acao(self.renomear_analise)
        self.acao_apagar = self._acao(self.apagar_analise)
        for acao, tecla in ((self.acao_renomear, Qt.Key.Key_F2), (self.acao_apagar, Qt.Key.Key_Delete)):
            acao.setShortcut(QKeySequence(tecla))
            acao.setShortcutContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
            self.arvore.addAction(acao)
        self.acoes_analise = (self.acao_editar, self.acao_recalcular, self.acao_duplicar, self.acao_renomear,
                              self.acao_apagar)
        for acao in self.acoes_analise:
            self.menu_editar.addAction(acao)
        self.menu_exibir = barra.addMenu("")
        for dock in (self.dock_projeto, self.dock_propriedades, self.dock_mensagens):
            self.menu_exibir.addAction(dock.toggleViewAction())
        self.menu_exibir.addSeparator()
        self.menu_idioma = self.menu_exibir.addMenu("")
        self.grupo_idioma = QActionGroup(self)
        self.acoes_idioma: dict[str, QAction] = {}
        for lingua in LINGUAS:
            acao = QAction(NOMES[lingua], self, checkable=True)
            acao.setChecked(lingua == self.t.lingua)
            acao.triggered.connect(lambda _marcada, l=lingua: self.definir_idioma(l))
            self.grupo_idioma.addAction(acao)
            self.menu_idioma.addAction(acao)
            self.acoes_idioma[lingua] = acao
        # as casas decimais da tela (D-2026-12-19-4): 0 a 10, ou todos os dígitos (o repr)
        self.menu_casas = self.menu_exibir.addMenu("")
        self.grupo_casas = QActionGroup(self)
        self.acoes_casas: dict[int | None, QAction] = {}
        for casas in (*numeros.OPCOES, None):
            if casas is None:
                self.menu_casas.addSeparator()
            acao = QAction(str(casas) if casas is not None else "", self, checkable=True)
            acao.setChecked(casas == self.t.casas)
            acao.triggered.connect(lambda _marcada, c=casas: self.definir_casas(c))
            self.grupo_casas.addAction(acao)
            self.menu_casas.addAction(acao)
            self.acoes_casas[casas] = acao
        comandos = self.vista_modelo.vista3d.comandos
        comandos.menu_das_preferencias(self.menu_exibir)
        comandos.ler(self.configuracoes)
        comandos.mudou_preferencia.connect(lambda: comandos.gravar(self.configuracoes))
        cores = self.vista_modelo.cores_campo
        cores.menu_da_janela(self.menu_exibir)
        cores.ler(self.configuracoes)
        cores.mudou_preferencia.connect(lambda: cores.gravar(self.configuracoes))
        self.menu_ferramentas = barra.addMenu("")
        self.acao_erosao = self._acao(self.abrir_erosao)
        self.acao_choke = self._acao(self.abrir_choke)
        self.acao_rota = self._acao(self.abrir_rota)
        self.acao_riser = self._acao(self.abrir_riser)
        self.menu_ferramentas.addAction(self.acao_erosao)
        self.menu_ferramentas.addAction(self.acao_choke)
        self.menu_ferramentas.addAction(self.acao_rota)
        self.menu_ferramentas.addAction(self.acao_riser)
        self._criar_acoes_tipos()
        self.menu_ferramentas.addSeparator()   # acima, uma análise nova; abaixo, o que serve às de CFD
        self._criar_acao_ambiente()
        self._criar_acao_equacoes()
        self.menu_ajuda = barra.addMenu("")
        self.acao_manual_usuario = self._acao(lambda: self.abrir_manual(ajuda.USUARIO))
        self.acao_manual_tecnico = self._acao(lambda: self.abrir_manual(ajuda.TECNICO))
        self.acao_sobre = self._acao(self.sobre)
        self.menu_ajuda.addAction(self.acao_manual_usuario)
        self.menu_ajuda.addAction(self.acao_manual_tecnico)
        self.menu_ajuda.addSeparator()
        self.menu_ajuda.addAction(self.acao_sobre)
        self._criar_barra()
        self._desenhar_icones()

    # ---- a língua -------------------------------------------------------------------------------
    def _traduzir(self) -> None:
        """Todos os textos da janela principal na língua atual."""
        t = self.t
        textos = (
            (self.menu_arquivo, "ui.menu.arquivo"), (self.menu_editar, "ui.menu.editar"),
            (self.menu_exibir, "ui.menu.exibir"), (self.menu_ferramentas, "ui.menu.ferramentas"),
            (self.menu_ajuda, "ui.menu.ajuda"), (self.menu_idioma, "ui.menu.idioma"),
            (self.menu_casas, "ui.menu.casas"),
        )
        for menu, chave in textos:
            menu.setTitle(t(chave))
        self.acoes_casas[None].setText(t("ui.menu.casas.todas"))
        for acao, chave in ((self.acao_novo, "ui.acao.novo"), (self.acao_abrir, "ui.acao.abrir"),
                            (self.acao_salvar, "ui.acao.salvar"), (self.acao_salvar_como, "ui.acao.salvar_como"),
                            (self.acao_sair, "ui.acao.sair"), (self.acao_erosao, "ui.acao.erosao"),
                            (self.acao_choke, "ui.acao.choke"), (self.acao_rota, "ui.acao.rota"),
                            (self.acao_riser, "ui.acao.riser"),
                            (self.acao_exemplo, "ui.acao.exemplo"), (self.acao_sobre, "ui.acao.sobre"),
                            (self.acao_manual_usuario, "ui.acao.manual_usuario"),
                            (self.acao_manual_tecnico, "ui.acao.manual_tecnico"),
                            (self.acao_editar, "ui.acao.editar"), (self.acao_recalcular, "ui.acao.recalcular"),
                            (self.acao_duplicar, "ui.acao.duplicar"), (self.acao_renomear, "ui.acao.renomear"),
                            (self.acao_apagar, "ui.acao.apagar")):
            acao.setText(t(chave))
        self._traduzir_acoes_tipos()
        self._traduzir_malha_cfd()
        self.dock_projeto.setWindowTitle(t("ui.dock.projeto"))
        self.dock_propriedades.setWindowTitle(t("ui.dock.propriedades"))
        self.dock_mensagens.setWindowTitle(t("ui.dock.mensagens"))
        self.arvore.setHeaderLabels([t("ui.arvore.col.nome"), t("ui.arvore.col.estado")])
        self.abas_centrais.setTabText(0, t("ui.aba.modelo"))
        self.abas_centrais.setTabText(1, t("ui.aba.resultados"))
        self.abas_centrais.setTabText(2, t("ui.aba.graficos"))
        self.vista_modelo.traduzir(t)
        self.graficos.traduzir(t)
        self.resultados.rotulo_variavel.setText(t("ui.resultados.variavel"))
        self.resultados.definir_tradutor(t)
        self.mensagens.traduzir(t)
        self._atualizar_arvore()
        self._atualizar_estado()
        self.statusBar().showMessage(t("ui.status.pronto"))

    def definir_idioma(self, lingua: str) -> None:
        if lingua not in LINGUAS:
            return
        self.t = Tradutor(lingua, self.t.casas)
        self.configuracoes.setValue("idioma", lingua)
        self.acoes_idioma[lingua].setChecked(True)
        self._traduzir()
        self.mensagens.registrar(tx.chave("ui.log.idioma", nome=NOMES[lingua]))

    # ---- as casas decimais da tela (D-2026-12-19-4) ---------------------------------------------------
    def _casas_gravadas(self) -> int | None:
        """As casas gravadas nas configurações: um inteiro de 0 a 10, ou "todas" (todos os dígitos); sem nada
        gravado, ou com um valor que não é nenhum desses (o arquivo editado à mão), a escolha do dono (3)."""
        gravado = self.configuracoes.value("casas_decimais", None)
        if gravado == CASAS_TODAS:
            return None
        try:
            return numeros.validar(int(gravado)) if gravado is not None else numeros.CASAS_PADRAO
        except (TypeError, ValueError):
            return numeros.CASAS_PADRAO

    def definir_casas(self, casas: int | None) -> None:
        """As casas decimais de todos os números da tela (None = todos os dígitos); a tela inteira se escreve de
        novo, os valores guardados não mudam."""
        casas = numeros.validar(casas)
        self.t = Tradutor(self.t.lingua, casas)
        self.configuracoes.setValue("casas_decimais", CASAS_TODAS if casas is None else casas)
        self.acoes_casas[casas].setChecked(True)
        self._chave_vistas = None   # o desenho e os gráficos têm números nos textos: refazem-se
        self._traduzir()            # (e o _traduzir mostra a seleção de novo: o Properties e as abas)

    # ---- geometria ------------------------------------------------------------------------------
    def _restaurar_geometria(self) -> None:
        geometria = self.configuracoes.value("geometria")
        estado = self.configuracoes.value("estado")
        if isinstance(geometria, QByteArray) and self.restoreGeometry(geometria):
            if isinstance(estado, QByteArray):
                self.restoreState(estado)
            return
        util = (self.screen() or QGuiApplication.primaryScreen()).availableGeometry()
        tamanho = QSize(int(util.width() * FRACAO_INICIAL), int(util.height() * FRACAO_INICIAL))
        tamanho = tamanho.expandedTo(MINIMO_PRINCIPAL).boundedTo(util.size())
        self.resize(tamanho)
        self.move(util.center().x() - tamanho.width() // 2, util.center().y() - tamanho.height() // 2)
        lateral = int(tamanho.width() * FRACAO_LATERAL)
        self.resizeDocks([self.dock_projeto, self.dock_propriedades],
                         [lateral + LARGURA_DO_ICONE, lateral], Qt.Orientation.Horizontal)
        self.resizeDocks([self.dock_mensagens], [int(tamanho.height() * FRACAO_MENSAGENS)], Qt.Orientation.Vertical)

    def closeEvent(self, evento: QCloseEvent) -> None:  # noqa: N802 (nome do Qt)
        # um trabalho do CFD no meio: o usuário o parou ou desistiu de sair; depois, as alterações não salvas (o trabalho que parou
        # pode ter deixado uma): salvou, descartou ou desistiu
        if not self._pode_fechar_cfd() or not self.pode_descartar():
            evento.ignore()
            return
        self._largar_leituras()
        self.configuracoes.setValue("geometria", self.saveGeometry())
        self.configuracoes.setValue("estado", self.saveState())
        super().closeEvent(evento)

    # ---- o projeto ------------------------------------------------------------------------------
    def _nome_projeto(self) -> str:
        return self.caminho.name if self.caminho else self.projeto.nome

    def _atualizar_estado(self) -> None:
        self.estado_projeto.setText(self.t("ui.status.projeto", nome=self._nome_projeto()))
        self.estado_unidades.setText(self.t("ui.status.unidades", unidades=self.projeto.unidades))
        self._atualizar_titulo()

    # ---- as alterações não salvas -----------------------------------------------------------------
    def alterado(self) -> bool:
        """O projeto difere do que foi gravado (ou aberto, ou criado) por último. Compara-se o TEXTO que seria
        gravado: desfazer uma mudança à mão volta a «não alterado», e nenhuma mudança escapa por falta de aviso.
        Um projeto que nem se consegue escrever (ValueError, TypeError) conta como alterado."""
        try:
            return texto_projeto(self.projeto) != self._salvo
        except (TypeError, ValueError):
            return True

    def _atualizar_titulo(self) -> None:
        """«nome do projeto[*] — Erosion Rate»; o Qt troca o [*] por * quando há alteração não salva."""
        self.setWindowTitle(f"{self._nome_projeto()}[*] — {TITULO}")
        self.setWindowModified(self.alterado())

    def _marcar_salvo(self) -> None:
        self._salvo = texto_projeto(self.projeto)
        self._atualizar_titulo()

    def _perguntar_descartar(self) -> QMessageBox.StandardButton:
        """A pergunta das alterações não salvas (isolada para as réguas a responderem sem abrir o diálogo)."""
        return QMessageBox.question(
            self, self.t("ui.dlg.alteracoes_titulo"), self.t("ui.dlg.alteracoes_texto", nome=self._nome_projeto()),
            QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Save)

    def pode_descartar(self) -> bool:
        """Antes de trocar ou fechar o projeto: sem alteração, segue; com alteração, o usuário escolhe salvar
        (segue só se a gravação deu certo), descartar (segue) ou cancelar (não segue)."""
        if not self.alterado():
            return True
        resposta = self._perguntar_descartar()
        if resposta == QMessageBox.StandardButton.Save:
            return self.salvar_projeto()
        return resposta == QMessageBox.StandardButton.Discard

    def _pasta_inicial(self) -> str:
        """A pasta do projeto atual; sem ele, a última pasta usada nos diálogos de arquivo."""
        if self.caminho is not None:
            return str(self.caminho.parent)
        pasta = self.configuracoes.value("pasta_projetos", "")
        return pasta if isinstance(pasta, str) and pasta and Path(pasta).is_dir() else ""

    def _escolher_destino(self) -> Path | None:
        """O diálogo do Save As (isolado para as réguas). Um QFileDialog próprio, e não o estático, por causa do
        sufixo padrão: digitado «caso», grava «caso.json» — e a pergunta de sobrescrever é sobre ESSE nome."""
        dialogo = QFileDialog(self, self.t("ui.dlg.salvar"), self._pasta_inicial(), self.t("ui.dlg.filtro"))
        dialogo.setAcceptMode(QFileDialog.AcceptMode.AcceptSave)
        dialogo.setFileMode(QFileDialog.FileMode.AnyFile)
        dialogo.setDefaultSuffix(EXTENSAO.lstrip("."))
        dialogo.selectFile(self.caminho.name if self.caminho else self.projeto.nome + EXTENSAO)
        if not dialogo.exec():
            return None
        escolhidos = dialogo.selectedFiles()
        return Path(escolhidos[0]) if escolhidos else None

    def _escolher_origem(self) -> Path | None:
        """O diálogo do Open (isolado para as réguas)."""
        caminho, _ = QFileDialog.getOpenFileName(self, self.t("ui.dlg.abrir"), self._pasta_inicial(),
                                                 self.t("ui.dlg.filtro"))
        return Path(caminho) if caminho else None

    def _erro_arquivo(self, erro: Exception) -> tx.Chave | str:
        """O erro de abrir ou gravar: o do projeto como texto guardado; o do sistema operacional como veio."""
        if isinstance(erro, ErroProjeto):
            return tx.chave(erro.chave, **erro.params)
        return str(erro)

    def _trocar_projeto(self, projeto: Projeto, caminho: Path | None) -> None:
        """O projeto novo entra; os cálculos da sessão do anterior saem (abrir nunca recalcula)."""
        self.projeto, self.caminho = projeto, caminho
        self._salvo = texto_projeto(self.projeto)
        self.calculos = {}
        self.falhas_malha.clear()
        self._chave_vistas = None
        self.id_selecionado = self.projeto.analises[0].id if self.projeto.analises else None
        self._atualizar_arvore()
        self._atualizar_estado()

    def novo_projeto(self) -> None:
        if not self.pode_descartar():
            return
        self._trocar_projeto(Projeto(), None)
        self.mensagens.registrar(tx.chave("ui.log.novo"))

    def abrir_projeto(self) -> None:
        if not self.pode_descartar():
            return
        caminho = self._escolher_origem()
        if caminho is not None:
            self.abrir_arquivo(caminho)

    def abrir_arquivo(self, caminho: Path) -> None:
        try:
            projeto = carregar(caminho)
        except (OSError, ValueError) as erro:  # o erro vai ao usuário, nunca some; o projeto atual fica
            guardado = tx.chave("ui.dlg.erro_abrir", nome=caminho.name, erro=self._erro_arquivo(erro))
            self.mensagens.erro(guardado)
            QMessageBox.critical(self, self.t("ui.dlg.abrir"), guardado.em(self.t))
            return
        self.configuracoes.setValue("pasta_projetos", str(caminho.parent))
        self._trocar_projeto(projeto, caminho)
        self.mensagens.registrar(tx.chave("ui.log.aberto", caminho=caminho))
        if projeto.migrado_de is not None:
            self.mensagens.registrar(tx.chave("ui.log.migrado", antigo=projeto.migrado_de, novo=FORMATO))
        self._avisar_ilegiveis()

    def _avisar_ilegiveis(self) -> None:
        """Uma análise que esta versão não lê (o tipo desconhecido, as entradas recusadas): o painel Messages diz,
        e a análise fica intacta no arquivo (nada a apaga até o usuário a substituir ou apagar)."""
        for analise in self.projeto.analises:
            nome = self.nome_guardado(analise)
            if analise.tipo not in an.TIPOS:
                self.mensagens.registrar(tx.chave("ui.log.tipo_desconhecido", nome=nome, tipo=analise.tipo), AVISO,
                                         nome, analise.id)
                continue
            erro = an.erro_das_entradas(analise)
            if erro is not None:
                self.mensagens.registrar(tx.chave("ui.log.entradas_ilegiveis", nome=nome,
                                                  erro=tx.chave(erro.chave, **erro.params)), AVISO, nome, analise.id)

    def salvar_projeto(self) -> bool:
        """Grava no arquivo atual (sem ele, pergunta onde). Devolve se gravou."""
        if self.caminho is None:
            return self.salvar_projeto_como()
        return self._gravar(self.caminho)

    def salvar_projeto_como(self) -> bool:
        """Pergunta onde e grava. Devolve se gravou; o arquivo atual só muda se a gravação deu certo."""
        caminho = self._escolher_destino()
        if caminho is None:
            return False
        voltar = self._levar_pastas(caminho)
        if not self._gravar(caminho):
            voltar()
            return False
        self.caminho = caminho
        self._atualizar_estado()
        self._atualizar_arvore()
        return True

    def _gravar(self, caminho: Path) -> bool:
        try:
            salvar(self.projeto, caminho)
        except (OSError, TypeError, ValueError) as erro:  # o erro vai ao usuário; o arquivo anterior fica intacto
            guardado = tx.chave("ui.dlg.erro_salvar", nome=caminho.name, erro=self._erro_arquivo(erro))
            self.mensagens.erro(guardado)
            QMessageBox.critical(self, self.t("ui.dlg.salvar"), guardado.em(self.t))
            return False
        self.configuracoes.setValue("pasta_projetos", str(caminho.parent))
        self._marcar_salvo()
        self.mensagens.registrar(tx.chave("ui.log.salvo", caminho=caminho))
        return True

    # ---- as análises: nomes, estado, seleção ----------------------------------------------------------
    def analise(self, ident: str | None) -> Analise | None:
        if ident is None:
            return None
        return self.projeto.por_id().get(ident)

    def selecionada(self) -> Analise | None:
        return self.analise(self.id_selecionado)

    def estado(self, analise: Analise) -> str:
        return an.estado(analise, self.calculos, self.projeto.por_id())

    def nome_analise(self, analise: Analise) -> str:
        """O nome dado pelo usuário; sem ele, o automático: o tipo e a ordem entre as do mesmo tipo (e, na
        erosão, o componente), na língua da tela."""
        return self.nome_guardado(analise).em(self.t)

    def nome_guardado(self, analise: Analise) -> tx.NomeAnalise:
        """O nome da análise como está AGORA, guardado para o painel Messages: a linha escrita hoje mantém este
        nome (a mesma ordem, o mesmo componente) e o escreve na língua da tela de cada momento."""
        n = [a.tipo for a in self.projeto.analises[:self.projeto.analises.index(analise) + 1]].count(analise.tipo) \
            if analise in self.projeto.analises else 1
        lidas = an.erro_das_entradas(analise) is None
        componente = Caso.de_dict(analise.entradas).componente \
            if analise.tipo == an.TIPO_EROSAO and lidas else None
        detalhe = "ui.rota.linha." + analise.entradas["linha"] if analise.tipo == an.TIPO_ROTA and lidas else None
        chave_tipo = CHAVES_TIPO[analise.tipo] if analise.tipo in an.TIPOS else None
        return tx.NomeAnalise(analise.nome, analise.tipo, n, chave_tipo, componente, detalhe)

    def _motivo(self, analise: Analise, estado: str, t: Tradutor | None = None) -> str | None:
        """Por que a análise não está calculada (None se não há o que dizer), escrito por `t` (o da tela, sem ele)."""
        t = self.t if t is None else t
        if estado == an.TIPO_DESCONHECIDO:
            return t("ui.analise.motivo.tipo", tipo=analise.tipo)
        if estado == an.ERRO_ENTRADA:
            erro = an.erro_das_entradas(analise)
            return texto_motivo(erro, t) if erro is not None else None
        if estado == an.ERRO_CALCULO:
            erro = self.calculos[analise.id].erro
            return texto_motivo(erro, t) if erro is not None else None
        if estado == an.DESATUALIZADA:
            return t("ui.analise.motivo.desatualizada")
        return None

    def calculo_valido(self, analise: Analise | None) -> Calculo | None:
        """O cálculo da sessão que vale para as entradas atuais (o estado «calculada»), ou None."""
        if analise is None or self.estado(analise) != an.CALCULADA:
            return None
        return self.calculos[analise.id]

    @property
    def ultimo_resultado(self) -> Resultado | None:
        """O resultado de erosão que as abas mostram: o da análise selecionada, se ela está calculada."""
        analise = self.selecionada()
        calculo = self.calculo_valido(analise)
        if analise is None or calculo is None or analise.tipo != an.TIPO_EROSAO:
            return None
        return calculo.resultado

    def selecionar(self, ident: str | None) -> None:
        """Seleciona a análise na árvore (None ou um identificador que não existe = o projeto)."""
        item = self.itens.get(ident) if ident is not None else None
        self.arvore.setCurrentItem(item if item is not None else self.item_raiz)

    def _ao_mudar_item(self, atual: QTreeWidgetItem | None, _anterior: QTreeWidgetItem | None) -> None:
        ident = atual.data(COLUNA_NOME, PAPEL_ID) if atual is not None else None
        self.id_selecionado = ident if isinstance(ident, str) and ident else None
        self._mostrar_selecao()

    def _atualizar_arvore(self) -> None:
        """Refaz a árvore a partir do projeto: a raiz com o nome do projeto e uma linha por análise, cada uma debaixo
        da primeira análise de que depende (a cadeia). Mantém a seleção."""
        self._atualizar_titulo()  # toda mudança do projeto passa por aqui: o * do título acompanha
        t = self.t
        self.arvore.blockSignals(True)
        self.item_raiz.takeChildren()
        self.item_raiz.setText(COLUNA_NOME, self._nome_projeto())
        self.itens = {}
        pendentes = list(self.projeto.analises)
        while pendentes:
            colocadas = 0
            for analise in list(pendentes):
                pai_id = analise.depende_de[0] if analise.depende_de else None
                if pai_id is not None and pai_id not in self.itens and any(a.id == pai_id for a in pendentes):
                    continue  # o pai ainda não entrou: na próxima volta
                pai = self.itens.get(pai_id, self.item_raiz) if pai_id is not None else self.item_raiz
                estado = self.estado(analise)
                item = QTreeWidgetItem(pai, [self.nome_analise(analise), t(CHAVES_ESTADO[estado])])
                item.setData(COLUNA_NOME, PAPEL_ID, analise.id)
                item.setIcon(COLUNA_NOME, self.icone_do_tipo(analise.tipo))
                motivo = self._motivo(analise, estado)
                item.setToolTip(COLUNA_ESTADO, motivo or "")
                self.itens[analise.id] = item
                pendentes.remove(analise)
                colocadas += 1
            if not colocadas:  # a cadeia do projeto é conferida ao abrir (sem ciclo); aqui, só por defesa
                raise RuntimeError("a cadeia das análises tem um ciclo")
        self.arvore.expandAll()
        if self.id_selecionado not in self.itens:
            self.id_selecionado = None
        self.arvore.setCurrentItem(self.itens.get(self.id_selecionado, self.item_raiz)
                                   if self.id_selecionado is not None else self.item_raiz)
        self.arvore.blockSignals(False)
        self._mostrar_selecao()

    def _mostrar_selecao(self) -> None:
        analise = self.selecionada()
        self._esquecer_disco()
        self._atualizar_acoes(analise)
        self._mostrar_propriedades(analise)
        self._mostrar_vistas(analise)

    def _atualizar_acoes(self, analise: Analise | None) -> None:
        conhecida = analise is not None and analise.tipo in an.TIPOS
        self.acao_editar.setEnabled(conhecida)
        self.acao_recalcular.setEnabled(conhecida and self.estado(analise) != an.ERRO_ENTRADA)
        for acao in (self.acao_duplicar, self.acao_renomear, self.acao_apagar):
            acao.setEnabled(analise is not None)
        self.acao_equacoes.setEnabled(self._pode_ter_equacoes(analise) is not None)

    # ---- o painel Properties ------------------------------------------------------------------------
    def _mostrar_propriedades(self, analise: Analise | None) -> None:
        t = self.t
        if analise is None:
            sem_arquivo = t("ui.prop.sem_arquivo")
            self.propriedades.mostrar([(t("ui.prop.grupo.projeto"), [
                (t("ui.prop.nome"), self.projeto.nome),
                (t("ui.prop.arquivo"), str(self.caminho) if self.caminho else sem_arquivo),
                (t("ui.prop.unidades"), self.projeto.unidades),
                (t("ui.prop.n_analises"), str(len(self.projeto.analises))),
            ])])
            self.propriedades.vazio.setText(t("ui.selecione_objeto"))
            self.propriedades.vazio.setVisible(True)
            return
        estado = self.estado(analise)
        conhecida = analise.tipo in an.TIPOS
        # as mesmas linhas duas vezes: com as casas da tela (o que se lê) e com todos os dígitos (a dica e o Copy,
        # D-2026-12-19-4); as duas listas têm as mesmas linhas, na mesma ordem
        self.propriedades.mostrar(self._grupos_propriedades(analise, estado, t),
                                  (t("ui.acao.editar"), t("ui.acao.recalcular")),
                                  editar_ativo=conhecida,
                                  recalcular_ativo=conhecida and estado != an.ERRO_ENTRADA,
                                  exatos=self._grupos_propriedades(analise, estado, t.exato()), t=t)

    def _grupos_propriedades(self, analise: Analise, estado: str, t: Tradutor) -> list:
        """As molduras do Properties de uma análise, com os números escritos por `t`."""
        tipo = t(CHAVES_TIPO[analise.tipo]) if analise.tipo in CHAVES_TIPO else analise.tipo
        linhas = [(t("ui.prop.tipo"), tipo), (t("ui.prop.nome"), self.nome_guardado(analise).em(t)),
                  (t("ui.prop.estado"), t(CHAVES_ESTADO[estado]))]
        motivo = self._motivo(analise, estado, t)
        if motivo:
            linhas.append((t("ui.prop.motivo"), motivo))
        calculo = self.calculo_valido(analise)
        avisos = avisos_unicos(calculo.avisos, t) if calculo is not None else []
        por_id = self.projeto.por_id()
        nenhuma = t("ui.prop.nenhuma")
        acima = [self.nome_guardado(por_id[d]).em(t) for d in analise.depende_de if d in por_id]
        abaixo = [self.nome_guardado(por_id[d]).em(t) for d in an.dependentes(self.projeto.analises, analise.id)]
        return [
            (t("ui.prop.grupo.analise"), linhas),
            (t("ui.prop.grupo.entradas"), self._linhas_entradas(analise, t)),
            (t("ui.prop.grupo.resultados"), self._linhas_resultado(analise, calculo, t)),
            (t("ui.prop.grupo.avisos"), [(f"{i}.", texto) for i, texto in enumerate(avisos, start=1)]),
            (t("ui.prop.grupo.cadeia"), [(t("ui.prop.depende_de"), ", ".join(acima) or nenhuma),
                                          (t("ui.prop.usada_por"), ", ".join(abaixo) or nenhuma)]),
        ]

    def _linhas_entradas(self, analise: Analise, t: Tradutor) -> list[tuple[str, str]]:
        """As entradas guardadas, na ordem e com os rótulos da janela da análise; os números escritos por `t`."""
        if analise.tipo not in an.TIPOS or an.erro_das_entradas(analise) is not None:
            return []
        if analise.tipo == an.TIPO_CHOKE:
            entradas = analise.entradas
            u = t("unidade." + entradas["unidade"])
            linhas = [(t(rotulo), f"{t.numero(float(entradas[chave]))} {unidade if unidade is not None else u}")
                      for chave, rotulo, unidade in LINHAS_CHOKE]
            linhas.insert(4, (t("ui.chk.unidade"), u))
            return linhas
        if analise.tipo == an.TIPO_ROTA:
            return self._linhas_entradas_rota(analise, t)
        if analise.tipo == an.TIPO_RISER:
            return self._linhas_entradas_riser(analise, t)
        if analise.tipo in DEFINICOES:
            return self._entradas_do_tipo(analise, t)
        caso = Caso.de_dict(analise.entradas)
        comp = caso.componente
        linhas = [(t("ui.campo.componente"), t("componente." + comp))]
        linhas.append((t("ui.campo.material"), t("material." + caso.material)))
        if comp in ce.USA_MATERIAL:
            linhas += self._linhas_material(analise, caso, t)
        linhas.append((t("ui.campo.agente"), t("agente." + caso.agente)))
        nomes: list[str] = []
        if comp in ce.USA_GF:
            linhas.append((t("ui.campo.arranjo"), t("arranjo." + caso.arranjo)))
            if caso.arranjo in ce.GF_COM_VALOR:
                nomes.append("gf_valor")
        nomes += [n for n in ce.GEOMETRIA[comp] if n != "f_conservador"]
        if "f_conservador" in ce.GEOMETRIA[comp]:
            linhas_f = [(t("ui.campo.f_conservador"), t("ui.prop.sim" if caso.f_conservador else "ui.prop.nao"))]
        else:
            linhas_f = []
        linhas += self._linhas_numericas(caso, nomes, t) + linhas_f
        linhas.append((t("ui.campo.modo_fluido"), t("modo." + caso.modo_fluido)))
        fluido = ce.BLACK_OIL if caso.modo_fluido == "black_oil" else ce.POR_MODO[caso.modo_fluido]
        linhas += self._linhas_numericas(caso, list(fluido), t)
        linhas += self._linhas_numericas(caso, ["d_p_um", "rho_p"], t)
        linhas.append((t("ui.campo.unidade_areia"), t("unidade." + caso.unidade_areia)))
        linhas += self._linhas_numericas(caso, ["carga_areia", "massa_total_ton"], t)
        return linhas

    def _linhas_material(self, analise: Analise, caso: Caso, t: Tradutor) -> list[tuple[str, str]]:
        """Os números do material do usuário (nenhuma linha com um da biblioteca). Com o K e o n de uma análise de
        ensaio, o nome dela e, com a conta feita, os dois números que entraram nela."""
        if caso.material != materiais.USUARIO:
            return []
        linhas, nomes = [], list(ce.MATERIAL_USUARIO)
        if caso.usa_ensaio:
            ensaio = self.analise(analise.depende_de[0]) if len(analise.depende_de) == 1 else None
            linhas.append((t("ui.campo.mat_ensaio"),
                           self.nome_guardado(ensaio).em(t) if ensaio is not None else t("ui.prop.nenhuma")))
            calculo = self.calculo_valido(analise)
            if calculo is None:
                nomes = ["mat_rho_t"]
            else:
                caso = calculo.objeto
        linhas += self._linhas_numericas(caso, nomes, t)
        linhas.append((t("ui.campo.mat_ductilidade"), t("ui.ero.ductilidade." + caso.mat_ductilidade)))
        return linhas

    def _linhas_entradas_rota(self, analise: Analise, t: Tradutor) -> list[tuple[str, str]]:
        """A linha, a base e cada nó: as coordenadas [m], o componente e, na curva, o R [D]."""
        rota = rota_geo.validar(analise.entradas)
        base = self.analise(analise.depende_de[0]) if len(analise.depende_de) == 1 else None
        linhas = [(t("ui.rota.linha"), t("ui.rota.linha." + rota.linha)),
                  (t("ui.rota.base"), self.nome_guardado(base).em(t) if base is not None else t("ui.prop.nenhuma")),
                  (t("ui.rota.prop.n_nos"), str(len(rota.nos)))]
        for numero, no in enumerate(rota.nos, start=1):
            texto = f"({t.numero(no.x)}, {t.numero(no.y)}, {t.numero(no.z)}) m"
            if no.componente:
                texto += f" · {t('componente.' + no.componente)}"
            if no.r is not None:
                texto += f" · R = {t.numero(no.r)} D"
            linhas.append((t("ui.rota.prop.no", n=numero), texto))
        return linhas

    def _caso_base(self, analise: Analise) -> Caso | None:
        """O caso da análise de erosão base (as entradas guardadas dela, lidas), ou None se ela falta ou não é lida."""
        base = self.analise(analise.depende_de[0]) if len(analise.depende_de) == 1 else None
        if base is None or base.tipo != an.TIPO_EROSAO or an.erro_das_entradas(base) is not None:
            return None
        return Caso.de_dict(base.entradas)

    def _linhas_entradas_riser(self, analise: Analise, t: Tradutor) -> list[tuple[str, str]]:
        """A base, a fonte do perfil (os pontos: quantos; a catenária: h, θ e o espaçamento), o raio da conta e as
        camadas, os números escritos por `t`."""
        e = riser_geo.validar(analise.entradas)
        base = self.analise(analise.depende_de[0]) if len(analise.depende_de) == 1 else None
        linhas = [(t("ui.riser.base"), self.nome_guardado(base).em(t) if base is not None else t("ui.prop.nenhuma")),
                  (t("ui.riser.fonte"), t("ui.riser.fonte." + e.fonte))]
        if e.fonte == "pontos":
            linhas.append((t("ui.riser.prop.n_pontos"), str(len(e.pontos))))
        else:
            for chave, rotulo, unid in (("h", "ui.riser.h", "m"), ("theta", "ui.riser.theta", "°"),
                                        ("passo", "ui.riser.passo", "m")):
                linhas.append((t(rotulo), f"{t.numero(getattr(e, chave))} {unid}"))
        linhas.append((t("des.leg.riser.r_conta"), t("ui.riser.r_local" if e.r_do_perfil else "ui.riser.r_mbr")))
        linhas.append((t("ui.riser.familia"), t("ui.riser.familia.nenhuma") if e.familia is None
                       else t("ui.riser.familia." + e.familia.lower())))
        for numero, camada in enumerate(e.camadas, start=1):
            texto = f"{t('camada.' + camada.tipo)} · {t.numero(camada.espessura_mm)} mm"
            if camada.dados is not None:
                texto += f" · {texto_camadas.informados(camada.dados, t)}"
            linhas.append((t("ui.riser.prop.camada", n=numero), texto))
        return linhas

    def _linhas_numericas(self, caso: Caso, nomes: list[str], t: Tradutor) -> list[tuple[str, str]]:
        linhas = []
        for nome in nomes:
            spec = ce.CAMPOS[nome]
            rotulo = t(ce.ROTULO_D.get(caso.componente, spec.rotulo) if nome == "d" else spec.rotulo)
            valor = getattr(caso, nome)
            if valor is None:
                linhas.append((rotulo, t("ui.prop.nao_informado")))
                continue
            unidade = t("unidade." + caso.unidade_areia) if nome == "carga_areia" else spec.unidade
            numero = t.numero(valor)
            linhas.append((rotulo, f"{numero} {unidade}" if unidade not in ("", "-") else numero))
        return linhas

    def _linhas_resultado(self, analise: Analise, calculo: Calculo | None, t: Tradutor) -> list[tuple[str, str]]:
        if calculo is None:
            return []
        if analise.tipo in DEFINICOES:
            return self._resultado_do_tipo(analise, calculo.resultado, t)
        if analise.tipo == an.TIPO_CHOKE:
            return [(nome, t.numero(valor)) if isinstance(valor, float) else (nome, valor)
                    for nome, valor in self._linhas_choke(calculo.resultado, com_fora=True, t=t)]
        if analise.tipo == an.TIPO_ROTA:
            # rótulos CURTOS (o nó, o trecho): o painel alinha os rótulos numa coluna só, e um rótulo longo empurra
            # os valores para fora do dock estreito (visto na captura da fase 3)
            linhas = [(t("ui.rota.prop.resumo"), texto) for texto in linhas_situacao(calculo, t)[:1]]
            u = unidade("mm/ano", t)
            for calculado in calculo.resultado.itens:
                item, taxa = calculado.item, calculado.resultado.e_ly_mm_ano
                if taxa is None:
                    continue
                if item.tipo == rota_geo.TRECHO:
                    linhas.append((t("ui.rota.prop.trecho", de=item.inicio, ate=item.fim),
                                   f"E_L,y = {t.numero(taxa)} {u}"))
                else:
                    linhas.append((t("ui.rota.prop.no", n=item.inicio),
                                   f"{t('componente.' + item.componente)}: E_L,y = {t.numero(taxa)} {u}"))
            return linhas
        if analise.tipo == an.TIPO_RISER:
            res = calculo.resultado
            linhas = [(t("ui.rota.prop.resumo"), texto) for texto in linhas_situacao_riser(calculo, t)[:1]]
            menor = res.perfil.menor_raio
            if menor is not None:
                linhas.append((t("des.leg.riser.r_min"), f"{t.numero(menor.r)} m · s = {t.numero(menor.s)} m"))
            linhas += [(nome, t.numero(valor)) for nome, valor in linhas_saidas(res.resultado, t)]
            linhas += [(t("ui.riser.prop.camada", n=numero), texto)
                       for numero, texto in texto_camadas.contas_por_camada(res.caso_base.d, res.entradas.camadas, t)]
            return linhas
        return [(nome, t.numero(valor)) for nome, valor in linhas_saidas(calculo.resultado, t)]

    def _linhas_choke(self, res: Abertura, com_fora: bool = False,
                      t: Tradutor | None = None) -> list[tuple[str, float | str]]:
        t = self.t if t is None else t
        linhas: list[tuple[str, float | str]] = [(t("ui.chk.res.v_c"), res.v_c),
                                                 (t("ui.chk.res.carga_g_s"), res.carga_g_s)]
        if res.abertura is not None:
            linhas.append((t("ui.chk.res.abertura"), res.abertura))
        elif com_fora:
            linhas.append((t("ui.chk.res.abertura"), t("ui.chk.fora")))
        return linhas

    # ---- as abas Model, Results e Charts -------------------------------------------------------------
    def _mostrar_vistas(self, analise: Analise | None) -> None:
        """O desenho e os gráficos de cada tipo de análise (a erosão, a rota, o riser e a abertura de choke; um tipo sem
        eles diz qual é) e a tabela de resultados da análise selecionada. O desenho e os
        gráficos refazem-se só quando a análise, as entradas ou o cálculo mudam (o gráfico custa uma varredura)."""
        calculo = self.calculo_valido(analise)
        caso: Caso | ErroEntrada | None = None
        if analise is not None and analise.tipo == an.TIPO_EROSAO:   # as entradas que não valem: o erro no lugar
            erro = an.erro_das_entradas(analise)
            caso = an.caso_para_ver(analise, self.calculos, self.projeto.por_id()) if erro is None else erro
        chave = (analise.id if analise else None, json.dumps(analise.entradas, sort_keys=True, default=repr)
                 if analise else None, calculo.versao if calculo else None,
                 repr(caso) if isinstance(caso, Caso) and caso.usa_ensaio else None)   # o K e o n do ensaio de cima
        rota = analise is not None and analise.tipo == an.TIPO_ROTA
        riser = analise is not None and analise.tipo == an.TIPO_RISER
        definida = analise is not None and analise.tipo in DEFINICOES
        if riser or rota or definida:  # a base entra na chave: o D e o MBR (o D2 da rota) dela estão no desenho
            base = self._caso_base(analise)
            chave += (json.dumps(base.para_dict(), sort_keys=True, default=repr) if base is not None else None,)
        if definida:   # e a língua: os textos das duas abas levam o nome do tipo e o da base; e o estado: sem conta, o erro
            chave += (self.t.lingua, tuple(self.nome_analise(self.analise(d)) for d in analise.depende_de),
                      self.estado(analise), repr(self.calculos[analise.id].erro) if analise.id in self.calculos else None)
        if analise is not None and analise.tipo == an.TIPO_CFD:
            chave += (self.chave_do_escoamento(analise, calculo.resultado if calculo is not None else None), self.chave_das_equacoes(analise))
        if chave != self._chave_vistas:
            self._chave_vistas = chave
            # os parâmetros da aba Charts que o usuário muda vão a ESTA análise (GRAF-PARAMETROS-PROJETO)
            self.graficos.ao_mudar_parametros = (None if analise is None else
                                                 lambda p, ident=analise.id: self._mudar_graficos(ident, p))
            parametros = dict(analise.graficos) if analise is not None else {}
            if riser:
                erro = an.erro_das_entradas(analise)
                self.vista_modelo.mostrar_riser(erro if erro is not None else riser_geo.validar(analise.entradas),
                                                calculo.resultado if calculo is not None else None, base,
                                                analise.desenho,
                                                lambda arranjo, ident=analise.id: self._mudar_arranjo(ident, arranjo))
                self.graficos.definir_riser(calculo.resultado if calculo is not None else None, parametros)
            elif rota:
                erro = an.erro_das_entradas(analise)
                self.vista_modelo.mostrar_rota(erro if erro is not None else rota_geo.validar(analise.entradas),
                                               calculo.resultado if calculo is not None else None,
                                               analise.desenho,
                                               lambda arranjo, ident=analise.id: self._mudar_arranjo(ident, arranjo),
                                               base)
                self.graficos.definir_rota(calculo.resultado if calculo is not None else None)
            elif analise is not None and analise.tipo == an.TIPO_CHOKE:
                # o corte esquemático e os gráficos da Figura 4-8 (antes, o choke caía no caso vazio da erosão e as
                # duas abas diziam «nenhuma análise de erosão selecionada»: BUGS.md §24)
                erro = an.erro_das_entradas(analise)
                resultado = calculo.resultado if calculo is not None else None
                self.vista_modelo.mostrar_choke(erro if erro is not None else analise.entradas, resultado)
                self.graficos.definir_choke(None if erro is not None else analise.entradas, resultado)
            elif definida:
                self._vistas_do_tipo(analise, calculo)
            elif analise is not None and analise.tipo != an.TIPO_EROSAO:
                # um tipo sem desenho nem gráfico (o que esta versão não lê): as abas dizem qual, com o nome dele
                tipo = self.t(CHAVES_TIPO[analise.tipo]) if analise.tipo in CHAVES_TIPO else analise.tipo
                self.vista_modelo.mostrar_sem_desenho(tipo)
                self.graficos.definir_sem_grafico(tipo)
            else:
                self.vista_modelo.mostrar(caso)
                self.graficos.definir_caso(caso, calculo is not None, parametros)
        t = self.t
        if calculo is None:
            self.resultados.definir({}, (t("ui.resultados.posicao"), t("ui.resultados.valor")))
        elif rota:
            self.resultados.definir(
                {f"{t('res.' + s)} [{unidade(u, t)}]": linhas_rota(calculo.resultado, s, t) for s, u in SAIDAS
                 if linhas_rota(calculo.resultado, s, t)},
                (t("ui.rota.col.item"), t("ui.resultados.valor")))
        elif riser:
            self._mostrar_resultado_riser(calculo.resultado)
        elif analise.tipo == an.TIPO_CHOKE:
            self.resultados.definir({t("ui.analise.tipo.choke_abertura"): self._linhas_choke(calculo.resultado)},
                                    (t("ui.resultados.grandeza"), t("ui.resultados.valor")))
        elif definida:
            self._mostrar_resultado_do_tipo(analise, calculo.resultado)
        else:
            self._mostrar_resultado(calculo.resultado)

    def _mostrar_resultado(self, resultado: Resultado) -> None:
        t = self.t
        self.resultados.definir(
            {t("ui.resultados.saidas"): linhas_saidas(resultado, t),
             t("ui.resultados.intermediarios"): linhas_intermediarios(resultado, t)},
            (t("ui.resultados.grandeza"), t("ui.resultados.valor")))

    def _mostrar_resultado_riser(self, res: ResultadoRiser) -> None:
        """As saídas e os intermediários da conta que vale (a do ponto que governa, com o raio do perfil; a da base,
        com o MBR de projeto) e, com o raio do perfil, a perda anual de cada ponto calculado, na ordem do topo."""
        t = self.t
        gov = res.governante
        titulo_saidas = (t("ui.resultados.saidas") if gov is None
                         else t("ui.riser.res.saidas_ponto", ponto=gov.ponto.numero))
        secoes = {titulo_saidas: linhas_saidas(res.resultado, t),
                  t("ui.resultados.intermediarios"): linhas_intermediarios(res.resultado, t)}
        exato = t.exato()
        por_ponto = [((t("ui.riser.res.ponto", ponto=c.ponto.numero, s=c.ponto.s, r=c.ponto.r),
                       exato("ui.riser.res.ponto", ponto=c.ponto.numero, s=c.ponto.s, r=c.ponto.r)),
                      c.resultado.e_ly_mm_ano)
                     for c in res.pontos if c.resultado.e_ly_mm_ano is not None]
        if por_ponto:
            secoes[f"{t('res.e_ly_mm_ano')} [{unidade('mm/ano', t)}]"] = por_ponto
        self.resultados.definir(secoes, (t("ui.resultados.grandeza"), t("ui.resultados.valor")))

    # ---- os cálculos -----------------------------------------------------------------------------
    def _novo_calculo(self, analise: Analise, resultado) -> Calculo:
        """Guarda na sessão o cálculo que a janela da análise (a de choke) acabou de fazer com as entradas atuais."""
        self._versao += 1
        deps = {d: self.calculos[d].versao for d in analise.depende_de if d in self.calculos}
        calculo = Calculo(copy.deepcopy(analise.entradas), resultado, None, self._versao, deps)
        self.calculos[analise.id] = calculo
        return calculo

    def _registrar_calculo(self, analise: Analise, calculo: Calculo) -> None:
        """O que o cálculo diz vai ao painel Messages: o erro, ou os avisos (cada um uma vez) e a linha do registro."""
        nome = self.nome_guardado(analise)
        if calculo.erro is not None:
            self.mensagens.erro(erro_guardado(calculo.erro), nome, analise.id)
            return
        self.mensagens.mostrar_avisos([aviso_guardado(a) for a in calculo.avisos], nome, analise.id)
        self.mensagens.registrar(tx.chave("ui.log.calculado", nome=nome), origem=nome, id_origem=analise.id)

    def recalcular_analise(self) -> None:
        """Refaz a conta da análise selecionada com as entradas guardadas e, depois, a das que dependem dela. Antes,
        as de cima na cadeia que não estão calculadas (a base de uma rota): a conta de cima vale antes da de baixo."""
        analise = self.selecionada()
        if analise is None or analise.tipo not in an.TIPOS or self.estado(analise) == an.ERRO_ENTRADA:
            return
        self._calcular_cadeia(analise)
        self._atualizar_arvore()

    def _calcular_cadeia(self, analise: Analise) -> Calculo:
        """As de cima não calculadas, a análise e as de baixo, nesta ordem; devolve o cálculo da análise."""
        por_id = self.projeto.por_id()
        ordem = (an.acima_para_calcular(analise, self.calculos, por_id) + [analise.id]
                 + an.dependentes(self.projeto.analises, analise.id))
        for ident in ordem:
            if por_id[ident].tipo in an.TIPOS:
                self._calcular_uma(por_id[ident], por_id)
        return self.calculos[analise.id]

    def _calcular_uma(self, analise: Analise, por_id: dict[str, Analise]) -> None:
        """A conta de UMA análise com as entradas guardadas, na sessão e no painel Messages."""
        self._versao += 1
        self.calculos[analise.id] = an.calcular(analise, self._versao, self.calculos, por_id)
        self._registrar_calculo(analise, self.calculos[analise.id])

    # ---- as janelas das análises -------------------------------------------------------------------
    def _guardar_entradas(self, janela: JanelaEntradas, tipo: str, entradas: dict,
                          depende_de: list[str] | None = None) -> Analise:
        """As entradas da janela vão à análise dela; sem análise ainda, ela nasce aqui e entra no fim da cadeia.
        `depende_de` (a base de uma rota) substitui as dependências da análise, quando dado."""
        analise = self.analise(janela.id_analise)
        if analise is None:
            analise = an.nova(tipo, entradas)
            if depende_de is not None:
                analise.depende_de = list(depende_de)
            self.projeto.analises.append(analise)
            janela.id_analise = analise.id
            nome = self.nome_guardado(analise)
            self.mensagens.registrar(tx.chave("ui.log.analise_criada", nome=nome), origem=nome, id_origem=analise.id)
        else:
            analise.entradas = copy.deepcopy(entradas)
            if depende_de is not None:
                analise.depende_de = list(depende_de)
        self.id_selecionado = analise.id
        return analise

    def _erro_da_janela(self, janela: JanelaEntradas) -> None:
        analise = self.analise(janela.id_analise)
        nome, ident = (self.nome_guardado(analise), analise.id) if analise is not None else ("", "")
        if janela.erro is not None:
            self.mensagens.erro(erro_guardado(janela.erro), nome, ident)

    def _abrir_janela(self, janela: JanelaEntradas, analise: Analise | None) -> None:
        janela.id_analise = analise.id if analise is not None else None
        self.dialogo_aberto = janela
        janela.open()  # modal sem bloquear o laço de eventos (as réguas usam o mesmo caminho)

    def _avisar_padrao(self, analise: Analise | None) -> bool:
        """As entradas guardadas não são lidas: a janela abre com as entradas padrão, e o painel diz. Devolve se
        as guardadas são lidas."""
        if analise is None or an.erro_das_entradas(analise) is None:
            return True
        nome = self.nome_guardado(analise)
        self.mensagens.registrar(tx.chave("ui.log.entradas_padrao", nome=nome), AVISO, nome, analise.id)
        return False

    def abrir_erosao(self, analise: Analise | None = None) -> None:
        """A janela de erosão: de uma análise existente (Edit) ou de uma nova (Tools → New erosion analysis…)."""
        analise = analise if isinstance(analise, Analise) else None  # o triggered do QAction passa um bool
        caso = Caso.de_dict(analise.entradas) if self._avisar_padrao(analise) and analise is not None else None
        ensaio_id = analise.depende_de[0] if analise is not None and len(analise.depende_de) == 1 else None
        janela = JanelaErosao(self.t, caso, ensaio_id, self._ensaios(ensaio_id), self)
        janela.calcular_fn = lambda caso_lido, ensaio: self._calcular_erosao(janela, caso_lido, ensaio)
        janela.ao_erro = lambda: self._erro_da_janela(janela)
        janela.accepted.connect(lambda: self._aceitar_erosao(janela))
        self._abrir_janela(janela, analise)

    def _ensaios(self, atual: str | None) -> list[tuple[str, str]]:
        """As análises de ensaio de material do projeto: (o id, o nome na tela). A `atual` da análise entra sempre: fora
        da lista, outra tomaria o lugar dela em silêncio."""
        return [(a.id, self.nome_analise(a)) for a in self.projeto.analises
                if a.tipo == an.TIPO_ENSAIO or a.id == atual]

    def _calcular_erosao(self, janela: JanelaErosao, caso: Caso, ensaio_id: str | None) -> Calculo:
        """O Calcular da janela de erosão: a análise de ensaio de que o material tira o K e o n (se não está calculada) e
        a conta. O caso só vai à análise do projeto se a conta sai: com uma entrada recusada, a análise fica como estava,
        e o motivo é da janela."""
        depende = [ensaio_id] if ensaio_id else []
        tentativa = Analise(janela.id_analise or an.novo_id(), an.TIPO_EROSAO, entradas=caso.para_dict(),
                            depende_de=depende)
        por_id = {**self.projeto.por_id(), tentativa.id: tentativa}
        for ident in an.acima_para_calcular(tentativa, self.calculos, por_id):
            self._calcular_uma(por_id[ident], por_id)
        self._versao += 1
        calculo = an.calcular(tentativa, self._versao, self.calculos, por_id)
        if calculo.erro is None:
            analise = self._guardar_entradas(janela, an.TIPO_EROSAO, caso.para_dict(), depende)
            self.calculos[analise.id] = calculo
            self._registrar_calculo(analise, calculo)
        self._atualizar_arvore()
        return calculo

    def _aceitar_erosao(self, janela: JanelaErosao) -> None:
        """O OK: a janela só fecha com as entradas lidas (a regra I de gui/widgets/accessible_window.py)."""
        caso, ensaio_id = janela.ler_caso(), janela.ensaio_id()
        self._guardar_entradas(janela, an.TIPO_EROSAO, caso.para_dict(), [ensaio_id] if ensaio_id else [])
        self._atualizar_arvore()

    def abrir_choke(self, analise: Analise | None = None) -> None:
        """A janela da abertura mínima de choke: de uma análise existente ou de uma nova."""
        analise = analise if isinstance(analise, Analise) else None  # o triggered do QAction passa um bool
        entradas = an.TIPOS[an.TIPO_CHOKE].validar(analise.entradas) \
            if self._avisar_padrao(analise) and analise is not None else None
        janela = JanelaChoke(self.t, entradas, None, self)
        janela.ao_calcular = lambda res: self._ao_calcular_choke(janela, res)
        janela.accepted.connect(lambda: self._aceitar_choke(janela))
        self._abrir_janela(janela, analise)

    def _ao_calcular_choke(self, janela: JanelaChoke, resultado: Abertura | None) -> None:
        if resultado is None:
            self._erro_da_janela(janela)
            return
        analise = self._guardar_entradas(janela, an.TIPO_CHOKE, janela.ler())
        self._registrar_calculo(analise, self._novo_calculo(analise, resultado))
        self._atualizar_arvore()

    def _aceitar_choke(self, janela: JanelaChoke) -> None:
        self._guardar_entradas(janela, an.TIPO_CHOKE, janela.ler())
        self._atualizar_arvore()

    def _bases_rota(self) -> list[tuple[str, str]]:
        """As análises de erosão do projeto que podem ser a base de uma rota: (o id, o nome na tela)."""
        return [(a.id, self.nome_analise(a)) for a in self.projeto.analises if a.tipo == an.TIPO_EROSAO]

    def abrir_rota(self, analise: Analise | None = None) -> None:
        """A janela da rota: de uma análise existente ou de uma nova (Tools → New route analysis…)."""
        analise = analise if isinstance(analise, Analise) else None  # o triggered do QAction passa um bool
        entradas = copy.deepcopy(analise.entradas) if self._avisar_padrao(analise) and analise is not None else None
        base_id = analise.depende_de[0] if analise is not None and len(analise.depende_de) == 1 else None
        janela = JanelaRota(self.t, entradas, base_id, self._bases_rota(), None, self)
        janela.calcular_fn = lambda entradas_lidas, base: self._calcular_rota(janela, entradas_lidas, base)
        janela.ao_erro = lambda: self._erro_da_janela(janela)
        janela.accepted.connect(lambda: self._aceitar_rota(janela))
        self._abrir_janela(janela, analise)

    def _calcular_rota(self, janela: JanelaRota, entradas: dict, base_id: str | None) -> Calculo:
        """O Calcular da janela da rota: as entradas e a base vão à análise (nova, se preciso) e a cadeia é
        calculada (a base antes, se não estiver calculada). O erro vai também ao painel Messages."""
        analise = self._guardar_entradas(janela, an.TIPO_ROTA, entradas, [base_id] if base_id else [])
        calculo = self._calcular_cadeia(analise)
        self._atualizar_arvore()
        return calculo

    def _aceitar_rota(self, janela: JanelaRota) -> None:
        base_id = janela.base_id()
        self._guardar_entradas(janela, an.TIPO_ROTA, janela.ler(), [base_id] if base_id else [])
        self._atualizar_arvore()

    def _bases_riser(self, atual: str | None = None) -> list[tuple[str, str]]:
        """As análises de erosão de duto FLEXÍVEL do projeto (as que servem de base a um riser), lidas. A base `atual`
        entra sempre, mesmo se o componente dela mudou (a razão em gui/tipos/principal.py, `bases_do_tipo`)."""
        return [(a.id, self.nome_analise(a)) for a in self.projeto.analises
                if a.id == atual or (a.tipo == an.TIPO_EROSAO and an.erro_das_entradas(a) is None
                                     and Caso.de_dict(a.entradas).componente == "flexivel")]

    def _diametros(self, bases: list[tuple[str, str]]) -> dict[str, float]:
        """O D de cada base [m]; sem a que não se lê."""
        lidas = [a for ident, _nome in bases if (a := self.analise(ident)) is not None and a.tipo == an.TIPO_EROSAO and an.erro_das_entradas(a) is None]
        return {a.id: Caso.de_dict(a.entradas).d for a in lidas}

    def abrir_riser(self, analise: Analise | None = None) -> None:
        """A janela do riser flexível: de uma análise existente ou de uma nova (Tools → New flexible riser…)."""
        analise = analise if isinstance(analise, Analise) else None  # o triggered do QAction passa um bool
        entradas = copy.deepcopy(analise.entradas) if self._avisar_padrao(analise) and analise is not None else None
        base_id = analise.depende_de[0] if analise is not None and len(analise.depende_de) == 1 else None
        bases = self._bases_riser(base_id)
        janela = JanelaRiser(self.t, entradas, base_id, bases, None, self, self._diametros(bases))
        janela.calcular_fn = lambda entradas_lidas, base: self._calcular_riser(janela, entradas_lidas, base)
        janela.ao_erro = lambda: self._erro_da_janela(janela)
        janela.accepted.connect(lambda: self._aceitar_riser(janela))
        self._abrir_janela(janela, analise)

    def _calcular_riser(self, janela: JanelaRiser, entradas: dict, base_id: str | None) -> Calculo:
        """O Calcular da janela do riser, como o da rota: as entradas e a base vão à análise e a cadeia é
        calculada (a base antes, se não estiver calculada)."""
        analise = self._guardar_entradas(janela, an.TIPO_RISER, entradas, [base_id] if base_id else [])
        calculo = self._calcular_cadeia(analise)
        self._atualizar_arvore()
        return calculo

    def _aceitar_riser(self, janela: JanelaRiser) -> None:
        base_id = janela.base_id()
        self._guardar_entradas(janela, an.TIPO_RISER, janela.ler(), [base_id] if base_id else [])
        self._atualizar_arvore()

    # ---- as ações do menu Edit ----------------------------------------------------------------------
    def editar_analise(self) -> None:
        analise = self.selecionada()
        if analise is None:
            return
        if analise.tipo == an.TIPO_EROSAO:
            self.abrir_erosao(analise)
        elif analise.tipo == an.TIPO_CHOKE:
            self.abrir_choke(analise)
        elif analise.tipo == an.TIPO_ROTA:
            self.abrir_rota(analise)
        elif analise.tipo == an.TIPO_RISER:
            self.abrir_riser(analise)
        elif analise.tipo in DEFINICOES:
            self.abrir_tipo(analise.tipo, analise)

    def _ao_duplo_clique(self, item: QTreeWidgetItem, _coluna: int) -> None:
        if item is not self.item_raiz:
            self.editar_analise()

    def _menu_contexto(self, posicao: QPoint) -> None:
        item = self.arvore.itemAt(posicao)
        if item is None or item is self.item_raiz:
            return
        self.arvore.setCurrentItem(item)
        menu = QMenu(self)
        for acao in self.acoes_analise:
            menu.addAction(acao)
        menu.popup(self.arvore.viewport().mapToGlobal(posicao))
        self.menu_aberto = menu  # as réguas leem as ações do menu

    def _mudar_arranjo(self, ident: str, arranjo: dict) -> None:
        """Um texto ou uma cota arrastado na aba Model: o arranjo vai à análise (e ao arquivo, ao salvar). Não toca nas
        entradas: o cálculo continua válido e o desenho não se refaz; só o * do título acompanha."""
        analise = self.analise(ident)
        if analise is None:
            return
        analise.desenho = arranjo
        self._atualizar_titulo()

    def _mudar_graficos(self, ident: str, parametros: dict) -> None:
        """Um controle da aba Charts mudado pelo usuário: os parâmetros vão à análise (e ao arquivo, ao salvar). Como
        o arranjo, não tocam nas entradas nem no cálculo; só o * do título acompanha."""
        analise = self.analise(ident)
        if analise is None or analise.graficos == parametros:
            return
        analise.graficos = dict(parametros)
        self._atualizar_titulo()

    def _mudar_campos(self, ident: str, campos: dict) -> None:
        """A faixa de cores de um campo do CFD mudada na aba Model: vai à análise (e ao arquivo, ao salvar), como os parâmetros dos gráficos."""
        analise = self.analise(ident)
        if analise is None or analise.campos == campos:
            return
        analise.campos = copy.deepcopy(campos)
        self._atualizar_titulo()

    def duplicar_analise(self) -> None:
        """A cópia entra logo abaixo do original, com as mesmas entradas, sem cálculo e com o nome automático."""
        analise = self.selecionada()
        if analise is None:
            return
        copia = an.duplicar(analise, self.projeto.por_id())
        self.projeto.analises.insert(self.projeto.analises.index(analise) + 1, copia)
        self.id_selecionado = copia.id
        nome = self.nome_guardado(copia)
        self.mensagens.registrar(tx.chave("ui.log.duplicada", original=self.nome_guardado(analise), nome=nome),
                                 origem=nome, id_origem=copia.id)
        self._atualizar_arvore()

    def _pedir_nome(self, atual: str) -> str | None:
        """A pergunta do nome (isolada para as réguas). None = cancelou."""
        texto, ok = QInputDialog.getText(self, self.t("ui.dlg.renomear_titulo"), self.t("ui.dlg.renomear_texto"),
                                         QLineEdit.EchoMode.Normal, atual)
        return texto if ok else None

    def renomear_analise(self) -> None:
        """O nome novo; vazio volta ao nome automático."""
        analise = self.selecionada()
        if analise is None:
            return
        antigo = self.nome_guardado(analise)
        novo = self._pedir_nome(analise.nome)
        if novo is None or novo.strip() == analise.nome:
            return
        analise.nome = novo.strip()
        nome = self.nome_guardado(analise)
        self.mensagens.registrar(tx.chave("ui.log.renomeada", antigo=antigo, nome=nome), origem=nome,
                                 id_origem=analise.id)
        self._atualizar_arvore()

    def _confirmar_apagar(self, nome: str) -> bool:
        """A pergunta antes de apagar (isolada para as réguas)."""
        resposta = QMessageBox.question(self, self.t("ui.dlg.apagar_titulo"), self.t("ui.dlg.apagar_texto", nome=nome),
                                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                        QMessageBox.StandardButton.No)
        return resposta == QMessageBox.StandardButton.Yes

    def apagar_analise(self) -> None:
        """Apaga a análise selecionada, depois de perguntar. Uma análise de que outras dependem não se apaga: o
        painel Messages diz quais apagar antes."""
        analise = self.selecionada()
        if analise is None:
            return
        nome = self.nome_guardado(analise)
        por_id = self.projeto.por_id()
        dependem = [self.nome_guardado(por_id[d]) for d in an.dependentes(self.projeto.analises, analise.id)]
        if dependem:
            self.mensagens.erro(tx.chave("ui.log.apagar_recusado", nome=nome, dependentes=tx.lista(dependem)),
                                nome, analise.id)
            return
        if not self._confirmar_apagar(nome.em(self.t)):
            return
        self._ao_apagar_malha(analise, nome)
        indice = self.projeto.analises.index(analise)
        del self.projeto.analises[indice]
        self.calculos.pop(analise.id, None)
        restantes = self.projeto.analises
        self.id_selecionado = restantes[min(indice, len(restantes) - 1)].id if restantes else None
        self.mensagens.registrar(tx.chave("ui.log.apagada", nome=nome))
        self._atualizar_arvore()

    # ---- as outras janelas --------------------------------------------------------------------------
    def abrir_exemplo(self) -> None:
        """File → Open example project: o projeto dos manuais, com o nome na língua da tela e SEM arquivo. O que vem com o programa
        nunca é gravado por cima: o Save pergunta onde."""
        if not self.pode_descartar():
            return
        caminho = self.arquivo_exemplo
        try:
            projeto = carregar(caminho)
        except (OSError, ValueError) as erro:
            guardado = tx.chave("ui.dlg.erro_abrir", nome=caminho.name, erro=self._erro_arquivo(erro))
            self.mensagens.erro(guardado)
            QMessageBox.critical(self, self.t("ui.dlg.abrir"), guardado.em(self.t))
            return
        projeto.nome = self.t("ui.exemplo.nome")
        self._trocar_projeto(projeto, None)
        self.mensagens.registrar(tx.chave("ui.log.exemplo"))

    def abrir_manual(self, qual: str) -> bool:
        """Help → User manual / Technical manual: o PDF do manual na língua da tela (o espanhol abre o inglês), no
        leitor de PDF do sistema. Sem o arquivo, ou sem um leitor que o abra, o erro vai ao Messages."""
        caminho = ajuda.caminho_manual(qual, self.t.lingua, self.pasta_manuais)
        if not caminho.is_file():
            self.mensagens.erro(tx.chave("ui.log.manual_ausente", caminho=caminho))
            return False
        if not self.abrir_url(QUrl.fromLocalFile(str(caminho))):
            self.mensagens.erro(tx.chave("ui.log.manual_nao_abriu", caminho=caminho))
            return False
        self.mensagens.registrar(tx.chave("ui.log.manual_aberto", caminho=caminho))
        return True

    def sobre(self) -> None:
        self.janela_sobre = JanelaSobre(self.t, TITULO, self)
        self.janela_sobre.open()  # modal sem bloquear o laço de eventos (as réguas usam o mesmo caminho)


def _identidade_windows() -> None:
    """No Windows, o programa roda dentro do python.exe: sem um AppUserModelID próprio, a barra de tarefas agrupa a
    janela com o Python e mostra o ícone dele, não o do programa."""
    if sys.platform != "win32":
        return
    import ctypes

    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(ID_WINDOWS)


def main() -> int:
    _identidade_windows()  # antes de qualquer janela
    configuracoes = QSettings(ORGANIZACAO, TITULO)
    video = escolha_gl.escolher(configuracoes)  # e a escolha feita, antes da aplicação: criá-la já carrega o driver da placa
    escolha_gl.aplicar(video.quem)
    app = QApplication(sys.argv)
    app.setApplicationName(TITULO)
    app.setOrganizationName(ORGANIZACAO)
    app.setWindowIcon(icones.icone_programa())
    janela = MainWindow(configuracoes)
    janela.show()
    if video.quem in escolha_gl.AVISOS:
        janela.mensagens.registrar(tx.chave(escolha_gl.AVISOS[video.quem], codigo=video.codigo))
    QTimer.singleShot(ABERTA_MS, lambda: escolha_gl.abriu(configuracoes))
    argumentos = app.arguments()[1:]  # um projeto na linha de comando (ou arrastado sobre o atalho) abre direto
    if argumentos:
        janela.abrir_arquivo(Path(argumentos[0]))
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
