"""O ARRANJO de um desenho: onde o usuário deixou cada texto e cada linha de cota, arrastando com o mouse na aba
Model (o pedido do dono no roteiro da fase 3: «arrastar com mouse, alterar posição dos textos, dimensões de forma bem
dinâmica, mas sempre atrelado ao ponto»).

O arranjo mora na análise (`Analise.desenho`, a chave "desenho" do arquivo), FORA das entradas: mover um texto não
muda conta nenhuma e não desatualiza o cálculo. Vazio = tudo na posição automática, e a chave nem vai ao arquivo.

O formato (JSON), em METROS do papel (a unidade do Desenho, core/geometria/primitivas.py, y para cima):
    {"rotulos": {ident: [dx, dy]}, "cotas": {ident: deslocamento}}
    rotulos — o texto (o número do nó, o texto de uma cota, o nome de um eixo) deslocado (dx, dy) do seu ponto de
              âncora; a tela liga o texto ao ponto por uma linha de chamada
    cotas   — a distância da linha de cota ao tubo, como `Cota.deslocamento` (positiva à esquerda de a→b); as pontas
              da cota continuam nas pontas do tubo
Um identificador (`Rotulo.ident`, `Cota.ident`) que o desenho não tem mais (um nó removido) fica guardado e não é
usado; ele volta a valer se o nó voltar. Só número finito entra: a leitura do arquivo é estrita (core/projeto.py).
"""
from __future__ import annotations

import math
from typing import Any

SECOES = ("rotulos", "cotas")
TAMANHO_IDENT = 64


def _numero(valor: Any, campo: str) -> float:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)) or not math.isfinite(valor):
        raise ValueError(campo)
    return float(valor)


def _ident(chave: Any, campo: str) -> str:
    if not isinstance(chave, str) or not chave or len(chave) > TAMANHO_IDENT:
        raise ValueError(campo)
    return chave


def validar(bruto: Any) -> dict[str, dict]:
    """O arranjo lido do arquivo, normalizado (números em float, deslocamentos de texto em lista de dois). Levanta
    ValueError com o campo errado; uma seção vazia não fica no resultado."""
    if not isinstance(bruto, dict):
        raise ValueError("desenho")
    sobram = sorted(str(k) for k in bruto if k not in SECOES)
    if sobram:
        raise ValueError(f"desenho.{sobram[0]}")
    arranjo: dict[str, dict] = {}
    rotulos = bruto.get("rotulos", {})
    if not isinstance(rotulos, dict):
        raise ValueError("desenho.rotulos")
    lidos: dict[str, list[float]] = {}
    for chave, valor in rotulos.items():
        campo = f"desenho.rotulos.{chave}"
        ident = _ident(chave, campo)
        if not isinstance(valor, list) or len(valor) != 2:
            raise ValueError(campo)
        lidos[ident] = [_numero(valor[0], campo), _numero(valor[1], campo)]
    if lidos:
        arranjo["rotulos"] = lidos
    cotas = bruto.get("cotas", {})
    if not isinstance(cotas, dict):
        raise ValueError("desenho.cotas")
    distancias = {_ident(chave, f"desenho.cotas.{chave}"): _numero(valor, f"desenho.cotas.{chave}")
                  for chave, valor in cotas.items()}
    if distancias:
        arranjo["cotas"] = distancias
    return arranjo


def com_rotulo(arranjo: dict[str, dict], ident: str, deslocamento: tuple[float, float]) -> dict[str, dict]:
    """Um arranjo NOVO com o texto `ident` deslocado (dx, dy) [m] do seu ponto (o original não muda)."""
    novo = validar(arranjo)
    novo.setdefault("rotulos", {})[_ident(ident, "ident")] = [_numero(deslocamento[0], "dx"),
                                                               _numero(deslocamento[1], "dy")]
    return novo


def com_cota(arranjo: dict[str, dict], ident: str, deslocamento: float) -> dict[str, dict]:
    """Um arranjo NOVO com a linha de cota `ident` à distância `deslocamento` [m] do tubo."""
    novo = validar(arranjo)
    novo.setdefault("cotas", {})[_ident(ident, "ident")] = _numero(deslocamento, "deslocamento")
    return novo
