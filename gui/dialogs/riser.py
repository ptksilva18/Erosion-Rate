"""A janela do RISER flexível (Tools → New flexible riser analysis…, ou Edit inputs… numa análise de riser): a
análise de erosão do flexível que dá o caso (a «base»), o perfil — os pontos importados ou a catenária estática —, a
escolha do raio que entra na conta, as camadas da seção, o botão Calcular e o raio e a perda de cada ponto.

Herda JanelaAcessivel (as regras A–I de docs/ARQUITETURA.md): uma página só, que rola; OK/Cancel fixos no pé; os
campos em formulários com moldura; as tabelas com o mínimo funcional (regra H); os textos longos com rotulo_longo. A
conta é do domínio (core/dnv/riser.py, pelo registro core/analises.py): a janela lê a tela e entrega as entradas à
janela principal (`calcular_fn`), que guarda a análise, calcula (a base primeiro, se preciso) e devolve o cálculo.

Os números da catenária são TEXTO lido por core.geometria.rota_csv.ler_numero (o ponto decimal, nada adivinhado),
como as tabelas: uma caixa numérica de N casas arredondaria o valor digitado.

O raio da conta (D-2026-12-19-1, a escolha do dono): o MBR de projeto da base, salvo quando a caixa «usar o raio
local do perfil» está marcada.
"""
from __future__ import annotations

import math
from collections.abc import Callable
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)

from core.analises import Calculo
from core.dnv.avisos import ErroEntrada
from core.geometria.pontos_csv import ler_csv
from core.geometria.riser import FONTES, validar
from core.geometria.rota_csv import ler_numero
from core.geometria.secao_flexivel import FAMILIAS, pilha_tipica
from gui.dialogs.camada import JanelaCamada
from gui.widgets.accessible_window import (
    JanelaAcessivel,
    alinhar_formularios,
    campo_escolha,
    campo_texto,
    formulario,
    rotulo_longo,
)
from gui.widgets import celulas
from gui.widgets.colunas import largura_coluna, sem_quebra
from gui.widgets.formatacao import texto_erro, texto_nao_guardado, unidade
from gui.widgets.tabela_pontos import TabelaCamadas, TabelaPontos
from idiomas import Tradutor

CalcularRiser = Callable[[dict, str | None], Calculo]
LINHAS_RESULTADO_MINIMAS = 5   # o mínimo FUNCIONAL da tabela do resultado (regra H)
# a regra C′/C″: no tamanho natural (as tabelas vazias) a janela nascia estreita, e o resumo do cálculo trazia a barra
# vertical, que tirava largura e trazia a horizontal (captura da fase 4); a fração dá folga às quatro colunas em repr,
# e a proporção segura a largura numa área útil larga demais (dois monitores como uma tela só)
FRACAO_INICIAL = (0.4, 0.9)
PROPORCAO_MAXIMA = (4, 5)
CAMPOS_CATENARIA = (("h", "ui.riser.h", "m"), ("theta", "ui.riser.theta", "°"), ("passo", "ui.riser.passo", "m"))
SIMBOLOS = {"h": "h", "theta": "θ", "passo": "Δs"}
ENTRADAS_INICIAIS = {"fonte": "catenaria", "pontos": [], "h": None, "theta": None, "passo": None,
                     "r_do_perfil": False, "camadas": []}


class JanelaRiser(JanelaAcessivel):
    def __init__(self, t: Tradutor, entradas: dict | None = None, base_id: str | None = None,
                 bases: list[tuple[str, str]] | None = None, calcular_fn: CalcularRiser | None = None,
                 parent: QWidget | None = None, diametros: dict[str, float] | None = None) -> None:
        super().__init__(t("ui.riser.titulo"), parent, fracao_inicial=FRACAO_INICIAL,
                         proporcao_maxima=PROPORCAO_MAXIMA)
        self.t = t
        self.calcular_fn = calcular_fn
        self.diametros = diametros or {}
        self.janela_camada: JanelaCamada | None = None
        self.ao_erro: Callable[[], None] | None = None
        self.calculo: Calculo | None = None
        self.erro: ErroEntrada | None = None
        self.id_analise: str | None = None
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        # a base
        moldura = QGroupBox(t("ui.riser.grupo.base"))
        self.form_base: QFormLayout = formulario()
        moldura.setLayout(self.form_base)
        linha, self.base = campo_escolha([])
        for ident, nome in bases or []:
            self.base.addItem(nome, ident)
        self.form_base.addRow(t("ui.riser.base"), linha)
        coluna.addWidget(moldura)
        self.sem_base = rotulo_longo(t("ui.riser.sem_base") if not bases else "")
        coluna.addWidget(self.sem_base)
        coluna.addWidget(rotulo_longo(t("ui.riser.nota_base")))
        # o perfil
        moldura_perfil = QGroupBox(t("ui.riser.grupo.perfil"))
        caixa_perfil = QVBoxLayout(moldura_perfil)
        self.form_fonte: QFormLayout = formulario()
        linha, self.fonte = campo_escolha([])
        for chave in FONTES:
            self.fonte.addItem(t("ui.riser.fonte." + chave), chave)
        self.form_fonte.addRow(t("ui.riser.fonte"), linha)
        caixa_perfil.addLayout(self.form_fonte)
        self.pontos = TabelaPontos(t)
        self.pontos.ao_importar = self._importar_dialogo
        caixa_perfil.addWidget(self.pontos)
        self.nota_pontos = rotulo_longo(t("ui.riser.nota_pontos"))
        caixa_perfil.addWidget(self.nota_pontos)
        self.catenaria = QWidget()
        self.form_catenaria: QFormLayout = formulario()
        self.catenaria.setLayout(self.form_catenaria)
        self.campos: dict[str, QLineEdit] = {}
        for chave, rotulo, unid in CAMPOS_CATENARIA:
            linha, campo = campo_texto(unid)
            self.campos[chave] = campo
            self.form_catenaria.addRow(t(rotulo), linha)
        caixa_perfil.addWidget(self.catenaria)
        self.nota_catenaria = rotulo_longo(t("ui.riser.nota_catenaria"))
        caixa_perfil.addWidget(self.nota_catenaria)
        self.r_do_perfil = QCheckBox(t("ui.riser.r_do_perfil"))
        caixa_perfil.addWidget(self.r_do_perfil)
        caixa_perfil.addWidget(rotulo_longo(t("ui.riser.nota_r")))
        coluna.addWidget(moldura_perfil)
        # a seção
        moldura_secao = QGroupBox(t("ui.riser.grupo.secao"))
        caixa_secao = QVBoxLayout(moldura_secao)
        self.form_familia: QFormLayout = formulario()
        linha, self.familia = campo_escolha([])
        self.familia.addItem(t("ui.riser.familia.nenhuma"), None)
        for familia in FAMILIAS:
            self.familia.addItem(t("ui.riser.familia." + familia.lower()), familia)
        self.form_familia.addRow(t("ui.riser.familia"), linha)
        caixa_secao.addLayout(self.form_familia)
        # o botão numa linha só dele: ao lado da caixa, em português, a linha passava da largura e a página inteira
        # ganhava a barra horizontal (captura das camadas)
        self.botao_pilha = QPushButton(t("ui.riser.preencher_pilha"))
        caixa_secao.addWidget(self.botao_pilha, 0, Qt.AlignmentFlag.AlignLeft)
        caixa_secao.addWidget(rotulo_longo(t("ui.riser.nota_familia")))
        self.camadas = TabelaCamadas(t)
        self.camadas.diametro = lambda: self.diametros.get(self.base_id() or "")
        self.camadas.ao_abrir_dados = self.abrir_camada
        caixa_secao.addWidget(self.camadas)
        caixa_secao.addWidget(rotulo_longo(t("ui.riser.nota_secao")))
        coluna.addWidget(moldura_secao)
        alinhar_formularios(self.form_base, self.form_fonte, self.form_catenaria, self.form_familia)
        # o cálculo
        self.botao_calcular = QPushButton(t("ui.ero.calcular"))
        coluna.addWidget(self.botao_calcular, 0, Qt.AlignmentFlag.AlignLeft)
        self.tabela = self._montar_tabela_resultado()
        celulas.instalar_copia(self.tabela, self.t)
        coluna.addWidget(self.tabela, 1)   # a tabela do resultado fica com a sobra da altura (um ponto por linha)
        self.situacao = rotulo_longo("")
        coluna.addWidget(self.situacao)
        coluna.addWidget(rotulo_longo(t("ui.ero.nota_precisao")))
        self.definir_conteudo(pagina)
        self.fonte.currentIndexChanged.connect(lambda _i: self._visibilidade())
        self.familia.currentIndexChanged.connect(lambda _i: self._botao_pilha_ativo())
        modelo_camadas = self.camadas.tabela.model()
        modelo_camadas.rowsInserted.connect(lambda *_a: self._botao_pilha_ativo())
        modelo_camadas.rowsRemoved.connect(lambda *_a: self._botao_pilha_ativo())
        self.botao_pilha.clicked.connect(self.preencher_pilha)
        self.base.currentIndexChanged.connect(lambda _i: self.camadas.atualizar())
        self.preencher(entradas if entradas is not None else dict(ENTRADAS_INICIAIS), base_id)
        self.botao_calcular.clicked.connect(self.calcular)

    # ---- montagem -------------------------------------------------------------------------------
    def _montar_tabela_resultado(self) -> QTableWidget:
        t = self.t
        tabela = QTableWidget(0, 4)
        tabela.setHorizontalHeaderLabels([t("ui.riser.col.ponto"), t("ui.riser.col.s"), t("ui.riser.col.r"),
                                          f"{t('ui.riser.col.e_ly')} [{unidade('mm/ano', t)}]"])
        tabela.verticalHeader().setVisible(False)   # a coluna Ponto já numera as linhas
        tabela.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        tabela.horizontalHeader().setStretchLastSection(True)
        sem_quebra(tabela, range(4))
        tabela.setMinimumHeight(tabela.horizontalHeader().sizeHint().height()
                                + LINHAS_RESULTADO_MINIMAS * tabela.verticalHeader().defaultSectionSize()
                                + 2 * tabela.frameWidth())
        return tabela

    def _visibilidade(self) -> None:
        pontos = self.fonte.currentData() == "pontos"
        self.pontos.setVisible(pontos)
        self.nota_pontos.setVisible(pontos)
        self.catenaria.setVisible(not pontos)
        self.nota_catenaria.setVisible(not pontos)

    def _botao_pilha_ativo(self) -> None:
        """«Preencher camadas típicas» só com uma família escolhida e a tabela de camadas VAZIA: o botão nunca
        apaga nem troca uma camada que o usuário já deu."""
        self.botao_pilha.setEnabled(self.familia.currentData() is not None and self.camadas.tabela.rowCount() == 0)

    def preencher_pilha(self) -> None:
        """A pilha típica da família escolhida (core/geometria/secao_flexivel.py) na tabela vazia, as espessuras em
        branco para o usuário digitar; nada acontece se o botão não estaria ativo."""
        familia = self.familia.currentData()
        if familia is None or self.camadas.tabela.rowCount() != 0:
            return
        tipos = pilha_tipica(familia)
        self.camadas.definir_tipos(tipos)
        self.situacao.setText(self.t("ui.riser.pilha_preenchida", n=len(tipos), familia=familia))

    def abrir_camada(self, linha: int) -> None:
        """A janela dos dados da camada desta linha da tabela, por cima desta; o OK dela os põe na tabela."""
        dentro, espessura = self.camadas.lugar(linha)
        janela = JanelaCamada(self.t, self.camadas.caixa(linha).currentData(), linha + 1, dentro, espessura, self.camadas.dados(linha), self)
        janela.accepted.connect(lambda: self.camadas.por_dados(linha, janela.ler()))
        self.janela_camada = janela
        janela.open()

    # ---- a tela ↔ as entradas -------------------------------------------------------------------
    def preencher(self, entradas: dict, base_id: str | None) -> None:
        """As entradas guardadas do riser (core.geometria.riser.CHAVES) e a base."""
        self.fonte.setCurrentIndex(max(self.fonte.findData(entradas["fonte"]), 0))
        self.pontos.definir(entradas["pontos"])
        for chave, _rotulo, _u in CAMPOS_CATENARIA:
            valor = entradas[chave]
            self.campos[chave].setText("" if valor is None else repr(float(valor)))
        self.r_do_perfil.setChecked(bool(entradas["r_do_perfil"]))
        self.camadas.definir(entradas["camadas"])
        self.familia.setCurrentIndex(max(self.familia.findData(entradas.get("familia")), 0))
        self._botao_pilha_ativo()
        indice = self.base.findData(base_id) if base_id is not None else -1
        self.base.setCurrentIndex(indice if indice >= 0 else (0 if self.base.count() else -1))
        self._visibilidade()

    def ler(self) -> dict:
        """As entradas como a análise as guarda; ErroEntrada se uma célula ou um campo não é um número."""
        entradas: dict = {"fonte": self.fonte.currentData(), "pontos": self.pontos.ler()}
        for chave, _rotulo, _u in CAMPOS_CATENARIA:
            texto = self.campos[chave].text()
            if not texto.strip():
                entradas[chave] = None
                continue
            valor = ler_numero(texto)
            if valor is None:  # o símbolo do campo (o mesmo nas três línguas: a linha do Messages troca de língua)
                raise ErroEntrada("erro.riser.campo_texto", campo=SIMBOLOS[chave], texto=texto)
            entradas[chave] = valor
        entradas["r_do_perfil"] = self.r_do_perfil.isChecked()
        entradas["camadas"] = self.camadas.ler()
        familia = self.familia.currentData()
        if familia is not None:  # sem família, a chave nem vai (o arquivo de antes dela igual: core/geometria/riser.py)
            entradas["familia"] = familia
        return entradas

    def recusa(self) -> str:
        """O OK com um riser que a análise não lê (uma célula ou um campo que não é número, um perfil sem pontos)."""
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
        caminho, _ = QFileDialog.getOpenFileName(self, self.t("ui.riser.importar_titulo"), "",
                                                 self.t("ui.rota.filtro_csv"))
        return Path(caminho) if caminho else None

    def _importar_dialogo(self) -> None:
        caminho = self._escolher_csv()
        if caminho is not None:
            self.importar_csv(caminho)

    def importar_csv(self, caminho: Path) -> bool:
        """Os pontos do arquivo entram na tabela no lugar dos atuais; um arquivo recusado não muda a tabela."""
        try:
            pontos = ler_csv(caminho.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError) as erro:
            self.situacao.setText(self.t("ui.rota.csv_ilegivel", caminho=str(caminho), erro=str(erro)))
            return False
        except ErroEntrada as erro:
            self.erro = erro
            self.situacao.setText(texto_erro(erro, self.t))
            return False
        self.pontos.definir(pontos)
        self.situacao.setText(self.t("ui.riser.csv_lido", n=len(pontos), caminho=str(caminho)))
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
        res = calculo.resultado
        taxas = {c.ponto.numero: c.resultado.e_ly_mm_ano for c in res.pontos}
        pontos = res.perfil.pontos
        self.tabela.setRowCount(len(pontos))
        for i, p in enumerate(pontos):
            taxa = taxas.get(p.numero)
            t = self.t
            linha = (celulas.celula(str(p.numero)), celulas.celula_numero(p.s, t),
                     celulas.celula("") if p.r is None else (celulas.celula("∞", repr(p.r)) if math.isinf(p.r)
                                                             else celulas.celula_numero(p.r, t)),
                     celulas.celula("") if taxa is None else celulas.celula_numero(taxa, t))
            for j, celula in enumerate(linha):
                self.tabela.setItem(i, j, celula)
        for j in range(3):
            self.tabela.setColumnWidth(j, largura_coluna(self.tabela, j))
        celulas.dica_exata(self.situacao, celulas.juntar(linhas_situacao(calculo, celulas.TradutorDuplo(self.t))))


def linhas_situacao(calculo: Calculo, t: Tradutor) -> list[str]:
    """O resumo do cálculo do riser: o raio da conta, a perda que vale (e onde), e os avisos."""
    res = calculo.resultado
    linhas = []
    taxa = res.resultado.e_ly_mm_ano
    gov = res.governante
    if gov is None:
        linhas.append(t("ui.riser.resumo_mbr", taxa=taxa) if taxa is not None else t("ui.riser.resumo_sem_taxa"))
    else:
        linhas.append(t("ui.riser.resumo_local", taxa=taxa, ponto=gov.ponto.numero, s=gov.ponto.s, r=gov.ponto.r)
                      if taxa is not None else t("ui.riser.resumo_sem_taxa"))
    n = len(calculo.avisos)
    linhas.append(t("ui.ero.n_avisos", n=n) if n else t("ui.ero.sem_avisos"))
    return linhas
