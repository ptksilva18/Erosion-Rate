"""A aba Model: o desenho cotado do componente do caso (core/geometria/), a legenda com os valores exatos e as
notas. A rota, o riser, a abertura de choke e a preparação do CFD têm os seus desenhos (a caixa ao lado do título escolhe
entre o 2D e a vista 3D); a abertura de choke, um corte ESQUEMÁTICO do choke de gaiola, sem medidas (a análise não tem nenhuma);
uma análise com base e sem desenho próprio (a vazão de areia pela sonda, a gestão de areia) mostra o componente da
base, com uma nota que o diz; um tipo de análise sem desenho diz qual é (BUGS.md §24). O desenho nasce do Caso — não
precisa da conta — e se refaz ao abrir o projeto, ao calcular e ao trocar a língua. Uma entrada que o domínio recusa
(ErroEntrada) mostra o erro no lugar do desenho, nunca um desenho inventado.

A legenda é uma tabela (a grandeza, o valor, a unidade): o valor com as casas decimais da tela e o exato (repr) na
dica e no Copy (D-2026-12-19-4); as cotas do mesmo jeito, com o exato na dica do texto. A origem
de cada valor (a equação) fica no domínio e na documentação: a tela não leva número de secção (remember.md,
regra 8). A exportação grava a cena em PNG, SVG ou PDF pela extensão escolhida.
"""
from __future__ import annotations

import copy
from collections.abc import Callable
from pathlib import Path
from typing import Any

from PyQt6.QtCore import QRectF, QSize, Qt, QTimer
from PyQt6.QtGui import (
    QColor,
    QIcon,
    QImage,
    QKeyEvent,
    QMouseEvent,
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
    QGraphicsItem,
    QGraphicsScene,
    QGraphicsView,
    QHBoxLayout,
    QPushButton,
    QSizePolicy,
    QStackedWidget,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)

from core import parametros_campos
from core.cfd import cena_campos, cena_erosao, desenho_campos, desenho_choke
from core.cfd import desenho as cfd_desenho
from core.cfd.caso_cfd import Identidade
from core.cfd.caso_escoamento import LAMINAR
from core.cfd.cena import cena_cfd
from core.cfd.cena_malha import cena_malha
from core.cfd.desenho_malha import desenhar_secao as desenhar_secao_da_malha
from core.cfd.desenho_malha_corte import desenhar_corte as desenhar_corte_da_malha
from core.cfd.dominio import ResultadoCFD
from core.cfd.resultado_escoamento import CamposDaMalha
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from core.geometria.desenho_componente import desenhar as desenhar_caso
from core.dnv.riser import ResultadoRiser
from core.dnv.rota import ResultadoRota
from core.geometria import arranjo as arranjo_geo
from core.dnv.choke_abertura import Abertura
from core.geometria import camadas_3d, cena3d, choke_3d, choke_corte, componente_3d, corte_camadas, desenho_riser, isometrico
from core.geometria import riser as riser_geo
from core.geometria.exibicao import Exibicao
from core.geometria.primitivas import Desenho
from core.geometria.riser import EntradasRiser
from core.geometria.rota import Rota, deflexoes, itens
from gui.desenhos import cena as cena_qt
from gui.desenhos import escala, svg_traco
from gui.desenhos.vista_cores import CoresNaVista, Linha
from gui.desenhos.vista_equacoes import EquacoesDoModelo, EquacoesNaVista, e_de_equacao
from gui.desenhos.vista_instantes import DO_TEMPO, InstantesNaVista
from gui.desenhos.vista_recuo import DO_RECUO, RecuoNaVista
from gui.graficos.erosao_cfd import DadosDaErosao
from gui.graficos.recuo_cfd import DadosDoRecuo
from gui.leitor import Leitura
from gui.tipos import linhas_cfd
from gui.vista3d.navegador import CTRL_MOVE, SHIFT_MOVE
from gui.vista3d.vista3d import Vista3D
from gui.widgets import celulas, texto_camadas
from gui.widgets.formatacao import nome_item_rota, texto_motivo, unidade
from gui.widgets.accessible_window import CaixaEscolha, rotulo_longo
from gui.widgets.colunas import largura_coluna, sem_quebra
from gui.widgets.textos import Chave
from idiomas import Tradutor

MINIMO_VISTA = QSize(240, 160)    # o mínimo FUNCIONAL do desenho (regra H)
MINIMO_LEGENDA = 90
MAXIMO_LINHAS_LEGENDA = 8         # acima disso a legenda rola (a rota: uma linha por componente)
FRACAO_LEGENDA = 0.3              # e acima desta parte da altura do painel também: a tela pequena
COLUNAS_MEDIDAS = (0, 1)  # a grandeza e o valor, inteiros (BUGS.md §11); a unidade fica com a sobra
LARGURA_PNG = 2400                # px da imagem exportada (o lado maior)
# O SVG e o PDF (BUGS.md §25): os textos e as setas das cotas têm o tamanho da TELA (ItemIgnoresTransformations, em
# px do dispositivo), não o do desenho. O SVG desenha-se numa folha de LARGURA_SVG unidades no lado maior (a ordem de
# grandeza da vista na tela) e o PDF a RESOLUCAO_PDF pontos por polegada (a da tela): o texto fica na proporção que
# tem na vista. O PNG é a folha do SVG com LARGURA_PNG/LARGURA_SVG pontos da imagem por unidade: o mesmo desenho, com
# os textos na mesma proporção (BUGS.md §42). Antes, o SVG tinha o tamanho da cena (a rota, o riser e o choke: dezenas de milhares de unidades, o
# texto de 9 sumia) e o PDF saía a 1200 ppp (o padrão do QPdfWriter: o texto com 0.7 pt, invisível).
LARGURA_SVG = 1200
RESOLUCAO_PDF = 96
ITERACOES_AREA = 20              # o teto das voltas de `area_com_textos`
MENOR_ESCALA = 1.0 / 3.0         # a do ajuste da tela, em partes da que o desenho teria sem os textos (`area_com_textos`)
FATOR_ZOOM = 1.15                 # por passo da roda do mouse
MARGEM = 0.08                    # a folga em volta do desenho, em fração do lado maior
BORDA_DO_AJUSTE = 2              # os px que o ajuste do Qt deixa de cada lado
ESPACO_ARRASTE = 2.0             # quanto a vista pode ser arrastada além do desenho, em lados maiores
DESENHOS_COMPONENTE = ("cotado", "vista3d")          # os do componente de uma análise de erosão («ui.des.componente.<chave>»)
DAS_CAMADAS = CORTE_CAMADAS, CAMADAS_3D = "corte", "camadas3d"     # só de um riser com camadas (core/geometria/corte_camadas.py, camadas_3d.py)
DESENHOS_RISER = ("perfil", "secao", *DAS_CAMADAS, "vista3d")  # os desenhos do riser (a caixa de escolha; «ui.des.riser.<chave>»)
DESENHOS_ROTA = ("isometrico", "vista3d")          # os da rota («ui.des.rota.<chave>»)
DESENHOS_CHOKE = ("corte", "vista3d")              # os da abertura de choke («ui.des.choke.<chave>»)
DA_MALHA = MALHA_CORTE, MALHA_SECAO, MALHA_3D = "malha_corte", "malha_secao", "malha_3d"
# os do escoamento calculado: o desenho → o campo dele, no corte (core/cfd/desenho_campos.py) ou na parede em 3D
# (core/cfd/cena_campos.py)
CAMPO_SECAO = "campo_secao"
CAMPOS_CORTE = {"campo_velocidade": desenho_campos.VELOCIDADE, "campo_pressao": desenho_campos.PRESSAO}
CAMPOS_3D = {"campo_tensao": cena_campos.TENSAO, "campo_pressao_3d": cena_campos.PRESSAO, "campo_y_mais": cena_campos.Y_MAIS}
DO_CAMPO = ("campo_velocidade", "campo_pressao", CAMPO_SECAO, *CAMPOS_3D)     # e os de DO_TEMPO, em gui/desenhos/vista_instantes.py
DA_EROSAO = MAPA_EROSAO, CAMINHOS = "mapa_erosao", "caminhos"           # os da areia (core/cfd/cena_erosao.py), em 3D
DESENHOS_CFD = ("registro", "corte", "vista3d", *DA_MALHA, *DO_CAMPO, *DO_TEMPO, *DA_EROSAO, *DO_RECUO)   # os da análise de CFD («ui.des.cfd.<chave>»)
DESENHOS = {"componente": DESENHOS_COMPONENTE, "rota": DESENHOS_ROTA, "riser": DESENHOS_RISER, "choke": DESENHOS_CHOKE, "cfd": DESENHOS_CFD}
VISTA_3D = "vista3d"
TECLAS_DO_ESQUEMA = {CTRL_MOVE: ("Ctrl", "Shift"), SHIFT_MOVE: ("Shift", "Ctrl")}       # (a que move, a que aproxima)
COR_ALVO_MALHA = "#f0b429"      # a parede-alvo na malha 3D: a cor da perda ali não compara nada
# as cores das peças do esquema 3D do choke (core/geometria/choke_3d.py: o item de cada peça; os nomes vão nos textos
# do 3D); a entrada e a saída (LINHAS) na cor clara dos tubos
CORES_CHOKE = {choke_3d.CORPO: "#9aa5b1", choke_3d.GAIOLA: "#2c7bb6", choke_3d.OBTURADOR: "#f0b429",
               choke_3d.JANELAS: "#1f2933", choke_3d.LINHAS: "#cbd2d9"}
# as da guarnição dele no corte do CFD em 3D (core/cfd/desenho_choke.py): por cima das da perda
CORES_GUARNICAO = {desenho_choke.GAIOLA: CORES_CHOKE[choke_3d.GAIOLA], desenho_choke.OBTURADOR: CORES_CHOKE[choke_3d.OBTURADOR],
                   desenho_choke.JANELAS: CORES_CHOKE[choke_3d.JANELAS]}
# as do componente em 3D (core/geometria/componente_3d.py): as mesmas do desenho cotado dele, com a parede na cor clara
CORES_COMPONENTE = {componente_3d.EXPOSTA: "#d92d20", componente_3d.PECA: "#9aa5b1", componente_3d.ESCOAMENTO: "#2563eb",
                    componente_3d.TRAJETORIA: "#f0b429"}


TITULOS_DO_DUTO = {"secao": "ui.des.titulo_secao", CORTE_CAMADAS: "ui.des.titulo_corte_camadas", CAMADAS_3D: "ui.des.titulo_camadas_3d"}
# as camadas de um duto flexível em 3D: os metais em cinza e azul, os polímeros em cores quentes, as fitas claras
CORES_CAMADAS = {"carcaca": "#aab4bf", "barreira_pressao": "#e3a14f", "armadura_pressao": "#6f8fb3", "anticolapso": "#e3a14f", "capa_intermediaria": "#e8b878",
                 "fita_antidesgaste": "#efe3c8", "armadura_tracao": "#8195ab", "antiflambagem": "#f2d36b", "isolamento": "#9cc49b", "capa_externa": "#4b5563",
                 "camada_externa": "#6b7280"}


def area_com_textos(cena: QGraphicsScene, escala_de: Callable[[QRectF], float], menor: float = 0.0) -> QRectF:
    """A área da cena com o desenho, os textos dele e a folga MARGEM em volta, numa tela ou numa folha (BUGS.md §25 e §51).

    Os textos têm o tamanho da TELA (ItemIgnoresTransformations): medem o mesmo número de px do dispositivo qualquer que seja a escala, e a área que
    ocupam NA CENA é esse tamanho dividido pela escala k = escala_de(área) [px do dispositivo por unidade da cena]. `itemsBoundingRect` os conta com k
    = 1: num desenho pequeno, como a parede de um duto, eles pareciam maiores do que são e o desenho encolhia; num grande, um texto na borda saía
    cortado. A escala depende da área, e a área dos textos, da escala: repete-se até a área não mudar, ITERACOES_AREA vezes no máximo.

    `menor`: a escala não desce abaixo desta parte da que o desenho teria sem os textos. Quando eles são maiores que a janela, são eles que saem dela,
    e não o desenho que some."""
    fixos, base = [], QRectF()
    for item in cena.items():
        if not item.isVisible():
            continue
        if item.flags() & QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations:
            # o ponto na cena (`scenePos` somaria a ele a translação da peça, que é em px) e, a partir dele, o retângulo em px do dispositivo
            de_sempre = item.transform().mapRect(item.boundingRect())
            fixos.append((item.pos(), item.caixa_na_escala if isinstance(item, cena_qt.TextoDoDesenho) and item.raio else lambda _k, r=de_sempre: r))
        else:
            base = base.united(item.sceneBoundingRect())

    def com_folga(caixa: QRectF) -> QRectF:
        folga = MARGEM * max(caixa.width(), caixa.height(), 1.0)
        return caixa.adjusted(-folga, -folga, folga, folga)

    sozinho = area = com_folga(base)
    for _ in range(ITERACOES_AREA):
        k, caixa = escala_de(area), QRectF(base)
        for p, r in ((p, caixa_em(k)) for p, caixa_em in fixos):
            caixa = caixa.united(QRectF(p.x() + r.left() / k, p.y() + r.top() / k, r.width() / k, r.height() / k))
        nova = com_folga(caixa)
        if nova == area:
            break
        area = nova
    if escala_de(area) < menor * escala_de(sozinho):
        dx, dy = (lado * (1.0 / menor - 1.0) / 2.0 for lado in (sozinho.width(), sozinho.height()))
        return sozinho.adjusted(-dx, -dy, dx, dy)
    return area


class VistaDesenho(QGraphicsView):
    """A vista do desenho 2D. Enquanto ela está AJUSTADA (o ajuste inteiro foi o último a mexer nela: o desenho novo
    ou o «Fit view»), mudar de tamanho refaz o ajuste e o desenho continua inteiro à vista. Depois de um gesto do
    usuário que muda a vista — a roda (zoom), o arraste do fundo ou uma tecla que rola —, mudar de tamanho MANTÉM o
    zoom e o ponto do centro (DES-ZOOM-REDIMENSIONAR, D-2026-12-19-8; antes, todo redimensionamento voltava ao
    ajuste inteiro). Arrastar um texto ou uma cota não muda a vista: ela continua ajustada. O «Fit view» volta ao
    ajuste inteiro e à vista ajustada, como na vista 3D (D-2026-12-19-5, leitura 8)."""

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
        # com o zoom do usuário, mudar de tamanho guarda o ponto do CENTRO da vista (o padrão do Qt guardava o canto)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.ajustada = False
        self._antes_do_gesto: tuple | None = None

    def sizeHint(self) -> QSize:  # noqa: N802 (nome do Qt)
        """O mínimo funcional, como a vista 3D: o desenho é a área de trabalho e fica com a SOBRA da aba (o fator 1
        no layout). A dica do QGraphicsView é a da cena (com a folga do arraste, até 3/4 da tela); ela entrava na
        altura que a aba Model pede à área rolável (a altura para a largura, por causa das notas que quebram linha),
        a aba esticava para baixo da área visível e a legenda e as notas sumiam embaixo, roláveis — o print do dono
        do perfil 2D do riser, depois de passar pela vista 3D (BUGS.md §23)."""
        return QSize(MINIMO_VISTA)

    def _posicao(self) -> tuple:
        """O que define a vista: a rolagem e a transformação (o zoom)."""
        return self.horizontalScrollBar().value(), self.verticalScrollBar().value(), self.transform()

    def wheelEvent(self, evento: QWheelEvent) -> None:  # noqa: N802 (nome do Qt)
        passos = evento.angleDelta().y() / 120.0
        if passos:
            fator = FATOR_ZOOM ** passos
            self.scale(fator, fator)
            self.acertar_numeros()
            self.ajustada = False
        evento.accept()

    def mousePressEvent(self, evento: QMouseEvent) -> None:  # noqa: N802 (nome do Qt)
        self._antes_do_gesto = self._posicao()
        super().mousePressEvent(evento)

    def mouseReleaseEvent(self, evento: QMouseEvent) -> None:  # noqa: N802 (nome do Qt)
        super().mouseReleaseEvent(evento)
        if self._antes_do_gesto is not None and self._posicao() != self._antes_do_gesto:
            self.ajustada = False   # o fundo arrastado moveu a vista (um texto arrastado não move)
        self._antes_do_gesto = None

    def keyPressEvent(self, evento: QKeyEvent) -> None:  # noqa: N802 (nome do Qt)
        antes = self._posicao()
        super().keyPressEvent(evento)
        if self._posicao() != antes:
            self.ajustada = False

    def ajustar(self) -> None:
        if not self.scene().items():
            return
        largura, altura = (max(1, lado - 2 * BORDA_DO_AJUSTE) for lado in (self.viewport().width(), self.viewport().height()))
        area = area_com_textos(self.scene(), lambda r: min(largura / r.width(), altura / r.height()), MENOR_ESCALA)
        # a área da cena bem maior que o desenho: arrastar o fundo move a vista também no ajuste inteiro (com a área
        # do tamanho do desenho, a vista ajustada não tinha para onde rolar e o arraste não fazia nada)
        lado = ESPACO_ARRASTE * max(area.width(), area.height())
        self.setSceneRect(area.adjusted(-lado, -lado, lado, lado))
        self.fitInView(area, Qt.AspectRatioMode.KeepAspectRatio)
        self.acertar_numeros()
        self.ajustada = True

    def acertar_numeros(self) -> None:
        """Os números da faixa de cores que cabem na escala de agora (gui/desenhos/cena.py)."""
        cena_qt.acertar_numeros(self.scene(), self.transform().m11())

    def resizeEvent(self, evento: QResizeEvent) -> None:  # noqa: N802 (nome do Qt)
        super().resizeEvent(evento)   # sem ajuste: o centro fica (setResizeAnchor) e o zoom também
        if self.ajustada:
            self.ajustar()


class PilhaVisivel(QStackedWidget):
    """O desenho 2D ou a vista 3D no mesmo lugar, com a dica de tamanho da página À VISTA.

    O QStackedWidget dá a maior dica entre TODAS as páginas, as escondidas também. Com a vista 3D à vista, a dica do
    desenho 2D escondido (a cena dele sem a escala do ajuste: até 3/4 da tela) entrava na altura pedida pela aba
    Model, que a área rolável seguia: a vista 3D esticava para baixo da área visível, levando a legenda e as notas
    para fora da tela (captura da janela real, fase 5; BUGS.md §18 e). O mínimo é o funcional do desenho nos dois."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.currentChanged.connect(lambda _i: self.updateGeometry())

    def sizeHint(self) -> QSize:  # noqa: N802 (nome do Qt)
        pagina = self.currentWidget()
        return pagina.sizeHint() if pagina is not None else super().sizeHint()

    def minimumSizeHint(self) -> QSize:  # noqa: N802 (nome do Qt)
        pagina = self.currentWidget()
        dica = pagina.minimumSizeHint() if pagina is not None else super().minimumSizeHint()
        return dica.expandedTo(MINIMO_VISTA)


class VistaModelo(EquacoesNaVista, RecuoNaVista, InstantesNaVista, CoresNaVista, QWidget):
    def __init__(self, t: Tradutor, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.t = t
        self.caso: Caso | ErroEntrada | None = None         # o caso mostrado, ou o erro das entradas guardadas
        self.rota: Rota | ErroEntrada | None = None       # a rota mostrada (None = o componente de um caso)
        self.resultado_rota: ResultadoRota | None = None
        self.cores: dict[int, str] = {}                     # a cor de cada componente da rota, pela E_L,y
        self.desenho: Desenho | None = None
        self.textos_cotas: list[str] = []
        self.arranjo: dict[str, dict] = {}                  # onde o usuário deixou os textos e as cotas da rota
        self.ao_mudar_arranjo: Callable[[dict[str, dict]], None] | None = None
        # o riser mostrado: (as entradas ou o erro delas, o resultado, o caso da base); None = não é um riser
        self.riser: tuple[EntradasRiser | ErroEntrada, ResultadoRiser | None, Caso | None] | None = None
        self.base_rota: Caso | None = None                  # o caso da base da rota mostrada (o D e o D2 do 3D)
        self.cena3d: cena3d.Cena3D | None = None            # a cena 3D mostrada (None = um desenho 2D)
        # o desenho escolhido na caixa, lembrado por tipo de análise (trocar de análise não perde a escolha)
        self.escolhas: dict[str, str] = {tipo: desenhos[0] for tipo, desenhos in DESENHOS.items()}
        # a abertura de choke mostrada: (as entradas guardadas ou o erro delas, o resultado); None = não é um choke
        self.choke: tuple[dict | ErroEntrada, Abertura | None] | None = None
        # a análise de CFD mostrada: (o resultado, o erro, quem recebe o ponto quente clicado); None = não é uma
        self.cfd: tuple[ResultadoCFD | None, ErroEntrada | None, Callable[[Identidade], None] | None] | None = None
        # os campos do escoamento dela, lidos do disco só quando um desenho os pede; None = não há um que valha
        self.campos_fn: Callable[[], CamposDaMalha] | None = None
        self.erosao: DadosDaErosao | None = None
        self.recuo: DadosDoRecuo | None = None              # a conta da parede que recua
        self.sem_desenho_tipo: str | None = None            # o tipo de análise mostrado que não tem desenho
        self.nota_extra: Chave | None = None                # a nota do componente que é o da base de outra análise
        self.cena = QGraphicsScene(self)
        self.vista = VistaDesenho(self.cena)
        self.vista3d = Vista3D(t)
        self.barra3d = self.vista3d.comandos.barra()       # os botões da vista 3D, só com ela à vista
        self.barra3d.setVisible(False)
        self.vista3d.comandos.mudou_preferencia.connect(self._acertar_ajuda)
        self._ajuda = ""                                   # a dos gestos do 3D, como está nas notas
        self.pilha = PilhaVisivel()            # o desenho 2D ou a vista 3D, no mesmo lugar
        self.pilha.addWidget(self.vista)
        self.pilha.addWidget(self.vista3d)
        self._criar_instantes(t)
        self._criar_cores(t)
        self._criar_equacoes()
        self.titulo = rotulo_longo("")         # por cima dos botões: os da vista 3D precisam da largura toda
        self.titulo.setTextFormat(Qt.TextFormat.PlainText)     # o nome que o usuário dá a uma equação sai como ele o escreveu
        self.botao_ajustar = QPushButton()
        self.botao_exportar = QPushButton()
        self.botao_ajustar.clicked.connect(self._ao_pedir_ajuste)
        self.botao_exportar.clicked.connect(self._exportar_dialogo)
        self.botao_restaurar = QPushButton()   # só a rota: os textos e as cotas de volta ao lugar automático
        self.botao_restaurar.clicked.connect(self.restaurar_arranjo)
        self.botao_restaurar.setVisible(False)
        self.escolha_desenho = CaixaEscolha()   # a rota e o riser: qual desenho (DESENHOS_ROTA, DESENHOS_RISER)
        self.escolha_desenho.setVisible(False)
        self.escolha_desenho.currentIndexChanged.connect(lambda _i: self._ao_escolher())
        topo = QHBoxLayout()
        topo.addWidget(self.escolha_desenho)
        topo.addWidget(self.barra3d, 1)
        topo.addStretch(0)
        self.botoes = (self.cores_campo.botao, self.botao_equacoes, self.botao_ajustar, self.botao_restaurar, self.botao_exportar)
        for botao in self.botoes:
            topo.addWidget(botao)
        self.legenda = QTableWidget(0, 3)
        self.legenda.horizontalHeader().setStretchLastSection(True)
        sem_quebra(self.legenda, COLUNAS_MEDIDAS)
        celulas.instalar_copia(self.legenda, t)
        self.legenda.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.notas = rotulo_longo("")
        coluna = QVBoxLayout(self)
        coluna.addWidget(self.titulo)
        coluna.addLayout(topo)
        coluna.addWidget(self.pilha, 1)       # o desenho fica com a sobra: é a área de trabalho
        coluna.addWidget(self.barra)
        coluna.addWidget(self.legenda)
        coluna.addWidget(self.notas)
        self._ajustar_legenda()
        self.traduzir(t)

    def _ajustar_legenda(self) -> None:
        """A altura da legenda é a das suas linhas, nunca abaixo do mínimo funcional e nunca acima de
        MAXIMO_LINHAS_LEGENDA linhas nem de FRACAO_LEGENDA do painel: a rota tem uma linha por componente, e a legenda inteira à vista
        espremia o desenho (captura da fase 3; numa tela de 768 px as 8 linhas ainda o deixavam com menos altura que elas); além do teto,
        a legenda rola e o desenho continua a área de trabalho."""
        cabecalho = self.legenda.horizontalHeader().sizeHint().height()
        linhas = sum(self.legenda.rowHeight(i) for i in range(min(self.legenda.rowCount(), MAXIMO_LINHAS_LEGENDA)))
        teto = int(FRACAO_LEGENDA * self.height())
        self.legenda.setFixedHeight(max(MINIMO_LEGENDA, min(cabecalho + linhas + 2 * self.legenda.frameWidth(), teto)))

    def resizeEvent(self, evento: QResizeEvent) -> None:  # noqa: N802 (nome do Qt)
        super().resizeEvent(evento)
        self._ajustar_legenda()

    def _igualar_botoes(self) -> None:
        """Os botões por cima do desenho, todos na largura do texto mais comprido deles na língua da tela («Do mesmo tamanho dos
        outros», o dono, no print do botão das cores). Em 3D o «Reset layout» não aparece e não conta: em espanhol ele alargava os outros
        de 108 para 137 px, e a barra da vista perdia o lugar."""
        em_3d = self.em_3d()
        largura = max(botao.sizeHint().width() for botao in self.botoes if not (em_3d and botao is self.botao_restaurar))
        for botao in self.botoes:
            botao.setFixedWidth(largura)

    # ---- os textos ------------------------------------------------------------------------------
    def traduzir(self, t: Tradutor) -> None:
        self.t = t
        self.botao_ajustar.setText(t("ui.des.ajustar"))
        self.botao_exportar.setText(t("ui.des.exportar"))
        self.botao_restaurar.setText(t("ui.des.restaurar"))
        celulas.traduzir_copia(self.legenda, t)
        self.legenda.setHorizontalHeaderLabels([t("ui.resultados.grandeza"), t("ui.resultados.valor"),
                                                t("ui.des.unidade")])
        self.vista3d.traduzir(t)
        self.barra.traduzir(t)
        self.cores_campo.traduzir(t)
        self._traduzir_equacoes(t)
        self._igualar_botoes()
        if self.cfd is not None:
            self._desenhar_cfd()
        elif self.choke is not None:
            self._desenhar_choke()
        elif self.sem_desenho_tipo is not None:
            self.mostrar_sem_desenho(self.sem_desenho_tipo)
        elif self.riser is not None:
            self._desenhar_riser()
        elif self.rota is not None:
            self.mostrar_rota(self.rota, self.resultado_rota, self.arranjo, self.ao_mudar_arranjo, self.base_rota)
        else:
            self.mostrar(self.caso, self.nota_extra)

    def _popular_escolha(self, tipo: str | None, desenhos: tuple[str, ...] | None = None,
                         escolha: str | None = None) -> None:
        """A caixa de escolha com os desenhos do tipo («rota», «riser», «choke», «cfd»), na escolha lembrada dele; None a
        esconde. `desenhos` e `escolha`: só os que a análise mostrada tem, e o que se mostra (a escolha lembrada fica)."""
        self._largar_instantes()
        self._largar_cores()
        self.botao_equacoes.setVisible(tipo == "cfd" and self.cfd is not None and self.cfd[0] is not None and self.cfd[0].malha is not None)
        caixa = self.escolha_desenho
        caixa.blockSignals(True)
        caixa.clear()
        if tipo is not None:
            for chave in desenhos or DESENHOS[tipo]:
                caixa.addItem(self._nome_do_desenho(tipo, chave), chave)
            caixa.setCurrentIndex(caixa.findData(escolha or self.escolhas[tipo]))
        caixa.blockSignals(False)
        caixa.setVisible(tipo is not None)

    def escolher_desenho(self, chave: str) -> bool:
        """O desenho `chave` do que está à vista, como se o usuário o escolhesse na caixa; False quando ela não o tem."""
        i = self.escolha_desenho.findData(chave)
        if i >= 0:
            self.escolha_desenho.setCurrentIndex(i)
        return i >= 0

    def _ao_escolher(self) -> None:
        """Outro desenho na caixa: lembrado para o tipo e redesenhado."""
        escolha = self.escolha_desenho.currentData()
        if escolha is None:
            return
        if self.cfd is not None:
            self.escolhas["cfd"] = escolha
            self._desenhar_cfd()
        elif self.choke is not None:
            self.escolhas["choke"] = escolha
            self._desenhar_choke()
        elif self.riser is not None:
            self.escolhas["riser"] = escolha
            self._desenhar_riser()
        elif self.rota is not None:
            self.escolhas["rota"] = escolha
            self.mostrar_rota(self.rota, self.resultado_rota, self.arranjo, self.ao_mudar_arranjo, self.base_rota)
        else:
            self.escolhas["componente"] = escolha
            self.mostrar(self.caso, self.nota_extra)

    def em_3d(self) -> bool:
        """Se a vista 3D está à mostra (no lugar do desenho 2D)."""
        return self.pilha.currentWidget() is self.vista3d

    def ajustar(self) -> None:
        """Um desenho 2D novo, inteiro à vista; o mesmo com outras cores ou noutro instante fica onde o usuário o deixou. A vista 3D trata da câmera
        dela ao receber a cena."""
        if self.em_3d():
            return
        if self._no_lugar:
            self.vista.acertar_numeros()
        else:
            self.vista.ajustar()

    def _ao_pedir_ajuste(self) -> None:
        """O botão Fit view: no 3D, a cena inteira da direção em que se está a olhar."""
        if self.em_3d():
            self.vista3d.enquadrar()
        else:
            self.vista.ajustar()

    def _mostrar_3d(self, cena: cena3d.Cena3D | None, exibicao: Exibicao = Exibicao()) -> None:
        """A vista 3D com a cena (cada peça na cor do seu item, `self.cores`, e as de um campo do CFD pela `exibicao`) ou, com None, o desenho 2D."""
        self.cena3d = cena
        self.barra3d.setVisible(cena is not None and self.vista3d.gl is not None)
        self.pilha.setCurrentWidget(self.vista if cena is None else self.vista3d)
        self._igualar_botoes()
        if cena is None:
            return
        self.vista3d.mostrar(cena, self.cores, exibicao, self._no_lugar)
        self.botao_exportar.setEnabled(self.vista3d.gl is not None)   # sem OpenGL não há imagem para gravar

    def _notas_3d(self, cena: cena3d.Cena3D) -> list[str]:
        t = self.t
        self._ajuda = self._ajuda_dos_gestos(cena)
        return [t(chave, **dict(campos)) for chave, campos in cena.notas] + [self._ajuda]

    def _ajuda_dos_gestos(self, cena: cena3d.Cena3D) -> str:
        """Com as teclas do costume escolhido; o «Fit view» mostra a cena inteira ou, numa malha, volta ao alvo."""
        mover, aproximar = TECLAS_DO_ESQUEMA[self.vista3d.comandos.esquema()]
        return self.t("ui.des3d.ajuda" if cena.foco is None else "ui.des3d.ajuda_malha", mover=mover, aproximar=aproximar)

    def _acertar_ajuda(self) -> None:
        """O costume do mouse mudou com uma cena à vista."""
        if self.cena3d is not None:
            nova = self._ajuda_dos_gestos(self.cena3d)
            self.notas.setText(self.notas.text().replace(self._ajuda, nova))
            self._ajuda = nova

    # ---- o desenho ------------------------------------------------------------------------------
    def mostrar(self, caso: Caso | ErroEntrada | None, nota: Chave | None = None) -> None:
        """Desenha o componente do caso, no desenho cotado ou, pela caixa ao lado do título, em 3D; sem caso, a vista fica vazia com o convite; com
        erro, o erro. `caso` pode ser o erro das entradas guardadas (a análise de erosão que o programa não lê): o título diz o motivo, nunca «nenhuma
        análise de erosão selecionada», com ela selecionada (BUGS.md §30). `nota`: uma nota a mais embaixo do desenho (a de uma análise que mostra o
        componente da sua base: gui/tipos/principal.py), guardada como chave para se escrever de novo na língua da tela."""
        t = self.t
        self.caso = caso
        self.nota_extra = nota
        self.rota, self.resultado_rota, self.cores = None, None, {}
        self.riser = None
        self.choke, self.sem_desenho_tipo, self.cfd = None, None, None
        self.base_rota = None
        self._popular_escolha(None)
        self._mostrar_3d(None)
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
            if isinstance(caso, ErroEntrada):
                raise caso
            desenho = desenhar_caso(caso)
            cena = componente_3d.cena_componente(caso) if self.escolhas["componente"] == VISTA_3D else None
        except ErroEntrada as erro:
            self._sem_desenho(t("ui.des.erro", erro=texto_motivo(erro, t)))
            return
        self.desenho = desenho
        self._popular_escolha("componente")
        self.titulo.setText(t("ui.des.titulo" if cena is None else "ui.des.titulo_componente_3d", componente=t("componente." + desenho.componente)))
        self.textos_cotas = cena_qt.desenhar(self.cena, desenho, t)
        self._preencher_legenda([(t(item.chave), item.valor, item.unidade, None) for item in desenho.legenda])
        notas = [t(chave) for chave in desenho.notas] if cena is None else self._notas_3d(cena)
        if nota is not None:
            notas.append(nota.em(t))
        self.notas.setText("\n".join(notas))
        self.botao_exportar.setEnabled(True)
        if cena is not None:
            self.cores = dict(CORES_COMPONENTE)
            self._mostrar_3d(cena)
        self.ajustar()

    # ---- o isométrico da rota -------------------------------------------------------------------
    def mostrar_rota(self, rota: Rota | ErroEntrada, resultado: ResultadoRota | None,
                     arranjo: dict[str, dict] | None = None,
                     ao_mudar_arranjo: Callable[[dict[str, dict]], None] | None = None,
                     base: Caso | None = None) -> None:
        """O isométrico da rota (core/geometria/isometrico.py) ou, pela caixa ao lado do título, a vista 3D
        (core/geometria/cena3d.py). Com o cálculo, cada componente pintado pela E_L,y (gui/desenhos/escala.py) e a
        legenda com o valor exato e a cor de cada um; sem ele, tudo neutro.

        `arranjo` (core/geometria/arranjo.py): onde o usuário deixou os textos e as cotas; arrastar um deles chama
        `ao_mudar_arranjo` com o arranjo NOVO inteiro (a janela principal o guarda na análise). `base`: o caso da
        análise de erosão base (o D e o D2 do tubo 3D); None quando ela falta ou não é lida (o 3D só com a linha)."""
        t = self.t
        self.caso = None
        self.riser = None
        self.choke, self.sem_desenho_tipo, self.cfd = None, None, None
        self.base_rota = base
        self._popular_escolha("rota")
        self.rota, self.resultado_rota = rota, resultado
        self.arranjo = arranjo_geo.validar(arranjo or {})
        self.ao_mudar_arranjo = ao_mudar_arranjo
        self.desenho = None
        self.textos_cotas = []
        self.cores = {}
        self.cena.clear()
        self.legenda.setRowCount(0)
        if isinstance(rota, ErroEntrada):
            self._sem_desenho(t("ui.des.erro", erro=texto_motivo(rota, t)))
            return
        desenho = isometrico.desenhar(rota)
        self.desenho = desenho
        self.titulo.setText(t("ui.des.titulo_rota", linha=t("ui.rota.linha." + rota.linha)))
        taxas = {i: c.resultado.e_ly_mm_ano for i, c in enumerate(resultado.itens)
                 if c.resultado.e_ly_mm_ano is not None} if resultado is not None else {}
        self.cores = escala.cores(taxas)
        self.textos_cotas = cena_qt.desenhar(self.cena, desenho, t, self.cores, self.arranjo, self._ao_mover)
        linhas: list[Linha] = [(t(i.chave), i.valor, i.unidade, None) for i in desenho.legenda]
        for numero, delta in enumerate(deflexoes(rota), start=1):
            if delta is not None:
                linhas.append((t("ui.rota.leg.deflexao", n=numero), delta, "°", None))
        u = f"{t('res.e_ly_mm_ano')} [{unidade('mm/ano', t)}]"
        for i, item in enumerate(itens(rota)):
            linhas.append((f"{nome_item_rota(item, t)} — {u}", taxas.get(i), unidade("mm/ano", t), self.cores.get(i)))
        cena = None
        if self.escolhas["rota"] == VISTA_3D:
            cena = cena3d.cena_rota(rota, base.d if base is not None else None, base.d2 if base is not None else None)
            if base is not None:
                linhas.append((t("des3d.leg.d_rota"), base.d, "m", None))
            self.titulo.setText(t("ui.des.titulo_rota_3d", linha=t("ui.rota.linha." + rota.linha)))
        self._preencher_legenda(linhas)
        notas = [t(chave) for chave in desenho.notas] if cena is None else self._notas_3d(cena)
        notas.append(t("des.nota.rota_cores") if resultado is not None else t("des.nota.rota_sem_cor"))
        if cena is None:
            notas.append(t("ui.des.nota_arrastar"))
        self.notas.setText("\n".join(notas))
        self.botao_exportar.setEnabled(True)
        self.botao_restaurar.setVisible(cena is None)
        self.botao_restaurar.setEnabled(bool(self.arranjo))
        self._mostrar_3d(cena)
        self.ajustar()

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
        self.choke, self.sem_desenho_tipo, self.cfd = None, None, None
        self.riser = (entradas, resultado, base)
        self.arranjo = arranjo_geo.validar(arranjo or {})
        self.ao_mudar_arranjo = ao_mudar_arranjo
        self.base_rota = None
        self._desenhar_riser()

    def _sem_desenho(self, titulo: str) -> None:
        """O erro (ou o que falta) no título, no lugar do desenho: nem 2D nem 3D."""
        self._mostrar_3d(None)
        self.titulo.setText(titulo)
        self.notas.setText("")
        self.botao_exportar.setEnabled(False)
        self.botao_restaurar.setVisible(False)
        self._ajustar_legenda()

    def _preencher_legenda(self, linhas: list[Linha]) -> None:
        """As linhas (a grandeza, o valor, a unidade, a cor): um valor float com as casas da tela e o exato na dica
        e no Copy (D-2026-12-19-4); um texto como veio; None, a célula vazia."""
        self.legenda.setRowCount(len(linhas))
        for i, (nome, valor, unid, cor) in enumerate(linhas):
            if isinstance(valor, float):
                celula_valor = celulas.celula_numero(valor, self.t)
            elif isinstance(valor, int) and not isinstance(valor, bool):
                celula_valor = celulas.celula(str(valor))   # uma contagem: sem casa decimal
            else:
                celula_valor = celulas.celula("" if valor is None else str(valor))
            for j, celula in enumerate((celulas.celula(nome), celula_valor, celulas.celula(unid))):
                if j == 0 and cor is not None:
                    celula.setIcon(_amostra(cor))
                self.legenda.setItem(i, j, celula)
        # sem resizeColumnsToContents: ele punha a coluna da unidade na largura do texto, e a última coluna deixava de
        # esticar até a próxima mudança de tamanho (a legenda do riser novo aberto direto na seção saía estreita:
        # captura das camadas, BUGS.md §20); as duas primeiras são medidas abaixo, a unidade fica com a sobra
        for coluna in COLUNAS_MEDIDAS:
            self.legenda.setColumnWidth(coluna, largura_coluna(self.legenda, coluna))
        self.legenda.horizontalHeader().setStretchLastSection(True)
        self._ajustar_legenda()

    def _desenhar_riser(self) -> None:
        if self.riser is None:
            return
        t = self.t
        entradas, resultado, base = self.riser
        tem_camadas = isinstance(entradas, EntradasRiser) and bool(entradas.camadas)
        disponiveis = tuple(d for d in DESENHOS_RISER if tem_camadas or d not in DAS_CAMADAS)
        escolha = self.escolhas["riser"] if self.escolhas["riser"] in disponiveis else disponiveis[0]
        self._popular_escolha("riser", disponiveis, escolha)
        self.desenho = None
        self.textos_cotas = []
        self.cores = {}
        self.cena.clear()
        self.legenda.setRowCount(0)
        if isinstance(entradas, ErroEntrada):
            self._sem_desenho(t("ui.des.erro", erro=texto_motivo(entradas, t)))
            return
        secao = escolha in ("secao", *DAS_CAMADAS)      # os do duto cortado: a base dá o D dele
        tres_d = escolha == VISTA_3D   # o perfil em 3D: a mesma legenda do perfil
        linhas: list[Linha] = []
        if secao:
            if base is None:
                self._sem_desenho(t("ui.des.riser.sem_base"))
                return
            desenho = (desenho_riser.desenhar_secao if escolha == "secao" else corte_camadas.desenhar)(base.d, entradas.camadas)
            titulo = t(TITULOS_DO_DUTO[escolha])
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
        linhas += [(t(i.chave), i.valor, i.unidade, None) for i in desenho.legenda]
        if secao and entradas.familia is not None:
            linhas.append((t("ui.riser.familia"), t("ui.riser.familia." + entradas.familia.lower()), "", None))
        if secao:
            linhas += texto_camadas.linhas_das_contas(base.d, entradas.camadas, t)
        if not secao:
            if base is not None:
                linhas.append((t("des.leg.riser.mbr"), base.mbr, "m", None))
            linhas.append((t("des.leg.riser.r_conta"),
                           t("ui.riser.r_local" if entradas.r_do_perfil else "ui.riser.r_mbr"), "", None))
            if resultado is not None and resultado.resultado.e_ly_mm_ano is not None:
                gov = resultado.governante   # None com o MBR de projeto: uma conta só, não há ponto que governa
                rotulo = (t("res.e_ly_mm_ano") if gov is None
                          else f"{t('res.e_ly_mm_ano')} — {t('des.leg.riser.governa')} {gov.ponto.numero}")
                cor = self.cores.get(gov.ponto.numero - 1) if gov is not None else None
                linhas.append((rotulo, resultado.resultado.e_ly_mm_ano, unidade("mm/ano", t), cor))
        cena = None
        if escolha == CAMADAS_3D:
            cena = camadas_3d.cena_camadas(base.d, entradas.camadas)
            self.cores = {i: CORES_CAMADAS[camada.tipo] for i, camada in enumerate(entradas.camadas)}
        if tres_d:
            diametro = cena3d.diametro_riser(base.d, entradas.camadas) if base is not None else None
            cena = cena3d.cena_riser(perfil, diametro)
            self.titulo.setText(t("ui.des.titulo_riser_3d"))
            if base is not None:
                linhas.append((t("des3d.leg.d_riser_externo" if entradas.camadas else "des3d.leg.d_riser_d"),
                               diametro, "m", None))
        self._preencher_legenda(linhas)
        notas = [t(chave) for chave in desenho.notas] if cena is None else self._notas_3d(cena)
        if not secao:
            notas.append(t("des.nota.riser_cores") if self.cores else t("des.nota.riser_sem_cor"))
        if cena is None:
            notas.append(t("ui.des.nota_arrastar_riser"))
        self.notas.setText("\n".join(notas))
        self.botao_exportar.setEnabled(True)
        self.botao_restaurar.setVisible(cena is None)
        self.botao_restaurar.setEnabled(bool(self.arranjo))
        self._mostrar_3d(cena)
        self.ajustar()

    # ---- a abertura mínima de choke -------------------------------------------------------------
    def mostrar_choke(self, entradas: dict | ErroEntrada, resultado: Abertura | None) -> None:
        """A abertura mínima de choke: o CORTE esquemático do choke de gaiola (core/geometria/choke_corte.py) ou, pela
        caixa ao lado do título, a vista 3D esquemática (core/geometria/choke_3d.py), com P1 e P2 da análise nos
        textos. A legenda dá as entradas e, com o cálculo, V_c, a carga em g/s e a abertura mínima (o exato na dica e
        no Copy). `entradas`: as guardadas na análise (as chaves de choke_abertura.calcular) ou o erro delas."""
        self.caso = None
        self.rota, self.resultado_rota = None, None
        self.riser = None
        self.base_rota = None
        self.sem_desenho_tipo, self.cfd = None, None
        self.arranjo, self.ao_mudar_arranjo = {}, None
        self.choke = (entradas, resultado)
        self._desenhar_choke()

    def _desenhar_choke(self) -> None:
        if self.choke is None:
            return
        t = self.t
        entradas, resultado = self.choke
        self._popular_escolha("choke")
        self.desenho = None
        self.textos_cotas = []
        self.cores = {}
        self.cena.clear()
        self.legenda.setRowCount(0)
        self.botao_restaurar.setVisible(False)
        if isinstance(entradas, ErroEntrada):
            self._sem_desenho(t("ui.des.erro", erro=texto_motivo(entradas, t)))
            return
        p1, p2 = entradas["p1_bara"], entradas["p2_bara"]
        desenho = choke_corte.desenhar(p1, p2)
        self.desenho = desenho
        self.textos_cotas = cena_qt.desenhar(self.cena, desenho, t)
        linhas: list[Linha] = [(t("des.leg.choke.p1"), p1, "bara", None), (t("des.leg.choke.p2"), p2, "bara", None),
                               (t("des.leg.choke.rho1"), entradas["rho1_m"], "kg/m³", None),
                               (t("des.leg.choke.rho2"), entradas["rho2_m"], "kg/m³", None),
                               (t("des.leg.choke.carga"), entradas["carga"], t("unidade." + entradas["unidade"]), None)]
        if resultado is not None:
            linhas += [(t("des.leg.choke.v_c"), resultado.v_c, "m/s", None),
                       (t("des.leg.choke.carga_g_s"), resultado.carga_g_s, t("unidade.g_s"), None),
                       (t("des.leg.choke.abertura"),
                        resultado.abertura if resultado.abertura is not None else t("des.leg.choke.fora"),
                        "%" if resultado.abertura is not None else "", None)]
        cena = None
        self.titulo.setText(t("ui.des.titulo_choke"))
        if self.escolhas["choke"] == VISTA_3D:
            cena = choke_3d.cena_choke(p1, p2)
            self.cores = dict(CORES_CHOKE)   # os nomes das peças estão nos textos do 3D: a legenda fica com os números
            self.titulo.setText(t("ui.des.titulo_choke_3d"))
        self._preencher_legenda(linhas)
        notas = [t(chave) for chave in desenho.notas] if cena is None else self._notas_3d(cena)
        if resultado is None:
            notas.append(t("des.nota.choke_sem_conta"))
        self.notas.setText("\n".join(notas))
        self.botao_exportar.setEnabled(True)
        self._mostrar_3d(cena)
        self.ajustar()

    # ---- a preparação do CFD ----------------------------------------------------------------------
    def mostrar_cfd(self, resultado: ResultadoCFD | None, erro: ErroEntrada | None,
                    arranjo: dict[str, dict] | None = None,
                    ao_mudar_arranjo: Callable[[dict[str, dict]], None] | None = None,
                    ao_escolher_alvo: Callable[[Identidade], None] | None = None,
                    campos_fn: Callable[[], CamposDaMalha] | None = None, erosao: DadosDaErosao | None = None,
                    instantes_fn: Callable[[], Leitura] | None = None, escolhas: dict[str, Any] | None = None,
                    ao_mudar_escolhas: Callable[[dict[str, Any]], None] | None = None, equacoes: EquacoesDoModelo = EquacoesDoModelo(),
                    recuo: DadosDoRecuo | None = None) -> None:
        """A análise de CFD (os desenhos e as cenas de core/cfd/), pela caixa ao lado do título: os PONTOS QUENTES por cima da
        rota ou do riser, o CORTE em escala, a vista 3D dele e, quando a malha existe, o corte dela pelo eixo, a seção e a
        parede em 3D; com um escoamento calculado das entradas de agora (`campos_fn`, que o lê do disco), a velocidade, a
        pressão, a tensão e o y⁺ em cores; com um escoamento no tempo (`instantes_fn`), a velocidade em cada instante;
        com a erosão calculada nele (`erosao`), o mapa dela e os caminhos das partículas; com a conta da parede que recua (`recuo`), a parede
        gasta no fim de cada etapa. `escolhas`: as faixas de cores dos campos
        (core/parametros_campos.py), e `ao_mudar_escolhas` recebe as novas; `equacoes`: as que o usuário escreveu. O corte sai da
        conta: sem ela (`resultado` None), o título diz o motivo (`erro`) ou convida a calcular. Um clique no número de um ponto quente
        chama `ao_escolher_alvo` com a identidade dele. O arranjo e `ao_mudar_arranjo` como na rota (os desenhos 2D num arranjo só)."""
        self.caso = None
        self.rota, self.resultado_rota = None, None
        self.riser = None
        self.base_rota = None
        self.choke, self.sem_desenho_tipo = None, None
        self.arranjo = arranjo_geo.validar(arranjo or {})
        self.ao_mudar_arranjo = ao_mudar_arranjo
        self.cfd = (resultado, erro, ao_escolher_alvo)
        self.campos_fn, self.erosao, self.instantes_fn, self.recuo = campos_fn, erosao, instantes_fn, recuo
        self.campos, self.ao_mudar_campos, self.equacoes = parametros_campos.validar(escolhas or {}), ao_mudar_escolhas, equacoes
        self._desenhar_cfd()

    def _desenhar_cfd(self) -> None:
        if self.cfd is None:
            return
        t = self.t
        res, erro, _ao_escolher = self.cfd
        self.desenho = None
        self.textos_cotas = []
        self.cores = {}
        self.cena.clear()
        self.legenda.setRowCount(0)
        if res is None:
            self._popular_escolha(None)
            self._sem_desenho(t("ui.des.cfd.sem_conta") if erro is None
                              else t("ui.des.erro", erro=texto_motivo(erro, t)))
            return
        registro = cfd_desenho.desenhar_registro(res)
        disponiveis = tuple(d for d in DESENHOS["cfd"] if (registro is not None or d != "registro")
                            and (res.malha is not None or d not in DA_MALHA)
                            and (self.campos_fn is not None or d not in DO_CAMPO)
                            and (self.instantes_fn is not None or d not in DO_TEMPO)
                            and (self.erosao is not None or d not in DA_EROSAO)
                            and (self.recuo is not None or d not in DO_RECUO)
                            and (res.fluido is None or res.fluido.modelo != LAMINAR or d != "campo_y_mais")) + tuple(self.equacoes.desenhos)
        escolha = self.escolhas["cfd"] if self.escolhas["cfd"] in disponiveis else disponiveis[0]
        self._popular_escolha("cfd", disponiveis, escolha)
        if escolha in DO_CAMPO or escolha in DA_EROSAO:
            self._desenhar_campo(res, escolha)
            return
        if escolha in DO_TEMPO:
            self._desenhar_instantes(res, escolha)
            return
        if escolha in DO_RECUO:
            self._desenhar_recuo(res, escolha)
            return
        if e_de_equacao(escolha):
            self._desenhar_equacao(res, escolha)
            return
        taxas = {p.item: p.e_ly_mm_ano for p in res.registro if p.e_ly_mm_ano is not None}
        # com o MBR de projeto a perda é uma só para o riser inteiro (pintá-la diria que as posições diferem), e a cor de um
        # componente sozinho não compara nada
        self.cores = {} if linhas_cfd.pelo_raio(res) or registro is None else escala.cores(taxas)
        if self.cores:
            nota_cor = "des.nota.cfd_cores"
        else:
            nota_cor = "des.nota.cfd_sem_cor_mbr" if linhas_cfd.pelo_raio(res) else "des.nota.cfd_sem_cor"
        alvo = linhas_cfd.nome_do_ponto(res.alvo, t)
        linhas: list[Linha] = [(t("ui.cfd.res.alvo"), alvo, "", self.cores.get(res.alvo.item))]
        cena = None
        if escolha == "registro":
            desenho = registro
            self.titulo.setText(t("ui.des.titulo_cfd_registro", alvo=alvo))
            linhas += [(nome, valor, u, self.cores.get(p.item)) for p, nome, valor, u
                       in linhas_cfd.linhas_do_registro(res, t)[:linhas_cfd.MAXIMO_NA_LISTA]]
        elif escolha in DA_MALHA:
            desenho = desenhar_corte_da_malha(res) if escolha == MALHA_CORTE else desenhar_secao_da_malha(res)
            self.cores = {res.alvo.item: COR_ALVO_MALHA}
            nota_cor = "des3d.nota.cfd_malha_alvo"
            linhas = [(t("ui.cfd.res.alvo"), alvo, "", COR_ALVO_MALHA if escolha == MALHA_3D else None)]
            linhas += [(t(i.chave), i.valor, i.unidade, None) for i in desenho.legenda]
            self.titulo.setText(t({MALHA_CORTE: "ui.des.titulo_cfd_malha_corte", MALHA_SECAO: "ui.des.titulo_cfd_malha_secao",
                                   MALHA_3D: "ui.des.titulo_cfd_malha_3d"}[escolha], alvo=alvo))
            if escolha == MALHA_3D:
                cena = cena_malha(res)
        else:
            desenho = cfd_desenho.desenhar_corte(res)
            linhas += [(t(i.chave), i.valor, i.unidade, None) for i in desenho.legenda]
            self.titulo.setText(t("ui.des.titulo_cfd_corte", alvo=alvo))
            if escolha == VISTA_3D:
                cena = cena_cfd(res)
                self.titulo.setText(t("ui.des.titulo_cfd_3d", alvo=alvo))
        self.desenho = desenho
        self.textos_cotas = cena_qt.desenhar(self.cena, desenho, t, self.cores, self.arranjo, self._ao_mover,
                                             self._ao_clicar_ponto if escolha == "registro" else None)
        self._preencher_legenda(linhas)
        if cena is None:
            notas = [t(chave) for chave in desenho.notas]
            if escolha == "registro":
                notas.append(t(nota_cor))
                if len(res.registro) > linhas_cfd.MAXIMO_NA_LISTA:
                    notas.append(t("ui.cfd.lista.cortada", n=linhas_cfd.MAXIMO_NA_LISTA, total=len(res.registro)))
            if any(getattr(peca, "ident", "") for peca in desenho.pecas):   # o corte da malha não tem texto nem cota
                notas.append(t("ui.des.nota_arrastar_riser"))
        else:
            notas = self._notas_3d(cena)
            if self.cores:
                notas.append(t(nota_cor))
            self.cores = {**CORES_GUARNICAO, **self.cores}
        self.notas.setText("\n".join(notas))
        self.botao_exportar.setEnabled(True)
        self.botao_restaurar.setVisible(cena is None)
        self.botao_restaurar.setEnabled(bool(self.arranjo))
        self._mostrar_3d(cena)
        self.ajustar()

    def _desenhar_campo(self, res: ResultadoCFD, escolha: str) -> None:
        """Um campo do escoamento ou da erosão."""
        t, exibicao = self.t, self._exibicao_de(escolha)
        try:
            if escolha in DA_EROSAO:
                campo = self._cena_da_erosao(res, escolha, exibicao)
            elif escolha in CAMPOS_3D:
                campo = cena_campos.cena_campo(res, self.campos_fn(), CAMPOS_3D[escolha], exibicao)
            elif escolha == CAMPO_SECAO:
                campo = desenho_campos.desenhar_secao(res, self.campos_fn(), exibicao)
            else:
                campo = desenho_campos.desenhar_corte(res, self.campos_fn(), CAMPOS_CORTE[escolha], exibicao)
        except ErroEntrada as erro:
            self._largar_cores()
            self._sem_desenho(t("ui.des.erro", erro=texto_motivo(erro, t)))
            return
        self._mostrar_campo(res, t("ui.des.titulo_cfd." + escolha, alvo=linhas_cfd.nome_do_ponto(res.alvo, t)), exibicao, campo)

    def _cena_da_erosao(self, res: ResultadoCFD, escolha: str, exibicao: Exibicao) -> cena3d.Cena3D:
        """ErroEntrada quando os arquivos dela saíram do lugar."""
        if escolha == CAMINHOS:
            return cena_erosao.cena_caminhos(res, self.erosao.caminhos(), exibicao)
        return cena_erosao.cena_mapa(res, *self.erosao.mapa(), self.erosao.gravada.numeros.pontos, exibicao)

    def _ao_clicar_ponto(self, ident: str) -> None:
        """Um clique no número de um ponto quente. O aviso à janela principal espera o Qt sair do evento do mouse: ele
        refaz a cena, e o texto que está a tratar o clique é destruído com ela."""
        if self.cfd is None or self.cfd[0] is None or self.cfd[2] is None:
            return
        res, _erro, ao_escolher = self.cfd
        escolhido = next((p.identidade for p in res.registro if cfd_desenho.ident_ponto(p) == ident), None)
        if escolhido is not None:
            QTimer.singleShot(0, lambda: ao_escolher(escolhido))

    def mostrar_sem_desenho(self, tipo: str) -> None:
        """Uma análise de um tipo que não tem desenho (o tipo que esta versão não lê, guardado intacto): o título diz
        qual é, com o nome dela — nunca «nenhuma análise de erosão selecionada», que fazia parecer que o desenho tinha
        sumido (o choke antes deste desenho, BUGS.md §24)."""
        self.mostrar(None)
        self.sem_desenho_tipo = tipo
        self.titulo.setText(self.t("ui.des.sem_desenho_tipo", tipo=tipo))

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
        if self.cfd is not None:
            resultado, erro, ao_escolher = self.cfd
            self.mostrar_cfd(resultado, erro, {}, self.ao_mudar_arranjo, ao_escolher, self.campos_fn, self.erosao, self.instantes_fn,
                             self.campos, self.ao_mudar_campos, self.equacoes, self.recuo)
        elif self.riser is not None:
            self.mostrar_riser(*self.riser, {}, self.ao_mudar_arranjo)
        elif self.rota is not None and not isinstance(self.rota, ErroEntrada):
            self.mostrar_rota(self.rota, self.resultado_rota, {}, self.ao_mudar_arranjo, self.base_rota)
        else:
            return
        if self.ao_mudar_arranjo is not None:
            self.ao_mudar_arranjo({})

    # ---- a exportação ---------------------------------------------------------------------------
    def _exportar_dialogo(self) -> None:
        filtro = self.t("ui.exportar.filtro_png" if self.em_3d() else "ui.exportar.filtro")
        caminho, _ = QFileDialog.getSaveFileName(self, self.t("ui.des.exportar_titulo"), "", filtro)
        if caminho:
            self.exportar(Path(caminho))

    def exportar(self, caminho: Path) -> None:
        """Grava a cena pela extensão: .png, .svg ou .pdf (outra extensão é recusada com ValueError); a vista 3D, só
        .png (a imagem dela: gui/vista3d/vista3d.py)."""
        if self.em_3d():
            self.vista3d.exportar(caminho)
            return
        try:
            self._exportar_cena(caminho)
        finally:
            self.vista.acertar_numeros()    # a folha tem outra escala que a tela

    def _exportar_cena(self, caminho: Path) -> None:
        sufixo = caminho.suffix.lower()
        if sufixo == ".png":
            fonte = self.area_exportada(lambda r: LARGURA_SVG / max(r.width(), r.height()))
            escala = LARGURA_PNG / max(fonte.width(), fonte.height())
            imagem = QImage(max(1, round(fonte.width() * escala)), max(1, round(fonte.height() * escala)),
                            QImage.Format.Format_ARGB32)
            densidade = LARGURA_PNG / LARGURA_SVG      # como numa tela de alta densidade: o pintor desenha em unidades da folha
            imagem.setDevicePixelRatio(densidade)
            imagem.fill(QColor("white"))
            pintor = QPainter(imagem)
            pintor.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            self.cena.render(pintor, QRectF(0, 0, imagem.width() / densidade, imagem.height() / densidade), fonte)
            pintor.end()
            if not imagem.save(str(caminho)):
                raise OSError(str(caminho))
        elif sufixo == ".svg":
            fonte = self.area_exportada(lambda r: LARGURA_SVG / max(r.width(), r.height()))
            escala = LARGURA_SVG / max(fonte.width(), fonte.height())
            largura, altura = fonte.width() * escala, fonte.height() * escala
            gerador = QSvgGenerator()
            gerador.setFileName(str(caminho))
            gerador.setResolution(RESOLUCAO_PDF)    # a da tela: com a do Qt (72) os textos saíam a 3/4 do tamanho que têm nela (BUGS.md §53)
            gerador.setSize(QSize(max(1, round(largura)), max(1, round(altura))))
            gerador.setViewBox(QRectF(0, 0, largura, altura))
            pintor = QPainter(gerador)
            self.cena.render(pintor, QRectF(0, 0, largura, altura), fonte)
            pintor.end()
            # o traço cosmético na escala do desenho: o Word e o rsvg ignoram o non-scaling-stroke (BUGS.md §27)
            caminho.write_bytes(svg_traco.fixar_tracos(caminho.read_bytes().decode("utf-8")).encode("utf-8"))
        elif sufixo == ".pdf":
            escritor = QPdfWriter(str(caminho))
            escritor.setResolution(RESOLUCAO_PDF)
            escritor.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
            escritor.setPageOrientation(QPageLayout.Orientation.Landscape)
            largura, altura = escritor.width(), escritor.height()
            # a cena cabe na página mantendo a proporção: a escala é a do lado que limita
            fonte = self.area_exportada(lambda r: min(largura / r.width(), altura / r.height()))
            pintor = QPainter(escritor)
            self.cena.render(pintor, QRectF(0, 0, largura, altura), fonte)
            pintor.end()
        else:
            raise ValueError(sufixo)

    def area_exportada(self, escala_de: Callable[[QRectF], float]) -> QRectF:
        """A área da cena que vai ao arquivo (`area_com_textos`), com os números da faixa de cores que cabem nela."""
        area = area_com_textos(self.cena, escala_de)
        cena_qt.acertar_numeros(self.cena, escala_de(area))
        return area


def _amostra(cor: str) -> QIcon:
    """O quadradinho da cor de um componente na legenda."""
    imagem = QPixmap(12, 12)
    imagem.fill(QColor(cor))
    return QIcon(imagem)
