"""A janela das EQUAÇÕES DO USUÁRIO de uma análise de CFD (Tools → CFD equations…): escreve-se cada uma com as variáveis do escoamento, da erosão e do
processo, e a janela diz logo se ela vale, em que unidade fica e onde aparece.

À esquerda, a lista delas. À direita, a escolhida, e por baixo tudo o que uma equação pode nomear, por assunto, com o que cada coisa é: dois cliques ou o Insert
põem-na onde está o cursor. O que esta análise não tem, como o k de um escoamento laminar, fica na lista com o motivo.

O Apply mostra as equações na janela principal sem fechar esta. Uma equação com erro guarda-se como está, e o erro dela aparece no lugar do desenho: o OK só
recusa o que o projeto não pode guardar, um nome vazio, repetido ou comprido e uma equação comprida demais.
"""
from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFontDatabase, QPalette, QTextCharFormat, QTextCursor
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QDialogButtonBox,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMenu,
    QPlainTextEdit,
    QPushButton,
    QStyle,
    QTextEdit,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from core.cfd import desenho_equacao, numero_equacao
from core.cfd.variaveis import exemplos
from core.cfd.variaveis.catalogo_cfd import GRUPOS
from core.equacoes import equacao, sintaxe, unidades
from core.equacoes.catalogo import FUNCOES, REGIOES, Catalogo, DefFuncao, Regra
from core.equacoes.equacao import MUITAS, NOME_MAXIMO, UNIDADE_MAXIMA, Conferida, Equacao
from core.equacoes.erros import ErroEquacao
from gui.widgets.accessible_window import JanelaAcessivel, formulario, rotulo_longo
from gui.widgets.formatacao import texto_motivo
from idiomas import Tradutor

COR_ERRO, FUNDO_DO_ERRO = QColor("#c62828"), QColor(198, 40, 40, 60)
LINHAS_DA_EXPRESSAO, LINHAS_DA_ARVORE = 4, 10                    # as que se veem sem rolar
FUNCOES_, REGIOES_ = "funcoes", "regioes"                        # os dois assuntos que não são de variáveis


@dataclass
class _Escrita:
    """Uma, como está na janela."""

    nome: str
    expressao: str = ""
    unidade: str = ""
    antes: str | None = None                                     # como se chama na análise; None numa que ela ainda não tem

    def equacao(self) -> Equacao:
        return Equacao(self.nome, self.expressao, self.unidade)


class JanelaEquacoes(JanelaAcessivel):
    FRACAO_INICIAL = (0.6, 0.75)
    PROPORCAO_MAXIMA = (3, 2)

    def __init__(self, t: Tradutor, equacoes: Iterable[Equacao], catalogo: Catalogo, escolhida: str | None = None, parent: QWidget | None = None) -> None:
        """`catalogo`: o da análise (core/cfd/variaveis/catalogo_cfd.py); `escolhida`: o nome da que se abre escolhida."""
        botoes = QDialogButtonBox.StandardButton
        super().__init__(t("ui.eq.titulo"), parent, botoes.Ok | botoes.Cancel | botoes.Apply, self.FRACAO_INICIAL, self.PROPORCAO_MAXIMA)
        self.t, self.catalogo = t, catalogo
        self.escritas = [_Escrita(e.nome, e.expressao, e.unidade, e.nome) for e in equacoes]
        self.aplicar_fn: Callable[[], None] | None = None        # guarda as equações na análise: o OK e o Apply
        pagina = QWidget()
        lado_a_lado = QHBoxLayout(pagina)
        lado_a_lado.setContentsMargins(0, 0, 0, 0)
        lado_a_lado.addWidget(self._criar_lista(), 1)
        direita = QVBoxLayout()
        direita.addWidget(self._criar_escrita())
        direita.addWidget(self._criar_arvore(), 1)
        lado_a_lado.addLayout(direita, 3)
        self.definir_conteudo(pagina)
        self.barra.button(botoes.Apply).clicked.connect(self.aplicar)
        self.accepted.connect(self._guardar)
        for e in self.escritas:
            self.lista.addItem(self._item(e))
        nomes = [e.nome for e in self.escritas]
        self.lista.setCurrentRow(nomes.index(escolhida) if escolhida in nomes else min(len(nomes), 1) - 1)
        self._mostrar_escolhida()

    # ---- o que a janela principal leva -------------------------------------------------------------------------------------------------------
    def equacoes(self) -> tuple[Equacao, ...]:
        return tuple(e.equacao() for e in self.escritas)

    def chamavam_se(self) -> dict[str, str]:
        """O nome de agora de cada uma que a análise já tinha → o que tem nela."""
        return {e.nome: e.antes for e in self.escritas if e.antes is not None}

    def escolhida(self) -> str | None:
        e = self._escolhida()
        return None if e is None else e.nome

    def aplicar(self) -> None:
        motivo = self.recusa()
        self.motivo_recusa.setText(motivo)
        self.motivo_recusa.setVisible(bool(motivo))
        if not motivo:
            self._guardar()

    def _guardar(self) -> None:
        if self.aplicar_fn is not None:
            self.aplicar_fn()
        for e in self.escritas:
            e.antes = e.nome

    def recusa(self) -> str:
        for i, e in enumerate(self.escritas):
            chave = self._recusa_do_nome(i)
            if chave is None and len(e.expressao) > sintaxe.TAMANHO_MAXIMO:
                chave = "erro.equacao.comprida"
            if chave is not None:
                self.lista.setCurrentRow(i)
                maximo = sintaxe.TAMANHO_MAXIMO if chave.endswith("comprida") else NOME_MAXIMO
                return self.t("ui.eq.recusa", nome=e.nome, motivo=self.t(chave, maximo=maximo))
        return ""

    def _recusa_do_nome(self, i: int) -> str | None:
        """Só a segunda de duas com o mesmo nome o tem repetido."""
        return equacao.recusar_nome(self.escritas[i].nome, (e.nome for e in self.escritas[:i]))

    # ---- a lista ---------------------------------------------------------------------------------------------------------------------------------
    def _criar_lista(self) -> QWidget:
        t = self.t
        moldura = QGroupBox(t("ui.eq.lista"))
        self.lista = QListWidget()
        self.lista.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.lista.currentRowChanged.connect(lambda _linha: self._mostrar_escolhida())
        self.nova, self.duplicar, self.apagar = (QPushButton(t(chave)) for chave in ("ui.eq.nova", "ui.eq.duplicar", "ui.eq.apagar"))
        menu = QMenu(self.nova)
        menu.addAction(t("ui.eq.nova_vazia"), lambda: self.escrever_nova(t("ui.eq.nome_novo")))
        menu.addSeparator()
        for chave in exemplos.do_catalogo(self.catalogo):
            menu.addAction(t("ui.eq.exemplo." + chave), lambda chave=chave: self.escrever_nova(t("ui.eq.exemplo." + chave), *exemplos.EXEMPLOS[chave]))
        self.nova.setMenu(menu)
        self.duplicar.clicked.connect(self._duplicar)
        self.apagar.clicked.connect(self._apagar)
        coluna = QVBoxLayout(moldura)
        coluna.addWidget(self.lista, 1)
        for botao in (self.nova, self.duplicar, self.apagar):
            coluna.addWidget(botao)
        return moldura

    def _escolhida(self) -> _Escrita | None:
        linha = self.lista.currentRow()
        return self.escritas[linha] if 0 <= linha < len(self.escritas) else None

    def escrever_nova(self, nome: str, expressao: str = "", unidade: str = "") -> None:
        """Mais uma, já escolhida, com o primeiro nome livre a partir de `nome`."""
        usados = {e.nome.casefold() for e in self.escritas}
        livre, n = nome[:NOME_MAXIMO], 1
        while livre.casefold() in usados:
            n += 1
            livre = f"{nome[:NOME_MAXIMO - 1 - len(str(n))].rstrip()} {n}"
        self.escritas.append(_Escrita(livre, expressao, unidade))
        self.lista.addItem(self._item(self.escritas[-1]))
        self.lista.setCurrentRow(len(self.escritas) - 1)
        (self.expressao if expressao == "" else self.nome).setFocus(Qt.FocusReason.OtherFocusReason)

    def _duplicar(self) -> None:
        e = self._escolhida()
        self.escrever_nova(e.nome, e.expressao, e.unidade)

    def _apagar(self) -> None:
        linha = self.lista.currentRow()
        del self.escritas[linha]
        self.lista.blockSignals(True)
        self.lista.takeItem(linha)
        self.lista.setCurrentRow(min(linha, len(self.escritas) - 1))
        self.lista.blockSignals(False)
        self._marcar()                                           # um nome que se repetia pode já não se repetir
        self._mostrar_escolhida()

    def _item(self, e: _Escrita) -> QListWidgetItem:
        item = QListWidgetItem(e.nome)
        self._marcar_item(item, self._lida(e))
        return item

    def _marcar(self) -> None:
        for i, e in enumerate(self.escritas):
            self._marcar_item(self.lista.item(i), self._erro_do_nome(i) or self._lida(e))

    def _marcar_item(self, item: QListWidgetItem, lida: Conferida | ErroEquacao | str) -> None:
        """Um sinal nas que têm um erro, com ele na dica."""
        com_erro = not isinstance(lida, Conferida)
        item.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MessageBoxWarning if com_erro else QStyle.StandardPixmap.SP_DialogApplyButton))
        item.setToolTip("" if not com_erro else lida if isinstance(lida, str) else texto_motivo(lida, self.t))

    # ---- a escolhida ------------------------------------------------------------------------------------------------------------------------------
    def _criar_escrita(self) -> QWidget:
        t = self.t
        self.moldura_escrita = QGroupBox(t("ui.eq.escolhida"))
        self.nome, self.unidade = QLineEdit(), QLineEdit()
        self.nome.setMaxLength(NOME_MAXIMO)
        self.unidade.setMaxLength(UNIDADE_MAXIMA)
        self.unidade.setPlaceholderText(t("ui.eq.unidade_vazia"))
        self.unidade.setToolTip(t("ui.eq.unidade_dica"))
        self.expressao = QPlainTextEdit()
        self.expressao.setFont(QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont))
        self.expressao.setTabChangesFocus(True)
        self.expressao.setPlaceholderText(t("ui.eq.expressao_vazia"))
        self.expressao.setFixedHeight((LINHAS_DA_EXPRESSAO + 1) * self.expressao.fontMetrics().lineSpacing())
        self.estado = rotulo_longo("")
        self.estado.setTextFormat(Qt.TextFormat.PlainText)
        self.nome.textEdited.connect(self._ao_escrever)
        self.unidade.textEdited.connect(self._ao_escrever)
        self.expressao.textChanged.connect(self._ao_escrever)
        campos = formulario()
        campos.addRow(t("ui.eq.nome"), self.nome)
        campos.addRow(t("ui.eq.expressao"), self.expressao)
        campos.addRow(t("ui.eq.unidade"), self.unidade)
        coluna = QVBoxLayout(self.moldura_escrita)
        coluna.addLayout(campos)
        coluna.addWidget(self.estado)
        return self.moldura_escrita

    def _mostrar_escolhida(self) -> None:
        e = self._escolhida()
        for caixa, texto in ((self.nome, "" if e is None else e.nome), (self.unidade, "" if e is None else e.unidade)):
            caixa.setText(texto)
        self.expressao.blockSignals(True)
        self.expressao.setPlainText("" if e is None else e.expressao)
        self.expressao.blockSignals(False)
        self.moldura_escrita.setEnabled(e is not None)
        self.duplicar.setEnabled(e is not None and len(self.escritas) < MUITAS)
        self.apagar.setEnabled(e is not None)
        self.nova.setEnabled(len(self.escritas) < MUITAS)
        self.nova.setToolTip("" if len(self.escritas) < MUITAS else self.t("ui.eq.muitas", maximo=MUITAS))
        self._ao_mudar_a_insercao()
        self._dizer()

    def _ao_escrever(self) -> None:
        e = self._escolhida()
        e.nome, e.unidade, e.expressao = self.nome.text(), self.unidade.text(), self.expressao.toPlainText()
        self.lista.currentItem().setText(e.nome)
        self._marcar()
        self._dizer()

    def _lida(self, e: _Escrita) -> Conferida | ErroEquacao:
        try:
            return equacao.conferir(e.equacao(), self.catalogo)
        except ErroEquacao as erro:
            return erro

    def _erro_do_nome(self, i: int) -> str | None:
        chave = self._recusa_do_nome(i)
        return None if chave is None else self.t(chave, maximo=NOME_MAXIMO)

    def _dizer(self) -> None:
        """Se a escolhida vale, a unidade dela e onde aparece; ou o que tem de errado, com o pedaço marcado."""
        e, t = self._escolhida(), self.t
        self.expressao.setExtraSelections([])
        paleta = QPalette()
        if e is None:
            self.estado.setText(t("ui.eq.nenhuma"))
            self.estado.setPalette(paleta)
            return
        lida, do_nome = self._lida(e), self._erro_do_nome(self.lista.currentRow())
        if isinstance(lida, Conferida):
            valida = t("ui.eq.vale", unidade=lida.nome_da_unidade, onde=self._onde(lida)) if lida.nome_da_unidade else t(
                "ui.eq.vale_sem_unidade", onde=self._onde(lida))
        else:
            valida = texto_motivo(lida, t)
            self._marcar_pedaco(lida.onde)
        if do_nome is not None or not isinstance(lida, Conferida):
            paleta.setColor(QPalette.ColorRole.WindowText, COR_ERRO)
        self.estado.setPalette(paleta)
        self.estado.setText(valida if do_nome is None else f"{do_nome}\n{valida}")

    def _onde(self, c: Conferida) -> str:
        """As abas da janela principal que a mostram."""
        t = self.t
        partes = [t(f"ui.eq.onde.{onde}", aba=t("ui.aba.modelo")) for onde in desenho_equacao.desenhos_de(c)]
        partes += [t(f"ui.eq.onde.{lugar.value}", aba=t("ui.aba.graficos")) for lugar in numero_equacao.curvas_de(c)]
        if numero_equacao.lugares_de(c):
            partes.append(t("ui.eq.onde.resultados", aba=t("ui.aba.resultados")))
        return "; ".join(partes)

    def _marcar_pedaco(self, onde: tuple[int, int]) -> None:
        """O pedaço errado do texto. Um erro do fim dela, ou o da unidade, não tem pedaço."""
        texto = self.expressao.toPlainText()
        # o Qt conta as posições em unidades de 16 bits, e um caractere pode ter duas
        de, ate = (len(texto[:i].encode("utf-16-le")) // 2 for i in onde)
        if ate <= de:
            return
        marca = QTextEdit.ExtraSelection()
        marca.cursor = QTextCursor(self.expressao.document())
        marca.cursor.setPosition(de)
        marca.cursor.setPosition(ate, QTextCursor.MoveMode.KeepAnchor)
        formato = QTextCharFormat()
        formato.setBackground(FUNDO_DO_ERRO)
        marca.format = formato
        self.expressao.setExtraSelections([marca])

    # ---- o que ela pode nomear ----------------------------------------------------------------------------------------------------------------------
    def _criar_arvore(self) -> QWidget:
        t = self.t
        moldura = QGroupBox(t("ui.eq.nomear"))
        self.arvore = QTreeWidget()
        self.arvore.setHeaderLabels([t("ui.eq.coluna.nome"), t("ui.eq.coluna.unidade"), t("ui.eq.coluna.descricao")])
        self.arvore.setRootIsDecorated(True)
        self.arvore.setUniformRowHeights(True)
        for grupo in GRUPOS:
            pai = self._assunto(grupo)
            for v in self.catalogo.values():
                if v.grupo == grupo:
                    falta = "" if not v.falta else texto_motivo(ErroEquacao("ausente_" + v.falta, (0, 0), nome=v.nome), t)
                    self._folha(pai, v.nome, unidades.escrever(v.dimensao), t(v.descricao), v.nome, falta)
        pai = self._assunto(FUNCOES_)
        for f in FUNCOES.values():
            self._folha(pai, f"{f.nome}({self._assinatura(f)})", "", t("des.eq.fn." + f.nome), f.nome + "()")
        pai = self._assunto(REGIOES_)
        for nome in REGIOES:
            self._folha(pai, nome, "", t("des.eq.regiao." + nome), nome)
        cabecalho = self.arvore.header()
        cabecalho.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        cabecalho.setStretchLastSection(True)
        self.arvore.topLevelItem(0).setExpanded(True)
        self.arvore.setMinimumHeight(LINHAS_DA_ARVORE * self.arvore.sizeHintForRow(0) + cabecalho.sizeHint().height())
        self.arvore.itemActivated.connect(lambda item, _coluna: self._inserir(item))
        self.arvore.currentItemChanged.connect(lambda _agora, _antes: self._ao_mudar_a_insercao())
        self.inserir = QPushButton(t("ui.eq.inserir"))
        self.inserir.clicked.connect(lambda _marcado: self._inserir(self.arvore.currentItem()))
        grade = QGridLayout(moldura)
        grade.addWidget(self.arvore, 0, 0, 1, 2)
        grade.addWidget(rotulo_longo(t("ui.eq.nomear_dica")), 1, 0)
        grade.addWidget(self.inserir, 1, 1, Qt.AlignmentFlag.AlignTop)
        grade.setRowStretch(0, 1)
        grade.setColumnStretch(0, 1)
        return moldura

    def _assunto(self, chave: str) -> QTreeWidgetItem:
        pai = QTreeWidgetItem(self.arvore, [self.t("ui.eq.grupo." + chave)])
        pai.setFirstColumnSpanned(True)
        return pai

    def _folha(self, pai: QTreeWidgetItem, nome: str, unidade: str, descricao: str, por: str, falta: str = "") -> None:
        """`por`: o que se insere; `falta`: por que a análise não a tem."""
        folha = QTreeWidgetItem(pai, [nome, unidade, falta or descricao])
        folha.setData(0, Qt.ItemDataRole.UserRole, None if falta else por)
        folha.setToolTip(2, f"{descricao}\n{falta}" if falta else descricao)
        if falta:
            for coluna in range(3):
                folha.setForeground(coluna, self.palette().brush(QPalette.ColorGroup.Disabled, QPalette.ColorRole.WindowText))

    def _assinatura(self, f: DefFuncao) -> str:
        if f.regra is Regra.ESCOLHA:
            return self.t("ui.eq.condicao") + ", a, b"
        if f.regra is Regra.NA_REGIAO:
            return "a, " + self.t("ui.eq.regiao")
        menos, mais = f.argumentos
        return ", ".join([*"abc"[:menos], *(["…"] if mais > menos else [])])

    def _por(self, item: QTreeWidgetItem | None) -> str | None:
        """O que o item insere; None num assunto e no que a análise não tem."""
        return None if item is None else item.data(0, Qt.ItemDataRole.UserRole)

    def _ao_mudar_a_insercao(self) -> None:
        self.inserir.setEnabled(self._escolhida() is not None and self._por(self.arvore.currentItem()) is not None)

    def _inserir(self, item: QTreeWidgetItem) -> None:
        """Onde está o cursor, no lugar do que está selecionado; uma função abraça-o, e o cursor fica dentro dela."""
        por = self._por(item)
        if por is None or self._escolhida() is None:
            return
        cursor = self.expressao.textCursor()
        if por.endswith("()"):
            cursor.insertText(f"{por[:-1]}{cursor.selectedText()})")
            cursor.movePosition(QTextCursor.MoveOperation.Left)
        else:
            cursor.insertText(por)
        self.expressao.setTextCursor(cursor)
        self.expressao.setFocus(Qt.FocusReason.OtherFocusReason)
