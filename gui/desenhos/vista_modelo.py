"""A aba Model: o desenho cotado do componente do caso (core/geometria/), a legenda com os valores exatos e as
notas. O desenho nasce do Caso — não precisa da conta — e se refaz ao abrir o projeto, ao calcular e ao trocar a
língua. Uma entrada que o domínio recusa (ErroEntrada) mostra o erro no lugar do desenho, nunca um desenho
inventado.

A legenda é uma tabela (a grandeza, o valor em repr, a unidade): o número exato mora nela e nas cotas. A origem
de cada valor (a equação) fica no domínio e na documentação: a tela não leva número de secção (remember.md,
regra 8). A exportação grava a cena em PNG, SVG ou PDF pela extensão escolhida.
"""
from __future__ import annotations

import copy
from collections.abc import Callable
from pathlib import Path

from PyQt6.QtCore import QRectF, QSize, Qt
from PyQt6.QtGui import (
    QColor,
    QIcon,
    QImage,
    QPageLayout,
    QPageSize,
    QPainter,
    QPdfWriter,
    QPixmap,
    QResizeEvent,
    QWheelEvent,
)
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
from core.dnv.riser import ResultadoRiser
from core.dnv.rota import ResultadoRota
from core.geometria import arranjo as arranjo_geo
from core.geometria import desenho_riser, isometrico
from core.geometria import riser as riser_geo
from core.geometria.primitivas import Desenho
from core.geometria.riser import EntradasRiser
from core.geometria.rota import Rota, deflexoes, itens
from gui.desenhos import cena as cena_qt
from gui.desenhos import escala
from gui.widgets.formatacao import nome_item_rota, texto_motivo, unidade
from gui.widgets.accessible_window import CaixaEscolha, rotulo_longo
from gui.widgets.colunas import largura_coluna, sem_quebra
from idiomas import Tradutor

MINIMO_VISTA = QSize(240, 160)    # o mínimo FUNCIONAL do desenho (regra H)
MINIMO_LEGENDA = 90
MAXIMO_LINHAS_LEGENDA = 8         # acima disso a legenda rola (a rota: uma linha por componente)
COLUNAS_MEDIDAS = (0, 1)  # a grandeza e o valor, inteiros (BUGS.md §11); a unidade fica com a sobra
LARGURA_PNG = 2400                # px da imagem exportada (o lado maior)
FATOR_ZOOM = 1.15                 # por passo da roda do mouse
MARGEM = 0.08                    # a folga em volta do desenho, em fração do lado maior
ESPACO_ARRASTE = 2.0             # quanto a vista pode ser arrastada além do desenho, em lados maiores
DESENHOS_RISER = ("perfil", "secao")  # os dois desenhos do riser (a caixa de escolha; texto «ui.des.riser.<chave>»)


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
        # a área da cena bem maior que o desenho: arrastar o fundo move a vista também no ajuste inteiro (com a área
        # do tamanho do desenho, a vista ajustada não tinha para onde rolar e o arraste não fazia nada)
        lado = ESPACO_ARRASTE * max(caixa.width(), caixa.height())
        self.setSceneRect(caixa.adjusted(-lado, -lado, lado, lado))
        self.fitInView(caixa.adjusted(-folga, -folga, folga, folga), Qt.AspectRatioMode.KeepAspectRatio)

    def resizeEvent(self, evento: QResizeEvent) -> None:  # noqa: N802 (nome do Qt)
        super().resizeEvent(evento)
        self.ajustar()


class VistaModelo(QWidget):
    def __init__(self, t: Tradutor, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.t = t
        self.caso: Caso | None = None
        self.rota: Rota | ErroEntrada | None = None       # a rota mostrada (None = o componente de um caso)
        self.resultado_rota: ResultadoRota | None = None
        self.cores: dict[int, str] = {}                     # a cor de cada componente da rota, pela E_L,y
        self.desenho: Desenho | None = None
        self.textos_cotas: list[str] = []
        self.arranjo: dict[str, dict] = {}                  # onde o usuário deixou os textos e as cotas da rota
        self.ao_mudar_arranjo: Callable[[dict[str, dict]], None] | None = None
        # o riser mostrado: (as entradas ou o erro delas, o resultado, o caso da base); None = não é um riser
        self.riser: tuple[EntradasRiser | ErroEntrada, ResultadoRiser | None, Caso | None] | None = None
        self.cena = QGraphicsScene(self)
        self.vista = VistaDesenho(self.cena)
        self.titulo = QLabel()
        self.botao_ajustar = QPushButton()
        self.botao_exportar = QPushButton()
        self.botao_ajustar.clicked.connect(self.vista.ajustar)
        self.botao_exportar.clicked.connect(self._exportar_dialogo)
        self.botao_restaurar = QPushButton()   # só a rota: os textos e as cotas de volta ao lugar automático
        self.botao_restaurar.clicked.connect(self.restaurar_arranjo)
        self.botao_restaurar.setVisible(False)
        self.escolha_desenho = CaixaEscolha()   # só o riser: o perfil ou a seção transversal
        self.escolha_desenho.setVisible(False)
        self.escolha_desenho.currentIndexChanged.connect(lambda _i: self._desenhar_riser())
        topo = QHBoxLayout()
        topo.addWidget(self.titulo, 1)
        topo.addWidget(self.escolha_desenho)
        topo.addWidget(self.botao_ajustar)
        topo.addWidget(self.botao_restaurar)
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
        """A altura da legenda é a das suas linhas, nunca abaixo do mínimo funcional e nunca acima de
        MAXIMO_LINHAS_LEGENDA linhas: a rota tem uma linha por componente, e a legenda inteira à vista espremia o
        desenho (captura da fase 3); além do teto, a legenda rola e o desenho continua a área de trabalho."""
        cabecalho = self.legenda.horizontalHeader().sizeHint().height()
        linhas = sum(self.legenda.rowHeight(i) for i in range(min(self.legenda.rowCount(), MAXIMO_LINHAS_LEGENDA)))
        self.legenda.setFixedHeight(max(MINIMO_LEGENDA, cabecalho + linhas + 2 * self.legenda.frameWidth()))

    # ---- os textos ------------------------------------------------------------------------------
    def traduzir(self, t: Tradutor) -> None:
        self.t = t
        self.botao_ajustar.setText(t("ui.des.ajustar"))
        self.botao_exportar.setText(t("ui.des.exportar"))
        self.botao_restaurar.setText(t("ui.des.restaurar"))
        self.legenda.setHorizontalHeaderLabels([t("ui.resultados.grandeza"), t("ui.resultados.valor"),
                                                t("ui.des.unidade")])
        atual = self.escolha_desenho.currentData() or "perfil"
        self.escolha_desenho.blockSignals(True)
        self.escolha_desenho.clear()
        for chave in DESENHOS_RISER:
            self.escolha_desenho.addItem(t("ui.des.riser." + chave), chave)
        self.escolha_desenho.setCurrentIndex(self.escolha_desenho.findData(atual))
        self.escolha_desenho.blockSignals(False)
        if self.riser is not None:
            self._desenhar_riser()
        elif self.rota is not None:
            self.mostrar_rota(self.rota, self.resultado_rota, self.arranjo, self.ao_mudar_arranjo)
        else:
            self.mostrar(self.caso)

    # ---- o desenho ------------------------------------------------------------------------------
    def mostrar(self, caso: Caso | None) -> None:
        """Desenha o componente do caso; sem caso, a vista fica vazia com o convite; com erro, o erro."""
        t = self.t
        self.caso = caso
        self.rota, self.resultado_rota, self.cores = None, None, {}
        self.riser = None
        self.escolha_desenho.setVisible(False)
        self.arranjo, self.ao_mudar_arranjo = {}, None
        self.botao_restaurar.setVisible(False)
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

    # ---- o isométrico da rota -------------------------------------------------------------------
    def mostrar_rota(self, rota: Rota | ErroEntrada, resultado: ResultadoRota | None,
                     arranjo: dict[str, dict] | None = None,
                     ao_mudar_arranjo: Callable[[dict[str, dict]], None] | None = None) -> None:
        """O isométrico da rota (core/geometria/isometrico.py). Com o cálculo, cada componente pintado pela E_L,y
        (gui/desenhos/escala.py) e a legenda com o valor exato e a cor de cada um; sem ele, tudo neutro.

        `arranjo` (core/geometria/arranjo.py): onde o usuário deixou os textos e as cotas; arrastar um deles chama
        `ao_mudar_arranjo` com o arranjo NOVO inteiro (a janela principal o guarda na análise)."""
        t = self.t
        self.caso = None
        self.riser = None
        self.escolha_desenho.setVisible(False)
        self.rota, self.resultado_rota = rota, resultado
        self.arranjo = arranjo_geo.validar(arranjo or {})
        self.ao_mudar_arranjo = ao_mudar_arranjo
        self.desenho = None
        self.textos_cotas = []
        self.cores = {}
        self.cena.clear()
        self.legenda.setRowCount(0)
        if isinstance(rota, ErroEntrada):
            self.titulo.setText(t("ui.des.erro", erro=texto_motivo(rota, t)))
            self.notas.setText("")
            self.botao_exportar.setEnabled(False)
            self.botao_restaurar.setVisible(False)
            self._ajustar_legenda()
            return
        desenho = isometrico.desenhar(rota)
        self.desenho = desenho
        self.titulo.setText(t("ui.des.titulo_rota", linha=t("ui.rota.linha." + rota.linha)))
        taxas = {i: c.resultado.e_ly_mm_ano for i, c in enumerate(resultado.itens)
                 if c.resultado.e_ly_mm_ano is not None} if resultado is not None else {}
        self.cores = escala.cores(taxas)
        self.textos_cotas = cena_qt.desenhar(self.cena, desenho, t, self.cores, self.arranjo, self._ao_mover)
        linhas: list[tuple[str, str, str, str | None]] = [(t(i.chave), repr(i.valor), i.unidade, None)
                                                          for i in desenho.legenda]
        for numero, delta in enumerate(deflexoes(rota), start=1):
            if delta is not None:
                linhas.append((t("ui.rota.leg.deflexao", n=numero), repr(delta), "°", None))
        u = f"{t('res.e_ly_mm_ano')} [{unidade('mm/ano', t)}]"
        for i, item in enumerate(itens(rota)):
            valor = taxas.get(i)
            linhas.append((f"{nome_item_rota(item, t)} — {u}", "" if valor is None else repr(valor),
                           unidade("mm/ano", t), self.cores.get(i)))
        self.legenda.setRowCount(len(linhas))
        for i, (nome, valor, unid, cor) in enumerate(linhas):
            for j, texto in enumerate((nome, valor, unid)):
                celula = QTableWidgetItem(texto)
                if j == 0 and cor is not None:
                    celula.setIcon(_amostra(cor))
                self.legenda.setItem(i, j, celula)
        self.legenda.resizeColumnsToContents()
        for coluna in COLUNAS_MEDIDAS:
            self.legenda.setColumnWidth(coluna, largura_coluna(self.legenda, coluna))
        self.legenda.horizontalHeader().setStretchLastSection(True)
        self._ajustar_legenda()
        notas = [t(chave) for chave in desenho.notas]
        notas.append(t("des.nota.rota_cores") if resultado is not None else t("des.nota.rota_sem_cor"))
        notas.append(t("ui.des.nota_arrastar"))
        self.notas.setText("\n".join(notas))
        self.botao_exportar.setEnabled(True)
        self.botao_restaurar.setVisible(True)
        self.botao_restaurar.setEnabled(bool(self.arranjo))
        self.vista.ajustar()

    # ---- o riser flexível -----------------------------------------------------------------------
    def mostrar_riser(self, entradas: EntradasRiser | ErroEntrada, resultado: ResultadoRiser | None,
                      base: Caso | None, arranjo: dict[str, dict] | None = None,
                      ao_mudar_arranjo: Callable[[dict[str, dict]], None] | None = None) -> None:
        """O riser (core/geometria/desenho_riser.py): o PERFIL ou a SEÇÃO, pela caixa ao lado do título. Com o raio
        do perfil na conta, cada trecho pintado pela E_L,y do seu ponto de baixo; com o MBR de projeto, neutro.
        `base`: o caso da análise de erosão base (o D e o MBR); None quando ela falta ou não é lida. O arranjo e
        `ao_mudar_arranjo` como na rota (os textos do perfil e da seção num arranjo só)."""
        self.caso = None
        self.rota, self.resultado_rota = None, None
        self.riser = (entradas, resultado, base)
        self.arranjo = arranjo_geo.validar(arranjo or {})
        self.ao_mudar_arranjo = ao_mudar_arranjo
        self.escolha_desenho.setVisible(True)
        self._desenhar_riser()

    def _sem_desenho(self, titulo: str) -> None:
        self.titulo.setText(titulo)
        self.notas.setText("")
        self.botao_exportar.setEnabled(False)
        self.botao_restaurar.setVisible(False)
        self._ajustar_legenda()

    def _preencher_legenda(self, linhas: list[tuple[str, str, str, str | None]]) -> None:
        self.legenda.setRowCount(len(linhas))
        for i, (nome, valor, unid, cor) in enumerate(linhas):
            for j, texto in enumerate((nome, valor, unid)):
                celula = QTableWidgetItem(texto)
                if j == 0 and cor is not None:
                    celula.setIcon(_amostra(cor))
                self.legenda.setItem(i, j, celula)
        self.legenda.resizeColumnsToContents()
        for coluna in COLUNAS_MEDIDAS:
            self.legenda.setColumnWidth(coluna, largura_coluna(self.legenda, coluna))
        self.legenda.horizontalHeader().setStretchLastSection(True)
        self._ajustar_legenda()

    def _desenhar_riser(self) -> None:
        if self.riser is None:
            return
        t = self.t
        entradas, resultado, base = self.riser
        self.desenho = None
        self.textos_cotas = []
        self.cores = {}
        self.cena.clear()
        self.legenda.setRowCount(0)
        if isinstance(entradas, ErroEntrada):
            self._sem_desenho(t("ui.des.erro", erro=texto_motivo(entradas, t)))
            return
        secao = self.escolha_desenho.currentData() == "secao"
        linhas: list[tuple[str, str, str, str | None]] = []
        if secao:
            if base is None:
                self._sem_desenho(t("ui.des.riser.sem_base"))
                return
            desenho = desenho_riser.desenhar_secao(base.d, entradas.camadas)
            titulo = t("ui.des.titulo_secao")
        else:
            try:
                perfil = resultado.perfil if resultado is not None else riser_geo.perfil(entradas)
            except ErroEntrada as erro:
                self._sem_desenho(t("ui.des.erro", erro=texto_motivo(erro, t)))
                return
            desenho = desenho_riser.desenhar_perfil(perfil)
            titulo = t("ui.des.titulo_riser")
            if resultado is not None and resultado.pontos:
                self.cores = escala.cores({c.ponto.numero - 1: c.resultado.e_ly_mm_ano for c in resultado.pontos
                                           if c.resultado.e_ly_mm_ano is not None})
        self.desenho = desenho
        self.titulo.setText(titulo)
        self.textos_cotas = cena_qt.desenhar(self.cena, desenho, t, self.cores, self.arranjo, self._ao_mover)
        linhas += [(t(i.chave), repr(i.valor), i.unidade, None) for i in desenho.legenda]
        if not secao:
            if base is not None:
                linhas.append((t("des.leg.riser.mbr"), repr(base.mbr), "m", None))
            linhas.append((t("des.leg.riser.r_conta"),
                           t("ui.riser.r_local" if entradas.r_do_perfil else "ui.riser.r_mbr"), "", None))
            if resultado is not None and resultado.resultado.e_ly_mm_ano is not None:
                gov = resultado.governante   # None com o MBR de projeto: uma conta só, não há ponto que governa
                rotulo = (t("res.e_ly_mm_ano") if gov is None
                          else f"{t('res.e_ly_mm_ano')} — {t('des.leg.riser.governa')} {gov.ponto.numero}")
                cor = self.cores.get(gov.ponto.numero - 1) if gov is not None else None
                linhas.append((rotulo, repr(resultado.resultado.e_ly_mm_ano), unidade("mm/ano", t), cor))
        self._preencher_legenda(linhas)
        notas = [t(chave) for chave in desenho.notas]
        if not secao:
            notas.append(t("des.nota.riser_cores") if self.cores else t("des.nota.riser_sem_cor"))
        notas.append(t("ui.des.nota_arrastar_riser"))
        self.notas.setText("\n".join(notas))
        self.botao_exportar.setEnabled(True)
        self.botao_restaurar.setVisible(True)
        self.botao_restaurar.setEnabled(bool(self.arranjo))
        self.vista.ajustar()

    def _ao_mover(self, tipo: str, ident: str, valor: object) -> None:
        """Um texto ou uma cota solto num lugar novo: o arranjo novo vai à janela principal (que o guarda na
        análise). O desenho NÃO se refaz: o item já está onde o mouse o deixou."""
        if tipo == "rotulo":
            self.arranjo = arranjo_geo.com_rotulo(self.arranjo, ident, valor)
        else:
            self.arranjo = arranjo_geo.com_cota(self.arranjo, ident, valor)
        self.botao_restaurar.setEnabled(True)
        if self.ao_mudar_arranjo is not None:
            self.ao_mudar_arranjo(copy.deepcopy(self.arranjo))

    def restaurar_arranjo(self) -> None:
        """Todos os textos e cotas de volta ao lugar automático (o arranjo vazio)."""
        if not self.arranjo:
            return
        if self.riser is not None:
            self.mostrar_riser(*self.riser, {}, self.ao_mudar_arranjo)
        elif self.rota is not None and not isinstance(self.rota, ErroEntrada):
            self.mostrar_rota(self.rota, self.resultado_rota, {}, self.ao_mudar_arranjo)
        else:
            return
        if self.ao_mudar_arranjo is not None:
            self.ao_mudar_arranjo({})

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


def _amostra(cor: str) -> QIcon:
    """O quadradinho da cor de um componente na legenda."""
    imagem = QPixmap(12, 12)
    imagem.fill(QColor(cor))
    return QIcon(imagem)
