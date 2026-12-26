"""AS IMPRESSÕES DIGITAIS DO CFD, QUE OUTRO COMPUTADOR RECONHECE.

Uma impressão diz de que entradas são a malha, o escoamento, os choques, a medida ou o recuo gravados em disco. Ela tem duas partes, num texto só:

    o SHA-256 dos números como eles são, até ao último bit                     a parte exata, que sempre houve
    a assinatura: os mesmos números, comparáveis com uma tolerância            a que atravessa de um computador para outro

A mesma entrada não dá os mesmos bits em todos eles: o seno e a potência vêm da biblioteca de cada sistema, e do processador (medido entre o Windows
e o Linux: até 4.4e-16 m nas coordenadas). Só com a parte exata, um projeto simulado num abria no outro como se os resultados fossem de outras
entradas. `mesma` aceita a parte exata igual ou, senão, a assinatura dentro de TOLERANCIA. Um registro gravado antes de haver a assinatura traz só a
parte exata e continua a valer onde valia.

A ASSINATURA. O que não é número de vírgula (as contagens, os nomes, a forma de cada matriz) entra num SHA-256: ou é igual, ou não. Um número entra
por si. Uma matriz entra por PROJECOES somas dela com pesos fixos entre 0 e 1, tirados do lugar de cada elemento em conta de inteiros, a mesma em
qualquer computador. Arredondar e somar num SHA-256 não servia: um número junto da borda do arredondamento cai para um lado num computador e para o
outro noutro. A tolerância é a do tamanho do que se compara: |a − b| ≤ TOLERANCIA·T, com T = |número|, o maior dos números de um ponto ou de uma
direção (o 6e-17 de um cosseno de 90° é zero), ou a soma dos módulos numa matriz.
"""
from __future__ import annotations

import hashlib
import json
from collections.abc import Iterator
from dataclasses import fields, is_dataclass
from enum import Enum
from functools import lru_cache
from typing import Any

import numpy as np

TAMANHO_EXATO = 64             # os algarismos hexadecimais de um SHA-256
TOLERANCIA = 1.0e-9            # muito acima do último bit, e muito abaixo do que uma simulação resolve
PROJECOES = 3


def exata(impressao: str) -> str:
    """A parte exata: a impressão inteira, nas de antes de haver a assinatura."""
    return impressao[:TAMANHO_EXATO]


def selar(da_exata: str, *partes: Any) -> str:
    """A impressão com a parte exata `da_exata` e a assinatura de `partes`; uma impressão entre elas entra pela assinatura dela."""
    marcas, numeros, tamanhos = hashlib.sha256(), [], []
    for marca, valores in _desfazer(partes):
        marcas.update(marca.encode("utf-8") + b"\n")
        for valor, tamanho in valores:
            numeros.append(valor)
            tamanhos.append(tamanho)
    return da_exata + json.dumps({"marcas": marcas.hexdigest(), "numeros": numeros, "tamanhos": tamanhos}, separators=(",", ":"))


def mesma(gravada: str, de_agora: str) -> bool:
    """Se as duas são das mesmas entradas, também quando um computador fez uma e outro a outra."""
    if exata(gravada) == exata(de_agora):
        return True
    a, b = _assinatura(gravada), _assinatura(de_agora)
    if a is None or b is None or a["marcas"] != b["marcas"] or len(a["numeros"]) != len(b["numeros"]):
        return False
    x, y = np.array(a["numeros"], dtype=float), np.array(b["numeros"], dtype=float)
    tamanho = np.maximum(np.array(a["tamanhos"], dtype=float), np.array(b["tamanhos"], dtype=float))
    return bool(np.all(np.abs(x - y) <= TOLERANCIA * tamanho))


def _assinatura(impressao: str) -> dict[str, Any] | None:
    """None sem uma que se leia: o registro vem do disco, e o que lá está pode não ser o que o programa escreveu."""
    try:
        lida = json.loads(impressao[TAMANHO_EXATO:])
        inteira = (isinstance(lida["marcas"], str) and len(lida["numeros"]) == len(lida["tamanhos"])
                   and all(type(x) in (int, float) for x in (*lida["numeros"], *lida["tamanhos"])))
    except (ValueError, KeyError, TypeError):
        return None
    return lida if inteira else None


_Numeros = list[tuple[float, float]]           # (o número, o tamanho do que ele mede)


def _desfazer(parte: Any) -> Iterator[tuple[str, _Numeros]]:
    """O que tem de ser igual e o que se compara com tolerância, na ordem."""
    if isinstance(parte, str) and len(parte) > TAMANHO_EXATO and (dentro := _assinatura(parte)) is not None:
        yield "impressao " + dentro["marcas"], list(zip(dentro["numeros"], dentro["tamanhos"]))
    elif isinstance(parte, Enum):
        yield from _desfazer(parte.value)
    elif isinstance(parte, (float, np.floating)):
        yield "numero", [(float(parte), abs(float(parte)))]
    elif parte is None or isinstance(parte, (str, bool, int, np.integer, np.bool_)):
        yield repr(parte.item() if isinstance(parte, np.generic) else parte), []
    elif isinstance(parte, np.ndarray):
        yield from _da_matriz(parte)
    elif is_dataclass(parte):
        yield type(parte).__name__, []
        for campo in fields(parte):
            yield from _desfazer(getattr(parte, campo.name))
    elif isinstance(parte, dict):
        yield from _desfazer(tuple(parte.items()))
    elif isinstance(parte, (tuple, list)):
        yield f"{len(parte)} partes", []
        if parte and all(isinstance(x, (float, np.floating)) for x in parte):          # um ponto, uma direção
            maior = max(abs(float(x)) for x in parte)
            yield "numeros", [(float(x), maior) for x in parte]
        else:
            for x in parte:
                yield from _desfazer(x)
    else:
        raise TypeError(f"não sei assinar {type(parte).__name__}")


def _da_matriz(matriz: np.ndarray) -> Iterator[tuple[str, _Numeros]]:
    if not np.issubdtype(matriz.dtype, np.floating):
        yield f"{matriz.shape} {hashlib.sha256(np.ascontiguousarray(matriz, dtype='<i8').tobytes()).hexdigest()}", []
        return
    x = np.ascontiguousarray(matriz, dtype=float).reshape(-1)
    pesos = _pesos(len(x))
    yield f"{matriz.shape}", list(zip((pesos @ x).tolist(), (pesos @ np.abs(x)).tolist()))


@lru_cache(maxsize=32)
def _pesos(n: int) -> np.ndarray:
    """(PROJECOES, n), entre 0 e 1: os 53 bits de cima de uma mistura de inteiros de 64 bits (splitmix64) do lugar do elemento."""
    z = np.arange(1, PROJECOES * n + 1, dtype=np.uint64) * np.uint64(0x9E3779B97F4A7C15)
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    z ^= z >> np.uint64(31)
    return ((z >> np.uint64(11)).astype(float) / 2.0 ** 53).reshape(PROJECOES, n)
