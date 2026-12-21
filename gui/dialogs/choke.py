"""A janela da abertura mínima de choke (Tools → Minimum choke opening…): as pressões e as massas específicas da
mistura a montante e a jusante, a carga de areia com a unidade, o botão Calcular, o resultado (V_c, a carga em
g/s, a abertura mínima e a faixa de operação) e a tabela de orientação com a célula usada marcada.

Herda JanelaAcessivel (as regras A–I de docs/ARQUITETURA.md): uma página só, que rola; OK/Cancel fixos no pé;
formulários em molduras alinhados entre si; textos longos com rotulo_longo. A conta é do domínio
(core.dnv.choke_abertura.calcular); aqui só se lê a tela, chama-se o domínio e mostra-se o resultado em repr. Os
avisos vão ao painel Messages da janela principal pelo `ao_calcular`; esta janela diz quantos são.

A janela edita UMA análise do projeto (D-2026-12-18-5): nasce com as entradas guardadas dela (`entradas`, as
chaves de `choke_abertura.calcular`); o Calcular e o OK as devolvem à janela principal, que as guarda no projeto.
O motivo de uma entrada recusada fica em `erro` (a janela principal o leva ao painel Messages).
"""
from __future__ import annotations

from collections.abc import Callable

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QPushButton,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)

from core.dnv import choke_abertura as ca
from core.dnv.avisos import ErroEntrada
from gui.widgets.accessible_window import (
    JanelaAcessivel,
    alinhar_formularios,
    campo_escolha,
    campo_numerico,
    formulario,
    rotulo_longo,
)
from gui.widgets import celulas
from gui.widgets.caixa_numerica import CaixaNumerica
from gui.widgets.formatacao import texto_erro
from idiomas import Tradutor

AoCalcularChoke = Callable[[ca.Abertura | None], None]

# (o nome, o rótulo, a unidade, as casas decimais, o mínimo, o máximo, o valor inicial). As casas decimais são as
# dos campos equivalentes da janela de erosão (gui/widgets/campos_erosao.py: p_bara, rho_g, carga_areia).
CAMPOS = (
    ("p1", "ui.chk.p1", "bara", 3, 1.0e-3, 1.0e4, 100.0),
    ("p2", "ui.chk.p2", "bara", 3, 1.0e-3, 1.0e4, 40.0),
    ("rho1", "ui.chk.rho1", "kg/m³", 4, 1.0e-4, 1.0e5, 300.0),
    ("rho2", "ui.chk.rho2", "kg/m³", 4, 1.0e-4, 1.0e5, 200.0),
)
CARGA = ("carga", "ui.chk.carga", 9, 0.0, 1.0e9, 0.05)


class JanelaChoke(JanelaAcessivel):
    def __init__(self, t: Tradutor, entradas: dict[str, float | str] | None = None,
                 ao_calcular: AoCalcularChoke | None = None, parent: QWidget | None = None) -> None:
        super().__init__(t("ui.chk.titulo"), parent)  # OK/Cancel (o padrão da JanelaAcessivel)
        self.t = t
        self.ao_calcular = ao_calcular
        self.resultado: ca.Abertura | None = None
        self.erro: ErroEntrada | None = None  # o motivo da última entrada recusada (vai ao painel Messages)
        self.id_analise: str | None = None  # a análise do projeto que esta janela edita (None = ainda nenhuma)
        self.caixas: dict[str, CaixaNumerica] = {}
        self.formularios: list[QFormLayout] = []
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        form = self._nova_moldura("ui.chk.grupo.escoamento", coluna)
        for nome, rotulo, unidade, decimais, minimo, maximo, valor in CAMPOS:
            linha, caixa = campo_numerico(valor, unidade, decimais=decimais, minimo=minimo, maximo=maximo,
                                          rotulo=rotulo, t=t)
            form.addRow(t(rotulo), linha)
            self.caixas[nome] = caixa
        areia = self._nova_moldura("ui.chk.grupo.areia", coluna)
        linha, self.unidade = campo_escolha([])
        for chave in ca.UNIDADES_CARGA:
            self.unidade.addItem(t("unidade." + chave), chave)
        areia.addRow(t("ui.chk.unidade"), linha)
        nome, rotulo, decimais, minimo, maximo, valor = CARGA
        linha, caixa = campo_numerico(valor, " ", decimais=decimais, minimo=minimo, maximo=maximo, rotulo=rotulo, t=t)
        self.rotulo_unidade_carga = linha.layout().itemAt(1).widget()
        areia.addRow(t(rotulo), linha)
        self.caixas[nome] = caixa
        alinhar_formularios(*self.formularios)
        self.botao_calcular = QPushButton(t("ui.ero.calcular"))
        coluna.addWidget(self.botao_calcular, 0, Qt.AlignmentFlag.AlignLeft)
        self.tabela = self._montar_tabela_resultado()
        celulas.instalar_copia(self.tabela, self.t)
        coluna.addWidget(self.tabela)
        self.faixa = rotulo_longo("")
        coluna.addWidget(self.faixa)
        self.situacao = rotulo_longo("")
        coluna.addWidget(self.situacao)
        self.guia = self._montar_guia(coluna)
        coluna.addWidget(rotulo_longo(t("ui.chk.nota")))
        coluna.addWidget(rotulo_longo(t("ui.ero.nota_precisao")))
        coluna.addStretch(1)
        self.definir_conteudo(pagina)
        self.unidade.currentIndexChanged.connect(self._atualizar_unidade)
        if entradas is not None:
            self.preencher(**entradas)
        self._atualizar_unidade()
        self.botao_calcular.clicked.connect(self.calcular)

    # ---- montagem -------------------------------------------------------------------------------
    def _nova_moldura(self, titulo: str, coluna: QVBoxLayout) -> QFormLayout:
        moldura = QGroupBox(self.t(titulo))
        form = formulario()
        moldura.setLayout(form)
        coluna.addWidget(moldura)
        self.formularios.append(form)
        return form

    def _montar_tabela_resultado(self) -> QTableWidget:
        """A tabela do resultado no tamanho das 3 linhas e do texto mais largo que ela pode ter (os rótulos e um
        repr de 24 caracteres, mais longo que o de qualquer float), medido UMA vez: o cálculo não muda a página."""
        t = self.t
        tabela = QTableWidget(3, 2)
        tabela.setHorizontalHeaderLabels([t("ui.resultados.grandeza"), t("ui.resultados.valor")])
        tabela.verticalHeader().setVisible(False)
        tabela.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        cabecalho = tabela.horizontalHeader()
        cabecalho.setStretchLastSection(True)
        metrica = tabela.fontMetrics()
        folga = 4 * metrica.horizontalAdvance("M")
        rotulos = [t(k) for k in ("ui.chk.res.v_c", "ui.chk.res.carga_g_s", "ui.chk.res.abertura")]
        largura_nome = max(metrica.horizontalAdvance(r) for r in rotulos + [t("ui.resultados.grandeza")]) + folga
        largura_valor = metrica.horizontalAdvance("-0." + "9" * 21) + folga
        cabecalho.resizeSection(0, largura_nome)
        tabela.setMinimumWidth(largura_nome + largura_valor + 2 * tabela.frameWidth())
        altura = cabecalho.sizeHint().height() + sum(tabela.rowHeight(i) for i in range(3)) + 2 * tabela.frameWidth()
        tabela.setRowCount(0)
        tabela.setMinimumHeight(altura)  # o mínimo FUNCIONAL (regra H): as 3 linhas do resultado
        tabela.setMaximumHeight(altura)
        return tabela

    def _montar_guia(self, coluna: QVBoxLayout) -> QTableWidget:
        """A tabela de orientação, com os cabeçalhos feitos das fronteiras do domínio (repr) e os valores em repr."""
        t = self.t
        moldura = QGroupBox(t("ui.chk.grupo.tabela"))
        caixa = QVBoxLayout(moldura)
        n_lin, n_col = len(ca.TABELA_4_8), len(ca.FAIXAS_VC)
        guia = QTableWidget(n_lin, n_col)
        guia.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        guia.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        inicios = (0.0,) + ca.FAIXAS_VC[:-1]
        colunas = [t("ui.chk.col", inicio=i, fim=f) for i, f in zip(inicios[:-1], ca.FAIXAS_VC[:-1])]
        colunas.append(t("ui.chk.col_ultima", inicio=inicios[-1], fim=ca.FAIXAS_VC[-1]))
        guia.setHorizontalHeaderLabels(colunas)
        a, b = ca.FAIXAS_CARGA
        guia.setVerticalHeaderLabels([t("ui.chk.lin_primeira", fim=a), t("ui.chk.lin", inicio=a, fim=b),
                                      t("ui.chk.lin_ultima", inicio=b)])
        for i, linha in enumerate(ca.TABELA_4_8):
            for j, valor in enumerate(linha):
                item = celulas.celula(f"{t.numero(valor)} %", f"{valor!r} %")
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                guia.setItem(i, j, item)
        guia.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        guia.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        guia.resizeColumnsToContents()
        guia.resizeRowsToContents()
        # a tabela inteira, sem rolagem própria: numa tela estreita quem rola é a página (regra A)
        largura = (guia.verticalHeader().sizeHint().width() + sum(guia.columnWidth(j) for j in range(n_col))
                   + 2 * guia.frameWidth())
        altura = (guia.horizontalHeader().sizeHint().height() + sum(guia.rowHeight(i) for i in range(n_lin))
                  + 2 * guia.frameWidth())
        guia.setFixedSize(largura, altura)
        caixa.addWidget(guia)
        coluna.addWidget(moldura)
        self.celula_marcada: tuple[int, int] | None = None
        return guia

    def _atualizar_unidade(self) -> None:
        self.rotulo_unidade_carga.setText(self.t("unidade." + self.unidade.currentData()))

    @staticmethod
    def _escolher(combo: QComboBox, chave: str) -> None:
        indice = combo.findData(chave)
        if indice >= 0:
            combo.setCurrentIndex(indice)

    # ---- a tela ↔ as entradas -------------------------------------------------------------------
    def preencher(self, p1_bara: float, p2_bara: float, rho1_m: float, rho2_m: float, carga: float,
                  unidade: str) -> None:
        """As entradas com os nomes do domínio (os de `ler` e os guardados na análise)."""
        for nome, valor in (("p1", p1_bara), ("p2", p2_bara), ("rho1", rho1_m), ("rho2", rho2_m), ("carga", carga)):
            self.caixas[nome].setValue(valor)
        self._escolher(self.unidade, unidade)

    def ler(self) -> dict[str, float | str]:
        """As entradas como o domínio as recebe (os nomes dos argumentos de choke_abertura.calcular); ErroEntrada se
        uma caixa tem um texto recusado (a regra I da JanelaAcessivel)."""
        return {"p1_bara": self.valor(self.caixas["p1"]), "p2_bara": self.valor(self.caixas["p2"]),
                "rho1_m": self.valor(self.caixas["rho1"]), "rho2_m": self.valor(self.caixas["rho2"]),
                "carga": self.valor(self.caixas["carga"]), "unidade": self.unidade.currentData()}

    # ---- a marca na tabela de orientação ---------------------------------------------------------
    def _marcar(self, celula: tuple[int, int] | None) -> None:
        normal, negrito = QFont(self.guia.font()), QFont(self.guia.font())
        negrito.setBold(True)
        paleta = self.guia.palette()
        for i in range(self.guia.rowCount()):
            for j in range(self.guia.columnCount()):
                item = self.guia.item(i, j)
                marcada = celula == (i, j)
                item.setFont(negrito if marcada else normal)
                item.setBackground(paleta.highlight() if marcada else paleta.base())
                item.setForeground(paleta.highlightedText() if marcada else paleta.text())
        self.celula_marcada = celula

    # ---- o cálculo ------------------------------------------------------------------------------
    def calcular(self) -> None:
        self.tabela.setRowCount(0)
        celulas.dica_exata(self.faixa, "")
        try:
            res = ca.calcular(**self.ler())
        except ErroEntrada as erro:
            self.resultado = None
            self.erro = erro
            self._marcar(None)
            self.situacao.setText(texto_erro(erro, self.t))
            if self.ao_calcular is not None:
                self.ao_calcular(None)
            return
        self.resultado = res
        self.erro = None
        t = self.t
        linhas: list[tuple[str, float]] = [(t("ui.chk.res.v_c"), res.v_c), (t("ui.chk.res.carga_g_s"), res.carga_g_s)]
        if res.abertura is not None:
            linhas.append((t("ui.chk.res.abertura"), res.abertura))
            celulas.dica_exata(self.faixa, celulas.TradutorDuplo(t)("ui.chk.faixa", abertura=res.abertura))
            self._marcar((res.linha, res.coluna))
        else:
            celulas.dica_exata(self.faixa, t("ui.chk.fora"))
            self._marcar(None)
        self.tabela.setRowCount(len(linhas))
        for i, (nome, valor) in enumerate(linhas):
            self.tabela.setItem(i, 0, celulas.celula(nome))
            self.tabela.setItem(i, 1, celulas.celula_numero(valor, t))
        n = len(res.avisos)
        self.situacao.setText(t("ui.ero.n_avisos", n=n) if n else t("ui.ero.sem_avisos"))
        if self.ao_calcular is not None:
            self.ao_calcular(res)
