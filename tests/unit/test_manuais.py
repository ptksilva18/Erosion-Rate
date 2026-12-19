"""Os manuais (docs/manual/) dizem a verdade sobre o código.

- Toda equação que o código cita («Eq. x.y» em core/) existe na referência de cálculo (3.1 a 3.4, 4.1 a 4.63) e está
  na matriz de rastreio do manual técnico; e toda equação da referência tem a sua linha na matriz.
- Cada função e cada régua que as três matrizes (equações, tabelas, métodos) citam existe de verdade.
- O apêndice das mensagens do manual do usuário é o que `scripts/manual_figuras.py mensagens` gera dos textos da
  tela (um aviso novo, ou um texto mudado, sem refazer o apêndice cai aqui), e o projeto de exemplo é o que
  `scripts/manual_figuras.py exemplo` gera — e abre e calcula sem erro.
- Nenhuma constante de tabela da norma foi copiada para os manuais (a decisão do dono, D10c: «Só citar a tabela e o
  código»): as propriedades dos materiais e dos agentes, as constantes do black oil que não são de equação, o C1 da
  galeria e os limites próprios da Tabela 4-1.
- O Word e o PDF de cada manual são os do Markdown atual (a impressão digital nas palavras-chave), cada equação é
  uma equação nativa do Word, e cada figura e cada diagrama vão dentro do .docx (D-2026-12-19-11).
- Toda imagem dos manuais é um arquivo que existe (os desenhos e os gráficos em SVG em figuras/, as capturas em PNG em
  capturas/: nenhuma equação em imagem), e todo link interno aponta para um arquivo e uma secção que existem.
"""
from __future__ import annotations

import ast
import importlib
import json
import re
import unicodedata
import zipfile
import zlib
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]
PASTA = RAIZ / "docs" / "manual"
TECNICOS = sorted(PASTA.glob("*/MANUAL_TECNICO.md"))
USUARIOS = sorted(PASTA.glob("*/MANUAL_USUARIO.md"))
MANUAIS = [PASTA / "MANUAL.md", *TECNICOS, *USUARIOS]
# as equações da referência de cálculo: o capítulo 3 (3.1 a 3.4) e o capítulo 4 (4.1 a 4.63)
EQUACOES = {f"3.{i}" for i in range(1, 5)} | {f"4.{i}" for i in range(1, 64)}

_CITACAO = re.compile(r"Eqs?\.\s*((?:\d+\.\d+)(?:\s*(?:,|/|e|a|–|-|→|and|to)\s*\d+\.\d+)*)")
_NUMERO_EQ = re.compile(r"\d+\.\d+")
_INTERVALO = re.compile(r"(\d+)\.(\d+)\s*(?:a|–|-|to)\s*(\d+)\.(\d+)")


def _manual_tecnico(lingua: str = "pt") -> str:
    return (PASTA / lingua / "MANUAL_TECNICO.md").read_text(encoding="utf-8")


MATRIZES = {"equacoes": "### 19.1 ", "tabelas": "### 19.2 ", "metodos": "### 19.3 "}   # o título de cada matriz
CAPITULO_MATRIZ = "## 19. "


def _matriz(texto: str, nome: str) -> list[list[str]]:
    """As linhas da primeira tabela depois do título da matriz (MATRIZES; o mesmo número nas duas línguas), sem o
    cabeçalho. Os marcadores são os títulos, visíveis: um comentário HTML seria texto escondido (a varredura)."""
    linhas_texto = texto.splitlines()
    titulos = [i for i, ln in enumerate(linhas_texto) if ln.startswith(MATRIZES[nome])]
    assert len(titulos) == 1, nome
    linhas: list[str] = []
    for ln in linhas_texto[titulos[0] + 1:]:
        if ln.strip().startswith("|"):
            linhas.append(ln.strip())
        elif linhas or ln.startswith("#"):
            break   # a tabela acabou (ou veio outro título antes dela)
    assert len(linhas) > 2, nome
    return [[c.strip() for c in ln.strip("|").split("|")] for ln in linhas[2:]]


def _citadas_no_codigo() -> dict[str, list[str]]:
    """Cada equação citada por «Eq. x.y» em core/ → onde (arquivo:linha). Um intervalo («4.23–4.26», «4.9 a 4.11»)
    vale por todas as equações dele."""
    achadas: dict[str, list[str]] = {}
    for arquivo in sorted((RAIZ / "core").rglob("*.py")):
        for numero_linha, linha in enumerate(arquivo.read_text(encoding="utf-8").splitlines(), start=1):
            for citacao in _CITACAO.finditer(linha):
                trecho = citacao.group(1)
                numeros = set(_NUMERO_EQ.findall(trecho))
                for a, b, c, d in _INTERVALO.findall(trecho):
                    if a == c:
                        numeros |= {f"{a}.{i}" for i in range(int(b), int(d) + 1)}
                onde = f"{arquivo.relative_to(RAIZ).as_posix()}:{numero_linha}"
                for n in numeros:
                    achadas.setdefault(n, []).append(onde)
    return achadas


def _resolver(pontilhado: str):
    """`a.b.c.nome` (ou `a.b.Classe.atributo`) → o objeto; AssertionError com o nome se não existe."""
    partes = pontilhado.split(".")
    for corte in range(len(partes) - 1, 0, -1):
        try:
            objeto = importlib.import_module(".".join(partes[:corte]))
        except ModuleNotFoundError:
            continue
        for nome in partes[corte:]:
            assert hasattr(objeto, nome), pontilhado
            objeto = getattr(objeto, nome)
        return objeto
    raise AssertionError(pontilhado)


def _regua_existe(referencia: str) -> bool:
    arquivo, _, nome = referencia.partition("::")
    caminho = RAIZ / arquivo
    if not caminho.is_file() or not nome:
        return False
    arvore = ast.parse(caminho.read_text(encoding="utf-8"))
    return any(isinstance(n, ast.FunctionDef) and n.name == nome for n in ast.walk(arvore))


def _codigos(celula: str) -> list[str]:
    return re.findall(r"`([^`]+)`", celula)


# ---- as equações ----------------------------------------------------------------------------------------------
def test_equacoes_citadas_no_codigo_existem_e_estao_na_matriz():
    citadas = _citadas_no_codigo()
    print(f"{len(citadas)} equações citadas em core/")
    fora = {n: onde for n, onde in citadas.items() if n not in EQUACOES}
    assert not fora, f"o código cita equações que a referência não tem: {fora}"
    na_matriz = {linha[0] for linha in _matriz(_manual_tecnico(), "equacoes")}
    faltam = {n: citadas[n] for n in citadas if n not in na_matriz}
    assert not faltam, f"equações citadas no código e ausentes da matriz do manual técnico: {faltam}"


@pytest.mark.parametrize("arquivo", TECNICOS, ids=lambda p: p.parent.name)
def test_matriz_cobre_todas_as_equacoes(arquivo: Path):
    linhas = _matriz(arquivo.read_text(encoding="utf-8"), "equacoes")
    numeros = [linha[0] for linha in linhas]
    assert len(numeros) == len(set(numeros)), "equação repetida na matriz"
    assert set(numeros) == EQUACOES, (sorted(EQUACOES - set(numeros)), sorted(set(numeros) - EQUACOES))
    for linha in linhas:   # cada linha com a função e a régua (o corpo: test_cada_equacao_escrita_no_corpo)
        assert len(linha) == 3 and _codigos(linha[1]) and _codigos(linha[2]), linha


@pytest.mark.parametrize("arquivo", TECNICOS, ids=lambda p: p.parent.name)
@pytest.mark.parametrize("nome", ["equacoes", "tabelas", "metodos"])
def test_funcoes_e_reguas_da_matriz_existem(arquivo: Path, nome: str):
    linhas = _matriz(arquivo.read_text(encoding="utf-8"), nome)
    for linha in linhas:
        for pontilhado in _codigos(linha[1]):
            _resolver(pontilhado)
        for referencia in _codigos(linha[2]):
            assert _regua_existe(referencia), referencia


@pytest.mark.parametrize("arquivo", TECNICOS, ids=lambda p: p.parent.name)
def test_cada_equacao_escrita_no_corpo(arquivo: Path):
    """Toda equação da referência aparece no corpo do manual técnico como «(Eq. x.y)» ao lado da fórmula, ou citada
    num texto «Eq. x.y» — nenhuma fica só na matriz."""
    texto = arquivo.read_text(encoding="utf-8")
    assert texto.count("\n" + CAPITULO_MATRIZ) == 1
    corpo = texto[:texto.index("\n" + CAPITULO_MATRIZ)]
    citadas: set[str] = set()
    for citacao in _CITACAO.finditer(corpo):
        trecho = citacao.group(1)
        citadas |= set(_NUMERO_EQ.findall(trecho))
        for a, b, c, d in _INTERVALO.findall(trecho):
            if a == c:
                citadas |= {f"{a}.{i}" for i in range(int(b), int(d) + 1)}
    assert EQUACOES <= citadas, sorted(EQUACOES - citadas, key=lambda s: tuple(map(int, s.split("."))))


# ---- o que o script gera ----------------------------------------------------------------------------------------
def _script():
    return importlib.import_module("scripts.manual_figuras")


@pytest.mark.parametrize("arquivo", USUARIOS, ids=lambda p: p.parent.name)
def test_apendice_das_mensagens_e_o_gerado(arquivo: Path):
    script = _script()
    atual = script.bloco_atual(arquivo.read_text(encoding="utf-8"), arquivo.parent.name)
    assert atual is not None, "a marca do apêndice das mensagens falta (ou está repetida)"
    assert atual == script.bloco_mensagens(arquivo.parent.name), (
        "o apêndice das mensagens não é o dos textos da tela: rode "
        f"`python scripts/manual_figuras.py mensagens --lingua {arquivo.parent.name}`")
    textos = importlib.import_module(f"idiomas.{arquivo.parent.name}").TEXTOS
    chaves = [c for c in textos if c.startswith(script.PREFIXOS_MENSAGEM)]
    assert len(chaves) > 50 and all(f"`{c}`" in atual for c in chaves)


def test_projeto_de_exemplo_e_o_gerado_e_calcula():
    from core import analises as an
    from core.projeto import carregar

    script = _script()
    assert script.ARQUIVO_EXEMPLO.read_text(encoding="utf-8") == script.texto_exemplo(), (
        "o projeto de exemplo não é o que o script gera: rode `python scripts/manual_figuras.py exemplo`")
    projeto = carregar(script.ARQUIVO_EXEMPLO)
    por_id, calculos = projeto.por_id(), {}
    assert {a.tipo for a in projeto.analises} == set(an.TIPOS)   # um exemplo de cada tipo
    for versao, analise in enumerate(projeto.analises, start=1):
        calculo = an.calcular(analise, versao, calculos, por_id)
        assert calculo.erro is None, (analise.id, calculo.erro)
        calculos[analise.id] = calculo
    curva = calculos[script.ID_CURVA].resultado   # a análise 1 é o exemplo da secção 4.7: o manual cita estes números
    assert repr(curva.e_lm_mm_ton) == "0.014395967310546785"
    assert repr(curva.e_ly_mm_ano) == "0.0014395967310546786"


# ---- as constantes de tabela -----------------------------------------------------------------------------------
_NUMERO = re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)(?:\s*\\cdot\s*10\^\{(-?\d+)\}|[eE](-?\d+))?(?![\d])")


def _proibidas(tecnico: bool) -> dict[float, str]:
    """As constantes de tabela que os manuais não copiam, cada uma com a origem. As genéricas (0, 1, 5, 1000…) não
    entram: elas aparecem em qualquer texto e não identificam a tabela."""
    from core.dnv import agentes, constantes, limites, materiais
    from core.dnv.componentes.choke_galeria import C1_GALERIA

    proibidas: dict[float, str] = {}
    for m in materiais.TABELA_3_2:
        proibidas.setdefault(m.rho_t, f"Tabela 3-2, ρ_t de {m.chave}")
        proibidas.setdefault(m.k, f"Tabela 3-2, K de {m.chave}")
    for g in agentes.TABELA_5:
        if g.rho_p is not None:
            proibidas.setdefault(g.rho_p, f"Tabela 5-1, ρ_p de {g.chave}")
        if g.k_aco is not None:
            proibidas.setdefault(g.k_aco, f"Tabela 5-2, K de {g.chave}")
    proibidas.update({constantes.T0_K: "Tabela 4-3, T0", constantes.R_UNIVERSAL: "Tabela 4-3, R",
                      C1_GALERIA: "Tabela 4-5, C1", constantes.DUCTIL_B: "Eq. 3.3, B (ao lado da equação)"})
    if tecnico:   # a Tabela 4-1: só os limites que não são números genéricos
        for chave in ("rho_p", "rho_t", "rho_l", "rho_g", "mu_l", "mu_g", "ppmv", "d_p_mm"):
            faixa = limites.TABELA_4_1[chave]
            for valor in (faixa.minimo, faixa.maximo):
                if valor not in (0.0, 1.0, 5.0, 1000.0):
                    proibidas.setdefault(valor, f"Tabela 4-1, {chave}")
    return proibidas


@pytest.mark.parametrize("arquivo", [*TECNICOS, *USUARIOS], ids=lambda p: f"{p.parent.name}/{p.stem}")
def test_nenhuma_constante_de_tabela_copiada(arquivo: Path):
    proibidas = _proibidas(arquivo.name == "MANUAL_TECNICO.md")
    achadas = []
    for numero, linha in enumerate(arquivo.read_text(encoding="utf-8").splitlines(), start=1):
        for m in _NUMERO.finditer(linha):
            valor = float(m.group(1)) * 10.0 ** int(m.group(2) or m.group(3) or 0)
            if valor in proibidas:
                achadas.append(f"linha {numero}: {m.group(0)} ({proibidas[valor]})")
    assert not achadas, achadas


# ---- as imagens e os links ---------------------------------------------------------------------------------------
_LINK = re.compile(r"(!?)\[[^\]]*\]\(([^)\s]+)\)")


def _ancora(titulo: str) -> str:
    """A âncora que o GitHub dá a um título: minúsculas, letras, números, `_` e `-` ficam, o espaço vira `-`."""
    saida = []
    for ch in titulo.strip().lower():
        if ch == " ":
            saida.append("-")
        elif ch in "-_" or unicodedata.category(ch)[0] in "LMN":
            saida.append(ch)
    return "".join(saida)


def _ancoras(arquivo: Path) -> set[str]:
    return {_ancora(ln.lstrip("#")) for ln in arquivo.read_text(encoding="utf-8").splitlines()
            if re.match(r"#{1,6} ", ln)}


@pytest.mark.parametrize("arquivo", MANUAIS, ids=lambda p: p.relative_to(PASTA).as_posix())
def test_imagens_e_links_existem(arquivo: Path):
    texto = arquivo.read_text(encoding="utf-8")
    imagens = 0
    for imagem, alvo in _LINK.findall(texto):
        if re.match(r"[a-z]+://", alvo):
            continue
        caminho, _, ancora = alvo.partition("#")
        destino = (arquivo.parent / caminho).resolve() if caminho else arquivo
        assert destino.exists(), alvo
        if ancora:
            assert ancora in _ancoras(destino), f"{alvo}: a secção não existe"
        if imagem:
            imagens += 1
            relativo = destino.relative_to(PASTA).as_posix()
            assert (relativo.startswith("figuras/") and relativo.endswith(".svg")) or (
                relativo.startswith("capturas/") and relativo.endswith(".png")), alvo
    if arquivo.name == "MANUAL_USUARIO.md":
        assert imagens >= 20, imagens   # os desenhos, os gráficos e as capturas do exemplo


def test_figuras_svg_com_texto():
    """Os SVG dos manuais têm os textos como texto (editáveis): os gráficos com `svg.fonttype = none` e os desenhos
    pela cena do Qt. Um SVG com o texto virado curva não traz nenhum <text>."""
    figuras = sorted((PASTA / "figuras").rglob("*.svg"))
    assert figuras
    for figura in figuras:
        conteudo = figura.read_text(encoding="utf-8")
        assert "<text" in conteudo, figura.name


def test_exemplo_de_rota_do_manual_le_como_csv():
    """O CSV da rota escrito no manual do usuário é lido pelo programa e dá os nós do projeto de exemplo."""
    from core.geometria.rota_csv import ler_csv

    texto = (PASTA / "pt" / "MANUAL_USUARIO.md").read_text(encoding="utf-8")
    bloco = re.search(r"```csv\n(.*?)```", texto, re.S)
    assert bloco is not None
    exemplo = json.loads(_script().texto_exemplo())
    rota = next(a for a in exemplo["analises"] if a["tipo"] == "rota")
    assert ler_csv(bloco.group(1)) == rota["entradas"]["nos"]


# ---- o Word e o PDF (D-2026-12-19-11) ----------------------------------------------------------------------------
# Gerados por scripts/manual_word.py (na nuvem ou no Linux: pandoc, XeLaTeX); estas réguas não precisam de nenhum dos
# dois: leem o .docx (um zip de XML) e o PDF (os fluxos comprimidos) com a biblioteca padrão.
def _word():
    return importlib.import_module("scripts.manual_word")


_MANUAIS_MD = [*TECNICOS, *USUARIOS]
_TEX_RESTANTE = re.compile(r"\$\$|\\(?:frac|text|mathrm|cdot|qquad|quad|alpha|rho|left|right|begin|end)(?![A-Za-z])")


def _partes_docx(caminho: Path) -> dict[str, str]:
    with zipfile.ZipFile(caminho) as pacote:
        return {nome: pacote.read(nome).decode("utf-8") for nome in pacote.namelist()
                if nome.endswith((".xml", ".rels"))}


def _textos_pdf(caminho: Path) -> list[bytes]:
    dados = caminho.read_bytes()
    assert dados.startswith(b"%PDF-")
    textos = [dados]
    for inicio in re.finditer(rb"stream\r?\n", dados):
        try:
            textos.append(zlib.decompressobj().decompress(dados[inicio.end():]))
        except zlib.error:
            continue
    return textos


@pytest.mark.parametrize("arquivo", _MANUAIS_MD, ids=lambda p: f"{p.parent.name}-{p.stem}")
def test_word_e_pdf_sao_os_do_markdown_atual(arquivo: Path):
    """O .docx e o PDF carregam nas palavras-chave a impressão digital do Markdown e de cada imagem que ele mostra:
    um manual (ou uma figura) mudado sem refazer o Word e o PDF cai aqui."""
    word = _word()
    marca = word.PREFIXO_IMPRESSAO + word.impressao(arquivo)
    comando = f"`python scripts/manual_word.py word --lingua {arquivo.parent.name}`"
    docx, pdf = arquivo.with_suffix(".docx"), arquivo.with_suffix(".pdf")
    assert docx.is_file() and pdf.is_file(), f"faltam o .docx ou o PDF: rode {comando}"
    nucleo = _partes_docx(docx)["docProps/core.xml"]
    assert marca in nucleo, f"o .docx não é o do Markdown atual: rode {comando}"
    em_utf16 = marca.encode("utf-16-be").hex().encode("ascii")
    assert any(marca.encode("ascii") in t or em_utf16 in t.lower() for t in _textos_pdf(pdf)), (
        f"o PDF não é o do Markdown atual: rode {comando}")


@pytest.mark.parametrize("arquivo", _MANUAIS_MD, ids=lambda p: f"{p.parent.name}-{p.stem}")
def test_word_tem_cada_equacao_como_equacao_do_word(arquivo: Path):
    """Cada equação do Markdown é uma equação nativa do Word (OMML: m:oMathPara em bloco, m:oMath na linha), na mesma
    conta; e nenhum texto do Word guarda LaTeX que não virou equação."""
    em_bloco, na_linha = _word().contar_equacoes(arquivo.read_text(encoding="utf-8"))
    documento = _partes_docx(arquivo.with_suffix(".docx"))["word/document.xml"]
    assert documento.count("<m:oMathPara>") == em_bloco
    assert documento.count("<m:oMath>") == em_bloco + na_linha
    restos = []
    for corrida in re.findall(r"<w:r>.*?</w:r>", documento, re.S):
        if 'w:val="VerbatimChar"' in corrida:
            continue   # o código na linha (o manual cita «$$…$$» como código ao explicar a notação)
        restos += [t for t in re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", corrida) if _TEX_RESTANTE.search(t)]
    assert not restos, restos[:5]


@pytest.mark.parametrize("arquivo", _MANUAIS_MD, ids=lambda p: f"{p.parent.name}-{p.stem}")
def test_word_traz_cada_figura_e_cada_diagrama(arquivo: Path):
    """Toda imagem do Markdown e cada diagrama Mermaid vão dentro do .docx; cada SVG com a imagem de reserva em PNG;
    e o PNG de cada diagrama é o do texto atual do bloco Mermaid."""
    word = _word()
    texto = arquivo.read_text(encoding="utf-8")
    for numero, codigo in enumerate(word.blocos_mermaid(texto), start=1):
        png = word.arquivo_diagrama(arquivo.parent.name, arquivo.stem, numero)
        assert word.texto_png(png).get("Comment") == word.PREFIXO_DIAGRAMA + word.sha_texto(codigo), (
            f"{png.name} não é o do bloco Mermaid {numero}: rode `python scripts/manual_word.py diagramas`")
    imagens = word.imagens_do_markdown(arquivo)
    partes = _partes_docx(arquivo.with_suffix(".docx"))
    documento = partes["word/document.xml"]
    assert documento.count("<wp:docPr ") == len(imagens)
    assert documento.count("<asvg:svgBlip ") == sum(1 for i in imagens if i.suffix == ".svg")
    assert "<a:blip>" not in documento   # toda imagem com a referência à figura (o SVG, com a reserva)
    relacoes = partes["word/_rels/document.xml.rels"]
    assert ".svgz" not in relacoes
