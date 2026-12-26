"""O desenho exportado em SVG e em PDF traz os textos das cotas legíveis (BUGS.md §25).

Os textos e as setas das cotas têm o tamanho da TELA (ItemIgnoresTransformations): no arquivo vetorial eles valem
o que valem na folha em que a cena é desenhada. Antes, o SVG tinha o tamanho da cena (a rota: dezenas de milhares
de unidades, o texto de 9 unidades sumia) e o PDF saía a 1200 ppp (o texto com menos de 1 pt). A régua mede, no
próprio arquivo, o tamanho do texto contra o lado maior da folha (SVG) e o tamanho do texto em pontos (PDF).
"""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

import pytest

from tests.harness_janelas import VARIAVEL_FONTES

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


def _sem_fonte(vista) -> bool:
    """O processo não tem fonte nenhuma: a família real do texto sai vazia, o texto vira caixas desenhadas como caminho
    e o PDF não tem texto a medir (medido no PC do dono, BUGS.md §26)."""
    from PyQt6.QtGui import QFontInfo
    from PyQt6.QtWidgets import QGraphicsSimpleTextItem

    texto = next(i for i in vista.cena.items() if isinstance(i, QGraphicsSimpleTextItem) and i.text())
    return QFontInfo(texto.font()).family() == ""


def exportar_pdf_nativo(qual: str, destino: str) -> None:
    """Corre num processo à parte, na plataforma NATIVA (a do programa de verdade, com as fontes do sistema): monta a
    mesma vista que a régua e grava o PDF. Recusa (código de saída ≠ 0) se nem lá houver fonte."""
    import os

    from PyQt6.QtWidgets import QApplication

    app = QApplication([])
    vista = _vista(app, qual)
    if _sem_fonte(vista):
        raise RuntimeError(f"a plataforma {app.platformName()!r} também não tem fonte")
    vista.exportar(Path(destino))
    print(f"plataforma {app.platformName()}", flush=True)
    os._exit(0)   # sem fechar a janela: o encerramento do Qt fora do pytest não interessa aqui


def _exportar_pdf_noutro_processo(qual: str, destino: Path) -> None:
    """O PDF exportado na plataforma nativa, num processo à parte (sem as variáveis do offscreen das réguas)."""
    import os
    import subprocess

    raiz = Path(__file__).resolve().parents[2]
    ambiente = {k: v for k, v in os.environ.items() if k not in ("QT_QPA_PLATFORM", VARIAVEL_FONTES)}
    feito = subprocess.run(
        [sys.executable, "-c",
         "import sys; from tests.unit.test_exportar_desenho import exportar_pdf_nativo as f; f(sys.argv[1], sys.argv[2])",
         qual, str(destino)],
        cwd=raiz, env=ambiente, capture_output=True, text=True, timeout=120)
    print(feito.stdout.strip())
    assert feito.returncode == 0 and destino.is_file(), (feito.returncode, feito.stdout, feito.stderr)


@pytest.mark.parametrize("qual", ["curva", "rota"])
def test_pdf_com_texto_legivel(qapp, tmp_path: Path, qual: str):
    """No PDF, o texto é texto (uma fonte embutida, `Tf`) e mede ≥ TEXTO_MINIMO_PDF_PT. No Windows o offscreen das
    réguas desenha as letras por outro caminho que o programa (BUGS.md §26 e §32): lá o PDF é exportado na plataforma
    nativa num processo à parte e medido aqui do mesmo jeito; a régua não é pulada em nenhum sistema."""
    destino = tmp_path / "d.pdf"
    if sys.platform == "win32":
        _exportar_pdf_noutro_processo(qual, destino)
    else:
        _vista(qapp, qual).exportar(destino)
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


def test_o_png_e_a_folha_do_svg(qapp, tmp_path: Path):
    """No PNG o que tem o tamanho da tela (os textos, as setas) ocupa a mesma fração da folha que no SVG (BUGS.md §42). Antes, os 2400 px
    da imagem eram a folha, e o texto saía com metade do tamanho. Uma placa de 60 por 40 px da tela, sem depender de fonte nenhuma."""
    from PyQt6.QtCore import QRectF, Qt
    from PyQt6.QtGui import QColor, QImage, QPen
    from PyQt6.QtWidgets import QGraphicsItem, QGraphicsRectItem

    from gui.desenhos.vista_modelo import LARGURA_PNG, LARGURA_SVG

    vista = _vista(qapp, "choke")
    placa = QGraphicsRectItem(QRectF(0.0, 0.0, 60.0, 40.0))
    placa.setBrush(QColor("#ff00ff"))
    placa.setPen(QPen(Qt.PenStyle.NoPen))
    placa.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations)
    placa.setPos(vista.cena.itemsBoundingRect().center())
    placa.setZValue(1.0e6)
    vista.cena.addItem(placa)
    vista.exportar(tmp_path / "d.png")
    vista.exportar(tmp_path / "d.svg")
    imagem = QImage(str(tmp_path / "d.png"))
    assert max(imagem.width(), imagem.height()) == LARGURA_PNG
    cor = QColor("#ff00ff").rgb()
    linhas = [sum(imagem.pixel(x, y) == cor for x in range(imagem.width())) for y in range(imagem.height())]
    razao = LARGURA_PNG / LARGURA_SVG
    assert abs(max(linhas) - 60.0 * razao) <= 2.0 and abs(sum(n > 0 for n in linhas) - 40.0 * razao) <= 2.0
    folha = [float(v) for v in re.search(r'viewBox="([^"]*)"', (tmp_path / "d.svg").read_text(encoding="utf-8")).group(1).split()]
    assert imagem.width() / imagem.height() == pytest.approx(folha[2] / folha[3], abs=2.0 / LARGURA_PNG)


# ---- o traço do SVG na escala do desenho (BUGS.md §27) ------------------------------------------------------------
def _larguras_caneta() -> set[float]:
    """As larguras das canetas dos desenhos (gui/desenhos/cena.py): as dos estilos, a do trecho da rota, as das canetas de cor (1 px, o
    padrão de `_caneta_cor`, e 2 px, a seta) e a do contorno dos textos."""
    from gui.desenhos.cena import CONTORNO_PX, ESTILOS, LARGURA_TUBO

    return {largura for _cor, largura, _padrao in ESTILOS.values()} | {1.0, 2.0, LARGURA_TUBO, 2.0 * CONTORNO_PX}


@pytest.mark.parametrize("qual", ["curva", "rota", "choke"])
def test_svg_traco_na_escala_do_desenho(qapp, tmp_path: Path, qual: str):
    """Nenhum `vector-effect` no SVG exportado (o Word e o rsvg o ignoram); cada traço tem a espessura escrita no
    elemento e, vezes a escala do grupo, dá a largura da caneta em unidades da folha (a rota e o choke têm escala
    < 1, onde a linha sumia; a curva > 1, onde engrossava)."""
    import re

    from gui.desenhos.svg_traco import _GRUPO, _escala

    vista = _vista(qapp, qual)
    destino = tmp_path / "d.svg"
    vista.exportar(destino)
    texto = destino.read_text(encoding="utf-8")
    assert "vector-effect" not in texto
    escalas, efetivas = set(), set()
    for grupo in _GRUPO.finditer(texto):
        s = _escala(grupo.group(1))
        for tag in re.findall(r"<(?:polyline|polygon|path|circle|line|rect|ellipse)\b[^>]*>", grupo.group(2)):
            largura = re.search(r'\sstroke-width="([^"]*)"', tag)
            if s != 1.0:
                assert largura, tag[:80]
                escalas.add(s)
            efetiva = float(largura.group(1)) * s if largura else float(
                re.search(r'\sstroke-width="([^"]*)"', grupo.group(1)).group(1))
            efetivas.add(efetiva)
    print(f"{qual}: escalas {sorted(escalas)!r}, larguras na folha {sorted(efetivas)!r}")
    assert escalas, "nenhum grupo com escala: a régua não provaria nada"
    larguras = _larguras_caneta()
    for efetiva in efetivas:
        assert any(abs(efetiva - w) <= 1e-9 * w for w in larguras), (efetiva, sorted(larguras))


def test_fixar_tracos_conta_exata_e_recusa_giro():
    """A conta num SVG no formato do Qt: W/s na espessura, no tracejado e no deslocamento; o texto fora; a matriz com
    giro recusada."""
    from gui.desenhos.svg_traco import fixar_tracos

    s = 0.25
    qt = ('<g fill="none" stroke="black" stroke-width="1">\n'
          f'<g stroke="#000" stroke-dasharray="4,2,1,2" stroke-dashoffset="1" stroke-width="2" '
          f'transform="matrix({s!r},0,0,{s!r},10,20)"\n>\n'
          '<polyline fill="none" vector-effect="non-scaling-stroke" points="0,0 100,0 " />\n</g>\n'
          '<g stroke="#000" stroke-width="1" transform="matrix(1,0,0,1,0,0)"\n>\n<text x="0" y="0">a</text>\n</g>\n</g>')
    saida = fixar_tracos(qt)
    assert "vector-effect" not in saida
    assert (f'<polyline fill="none" stroke-width="{2.0 / s!r}" stroke-dasharray="{4.0 / s!r},{2.0 / s!r},'
            f'{1.0 / s!r},{2.0 / s!r}" stroke-dashoffset="{1.0 / s!r}" points="0,0 100,0 " />') in saida
    assert '<text x="0" y="0">a</text>' in saida
    with pytest.raises(ValueError):
        fixar_tracos(qt.replace(f"matrix({s!r},0,0,{s!r}", f"matrix({s!r},0.1,0,{s!r}"))
