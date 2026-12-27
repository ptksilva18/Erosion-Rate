"""Os manuais em Word (.docx) e em PDF, gerados do Markdown de docs/manual/<lingua>/ (D-2026-12-19-11).

O Markdown continua a fonte no git (as equações em LaTeX, os diagramas em Mermaid, as figuras SVG e PNG de
`scripts/manual_figuras.py`); o Word e o PDF são o que o usuário lê. No Word cada equação é uma equação NATIVA do Word
(OMML, editável no editor de equações), nunca imagem nem texto; as figuras vão dentro do arquivo. O PDF sai da MESMA
árvore do pandoc que gera o .docx (o mesmo texto, as mesmas figuras), composto pelo XeLaTeX.

No Markdown cada equação está numa das duas formas em que o GitHub não mexe no LaTeX (D-2026-12-27-4): $`…`$ na linha e
um bloco de código `math` quando a equação ocupa a linha inteira. Em `$…$` e `$$…$$` ele aplica antes as regras do
Markdown, e um espaço fino (`\\,`) vira uma vírgula. O pandoc 3.1.3 só lê a forma com cifrões: `para_pandoc` troca uma
pela outra, com o mesmo LaTeX.

Uso (da raiz do repositório; só na nuvem ou no Linux, como as figuras: precisa do pandoc, do rsvg-convert, do
XeLaTeX com as fontes DejaVu e, para os diagramas, do node com o playwright e o mermaid):
    python scripts/manual_word.py diagramas --lingua pt --mermaid <caminho do mermaid.min.js>
    python scripts/manual_word.py word --lingua pt

`diagramas` desenha cada bloco Mermaid do manual num PNG (figuras/<lingua>/<manual>_diagrama_<n>.png, a 2× com
192 ppp no arquivo, o sha256 do texto do bloco gravado no PNG). `word` gera MANUAL_*.docx e MANUAL_*.pdf ao lado do
Markdown; qualquer aviso do pandoc é erro. A impressão digital do Markdown e de cada imagem que ele usa vai nas
palavras-chave do .docx e do PDF: a régua tests/unit/test_manuais.py confere que o Word e o PDF são os do Markdown
atual, que o número de equações do Word é o do Markdown e que nenhuma equação ficou como texto TeX.

A organização no estilo das Diretivas ISO/IEC, Parte 2 (D-2026-12-20-1), escrita no Markdown e levada ao Word e ao
PDF: a linha da edição logo abaixo do título («Edição N — AAAA-MM-DD») vai ao cabeçalho de cada página, ao lado do
título; a legenda «Tabela N — …», o parágrafo logo antes da tabela, vira a legenda da tabela (em cima dela); a
legenda «Figura N — …», o parágrafo logo depois de um bloco Mermaid, vira a legenda do diagrama (embaixo dele, como a
de toda figura, que é o texto da imagem); o número de cada fórmula (`\\tag{N.n}`) fica à direita dela no PDF e, no
Word (o pandoc 3.1.3 descarta o `\\tag` no OMML sem aviso), vai depois da fórmula, dentro da equação.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
import time
import zlib
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PASTA_MANUAL = RAIZ / "docs" / "manual"
LINGUAS_MANUAL = ("pt", "en")   # o dono, 2026-12-19: «apenas em portugues e ingles os manuais»
MANUAIS = ("MANUAL_USUARIO", "MANUAL_TECNICO")
IDIOMA_DOCUMENTO = {"pt": "pt-BR", "en": "en-US"}
NOME_DIAGRAMA = {"pt": "Diagrama", "en": "Diagram"}
VERSAO_PANDOC = "3.1.3"         # a versão com que os arquivos foram gerados e conferidos (o OMML muda entre versões)
LEITOR = "markdown+gfm_auto_identifiers"   # as âncoras como as do GitHub: os links internos do Sumário valem no Word
PREFIXO_IMPRESSAO = "fonte-sha256:"
PREFIXO_DIAGRAMA = "mermaid-sha256:"
# a data dos arquivos gerados (SOURCE_DATE_EPOCH do pandoc): fixa, para o .docx sair igual byte a byte do mesmo
# Markdown; 2026-12-19 00:00 UTC, o dia da decisão
DATA_FIXA = 1797638400
# a página: A4 retrato [twips = 1/1440 pol], margens de 2 cm, o rodapé com o número da página
A4_TWIPS = (11906, 16838)
MARGEM_TWIPS = 1134
CABECALHO_RODAPE_TWIPS = 709
CORPO_MEIOS_PONTOS = 22         # o corpo do texto, 11 pt (o padrão do pandoc é 12)
BORDA_TABELA = '<w:{lado} w:val="single" w:sz="4" w:space="0" w:color="A0A0A0"/>'
LARGURA_RESERVA_PX = 2000       # a imagem de reserva de cada SVG no .docx [px de largura]
# o PDF: do mesmo Markdown (a mesma árvore que vai ao Word) pelo XeLaTeX — as equações pelo próprio TeX. O PDF pelo
# LibreOffice a partir do .docx foi medido e recusado (2026-12-19): o importador de OMML dele mostrou «\(Eq. 4.4\)» no
# lugar de «(Eq. 4.4)» e cortou a Eq. 3.3 em «F(α) = A ¿»; no .docx o OMML está certo.
MOTOR_PDF = "xelatex"
VARIAVEIS_PDF = ("papersize=a4", "geometry=margin=2cm", "fontsize=11pt", "mainfont=DejaVu Serif",
                 "sansfont=DejaVu Sans", "monofont=DejaVu Sans Mono", "colorlinks=true", "linkcolor=blue",
                 "urlcolor=blue",
                 # a figura fica onde o texto a pôs (o LaTeX a levava para outra página, longe do parágrafo)
                 r"header-includes=\usepackage{float}\floatplacement{figure}{H}",
                 # a legenda é a do Markdown, que já diz «Figura N —» ou «Tabela N —» (sem o «Figura 1:» do LaTeX)
                 r"header-includes=\usepackage{caption}\captionsetup{labelformat=empty}")
# o cabeçalho do PDF: o título à esquerda e a edição à direita, o número da página no pé ({titulo} e {edicao} já
# escapados para o LaTeX)
CABECALHO_PDF = (r"header-includes=\usepackage{fancyhdr}\setlength{\headheight}{14pt}\pagestyle{fancy}\fancyhf{}"
                 r"\fancyhead[L]{\small {titulo}}\fancyhead[R]{\small {edicao}}\fancyfoot[C]{\thepage}"
                 r"\renewcommand{\headrulewidth}{0.4pt}")
CABECALHO_MEIOS_PONTOS = 18     # o texto do cabeçalho do Word, 9 pt
EDICAO = re.compile(r"^(?:Edição|Edition) \d+ — \d{4}-\d{2}-\d{2}$")
LEGENDA_TABELA = re.compile(r"^(?:Tabela|Table) (?:[A-Z]\.)?\d+ — \S")
LEGENDA_FIGURA = re.compile(r"^(?:Figura|Figure) (?:[A-Z]\.)?\d+ — \S")
_TAG = re.compile(r"\\tag\{([^{}]*)\}")
FRACAO_IMAGEM_CELULA = 0.92     # a imagem numa célula do Word: esta fração da largura da coluna (a margem da célula)
PASSADAS_LATEX = 2
TRANSBORDO_MAX_PT = 1.0         # [pt] o quanto uma linha do PDF pode passar da margem (o arredondamento do TeX)
LARGURA_COLUNA_MIN = 10        # [caracteres] o peso mínimo de uma coluna de tabela
LARGURA_COLUNA_MAX = 60         # [caracteres] o peso máximo
FATOR_PALAVRA = 1.3             # a maior palavra da coluna pesa 1.3 caracteres médios por caractere
CARACTERES_LINHA = 80           # os caracteres médios numa linha da tabela (A4, margens de 2 cm, 11 pt)
ESCALA_DIAGRAMA = 2             # o PNG do diagrama a 2 px por px CSS
PPP_DIAGRAMA = 192              # 96 ppp × ESCALA_DIAGRAMA: o Word mostra o diagrama no tamanho do navegador

_MERMAID = re.compile(r"^```mermaid[ \t]*\n(.*?)^```[ \t]*$", re.S | re.M)
# o bloco Mermaid com a legenda «Figura N — …» no parágrafo logo depois dele (uma linha em branco entre os dois)
_MERMAID_LEGENDA = re.compile(r"^```mermaid[ \t]*\n(.*?)^```[ \t]*\n[ \t]*\n((?:Figura|Figure) [^\n]+)\n",
                              re.S | re.M)
_IMAGEM = re.compile(r"!\[[^\]]*\]\(([^)\s]+)\)")
_FENCE = re.compile(r"^```.*?^```[ \t]*$", re.S | re.M)
# uma equação em bloco (na margem, recuada num item de lista ou logo depois do número dele), outro bloco de código, uma
# equação na linha ou código na linha: vale o que começa primeiro no texto, e assim um código que cita a notação fica código
_MATEMATICA = re.compile(
    r"^(?P<antes>[ \t]*(?:(?:\d+\.|[-*])[ \t]+)?)```math[ \t]*\n(?P<bloco>.*?)\n[ \t]*```[ \t]*$"
    r"|(?P<cerca>^```.*?^```[ \t]*$)"
    r"|\$`(?P<linha>[^`]+)`\$"
    r"|(?P<crases>`+)(?!`).*?(?<!`)(?P=crases)(?!`)", re.S | re.M)


# ---- o que a régua também usa (sem pandoc) -----------------------------------------------------------------------
def blocos_mermaid(texto: str) -> list[str]:
    """O texto de cada bloco Mermaid do Markdown, na ordem."""
    return _MERMAID.findall(texto)


def arquivo_diagrama(lingua: str, manual: str, numero: int) -> Path:
    return PASTA_MANUAL / "figuras" / lingua / f"{manual.lower().removeprefix('manual_')}_diagrama_{numero}.png"


def sha_texto(texto: str) -> str:
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def imagens_do_markdown(caminho_md: Path) -> list[Path]:
    """As imagens que o Markdown mostra, na ordem: as dos links de imagem e os PNG dos diagramas Mermaid."""
    texto = caminho_md.read_text(encoding="utf-8")
    sem_codigo = _FENCE.sub("", texto)
    imagens = [(caminho_md.parent / alvo).resolve() for alvo in _IMAGEM.findall(sem_codigo)]
    manual = caminho_md.stem
    imagens += [arquivo_diagrama(caminho_md.parent.name, manual, n)
                for n in range(1, len(blocos_mermaid(texto)) + 1)]
    return imagens


def impressao(caminho_md: Path) -> str:
    """O sha256 do Markdown e de cada imagem que ele mostra (o caminho relativo e os bytes), na ordem."""
    h = hashlib.sha256()
    h.update(caminho_md.read_bytes().replace(b"\r\n", b"\n"))
    for imagem in imagens_do_markdown(caminho_md):
        h.update(b"\0" + imagem.relative_to(PASTA_MANUAL).as_posix().encode("utf-8") + b"\0")
        h.update(imagem.read_bytes() if imagem.suffix.lower() == ".png"
                 else imagem.read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()


def equacoes(texto: str) -> tuple[list[str], list[str]]:
    """(em bloco, na linha) — o LaTeX de cada equação do Markdown, na ordem: os blocos `math` e as $`…`$. Um cifrão que
    sobra fora do código é erro (`\\$` é um cifrão do texto): seria uma equação em `$…$` ou `$$…$$`, que o GitHub altera."""
    em_bloco: list[str] = []
    na_linha: list[str] = []

    def separar(m: re.Match[str]) -> str:
        if m["bloco"] is not None:
            em_bloco.append(m["bloco"].lstrip())
        elif m["linha"] is not None:
            na_linha.append(m["linha"])
        return ""

    resto = _MATEMATICA.sub(separar, texto).replace("\\$", "")
    i = resto.find("$")
    if i >= 0:
        raise ValueError(f"um cifrão fora de $`…`$ e do código, em «{resto[max(0, i - 40):i + 40]}»: o GitHub altera o "
                         "LaTeX de uma equação em $…$ ou $$…$$")
    return em_bloco, na_linha


def contar_equacoes(texto: str) -> tuple[int, int]:
    """(em bloco, na linha) — quantas equações o Markdown tem."""
    em_bloco, na_linha = equacoes(texto)
    return len(em_bloco), len(na_linha)


def para_pandoc(texto: str) -> str:
    """O Markdown com cada equação na forma que o pandoc 3.1.3 lê (`$$…$$` e `$…$`), com o mesmo LaTeX. O código fica."""
    def trocar(m: re.Match[str]) -> str:
        if m["bloco"] is not None:
            return f"{m['antes']}$${m['bloco'].lstrip()}$$"
        if m["linha"] is not None:
            return f"${m['linha']}$"
        return m.group(0)

    return _MATEMATICA.sub(trocar, texto)


def texto_png(caminho: Path) -> dict[str, str]:
    """Os blocos tEXt de um PNG."""
    dados = caminho.read_bytes()
    textos: dict[str, str] = {}
    posicao = 8
    while posicao < len(dados):
        tamanho, tipo = struct.unpack(">I4s", dados[posicao:posicao + 8])
        corpo = dados[posicao + 8:posicao + 8 + tamanho]
        if tipo == b"tEXt":
            chave, _, valor = corpo.partition(b"\0")
            textos[chave.decode("latin-1")] = valor.decode("latin-1")
        posicao += 12 + tamanho
    return textos


# ---- os diagramas ----------------------------------------------------------------------------------------------
_JS_DIAGRAMA = r"""
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [, , mermaidJs, fonte, saida, escala] = process.argv;
  const navegador = await chromium.launch();
  const pagina = await navegador.newPage({ deviceScaleFactor: Number(escala) });
  await pagina.setContent('<html><body style="margin:0;background:#ffffff"><div id="alvo"></div></body></html>');
  await pagina.addScriptTag({ path: mermaidJs });
  await pagina.evaluate(async (codigo) => {
    // os diagramas são mapas mentais (D-2026-12-20-2): o tema base com uma cor suave por ramo e o texto escuro;
    // os rótulos em HTML (o PNG é a foto do navegador, e o rótulo em SVG puro sai fora da caixa no mapa mental)
    const ramos = ['#dbe7f5', '#e3efe0', '#f6ead9', '#ece3f3', '#f3e0e0', '#dff0ee', '#efefd9', '#e6e6e6'];
    const cores = {};
    for (let i = 0; i < 12; i++) {
      cores['cScale' + i] = ramos[i % ramos.length];
      cores['cScaleLabel' + i] = '#1f2933';
    }
    mermaid.initialize({ startOnLoad: false, theme: 'base', htmlLabels: true, themeVariables: cores,
                         fontFamily: 'Arial, sans-serif' });
    const { svg } = await mermaid.render('diagrama', codigo);
    const alvo = document.getElementById('alvo');
    alvo.innerHTML = svg;
    const el = alvo.querySelector('svg');
    const caixa = el.viewBox.baseVal;
    el.removeAttribute('style');
    el.setAttribute('width', String(Math.ceil(caixa.width)));
    el.setAttribute('height', String(Math.ceil(caixa.height)));
  }, fs.readFileSync(fonte, 'utf8'));
  await pagina.locator('#alvo svg').screenshot({ path: saida, omitBackground: false });
  await navegador.close();
})().catch((erro) => { console.error(erro); process.exit(1); });
"""


def _bloco_png(tipo: bytes, corpo: bytes) -> bytes:
    return struct.pack(">I", len(corpo)) + tipo + corpo + struct.pack(">I", zlib.crc32(tipo + corpo) & 0xFFFFFFFF)


def _marcar_png(caminho: Path, textos: dict[str, str], ppp: int) -> None:
    """Grava a resolução (pHYs) e os textos (tEXt) logo depois do IHDR, tirando os que já houver."""
    dados = caminho.read_bytes()
    assert dados[:8] == b"\x89PNG\r\n\x1a\n", caminho
    blocos = []
    posicao = 8
    while posicao < len(dados):
        tamanho, tipo = struct.unpack(">I4s", dados[posicao:posicao + 8])
        blocos.append((tipo, dados[posicao + 8:posicao + 8 + tamanho]))
        posicao += 12 + tamanho
    por_metro = round(ppp / 0.0254)
    novos = [_bloco_png(b"pHYs", struct.pack(">IIB", por_metro, por_metro, 1))]
    novos += [_bloco_png(b"tEXt", chave.encode("latin-1") + b"\0" + valor.encode("latin-1"))
              for chave, valor in textos.items()]
    saida = bytearray(dados[:8])
    for tipo, corpo in blocos:
        if tipo in (b"pHYs", b"tEXt"):
            continue
        saida += _bloco_png(tipo, corpo)
        if tipo == b"IHDR":
            for bloco in novos:
                saida += bloco
    caminho.write_bytes(bytes(saida))


def gerar_diagramas(lingua: str, mermaid_js: Path) -> list[Path]:
    feitos: list[Path] = []
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "diagrama.js"
        script.write_text(_JS_DIAGRAMA, encoding="utf-8")
        for manual in MANUAIS:
            caminho_md = PASTA_MANUAL / lingua / f"{manual}.md"
            if not caminho_md.exists():
                continue
            for numero, codigo in enumerate(blocos_mermaid(caminho_md.read_text(encoding="utf-8")), start=1):
                fonte = Path(tmp) / f"{manual}_{numero}.mmd"
                fonte.write_text(codigo, encoding="utf-8")
                destino = arquivo_diagrama(lingua, manual, numero)
                subprocess.run(["node", str(script), str(mermaid_js), str(fonte), str(destino),
                                str(ESCALA_DIAGRAMA)], check=True)
                _marcar_png(destino, {"Comment": PREFIXO_DIAGRAMA + sha_texto(codigo)}, PPP_DIAGRAMA)
                feitos.append(destino)
    return feitos


# ---- o Word ----------------------------------------------------------------------------------------------------
def _xml(texto: str) -> str:
    return texto.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _referencia(destino: Path, titulo: str, edicao: str) -> None:
    """O documento de referência do pandoc com a página A4, o cabeçalho com o título e a edição, o rodapé numerado,
    o corpo a 11 pt e as tabelas com grade."""
    padrao = subprocess.run(["pandoc", "--print-default-data-file", "reference.docx"], check=True,
                            capture_output=True).stdout
    origem = destino.with_suffix(".origem.docx")
    origem.write_bytes(padrao)
    w = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    r = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    rodape = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
              f'<w:ftr xmlns:w="{w}" xmlns:r="{r}"><w:p><w:pPr><w:jc w:val="center"/></w:pPr>'
              '<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> PAGE </w:instrText>'
              '</w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r>'
              '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p></w:ftr>')
    # o cabeçalho: o título à esquerda, a edição na tabulação à direita (na margem direita: a largura do texto), um
    # filete embaixo, 9 pt
    largura_texto = A4_TWIPS[0] - 2 * MARGEM_TWIPS
    corrida = f'<w:rPr><w:sz w:val="{CABECALHO_MEIOS_PONTOS}"/><w:szCs w:val="{CABECALHO_MEIOS_PONTOS}"/></w:rPr>'
    cabecalho = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                 f'<w:hdr xmlns:w="{w}" xmlns:r="{r}"><w:p><w:pPr>'
                 '<w:pBdr><w:bottom w:val="single" w:sz="4" w:space="1" w:color="A0A0A0"/></w:pBdr>'
                 f'<w:tabs><w:tab w:val="right" w:pos="{largura_texto}"/></w:tabs></w:pPr>'
                 f'<w:r>{corrida}<w:t xml:space="preserve">{_xml(titulo)}</w:t></w:r>'
                 f'<w:r>{corrida}<w:tab/></w:r>'
                 f'<w:r>{corrida}<w:t xml:space="preserve">{_xml(edicao)}</w:t></w:r></w:p></w:hdr>')
    secao = (f'<w:sectPr><w:headerReference w:type="default" r:id="rIdCabecalhoManual"/>'
             f'<w:footerReference w:type="default" r:id="rIdRodapeManual"/>'
             f'<w:pgSz w:w="{A4_TWIPS[0]}" w:h="{A4_TWIPS[1]}"/>'
             f'<w:pgMar w:top="{MARGEM_TWIPS}" w:right="{MARGEM_TWIPS}" w:bottom="{MARGEM_TWIPS}" '
             f'w:left="{MARGEM_TWIPS}" w:header="{CABECALHO_RODAPE_TWIPS}" w:footer="{CABECALHO_RODAPE_TWIPS}" '
             'w:gutter="0"/></w:sectPr>')
    bordas = "".join(BORDA_TABELA.format(lado=lado) for lado in ("top", "left", "bottom", "right",
                                                                   "insideH", "insideV"))
    with zipfile.ZipFile(origem) as zin, zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            dados = zin.read(item.filename)
            if item.filename == "word/document.xml":
                texto_xml = dados.decode("utf-8")
                # a referência padrão do pandoc 3.1.3 termina o corpo com uma seção vazia: ela vira a do manual
                if texto_xml.count("<w:sectPr />") != 1 or texto_xml.count("<w:sectPr") != 1 \
                        or f'xmlns:r="{r}"' not in texto_xml:
                    raise RuntimeError("a referência padrão do pandoc mudou: rever _referencia")
                dados = texto_xml.replace("<w:sectPr />", secao).encode("utf-8")
            elif item.filename == "word/_rels/document.xml.rels":
                texto_xml = dados.decode("utf-8")
                dados = texto_xml.replace(
                    "</Relationships>",
                    '<Relationship Id="rIdRodapeManual" Type="http://schemas.openxmlformats.org/officeDocument/'
                    '2006/relationships/footer" Target="footer1.xml"/>'
                    '<Relationship Id="rIdCabecalhoManual" Type="http://schemas.openxmlformats.org/officeDocument/'
                    '2006/relationships/header" Target="header1.xml"/></Relationships>').encode("utf-8")
            elif item.filename == "[Content_Types].xml":
                texto_xml = dados.decode("utf-8")
                dados = texto_xml.replace(
                    "</Types>",
                    '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-'
                    'officedocument.wordprocessingml.footer+xml"/>'
                    '<Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-'
                    'officedocument.wordprocessingml.header+xml"/></Types>').encode("utf-8")
            elif item.filename == "word/styles.xml":
                texto_xml = dados.decode("utf-8")
                antes = texto_xml
                texto_xml = texto_xml.replace('<w:sz w:val="24" />', f'<w:sz w:val="{CORPO_MEIOS_PONTOS}" />', 1)
                texto_xml = texto_xml.replace('<w:szCs w:val="24" />',
                                              f'<w:szCs w:val="{CORPO_MEIOS_PONTOS}" />', 1)
                inicio = texto_xml.index('w:styleId="Table">')
                marca = texto_xml.index("<w:tblInd ", inicio)
                texto_xml = texto_xml[:marca] + f"<w:tblBorders>{bordas}</w:tblBorders>" + texto_xml[marca:]
                assert texto_xml != antes
                dados = texto_xml.encode("utf-8")
            zout.writestr(item, dados)
        zout.writestr("word/footer1.xml", rodape)
        zout.writestr("word/header1.xml", cabecalho)
    origem.unlink()


def _texto_inlines(inlines: list) -> str:
    partes = []
    for x in inlines:
        t = x.get("t")
        if t == "Str":
            partes.append(x["c"])
        elif t in ("Space", "SoftBreak", "LineBreak"):
            partes.append(" ")
        elif t in ("Code", "Math"):
            partes.append(x["c"][1])
        elif t in ("Emph", "Strong", "Strikeout", "Superscript", "Subscript", "SmallCaps", "Underline"):
            partes.append(_texto_inlines(x["c"]))
        elif t in ("Link", "Span", "Quoted", "Cite"):
            partes.append(_texto_inlines(x["c"][1] if t != "Quoted" else x["c"][1]))
    return "".join(partes)


def _filtrar(no, identificadores: set[str], ancoras: list[str]):
    """Os links: um para outro arquivo (o outro manual, o projeto de exemplo) vira o texto dele — no Word e no PDF
    não há o arquivo ao lado; um para dentro do documento (#âncora) fica, e a âncora tem de existir."""
    if isinstance(no, list):
        saida = []
        for x in no:
            r = _filtrar(x, identificadores, ancoras)
            if isinstance(r, list) and isinstance(x, dict):
                saida.extend(r)
            else:
                saida.append(r)
        return saida
    if isinstance(no, dict):
        if no.get("t") == "Link":
            _atributos, conteudo, (alvo, _titulo) = no["c"]
            conteudo = _filtrar(conteudo, identificadores, ancoras)
            if alvo.startswith("#"):
                ancoras.append(alvo[1:])
                no["c"][1] = conteudo
                return no
            if re.match(r"^[a-z]+://", alvo) or alvo.startswith("mailto:"):
                no["c"][1] = conteudo
                return no
            return conteudo
        if no.get("t") == "Header":
            identificadores.add(no["c"][1][0])
        return {k: _filtrar(v, identificadores, ancoras) for k, v in no.items()}
    return no


def _legendas_tabelas(no, sem_legenda: list[str]):
    """Em cada lista de blocos, o parágrafo «Tabela N — …» logo antes de uma tabela vira a legenda dela (e sai do
    texto); uma tabela sem esse parágrafo vai para `sem_legenda` (o texto da 1.ª célula, para o erro dizer qual)."""
    if isinstance(no, list):
        saida = []
        for x in no:
            x = _legendas_tabelas(x, sem_legenda)
            if isinstance(x, dict) and x.get("t") == "Table":
                anterior = saida[-1] if saida else None
                if (isinstance(anterior, dict) and anterior.get("t") == "Para"
                        and LEGENDA_TABELA.match(_texto_inlines(anterior["c"]))):
                    saida.pop()
                    x["c"][1] = [None, [{"t": "Plain", "c": anterior["c"]}]]
                else:
                    sem_legenda.append(_texto_blocos(x["c"][3])[:60])
            saida.append(x)
        return saida
    if isinstance(no, dict):
        return {k: _legendas_tabelas(v, sem_legenda) for k, v in no.items()}
    return no


def _numeros_formulas_docx(no):
    """Só no Word: `\\tag{N.n}` vira `\\qquad\\text{(N.n)}` no fim da fórmula (o pandoc 3.1.3 descarta o `\\tag` no
    OMML sem aviso: o número sumia do Word). No PDF o `\\tag` fica e o LaTeX põe o número na margem direita."""
    if isinstance(no, list):
        return [_numeros_formulas_docx(x) for x in no]
    if isinstance(no, dict):
        if no.get("t") == "Math" and no["c"][0]["t"] == "DisplayMath":
            formula = no["c"][1]
            numeros = _TAG.findall(formula)
            if len(numeros) != 1:
                raise RuntimeError(f"uma fórmula em bloco sem número, ou com mais de um: {formula[:80]}")
            formula = _TAG.sub("", formula).rstrip() + r" \qquad\text{(" + numeros[0] + ")}"
            return {"t": "Math", "c": [no["c"][0], formula]}
        return {k: _numeros_formulas_docx(v) for k, v in no.items()}
    return no


def _contar_matematica(no, contagem: dict[str, int]) -> None:
    if isinstance(no, dict):
        if no.get("t") == "Math":
            contagem[no["c"][0]["t"]] += 1
        for v in no.values():
            _contar_matematica(v, contagem)
    elif isinstance(no, list):
        for v in no:
            _contar_matematica(v, contagem)


def _texto_blocos(no) -> str:
    """O texto corrido de um trecho da árvore (para medir as colunas)."""
    if isinstance(no, list):
        return " ".join(_texto_blocos(x) for x in no)
    if isinstance(no, dict):
        t = no.get("t")
        if t == "Str":
            return no["c"]
        if t in ("Code", "Math", "RawInline"):
            return no["c"][1]
        if t in ("Space", "SoftBreak", "LineBreak"):
            return " "
        return _texto_blocos(no.get("c", []))
    return ""


def _maior_palavra(no) -> int:
    """O maior trecho que não quebra linha: no texto, a palavra; no código, o pedaço entre as quebras do PDF."""
    if isinstance(no, list):
        return max((_maior_palavra(x) for x in no), default=0)
    if isinstance(no, dict):
        t = no.get("t")
        if t == "Str":
            return len(no["c"])
        if t == "Code":
            return max(len(p) for p in re.split("[" + re.escape("".join(sorted(_QUEBRA_DEPOIS))) + "]",
                                                no["c"][1]))
        if t == "Math":
            return 0
        return _maior_palavra(no.get("c", []))
    return 0


def _larguras_tabelas(no) -> None:
    """Cada tabela ganha larguras de coluna proporcionais ao maior texto da coluna (entre LARGURA_COLUNA_MIN e
    LARGURA_COLUNA_MAX caracteres): sem elas o pandoc faz colunas que não quebram linha no PDF (o texto de uma coluna
    passava por cima da outra) e deixa a largura ao Word."""
    if isinstance(no, list):
        for x in no:
            _larguras_tabelas(x)
        return
    if not isinstance(no, dict):
        return
    if no.get("t") == "Table":
        _atributos, _legenda, colunas, cabeca, corpos, pe = no["c"]
        linhas = list(cabeca[1]) + list(pe[1])
        for corpo in corpos:
            linhas += list(corpo[2]) + list(corpo[3])
        maiores = [0] * len(colunas)
        palavras = [0] * len(colunas)
        for linha in linhas:
            coluna = 0
            for celula in linha[1]:
                _atr, _alinhamento, _linhas, extensao, blocos = celula
                if extensao == 1:
                    maiores[coluna] = max(maiores[coluna], len(_texto_blocos(blocos)))
                    palavras[coluna] = max(palavras[coluna], _maior_palavra(blocos))
                coluna += extensao
        # o peso: o texto mais longo da coluna, entre o mínimo e o máximo, e nunca menos que a maior palavra vezes
        # FATOR_PALAVRA, mais 2 (os algarismos e o código são mais largos que a letra média do texto)
        pesos = [max(min(max(m, LARGURA_COLUNA_MIN), LARGURA_COLUNA_MAX), math.ceil(FATOR_PALAVRA * p) + 2)
                 for m, p in zip(maiores, palavras)]
        # cada coluna tem ao menos a fração da linha que a maior palavra ocupa (a linha cabe CARACTERES_LINHA
        # caracteres médios); o resto da linha vai às colunas na proporção do peso
        minimos = [(math.ceil(FATOR_PALAVRA * p) + 2) / CARACTERES_LINHA for p in palavras]
        if sum(minimos) >= 1.0:
            fracoes = [m / sum(minimos) for m in minimos]
        else:
            sobra = 1.0 - sum(minimos)
            fracoes = [m + sobra * peso / sum(pesos) for m, peso in zip(minimos, pesos)]
        for indice, fracao in enumerate(fracoes):
            colunas[indice][1] = {"t": "ColWidth", "c": fracao}
    for valor in no.values():
        _larguras_tabelas(valor)


def _com_largura(no, largura: str):
    if isinstance(no, list):
        return [_com_largura(x, largura) for x in no]
    if isinstance(no, dict):
        if no.get("t") == "Image":
            (identificador, classes, chaves), legenda, alvo = no["c"]
            chaves = [par for par in chaves if par[0] not in ("width", "height")] + [["width", largura]]
            return {"t": "Image", "c": [[identificador, classes, chaves], legenda, alvo]}
        return {k: _com_largura(v, largura) for k, v in no.items()}
    return no


def _imagens_em_tabela_docx(no):
    """Só no Word: uma imagem dentro de uma célula de tabela ganha a largura da coluna (o pandoc limita a imagem à
    largura da página, não à da célula: o desenho de um componente, de 400 mm no SVG, saía maior que a célula). No
    PDF o LaTeX já a limita à largura da célula."""
    if isinstance(no, list):
        return [_imagens_em_tabela_docx(x) for x in no]
    if isinstance(no, dict):
        if no.get("t") == "Table":
            atributos, legenda, colunas, cabeca, corpos, pe = no["c"]
            fracoes = [c[1]["c"] if c[1].get("t") == "ColWidth" else 1.0 / len(colunas) for c in colunas]

            def linha(row):
                coluna, celulas = 0, []
                for celula in row[1]:
                    atr, alinhamento, nlinhas, extensao, blocos = celula
                    fracao = sum(fracoes[coluna:coluna + extensao])
                    largura = f"{100.0 * fracao * FRACAO_IMAGEM_CELULA:.1f}%"
                    celulas.append([atr, alinhamento, nlinhas, extensao, _com_largura(blocos, largura)])
                    coluna += extensao
                return [row[0], celulas]

            cabeca = [cabeca[0], [linha(r) for r in cabeca[1]]]
            corpos = [[c[0], c[1], [linha(r) for r in c[2]], [linha(r) for r in c[3]]] for c in corpos]
            pe = [pe[0], [linha(r) for r in pe[1]]]
            return {"t": "Table", "c": [atributos, legenda, colunas, cabeca, corpos, pe]}
        return {k: _imagens_em_tabela_docx(v) for k, v in no.items()}
    return no


_ESCAPE_LATEX = {"\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "$": r"\$", "&": r"\&", "#": r"\#",
                 "^": r"\^{}", "_": r"\_", "%": r"\%", "~": r"\textasciitilde{}"}
_QUEBRA_DEPOIS = set("._/:,=(-")


def _codigo_quebravel(no):
    """No PDF, o código na linha pode quebrar depois de . _ / : , = ( - (um caminho ou um nome longo passava da
    margem e da coluna da tabela). Só no PDF: no Word o código fica como o pandoc o escreve."""
    if isinstance(no, list):
        return [_codigo_quebravel(x) for x in no]
    if isinstance(no, dict):
        if no.get("t") == "Code":
            partes = []
            for caractere in no["c"][1]:
                partes.append(_ESCAPE_LATEX.get(caractere, caractere))
                if caractere in _QUEBRA_DEPOIS:
                    partes.append(r"\allowbreak{}")
            return {"t": "RawInline", "c": ["latex", r"\texttt{" + "".join(partes) + "}"]}
        return {k: _codigo_quebravel(v) for k, v in no.items()}
    return no


def _pandoc(argumentos: list[str], entrada: bytes, ambiente: dict[str, str]) -> bytes:
    feito = subprocess.run(["pandoc", *argumentos], input=entrada, capture_output=True, env=ambiente)
    aviso = feito.stderr.decode("utf-8", "replace").strip()
    if feito.returncode != 0 or aviso:
        raise RuntimeError(f"pandoc {' '.join(argumentos)}: {aviso or feito.returncode}")
    return feito.stdout


def gerar_word(lingua: str) -> list[Path]:
    versao = subprocess.run(["pandoc", "--version"], check=True, capture_output=True, text=True).stdout.split()[1]
    if versao != VERSAO_PANDOC:
        raise RuntimeError(f"pandoc {versao}: os arquivos foram conferidos com o {VERSAO_PANDOC}; rever antes")
    if shutil.which("rsvg-convert") is None:
        raise RuntimeError("falta o rsvg-convert (o pandoc faz com ele a imagem de reserva de cada SVG)")
    ambiente = dict(os.environ, SOURCE_DATE_EPOCH=str(DATA_FIXA))
    pasta = PASTA_MANUAL / lingua
    feitos: list[Path] = []
    with tempfile.TemporaryDirectory() as tmp:
        for manual in MANUAIS:
            caminho_md = pasta / f"{manual}.md"
            if not caminho_md.exists():
                continue
            texto = caminho_md.read_text(encoding="utf-8")
            blocos = blocos_mermaid(texto)
            for numero, codigo in enumerate(blocos, start=1):
                png = arquivo_diagrama(lingua, manual, numero)
                if texto_png(png).get("Comment") != PREFIXO_DIAGRAMA + sha_texto(codigo):
                    raise RuntimeError(f"{png.name} não é o do bloco Mermaid {numero}: rode `diagramas` antes")
            legendas = _MERMAID_LEGENDA.findall(texto)
            if len(legendas) != len(blocos):
                raise RuntimeError(f"{caminho_md.name}: {len(blocos)} blocos Mermaid e {len(legendas)} com a legenda "
                                   "«Figura N — …» no parágrafo logo depois do bloco")
            contador = iter(range(1, len(blocos) + 1))
            fonte = _MERMAID_LEGENDA.sub(
                # o bloco e a legenda viram uma figura: a imagem do diagrama com a legenda no texto da imagem (como as
                # outras figuras); o nome do diagrama vai como título: o texto alternativo no Word
                lambda m: (lambda n: f"![{m.group(2)}]"
                           f"({os.path.relpath(arquivo_diagrama(lingua, manual, n), pasta).replace(os.sep, '/')}"
                           f' "{NOME_DIAGRAMA[lingua]} {n}")\n')
                (next(contador)), texto)
            arvore = json.loads(_pandoc(["-f", LEITOR, "-t", "json"], para_pandoc(fonte).encode("utf-8"), ambiente))
            blocos_ast = arvore["blocks"]
            if not blocos_ast or blocos_ast[0]["t"] != "Header" or blocos_ast[0]["c"][0] != 1:
                raise RuntimeError(f"{caminho_md.name}: a primeira linha tem de ser o título (# …)")
            titulo = _texto_inlines(blocos_ast[0]["c"][2])
            if len(blocos_ast) < 2 or blocos_ast[1]["t"] != "Para" \
                    or not EDICAO.match(_texto_inlines(blocos_ast[1]["c"])):
                raise RuntimeError(f"{caminho_md.name}: a linha depois do título tem de ser a edição "
                                   "(«Edição N — AAAA-MM-DD»)")
            edicao = _texto_inlines(blocos_ast[1]["c"])
            referencia = Path(tmp) / f"referencia_{manual}.docx"
            _referencia(referencia, titulo, edicao)
            identificadores: set[str] = set()
            ancoras: list[str] = []
            sem_legenda: list[str] = []
            arvore["blocks"] = _legendas_tabelas(_filtrar(blocos_ast[2:], identificadores, ancoras), sem_legenda)
            if sem_legenda:
                raise RuntimeError(f"{caminho_md.name}: tabelas sem a legenda «Tabela N — …» logo antes: {sem_legenda}")
            faltam = sorted(set(ancoras) - identificadores)
            if faltam:
                raise RuntimeError(f"{caminho_md.name}: âncoras sem título: {faltam}")
            contagem = {"DisplayMath": 0, "InlineMath": 0}
            _contar_matematica(arvore["blocks"], contagem)
            esperado = contar_equacoes(texto)
            if (contagem["DisplayMath"], contagem["InlineMath"]) != esperado:
                raise RuntimeError(f"{caminho_md.name}: o pandoc leu {contagem} equações; o Markdown tem {esperado}")
            sha = impressao(caminho_md)
            arvore["meta"] = {
                "title": {"t": "MetaInlines", "c": [{"t": "Str", "c": titulo}]},
                # a edição sob o título (a primeira página) e no cabeçalho das páginas
                "date": {"t": "MetaInlines", "c": [{"t": "Str", "c": edicao}]},
                "lang": {"t": "MetaInlines", "c": [{"t": "Str", "c": IDIOMA_DOCUMENTO[lingua]}]},
                "keywords": {"t": "MetaList", "c": [
                    {"t": "MetaInlines", "c": [{"t": "Str", "c": PREFIXO_IMPRESSAO + sha}]},
                    {"t": "MetaInlines", "c": [{"t": "Str", "c": f"pandoc-{versao}"}]}]},
            }
            _larguras_tabelas(arvore["blocks"])
            entrada = json.dumps(dict(arvore, blocks=_numeros_formulas_docx(
                _imagens_em_tabela_docx(arvore["blocks"])))).encode("utf-8")
            destino = pasta / f"{manual}.docx"
            _pandoc(["-f", "json", "-t", "docx", "--reference-doc", str(referencia),
                     "--resource-path", str(pasta), "-o", str(destino)], entrada, ambiente)
            _completar_docx(destino, Path(tmp))
            feitos.append(destino)
            pdf = destino.with_suffix(".pdf")
            arvore["blocks"] = _codigo_quebravel(arvore["blocks"])
            cabecalho_pdf = CABECALHO_PDF.replace("{titulo}", _latex_texto(titulo)).replace(
                "{edicao}", _latex_texto(edicao))
            _gerar_pdf(arvore, pasta, pdf, Path(tmp) / f"latex_{manual}", ambiente, cabecalho_pdf)
            feitos.append(pdf)
    return feitos


def _imagens_pdf(no, pasta: Path, trabalho: Path, convertidas: dict[str, str]):
    """As imagens do PDF, copiadas para a pasta de trabalho do XeLaTeX: o SVG vira PDF vetorial (rsvg-convert, o
    texto continua texto), o PNG vai como está."""
    if isinstance(no, list):
        return [_imagens_pdf(x, pasta, trabalho, convertidas) for x in no]
    if isinstance(no, dict):
        if no.get("t") == "Image":
            atributos, legenda, (alvo, titulo) = no["c"]
            origem = (pasta / alvo).resolve()
            if not origem.is_file():
                raise RuntimeError(f"imagem que não existe: {alvo}")
            if alvo not in convertidas:
                # o nome relativo à pasta de trabalho: o PDF guarda o nome de cada figura incluída, e um caminho da
                # pasta temporária mudaria o PDF a cada corrida
                if origem.suffix.lower() == ".svg":
                    nome = f"figura_{len(convertidas) + 1}.pdf"
                    subprocess.run(["rsvg-convert", "--format", "pdf", "-o", str(trabalho / nome), str(origem)],
                                   check=True)
                else:
                    nome = f"figura_{len(convertidas) + 1}{origem.suffix.lower()}"
                    shutil.copyfile(origem, trabalho / nome)
                convertidas[alvo] = nome
            return {"t": "Image", "c": [atributos, _imagens_pdf(legenda, pasta, trabalho, convertidas),
                                        [convertidas[alvo], titulo]]}
        return {k: _imagens_pdf(v, pasta, trabalho, convertidas) for k, v in no.items()}
    return no


_TRANSBORDO = re.compile(r"^Overfull \\hbox \(([\d.]+)pt too wide\) (.*)$", re.M)


def _latex_texto(texto: str) -> str:
    return "".join(_ESCAPE_LATEX.get(caractere, caractere) for caractere in texto)


def _gerar_pdf(arvore: dict, pasta: Path, pdf: Path, trabalho: Path, ambiente: dict[str, str],
               cabecalho: str) -> None:
    """O PDF pelo XeLaTeX, com o registro lido: um caractere que a fonte não tem ou uma linha que passa da margem
    mais de TRANSBORDO_MAX_PT é erro (a linha sai cortada ou some no papel)."""
    trabalho.mkdir()
    arvore = dict(arvore, blocks=_imagens_pdf(arvore["blocks"], pasta, trabalho, {}))
    fonte_tex = trabalho / "manual.tex"
    _pandoc(["-f", "json", "-t", "latex", "--standalone",
             *[f"--variable={v}" for v in (*VARIAVEIS_PDF, cabecalho)],
             "-o", str(fonte_tex)], json.dumps(arvore).encode("utf-8"), ambiente)
    registro = ""
    for _passada in range(PASSADAS_LATEX):   # o sumário dos marcadores e as referências assentam na 2.ª passada
        feito = subprocess.run([MOTOR_PDF, "-interaction=nonstopmode", "-halt-on-error", "manual.tex"],
                               cwd=trabalho, capture_output=True, env=ambiente, timeout=600)
        registro = (trabalho / "manual.log").read_text(encoding="utf-8", errors="replace")
        if feito.returncode != 0:
            raise RuntimeError(f"{pdf.name}: o XeLaTeX parou:\n{registro[-3000:]}")
    problemas = [linha for linha in registro.splitlines() if "Missing character" in linha]
    linhas_tex = fonte_tex.read_text(encoding="utf-8").splitlines()
    for largura, onde in _TRANSBORDO.findall(registro):
        if float(largura) > TRANSBORDO_MAX_PT:
            numero = re.search(r"lines? (\d+)", onde)
            trecho = linhas_tex[int(numero.group(1)) - 1][:160] if numero else ""
            problemas.append(f"{largura} pt a mais: {onde} | {trecho}")
    if problemas:
        raise RuntimeError(f"{pdf.name}: " + "\n".join(problemas))
    shutil.copyfile(trabalho / "manual.pdf", pdf)


def _completar_docx(docx: Path, tmp: Path) -> None:
    """O que o pandoc 3.1.3 não faz no .docx: cada SVG ganha a imagem de reserva em PNG (a que o Word anterior ao
    suporte a SVG e os outros leitores mostram; é o que o próprio Word grava), o SVG vai com a extensão .svg (o
    pandoc 3.1.3 grava «.svgz», que é o nome do SVG comprimido) e toda parte do pacote sai com a data fixa."""
    with zipfile.ZipFile(docx) as zin:
        partes = {item.filename: zin.read(item.filename) for item in zin.infolist()}
    relacoes = partes["word/_rels/document.xml.rels"].decode("utf-8")
    documento = partes["word/document.xml"].decode("utf-8")
    tipos = partes["[Content_Types].xml"].decode("utf-8")
    svgs = []
    for relacao in re.findall(r"<Relationship [^>]*>", relacoes):
        atributos = dict(re.findall(r'(\w+)="([^"]*)"', relacao))
        alvo = re.fullmatch(r"media/(rId\d+)\.svgz", atributos.get("Target", ""))
        if alvo:
            if not atributos.get("Type", "").endswith("/relationships/image"):
                raise RuntimeError(f"{docx.name}: {relacao}")
            svgs.append((atributos["Id"], alvo.group(1)))
    if len(svgs) != len(set(svgs)) or len(svgs) != relacoes.count(".svgz"):
        raise RuntimeError(f"{docx.name}: as relações dos SVG não são as esperadas do pandoc {VERSAO_PANDOC}")
    for identificador, nome in svgs:
        svg = partes.pop(f"word/media/{nome}.svgz")
        partes[f"word/media/{nome}.svg"] = svg
        relacoes = relacoes.replace(f'Target="media/{nome}.svgz"', f'Target="media/{nome}.svg"')
        tipos = tipos.replace(f'PartName="/word/media/{nome}.svgz"', f'PartName="/word/media/{nome}.svg"')
        fonte = tmp / f"{nome}.svg"
        fonte.write_bytes(svg)
        reserva = tmp / f"{nome}.png"
        subprocess.run(["rsvg-convert", "--width", str(LARGURA_RESERVA_PX), "--keep-aspect-ratio",
                        "--background-color", "white", "-o", str(reserva), str(fonte)], check=True)
        id_reserva = f"{identificador}Reserva"
        partes[f"word/media/{nome}_reserva.png"] = reserva.read_bytes()
        relacoes = relacoes.replace(
            "</Relationships>",
            f'<Relationship Id="{id_reserva}" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
            f'relationships/image" Target="media/{nome}_reserva.png" /></Relationships>')
        tipos = tipos.replace(
            "</Types>", f'<Override PartName="/word/media/{nome}_reserva.png" ContentType="image/png" /></Types>')
        vazio = re.compile(r'<a:blip>(<a:extLst>(?:(?!</a:extLst>).)*?<asvg:svgBlip [^>]*r:embed="'
                           + identificador + r'" />)', re.S)
        documento, trocas = vazio.subn(f'<a:blip r:embed="{id_reserva}">' + r"\1", documento)
        if trocas != 1:
            raise RuntimeError(f"{docx.name}: o SVG {identificador} aparece {trocas} vezes no documento")
    partes["word/_rels/document.xml.rels"] = relacoes.encode("utf-8")
    partes["word/document.xml"] = documento.encode("utf-8")
    partes["[Content_Types].xml"] = tipos.encode("utf-8")
    data = tuple(time.gmtime(DATA_FIXA)[:6])
    with zipfile.ZipFile(docx, "w", zipfile.ZIP_DEFLATED) as zout:
        for nome in ["[Content_Types].xml", *sorted(n for n in partes if n != "[Content_Types].xml")]:
            item = zipfile.ZipInfo(nome, date_time=data)
            item.compress_type = zipfile.ZIP_DEFLATED
            zout.writestr(item, partes[nome])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="comando", required=True)
    p = sub.add_parser("diagramas")
    p.add_argument("--lingua", choices=LINGUAS_MANUAL, required=True)
    p.add_argument("--mermaid", type=Path, required=True, help="o mermaid.min.js (do pacote npm mermaid)")
    p = sub.add_parser("word")
    p.add_argument("--lingua", choices=LINGUAS_MANUAL, required=True)
    args = parser.parse_args(argv)
    if args.comando == "diagramas":
        feitos = gerar_diagramas(args.lingua, args.mermaid)
    else:
        feitos = gerar_word(args.lingua)
    for caminho in feitos:
        print(caminho.relative_to(RAIZ).as_posix())
    return 0


if __name__ == "__main__":
    sys.exit(main())
