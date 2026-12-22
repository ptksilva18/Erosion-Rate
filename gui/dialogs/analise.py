"""A janela comum das análises de gui/tipos/: a base (quando o tipo tem uma), a página de cada tipo, o botão Calcular e a
tabela do resumo.

Herda JanelaAcessivel (as regras A–I de docs/ARQUITETURA.md). A conta é do domínio, pelo registro core/analises.py: a
janela lê a tela e entrega as entradas à janela principal (`calcular_fn`), que guarda a análise no projeto, calcula (a
base primeiro, se ela não estiver calculada) e devolve o cálculo, que a janela mostra. O OK não fecha com entradas que a
análise não lê (a regra I). O resultado inteiro fica na aba Results; aqui, só o resumo.

A filha diz: TIPO, TITULO, `_montar` (as páginas), `ler`, `preencher`, `iniciais`, `linhas_resumo` e os textos mais
largos do resumo (`medidas_do_resumo`), que dão a largura em que a janela nasce.
"""
from __future__ import annotations

from collections.abc import Callable
from typing import Any

from PyQt6.QtCore import QSize, Qt
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QPushButton,
    QSizePolicy,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)

from core import analises as an
from core.analises import Analise, Calculo
from core.dnv.avisos import ErroEntrada
from gui.widgets import celulas
from gui.widgets.accessible_window import JanelaAcessivel, campo_escolha, campo_numerico, formulario, rotulo_longo
from gui.widgets.caixa_numerica import CaixaNumerica
from gui.widgets.celulas import TradutorDuplo, dica_exata
from gui.widgets.colunas import largura_coluna, sem_quebra
from gui.widgets.formatacao import texto_erro, texto_nao_guardado
from idiomas import Tradutor

CalcularAnalise = Callable[[dict[str, Any], str | None], Calculo]
NUMERO_MAIS_LARGO = "-0." + "9" * 21   # 24 caracteres: mais largo que o repr de qualquer float
LARGURA_MINIMA = 240                   # abaixo da dica, a tabela rola: a página não ganha barra horizontal


class TabelaResumo(QTableWidget):
    """O resumo (a grandeza, o valor): pede a largura dos textos mais largos que ele pode ter e `linhas` linhas, medidas
    uma vez. O cálculo não muda a página (a regra D)."""

    def __init__(self, t: Tradutor, cabecalhos: tuple[str, str], nomes: list[str], valores: list[str],
                 linhas: int) -> None:
        super().__init__(0, 2)
        self.setHorizontalHeaderLabels([t(chave) for chave in cabecalhos])
        self.verticalHeader().setVisible(False)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.horizontalHeader().setStretchLastSection(True)
        sem_quebra(self, range(2))
        celulas.instalar_copia(self, t)
        self.mostrar([(nome, "") for nome in nomes] + [("", valor) for valor in valores], t)
        largura = self.columnWidth(0) + largura_coluna(self, 1) + 2 * self.frameWidth()
        largura += self.verticalScrollBar().sizeHint().width()
        self.setRowCount(0)
        altura = (self.horizontalHeader().sizeHint().height()
                  + linhas * self.verticalHeader().defaultSectionSize() + 2 * self.frameWidth())
        self._dica = QSize(largura, altura)
        self.setMinimumSize(min(LARGURA_MINIMA, largura), altura)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def sizeHint(self) -> QSize:  # noqa: N802 (nome do Qt)
        return self._dica

    def mostrar(self, linhas: list[tuple[str, float | str]], t: Tradutor) -> None:
        self.setRowCount(len(linhas))
        for i, (nome, valor) in enumerate(linhas):
            self.setItem(i, 0, celulas.celula_valor(nome, t))
            self.setItem(i, 1, celulas.celula_valor(valor, t))
        self.setColumnWidth(0, largura_coluna(self, 0))


class JanelaAnalise(JanelaAcessivel):
    TIPO = ""
    TITULO = ""
    NOTA_BASE: str | None = None    # a chave do que vem da base; None = um tipo sem base
    SEM_BASE = ""                   # a chave do texto quando o projeto não tem uma análise que sirva de base
    GRUPO_BASE, ROTULO_BASE = "ui.riser.grupo.base", "ui.rota.base"
    LINHAS_RESUMO = 4
    CABECALHOS = ("ui.resultados.grandeza", "ui.resultados.valor")
    # as regras C′ e C″, para a janela que mostra campos a mais depois de aberta (None: o tamanho natural)
    FRACAO_INICIAL: tuple[float, float] | None = None
    PROPORCAO_MAXIMA: tuple[int, int] | None = None

    def __init__(self, t: Tradutor, entradas: dict[str, Any] | None = None, base_id: str | None = None,
                 bases: list[tuple[str, str]] | None = None, calcular_fn: CalcularAnalise | None = None,
                 parent: QWidget | None = None) -> None:
        super().__init__(t(self.TITULO), parent, fracao_inicial=self.FRACAO_INICIAL,
                         proporcao_maxima=self.PROPORCAO_MAXIMA)
        self.t = t
        self.calcular_fn = calcular_fn
        self.ao_erro: Callable[[], None] | None = None  # uma entrada recusada: a janela principal leva ao Messages
        self.calculo: Calculo | None = None
        self.erro: ErroEntrada | None = None
        self.id_analise: str | None = None              # a análise que esta janela edita (None = ainda nenhuma)
        self.bases = list(bases or [])
        self.base: QComboBox | None = None
        # a análise base e o cálculo dela que vale agora (None = não calculada): a janela principal os liga (ao_ligar)
        self.analise_da_base: Callable[[str | None], Analise | None] | None = None
        self.calculo_da_base: Callable[[str | None], Calculo | None] | None = None
        self.formularios: list[QFormLayout] = []
        self._montar()
        self.preencher(entradas if entradas is not None else self.iniciais())
        if self.base is not None:
            indice = self.base.findData(base_id) if base_id is not None else -1
            self.base.setCurrentIndex(indice if indice >= 0 else (0 if self.base.count() else -1))
        self.botao_calcular.clicked.connect(self.calcular)

    # ---- o que cada tipo diz ----------------------------------------------------------------------
    def _montar(self) -> None:
        raise NotImplementedError

    def ao_ligar(self) -> None:
        """A janela principal acabou de ligar a janela ao projeto: o tipo que mostra algo da análise base o faz aqui."""

    def iniciais(self) -> dict[str, Any]:
        """As entradas de uma análise nova."""
        raise NotImplementedError

    def preencher(self, entradas: dict[str, Any]) -> None:
        raise NotImplementedError

    def ler(self) -> dict[str, Any]:
        """As entradas como a análise as guarda; ErroEntrada se um campo tem um texto recusado."""
        raise NotImplementedError

    def linhas_resumo(self, resultado: Any, t: Tradutor) -> list[tuple[str, float | str]]:
        raise NotImplementedError

    def medidas_do_resumo(self) -> tuple[list[str], list[str]]:
        """Os nomes e os valores que o resumo pode ter: dão a largura da tabela."""
        raise NotImplementedError

    # ---- as peças das páginas ----------------------------------------------------------------------
    def nova_moldura(self, chave: str, coluna: QVBoxLayout) -> QFormLayout:
        moldura = QGroupBox(self.t(chave))
        form = formulario()
        moldura.setLayout(form)
        coluna.addWidget(moldura)
        self.formularios.append(form)
        return form

    def novo_numero(self, form: QFormLayout, chave: str, unidade: str, casas: int, minimo: float,
                    maximo: float) -> CaixaNumerica:
        linha, caixa = campo_numerico(minimo, unidade, decimais=casas, minimo=minimo, maximo=maximo, rotulo=chave,
                                      t=self.t)
        form.addRow(self.t(chave), linha)
        return caixa

    def nova_escolha(self, form: QFormLayout, chave: str, itens: list[tuple[str, str]]) -> QComboBox:
        """`itens`: (o dado, a chave do texto)."""
        linha, caixa = campo_escolha([])
        for dado, texto in itens:
            caixa.addItem(self.t(texto), dado)
        form.addRow(self.t(chave), linha)
        return caixa

    @staticmethod
    def escolher(caixa: QComboBox, dado: Any) -> None:
        indice = caixa.findData(dado)
        if indice >= 0:
            caixa.setCurrentIndex(indice)

    def montar_base(self, coluna: QVBoxLayout) -> None:
        """A escolha da análise base, o aviso de que não há uma e o que vem dela."""
        form = self.nova_moldura(self.GRUPO_BASE, coluna)
        linha, self.base = campo_escolha([])
        for ident, nome in self.bases:
            self.base.addItem(nome, ident)
        form.addRow(self.t(self.ROTULO_BASE), linha)
        self.sem_base = rotulo_longo(self.t(self.SEM_BASE) if not self.bases else "")
        self.sem_base.setVisible(not self.bases)
        coluna.addWidget(self.sem_base)
        coluna.addWidget(rotulo_longo(self.t(self.NOTA_BASE)))

    def montar_conta(self, coluna: QVBoxLayout) -> None:
        """O botão Calcular, a tabela do resumo e a situação."""
        self.botao_calcular = QPushButton(self.t("ui.ero.calcular"))
        coluna.addWidget(self.botao_calcular, 0, Qt.AlignmentFlag.AlignLeft)
        nomes, valores = self.medidas_do_resumo()
        self.tabela = TabelaResumo(self.t, self.CABECALHOS, nomes, valores, self.LINHAS_RESUMO)
        coluna.addWidget(self.tabela, 1)
        self.situacao = rotulo_longo("")
        coluna.addWidget(self.situacao)

    # ---- a tela ↔ a análise --------------------------------------------------------------------------
    def base_id(self) -> str | None:
        ident = self.base.currentData() if self.base is not None else None
        return ident if isinstance(ident, str) else None

    def recusa(self) -> str:
        """O OK com entradas que a análise não lê: o motivo."""
        try:
            an.TIPOS[self.TIPO].validar(self.ler())
        except ErroEntrada as erro:
            return texto_nao_guardado(erro, self.t)
        return ""

    def calcular(self) -> None:
        self.tabela.setRowCount(0)
        self.calculo = None
        try:
            entradas = self.ler()
        except ErroEntrada as erro:
            self._mostrar_erro(erro)
            if self.ao_erro is not None:
                self.ao_erro()
            return
        if self.calcular_fn is None:
            return
        self.calculo = calculo = self.calcular_fn(entradas, self.base_id())
        if calculo.erro is not None:
            self._mostrar_erro(calculo.erro)
            return
        self.erro = None
        t = TradutorDuplo(self.t)
        self.tabela.mostrar(self.linhas_resumo(calculo.resultado, t), self.t)
        n = len(calculo.avisos)
        dica_exata(self.situacao, t("ui.ero.n_avisos", n=n) if n else t("ui.ero.sem_avisos"))

    def _mostrar_erro(self, erro: ErroEntrada) -> None:
        self.erro = erro
        dica_exata(self.situacao, texto_erro(erro, TradutorDuplo(self.t)))
