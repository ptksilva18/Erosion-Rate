"""A peça ÚNICA das janelas acessíveis — toda janela de diálogo do programa nasce dela.

As regras, cada uma com o porquê (docs/ARQUITETURA.md, «As janelas»):
A. O conteúdo rola e os botões de diálogo (OK, Cancel, Close…) ficam numa barra FIXA fora da
   rolagem: numa tela pequena o usuário sempre alcança confirmar e cancelar.
B. Com abas, CADA página rola sozinha: o Qt dá ao conjunto de abas o tamanho da aba mais alta;
   com uma rolagem por página, a aba alta não infla a janela nem deixa sobra nas outras. Os títulos de todas
   as abas, também das que ainda não aparecem, cabem na largura em que a janela nasce: o Qt esconderia os
   últimos atrás de duas setas.
C. A janela nasce no tamanho NATURAL da página que abre (o sizeHint do conteúdo), preso na área
   útil da tela: numa tela grande nasce inteira, numa pequena rola.
C′. Uma janela pode declarar uma fração inicial da área útil (`fracao_inicial`): nasce no MAIOR entre o
   natural e essa fração, ainda presa na área útil (a janela de erosão, D-2026-12-18-1).
C″. Junto da fração, uma proporção máxima (`proporcao_maxima`): a largura da fração não passa de altura ×
   proporção, para a janela não nascer esticada numa área útil larga demais (D-2026-12-18-4).
D. Depois de nascer, só o usuário muda o tamanho: o mínimo da janela é pequeno e fixo, então
   nenhum cálculo, troca de aba ou aviso novo a redimensiona.
E. Nada de tamanho fixo na janela: o usuário aumenta, diminui e maximiza.
F. Formulários alinhados: `formulario()` + `campo_numerico()` / `campo_escolha()` em molduras; várias
   molduras numa página alinham-se com `alinhar_formularios()` (a mesma coluna de campos em todas).
G. Texto longo com `rotulo_longo()`: quebra a linha em vez de alargar a janela.
H. Gráfico e tabela com um mínimo FUNCIONAL de altura, dentro da rolagem da página.
I. O OK não fecha a janela com um número recusado numa caixa em uso (gui/widgets/caixa_numerica.py): ele leva o
   usuário à caixa e diz o motivo. Nem com outra entrada que a análise não lê, como uma célula de tabela que não é
   número (`recusa`): o motivo aparece acima dos botões. Nada do que foi digitado se perde. O Cancel fecha sempre.
"""
from __future__ import annotations

import math

from PyQt6.QtCore import QEvent, QObject, QPoint, QRect, QSize, Qt
from PyQt6.QtGui import QFontMetricsF, QGuiApplication, QShowEvent
from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QScrollArea,
    QStyle,
    QStyleOptionComboBox,
    QTabWidget,
    QToolTip,
    QVBoxLayout,
    QWidget,
)

from gui.widgets.caixa_numerica import CaixaNumerica
from gui.widgets.roda import RodaSoComFoco
from idiomas import Tradutor

# Cabe na menor área útil prevista: 1366 × 728 a 125 % = 1093 × 582 px lógicos.
MINIMO_JANELA = QSize(360, 240)
# Todos os campos numéricos com a mesma largura: é o que alinha os formulários.
LARGURA_NUMERICA = 120
# Moldura estimada (borda + barra de título) quando a janela ainda não foi mostrada nem tem pai visível.
MOLDURA_ESTIMADA = QSize(16, 39)


def area_rolavel(widget: QWidget) -> QScrollArea:
    """Embrulha o conteúdo numa área que rola; o conteúdo estica até o tamanho da área."""
    area = QScrollArea()
    area.setWidgetResizable(True)
    area.setFrameShape(QFrame.Shape.NoFrame)
    area.setWidget(widget)
    return area


class RolagemVertical(QScrollArea):
    """Uma área que rola só na vertical e nunca fica mais estreita que o conteúdo pede.

    Com a rolagem horizontal desligada, um mínimo fixo (calculado uma vez) cortava o conteúdo à direita quando
    um texto ficava mais longo depois (tradução, lista nova). Aqui o mínimo é a dica do conteúdo, relida a cada
    pedido de layout dele, e o divisor ou o layout que contém a área recebe a mudança (débito
    GRAF-ESCOLHA-CORTADA, BUGS.md §8).
    """

    def __init__(self, widget: QWidget) -> None:
        super().__init__()
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setWidget(widget)  # o QScrollArea instala nele o filtro de eventos (eventFilter abaixo)

    def minimumSizeHint(self) -> QSize:  # noqa: N802 (nome do Qt)
        conteudo = self.widget()
        largura = conteudo.sizeHint().expandedTo(conteudo.minimumSizeHint()).width()
        largura += self.verticalScrollBar().sizeHint().width() + 2 * self.frameWidth()
        return QSize(largura, super().minimumSizeHint().height())

    def eventFilter(self, objeto: QObject, evento: QEvent) -> bool:  # noqa: N802 (nome do Qt)
        # sem isto o divisor também chega à largura nova, mas uma volta do laço de eventos depois (medido em
        # arquivos/261218_depura_coluna3.py): a coluna ficava um quadro cortada a cada troca de língua
        if objeto is self.widget() and evento.type() == QEvent.Type.LayoutRequest:
            self.updateGeometry()
        return super().eventFilter(objeto, evento)


def tamanho_natural(area: QScrollArea) -> QSize:
    """O tamanho que a página quer — o sizeHint do conteúdo, nunca abaixo do mínimo dele."""
    conteudo = area.widget()
    dica = conteudo.sizeHint().expandedTo(conteudo.minimumSizeHint())
    borda = 2 * area.frameWidth()
    return QSize(dica.width() + borda, dica.height() + borda)


def formulario() -> QFormLayout:
    """O formulário padrão: rótulos numa coluna, campos noutra, a mesma borda esquerda para todos."""
    form = QFormLayout()
    form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
    form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
    form.setFormAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
    return form


def alinhar_formularios(*formularios: QFormLayout) -> int:
    """Alinha a coluna dos campos entre VÁRIOS formulários (um por moldura): todo rótulo com a largura do maior.

    Sem isto, cada QGroupBox calcula a sua própria coluna de rótulos e os campos ficam em escada de uma moldura
    para a outra. Chamar depois de preencher todos os formulários. Devolve a largura aplicada.
    """
    rotulos: list[QWidget] = []
    for form in formularios:
        for linha in range(form.rowCount()):
            item = form.itemAt(linha, QFormLayout.ItemRole.LabelRole)
            if item is not None and item.widget() is not None:
                rotulos.append(item.widget())
    largura = max((r.sizeHint().width() for r in rotulos), default=0)
    for rotulo in rotulos:
        rotulo.setMinimumWidth(largura)
    return largura


def campo_numerico(
    valor: float = 0.0,
    unidade: str = "",
    decimais: int = 4,
    minimo: float = -1.0e12,
    maximo: float = 1.0e12,
    rotulo: str = "",
    t: Tradutor | None = None,
) -> tuple[QWidget, CaixaNumerica]:
    """Um campo numérico na largura padrão, com a unidade à direita; devolve (a linha, a caixa).

    `decimais` são as casas MOSTRADAS: a caixa guarda o número inteiro que o usuário digita e recusa, sem trocar por
    outro, o texto que não é um número da faixa (gui/widgets/caixa_numerica.py). `rotulo` (a chave do nome do campo)
    e `t` são os da mensagem da recusa."""
    caixa = CaixaNumerica(decimais, minimo, maximo, valor, rotulo, t)
    caixa.setFixedWidth(LARGURA_NUMERICA)
    linha = QWidget()
    layout = QHBoxLayout(linha)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.addWidget(caixa)
    if unidade:
        layout.addWidget(QLabel(unidade))
    layout.addStretch(1)
    return linha, caixa


def campo_texto(unidade: str = "") -> tuple[QWidget, QLineEdit]:
    """Um campo de número digitado como TEXTO (sem arredondar) na largura padrão, com a unidade à direita; em branco quer dizer que falta."""
    caixa = QLineEdit()
    caixa.setFixedWidth(LARGURA_NUMERICA)
    linha = QWidget()
    layout = QHBoxLayout(linha)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.addWidget(caixa)
    if unidade:
        layout.addWidget(QLabel(unidade))
    layout.addStretch(1)
    return linha, caixa


class CaixaEscolha(RodaSoComFoco, QComboBox):
    """Um combobox que nunca fica mais estreito que o item mais longo da lista nem que os campos numéricos.

    Três defeitos do padrão do Qt cortavam o texto (débito GRAF-ESCOLHA-CORTADA, BUGS.md §8):
    1. a largura é medida só na primeira exibição — a lista preenchida ou traduzida depois não a muda
       (corrigido por AdjustToContents);
    2. o mínimo que o Qt dá a um combobox é ~79 px, e um formulário apertado o espremia abaixo do texto
       (corrigido aqui: o mínimo é a própria dica, de modo que quem fica estreito é o formulário, nunca a caixa);
    3. um `setMinimumWidth` explícito passa por cima do mínimo da dica no layout do Qt (qSmartMinSize) — por
       isso a largura dos numéricos entra pela dica, não por um mínimo explícito;
    4. no Windows do dono, uma caixa mostrada VAZIA e preenchida depois (a «Input varied» da aba Charts, que só
       ganha itens quando há caso) ficou na dica da lista vazia, mesmo com AdjustToContents — a dica guardada pelo
       Qt não foi refeita (não reproduzido no Linux; BUGS.md §9). Por isso a largura é medida AQUI, a cada
       pedido, sobre os itens atuais, como o próprio Qt mede (o texto mais largo, e o estilo soma a seta e as
       margens), e toda mudança da lista pede um novo layout.
    A roda do mouse só troca a escolha da caixa com o foco (gui/widgets/roda.py).
    """

    def __init__(self) -> None:
        super().__init__()
        self.sem_foco_pela_roda()
        self.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
        modelo = self.model()
        for sinal in (modelo.rowsInserted, modelo.rowsRemoved, modelo.dataChanged, modelo.modelReset,
                      modelo.layoutChanged):
            sinal.connect(self.updateGeometry)

    def largura_do_texto(self) -> int:
        """A largura do item mais largo da lista, medida como o Qt mede em AdjustToContents (o retângulo do texto
        na fonte da caixa; a lista vazia vale 7 «x»). As caixas do programa não têm ícone."""
        metrica = self.fontMetrics()
        if self.count() == 0:
            return 7 * metrica.horizontalAdvance("x")
        return max(metrica.boundingRect(self.itemText(i)).width() for i in range(self.count()))

    def sizeHint(self) -> QSize:  # noqa: N802 (nome do Qt)
        opcao = QStyleOptionComboBox()
        self.initStyleOption(opcao)
        conteudo = QSize(self.largura_do_texto(), max(math.ceil(QFontMetricsF(self.font()).height()), 14) + 2)
        dica = self.style().sizeFromContents(QStyle.ContentsType.CT_ComboBox, opcao, conteudo, self)
        return QSize(max(dica.width(), LARGURA_NUMERICA), dica.height())

    def minimumSizeHint(self) -> QSize:  # noqa: N802 (nome do Qt)
        return self.sizeHint()


def campo_escolha(opcoes: list[str], atual: str | None = None) -> tuple[QWidget, QComboBox]:
    """Uma escolha (combobox) com pelo menos a largura dos numéricos, presa à esquerda; devolve (a linha, a caixa).

    Sem isto, o combobox fica com a largura do texto mais curto e quebra a coluna visual do formulário; a caixa
    acompanha o texto mais longo da lista sempre, também depois de preenchida ou traduzida (`CaixaEscolha`).
    """
    caixa = CaixaEscolha()
    caixa.addItems(opcoes)
    if atual is not None:
        caixa.setCurrentText(atual)
    linha = QWidget()
    layout = QHBoxLayout(linha)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.addWidget(caixa)
    layout.addStretch(1)
    return linha, caixa


def rotulo_longo(texto: str) -> QLabel:
    """Um texto longo (aviso, nota) que quebra a linha na largura da janela em vez de alargá-la."""
    rotulo = QLabel(texto)
    rotulo.setWordWrap(True)
    rotulo.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    return rotulo


class JanelaAcessivel(QDialog):
    """A janela de diálogo do programa: conteúdo que rola (uma página ou várias abas) + barra fixa de botões."""

    def __init__(
        self,
        titulo: str,
        parent: QWidget | None = None,
        botoes: QDialogButtonBox.StandardButton = (
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        ),
        fracao_inicial: tuple[float, float] | None = None,
        proporcao_maxima: tuple[int, int] | None = None,
    ) -> None:
        """`fracao_inicial` (largura, altura), cada uma em (0, 1]: a janela nasce com PELO MENOS esta fração da
        área útil da tela, medida por fora (com a moldura) — a regra C′ de docs/ARQUITETURA.md. None = só o
        tamanho natural (a regra C).

        `proporcao_maxima` (largura, altura), inteiros positivos, só junto com `fracao_inicial`: a largura que a
        fração pede, por fora, não passa de altura × largura/altura — a regra C″. Numa área útil larga demais
        (dois monitores que o sistema entrega como uma tela só) a fração da largura dava uma janela esticada."""
        super().__init__(parent)
        if fracao_inicial is not None and not all(0.0 < f <= 1.0 for f in fracao_inicial):
            raise ValueError(f"fracao_inicial fora de (0, 1]: {fracao_inicial!r}")
        if proporcao_maxima is not None and (fracao_inicial is None or len(proporcao_maxima) != 2
                                             or not all(isinstance(n, int) and n > 0 for n in proporcao_maxima)):
            raise ValueError(f"proporcao_maxima pede dois inteiros positivos e uma fracao_inicial: "
                             f"{proporcao_maxima!r}")
        self._fracao_inicial = fracao_inicial
        self._proporcao_maxima = proporcao_maxima
        self.setWindowTitle(titulo)
        self.setSizeGripEnabled(True)
        self.setMinimumSize(MINIMO_JANELA)
        self._layout = QVBoxLayout(self)
        self._abas: QTabWidget | None = None
        self._unica: QScrollArea | None = None
        self._nasceu = False
        self.motivo_recusa = rotulo_longo("")   # por que o OK não fechou (`accept`): fora da rolagem, sempre à vista
        self.motivo_recusa.setVisible(False)
        self._layout.addWidget(self.motivo_recusa)
        self.barra = QDialogButtonBox(botoes)
        self.barra.accepted.connect(self.accept)
        self.barra.rejected.connect(self.reject)
        self._layout.addWidget(self.barra)

    # ---- o conteúdo -------------------------------------------------------------------------
    def definir_conteudo(self, widget: QWidget) -> QScrollArea:
        """Janela sem abas: o conteúdo inteiro numa área que rola."""
        if self._abas is not None or self._unica is not None:
            raise RuntimeError("o conteúdo da janela já foi definido")
        self._unica = area_rolavel(widget)
        self._layout.insertWidget(0, self._unica, 1)
        return self._unica

    def adicionar_aba(self, widget: QWidget, titulo: str) -> QScrollArea:
        """Janela com abas: cada página na SUA área de rolagem (a regra B)."""
        if self._unica is not None:
            raise RuntimeError("a janela já tem conteúdo sem abas")
        if self._abas is None:
            self._abas = QTabWidget()
            self._layout.insertWidget(0, self._abas, 1)
        area = area_rolavel(widget)
        self._abas.addTab(area, titulo)
        return area

    @property
    def abas(self) -> QTabWidget | None:
        return self._abas

    def pagina_atual(self) -> QScrollArea | None:
        if self._abas is not None:
            pagina = self._abas.currentWidget()
            return pagina if isinstance(pagina, QScrollArea) else None
        return self._unica

    # ---- os números recusados (a regra I) -------------------------------------------------------
    def _paginas(self) -> list[QWidget]:
        """O conteúdo de cada página, na ordem das abas."""
        if self._abas is not None:
            areas = [self._abas.widget(i) for i in range(self._abas.count())]
            return [a.widget() for a in areas if isinstance(a, QScrollArea)]
        return [self._unica.widget()] if self._unica is not None else []

    def em_uso(self, caixa: QWidget) -> bool:
        """Se a caixa vale para a escolha de agora: habilitada e numa linha que a página mostra (a aba escondida
        conta; a linha de outro componente ou de outro modo, não)."""
        return any(p.isAncestorOf(caixa) and caixa.isVisibleTo(p) and caixa.isEnabledTo(p) for p in self._paginas())

    def valor(self, caixa: CaixaNumerica) -> float:
        """O número de uma caixa em uso (ErroEntrada se ela tem um texto recusado). O de uma caixa fora de uso é o
        último que valeu: a conta não o usa, e a janela não pede a correção do que o usuário não vê."""
        return caixa.ler() if self.em_uso(caixa) else caixa.value()

    def _recusada(self) -> CaixaNumerica | None:
        """A primeira caixa em uso com um texto recusado, na ordem das páginas."""
        for pagina in self._paginas():
            for caixa in pagina.findChildren(CaixaNumerica):
                if self.em_uso(caixa) and caixa.recusado is not None:
                    return caixa
        return None

    def apontar(self, caixa: CaixaNumerica) -> None:
        """Leva o usuário à caixa: a aba dela, a página rolada até ela, o foco e o motivo ao lado."""
        for indice, pagina in enumerate(self._paginas()):
            if pagina.isAncestorOf(caixa):
                if self._abas is not None:
                    self._abas.setCurrentIndex(indice)
                self.pagina_atual().ensureWidgetVisible(caixa)
        caixa.setFocus(Qt.FocusReason.OtherFocusReason)
        caixa.selectAll()
        QToolTip.showText(caixa.mapToGlobal(QPoint(0, caixa.height())), caixa.toolTip(), caixa)

    def recusa(self) -> str:
        """Por que o OK não guarda o que está na janela, além das caixas numéricas: vazio = guarda. As janelas com
        tabela digitada (a rota, o riser, as de gui/dialogs/analise.py) dizem aqui o que a análise delas não lê."""
        return ""

    def accept(self) -> None:
        """O OK: com um número recusado, a janela fica aberta e aponta a caixa; com outra entrada que a análise não
        lê, fica aberta com o motivo escrito acima dos botões (a regra I)."""
        recusada = self._recusada()
        motivo = "" if recusada is not None else self.recusa()
        self.motivo_recusa.setText(motivo)
        self.motivo_recusa.setVisible(bool(motivo))
        if recusada is not None:
            self.apontar(recusada)
            return
        if not motivo:
            super().accept()

    # ---- o nascimento (a regra C) -------------------------------------------------------------
    def showEvent(self, evento: QShowEvent) -> None:  # noqa: N802 (nome do Qt)
        if not self._nasceu:
            self._nasceu = True
            self._nascer()
        super().showEvent(evento)

    def _area_util(self) -> QRect:
        pai = self.parentWidget()
        tela = pai.screen() if pai is not None else QGuiApplication.primaryScreen()
        return tela.availableGeometry()

    def _moldura(self) -> QSize:
        pai = self.parentWidget()
        if pai is not None and pai.isVisible():
            fora, dentro = pai.frameGeometry().size(), pai.geometry().size()
            return QSize(fora.width() - dentro.width(), fora.height() - dentro.height())
        if QGuiApplication.platformName().startswith("offscreen"):
            return QSize(0, 0)
        return MOLDURA_ESTIMADA

    @staticmethod
    def _largura_dos_titulos(abas: QTabWidget) -> int:
        """A dos títulos de todas as abas, um ao lado do outro: a que está escondida pode aparecer depois, e a janela já não muda de tamanho (a regra D)."""
        escondidas = [i for i in range(abas.count()) if not abas.isTabVisible(i)]
        for i in escondidas:
            abas.setTabVisible(i, True)
        largura = abas.tabBar().sizeHint().width()
        for i in escondidas:
            abas.setTabVisible(i, False)
        return largura

    def _nascer(self) -> None:
        pagina = self.pagina_atual()
        util = self._area_util()
        moldura = self._moldura()
        maximo = QSize(util.width() - moldura.width(), util.height() - moldura.height())
        # 1) uma passada de layout para medir o «resto» da janela (as abas, as margens, a barra)
        self.resize(self.sizeHint().boundedTo(maximo).expandedTo(self.minimumSize()))
        self._layout.activate()
        if pagina is not None:
            resto = QSize(self.width() - pagina.width(), self.height() - pagina.height())
            natural = tamanho_natural(pagina)
            # a largura já conta a barra vertical: ela aparece quando a página não cabe na altura (uma tela pequena, um
            # campo que se mostra depois, o motivo da recusa) e, sem este lugar, trazia junto a horizontal (BUGS.md §29)
            barra = pagina.verticalScrollBar().sizeHint().width()
            desejado = QSize(natural.width() + barra + resto.width(), natural.height() + resto.height())
            if self._abas is not None:
                desejado = desejado.expandedTo(QSize(self._largura_dos_titulos(self._abas) + self.width() - self._abas.width(), 0))
        else:
            desejado = self.sizeHint()
        if self._fracao_inicial is not None:  # a regra C′: nunca menor que o natural, nunca maior que a área útil
            fl, fa = self._fracao_inicial
            largura_fora, altura_fora = int(util.width() * fl), int(util.height() * fa)
            if self._proporcao_maxima is not None:  # a regra C″: a fração da largura presa à proporção
                pl, pa = self._proporcao_maxima
                largura_fora = min(largura_fora, altura_fora * pl // pa)
            desejado = desejado.expandedTo(QSize(largura_fora - moldura.width(), altura_fora - moldura.height()))
        # 2) o mínimo cobre a barra inteira de botões, sem passar da área útil
        largura_barra = self.barra.sizeHint().width() + self._layout.contentsMargins().left() * 2
        minimo = QSize(max(MINIMO_JANELA.width(), largura_barra), MINIMO_JANELA.height()).boundedTo(maximo)
        self.setMinimumSize(minimo)
        final = desejado.boundedTo(maximo).expandedTo(minimo)
        self.resize(final)
        # 3) centrada no pai (ou na tela) e inteira dentro da área útil
        centro = self.parentWidget().frameGeometry().center() if self.parentWidget() else util.center()
        x = centro.x() - (final.width() + moldura.width()) // 2
        y = centro.y() - (final.height() + moldura.height()) // 2
        x = min(max(x, util.left()), util.right() + 1 - final.width() - moldura.width())
        y = min(max(y, util.top()), util.bottom() + 1 - final.height() - moldura.height())
        self.move(QPoint(x, y))
