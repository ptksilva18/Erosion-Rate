"""O que o usuário escolheu para OS CAMPOS DO CFD de uma análise na aba Model, guardado nela (`Analise.campos`, a chave "campos" do arquivo) para voltar ao
abrir o projeto. Como o arranjo do desenho e os parâmetros dos gráficos (core/parametros_graficos.py), mora FORA das entradas: não muda conta nenhuma e não
desatualiza o cálculo. Vazio, a chave nem vai ao arquivo, e um arquivo de antes sai igual, byte a byte.

O formato (JSON), cada chave opcional:
    faixas      o desenho (a chave dele na caixa de escolha) → a faixa de cores que se pediu para ele: "minimo" e "maximo", na unidade do campo, e
                "logaritmica". O que falta é o do campo desenhado (core/geometria/faixa.py)
    equacoes    as que o usuário escreveu para ela, em ordem (core/equacoes/equacao.py). O desenho de uma tem a chave de `do_desenho`

A leitura é ESTRITA na forma: chave desconhecida, tipo errado, número que não é finito, um máximo que não passa do mínimo ou uma escala logarítmica com um
extremo que não é positivo dão ValueError com o campo.
"""
from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from typing import Any

from core.equacoes import equacao
from core.equacoes.equacao import Equacao
from core.geometria.faixa import FaixaPedida

FAIXAS, EQUACOES = "faixas", "equacoes"
DA_EQUACAO = "equacao_"                                # o começo da chave de cada desenho de uma
TAMANHO_TEXTO = 64


def validar(bruto: Any) -> dict[str, Any]:
    """Os lidos do arquivo, normalizados; o que está como no começo não fica."""
    if not isinstance(bruto, dict):
        raise ValueError("campos")
    sobram = sorted(str(k) for k in bruto if k not in (FAIXAS, EQUACOES))
    if sobram:
        raise ValueError(f"campos.{sobram[0]}")
    try:
        equacoes = equacao.para_lista(equacao.de_lista(bruto.get(EQUACOES, [])))
    except ValueError as erro:
        raise ValueError(f"campos.{erro}") from None
    lidos = {FAIXAS: _faixas(bruto.get(FAIXAS, {})), EQUACOES: equacoes}
    return {chave: valor for chave, valor in lidos.items() if valor}


def _faixas(bruto: Any) -> dict[str, dict[str, Any]]:
    if not isinstance(bruto, dict):
        raise ValueError(f"campos.{FAIXAS}")
    lidas = {}
    for desenho, faixa in bruto.items():
        campo = f"campos.{FAIXAS}.{desenho}"
        if not isinstance(desenho, str) or not desenho or len(desenho) > TAMANHO_TEXTO:
            raise ValueError(campo)
        pedida = _faixa(faixa, campo)
        if not pedida.do_comeco:
            lidas[desenho] = para_dict(pedida)
    return lidas


def _faixa(bruto: Any, campo: str) -> FaixaPedida:
    if not isinstance(bruto, dict) or not set(bruto) <= {"minimo", "maximo", "logaritmica"}:
        raise ValueError(campo)
    extremos = {}
    for chave in ("minimo", "maximo"):
        valor = bruto.get(chave)
        if valor is not None and (isinstance(valor, bool) or not isinstance(valor, (int, float)) or not math.isfinite(valor)):
            raise ValueError(f"{campo}.{chave}")
        extremos[chave] = None if valor is None else float(valor)
    logaritmica = bruto.get("logaritmica", False)
    if not isinstance(logaritmica, bool):
        raise ValueError(f"{campo}.logaritmica")
    pedida = FaixaPedida(**extremos, logaritmica=logaritmica)
    recusa = recusar(pedida)
    if recusa is not None:
        raise ValueError(f"{campo}.{recusa}")
    return pedida


def recusar(pedida: FaixaPedida) -> str | None:
    """O extremo que não vale, ou None."""
    if pedida.logaritmica:
        for chave, valor in (("minimo", pedida.minimo), ("maximo", pedida.maximo)):
            if valor is not None and valor <= 0.0:
                return chave
    return "maximo" if pedida.minimo is not None and pedida.maximo is not None and pedida.maximo <= pedida.minimo else None


def para_dict(pedida: FaixaPedida) -> dict[str, Any]:
    """Só o que se pediu."""
    todos = {"minimo": pedida.minimo, "maximo": pedida.maximo, "logaritmica": pedida.logaritmica or None}
    return {chave: valor for chave, valor in todos.items() if valor is not None}


def faixa_de(campos: dict[str, Any], desenho: str) -> FaixaPedida:
    """`campos`: já lidos por `validar`."""
    return FaixaPedida(**campos.get(FAIXAS, {}).get(desenho, {}))


def com_faixa(campos: dict[str, Any], desenho: str, pedida: FaixaPedida) -> dict[str, Any]:
    """Outros, com ela no lugar da que o desenho tinha."""
    faixas = {**campos.get(FAIXAS, {}), desenho: para_dict(pedida)}
    return validar({**campos, FAIXAS: faixas})


# ---- as equações -------------------------------------------------------------------------------------------------------------------------------
def do_desenho(onde: str, nome: str) -> str:
    """A chave do desenho `onde` (core/cfd/desenho_equacao.DESENHOS) da equação `nome`, na caixa de escolha e nas faixas."""
    return f"{DA_EQUACAO}{onde}:{nome}"


def equacoes_de(campos: dict[str, Any]) -> tuple[Equacao, ...]:
    """`campos`: já lidos por `validar`."""
    return equacao.de_lista(campos.get(EQUACOES, []))


def com_equacoes(campos: dict[str, Any], novas: Iterable[Equacao], chamavam_se: Mapping[str, str]) -> dict[str, Any]:
    """Outros, com as `novas` no lugar das que havia. `chamavam_se`: o nome de agora de cada uma das que ficaram → o de antes; a faixa de cores pedida para um
    desenho vai com a equação que muda de nome, e a de uma que se apagou não fica."""
    novas = tuple(novas)
    agora = {chamavam_se.get(e.nome): e.nome for e in novas}
    agora.pop(None, None)
    faixas = {}
    for chave, faixa in campos.get(FAIXAS, {}).items():
        onde, dois_pontos, nome = chave.partition(":")
        if not (onde.startswith(DA_EQUACAO) and dois_pontos):
            faixas[chave] = faixa
        elif nome in agora:
            faixas[f"{onde}:{agora[nome]}"] = faixa
    return validar({**campos, FAIXAS: faixas, EQUACOES: equacao.para_lista(novas)})
