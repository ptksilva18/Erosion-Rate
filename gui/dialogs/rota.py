"""A janela da ROTA (Tools → New route analysis…, ou Edit inputs… numa análise de rota): a linha (produção ou
anular), a análise de erosão que dá o caso da linha (a «base»), a tabela dos nós com o componente de cada nó, o botão
Calcular e a perda de cada componente da rota.

Herda JanelaAcessivel (as regras A–I de docs/ARQUITETURA.md): uma página só, que rola; OK/Cancel fixos no pé; os
campos da linha num formulário em moldura; a tabela dos nós e a do resultado com o mínimo funcional (regra H); os
textos longos com rotulo_longo. A conta é do domínio (core/dnv/rota.py, pelo registro core/analises.py): a janela lê
a tela e entrega as entradas à janela principal (`calcular_fn`), que guarda a análise no projeto, calcula (a base
primeiro, se ela não estiver calculada) e devolve o cálculo, que a janela mostra em repr.

A rota leva só a geometria; o fluido, a areia, o material, o diâmetro e a geometria da solda, da sonda e da redução
vêm da base (core/dnv/rota.py). A janela diz isso na nota, e a deflexão de cada curva NÃO entra na conta.
"""
from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QPushButton,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)

from core.analises import Calculo
from core.dnv.avisos import ErroEntrada
from core.geometria.rota import LINHAS, validar
from core.geometria.rota_csv import ler_csv
from gui.widgets.accessible_window import (
    JanelaAcessivel,
    alinhar_formularios,
    campo_escolha,
    formulario,
    rotulo_longo,
)
from gui.widgets import celulas
from gui.widgets.colunas import largura_coluna, sem_quebra
from gui.widgets.formatacao import SAIDAS, nome_item_rota, texto_erro, texto_nao_guardado, unidade
from gui.widgets.tabela_nos import TabelaNos
from idiomas import Tradutor

CalcularRota = Callable[[dict, str | None], Calculo]
LINHAS_RESULTADO_MINIMAS = 5   # o mínimo FUNCIONAL da tabela do resultado (regra H)
NOS_INICIAIS = ({"x": 0.0, "y": 0.0, "z": 0.0, "componente": "", "r": None},
                {"x": 1.0, "y": 0.0, "z": 0.0, "componente": "", "r": None})  # uma rota mínima: um trecho reto


class JanelaRota(JanelaAcessivel):
    def __init__(self, t: Tradutor, entradas: dict | None = None, base_id: str | None = None,
                 bases: list[tuple[str, str]] | None = None, calcular_fn: CalcularRota | None = None,
                 parent: QWidget | None = None) -> None:
        super().__init__(t("ui.rota.titulo"), parent)  # OK/Cancel (o padrão da JanelaAcessivel)
        self.t = t
        self.calcular_fn = calcular_fn
        self.ao_erro: Callable[[], None] | None = None  # uma célula recusada: a janela principal leva ao Messages
        self.calculo: Calculo | None = None
        self.erro: ErroEntrada | None = None  # o motivo da última entrada recusada (vai ao painel Messages)
        self.id_analise: str | None = None    # a análise do projeto que esta janela edita (None = ainda nenhuma)
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        moldura = QGroupBox(t("ui.rota.grupo.linha"))
        self.formulario: QFormLayout = formulario()
        moldura.setLayout(self.formulario)
        linha, self.linha = campo_escolha([])
        for chave in LINHAS:
            self.linha.addItem(t("ui.rota.linha." + chave), chave)
        self.formulario.addRow(t("ui.rota.linha"), linha)
        linha, self.base = campo_escolha([])
        for ident, nome in bases or []:
            self.base.addItem(nome, ident)
        self.formulario.addRow(t("ui.rota.base"), linha)
        alinhar_formularios(self.formulario)
        coluna.addWidget(moldura)
        self.sem_base = rotulo_longo(t("ui.rota.sem_base") if not bases else "")
        coluna.addWidget(self.sem_base)
        coluna.addWidget(rotulo_longo(t("ui.rota.nota_base")))
        moldura_nos = QGroupBox(t("ui.rota.grupo.nos"))
        caixa_nos = QVBoxLayout(moldura_nos)
        self.nos = TabelaNos(t)
        self.nos.ao_importar = self._importar_dialogo
        caixa_nos.addWidget(self.nos)
        caixa_nos.addWidget(rotulo_longo(t("ui.rota.nota_nos")))
        coluna.addWidget(moldura_nos)
        self.botao_calcular = QPushButton(t("ui.ero.calcular"))
        coluna.addWidget(self.botao_calcular, 0, Qt.AlignmentFlag.AlignLeft)
        self.tabela = self._montar_tabela_resultado()
        celulas.instalar_copia(self.tabela, self.t)
        coluna.addWidget(self.tabela)
        self.situacao = rotulo_longo("")
        coluna.addWidget(self.situacao)
        coluna.addWidget(rotulo_longo(t("des.nota.rota_deflexao")))
        coluna.addWidget(rotulo_longo(t("des.nota.rota_um_estado")))
        coluna.addWidget(rotulo_longo(t("ui.ero.nota_precisao")))
        coluna.addStretch(1)
        self.definir_conteudo(pagina)
        self.preencher(entradas if entradas is not None else {"linha": LINHAS[0], "nos": list(NOS_INICIAIS)},
                       base_id)
        self.botao_calcular.clicked.connect(self.calcular)

    # ---- montagem -------------------------------------------------------------------------------
    def _montar_tabela_resultado(self) -> QTableWidget:
        t = self.t
        tabela = QTableWidget(0, 1 + len(SAIDAS))
        tabela.setHorizontalHeaderLabels([t("ui.rota.col.item")]
                                         + [f"{t('res.' + s)} [{unidade(u, t)}]" for s, u in SAIDAS])
        tabela.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        tabela.horizontalHeader().setStretchLastSection(True)
        sem_quebra(tabela, range(1 + len(SAIDAS)))
        altura = (tabela.horizontalHeader().sizeHint().height()
                  + LINHAS_RESULTADO_MINIMAS * tabela.verticalHeader().defaultSectionSize() + 2 * tabela.frameWidth())
        tabela.setMinimumHeight(altura)
        return tabela

    # ---- a tela ↔ as entradas -------------------------------------------------------------------
    def preencher(self, entradas: dict, base_id: str | None) -> None:
        """As entradas guardadas da rota (core.geometria.rota.CHAVES_ROTA) e a base."""
        indice = self.linha.findData(entradas["linha"])
        if indice >= 0:
            self.linha.setCurrentIndex(indice)
        self.nos.definir(entradas["nos"])
        indice = self.base.findData(base_id) if base_id is not None else -1
        self.base.setCurrentIndex(indice if indice >= 0 else (0 if self.base.count() else -1))

    def ler(self) -> dict:
        """As entradas como a análise as guarda; ErroEntrada se uma célula da tabela não é um número."""
        return {"linha": self.linha.currentData(), "nos": self.nos.ler()}

    def recusa(self) -> str:
        """O OK com uma rota que a análise não lê (uma célula que não é número, um componente fora do lugar)."""
        try:
            validar(self.ler())
        except ErroEntrada as erro:
            return texto_nao_guardado(erro, self.t)
        return ""

    def base_id(self) -> str | None:
        ident = self.base.currentData()
        return ident if isinstance(ident, str) else None

    # ---- o CSV ----------------------------------------------------------------------------------
    def _escolher_csv(self) -> Path | None:
        """A pergunta do arquivo (isolada para as réguas). None = cancelou."""
        caminho, _ = QFileDialog.getOpenFileName(self, self.t("ui.rota.importar_titulo"), "",
                                                 self.t("ui.rota.filtro_csv"))
        return Path(caminho) if caminho else None

    def _importar_dialogo(self) -> None:
        caminho = self._escolher_csv()
        if caminho is not None:
            self.importar_csv(caminho)

    def importar_csv(self, caminho: Path) -> bool:
        """Os nós do arquivo entram na tabela no lugar dos atuais; um arquivo recusado não muda a tabela."""
        try:
            texto = caminho.read_text(encoding="utf-8")
            nos = ler_csv(texto)
        except (OSError, UnicodeDecodeError) as erro:
            self.situacao.setText(self.t("ui.rota.csv_ilegivel", caminho=str(caminho), erro=str(erro)))
            return False
        except ErroEntrada as erro:
            self.erro = erro
            self.situacao.setText(texto_erro(erro, self.t))
            return False
        self.nos.definir(nos)
        self.situacao.setText(self.t("ui.rota.csv_lido", n=len(nos), caminho=str(caminho)))
        return True

    # ---- o cálculo ------------------------------------------------------------------------------
    def calcular(self) -> None:
        self.tabela.setRowCount(0)
        self.calculo = None
        try:
            entradas = self.ler()
        except ErroEntrada as erro:
            self.erro = erro
            self.situacao.setText(texto_erro(erro, self.t))
            if self.ao_erro is not None:
                self.ao_erro()
            return
        if self.calcular_fn is None:
            return
        self.calculo = calculo = self.calcular_fn(entradas, self.base_id())
        if calculo.erro is not None:
            self.erro = calculo.erro
            self.situacao.setText(texto_erro(calculo.erro, self.t))
            return
        self.erro = None
        self.mostrar(calculo)

    def mostrar(self, calculo: Calculo) -> None:
        t = self.t
        res = calculo.resultado
        self.tabela.setRowCount(len(res.itens))
        for i, calculado in enumerate(res.itens):
            self.tabela.setItem(i, 0, celulas.celula(nome_item_rota(calculado.item, t)))
            for j, (saida, _u) in enumerate(SAIDAS, start=1):
                valor = getattr(calculado.resultado, saida)
                self.tabela.setItem(i, j, celulas.celula("") if valor is None else celulas.celula_numero(valor, t))
        for j in range(len(SAIDAS)):  # o nome e as saídas inteiros; a última coluna fica com a sobra
            self.tabela.setColumnWidth(j, largura_coluna(self.tabela, j))
        celulas.dica_exata(self.situacao, celulas.juntar(linhas_situacao(calculo, celulas.TradutorDuplo(t))))


def linhas_situacao(calculo: Calculo, t: Tradutor) -> list[str]:
    """O resumo do cálculo da rota: o componente de maior perda anual (ou «perda zero», sem areia) e os avisos."""
    res = calculo.resultado
    pior = res.pior
    linhas = []
    if pior is not None and pior.resultado.e_ly_mm_ano > 0.0:
        linhas.append(t("ui.rota.pior", item=nome_item_rota(pior.item, t), valor=pior.resultado.e_ly_mm_ano))
    elif pior is not None:
        linhas.append(t("ui.rota.zero"))
    n = len(calculo.avisos)
    linhas.append(t("ui.ero.n_avisos", n=n) if n else t("ui.ero.sem_avisos"))
    return linhas
