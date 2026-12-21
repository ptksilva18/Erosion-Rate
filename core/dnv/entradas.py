"""A leitura ESTRITA das entradas guardadas de uma análise (o JSON do projeto): exatamente as chaves do tipo, cada
número finito. Uma chave a mais, a menos ou de outro tipo para a leitura com o motivo (ErroEntrada, ou TypeError quando
o que veio nem é um dicionário): perder ou inventar um campo em silêncio é perder dado."""
from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any

from core.dnv.avisos import ErroEntrada


def exatas(bruto: Any, chaves: Sequence[str]) -> dict[str, Any]:
    """`bruto` com exatamente as `chaves`."""
    if not isinstance(bruto, dict):
        raise TypeError(type(bruto).__name__)
    faltam = [c for c in chaves if c not in bruto]
    if faltam:
        raise ErroEntrada("erro.analise.campo_faltando", campo=faltam[0])
    sobram = sorted(str(c) for c in bruto if c not in chaves)
    if sobram:
        raise ErroEntrada("erro.caso_chave_desconhecida", chaves=", ".join(sobram))
    return bruto


def numero(bruto: dict[str, Any], chave: str) -> float:
    """O número finito de `chave` (um booleano não é número)."""
    valor = bruto[chave]
    if isinstance(valor, bool) or not isinstance(valor, (int, float)) or not math.isfinite(valor):
        raise ErroEntrada("erro.nao_finito", nome=chave, valor=valor)
    return float(valor)


def opcao(bruto: dict[str, Any], chave: str, opcoes: Sequence[str]) -> str:
    """Uma das `opcoes` (texto)."""
    valor = bruto[chave]
    if not isinstance(valor, str) or valor not in opcoes:
        raise ErroEntrada("erro.analise.opcao", campo=chave, valor=str(valor))
    return valor


def lista_de_opcoes(bruto: dict[str, Any], chave: str, opcoes: Sequence[str]) -> tuple[str, ...]:
    """Uma lista de `opcoes` sem repetição, devolvida na ordem de `opcoes`."""
    valores = bruto[chave]
    if not isinstance(valores, list):
        raise ErroEntrada("erro.analise.opcao", campo=chave, valor=type(valores).__name__)
    for valor in valores:
        if not isinstance(valor, str) or valor not in opcoes:
            raise ErroEntrada("erro.analise.opcao", campo=chave, valor=str(valor))
    if len(set(valores)) != len(valores):
        raise ErroEntrada("erro.analise.opcao_repetida", campo=chave)
    return tuple(o for o in opcoes if o in valores)
