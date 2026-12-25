"""O QUE UMA EQUAÇÃO PODE NOMEAR: as variáveis, com a dimensão de cada uma e os lugares em que ela tem valor, e as funções. Que variáveis há, diz quem traz os
dados (core/cfd/variaveis/catalogo_cfd.py); as funções são sempre estas.

OS LUGARES. Uma equação dá um número por célula do fluido, por face da parede ou por ponto de uma curva, e as variáveis dela têm de existir todas no mesmo
lugar. A velocidade e a pressão existem no fluido, na parede e nas bocas do tubo; a tensão e a erosão, só na parede; um resíduo, só na curva das iterações.
Os instantes de um escoamento no tempo são um lugar à parte: ali a velocidade é a de cada um deles, e não a do permanente.
"""
from __future__ import annotations

import enum
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from fractions import Fraction

import numpy as np

from core.equacoes.unidades import Dimensao


class Lugar(enum.Enum):
    FLUIDO = "fluido"                    # as células
    PAREDE = "parede"                    # as faces da parede
    BOCAS = "bocas"                      # as faces da entrada e da saída
    INSTANTES = "instantes"              # as células do corte, em cada instante gravado
    ITERACOES = "iteracoes"              # uma curva: uma linha por iteração do permanente
    TEMPO = "tempo"                      # uma curva: uma linha por passo do escoamento no tempo


TODOS, NENHUM = frozenset(Lugar), frozenset()
NO_CAMPO = frozenset((Lugar.FLUIDO, Lugar.PAREDE, Lugar.BOCAS))          # os de uma variável do fluido no permanente: pode derivar-se
NOS_PONTOS = NO_CAMPO | {Lugar.INSTANTES}                                # os que têm um valor em cada ponto do espaço
NO_TEMPO = frozenset((Lugar.INSTANTES, Lugar.ITERACOES, Lugar.TEMPO))    # os que têm uma sequência, de que se tira a média


@dataclass(frozen=True)
class Variavel:
    """`muda`: os lugares em que ela muda ao longo da sequência deles; `fixa`: se é um número só, o mesmo em todos os pontos do espaço; `exato`: o valor de uma
    constante sem dimensão, para ela poder ser um expoente; `falta`: por que a análise não a tem, o fim da chave «erro.equacao.ausente_…», ou nada."""

    nome: str
    dimensao: Dimensao
    lugares: frozenset[Lugar]
    grupo: str                           # a lista em que a janela a mostra
    vetor: bool = False
    muda: frozenset[Lugar] = NENHUM
    fixa: bool = False
    exato: Fraction | None = None
    falta: str = ""

    @property
    def descricao(self) -> str:
        """A chave do que ela é."""
        return "des.eq.var." + self.nome


Catalogo = Mapping[str, Variavel]


def montar(variaveis: Iterable[Variavel]) -> dict[str, Variavel]:
    saida: dict[str, Variavel] = {}
    for v in variaveis:
        if v.nome in saida or v.nome in FUNCOES or v.nome in REGIOES:
            raise ValueError(f"variável repetida: {v.nome}")
        saida[v.nome] = v
    return saida


# ---- as funções ----------------------------------------------------------------------------------------------------------------------------------
class Regra(enum.Enum):
    """O que os argumentos têm de ser, e o que sai."""

    SEM_DIMENSAO = "sem_dimensao"        # números sem dimensão, e sai outro
    MESMA = "mesma"                      # todos da mesma dimensão, e sai a dela
    RAZAO = "razao"                      # todos da mesma dimensão, e sai um número sem ela
    RAIZ = "raiz"
    SINAL = "sinal"                      # qualquer dimensão, e sai um número sem ela
    ESCOLHA = "escolha"                  # if(condição, sim, não)
    PRODUTO = "produto"                  # dot: dois vetores, sai um escalar
    VETORIAL = "vetorial"                # cross: dois vetores, sai um vetor
    JUNTAR = "juntar"                    # vector: três escalares da mesma dimensão
    DERIVADA = "derivada"                # grad de um escalar, div e curl de um vetor
    NA_REGIAO = "na_regiao"              # uma média, uma soma ou um extremo numa região
    NA_SEQUENCIA = "na_sequencia"        # idem ao longo dos instantes ou das iterações


@dataclass(frozen=True)
class DefFuncao:
    nome: str
    regra: Regra
    argumentos: tuple[int, int]          # o menor e o maior número deles
    conta: Callable[..., np.ndarray] | None = None


def _todos(conta: Callable) -> Callable[..., np.ndarray]:
    def de_varios(*valores: np.ndarray) -> np.ndarray:
        saida = valores[0]
        for v in valores[1:]:
            saida = conta(saida, v)
        return saida
    return de_varios


MUITOS = 20
FUNCOES: dict[str, DefFuncao] = {f.nome: f for f in (
    *(DefFuncao(nome, Regra.SEM_DIMENSAO, (1, 1), conta) for nome, conta in (
        ("exp", np.exp), ("ln", np.log), ("log10", np.log10), ("sin", np.sin), ("cos", np.cos), ("tan", np.tan), ("asin", np.arcsin), ("acos", np.arccos),
        ("atan", np.arctan), ("sinh", np.sinh), ("cosh", np.cosh), ("tanh", np.tanh))),
    DefFuncao("abs", Regra.MESMA, (1, 1), np.abs), DefFuncao("min", Regra.MESMA, (2, MUITOS), _todos(np.minimum)),
    DefFuncao("max", Regra.MESMA, (2, MUITOS), _todos(np.maximum)), DefFuncao("mod", Regra.MESMA, (2, 2), np.mod),
    DefFuncao("atan2", Regra.RAZAO, (2, 2), np.arctan2), DefFuncao("sqrt", Regra.RAIZ, (1, 1), np.sqrt),
    DefFuncao("sign", Regra.SINAL, (1, 1), np.sign), DefFuncao("step", Regra.SINAL, (1, 1), lambda x: np.where(np.isnan(x), np.nan, x >= 0.0)),
    DefFuncao("if", Regra.ESCOLHA, (3, 3)),
    DefFuncao("dot", Regra.PRODUTO, (2, 2)), DefFuncao("cross", Regra.VETORIAL, (2, 2)), DefFuncao("vector", Regra.JUNTAR, (3, 3)),
    *(DefFuncao(nome, Regra.DERIVADA, (1, 1)) for nome in ("grad", "div", "curl")),
    *(DefFuncao(nome, Regra.NA_REGIAO, (1, 2)) for nome in ("average", "minimum", "maximum", "integral")),
    *(DefFuncao(nome, Regra.NA_SEQUENCIA, (1, 1)) for nome in ("time_average", "time_std", "time_minimum", "time_maximum")))}


# ---- as regiões ----------------------------------------------------------------------------------------------------------------------------------
# o nome com que se pede → onde ela fica. Sem nome, a de uma variável do fluido é o domínio inteiro, e a de uma da parede, a parede inteira
DOMINIO, PAREDE, ALVO, ENTRADA, SAIDA = "domain", "wall", "target", "inlet", "outlet"
REGIOES: dict[str, Lugar] = {DOMINIO: Lugar.FLUIDO, PAREDE: Lugar.PAREDE, ALVO: Lugar.PAREDE, ENTRADA: Lugar.BOCAS, SAIDA: Lugar.BOCAS}
