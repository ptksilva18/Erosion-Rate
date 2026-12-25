"""UMA EQUAÇÃO DO USUÁRIO QUE É UM NÚMERO SÓ, para a tabela da aba Results: a que não muda de um ponto a outro do espaço, como average(p, inlet).

DE ONDE SAI O NÚMERO, pelo que a equação usa:
    só constantes da análise        delas: não precisa de escoamento nenhum
    algo do escoamento permanente   da iteração gravada; uma medida que muda a cada iteração, como dp, é a da última
    uma função da sequência         da curva: time_average(dp) é a média ao longo das iterações e, noutro número, a do tempo
Com o escoamento no tempo, uma que o permanente tem e que muda com o tempo tem os dois números, que não são o mesmo quando o permanente não assenta: o dele e a
média no tempo dela, de onde as médias contam. Uma equação que só existe numa curva, e muda ao longo dela, não é um número: é um gráfico da aba Charts.
"""
from __future__ import annotations

import math
from collections.abc import Mapping

import numpy as np

from core.equacoes import equacao
from core.equacoes.avaliar import Dados
from core.equacoes.catalogo import FUNCOES, NO_CAMPO, Catalogo, Lugar, Regra
from core.equacoes.equacao import Conferida
from core.equacoes.sintaxe import Funcao, No, Nome, dentro

CURVAS = (Lugar.ITERACOES, Lugar.TEMPO)


def lugares_de(c: Conferida) -> tuple[Lugar, ...]:
    """Aqueles de que sai um número: um do permanente e o tempo, quando ela muda com ele; ou cada curva ao longo da qual ela não muda. Nenhum quando ela tem um
    valor por ponto."""
    if c.tipo.pontos:
        return ()
    for lugar in (Lugar.FLUIDO, Lugar.PAREDE, Lugar.BOCAS):
        if lugar in c.tipo.lugares & NO_CAMPO:
            return (lugar, Lugar.TEMPO) if Lugar.TEMPO in c.tipo.muda else (lugar,)
    return tuple(curva for curva in CURVAS if curva in c.tipo.lugares - c.tipo.muda)


def curvas_de(c: Conferida) -> tuple[Lugar, ...]:
    """Aquelas ao longo das quais ela muda."""
    return tuple(curva for curva in CURVAS if curva in c.tipo.muda)


def e_constante(no: No, constantes: Mapping[str, float]) -> bool:
    """Se ela sai só delas. A integral de uma constante numa região precisa do tamanho dela, que é da malha."""
    if isinstance(no, Nome) and no.nome not in constantes or isinstance(no, Funcao) and FUNCOES[no.nome].regra in (Regra.NA_REGIAO, Regra.DERIVADA):
        return False
    return all(e_constante(x, constantes) for x in dentro(no))


class SoConstantes:
    """Os `Dados` (core/equacoes/avaliar.py) de uma equação que não usa mais nada (`e_constante`)."""

    def __init__(self, constantes: Mapping[str, float]) -> None:
        self.constantes = constantes

    def pontos(self, _lugar: Lugar) -> int:
        return 1

    def pesos(self, lugar: Lugar) -> np.ndarray:
        raise ValueError(lugar.value)

    def regiao(self, nome: str) -> tuple[slice, np.ndarray]:
        raise ValueError(nome)

    def gradiente(self, valores: Mapping[Lugar, np.ndarray], lugar: Lugar) -> np.ndarray:
        raise ValueError(lugar.value)

    def valor(self, nome: str, _lugar: Lugar) -> float:
        return self.constantes[nome]


def valor(c: Conferida, dados: Dados, lugar: Lugar, catalogo: Catalogo) -> float:
    """Na unidade em que se mostra; nan quando ela não tem valor."""
    valores = equacao.valores(c, dados, lugar, catalogo)
    return media(valores, dados.pesos(lugar)) if lugar in curvas_de(c) else float(valores[0])


def media(valores: np.ndarray, pesos: np.ndarray) -> float:
    """A de uma curva, a mesma que time_average dá; nan quando um dos valores que contam não é um número, ou quando nenhum conta ainda."""
    contam = pesos > 0.0
    return float((pesos[contam] * valores[contam]).sum() / pesos[contam].sum()) if contam.any() else math.nan
