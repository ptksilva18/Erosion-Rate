"""As larguras das colunas de tabela que não podem cortar o texto, medidas pelo programa e não pela dica do estilo.

Por quê (BUGS.md §11): no Windows do dono, as colunas Time, Severity e Source do Messages («18:4…», «Erosion 1 —
Pipe…») e o valor da área da galeria na tabela da aba Model («0....») saíram cortados. Lá as colunas estavam no
tamanho que o Qt calcula a partir da dica de cada célula (ResizeToContents e resizeColumnsToContents), e essa dica
não cobriu o texto. No Linux a mesma dica cobre, por isso as réguas não viam o defeito. Duas causas pesam:
- a quebra de linha ligada na tabela: com ela, o estilo mede a célula dentro da largura que a coluna JÁ tem, e uma
  coluna estreita nunca cresce;
- o recuo do texto dentro da célula, que o estilo do Windows desenha e que a dica não precisa somar.
O conserto não depende de qual das duas pesou no Windows:
- `DelegadoSemQuebra` (posto por `sem_quebra`) desliga a quebra nas colunas curtas (a hora, a gravidade, a origem,
  a grandeza, o valor);
- `largura_celula` mede o texto com a fonte da célula e soma o recuo que o PRÓPRIO estilo usa ao desenhar (o
  retângulo do texto, `SE_ItemViewItemText`), as margens do texto e a linha da grade. Fica sempre a maior entre essa
  conta e a dica do Qt.
O quadradinho da cor na legenda da aba Model também ocupa lugar: as duas contas o incluem (BUGS.md §40).
"""
from __future__ import annotations

from math import ceil

from PyQt6.QtCore import QModelIndex, QRect, QSize
from PyQt6.QtGui import QFontMetricsF
from PyQt6.QtWidgets import QStyle, QStyledItemDelegate, QStyleOptionViewItem, QTableView

LARGURA_DE_PROVA = 10_000  # a largura em que se mede o recuo do estilo (larga, para nenhum texto ser cortado nela)


class DelegadoSemQuebra(QStyledItemDelegate):
    """O desenho padrão do Qt, com a quebra de linha desligada: a célula fica numa linha só, e a dica dela é a do
    texto inteiro (não a da largura atual da coluna)."""

    def initStyleOption(self, option: QStyleOptionViewItem | None, index: QModelIndex) -> None:
        super().initStyleOption(option, index)
        if option is not None:
            option.features &= ~QStyleOptionViewItem.ViewItemFeature.WrapText


def sem_quebra(tabela: QTableView, colunas: range | tuple[int, ...]) -> DelegadoSemQuebra:
    """Põe o `DelegadoSemQuebra` nas colunas (um só, filho da tabela, que o guarda)."""
    delegado = DelegadoSemQuebra(tabela)
    for coluna in colunas:
        tabela.setItemDelegateForColumn(coluna, delegado)
    return delegado


def _tamanho_do_icone(tabela: QTableView) -> QSize:
    """O tamanho que a tabela dá ao ícone de uma célula: o dela, ou o ícone pequeno do estilo."""
    if tabela.iconSize().isValid():
        return tabela.iconSize()
    lado = tabela.style().pixelMetric(QStyle.PixelMetric.PM_SmallIconSize, None, tabela)
    return QSize(lado, lado)


def largura_celula(tabela: QTableView, linha: int, coluna: int) -> int:
    """A largura que a coluna precisa para a célula aparecer inteira, desenhada pelo estilo da tabela."""
    indice = tabela.model().index(linha, coluna)
    delegado = tabela.itemDelegateForIndex(indice)
    if not isinstance(delegado, DelegadoSemQuebra):
        raise TypeError(f"a coluna {coluna} não usa o DelegadoSemQuebra (ver sem_quebra)")
    opcao = QStyleOptionViewItem()
    opcao.initFrom(tabela)
    opcao.font = tabela.font()  # como a tabela faz antes de pedir ao delegado (a fonte do item, se houver, vence)
    opcao.decorationSize = _tamanho_do_icone(tabela)  # idem: sem ele, um ícone mede zero e o texto perde o lugar dele
    delegado.initStyleOption(opcao, indice)
    dica = delegado.sizeHint(opcao, indice).width()
    estilo = tabela.style()
    opcao.rect = QRect(0, 0, LARGURA_DE_PROVA, max(1, tabela.rowHeight(linha)))
    recuo = LARGURA_DE_PROVA - estilo.subElementRect(QStyle.SubElement.SE_ItemViewItemText, opcao, tabela).width()
    margem = estilo.pixelMetric(QStyle.PixelMetric.PM_FocusFrameHMargin, None, tabela) + 1  # a do desenho do texto
    texto = ceil(QFontMetricsF(opcao.font).horizontalAdvance(opcao.text))
    grade = 1 if tabela.showGrid() else 0
    return max(dica, texto + recuo + 2 * margem) + grade


def largura_coluna(tabela: QTableView, coluna: int, linhas: range | None = None) -> int:
    """A largura da coluna para o cabeçalho e as células das `linhas` (todas, por padrão) aparecerem inteiros."""
    cabecalho = tabela.horizontalHeader()
    largura = cabecalho.sectionSizeHint(coluna)
    modelo = tabela.model()
    for linha in linhas if linhas is not None else range(modelo.rowCount()):
        if not tabela.isRowHidden(linha) and modelo.index(linha, coluna).data() is not None:
            largura = max(largura, largura_celula(tabela, linha, coluna))
    return largura
