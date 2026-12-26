"""O traço do SVG exportado com a espessura escrita na escala do próprio desenho (BUGS.md §27).

As linhas do desenho são canetas cosméticas do Qt: a espessura é em px do dispositivo, qualquer que seja a escala da
cena. O `QSvgGenerator` as grava como `vector-effect="non-scaling-stroke"` dentro de um grupo com a escala da cena
(`transform="matrix(s,0,0,s,e,f)"`): o navegador respeita o atributo, mas o Word e o `rsvg-convert` (o PDF dos
manuais) o ignoram e desenham a espessura × s — no perfil do riser s = 0.00063387 e a linha some; nos componentes
s ≈ 2.5 e a linha engrossa.

`fixar_tracos` escreve em cada elemento com o atributo a espessura que o Qt quis, já dividida pela escala do grupo
(`stroke-width` = W/s, o mesmo para o tracejado `stroke-dasharray` e o `stroke-dashoffset`, que o Qt grava em px do
dispositivo), e tira o atributo. O resultado é o MESMO traço em qualquer leitor. A conta é exata só com a escala
igual em x e em y e sem giro (o que o Qt escreve para a cena da aba Model); outra matriz é recusada (ValueError), em
vez de virar um traço aproximado.
"""
from __future__ import annotations

import re

ATRIBUTO = ' vector-effect="non-scaling-stroke"'
SEM_EFEITO = ' vector-effect="none"'       # o que o Qt escreve num caminho de caneta comum (o contorno dos textos): o mesmo que não o escrever
# um grupo sem outro grupo dentro (o Qt abre um grupo por estado da caneta; só o grupo da raiz contém outros)
_GRUPO = re.compile(r"(<g\b[^>]*>)((?:(?!<g\b|</g>).)*)(</g>)", re.S)
_MATRIZ = re.compile(r'transform="matrix\(([^)]*)\)"')
_ELEMENTO = re.compile(r"<(\w+)\b[^>]*" + re.escape(ATRIBUTO) + r"[^>]*>")


def _atributo(tag: str, nome: str) -> str | None:
    achado = re.search(rf'\s{nome}="([^"]*)"', tag)
    return achado.group(1) if achado else None


def _escala(tag: str) -> float:
    """A escala do grupo: |s| de `matrix(±s,0,0,±s,e,f)` (um espelho não muda a espessura); 1 sem transform;
    ValueError para giro ou escala desigual."""
    achado = _MATRIZ.search(tag)
    if not achado:
        return 1.0
    a, b, c, d, _e, _f = (float(v) for v in achado.group(1).split(","))
    if b != 0.0 or c != 0.0 or abs(a) != abs(d) or a == 0.0:
        raise ValueError(f"matriz do grupo não é uma escala uniforme sem giro: {achado.group(0)}")
    return abs(a)


def _numero(valor: float) -> str:
    return repr(valor)


def _fixar_grupo(achado: re.Match) -> str:
    abre, corpo, fecha = achado.groups()
    if ATRIBUTO not in corpo:
        return achado.group(0)
    s = _escala(abre)
    largura = float(_atributo(abre, "stroke-width") or "1")
    # a caneta cosmética de largura 0 é desenhada com 1 px pelo Qt
    novos = {"stroke-width": _numero((largura if largura > 0.0 else 1.0) / s)}
    tracos = _atributo(abre, "stroke-dasharray")
    if tracos is not None and tracos != "none":
        novos["stroke-dasharray"] = ",".join(_numero(float(v) / s) for v in tracos.split(","))
        novos["stroke-dashoffset"] = _numero(float(_atributo(abre, "stroke-dashoffset") or "0") / s)
    extra = "".join(f' {k}="{v}"' for k, v in novos.items())

    def no_elemento(e: re.Match) -> str:
        tag = e.group(0)
        if any(_atributo(tag, k) is not None for k in novos):
            raise ValueError(f"o elemento já tem o atributo do traço: {tag[:80]}")
        return tag.replace(ATRIBUTO, extra, 1)

    return abre + _ELEMENTO.sub(no_elemento, corpo) + fecha


def fixar_tracos(texto: str) -> str:
    """O SVG do Qt com cada traço cosmético escrito na escala do grupo, sem `vector-effect` (BUGS.md §27)."""
    saida = _GRUPO.sub(_fixar_grupo, texto.replace(SEM_EFEITO, ""))
    if ATRIBUTO in saida:
        raise ValueError("sobrou um traço cosmético fora de um grupo simples")
    return saida
