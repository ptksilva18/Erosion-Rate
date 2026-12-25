"""A leitura dos pontos do perfil de um riser a partir de um CSV (a análise «riser», core/geometria/riser.py), e a de uma tabela com outras colunas de números,
que é a do passo da carcaça na análise de CFD (gui/dialogs/cfd_carcaca.py).

As mesmas regras do CSV da rota (core/geometria/rota_csv.py: UTF-8 com a marca BOM ignorada, o separador «;», a
tabulação ou a «,» pela 1.ª linha, o número só com ponto decimal, nada adivinhado, linhas vazias ignoradas), com as
TRÊS colunas x, y, z em METROS, em qualquer ordem, z para cima, uma linha por ponto, do topo para o fundo.

O formato é a leitura do programa enquanto o dono não diz as colunas que o programa de análise global dele exporta
(a pergunta ficou «sem resposta por hora», 2026-12-19): x, y, z em metros. Um arquivo com outras colunas é recusado
com o cabeçalho esperado, nunca convertido por adivinhação.
"""
from __future__ import annotations

from core.dnv.avisos import ErroEntrada
from core.geometria.rota_csv import _separador, ler_numero

COLUNAS = ("x", "y", "z")


def ler_csv(texto: str, colunas: tuple[str, ...] = COLUNAS) -> list[dict]:
    """Os pontos ({"x", "y", "z"}, ou as `colunas`), na ordem do arquivo."""
    if texto.startswith("\ufeff"):
        texto = texto[1:]
    linhas = [(numero, linha) for numero, linha in enumerate(texto.splitlines(), start=1) if linha.strip()]
    if not linhas:
        raise ErroEntrada("erro.csv.vazio")
    numero_cab, cabecalho = linhas[0]
    sep = _separador(cabecalho)
    nomes = [c.strip().lower() for c in cabecalho.split(sep)]
    if sorted(nomes) != sorted(colunas):
        raise ErroEntrada("erro.csv.cabecalho", linha=numero_cab, esperado=", ".join(colunas))
    posicao = {nome: nomes.index(nome) for nome in colunas}
    pontos: list[dict] = []
    for numero, linha in linhas[1:]:
        campos = linha.split(sep)
        if len(campos) != len(colunas):
            raise ErroEntrada("erro.csv.colunas", linha=numero, n=len(campos), esperado=len(colunas))
        ponto: dict = {}
        for eixo in colunas:
            bruto = campos[posicao[eixo]]
            valor = ler_numero(bruto)
            if valor is None:
                raise ErroEntrada("erro.csv.numero", linha=numero, coluna=eixo, texto=bruto.strip())
            ponto[eixo] = valor
        pontos.append(ponto)
    return pontos
