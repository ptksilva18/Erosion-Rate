"""Os PARÂMETROS DOS GRÁFICOS de uma análise (a aba Charts): o que o usuário escolheu nos controles da sensibilidade
e da vida, guardado na análise (`Analise.graficos`, a chave "graficos" do arquivo) para voltar ao abrir o projeto
(o débito GRAF-PARAMETROS-PROJETO; a leitura de 2026-12-19 em docs/DECISOES.md, D-2026-12-19-7).

Como o arranjo do desenho (core/geometria/arranjo.py), mora FORA das entradas: trocar a faixa de um gráfico não muda
conta nenhuma e não desatualiza o cálculo. Vazio = os valores iniciais da tela, e a chave nem vai ao arquivo (o
arquivo de antes sai igual, byte a byte).

O formato (JSON), cada chave opcional:
    campo           a entrada variada da sensibilidade (um campo do caso, core/dnv/caso.py)
    saida           a saída da sensibilidade (E_L,m, E_L,y ou E: "e_lm_mm_ton", "e_ly_mm_ano", "e_mm")
    inicio, fim     a faixa da entrada variada, na unidade da tela do campo
    n               os pontos da sensibilidade (inteiro)
    espessura_mm    a espessura admissível da vida [mm], > 0
    horizonte_anos  o horizonte do gráfico da vida [ano], > 0
A leitura do arquivo é ESTRITA na forma (chave desconhecida, tipo errado, número que não é finito: ValueError com o
campo); se o valor VALE para o caso (o campo existe para aquele componente, a faixa cabe na caixa) a tela confere
ao aplicar (gui/graficos/painel.py), e o que não vale fica no valor inicial.
"""
from __future__ import annotations

import math
from typing import Any

TEXTOS = ("campo", "saida")
NUMEROS = ("inicio", "fim")
POSITIVOS = ("espessura_mm", "horizonte_anos")
INTEIROS = ("n",)
CHAVES = TEXTOS + NUMEROS + INTEIROS + POSITIVOS
TAMANHO_TEXTO = 64


def validar(bruto: Any) -> dict[str, Any]:
    """Os parâmetros lidos do arquivo, normalizados (os números em float, n em int). ValueError com o campo errado."""
    if not isinstance(bruto, dict):
        raise ValueError("graficos")
    sobram = sorted(str(k) for k in bruto if k not in CHAVES)
    if sobram:
        raise ValueError(f"graficos.{sobram[0]}")
    lidos: dict[str, Any] = {}
    for chave in CHAVES:
        if chave not in bruto:
            continue
        valor = bruto[chave]
        campo = f"graficos.{chave}"
        if chave in TEXTOS:
            if not isinstance(valor, str) or not valor or len(valor) > TAMANHO_TEXTO:
                raise ValueError(campo)
            lidos[chave] = valor
        elif chave in INTEIROS:
            if isinstance(valor, bool) or not isinstance(valor, int):
                raise ValueError(campo)
            lidos[chave] = valor
        else:
            if isinstance(valor, bool) or not isinstance(valor, (int, float)) or not math.isfinite(valor):
                raise ValueError(campo)
            if chave in POSITIVOS and valor <= 0.0:
                raise ValueError(campo)
            lidos[chave] = float(valor)
    return lidos
