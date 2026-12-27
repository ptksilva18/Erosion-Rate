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
- Cada equação está na forma que o GitHub desenha certo, dentro do limite dele por página, e chega ao Word e ao PDF com o
  LaTeX de sempre; as duas partes do Markdown do manual técnico são um manual só (D-2026-12-27-4).
- Toda imagem dos manuais é um arquivo que existe (os desenhos e os gráficos em SVG em figuras/, as capturas em PNG em
  capturas/: nenhuma equação em imagem), e todo link interno aponta para um arquivo e uma secção que existem.
- A organização no estilo das Diretivas ISO/IEC, Parte 2 (D-2026-12-20-1): a edição sob o título; o Sumário, o
  Prefácio e a Introdução, as seções numeradas em sequência a partir de 1 Escopo, 2 Referências normativas e 3 Termos,
  os anexos por letra e a Bibliografia no fim; as subseções numeradas sob a sua seção; o Sumário com cada seção; cada
  figura e cada tabela com a legenda «Figura N —»/«Tabela N —» numerada em sequência (A.n no anexo A) e citada no
  texto; cada fórmula em bloco com um número (N.n) da sua seção, em sequência; e toda remissão («Seção N», «ver N.n»,
  «Anexo X», «Figura N», «Tabela N», «Eq. (N.n)») aponta para o que existe. No Word, o cabeçalho com o título e a
  edição e o número de cada fórmula.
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
SEGUNDAS = sorted(PASTA.glob("*/MANUAL_*_2.md"))   # a segunda parte do Markdown de um manual (D-2026-12-27-4)
MANUAIS = [PASTA / "MANUAL.md", *TECNICOS, *SEGUNDAS, *USUARIOS]
# as equações da referência de cálculo: o capítulo 3 (3.1 a 3.4) e o capítulo 4 (4.1 a 4.63)
EQUACOES = {f"3.{i}" for i in range(1, 5)} | {f"4.{i}" for i in range(1, 64)}

_CITACAO = re.compile(r"Eqs?\.\s*((?:\d+\.\d+)(?:\s*(?:,|/|e|a|–|-|→|and|to)\s*\d+\.\d+)*)")
_NUMERO_EQ = re.compile(r"\d+\.\d+")
_INTERVALO = re.compile(r"(\d+)\.(\d+)\s*(?:a|–|-|to)\s*(\d+)\.(\d+)")


def _word():
    return importlib.import_module("scripts.manual_word")


def _ler(arquivo: Path) -> str:
    """O Markdown inteiro de um manual, com a segunda parte dele no lugar."""
    return _word().ler_manual(arquivo)


def _manual_tecnico(lingua: str = "pt") -> str:
    return _ler(PASTA / lingua / "MANUAL_TECNICO.md")


# o título de cada matriz: as subseções do anexo A (o mesmo número nas duas línguas — D-2026-12-20-1)
MATRIZES = {"equacoes": "### A.1 ", "tabelas": "### A.2 ", "metodos": "### A.3 "}
# «## Anexo A (informativo) …» / «## Annex A (informative) …»: o corpo acaba no primeiro anexo
CAPITULO_MATRIZ = re.compile(r"^## (?:Anexo|Annex) [A-Z] ", re.M)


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
    linhas = _matriz(_ler(arquivo), "equacoes")
    numeros = [linha[0] for linha in linhas]
    assert len(numeros) == len(set(numeros)), "equação repetida na matriz"
    assert set(numeros) == EQUACOES, (sorted(EQUACOES - set(numeros)), sorted(set(numeros) - EQUACOES))
    for linha in linhas:   # cada linha com a função e a régua (o corpo: test_cada_equacao_escrita_no_corpo)
        assert len(linha) == 3 and _codigos(linha[1]) and _codigos(linha[2]), linha


@pytest.mark.parametrize("arquivo", TECNICOS, ids=lambda p: p.parent.name)
@pytest.mark.parametrize("nome", ["equacoes", "tabelas", "metodos"])
def test_funcoes_e_reguas_da_matriz_existem(arquivo: Path, nome: str):
    linhas = _matriz(_ler(arquivo), nome)
    for linha in linhas:
        for pontilhado in _codigos(linha[1]):
            _resolver(pontilhado)
        for referencia in _codigos(linha[2]):
            assert _regua_existe(referencia), referencia


@pytest.mark.parametrize("arquivo", TECNICOS, ids=lambda p: p.parent.name)
def test_cada_equacao_escrita_no_corpo(arquivo: Path):
    """Toda equação da referência aparece no corpo do manual técnico como «(Eq. x.y)» ao lado da fórmula, ou citada
    num texto «Eq. x.y» — nenhuma fica só na matriz."""
    texto = _ler(arquivo)
    anexos = list(CAPITULO_MATRIZ.finditer(texto))
    assert len(anexos) == 1, [m.group(0) for m in anexos]
    corpo = texto[:anexos[0].start()]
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
    atual = script.bloco_atual(_ler(arquivo), arquivo.parent.name)
    assert atual is not None, "a marca do apêndice das mensagens falta (ou está repetida)"
    assert atual == script.bloco_mensagens(arquivo.parent.name), (
        "o apêndice das mensagens não é o dos textos da tela: rode "
        f"`python scripts/manual_figuras.py mensagens --lingua {arquivo.parent.name}`")
    textos = importlib.import_module("idiomas").TEXTOS[arquivo.parent.name]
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
    # a mesma curva com o material do usuário ligado ao ensaio do exemplo: os números que a seção 18 cita (14 dígitos:
    # o último bit de uma potência muda de um sistema para o outro)
    com_ensaio = an.nova(an.TIPO_EROSAO, {**por_id[script.ID_CURVA].entradas, **script.MATERIAL_EXEMPLO})
    com_ensaio.depende_de = [script.ID_ENSAIO]
    calculo = an.calcular(com_ensaio, len(calculos) + 1, calculos, {**por_id, com_ensaio.id: com_ensaio})
    print(f"material do usuário: {calculo.resultado.e_lm_mm_ton!r} mm/ton · {[a.chave for a in calculo.avisos]}")
    assert [a.chave for a in calculo.avisos] == ["aviso.material.angulo", "aviso.material.fora_do_ensaio"]
    for arquivo in USUARIOS:
        citados = [float(x) for x in re.findall(r"E_L,m = (0\.00\d{10,}) mm/ton", _ler(arquivo))]
        assert [f"{x:.13e}" for x in citados] == [f"{calculo.resultado.e_lm_mm_ton:.13e}"], arquivo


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


_ANO_DA_OBRA = re.compile(r"^(\[\d+\] [^()]*)\((?:19|20)\d\d\)\.")
# as tabelas das medições do próprio programa com o solver (D-2026-12-23-1 e -2): iterações, diferenças em %, fatores de atrito e erosões
_TABELAS_DE_MEDIDAS = re.compile(r"^(?:Tabela|Table) (?:6|7|8|9|10|11) — ")


def _sem_as_medidas(linhas: list[str]) -> list[str]:
    """As linhas com as das tabelas de medidas em branco (a numeração fica): da legenda até acabar a tabela dela. Um «500»
    ali é a iteração em que uma simulação parou, e um «0.01 %», a diferença medida: não são constantes de tabela nenhuma."""
    saida, dentro = [], False
    for linha in linhas:
        if _TABELAS_DE_MEDIDAS.match(linha):
            dentro = True
        elif dentro and linha and not linha.startswith("|"):
            dentro = False
        saida.append("" if dentro and linha.startswith("|") else linha)
    return saida


@pytest.mark.parametrize("arquivo", [*TECNICOS, *USUARIOS], ids=lambda p: f"{p.parent.name}/{p.stem}")
def test_nenhuma_constante_de_tabela_copiada(arquivo: Path):
    """O ano de uma obra na Bibliografia («[9] Autor (2000).») é uma data, e sai antes da busca; as seis tabelas de medidas
    do programa com o solver também, no manual técnico (as do manual do usuário com os mesmos números são outras)."""
    tecnico = arquivo.name == "MANUAL_TECNICO.md"
    proibidas = _proibidas(tecnico)
    inteiras = _ler(arquivo).splitlines()
    linhas = _sem_as_medidas(inteiras) if tecnico else inteiras
    fora = sum(a != b for a, b in zip(inteiras, linhas, strict=True))
    assert fora == (28 + 18 + 22 + 21 + 16 + 18 if tecnico else 0), fora   # as Tabelas 6 a 11, e nada mais
    achadas = []
    for numero, linha in enumerate(linhas, start=1):
        for m in _NUMERO.finditer(_ANO_DA_OBRA.sub(r"\1", linha)):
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


SO_LINHAS = {"cfd_malha_corte.svg", "cfd_malha_secao.svg", "cfd_te_malha_corte.svg", "cfd_sonda_malha_corte.svg", "cfd_choke_malha_secao.svg"}


def test_figuras_svg_com_texto():
    """Os SVG dos manuais têm os textos como texto (editáveis): os gráficos com `svg.fonttype = none` e os desenhos
    pela cena do Qt. Um SVG com o texto virado curva não traz nenhum <text>. Os da malha do exemplo só têm linhas."""
    figuras = sorted((PASTA / "figuras").rglob("*.svg"))
    assert figuras
    for figura in figuras:
        conteudo = figura.read_text(encoding="utf-8")
        assert ("<text" in conteudo) != (figura.name in SO_LINHAS), figura.name
        if figura.name.startswith("grafico_"):   # a primeira fonte é a do programa, e não a do matplotlibrc de quem os gerou
            assert set(re.findall(r"font-family: '([^']+)'", conteudo)) == {"DejaVu Sans"}, figura.name


def test_exemplo_de_rota_do_manual_le_como_csv():
    """O CSV da rota escrito no manual do usuário é lido pelo programa e dá os nós do projeto de exemplo."""
    from core.geometria.rota_csv import ler_csv

    texto = (PASTA / "pt" / "MANUAL_USUARIO.md").read_text(encoding="utf-8")
    bloco = re.search(r"```csv\n(.*?)```", texto, re.S)
    assert bloco is not None
    exemplo = json.loads(_script().texto_exemplo())
    rota = next(a for a in exemplo["analises"] if a["tipo"] == "rota")
    assert ler_csv(bloco.group(1)) == rota["entradas"]["nos"]


# ---- a organização no estilo das Diretivas ISO/IEC, Parte 2 (D-2026-12-20-1) ------------------------------------
_EDICAO = re.compile(r"^(?:Edição|Edition) \d+ — \d{4}-\d{2}-\d{2}$")
_FRENTE = {"pt": ["Sumário", "Prefácio", "Introdução"], "en": ["Contents", "Foreword", "Introduction"]}
_TRES_PRIMEIRAS = {"pt": ("Escopo", "Referências normativas", "Termos"),
                   "en": ("Scope", "Normative references", "Terms")}
_BIBLIOGRAFIA = {"pt": "Bibliografia", "en": "Bibliography"}
_SECAO = re.compile(r"^(\d+) (\S.*)$")
_ANEXO = re.compile(r"^(?:Anexo|Annex) ([A-Z]) \((?:informativo|normativo|informative|normative)\) (\S.*)$")
_CERCA = re.compile(r"^\s*```")
_LEGENDA = re.compile(r"^(Figura|Figure|Tabela|Table) ((?:[A-Z]\.)?\d+) — \S")
_IMAGEM_SO = re.compile(r"^\s*!\[([^\]]*)\]\([^)\s]+\)\s*$")
_TAG = re.compile(r"\\tag\{([^{}]*)\}")
_ROTULO = r"(?:[A-Z]\.)?\d+(?![\d-]|\.\d)"   # «Tabela 3-2» (com hífen) é da norma, não deste manual
_CITA_ROTULO = re.compile(rf"\b(Figuras?|Figures?|Tabelas?|Tables?) ({_ROTULO}(?:(?:, | e | and | a | to ){_ROTULO})*)")
_CITA_FORMULA = re.compile(r"\bEqs?\. ((?:\((?:[A-Z]|\d+)\.\d+\)(?:,? (?:e|a|ou|and|or|to) |, )?)+)")
_CITA_SECAO = re.compile(r"\b(?:Seç(?:ão|ões)|Clauses?) (\d+(?:(?:, | e | a | and | to )\d+)*)(?![.\d])")
_CITA_VER = re.compile(r"\b(?:ver|see) (\d+(?:\.\d+)*)(?![.\d])")
_CITA_ANEXO = re.compile(r"\b(?:Anexo|Annex) ([A-Z])\b")
_OUTRO_DOCUMENTO = ("API RP 17B, ", "DNV-RP-O501, ")   # «API RP 17B, Tabela 1» é a tabela de lá
_LINK_OUTRO_ARQUIVO = re.compile(r"\[[^\]]*\]\((?!#)[^)\s]+\)")   # «[manual técnico, Seção 20](…)»: a de lá


def _chave_secao(titulo: str) -> str | None:
    """A chave de numeração de uma seção («12», a letra do anexo) ou None (Sumário, Prefácio, Bibliografia)."""
    secao, anexo = _SECAO.match(titulo), _ANEXO.match(titulo)
    return secao.group(1) if secao else anexo.group(1) if anexo else None


def _organizacao(texto: str) -> dict:
    """O que a régua confere, lido do Markdown: as seções e as subseções, as figuras, as tabelas e as fórmulas com a
    seção de cada uma, as linhas das legendas e o texto corrido (sem código, sem fórmulas, sem legendas e sem os links
    para outro arquivo), onde se procuram as remissões."""
    texto = _word().para_pandoc(texto)
    linhas = texto.splitlines()
    figuras: list[tuple[str, str | None]] = []
    tabelas: list[tuple[str, str | None]] = []
    legendas: set[int] = set()
    numeros: set[str] = set()
    chave: str | None = None
    cerca: str | None = None
    corrido: list[str] = []
    for i, linha in enumerate(linhas):
        if _CERCA.match(linha):
            if cerca is None:
                cerca = "mermaid" if linha.strip().startswith("```mermaid") else "outro"
            else:
                if cerca == "mermaid":   # a legenda: o parágrafo logo depois do bloco
                    assert i + 2 < len(linhas) and not linhas[i + 1].strip(), f"linha {i + 1}"
                    legenda = _LEGENDA.match(linhas[i + 2].strip())
                    assert legenda and legenda.group(1) in ("Figura", "Figure"), (
                        f"o bloco Mermaid que fecha na linha {i + 1} sem a legenda «Figura N — …» logo depois")
                    figuras.append((legenda.group(2), chave))
                    legendas.add(i + 2)
                cerca = None
            corrido.append("")
            continue
        if cerca is not None:
            corrido.append("")
            continue
        if linha.startswith("## "):
            chave = _chave_secao(linha[3:])
            if chave is not None:
                numeros.add(chave)
        elif re.match(r"#{3,4} ", linha):
            numeros.add(linha.split()[1])
        imagem = _IMAGEM_SO.match(linha)
        if imagem:
            legenda = _LEGENDA.match(imagem.group(1))
            assert legenda and legenda.group(1) in ("Figura", "Figure"), (
                f"a figura da linha {i + 1} sem a legenda «Figura N — …»: {imagem.group(1)!r}")
            figuras.append((legenda.group(2), chave))
            legendas.add(i)
        elif linha.lstrip().startswith("|") and not linhas[i - 1].lstrip().startswith("|"):
            assert i >= 2 and not linhas[i - 1].strip(), f"a tabela da linha {i + 1} sem a legenda logo antes"
            legenda = _LEGENDA.match(linhas[i - 2].strip())
            assert legenda and legenda.group(1) in ("Tabela", "Table"), (
                f"a tabela da linha {i + 1} sem a legenda «Tabela N — …» logo antes: {linhas[i - 2]!r}")
            tabelas.append((legenda.group(2), chave))
            legendas.add(i - 2)
        corrido.append(linha)
    for i in legendas:
        corrido[i] = ""
    # o código na linha sai antes das fórmulas: «`$$…$$`» no texto fala da notação, não é uma fórmula
    sem_codigo = re.sub(r"(`+)(?!`).*?(?<!`)\1(?!`)", "", "\n".join(corrido), flags=re.S)
    formulas: list[tuple[list[str], str | None]] = []
    titulos = [(m.start(), _chave_secao(m.group(1))) for m in re.finditer(r"^## (.+)$", sem_codigo, re.M)]
    for bloco in re.finditer(r"\$\$.+?\$\$", sem_codigo, re.S):
        dono = [c for pos, c in titulos if pos < bloco.start()]
        formulas.append((_TAG.findall(bloco.group(0)), dono[-1] if dono else None))
    corrido_txt = re.sub(r"\$\$.+?\$\$", "", sem_codigo, flags=re.S)
    corrido_txt = re.sub(r"\$[^$]+\$", "", corrido_txt)
    corrido_txt = _LINK_OUTRO_ARQUIVO.sub("", corrido_txt)
    return {"linhas": linhas, "figuras": figuras, "tabelas": tabelas, "formulas": formulas, "numeros": numeros,
            "corrido": corrido_txt}


def _em_sequencia(rotulos: list[tuple[str, str | None]], nome: str) -> None:
    """No corpo, 1, 2, 3… pelo manual inteiro; num anexo X, X.1, X.2… — e o rótulo de anexo só no anexo dele."""
    corpo = [r for r, c in rotulos if c is None or c.isdigit()]
    assert corpo == [str(k) for k in range(1, len(corpo) + 1)], (nome, corpo)
    for letra in sorted({c for _, c in rotulos if c is not None and c.isalpha()}):
        do_anexo = [r for r, c in rotulos if c == letra]
        assert do_anexo == [f"{letra}.{k}" for k in range(1, len(do_anexo) + 1)], (nome, letra, do_anexo)


_MANUAIS_ISO = [*TECNICOS, *USUARIOS]


@pytest.mark.parametrize("arquivo", _MANUAIS_ISO, ids=lambda p: f"{p.parent.name}-{p.stem}")
def test_estrutura_iso(arquivo: Path):
    lingua = arquivo.parent.name
    org = _organizacao(_ler(arquivo))
    linhas = [ln if not _CERCA.match(ln) else "" for ln in org["linhas"]]
    assert linhas[0].startswith("# ")
    assert _EDICAO.match(next(ln for ln in linhas[1:] if ln.strip())), "a linha depois do título não é a edição"
    titulos = [(i, ln[3:]) for i, ln in enumerate(linhas) if ln.startswith("## ")]
    nomes = [t for _, t in titulos]
    assert nomes[:3] == _FRENTE[lingua], nomes[:3]
    corpo = nomes[3:-1] if nomes[-1] == _BIBLIOGRAFIA[lingua] else nomes[3:]
    secoes, anexos = [], []
    for titulo in corpo:
        secao, anexo = _SECAO.match(titulo), _ANEXO.match(titulo)
        assert secao or anexo, f"título fora do padrão: {titulo!r}"
        if secao:
            assert not anexos, f"uma seção depois de um anexo: {titulo!r}"
            secoes.append((int(secao.group(1)), secao.group(2)))
        else:
            anexos.append(anexo.group(1))
    assert [n for n, _ in secoes] == list(range(1, len(secoes) + 1)), [n for n, _ in secoes]
    primeiras = _TRES_PRIMEIRAS[lingua]
    assert secoes[0][1] == primeiras[0] and secoes[1][1] == primeiras[1] and secoes[2][1].startswith(primeiras[2])
    assert anexos == [chr(ord("A") + k) for k in range(len(anexos))], anexos
    # as subseções: N.1, N.2… sob a seção N (0.n na Introdução, X.n no anexo X), N.n.1… sob a subseção N.n
    chave, sub, proxima, proxima_4 = None, None, 1, 1
    for linha in linhas:
        if linha.startswith("## "):
            titulo = linha[3:]
            chave = "0" if titulo == _FRENTE[lingua][2] else _chave_secao(titulo)
            proxima = 1
        elif linha.startswith("### "):
            assert chave is not None and linha[4:].startswith(f"{chave}.{proxima} "), (linha, chave, proxima)
            sub, proxima, proxima_4 = f"{chave}.{proxima}", proxima + 1, 1
        elif linha.startswith("#### "):
            assert sub is not None and linha[5:].startswith(f"{sub}.{proxima_4} "), (linha, sub, proxima_4)
            proxima_4 += 1
    # o Sumário: um item por seção, na ordem, com o link para a âncora dela
    inicio, fim = titulos[0][0], titulos[1][0]
    itens = re.findall(r"^- \[([^\]]+)\]\(#([^)]+)\)$", "\n".join(linhas[inicio + 1:fim]), re.M)
    assert itens == [(t, _ancora(t)) for t in nomes[1:]], itens


# o inglês escreve a edição por extenso no Prefácio e em algarismos nas referências
_ORDINAIS = ("first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth", "thirteenth",
             "fourteenth", "fifteenth", "sixteenth", "seventeenth", "eighteenth", "nineteenth", "twentieth")


def _edicao(arquivo: Path) -> tuple[int, str]:
    numero, data = re.search(r"^(?:Edição|Edition) (\d+) — (\S+)$", _ler(arquivo), re.M).groups()
    return int(numero), data


def test_as_edicoes_combinam():
    """A edição de um manual está em sete lugares: a dele, a que ele substitui, a do técnico nas referências do manual do usuário, a do
    português no Prefácio do inglês e as duas do índice. Um que fica para trás manda o leitor a um manual que já não existe."""
    edicoes = {(p.parent.name, p.stem): _edicao(p) for p in _MANUAIS_ISO}
    for lingua in ("pt", "en"):
        assert edicoes[lingua, "MANUAL_USUARIO"] == edicoes[lingua, "MANUAL_TECNICO"], edicoes
    (pt, data_pt), (en, data_en) = edicoes["pt", "MANUAL_USUARIO"], edicoes["en", "MANUAL_USUARIO"]
    for arquivo in _MANUAIS_ISO:
        texto = " ".join(_ler(arquivo).split())
        if arquivo.parent.name == "pt":
            assert f"Esta {pt}.ª edição cancela e substitui a {pt - 1}.ª edição (" in texto, arquivo
        else:
            assert f"This {_ORDINAIS[en - 1]} edition cancels and replaces the {_ORDINAIS[en - 2]} edition (" in texto, arquivo
            assert f"English version of the {_ORDINAIS[pt - 1]} edition" in texto, arquivo
    assert f"— Manual técnico, {pt}.ª edição, {data_pt} (" in (PASTA / "pt" / "MANUAL_USUARIO.md").read_text(encoding="utf-8")
    cardinal = {1: "st", 2: "nd", 3: "rd"}.get(en % 10 if en % 100 not in (11, 12, 13) else 0, "th")
    assert f"— Technical manual, {en}{cardinal} edition, {data_en} (" in (PASTA / "en" / "MANUAL_USUARIO.md").read_text(encoding="utf-8")
    assert f"O inglês (edição {en}) é a versão da edição {pt} do português" in " ".join((PASTA / "MANUAL.md").read_text(encoding="utf-8").split())


@pytest.mark.parametrize("arquivo", _MANUAIS_ISO, ids=lambda p: f"{p.parent.name}-{p.stem}")
def test_figuras_tabelas_e_formulas_numeradas_e_citadas(arquivo: Path):
    org = _organizacao(_ler(arquivo))
    _em_sequencia(org["figuras"], "figuras")
    _em_sequencia(org["tabelas"], "tabelas")
    tags: set[str] = set()
    por_secao: dict[str, list[str]] = {}
    for numeros, chave in org["formulas"]:
        assert len(numeros) == 1, f"uma fórmula em bloco sem número, ou com mais de um: {numeros}"
        assert chave is not None and numeros[0].startswith(f"{chave}."), (numeros[0], chave)
        por_secao.setdefault(chave, []).append(numeros[0])
        tags.add(numeros[0])
    for chave, numeros in por_secao.items():
        assert numeros == [f"{chave}.{k}" for k in range(1, len(numeros) + 1)], (chave, numeros)
    texto = org["corrido"]
    rotulos = {"F": {r for r, _ in org["figuras"]}, "T": {r for r, _ in org["tabelas"]}}
    citados: dict[str, set[str]] = {"F": set(), "T": set()}
    for m in _CITA_ROTULO.finditer(texto):
        if texto[:m.start()].endswith(_OUTRO_DOCUMENTO):
            continue
        tipo = "F" if m.group(1).startswith("Fig") else "T"
        for rotulo in re.findall(_ROTULO, m.group(2)):
            assert rotulo in rotulos[tipo], f"«{m.group(0)}» cita o que não existe"
            citados[tipo].add(rotulo)
    assert citados["F"] == rotulos["F"], f"figuras sem citação no texto: {sorted(rotulos['F'] - citados['F'])}"
    assert citados["T"] == rotulos["T"], f"tabelas sem citação no texto: {sorted(rotulos['T'] - citados['T'])}"
    for m in _CITA_FORMULA.finditer(texto):
        for numero in re.findall(r"\(([^()]+)\)", m.group(1)):
            assert numero in tags, f"«{m.group(0)}» cita uma fórmula que não existe"
    secoes = {n for n in org["numeros"] if n.isdigit()}
    for m in _CITA_SECAO.finditer(texto):
        for numero in re.findall(r"\d+", m.group(1)):
            assert numero in secoes, f"«{m.group(0)}» cita uma seção que não existe"
    for m in _CITA_VER.finditer(texto):
        assert m.group(1) in org["numeros"], f"«{m.group(0)}» cita o que não existe"
    for m in _CITA_ANEXO.finditer(texto):
        assert m.group(1) in org["numeros"], f"«{m.group(0)}» cita um anexo que não existe"


@pytest.mark.parametrize("arquivo", _MANUAIS_ISO, ids=lambda p: f"{p.parent.name}-{p.stem}")
def test_nenhuma_lista_se_parte_numa_formula(arquivo: Path):
    """Uma fórmula em bloco na margem acaba a lista em que está: o resto do item vira um parágrafo, e o item seguinte cola nele («conta; - durante a
    simulação», achado no PDF)."""
    partidas = re.findall(r"\$\$\n\n {2,}(\S.{0,60})", _word().para_pandoc(_ler(arquivo)))
    assert not partidas, partidas


# ---- as equações como o GitHub as mostra (D-2026-12-27-4) ---------------------------------------------------------
def _equacoes():
    return importlib.import_module("scripts.manual_equacoes")


@pytest.mark.parametrize("arquivo", [*TECNICOS, *SEGUNDAS], ids=lambda p: f"{p.parent.name}-{p.stem}")
def test_equacoes_na_forma_que_o_github_desenha(arquivo: Path):
    """Cada equação está entre cifrões e crases ou, sozinha na margem, num bloco `math` (`equacoes` recusa um cifrão fora disso e um bloco
    numa lista); a da linha não encosta em letra, «, · nem ); o LaTeX não tem comando que o GitHub recusa ou que o navegador não cumpre, nem um <
    colado, que ele lê como HTML; cada equação sozinha acaba com o número dela; e as da página cabem no limite."""
    equacoes = _equacoes()
    texto = arquivo.read_text(encoding="utf-8")
    sozinhas, na_linha = equacoes.equacoes(texto)
    assert len(sozinhas) > 50 and len(na_linha) > 400, (len(sozinhas), len(na_linha))
    encostadas = re.findall(r"(?<![\s(*])\$`[^`]+`\$", "\n" + re.sub(r"^```.*?^```[ \t]*$", "", texto, flags=re.S | re.M))
    assert not encostadas, encostadas
    comandos = re.compile(r"\\(?:" + "|".join(equacoes.RECUSADAS) + r")(?![A-Za-z])|\S<|<\S")
    recusadas = [tex for tex in sozinhas + na_linha if comandos.search(tex)]
    assert not recusadas, recusadas
    sem_numero = [tex for tex in sozinhas if not re.search(r"\\qquad \((?:[A-Z]|\d+)\.\d+\)$", tex)]
    assert not sem_numero, sem_numero
    assert equacoes.custo_da_pagina(texto) <= equacoes.LIMITE_DA_PAGINA, equacoes.custo_da_pagina(texto)


def test_equacoes_chegam_ao_pandoc_no_latex_de_sempre():
    """O bloco `math` e a equação sozinha numa lista viram `$$…$$` com o número em `\\tag`, sem as mudanças de linha postas para o GitHub; a da
    linha, `$…$`; as letras do Unicode voltam a `\\mathbf`, `\\mathsf` e `\\mathcal`; o código que cita a notação fica como está; e o que o
    GitHub mostraria errado é recusado."""
    equacoes = _equacoes()
    texto = ("a $`x\\,y`$ e o código `` $`…`$ `` e `$z$`\n\n```math\nA\n\\\\ 𝐮_p \\qquad (1.1)\n```\n\n3. $`\\displaystyle C \\qquad (1.2)`$\\\n"
             "   e $`𝖳`$:\\\n   $`\\displaystyle 𝒱 \\qquad (A.3)`$\n\n```text\n$`w`$ $$k$$\n```\n")
    assert equacoes.equacoes(texto) == (["A\n\\\\ 𝐮_p \\qquad (1.1)", "C \\qquad (1.2)", "𝒱 \\qquad (A.3)"], ["x\\,y", "𝖳"])
    assert equacoes.custo_da_pagina("$`\\frac{a}{b}`$ e $`c`$") == 4
    assert equacoes.para_pandoc(texto) == (
        "a $x\\,y$ e o código `` $`…`$ `` e `$z$`\n\n$$A\n\\\\ \\mathbf{u}_p \\tag{1.1}$$\n\n3. $$C \\tag{1.2}$$\n"
        "   e $\\mathsf{T}$:\n   $$\\mathcal{V} \\tag{A.3}$$\n\n```text\n$`w`$ $$k$$\n```\n")
    for errada in ("a $x$", "$$x$$", "1. $$\n   x\n   $$", "- a\n\n  ```math\n  x\n  ```", "2. ```math\n   x\n   ```",
                   "```math\nA \\\\\nB\n```"):
        with pytest.raises(ValueError, match="GitHub"):
            equacoes.equacoes(errada)


@pytest.mark.parametrize("arquivo", TECNICOS, ids=lambda p: p.parent.name)
def test_as_duas_partes_sao_um_manual_so(arquivo: Path):
    """A primeira parte acaba com o link para a segunda, e a segunda começa com o link para a primeira; o manual lido inteiro não guarda nenhum
    dos dois; e as duas línguas partem-se na mesma seção."""
    segunda = _word().segunda_parte(arquivo)
    primeira_txt, segunda_txt = arquivo.read_text(encoding="utf-8"), segunda.read_text(encoding="utf-8")
    assert primeira_txt.rstrip().endswith(f"]({segunda.name})")
    assert f"]({arquivo.name})" in segunda_txt[:segunda_txt.index("\n## ")]
    inteiro = _ler(arquivo)
    assert f"({segunda.name}" not in inteiro and f"({arquivo.name}" not in inteiro
    assert len(re.findall(r"^# ", inteiro, re.M)) == 1
    secoes = [re.findall(r"^## (\d+) ", x, re.M) for x in (primeira_txt, segunda_txt)]
    assert secoes == [[str(n) for n in range(1, 23)], [str(n) for n in range(23, 31)]]


def _esqueleto(arquivo: Path) -> dict:
    """O que não muda com a língua: os números das seções e das subseções, das figuras, das tabelas e das fórmulas, na
    ordem, e o nome do arquivo de cada imagem."""
    texto = _ler(arquivo)
    org = _organizacao(texto)
    secoes = [_chave_secao(ln[3:]) if ln.startswith("## ") else ln.split()[1]
              for ln in org["linhas"] if re.match(r"#{2,4} ", ln)]
    imagens = [Path(alvo) for imagem, alvo in _LINK.findall(texto) if imagem]
    return {"secoes": secoes, "figuras": [r for r, _ in org["figuras"]], "tabelas": [r for r, _ in org["tabelas"]],
            "formulas": [n for n, _ in org["formulas"]], "imagens": [i.name for i in imagens],
            "pastas_das_imagens": {i.parent.name for i in imagens}}


_PARES = [(pt, PASTA / "en" / pt.name) for pt in sorted((PASTA / "pt").glob("MANUAL_*.md")) if pt not in SEGUNDAS]


@pytest.mark.parametrize(("pt", "en"), _PARES, ids=[pt.stem for pt, _ in _PARES])
def test_manual_em_ingles_acompanha_o_portugues(pt: Path, en: Path):
    """O manual em inglês é a tradução do português (D-2026-12-20-3): as mesmas seções e subseções, as mesmas figuras,
    tabelas e fórmulas com os mesmos números e na mesma ordem, as mesmas imagens, cada uma da pasta da sua língua, e,
    no técnico, as mesmas funções e réguas nas três matrizes. Um manual mudado numa língua só cai aqui."""
    assert en.is_file(), f"falta {en.relative_to(RAIZ).as_posix()}"
    esqueleto_pt, esqueleto_en = _esqueleto(pt), _esqueleto(en)
    assert esqueleto_pt.pop("pastas_das_imagens") <= {"pt"}
    assert esqueleto_en.pop("pastas_das_imagens") <= {"en"}
    for chave, valor in esqueleto_pt.items():
        assert esqueleto_en[chave] == valor, chave
    if pt.name == "MANUAL_TECNICO.md":
        texto_pt, texto_en = _ler(pt), _ler(en)
        for nome in MATRIZES:   # a 1.ª coluna das tabelas e dos métodos é texto da língua; a das equações, o número
            inicio = 0 if nome == "equacoes" else 1
            assert ([ln[inicio:] for ln in _matriz(texto_en, nome)]
                    == [ln[inicio:] for ln in _matriz(texto_pt, nome)]), nome


# ---- o Word e o PDF (D-2026-12-19-11) ----------------------------------------------------------------------------
# Gerados por scripts/manual_word.py (na nuvem ou no Linux: pandoc, XeLaTeX); estas réguas não precisam de nenhum dos
# dois: leem o .docx (um zip de XML) e o PDF (os fluxos comprimidos) com a biblioteca padrão.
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
    em_bloco, na_linha = _word().contar_equacoes(_ler(arquivo))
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
def test_word_com_cabecalho_legendas_e_numero_de_cada_formula(arquivo: Path):
    """O estilo ISO no Word (D-2026-12-20-1): o cabeçalho de cada página com o título e a edição do Markdown; cada
    tabela com a legenda dela no estilo de legenda do Word; e cada fórmula em bloco com o número dela, na ordem do
    Markdown, dentro da própria equação (o pandoc perde o \\tag no Word: o gerador escreve o número)."""
    texto = _ler(arquivo)
    linhas = [ln for ln in texto.splitlines() if ln.strip()]
    titulo, edicao = linhas[0][2:], linhas[1]
    partes = _partes_docx(arquivo.with_suffix(".docx"))
    documento = partes["word/document.xml"]
    referencias = re.findall(r'<w:headerReference r:id="([^"]+)" w:type="default" ?/>', documento)
    assert len(referencias) == 1, referencias
    alvo = re.search(rf'<Relationship Id="{referencias[0]}" Target="([^"]+)"',
                     partes["word/_rels/document.xml.rels"])
    assert alvo is not None
    cabecalho = "".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", partes[f"word/{alvo.group(1)}"]))
    assert cabecalho == titulo + edicao, cabecalho
    assert documento.count('<w:pStyle w:val="TableCaption" />') == documento.count("<w:tbl>")
    org = _organizacao(texto)
    numeros = re.findall(r"<m:t>\(((?:[A-Z]|\d+)\.\d+)\)</m:t>", documento)
    assert numeros == [n[0] for n, _ in org["formulas"]], numeros[:5]
    assert "\\tag" not in documento


@pytest.mark.parametrize("arquivo", _MANUAIS_MD, ids=lambda p: f"{p.parent.name}-{p.stem}")
def test_word_traz_cada_figura_e_cada_diagrama(arquivo: Path):
    """Toda imagem do Markdown e cada diagrama Mermaid vão dentro do .docx; cada SVG com a imagem de reserva em PNG;
    e o PNG de cada diagrama é o do texto atual do bloco Mermaid."""
    word = _word()
    texto = _ler(arquivo)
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
