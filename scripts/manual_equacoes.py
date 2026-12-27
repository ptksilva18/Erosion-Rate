"""As equações dos manuais: a forma em que o GitHub as desenha certo e a que o pandoc lê (D-2026-12-27-4).

O GitHub entrega cada equação ao navegador em MathML, que o MathJax dele faz do LaTeX. O que isso pede ao Markdown, visto na
página aberta no navegador (2026-12-27) e no código do componente que a desenha:

- **Na linha, entre cifrões e crases** ($`…`$); **sozinha na margem, num bloco de código `math`**. Em `$…$` e `$$…$$` ele
  aplica antes as regras do Markdown ao LaTeX: um espaço fino (`\\,`) vira uma vírgula.
- **Dentro de uma lista um bloco `math` fica como código.** Ali a equação vai na linha, sozinha entre duas mudanças de linha
  (a barra invertida no fim da linha), com `\\displaystyle` na frente.
- **O número** é texto no fim da equação, `\\qquad (12.5)`. O `\\tag` vira um elemento do MathML que o Chrome e o Edge não
  conhecem, e a equação inteira sai empilhada na vertical.
- **A mudança de linha** de uma equação (`\\\\`) fica no começo da linha seguinte do arquivo: no fim da linha o GitHub
  junta-lhe mais uma barra, e a equação ganha um espaço.
- **O negrito dos vetores, a letra de imprensa e a cursiva** são as letras do Unicode (𝐮, 𝖳, 𝒱). Os navegadores só cumprem
  no MathML a letra normal: um `\\mathbf` sairia itálico, igual a um escalar.
- **Uma página tem um limite**: a soma, por equação, das chaves que abrem mais um não passa de `LIMITE_DA_PAGINA`. As
  equações que vêm depois dele não se desenham. Por isso o manual técnico está em dois arquivos.

`para_pandoc` devolve o LaTeX de sempre (`$$…$$`, `$…$`, `\\tag`, `\\mathbf`), que o pandoc 3.1.3 leva ao Word e ao PDF.
"""
from __future__ import annotations

import re
import unicodedata

LIMITE_DA_PAGINA = 2000
# o que o GitHub recusa com um erro à vista (a lista do componente dele), o número pelo LaTeX e os alfabetos que se perdem
RECUSADAS = ("DeclareMathOperator", "DeclarePairedDelimiters", "renewtagform", "newtagform", "colorbox", "fcolorbox", "hphantom",
             "vphantom", "phantom", "operatorname", "Newextarrow", "definecolor", "mathchoice", "unicode", "mmlToken",
             "tag", "mathbf", "mathsf", "mathcal", "mathbb", "mathfrak", "mathscr", "mathtt", "boldsymbol", "bm", "pmb")

_ITEM = r"(?:\d+\.|[-*])[ \t]+"
# vale o que começa primeiro no texto: assim um código que cita a notação fica código
_MATEMATICA = re.compile(
    r"(?P<quebra>\\\n)(?=[ \t]*\$`\\displaystyle )"
    rf"|^(?P<antes>[ \t]*(?:{_ITEM})?)\$`\\displaystyle (?P<sozinha>[^`]+)`\$\\?$"
    r"|^```math[ \t]*\n(?P<bloco>.*?)\n```[ \t]*$"
    r"|(?P<cerca>^```.*?^```[ \t]*$)"
    r"|\$`(?P<linha>[^`]+)`\$"
    r"|(?P<crases>`+)(?!`).*?(?<!`)(?P=crases)(?!`)", re.S | re.M)
_BLOCO_NUMA_LISTA = re.compile(rf"^(?:[ \t]+(?:{_ITEM})?|{_ITEM})```math.*$", re.M)
_NUMERO = re.compile(r"\s*\\qquad \(((?:[A-Z]|\d+)\.\d+)\)\s*$")
_ALFABETOS = {"BOLD": "mathbf", "SANS-SERIF": "mathsf", "SCRIPT": "mathcal"}
_LETRA = re.compile("[\U0001D400-\U0001D433\U0001D49C-\U0001D4B5\U0001D5A0-\U0001D5D3]")


def equacoes(texto: str) -> tuple[list[str], list[str]]:
    """(sozinhas, na linha) — o LaTeX de cada equação, na ordem, como o GitHub o recebe, sem o `\\displaystyle`. Um cifrão
    que sobra fora do código (`\\$` é um cifrão do texto), um bloco `math` numa lista e uma linha dele que acaba em barra
    invertida são erros."""
    em_lista = _BLOCO_NUMA_LISTA.search(texto)
    if em_lista:
        raise ValueError(f"um bloco math dentro de uma lista, que o GitHub mostra como código: {em_lista.group(0)!r}")
    sozinhas: list[str] = []
    na_linha: list[str] = []

    def separar(m: re.Match[str]) -> str:
        if m["linha"] is not None:
            na_linha.append(m["linha"])
        elif m["bloco"] is not None or m["sozinha"] is not None:
            sozinhas.append(m["bloco"] if m["bloco"] is not None else m["sozinha"])
        return ""

    resto = _MATEMATICA.sub(separar, texto).replace("\\$", "")
    com_barra = next((tex for tex in sozinhas if "\\\n" in tex), None)
    if com_barra is not None:
        raise ValueError(f"uma linha que acaba em barra invertida num bloco math, a que o GitHub junta outra: {com_barra!r}")
    i = resto.find("$")
    if i >= 0:
        raise ValueError(f"um cifrão fora de $`…`$ e do código, em «{resto[max(0, i - 40):i + 40]}»: o GitHub altera o "
                         "LaTeX de uma equação em $…$ ou $$…$$")
    return sozinhas, na_linha


def contar_equacoes(texto: str) -> tuple[int, int]:
    """(sozinhas, na linha) — quantas equações o Markdown tem."""
    sozinhas, na_linha = equacoes(texto)
    return len(sozinhas), len(na_linha)


def custo_da_pagina(texto: str) -> int:
    """O que as equações de um arquivo gastam do limite do GitHub (`LIMITE_DA_PAGINA`)."""
    sozinhas, na_linha = equacoes(texto)
    return sum(tex.count("{") + 1 for tex in sozinhas + na_linha)


def _latex(tex: str) -> str:
    """O LaTeX com as letras do Unicode de volta nos comandos delas."""
    def comando(m: re.Match[str]) -> str:
        nome = unicodedata.name(m.group(0)).removeprefix("MATHEMATICAL ")
        alfabeto = next(cmd for prefixo, cmd in _ALFABETOS.items() if nome.startswith(prefixo + " "))
        return f"\\{alfabeto}{{{unicodedata.normalize('NFKC', m.group(0))}}}"

    return _LETRA.sub(comando, tex)


def para_pandoc(texto: str) -> str:
    """O Markdown com cada equação na forma que o pandoc 3.1.3 lê, com o número em `\\tag`. O código fica como está."""
    def trocar(m: re.Match[str]) -> str:
        if m["quebra"] is not None:
            return "\n"
        if m["linha"] is not None:
            return f"${_latex(m['linha'])}$"
        if m["bloco"] is not None or m["sozinha"] is not None:
            tex = m["bloco"] if m["bloco"] is not None else m["sozinha"]
            return f"{m['antes'] or ''}$${_NUMERO.sub(lambda n: f' \\tag{{{n.group(1)}}}', _latex(tex))}$$"
        return m.group(0)

    return _MATEMATICA.sub(trocar, texto)
