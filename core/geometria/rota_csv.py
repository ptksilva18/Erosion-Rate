"""A leitura dos nós de uma rota a partir de texto: o CSV importado e cada número digitado na tabela da janela.

O número (`ler_numero`): o ponto é o separador decimal, com expoente opcional (1.5, -2, .5, 3e-2, 1.2E+3). Nada de
vírgula decimal, de separador de milhar, de «_» (que o float do Python aceitaria) nem de «nan»/«inf»: um texto que
não é exatamente um número decimal é recusado, nunca adivinhado — «1,000» seria mil em inglês e um em português.

O CSV (`ler_csv`), UTF-8 (a marca BOM do início, que planilhas gravam, é ignorada):
  - o separador de colunas é o «;» se a 1.ª linha tem «;», senão a tabulação se ela tem tabulação, senão a «,»;
  - a 1.ª linha é o cabeçalho com as CINCO colunas x, y, z, component, r, em qualquer ordem (maiúsculas e espaços
    em volta não importam; «componente», a palavra em português e em espanhol, também vale por «component»);
  - cada linha seguinte é um nó: x, y, z em metros; o componente pela chave (vazio, curva, te_cego, solda_face,
    solda_jusante, sonda, reducao); r, o raio da curva em diâmetros, vazio fora da curva;
  - linhas vazias são ignoradas; qualquer outra coisa errada para a leitura com o número da linha.
A posição de cada componente na rota (curva só onde a direção muda, …) é conferida depois, por
core.geometria.rota.validar, igual para a tabela e para o arquivo.
"""
from __future__ import annotations

import math
import re

from core.dnv.avisos import ErroEntrada
from core.geometria.rota import COMPONENTES_NO

NUMERO = re.compile(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?")
COLUNAS = ("x", "y", "z", "component", "r")
SINONIMOS = {"componente": "component"}


def ler_numero(texto: str) -> float | None:
    """O número do texto (sem espaços em volta), ou None se o texto não é exatamente um número decimal finito."""
    limpo = texto.strip()
    if not NUMERO.fullmatch(limpo):
        return None
    valor = float(limpo)
    return valor if math.isfinite(valor) else None


def _separador(primeira: str) -> str:
    if ";" in primeira:
        return ";"
    if "\t" in primeira:
        return "\t"
    return ","


def ler_csv(texto: str) -> list[dict]:
    """Os nós (as chaves de core.geometria.rota.CHAVES_NO), na ordem do arquivo."""
    if texto.startswith("\ufeff"):
        texto = texto[1:]
    linhas = [(numero, linha) for numero, linha in enumerate(texto.splitlines(), start=1) if linha.strip()]
    if not linhas:
        raise ErroEntrada("erro.csv.vazio")
    numero_cab, cabecalho = linhas[0]
    sep = _separador(cabecalho)
    nomes = [SINONIMOS.get(c.strip().lower(), c.strip().lower()) for c in cabecalho.split(sep)]
    if sorted(nomes) != sorted(COLUNAS):
        raise ErroEntrada("erro.csv.cabecalho", linha=numero_cab, esperado=", ".join(COLUNAS))
    posicao = {nome: nomes.index(nome) for nome in COLUNAS}
    nos: list[dict] = []
    for numero, linha in linhas[1:]:
        campos = linha.split(sep)
        if len(campos) != len(COLUNAS):
            raise ErroEntrada("erro.csv.colunas", linha=numero, n=len(campos), esperado=len(COLUNAS))
        no: dict = {}
        for eixo in ("x", "y", "z"):
            bruto = campos[posicao[eixo]]
            valor = ler_numero(bruto)
            if valor is None:
                raise ErroEntrada("erro.csv.numero", linha=numero, coluna=eixo, texto=bruto.strip())
            no[eixo] = valor
        componente = campos[posicao["component"]].strip()
        if componente not in COMPONENTES_NO:
            raise ErroEntrada("erro.csv.componente", linha=numero, texto=componente)
        no["componente"] = componente
        bruto_r = campos[posicao["r"]].strip()
        if bruto_r:
            r = ler_numero(bruto_r)
            if r is None:
                raise ErroEntrada("erro.csv.numero", linha=numero, coluna="r", texto=bruto_r)
            no["r"] = r
        else:
            no["r"] = None
        nos.append(no)
    return nos
