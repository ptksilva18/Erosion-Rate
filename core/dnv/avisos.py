"""Os avisos e os erros de entrada do domínio, como CHAVES traduzíveis (o texto mora em idiomas/).

Por quê: o domínio não sabe em que língua a tela está. Ele devolve a chave e os parâmetros; a interface
traduz. Um aviso nunca interrompe a conta (ex.: um parâmetro fora da faixa da Tabela 4-1 — a norma diz
«should be limited», não «shall not»); um ErroEntrada interrompe (ex.: diâmetro zero, ângulo fora do
domínio da função).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Aviso:
    """Um aviso traduzível: `chave` em idiomas/, `params` para o texto."""

    chave: str
    params: dict[str, Any] = field(default_factory=dict)


class ErroEntrada(ValueError):
    """Uma entrada que impede a conta. `chave` e `params` como no Aviso.

    A chave é só POSICIONAL (o «/»): assim um parâmetro do texto também pode se chamar «chave»
    (ex.: ErroEntrada("erro.material_desconhecido", chave="xyz")) sem colidir com o argumento."""

    def __init__(self, chave: str, /, **params: Any) -> None:
        self.chave = chave
        self.params = params
        super().__init__(f"{chave} {params}")


def exigir_finito(nome: str, valor: float) -> float:
    if not isinstance(valor, (int, float)) or isinstance(valor, bool) or not math.isfinite(valor):
        raise ErroEntrada("erro.nao_finito", nome=nome, valor=valor)
    return float(valor)


def exigir_positivo(nome: str, valor: float) -> float:
    """Estritamente maior que zero."""
    v = exigir_finito(nome, valor)
    if v <= 0.0:
        raise ErroEntrada("erro.nao_positivo", nome=nome, valor=v)
    return v


def exigir_nao_negativo(nome: str, valor: float) -> float:
    v = exigir_finito(nome, valor)
    if v < 0.0:
        raise ErroEntrada("erro.negativo", nome=nome, valor=v)
    return v


def exigir_intervalo(nome: str, valor: float, minimo: float, maximo: float) -> float:
    """Dentro de [minimo, maximo], extremos incluídos."""
    v = exigir_finito(nome, valor)
    if v < minimo or v > maximo:
        raise ErroEntrada("erro.fora_do_dominio", nome=nome, valor=v, minimo=minimo, maximo=maximo)
    return v
