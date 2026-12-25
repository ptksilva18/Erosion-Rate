"""AS UNIDADES de uma equação. Cada valor anda com a DIMENSÃO dele, os expoentes de quilograma, metro, segundo e kelvin, e a conta faz-se no SI. Somar uma
pressão com uma velocidade é um erro de escrita, e a dimensão acha-o antes da conta.

Os expoentes são frações exatas: a raiz de uma pressão tem ½, e uma velocidade elevada a 2.6, 13/5, sem arredondamento nenhum.

Uma unidade escreve-se como «kg/m^3», «Pa s», «mm/ton» ou «kg/(m^2 s)»: nomes com um expoente, multiplicados por um espaço, um ponto ou um asterisco, e
divididos por uma barra, que vale só para o que vem logo a seguir. O ano tem 365 dias, o da perda por ano do programa (core/dnv/constantes.py). Um grau
Celsius não é um múltiplo de nada, e não entra: as temperaturas são em kelvin.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from fractions import Fraction

BASES = ("kg", "m", "s", "K")


@dataclass(frozen=True)
class Dimensao:
    expoentes: tuple[Fraction, Fraction, Fraction, Fraction] = (Fraction(0),) * 4       # na ordem de BASES

    @property
    def nenhuma(self) -> bool:
        return not any(self.expoentes)

    def __mul__(self, outra: Dimensao) -> Dimensao:
        return Dimensao(tuple(a + b for a, b in zip(self.expoentes, outra.expoentes)))

    def __truediv__(self, outra: Dimensao) -> Dimensao:
        return Dimensao(tuple(a - b for a, b in zip(self.expoentes, outra.expoentes)))

    def __pow__(self, n: Fraction) -> Dimensao:
        return Dimensao(tuple(a * n for a in self.expoentes))


def dimensao(kg: int = 0, m: int = 0, s: int = 0, k: int = 0) -> Dimensao:
    return Dimensao((Fraction(kg), Fraction(m), Fraction(s), Fraction(k)))


NENHUMA = dimensao()


@dataclass(frozen=True)
class Unidade:
    fator: float                 # quanto ela vale no SI
    dimensao: Dimensao
    texto: str = ""              # como se escreveu


_PRESSAO, _FORCA, _ENERGIA, _POTENCIA = dimensao(1, -1, -2), dimensao(1, 1, -2), dimensao(1, 2, -2), dimensao(1, 2, -3)
_DIA = 86400.0
CONHECIDAS: dict[str, tuple[float, Dimensao]] = {
    "m": (1.0, dimensao(m=1)), "km": (1.0e3, dimensao(m=1)), "cm": (1.0e-2, dimensao(m=1)), "mm": (1.0e-3, dimensao(m=1)),
    "um": (1.0e-6, dimensao(m=1)), "in": (0.0254, dimensao(m=1)), "ft": (0.3048, dimensao(m=1)),
    "L": (1.0e-3, dimensao(m=3)), "bbl": (42.0 * 231.0 * 0.0254 ** 3, dimensao(m=3)),
    "kg": (1.0, dimensao(1)), "g": (1.0e-3, dimensao(1)), "ton": (1.0e3, dimensao(1)), "lb": (0.45359237, dimensao(1)),
    "s": (1.0, dimensao(s=1)), "ms": (1.0e-3, dimensao(s=1)), "min": (60.0, dimensao(s=1)), "h": (3600.0, dimensao(s=1)), "day": (_DIA, dimensao(s=1)),
    "year": (365.0 * _DIA, dimensao(s=1)), "Hz": (1.0, dimensao(s=-1)), "K": (1.0, dimensao(k=1)),
    "Pa": (1.0, _PRESSAO), "kPa": (1.0e3, _PRESSAO), "MPa": (1.0e6, _PRESSAO), "bar": (1.0e5, _PRESSAO), "mbar": (100.0, _PRESSAO),
    "psi": (0.45359237 * 9.80665 / 0.0254 ** 2, _PRESSAO),
    "N": (1.0, _FORCA), "kN": (1.0e3, _FORCA), "J": (1.0, _ENERGIA), "kJ": (1.0e3, _ENERGIA), "W": (1.0, _POTENCIA), "kW": (1.0e3, _POTENCIA),
    "cP": (1.0e-3, dimensao(1, -1, -1)), "rad": (1.0, NENHUMA), "deg": (math.pi / 180.0, NENHUMA)}
# o nome que uma dimensão leva quando ninguém pede outro; uma que não está aqui escreve-se com as bases
_NOMES = ("Pa", "N", "J", "W", "Pa s", "m/s", "m/s^2", "m^2/s", "m^2/s^2", "m^2/s^3", "m^3/s", "kg/s", "kg/m^3", "kg/(m^2 s)", "Pa/m", "m/kg", "1/kg",
"1/s", "1/m",
          "1/m^2", "K/m", "J/K", "J/(kg K)")
_PEDACO = re.compile(r"\s*(?:([A-Za-z]+)|(\d+(?:\.\d+)?)|(\*\*|[*/^().-]))")


class ErroUnidade(ValueError):
    """`str(erro)`: o pedaço que não se entende."""


def ler(texto: str) -> Unidade:
    """ErroUnidade quando ela não se entende. Vazia, é a de um número sem dimensão."""
    pedacos, i = [], 0
    limpo = texto.strip()
    while i < len(limpo):
        achado = _PEDACO.match(limpo, i)
        if achado is None:
            raise ErroUnidade(limpo[i:].strip())
        pedacos.append(achado.group(1) or achado.group(2) or achado.group(3))
        i = achado.end()
    if not pedacos:
        return Unidade(1.0, NENHUMA, "")
    leitor = _Leitor(pedacos)
    fator, dim = leitor.produto()
    if leitor.olhar() is not None:
        raise ErroUnidade(leitor.olhar())
    return Unidade(fator, dim, limpo)


class _Leitor:
    def __init__(self, pedacos: list[str]) -> None:
        self.pedacos, self.i = pedacos, 0

    def olhar(self) -> str | None:
        return self.pedacos[self.i] if self.i < len(self.pedacos) else None

    def proximo(self) -> str:
        if self.i >= len(self.pedacos):
            raise ErroUnidade(self.pedacos[-1])
        self.i += 1
        return self.pedacos[self.i - 1]

    def produto(self) -> tuple[float, Dimensao]:
        fator, dim = self.um()
        while (p := self.olhar()) is not None and p != ")":
            if p in ("*", ".", "/"):
                self.i += 1
            f, d = self.um()
            fator, dim = (fator / f, dim / d) if p == "/" else (fator * f, dim * d)
        return fator, dim

    def um(self) -> tuple[float, Dimensao]:
        p = self.proximo()
        if p == "(":
            fator, dim = self.produto()
            if self.proximo() != ")":
                raise ErroUnidade("(")
        elif p == "1":
            fator, dim = 1.0, NENHUMA
        elif p in CONHECIDAS:
            fator, dim = CONHECIDAS[p]
        else:
            raise ErroUnidade(p)
        if self.olhar() in ("^", "**"):
            self.i += 1
            n = self.expoente()
            return fator ** float(n), dim ** n
        return fator, dim

    def expoente(self) -> Fraction:
        p = self.proximo()
        sinal = -1 if p == "-" else 1
        p = self.proximo() if p == "-" else p
        if not re.fullmatch(r"\d+(\.\d+)?", p):
            raise ErroUnidade(p)
        return sinal * Fraction(p)


_COM_NOME = {ler(nome).dimensao: nome for nome in reversed(_NOMES)}


def escrever(dim: Dimensao) -> str:
    """O nome dela no SI; vazio sem dimensão nenhuma."""
    if dim in _COM_NOME:
        return _COM_NOME[dim]
    return " ".join(nome if n == 1 else f"{nome}^{_numero(n)}" for nome, n in zip(BASES, dim.expoentes) if n)


def _numero(n: Fraction) -> str:
    return str(n.numerator) if n.denominator == 1 else repr(float(n))
