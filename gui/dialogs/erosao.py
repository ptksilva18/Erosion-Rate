"""A janela do cálculo de erosão (Tools → Erosion calculation…): as entradas de um Caso em quatro abas
(Componente · Fluido · Areia · Resultados) e o botão Calcular.

Herda JanelaAcessivel (as regras A–I de docs/ARQUITETURA.md): cada aba rola sozinha, OK/Cancel fixos no pé,
formulários em molduras alinhados entre si (alinhar_formularios), textos longos com rotulo_longo. A conta é do
domínio (core.analises, core.dnv.executor); aqui só se lê a tela, chama-se o domínio e mostra-se o resultado.

A janela edita UMA análise de erosão do projeto (D-2026-12-18-5): nasce com o caso guardado nela. O Calcular entrega o
caso à janela principal (`calcular_fn`), que faz a conta, guarda o caso na análise e manda os avisos ao painel Messages;
esta janela diz quantos são. O OK só devolve o caso. O motivo de uma entrada recusada fica em `erro`, e `ao_erro` o leva
ao painel.

O material do usuário (D-2026-12-21-7) tem moldura própria, que só aparece com ele escolhido, num componente cuja equação
usa os números dele: a densidade, a curva F(α), e o K e o n digitados ou os de uma análise de ensaio do projeto
(`ensaios`: o id e o nome de cada uma).
"""
from __future__ import annotations

from collections.abc import Callable

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QPushButton,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)

from core import analises as an
from core.dnv import agentes, areia, caso as modulo_caso, fator_geometria, materiais
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from core.dnv.resultado import Resultado
from gui.widgets import campos_erosao as ce
from gui.widgets import celulas
from gui.widgets.accessible_window import (
    JanelaAcessivel,
    alinhar_formularios,
    campo_escolha,
    campo_numerico,
    formulario,
    rotulo_longo,
)
from gui.widgets.caixa_numerica import CaixaNumerica
from gui.widgets.colunas import largura_coluna, sem_quebra
from gui.widgets.formatacao import linhas_intermediarios, linhas_saidas, texto_erro
from idiomas import Tradutor

CalcularErosao = Callable[[Caso, str | None], an.Calculo]   # (o caso da tela, o id do ensaio) → o cálculo
DIGITADOS, DO_ENSAIO = "digitados", "ensaio"                # de onde vêm o K e o n do material do usuário
# O tamanho em que a janela nasce, como fração da área útil da tela (a regra C′, D-2026-12-18-1): o print do dono
# (2026-12-18) mostra a janela com 1459 × 1091 px por fora numa área útil de 2560 × 1392 px (100 %).
FRACAO_INICIAL = (0.57, 0.784)
# A largura da fração presa à proporção do mesmo print, 1459 : 1091 (a regra C″, D-2026-12-18-4): o dono viu a
# janela nascer esticada (~2910 px de largura) quando o sistema entregou uma área útil de ~5120 px — dois monitores
# lado a lado como uma tela só. Na área útil do print (2560 × 1392) a proporção não muda nada: 1091 × 1459 // 1091.
PROPORCAO_MAXIMA = (1459, 1091)


def calcular_solta(caso: Caso, _ensaio: str | None = None) -> an.Calculo:
    """A conta de um caso fora de um projeto (a janela aberta sem a janela principal)."""
    return an.calcular(an.nova(an.TIPO_EROSAO, caso.para_dict()), 1, {}, {})


class JanelaErosao(JanelaAcessivel):
    def __init__(self, t: Tradutor, caso: Caso | None = None, ensaio_id: str | None = None,
                 ensaios: list[tuple[str, str]] | None = None, parent: QWidget | None = None) -> None:
        super().__init__(t("ui.ero.titulo"), parent, fracao_inicial=FRACAO_INICIAL,
                         proporcao_maxima=PROPORCAO_MAXIMA)
        self.t = t
        self.ensaios = list(ensaios or [])
        self.calcular_fn: CalcularErosao = calcular_solta
        self.ao_erro: Callable[[], None] | None = None
        self.caixas: dict[str, CaixaNumerica] = {}
        self.marcas: dict[str, QCheckBox] = {}
        self.linhas: dict[str, QWidget] = {}
        self.formularios: list[QFormLayout] = []
        self.resultado: Resultado | None = None
        self.erro: ErroEntrada | None = None  # o motivo da última entrada recusada (vai ao painel Messages)
        self.id_analise: str | None = None  # a análise do projeto que esta janela edita (None = ainda nenhuma)
        self._form_de: dict[str, QFormLayout] = {}
        self._montar_componente()
        self._montar_fluido()
        self._montar_areia()
        self._montar_resultados()
        alinhar_formularios(*self.formularios)
        self.preencher(caso or Caso(), ensaio_id)
        for combo in (self.componente, self.material, self.mat_fonte, self.arranjo, self.modo, self.unidade_areia):
            combo.currentIndexChanged.connect(self._atualizar_visibilidade)

    # ---- montagem -------------------------------------------------------------------------------
    def _nova_moldura(self, titulo: str, coluna: QVBoxLayout) -> QFormLayout:
        """Uma moldura (QGroupBox) com o formulário padrão. (Não confundir com JanelaAcessivel._moldura, a
        borda da janela.)"""
        moldura = QGroupBox(self.t(titulo))
        form = formulario()
        moldura.setLayout(form)
        coluna.addWidget(moldura)
        self.formularios.append(form)
        return form

    def _escolha(self, form: QFormLayout, rotulo: str, prefixo: str, chaves: tuple[str, ...]) -> QComboBox:
        linha, caixa = campo_escolha([])
        for chave in chaves:
            caixa.addItem(self.t(prefixo + chave), chave)
        form.addRow(self.t(rotulo), linha)
        return caixa

    def _numerico(self, form: QFormLayout, nome: str) -> None:
        spec = ce.CAMPOS[nome]
        linha, caixa = campo_numerico(0.0, spec.unidade or " ", decimais=spec.decimais, minimo=spec.minimo,
                                      maximo=spec.maximo, rotulo=spec.rotulo, t=self.t)
        if spec.opcional:
            marca = QCheckBox(self.t("ui.ero.informado"))
            marca.toggled.connect(caixa.setEnabled)
            linha.layout().insertWidget(linha.layout().count() - 1, marca)
            self.marcas[nome] = marca
        form.addRow(self.t(spec.rotulo), linha)
        if nome in ce.PASSOS:
            caixa.setSingleStep(ce.PASSOS[nome])
        self.caixas[nome] = caixa
        self.linhas[nome] = linha
        self._form_de[nome] = form

    def _montar_componente(self) -> None:
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        form = self._nova_moldura("ui.ero.grupo.componente", coluna)
        self.componente = self._escolha(form, "ui.campo.componente", "componente.", modulo_caso.COMPONENTES)
        self.material = self._escolha(form, "ui.campo.material", "material.", (*materiais.CHAVES, materiais.USUARIO))
        self.agente = self._escolha(form, "ui.campo.agente", "agente.", agentes.CHAVES)
        self.arranjo = self._escolha(form, "ui.campo.arranjo", "arranjo.", fator_geometria.CHAVES)
        self._numerico(form, "gf_valor")
        self.form_componente = form
        self._montar_material(coluna)
        geo = self._nova_moldura("ui.ero.grupo.geometria", coluna)
        for nome in ("d", "r", "d2", "alfa_reducao", "alfa_solda", "h_solda", "alfa_sonda", "mbr", "gf_carcaca",
                     "t_fita_mm", "fracao_toleravel", "r_galeria", "folga", "h_galeria"):
            self._numerico(geo, nome)
        self.f_conservador = QCheckBox(self.t("ui.campo.f_conservador"))
        geo.addRow("", self.f_conservador)
        self.form_geometria = geo
        coluna.addStretch(1)
        self.adicionar_aba(pagina, self.t("ui.ero.aba.componente"))

    def _montar_material(self, coluna: QVBoxLayout) -> None:
        """A moldura do material do usuário: o K e o n (digitados, ou os de uma análise de ensaio), a densidade e a
        curva F(α). Sem análise de ensaio no projeto, a escolha dela fica apagada e o diz."""
        form = self._nova_moldura("material.usuario", coluna)
        self.mat_fonte = self._escolha(form, "ui.campo.mat_fonte", "ui.ero.mat_fonte.", (DIGITADOS, DO_ENSAIO))
        linha, self.mat_ensaio = campo_escolha([])
        for ident, nome in self.ensaios:
            self.mat_ensaio.addItem(nome, ident)
        if not self.ensaios:
            self.mat_ensaio.addItem(self.t("ui.ero.mat_sem_ensaio"), None)
            self.mat_ensaio.setEnabled(False)
        form.addRow(self.t("ui.campo.mat_ensaio"), linha)
        for nome in ce.MATERIAL_USUARIO:
            self._numerico(form, nome)
        self.mat_ductilidade = self._escolha(form, "ui.campo.mat_ductilidade", "ui.ero.ductilidade.",
                                             modulo_caso.DUCTILIDADES)
        self.form_material = form
        self.moldura_material = form.parentWidget()
        nota = rotulo_longo(self.t("ui.ero.mat_nota"))
        form.addRow(nota)

    def _montar_fluido(self) -> None:
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        form = self._nova_moldura("ui.ero.grupo.modo", coluna)
        self.modo = self._escolha(form, "ui.campo.modo_fluido", "modo.", modulo_caso.MODOS_FLUIDO)
        fases = self._nova_moldura("ui.ero.grupo.fases", coluna)
        for nome in ce.FASES:
            self._numerico(fases, nome)
        self.moldura_fases = fases.parentWidget()
        bo = self._nova_moldura("ui.ero.grupo.black_oil", coluna)
        for nome in ce.BLACK_OIL:
            self._numerico(bo, nome)
        self.moldura_black_oil = bo.parentWidget()
        coluna.addStretch(1)
        self.adicionar_aba(pagina, self.t("ui.ero.aba.fluido"))

    def _montar_areia(self) -> None:
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        part = self._nova_moldura("ui.ero.grupo.particula", coluna)
        self._numerico(part, "d_p_um")
        self._numerico(part, "rho_p")
        carga = self._nova_moldura("ui.ero.grupo.carga", coluna)
        self.unidade_areia = self._escolha(carga, "ui.campo.unidade_areia", "unidade.", areia.CHAVES)
        self._numerico(carga, "carga_areia")
        self._numerico(carga, "massa_total_ton")
        self.rotulo_unidade_carga = self.linhas["carga_areia"].findChild(QLabel)
        coluna.addStretch(1)
        self.adicionar_aba(pagina, self.t("ui.ero.aba.areia"))

    def _montar_resultados(self) -> None:
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        self.botao_calcular = QPushButton(self.t("ui.ero.calcular"))
        coluna.addWidget(self.botao_calcular, 0, Qt.AlignmentFlag.AlignLeft)
        self.tabela = QTableWidget(0, 2)
        self.tabela.setHorizontalHeaderLabels([self.t("ui.resultados.grandeza"), self.t("ui.resultados.valor")])
        self.tabela.horizontalHeader().setStretchLastSection(True)
        sem_quebra(self.tabela, (0,))  # o nome da grandeza inteiro (BUGS.md §11); o valor fica com a sobra
        self.tabela.setMinimumHeight(220)  # o mínimo FUNCIONAL (regra H)
        celulas.instalar_copia(self.tabela, self.t)
        coluna.addWidget(self.tabela, 1)
        self.situacao = rotulo_longo("")
        coluna.addWidget(self.situacao)
        coluna.addWidget(rotulo_longo(self.t("ui.ero.nota_precisao")))
        self.botao_calcular.clicked.connect(self.calcular)
        self.adicionar_aba(pagina, self.t("ui.ero.aba.resultados"))

    # ---- a tela ↔ o Caso ----------------------------------------------------------------------
    @staticmethod
    def _escolher(combo: QComboBox, chave: str) -> None:
        indice = combo.findData(chave)
        if indice >= 0:
            combo.setCurrentIndex(indice)

    def preencher(self, caso: Caso, ensaio_id: str | None = None) -> None:
        """O caso na tela; `ensaio_id`: a análise de ensaio de que o material dele tira o K e o n."""
        self._escolher(self.componente, caso.componente)
        self._escolher(self.material, caso.material)
        self._escolher(self.mat_fonte, DO_ENSAIO if caso.mat_do_ensaio else DIGITADOS)
        self._escolher(self.mat_ductilidade, caso.mat_ductilidade)
        if ensaio_id is not None:
            self._escolher(self.mat_ensaio, ensaio_id)
        self._escolher(self.agente, caso.agente)
        self._escolher(self.arranjo, caso.arranjo)
        self._escolher(self.modo, caso.modo_fluido)
        self._escolher(self.unidade_areia, caso.unidade_areia)
        for nome, caixa in self.caixas.items():
            valor = getattr(caso, nome)
            if nome in self.marcas:
                self.marcas[nome].setChecked(valor is not None)
                caixa.setEnabled(valor is not None)
            if valor is not None:
                caixa.setValue(float(valor))
        if caso.gf_valor is None:
            self.caixas["gf_valor"].setValue(fator_geometria.FORA_DO_PLANO_PADRAO)
        # o número do material que o caso não traz fica apagado, com o do aço como ponto de partida; ele só entra na conta
        # com a marca «informado», que é do usuário
        aco = materiais.material(materiais.PADRAO)
        for nome, inicial in (("mat_k", aco.k), ("mat_n", aco.n), ("mat_rho_t", aco.rho_t)):
            if getattr(caso, nome) is None:
                self.caixas[nome].setValue(inicial)
        self.f_conservador.setChecked(caso.f_conservador)
        self._atualizar_visibilidade()

    def ler_caso(self) -> Caso:
        """O caso da tela; ErroEntrada se uma caixa em uso tem um texto recusado (a regra I da JanelaAcessivel)."""
        valores: dict[str, object] = {
            "componente": self.componente.currentData(), "material": self.material.currentData(),
            "agente": self.agente.currentData(), "arranjo": self.arranjo.currentData(),
            "modo_fluido": self.modo.currentData(), "unidade_areia": self.unidade_areia.currentData(),
            "f_conservador": self.f_conservador.isChecked(),
        }
        for nome, caixa in self.caixas.items():
            if nome in self.marcas and not self.marcas[nome].isChecked():
                valores[nome] = None
            else:
                valores[nome] = self.valor(caixa)
        if valores["arranjo"] not in ce.GF_COM_VALOR:
            valores["gf_valor"] = None
        if valores["material"] == materiais.USUARIO:
            valores["mat_ductilidade"] = self.mat_ductilidade.currentData()
            valores["mat_do_ensaio"] = self.mat_fonte.currentData() == DO_ENSAIO
            if valores["mat_do_ensaio"]:   # o K e o n são os do ensaio, e a cadeia os põe no cálculo
                valores["mat_k"] = valores["mat_n"] = None
        else:
            valores.update(dict.fromkeys(ce.MATERIAL_USUARIO))
        return Caso.de_dict(valores)

    def ensaio_id(self) -> str | None:
        """A análise de ensaio escolhida, se o K e o n do material vêm de uma; None nos outros casos."""
        do_ensaio = (self.material.currentData() == materiais.USUARIO and self.mat_fonte.currentData() == DO_ENSAIO)
        ident = self.mat_ensaio.currentData() if do_ensaio else None
        return ident if isinstance(ident, str) else None

    # ---- visibilidade ---------------------------------------------------------------------------
    def _atualizar_visibilidade(self) -> None:
        comp = self.componente.currentData()
        usados = set(ce.GEOMETRIA[comp])
        for nome in ("d", "r", "d2", "alfa_reducao", "alfa_solda", "h_solda", "alfa_sonda", "mbr", "gf_carcaca",
                     "t_fita_mm", "fracao_toleravel", "r_galeria", "folga", "h_galeria"):
            self.form_geometria.setRowVisible(self.linhas[nome], nome in usados)
        self.form_geometria.setRowVisible(self.f_conservador, "f_conservador" in usados)
        rotulo_d = self.form_geometria.labelForField(self.linhas["d"])
        if isinstance(rotulo_d, QLabel):
            chave_d = ce.ROTULO_D.get(comp, "ui.campo.d")
            rotulo_d.setText(self.t(chave_d))
            self.caixas["d"].rotulo = chave_d   # a mensagem de um D recusado diz o nome que a tela mostra
        # o material aparece em todo componente: onde a equação não o usa, um que não é aço dá um aviso (D-2026-12-22-1)
        self.moldura_material.setVisible(comp in ce.USA_MATERIAL and self.material.currentData() == materiais.USUARIO)
        do_ensaio = self.mat_fonte.currentData() == DO_ENSAIO
        self.form_material.setRowVisible(self.mat_ensaio.parentWidget(), do_ensaio)
        for nome in ("mat_k", "mat_n"):
            self.form_material.setRowVisible(self.linhas[nome], not do_ensaio)
        self.form_componente.setRowVisible(self.arranjo.parentWidget(), comp in ce.USA_GF)
        self.form_componente.setRowVisible(self.linhas["gf_valor"], comp in ce.USA_GF
                                           and self.arranjo.currentData() in ce.GF_COM_VALOR)
        modo = self.modo.currentData()
        self.moldura_fases.setVisible(modo != "black_oil")
        form_fases = self._form_de["v_ls"]
        for nome in ce.FASES:
            form_fases.setRowVisible(self.linhas[nome], nome in ce.POR_MODO[modo])
        self.moldura_black_oil.setVisible(modo == "black_oil")
        if self.rotulo_unidade_carga is not None:
            self.rotulo_unidade_carga.setText(self.t("unidade." + self.unidade_areia.currentData()))

    # ---- o cálculo ------------------------------------------------------------------------------
    def calcular(self) -> None:
        self.tabela.setRowCount(0)
        try:
            calculo = self.calcular_fn(self.ler_caso(), self.ensaio_id())
            if calculo.erro is not None:
                raise calculo.erro
        except ErroEntrada as erro:
            self.resultado = None
            self.erro = erro
            self.situacao.setText(texto_erro(erro, self.t))
            if self.ao_erro is not None:
                self.ao_erro()
            return
        self.resultado = res = calculo.resultado
        self.erro = None
        linhas = linhas_saidas(res, self.t) + linhas_intermediarios(res, self.t)
        self.tabela.setRowCount(len(linhas))
        for i, (nome, valor) in enumerate(linhas):
            self.tabela.setItem(i, 0, celulas.celula(nome))
            self.tabela.setItem(i, 1, celulas.celula_numero(valor, self.t))
        self.tabela.setColumnWidth(0, largura_coluna(self.tabela, 0))
        n = len(res.avisos)
        self.situacao.setText(self.t("ui.ero.n_avisos", n=n) if n else self.t("ui.ero.sem_avisos"))
