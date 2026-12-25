"""A janela dos DADOS DE UMA CAMADA do duto flexível, aberta da tabela das camadas do riser (gui/dialogs/riser.py): os campos da forma dela
(core/geometria/camadas/dados.py) e, embaixo, as contas que já se podem fazer com eles, refeitas a cada tecla.

NENHUM VALOR É SUGERIDO: um campo em branco, ou uma escolha em «não informado», é um dado que falta, e a camada guarda-se assim mesmo. O que se recusa
são os dados que não batem entre si (core/geometria/camadas/medidas.py): o motivo aparece nas contas, e o OK não os guarda. Sem o diâmetro da camada,
que é o da análise de erosão de base mais as camadas de dentro, só se conferem os campos um a um.

Um tipo de camada que se faz de duas formas (uma fita ou uma capa extrudada) tem a escolha da forma por cima dos campos. O que se digitou numa fica lá
enquanto a janela está aberta; guardam-se os da que está à vista.
"""
from __future__ import annotations

from typing import Any

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QComboBox, QFormLayout, QGroupBox, QLineEdit, QPushButton, QTableWidgetItem, QVBoxLayout, QWidget

from core.dnv.avisos import ErroEntrada
from core.geometria.camadas import dados as dc
from core.geometria.camadas import medidas
from core.geometria.camadas.dados import Campo
from core.geometria.camadas.numeros import numeros
from core.geometria.rota_csv import ler_numero
from gui.widgets import celulas, texto_camadas
from gui.widgets.accessible_window import CaixaEscolha, JanelaAcessivel, alinhar_formularios, campo_escolha, campo_texto, formulario, rotulo_longo
from gui.widgets.colunas import largura_coluna, sem_quebra
from gui.widgets.formatacao import texto_motivo, texto_nao_guardado
from gui.widgets.tabela_pontos import TabelaComBotoes, altura_minima
from idiomas import Tradutor


def _nome(t: Tradutor, classe: type, chave: str) -> str:
    texto = t("param." + dc.param(classe, chave))
    return texto[0].upper() + texto[1:]


def _numero(texto: str, classe: type, campo: Campo) -> float | int | None:
    """O que se digitou num campo; None em branco. Um inteiro digitado com casas decimais segue como está, e `dados.validar` o recusa."""
    if not texto.strip():
        return None
    valor = ler_numero(texto)
    if valor is None:
        raise ErroEntrada("erro.camada.texto", param=dc.param(classe, campo.chave), texto=texto)
    return int(valor) if campo.especie == dc.INTEIRO and valor.is_integer() else valor


def _texto(valor: float | int | str | None) -> str:
    return "" if valor is None else valor if isinstance(valor, str) else repr(valor)


def _escolher(caixa: QComboBox, valor: str | None) -> None:
    caixa.setCurrentIndex(0 if valor is None else caixa.findData(valor))


def _preencher(caixa: QComboBox, campo: Campo, t: Tradutor) -> None:
    caixa.addItem(t("ui.camada.nao_informado"), None)
    for opcao in campo.opcoes:
        caixa.addItem(t("ui.camada.opcao." + opcao), opcao)


class TabelaPartes(TabelaComBotoes):
    """As subcamadas de uma capa ou os plies de uma camada de fitas, de dentro para fora."""

    def __init__(self, classe: type, nome: str, t: Tradutor, parent: QWidget | None = None) -> None:
        self.classe, self.campos, self.t = classe, dc.CAMPOS[classe], t
        super().__init__(len(self.campos), False, parent)
        sem_quebra(self.tabela, range(len(self.campos)))
        self.tabela.setHorizontalHeaderLabels([_nome(t, classe, c.chave) + (f" [{c.especie}]" if c.especie in (dc.MM, dc.GRAUS) else "") for c in self.campos])
        for botao, qual in ((self.botao_adicionar, "adicionar"), (self.botao_inserir, "inserir"), (self.botao_remover, "remover")):
            botao.setText(t(f"ui.camada.{qual}.{nome}"))
        self.ao_mudar = lambda: None
        self._medir()

    def _montar_linha(self, linha: int, dado: dict | None) -> None:
        self.tabela.insertRow(linha)
        for coluna, campo in enumerate(self.campos):
            valor = None if dado is None else dado[campo.chave]
            if campo.especie == dc.OPCAO:
                caixa = CaixaEscolha()
                _preencher(caixa, campo, self.t)
                _escolher(caixa, valor)
                caixa.currentIndexChanged.connect(lambda _i: self.ao_mudar())
                self.tabela.setCellWidget(linha, coluna, caixa)
            else:
                self.tabela.setItem(linha, coluna, QTableWidgetItem(_texto(valor)))

    def _medir(self) -> None:
        for coluna, campo in enumerate(self.campos):
            largura = largura_coluna(self.tabela, coluna)
            if campo.especie == dc.OPCAO:
                caixas = [self.tabela.cellWidget(linha, coluna) for linha in range(self.tabela.rowCount())]
                largura = max([largura] + [c.sizeHint().width() for c in caixas if c is not None])
            self.tabela.setColumnWidth(coluna, largura)
        self.tabela.setMinimumHeight(altura_minima(self.tabela))
        self.ao_mudar()

    def ler(self) -> list[dict[str, Any]]:
        saida = []
        for linha in range(self.tabela.rowCount()):
            parte: dict[str, Any] = {}
            for coluna, campo in enumerate(self.campos):
                if campo.especie == dc.OPCAO:
                    parte[campo.chave] = self.tabela.cellWidget(linha, coluna).currentData()
                    continue
                texto = self.tabela.item(linha, coluna).text()
                parte[campo.chave] = texto if campo.especie == dc.TEXTO else _numero(texto, self.classe, campo)
            saida.append(parte)
        return saida


class PaginaDaForma(QWidget):
    """Os campos de uma forma e, quando ela as tem, a tabela das partes."""

    def __init__(self, forma: str, t: Tradutor, ao_mudar: Any) -> None:
        super().__init__()
        self.forma, self.classe, self.t = forma, dc.FORMAS[forma], t
        self.campos: dict[str, QLineEdit | QComboBox] = {}
        self.partes: TabelaPartes | None = None
        coluna = QVBoxLayout(self)
        coluna.setContentsMargins(0, 0, 0, 0)
        self.form: QFormLayout = formulario()
        coluna.addLayout(self.form)
        for campo in dc.CAMPOS[self.classe]:
            self.campos[campo.chave] = self._campo(campo, ao_mudar)
        if self.classe in dc.PARTES:
            nome, classe = dc.PARTES[self.classe]
            self.partes = TabelaPartes(classe, nome, t)
            self.partes.ao_mudar = ao_mudar
            coluna.addWidget(self.partes, 1)
        coluna.addWidget(rotulo_longo(t("ui.camada.nota." + forma)))

    def _campo(self, campo: Campo, ao_mudar: Any) -> QLineEdit | QComboBox:
        if campo.especie == dc.OPCAO:
            linha, caixa = campo_escolha([])
            _preencher(caixa, campo, self.t)
            caixa.currentIndexChanged.connect(lambda _i: ao_mudar())
        elif campo.especie == dc.TEXTO:
            linha = caixa = QLineEdit()
            caixa.setMaxLength(dc.TEXTO_MAXIMO)
            caixa.textChanged.connect(lambda _texto: ao_mudar())
        else:
            linha, caixa = campo_texto(campo.especie if campo.especie in (dc.MM, dc.GRAUS) else "")
            caixa.textChanged.connect(lambda _texto: ao_mudar())
        self.form.addRow(_nome(self.t, self.classe, campo.chave) + ":", linha)
        return caixa

    def preencher(self, bruto: dict[str, Any] | None) -> None:
        """Os dados guardados; None deixa tudo em branco."""
        for campo in dc.CAMPOS[self.classe]:
            caixa, valor = self.campos[campo.chave], None if bruto is None else bruto[campo.chave]
            if isinstance(caixa, QLineEdit):
                caixa.setText(_texto(valor))
            else:
                _escolher(caixa, valor)
        if self.partes is not None:
            self.partes.definir([] if bruto is None else bruto[dc.PARTES[self.classe][0]])

    def ler(self) -> dict[str, Any] | None:
        """Como o projeto os guarda; None com tudo em branco."""
        bruto: dict[str, Any] = {}
        for campo in dc.CAMPOS[self.classe]:
            caixa = self.campos[campo.chave]
            if isinstance(caixa, QComboBox):
                bruto[campo.chave] = caixa.currentData()
            else:
                bruto[campo.chave] = caixa.text() if campo.especie == dc.TEXTO else _numero(caixa.text(), self.classe, campo)
        if self.partes is not None:
            bruto[dc.PARTES[self.classe][0]] = self.partes.ler()
        return {"forma": self.forma, **bruto} if any(valor is not None and valor != "" and valor != [] for valor in bruto.values()) else None


class JanelaCamada(JanelaAcessivel):
    """`dentro` e `espessura` [mm]: o diâmetro interno e a espessura da camada; None quando ainda não se sabem."""

    def __init__(self, t: Tradutor, tipo: str, numero: int, dentro: float | None, espessura: float | None, bruto: dict[str, Any] | None = None,
                 parent: QWidget | None = None) -> None:
        super().__init__(t("ui.camada.titulo", n=numero, nome=t("camada." + tipo)), parent)
        self.t, self.tipo, self.numero, self.dentro, self.espessura = t, tipo, numero, dentro, espessura
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        moldura = QGroupBox(t("ui.camada.grupo.dados"))
        dentro_da_moldura = QVBoxLayout(moldura)
        self.form_forma: QFormLayout = formulario()
        linha, self.forma = campo_escolha([])
        for forma in dc.FORMAS_DO_TIPO[tipo]:
            self.forma.addItem(t("ui.camada.forma." + forma), forma)
        self.form_forma.addRow(t("ui.camada.forma"), linha)
        dentro_da_moldura.addLayout(self.form_forma)
        self._pronta = False                                 # os campos mudam enquanto se montam
        self.paginas = {forma: PaginaDaForma(forma, t, self.atualizar) for forma in dc.FORMAS_DO_TIPO[tipo]}
        for uma in self.paginas.values():
            dentro_da_moldura.addWidget(uma)
        self.botao_apagar = QPushButton(t("ui.camada.apagar"))
        dentro_da_moldura.addWidget(self.botao_apagar, 0, Qt.AlignmentFlag.AlignLeft)
        coluna.addWidget(moldura)
        moldura_contas = QGroupBox(t("ui.camada.grupo.contas"))
        self.contas = rotulo_longo("")
        QVBoxLayout(moldura_contas).addWidget(self.contas)
        coluna.addWidget(moldura_contas)
        coluna.addStretch(1)
        alinhar_formularios(self.form_forma, *(uma.form for uma in self.paginas.values()))
        self.definir_conteudo(pagina)
        self.forma.currentIndexChanged.connect(lambda _i: self._mostrar_forma())
        self.botao_apagar.clicked.connect(self.apagar)
        if bruto is not None and bruto["forma"] in self.paginas:
            self.forma.setCurrentIndex(self.forma.findData(bruto["forma"]))
            self.paginas[bruto["forma"]].preencher(bruto)
        self._pronta = True
        self._mostrar_forma()

    @property
    def pagina(self) -> PaginaDaForma:
        return self.paginas[self.forma.currentData()]

    def _mostrar_forma(self) -> None:
        for forma, uma in self.paginas.items():
            uma.setVisible(forma == self.forma.currentData())
        self.atualizar()

    def apagar(self) -> None:
        """Os da forma à vista."""
        self.pagina.preencher(None)

    def ler(self) -> dict[str, Any] | None:
        """Os dados como a camada os guarda, None com tudo em branco; ErroEntrada quando um campo não se lê."""
        return self.pagina.ler()

    def _medida(self) -> medidas.Medida | None:
        """ErroEntrada quando os dados não batem; None quando não há diâmetro onde os conferir."""
        bruto = self.ler()
        lidos = None if bruto is None else dc.validar(self.tipo, bruto, self.numero)
        if self.dentro is None or self.espessura is None:
            return None
        return medidas.medir(lidos, self.dentro, self.espessura, self.numero)

    def atualizar(self) -> None:
        """As contas com o que está digitado, o que falta para as outras, ou por que os dados não batem."""
        if not self._pronta:
            return
        try:
            medida = self._medida()
        except ErroEntrada as erro:
            celulas.dica_exata(self.contas, texto_motivo(erro, celulas.TradutorDuplo(self.t)))
            return
        if medida is None:
            self.contas.setText(self.t("ui.camada.sem_diametro"))
            return
        linhas: list[str] = [texto_camadas.conta(n, self.t) for n in numeros(medida)] or [self.t("ui.camada.nada")]
        if medida.faltam:
            linhas.append(texto_camadas.faltam(medida, self.t))
        celulas.dica_exata(self.contas, celulas.juntar(linhas))

    def recusa(self) -> str:
        try:
            self._medida()
        except ErroEntrada as erro:
            return texto_nao_guardado(erro, self.t)
        return ""
