"""O desenho exportado em SVG e em PDF traz os textos das cotas legíveis (BUGS.md §25).

Os textos e as setas das cotas têm o tamanho da TELA (ItemIgnoresTransformations): no arquivo vetorial eles valem
o que valem na folha em que a cena é desenhada. Antes, o SVG tinha o tamanho da cena (a rota: dezenas de milhares
de unidades, o texto de 9 unidades sumia) e o PDF saía a 1200 ppp (o texto com menos de 1 pt). A régua mede, no
próprio arquivo, o tamanho do texto contra o lado maior da folha (SVG) e o tamanho do texto em pontos (PDF).
"""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

import pytest

ROTA = {"linha": "producao", "nos": [
    {"x": 0.0, "y": 0.0, "z": 0.0, "componente": "", "r": None},
    {"x": 10.0, "y": 0.0, "z": 0.0, "componente": "curva", "r": 1.5},
    {"x": 10.0, "y": 0.0, "z": 6.0, "componente": "te_cego", "r": None},
    {"x": 10.0, "y": 20.0, "z": 6.0, "componente": "reducao", "r": None},
]}
# o texto tem de ocupar ao menos esta fração do lado maior da folha SVG (9 unidades em 1200 = 0.0075; o defeito da
# rota dava 9 em ~40 000 = 0.0002)
FRACAO_MINIMA_SVG = 0.005
TEXTO_MINIMO_PDF_PT = 5.0   # o texto do PDF em pontos tipográficos (o defeito: 12 × 0.06 = 0.72 pt)


CHOKE = {"p1_bara": 100.0, "p2_bara": 40.0, "rho1_m": 300.0, "rho2_m": 200.0, "carga": 0.05, "unidade": "g_s"}
FAIXA_BORDA = 0.01   # a faixa da borda da folha que tem de ficar branca [fração do lado]: a folga é MARGEM = 8 %


def _vista(qapp, qual: str):
    from core.dnv import choke_abertura
    from core.dnv.caso import Caso
    from core.geometria import rota as rota_geo
    from gui.desenhos.vista_modelo import VistaModelo
    from idiomas import Tradutor

    vista = VistaModelo(Tradutor("pt", 3))
    vista.resize(1200, 800)
    if qual == "rota":
        vista.mostrar_rota(rota_geo.validar(ROTA), None)
    elif qual == "choke":
        vista.mostrar_choke(CHOKE, choke_abertura.calcular(**CHOKE))
    else:
        vista.mostrar(Caso.de_dict({"componente": "curva"}))
    qapp.processEvents()
    from PyQt6.QtWidgets import QGraphicsSimpleTextItem

    textos = [i for i in vista.cena.items() if isinstance(i, QGraphicsSimpleTextItem) and i.text()]
    assert textos, "o desenho não tem texto: a régua não provaria nada"
    return vista


@pytest.mark.parametrize("qual", ["curva", "rota"])
def test_svg_com_texto_legivel(qapp, tmp_path: Path, qual: str):
    vista = _vista(qapp, qual)
    destino = tmp_path / "d.svg"
    vista.exportar(destino)
    raiz = ET.parse(destino).getroot()
    caixa = [float(v) for v in raiz.get("viewBox").split()]
    lado = max(caixa[2], caixa[3])
    tamanhos = [float(e.get("font-size")) for e in raiz.iter() if e.tag.endswith("text") and e.get("font-size")]
    textos = ["".join(e.itertext()).strip() for e in raiz.iter() if e.tag.endswith("text")]
    print(f"{qual}: lado {lado!r}, tamanhos {sorted(set(tamanhos))!r}, {len(textos)} textos")
    assert tamanhos and min(tamanhos) / lado >= FRACAO_MINIMA_SVG, (min(tamanhos), lado)
    for texto in vista.textos_cotas:   # cada texto de cota da tela está no arquivo
        assert any(texto in t or t in texto for t in textos if t), texto


@pytest.mark.parametrize("qual", ["curva", "rota"])
def test_pdf_com_texto_legivel(qapp, tmp_path: Path, qual: str):
    vista = _vista(qapp, qual)
    destino = tmp_path / "d.pdf"
    vista.exportar(destino)
    escalas, fontes = [], []
    for bloco in re.finditer(rb"stream\r?\n(.*?)endstream", destino.read_bytes(), re.S):
        try:
            conteudo = zlib.decompress(bloco.group(1))
        except zlib.error:
            continue
        primeira = re.search(rb"([-\d.]+) 0 0 ([-\d.]+) [-\d.]+ [-\d.]+ cm", conteudo)
        tf = [float(x) for x in re.findall(rb"/F\d+ ([\d.]+) Tf", conteudo)]
        if primeira and tf:
            escalas.append(float(primeira.group(1)))
            fontes += tf
    assert escalas and fontes, "o PDF não tem texto"
    menor_pt = min(fontes) * min(escalas)   # o tamanho do texto em pontos: px do dispositivo × (72 / ppp)
    print(f"{qual}: escala {escalas[0]!r}, fontes {sorted(set(fontes))!r} → {menor_pt!r} pt")
    assert menor_pt >= TEXTO_MINIMO_PDF_PT, menor_pt


def _borda_branca(imagem) -> list[tuple[int, int]]:
    """Os pixels não brancos da faixa da borda (FAIXA_BORDA de cada lado): um texto cortado pela folha deixa tinta
    ali, porque a folga MARGEM em volta do desenho é bem mais larga que a faixa."""
    from PyQt6.QtGui import QColor

    largura, altura = imagem.width(), imagem.height()
    fx, fy = max(1, round(FAIXA_BORDA * largura)), max(1, round(FAIXA_BORDA * altura))
    branco = QColor("white").rgb()
    sujos = []
    for x in range(largura):
        for y in list(range(fy)) + list(range(altura - fy, altura)):
            if imagem.pixel(x, y) != branco:
                sujos.append((x, y))
    for y in range(altura):
        for x in list(range(fx)) + list(range(largura - fx, largura)):
            if imagem.pixel(x, y) != branco:
                sujos.append((x, y))
    return sujos


@pytest.mark.parametrize("sufixo", [".png", ".svg"])
@pytest.mark.parametrize("qual", ["curva", "rota", "choke"])
def test_texto_inteiro_dentro_da_folha(qapp, tmp_path: Path, qual: str, sufixo: str):
    """Nenhum texto cortado pela borda da folha: os textos têm o tamanho da tela, e a área exportada os conta na
    escala da folha (VistaModelo.area_exportada). O caso que caiu: o rótulo das janelas da gaiola no corte do
    choke, cortado à direita no SVG."""
    from PyQt6.QtCore import QRectF
    from PyQt6.QtGui import QColor, QImage, QPainter
    from PyQt6.QtSvg import QSvgRenderer

    vista = _vista(qapp, qual)
    destino = tmp_path / f"d{sufixo}"
    vista.exportar(destino)
    if sufixo == ".png":
        imagem = QImage(str(destino))
    else:
        leitor = QSvgRenderer(str(destino))
        tamanho = leitor.defaultSize()
        imagem = QImage(tamanho.width(), tamanho.height(), QImage.Format.Format_ARGB32)
        imagem.fill(QColor("white"))
        pintor = QPainter(imagem)
        leitor.render(pintor, QRectF(0, 0, imagem.width(), imagem.height()))
        pintor.end()
    assert not imagem.isNull()
    sujos = _borda_branca(imagem.convertToFormat(QImage.Format.Format_RGB32))
    assert not sujos, f"{len(sujos)} pixels de tinta na borda, o primeiro em {sujos[0]}"
