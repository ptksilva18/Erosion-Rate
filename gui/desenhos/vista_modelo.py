"""A aba Model: o desenho cotado do componente do caso (core/geometria/), a legenda com os valores exatos e as
notas. O desenho nasce do Caso — não precisa da conta — e se refaz ao abrir o projeto, ao calcular e ao trocar a
língua. Uma entrada que o domínio recusa (ErroEntrada) mostra o erro no lugar do desenho, nunca um desenho
inventado.

A legenda é uma tabela (a grandeza, o valor em repr, a unidade): o número exato mora nela e nas cotas. A origem
de cada valor (a equação) fica no domínio e na documentação: a tela não leva número de secção (remember.md,
regra 8). A exportação grava a cena em PNG, SVG ou PDF pela extensão escolhida.
"""
from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import QRectF, QSize, Qt
from PyQt6.QtGui import QColor, QImage, QPageLayout, QPageSize, QPainter, QPdfWriter, QResizeEvent, QWheelEvent
from PyQt6.QtSvg import QSvgGenerator
from PyQt6.QtWidgets import (
    QFileDialog,
    QGraphicsScene,
    QGraphicsView,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from core.geometria.desenho_componente import desenhar as desenhar_caso
from core.geometria.primitivas import Desenho
from gui.desenhos import cena as cena_qt
from gui.widgets.accessible_window import rotulo_longo
from gui.widgets.colunas import largura_coluna, sem_quebra
from idiomas import Tradutor

MINIMO_VISTA = QSize(240, 160)    # o mínimo FUNCIONAL do desenho (regra H)
MINIMO_LEGENDA = 90
COLUNAS_MEDIDAS = (0, 1)  # a grandeza e o valor, inteiros (BUGS.md §11); a unidade fica com a sobra
LARGURA_PNG = 2400                # px da imagem exportada (o lado maior)
FATOR_ZOOM = 1.15                 # por passo da roda do mouse
MARGEM = 0.08                    # a folga em volta do desenho, em fração do lado maior


class VistaDesenho(QGraphicsView):
    """A vista que mantém o desenho inteiro à vista quando muda de tamanho."""

    def __init__(self, cena: QGraphicsScene, parent: QWidget | None = None) -> None:
        super().__init__(cena, parent)
        self.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self.setMinimumSize(MINIMO_VISTA)
        self.setBackgroundBrush(QColor("white"))
        # o desenho cabe sempre inteiro (ajustar): as barras de rolagem da vista só ocupariam lugar
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        # a roda aproxima em torno do cursor e arrastar move: um detalhe pequeno em escala (o cordão de 2 mm
        # num tubo de 100 mm) se vê de perto sem sair da escala
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)

    def wheelEvent(self, evento: QWheelEvent) -> None:  # noqa: N802 (nome do Qt)
        passos = evento.angleDelta().y() / 120.0
        if passos:
            fator = FATOR_ZOOM ** passos
            self.scale(fator, fator)
        evento.accept()

    def ajustar(self) -> None:
        caixa = self.scene().itemsBoundingRect()
        if caixa.isEmpty():
            return
        folga = MARGEM * max(caixa.width(), caixa.height())
        self.fitInView(caixa.adjusted(-folga, -folga, folga, folga), Qt.AspectRatioMode.KeepAspectRatio)

    def resizeEvent(self, evento: QResizeEvent) -> None:  # noqa: N802 (nome do Qt)
        super().resizeEvent(evento)
        self.ajustar()


class VistaModelo(QWidget):
    def __init__(self, t: Tradutor, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.t = t
        self.caso: Caso | None = None
        self.desenho: Desenho | None = None
        self.textos_cotas: list[str] = []
        self.cena = QGraphicsScene(self)
        self.vista = VistaDesenho(self.cena)
        self.titulo = QLabel()
        self.botao_ajustar = QPushButton()
        self.botao_exportar = QPushButton()
        self.botao_ajustar.clicked.connect(self.vista.ajustar)
        self.botao_exportar.clicked.connect(self._exportar_dialogo)
        topo = QHBoxLayout()
        topo.addWidget(self.titulo, 1)
        topo.addWidget(self.botao_ajustar)
        topo.addWidget(self.botao_exportar)
        self.legenda = QTableWidget(0, 3)
        self.legenda.horizontalHeader().setStretchLastSection(True)
        sem_quebra(self.legenda, COLUNAS_MEDIDAS)
        self.legenda.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.notas = rotulo_longo("")
        coluna = QVBoxLayout(self)
        coluna.addLayout(topo)
        coluna.addWidget(self.vista, 1)       # o desenho fica com a sobra: é a área de trabalho
        coluna.addWidget(self.legenda)
        coluna.addWidget(self.notas)
        self._ajustar_legenda()
        self.traduzir(t)

    def _ajustar_legenda(self) -> None:
        """A altura da legenda é a das suas linhas (todas à vista), nunca abaixo do mínimo funcional."""
        cabecalho = self.legenda.horizontalHeader().sizeHint().height()
        linhas = sum(self.legenda.rowHeight(i) for i in range(self.legenda.rowCount()))
        self.legenda.setFixedHeight(max(MINIMO_LEGENDA, cabecalho + linhas + 2 * self.legenda.frameWidth()))

    # ---- os textos ------------------------------------------------------------------------------
    def traduzir(self, t: Tradutor) -> None:
        self.t = t
        self.botao_ajustar.setText(t("ui.des.ajustar"))
        self.botao_exportar.setText(t("ui.des.exportar"))
        self.legenda.setHorizontalHeaderLabels([t("ui.resultados.grandeza"), t("ui.resultados.valor"),
                                                t("ui.des.unidade")])
        self.mostrar(self.caso)

    # ---- o desenho ------------------------------------------------------------------------------
    def mostrar(self, caso: Caso | None) -> None:
        """Desenha o componente do caso; sem caso, a vista fica vazia com o convite; com erro, o erro."""
        t = self.t
        self.caso = caso
        self.desenho = None
        self.textos_cotas = []
        self.cena.clear()
        self.legenda.setRowCount(0)
        self._ajustar_legenda()
        if caso is None:
            self.titulo.setText(t("ui.des.sem_caso"))
            self.notas.setText("")
            self.botao_exportar.setEnabled(False)
            return
        try:
            desenho = desenhar_caso(caso)
        except ErroEntrada as erro:
            self.titulo.setText(t("ui.des.erro", erro=t(erro.chave, **erro.params)))
            self.notas.setText("")
            self.botao_exportar.setEnabled(False)
            return
        self.desenho = desenho
        self.titulo.setText(t("ui.des.titulo", componente=t("componente." + desenho.componente)))
        self.textos_cotas = cena_qt.desenhar(self.cena, desenho, t)
        self.legenda.setRowCount(len(desenho.legenda))
        for i, item in enumerate(desenho.legenda):
            for j, texto in enumerate((t(item.chave), repr(item.valor), item.unidade)):
                self.legenda.setItem(i, j, QTableWidgetItem(texto))
        self.legenda.resizeColumnsToContents()
        for coluna in COLUNAS_MEDIDAS:  # a largura medida pelo programa, não só a dica do estilo (BUGS.md §11)
            self.legenda.setColumnWidth(coluna, largura_coluna(self.legenda, coluna))
        self.legenda.horizontalHeader().setStretchLastSection(True)
        self._ajustar_legenda()
        self.notas.setText("\n".join(t(chave) for chave in desenho.notas))
        self.botao_exportar.setEnabled(True)
        self.vista.ajustar()

    # ---- a exportação ---------------------------------------------------------------------------
    def _exportar_dialogo(self) -> None:
        caminho, _ = QFileDialog.getSaveFileName(self, self.t("ui.des.exportar_titulo"), "",
                                                 self.t("ui.exportar.filtro"))
        if caminho:
            self.exportar(Path(caminho))

    def exportar(self, caminho: Path) -> None:
        """Grava a cena pela extensão: .png, .svg ou .pdf (outra extensão é recusada com ValueError)."""
        fonte = self.cena.itemsBoundingRect()
        folga = MARGEM * max(fonte.width(), fonte.height(), 1.0)
        fonte = fonte.adjusted(-folga, -folga, folga, folga)
        sufixo = caminho.suffix.lower()
        if sufixo == ".png":
            escala = LARGURA_PNG / max(fonte.width(), fonte.height())
            imagem = QImage(max(1, round(fonte.width() * escala)), max(1, round(fonte.height() * escala)),
                            QImage.Format.Format_ARGB32)
            imagem.fill(QColor("white"))
            pintor = QPainter(imagem)
            pintor.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            self.cena.render(pintor, QRectF(0, 0, imagem.width(), imagem.height()), fonte)
            pintor.end()
            if not imagem.save(str(caminho)):
                raise OSError(str(caminho))
        elif sufixo == ".svg":
            gerador = QSvgGenerator()
            gerador.setFileName(str(caminho))
            gerador.setSize(QSize(round(fonte.width()), round(fonte.height())))
            gerador.setViewBox(QRectF(0, 0, fonte.width(), fonte.height()))
            pintor = QPainter(gerador)
            self.cena.render(pintor, QRectF(0, 0, fonte.width(), fonte.height()), fonte)
            pintor.end()
        elif sufixo == ".pdf":
            escritor = QPdfWriter(str(caminho))
            escritor.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
            escritor.setPageOrientation(QPageLayout.Orientation.Landscape)
            pintor = QPainter(escritor)
            self.cena.render(pintor, QRectF(0, 0, escritor.width(), escritor.height()), fonte)
            pintor.end()
        else:
            raise ValueError(sufixo)
