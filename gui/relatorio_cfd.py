"""O RELATÓRIO da erosão por impacto de uma análise de CFD: um arquivo que se lê sem o programa, para quem vai decidir com o número e precisa
saber de onde ele veio. Diz a perda e os pontos dela, os avisos, os desenhos e os gráficos, o que a conta não inclui, e tudo o que entrou nela: as
análises de baixo, a malha, o escoamento, a areia e os dois estudos, o de malha e o do número de partículas.

O texto é uma página HTML com as figuras dentro dela. Em .html ela se grava como está; em .pdf o Qt a compõe em A4. Os números saem com as casas
decimais da tela, e o relatório diz quantas são. As linhas são as mesmas da aba Results e do Properties: nada se calcula aqui.
"""
from __future__ import annotations

import base64
import html
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from io import BytesIO
from pathlib import Path

import matplotlib
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from PyQt6.QtCore import QBuffer, QByteArray, QIODevice, QMarginsF, QRectF, QSizeF, Qt
from PyQt6.QtGui import (
    QAbstractTextDocumentLayout,
    QColor,
    QPageLayout,
    QPageSize,
    QPainter,
    QPalette,
    QPdfWriter,
    QTextCursor,
    QTextDocument,
    QTextFormat,
)

from core.cfd import cena_erosao, cena_recuo
from core.cfd.carcaca import linha
from core.dnv.avisos import ErroEntrada
from core.geometria.cena3d import Cena3D
from core.geometria.exibicao import Exibicao
from core.versao_modelo import MODEL_VERSION
from gui.graficos import erosao_cfd as grafico
from gui.graficos import partes_cfd, recuo_cfd, tempo_cfd
from gui.graficos.erosao_cfd import DadosDaErosao
from gui.graficos.recuo_cfd import DadosDoRecuo
from gui.graficos.tela import ESTILO
from gui.graficos.tempo_cfd import DadosNoTempo
from gui.vista3d.vista3d import Vista3D
from gui.widgets.celulas import TradutorDuplo
from gui.widgets.formatacao import texto_motivo
from idiomas import Tradutor

EXTENSOES = (".pdf", ".html", ".htm")
LARGURA_FIGURA = 560           # a das figuras na página [px]: a folha A4 com as margens tem 680 a 96 por polegada, e cabem duas por folha
TAMANHO_3D = (1280, 860)
LARGURA_DE_PERTO_D = 3         # a do que se vê do mapa em volta do pico numa carcaça, em diâmetros: umas quinze tiras
FIGURA_POLEGADAS, DPI_FIGURA = (8.0, 5.0), 160
MARGEM_MM = 15.0
ALTURA_RODAPE_MM = 8.0         # a tira de baixo de cada folha, com o nome da análise e o número da folha
LIMITES = ("ui.rel.limite.particulas", "ui.rel.limite.fluido", "ui.rel.limite.rebote", "ui.rel.limite.modelo",
           "ui.rel.limite.incerteza")
COR_TEXTO, COR_LEGENDA = "#1f2933", "#52606d"
ESTILO_HTML = """body { font-family: "Segoe UI", "Noto Sans", Arial, sans-serif; font-size: 10pt; color: #1f2933; }
h1 { font-size: 18pt; } h2 { font-size: 14pt; margin-top: 18px; } h3 { font-size: 11pt; margin-top: 12px; }
table { border-collapse: collapse; } td { padding: 2px 8px; border: 1px solid #cbd2d9; vertical-align: top; }
p.legenda { color: #52606d; } body.pagina { max-width: 900px; margin: 24px auto; }"""

Secao = dict[str, list[tuple[str, float | str]]]


@dataclass(frozen=True)
class Conteudo:
    """O que a janela principal junta (gui/tipos/erosao_cfd.py)."""

    projeto: str
    analise: str
    base: str
    dados: DadosDaErosao
    entradas_base: list[tuple[str, list[tuple[str, str]]]]      # (o nome da análise, as entradas dela), da primeira da cadeia para a base
    entradas: list[tuple[str, str]]
    avisos: list[str]
    erosao: Secao
    malha: Secao
    escoamento: Secao
    no_tempo: DadosNoTempo | None = None                        # quando a areia andou num escoamento que muda no tempo
    recuo: DadosDoRecuo | None = None                           # quando há uma conta da parede que recua
    secoes_recuo: Secao = field(default_factory=dict)
    cores_mapa: Exibicao = field(default_factory=Exibicao)      # as dos desenhos em 3D: as mesmas que a aba Model mostra
    cores_caminhos: Exibicao = field(default_factory=Exibicao)
    cores_recuo: Exibicao = field(default_factory=Exibicao)


def gravar(c: Conteudo, arquivo: Path, t: Tradutor) -> None:
    """Pela extensão. ValueError com outra; OSError quando não se consegue gravar; ErroEntrada quando os arquivos da erosão saíram do lugar."""
    sufixo = arquivo.suffix.lower()
    if sufixo not in EXTENSOES:
        raise ValueError(t("ui.rel.extensao", extensao=arquivo.suffix or arquivo.name))
    texto = pagina(c, t)
    if sufixo == ".pdf":
        _gravar_pdf(texto, arquivo, c.analise)
    else:
        arquivo.write_bytes(texto.encode("utf-8"))


def _gravar_pdf(texto: str, arquivo: Path, titulo: str) -> None:
    corpo = QByteArray()
    saida = QBuffer(corpo)
    saida.open(QIODevice.OpenModeFlag.WriteOnly)
    escritor = QPdfWriter(saida)
    escritor.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
    escritor.setPageMargins(QMarginsF(MARGEM_MM, MARGEM_MM, MARGEM_MM, MARGEM_MM), QPageLayout.Unit.Millimeter)
    escritor.setTitle(titulo)
    documento = QTextDocument()
    documento.documentLayout().setPaintDevice(escritor)
    folha = escritor.pageLayout().paintRectPixels(escritor.resolution())
    rodape = round(ALTURA_RODAPE_MM / 25.4 * escritor.resolution())
    documento.setDocumentMargin(0.0)
    documento.setPageSize(QSizeF(folha.width(), folha.height() - rodape))
    documento.setHtml(texto)
    _titulos_com_o_que_vem_depois(documento)
    _pintar(documento, escritor, QRectF(0.0, 0.0, folha.width(), folha.height()), titulo)
    saida.close()
    arquivo.write_bytes(bytes(corpo))              # e não o escritor do Qt no arquivo: ele não diz quando a gravação falha


def _titulos_com_o_que_vem_depois(documento: QTextDocument) -> None:
    """Um título no fim de uma folha, com a tabela ou a figura dele na seguinte, passa para ela: uma volta por título, do primeiro ao
    último, porque cada um que passa empurra os de baixo."""
    onde, altura = documento.documentLayout().blockBoundingRect, documento.pageSize().height()
    titulo = None                                    # o primeiro título do grupo em que se está: um h2 leva o h3 que vem logo embaixo
    bloco = documento.begin()
    while bloco.isValid():
        if bloco.blockFormat().headingLevel() > 0:
            titulo = bloco if titulo is None else titulo
        elif titulo is not None:
            topo = onde(bloco).top()                 # antes da linha: é ele que faz o Qt compor o bloco, e sem isso não há linha nenhuma
            linha = bloco.layout().lineAt(0)
            primeira = topo + (linha.y() + linha.height() if linha.isValid() else 0.0)
            if int(onde(titulo).top() // altura) != int(primeira // altura):
                formato = titulo.blockFormat()
                formato.setPageBreakPolicy(QTextFormat.PageBreakFlag.PageBreak_AlwaysBefore)
                QTextCursor(titulo).setBlockFormat(formato)
                documento.markContentsDirty(0, documento.characterCount())
            titulo = None
        bloco = bloco.next()


def _pintar(documento: QTextDocument, escritor: QPdfWriter, folha: QRectF, titulo: str) -> None:
    """As folhas uma a uma: a do documento e, embaixo, o rodapé."""
    altura, n = documento.pageSize().height(), documento.pageCount()
    pintor = QPainter(escritor)
    try:
        for i in range(n):
            if i:
                escritor.newPage()
            pintor.save()
            pintor.translate(0.0, -i * altura)
            contexto = QAbstractTextDocumentLayout.PaintContext()
            contexto.clip = QRectF(0.0, i * altura, folha.width(), altura)
            contexto.palette.setColor(QPalette.ColorRole.Text, QColor(COR_TEXTO))
            pintor.setClipRect(contexto.clip)
            documento.documentLayout().draw(pintor, contexto)
            pintor.restore()
            pintor.setPen(QColor(COR_LEGENDA))
            embaixo = QRectF(0.0, altura, folha.width(), folha.height() - altura)
            pintor.drawText(embaixo, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignBottom, titulo)
            pintor.drawText(embaixo, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom, f"{i + 1} / {n}")
    finally:
        pintor.end()


# ---- a página --------------------------------------------------------------------------------------------------------------------------
def pagina(c: Conteudo, t: Tradutor) -> str:
    casas = t("ui.rel.casas_todas") if t.casas is None else t("ui.rel.casas", n=t.casas)
    partes = [f"<h1>{_seguro(t('ui.rel.titulo'))}</h1>",
              _tabela([(t("ui.rel.projeto"), c.projeto), (t("ui.rel.analise"), c.analise), (t("ui.cfd.base"), c.base),
                       (t("ui.rel.data"), datetime.now().astimezone().strftime("%Y-%m-%d %H:%M")),
                       (t("ui.rel.modelo"), str(MODEL_VERSION)), (t("ui.rel.solver"), c.dados.gravada.solver), (t("ui.rel.numeros"), casas)], t),
              _titulo(t("ui.rel.erosao")), *_secoes(c.erosao, t), *_secoes(c.secoes_recuo, t)]
    if c.avisos:
        partes += [_titulo(t("ui.rel.avisos")), _lista(c.avisos)]
    partes += [_titulo(t("ui.rel.figuras")), *_figuras(c, t), _titulo(t("ui.rel.limites")),
               _lista([t(chave) for chave in ("ui.rel.limite.geometria" if c.recuo is None else "ui.rel.limite.geometria_recua", *LIMITES,
                                              "ui.rel.limite.permanente" if c.no_tempo is None else "ui.rel.limite.no_tempo")]),
               _titulo(t("ui.rel.entradas"))]
    for nome, linhas in [*c.entradas_base, (c.analise, c.entradas)]:
        partes += [f"<h3>{_seguro(nome)}</h3>", _tabela(linhas, t)]
    partes += [_titulo(t("ui.rel.malha")), *_secoes(c.malha, t), _titulo(t("ui.rel.escoamento")), *_secoes(c.escoamento, t)]
    return (f'<!DOCTYPE html>\n<html lang="{t.lingua}"><head><meta charset="utf-8"><title>{_seguro(c.analise)}</title>'
            f'<style>{ESTILO_HTML}</style></head><body class="pagina">\n' + "\n".join(partes) + "\n</body></html>\n")


def _seguro(texto: str) -> str:
    return html.escape(str(texto)).replace("\n", "<br>")


def _titulo(texto: str) -> str:
    return f"<h2>{_seguro(texto)}</h2>"


def _tabela(linhas: list[tuple[str, float | str]], t: Tradutor) -> str:
    corpo = "".join(f"<tr><td>{_seguro(nome)}</td><td>{_seguro(valor if isinstance(valor, str) else t.numero(valor))}</td></tr>"
                    for nome, valor in linhas)
    return f"<table>{corpo}</table>"


def _secoes(secoes: Secao, t: Tradutor) -> list[str]:
    return [parte for titulo, linhas in secoes.items() for parte in (f"<h3>{_seguro(titulo)}</h3>", _tabela(linhas, t))]


def _lista(itens: list[str]) -> str:
    return "<ul>" + "".join(f"<li>{_seguro(item)}</li>" for item in itens) + "</ul>"


# ---- as figuras ----------------------------------------------------------------------------------------------------------------------------
def _figuras(c: Conteudo, t: Tradutor) -> list[str]:
    d, partes = c.dados, []
    pico = d.gravada.numeros.pico
    if pico is not None:
        mapa = cena_erosao.cena_mapa(d.conta, *d.mapa(), d.gravada.numeros.pontos, c.cores_mapa)
        partes += _da_cena(mapa, c.cores_mapa, t("ui.rel.fig.mapa"), t)
        if pico.parte in linha.PARTES:               # com o alvo inteiro na figura, cada tira tem poucos pontos de largura
            partes += _da_cena(mapa, c.cores_mapa, t("ui.rel.fig.mapa_de_perto", largura=LARGURA_DE_PERTO_D), t,
                               de_perto=(pico.lugar, LARGURA_DE_PERTO_D * d.conta.caso.d))
    try:
        partes += _da_cena(cena_erosao.cena_caminhos(d.conta, d.caminhos(), c.cores_caminhos), c.cores_caminhos, t("ui.rel.fig.caminhos"), t)
    except ErroEntrada as erro:                      # os caminhos são para ver: sem o arquivo deles, o relatório diz por quê e segue
        partes.append(f'<p class="legenda">{_seguro(t("ui.rel.fig.caminhos"))} {_seguro(texto_motivo(erro, t))}</p>')
    desenhos: list[tuple[str, Callable]] = [("ui.graf.tipo.cfd_erosao_ao_longo", grafico.ao_longo)]
    if d.gravada.numeros.partes:
        desenhos.append(("ui.graf.tipo.cfd_erosao_partes", partes_cfd.por_parte))
    if d.gravada.numeros.pico is not None:
        desenhos.append(("ui.graf.tipo.cfd_erosao_particulas", grafico.particulas))
    if d.estudo_atual:
        desenhos.append(("ui.graf.tipo.cfd_erosao_malha", grafico.malha))
    for chave, desenhar in desenhos:
        partes += _do_grafico(chave, lambda figura, desenhar=desenhar: desenhar(figura.add_subplot(), d, TradutorDuplo(t)), t)
    if c.no_tempo is not None:
        partes += _do_grafico("ui.graf.tipo.cfd_no_tempo",
                              lambda figura: tempo_cfd.monitores(figura.subplots(2, 1, sharex=True), c.no_tempo, TradutorDuplo(t)), t)
    if c.recuo is not None:
        partes += _do_recuo(c, t)
    return partes


def _do_recuo(c: Conteudo, t: Tradutor) -> list[str]:
    """A parede no fim da última etapa e os dois gráficos; sem os arquivos das etapas, o relatório diz por quê e segue: os números delas estão no registro."""
    try:
        parede = c.recuo.parede()
        da_cena = _da_cena(cena_recuo.cena_profundidade(parede, parede.ultimo, c.cores_recuo), c.cores_recuo,
                           t("ui.rel.fig.parede_gasta", tempo=parede.tempos[-1]), t)
        ao_longo = _do_grafico("ui.graf.tipo." + recuo_cfd.AO_LONGO, lambda figura: recuo_cfd.ao_longo(figura.add_subplot(), c.recuo, TradutorDuplo(t)), t)
    except ErroEntrada as erro:
        da_cena, ao_longo = [f'<p class="legenda">{_seguro(t("ui.rel.fig.sem_parede_gasta"))} {_seguro(texto_motivo(erro, t))}</p>'], []
    no_tempo = _do_grafico("ui.graf.tipo." + recuo_cfd.NO_TEMPO, lambda figura: recuo_cfd.no_tempo(figura.add_subplot(), c.recuo, TradutorDuplo(t)), t)
    return [*da_cena, *no_tempo, *ao_longo]


def _do_grafico(chave: str, desenhar: Callable[[Figure], str], t: Tradutor) -> list[str]:
    figura = Figure(figsize=FIGURA_POLEGADAS, layout="constrained", dpi=DPI_FIGURA)
    FigureCanvasAgg(figura)
    with matplotlib.rc_context(ESTILO):
        texto = desenhar(figura)
    saida = BytesIO()
    figura.savefig(saida, format="png")
    return _figura(saida.getvalue(), t(chave), str(texto))


def _da_cena(cena: Cena3D, cores: Exibicao, legenda: str, t: Tradutor, de_perto: tuple[tuple[float, float, float], float] | None = None) -> list[str]:
    """A imagem da vista 3D, tirada sem a janela aparecer; sem OpenGL nesta tela, a legenda diz que ela falta. `de_perto`: (o ponto do meio, a largura [m]
    do que se vê), da mesma direção e sem as notas, que já estão embaixo da cena inteira."""
    vista = Vista3D(t)
    try:
        if vista.gl is None:
            return [f'<p class="legenda">{_seguro(legenda)} {_seguro(t("ui.rel.sem_3d"))}</p>']
        vista.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
        vista.resize(*TAMANHO_3D)
        vista.show()
        vista.mostrar(cena, {}, cores)
        if de_perto is not None:
            vista.aproximar(*de_perto)
        corpo = QByteArray()
        saida = QBuffer(corpo)
        saida.open(QIODevice.OpenModeFlag.WriteOnly)
        vista.gl.grabFramebuffer().save(saida, "PNG")
        saida.close()
        notas = "\n".join(t(chave, **dict(campos)) for chave, campos in cena.notas) if de_perto is None else ""
        return _figura(bytes(corpo), legenda, notas)
    finally:
        vista.close()
        vista.deleteLater()


def _figura(png: bytes, legenda: str, nota: str) -> list[str]:
    dados = base64.b64encode(png).decode("ascii")
    return [f"<h3>{_seguro(legenda)}</h3>", f'<p><img width="{LARGURA_FIGURA}" src="data:image/png;base64,{dados}"></p>',
            f'<p class="legenda">{_seguro(nota)}</p>']
