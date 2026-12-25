"""O TEXTO DE UMA EQUAÇÃO e a árvore dele. Um leitor próprio, que só entende o que está aqui: um projeto recebido de outra pessoa traz equações, e nada do
que elas digam se executa como programa.

    número       1.5, 2e-3 ou 0.9 [kg/m^3]: a unidade entre colchetes (core/equacoes/unidades.py)
    nome         uma variável; `u.x`, `u.y`, `u.z` e `u.mag` são as partes e o módulo de um vetor
    contas       +  −  *  /  ^ (ou **), com a ordem de sempre; −a^2 é −(a^2), e a^b^c é a^(b^c)
    comparações  <  <=  >  >=  ==  !=, e as palavras and, or, not: servem em if(condição, sim, não)
    função       nome(argumento, argumento)
O separador das casas decimais é o ponto; a vírgula separa os argumentos.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field

from core.equacoes import unidades
from core.equacoes.erros import ErroEquacao
from core.equacoes.unidades import Unidade

TAMANHO_MAXIMO = 2000            # caracteres
FUNDO_MAXIMO = 40                # parênteses dentro de parênteses
ALTURA_MAXIMA = 100              # contas umas dentro das outras: 1+1+1 são duas, e quem percorre a árvore chama-se a si mesmo por cada uma
PARTES = {"x": 0, "y": 1, "z": 2, "mag": None}
_PALAVRAS = ("and", "or", "not")
_TROCAS = str.maketrans({"−": "-", "·": "*", "×": "*", "÷": "/", "\u00a0": " "})        # os sinais que vêm de um texto colado, um caractere por outro
_PEDACO = re.compile(r"""(?P<numero>(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)|(?P<nome>[A-Za-z_][A-Za-z_0-9]*)|(?P<unidade>\[[^\[\]]*\])
                         |(?P<sinal>\*\*|<=|>=|==|!=|[-+*/^<>(),.])""", re.X)
Onde = tuple[int, int]


@dataclass(frozen=True)
class No:
    onde: Onde = field(kw_only=True, compare=False)


@dataclass(frozen=True)
class Numero(No):
    valor: float
    unidade: Unidade
    escrito: str = ""            # como estava: um expoente é a fração exata dele


@dataclass(frozen=True)
class Nome(No):
    nome: str


@dataclass(frozen=True)
class Parte(No):
    de: No
    qual: str                    # uma de PARTES


@dataclass(frozen=True)
class Menos(No):
    de: No


@dataclass(frozen=True)
class Nao(No):
    de: No


@dataclass(frozen=True)
class Conta(No):
    sinal: str                   # + - * / ^
    a: No
    b: No


@dataclass(frozen=True)
class Comparacao(No):
    sinal: str                   # < <= > >= == !=
    a: No
    b: No


@dataclass(frozen=True)
class Logica(No):
    sinal: str                   # and, or
    a: No
    b: No


@dataclass(frozen=True)
class Funcao(No):
    nome: str
    argumentos: tuple[No, ...]


def dentro(no: No) -> list[No]:
    return list(no.argumentos) if isinstance(no, Funcao) else [x for x in vars(no).values() if isinstance(x, No)]


@dataclass(frozen=True)
class _Pedaco:
    tipo: str                    # numero, nome, unidade, sinal ou fim
    texto: str
    onde: Onde


def ler(texto: str) -> No:
    """A árvore. ErroEquacao quando o texto não é uma equação."""
    if len(texto) > TAMANHO_MAXIMO:
        raise ErroEquacao("comprida", (TAMANHO_MAXIMO, len(texto)), maximo=TAMANHO_MAXIMO)
    leitor = _Leitor(_pedacos(texto))
    arvore = leitor.ou()
    leitor.exigir_fim()
    por_ver = [(arvore, 1)]
    while por_ver:
        no, altura = por_ver.pop()
        if altura > ALTURA_MAXIMA:
            raise ErroEquacao("funda", no.onde)
        por_ver += [(filho, altura + 1) for filho in dentro(no)]
    return arvore


def _pedacos(texto: str) -> list[_Pedaco]:
    limpo, i, saida = texto.translate(_TROCAS), 0, []
    while i < len(limpo):
        if limpo[i].isspace():
            i += 1
            continue
        achado = _PEDACO.match(limpo, i)
        if achado is None:
            raise ErroEquacao("caractere", (i, i + 1), caractere=texto[i])
        saida.append(_Pedaco(achado.lastgroup, achado.group(), achado.span()))
        i = achado.end()
    if not saida:
        raise ErroEquacao("vazia", (0, len(texto)))
    fim = saida[-1].onde[1]
    return [*saida, _Pedaco("fim", "", (fim, fim))]


class _Leitor:
    def __init__(self, pedacos: list[_Pedaco]) -> None:
        self.pedacos, self.i, self.fundo = pedacos, 0, 0

    @property
    def aqui(self) -> _Pedaco:
        return self.pedacos[self.i]

    def comer(self, *textos: str) -> _Pedaco | None:
        """O pedaço de agora, se é um destes; e passa ao seguinte."""
        p = self.aqui
        if p.tipo in ("sinal", "nome") and p.texto in textos:
            self.i += 1
            return p
        return None

    def exigir_fim(self) -> None:
        p = self.aqui
        if p.tipo != "fim":
            raise ErroEquacao("fecha_a_mais" if p.texto == ")" else "virgula" if p.texto == "," else "sobra", p.onde, pedaco=p.texto)

    # ---- do que se faz por último ao que se faz primeiro -----------------------------------------------------------
    def ou(self) -> No:
        a = self.e()
        while self.comer("or"):
            b = self.e()
            a = Logica("or", a, b, onde=(a.onde[0], b.onde[1]))
        return a

    def e(self) -> No:
        a = self.nao()
        while self.comer("and"):
            b = self.nao()
            a = Logica("and", a, b, onde=(a.onde[0], b.onde[1]))
        return a

    def nao(self) -> No:
        p = self.comer("not")
        if p is None:
            return self.comparacao()
        self._descer(p)
        de = self.nao()
        self.fundo -= 1
        return Nao(de, onde=(p.onde[0], de.onde[1]))

    def comparacao(self) -> No:
        a = self.soma()
        p = self.comer("<", "<=", ">", ">=", "==", "!=")
        if p is None:
            return a
        b = self.soma()
        outra = self.comer("<", "<=", ">", ">=", "==", "!=")
        if outra is not None:                              # a < b < c não é o que parece em linguagem nenhuma: escreve-se com and
            raise ErroEquacao("comparacao_seguida", outra.onde)
        return Comparacao(p.texto, a, b, onde=(a.onde[0], b.onde[1]))

    def soma(self) -> No:
        a = self.produto()
        while (p := self.comer("+", "-")) is not None:
            b = self.produto()
            a = Conta(p.texto, a, b, onde=(a.onde[0], b.onde[1]))
        return a

    def produto(self) -> No:
        a = self.com_sinal()
        while (p := self.comer("*", "/")) is not None:
            b = self.com_sinal()
            a = Conta(p.texto, a, b, onde=(a.onde[0], b.onde[1]))
        return a

    def com_sinal(self) -> No:
        p = self.comer("-", "+")
        if p is None:
            return self.potencia()
        self._descer(p)
        de = self.com_sinal()
        self.fundo -= 1
        return de if p.texto == "+" else Menos(de, onde=(p.onde[0], de.onde[1]))

    def potencia(self) -> No:
        a = self.com_partes()
        p = self.comer("^", "**")
        if p is None:
            return a
        self._descer(p)
        b = self.com_sinal()                               # o expoente leva o sinal dele, e uma potência em cima
        self.fundo -= 1
        return Conta("^", a, b, onde=(a.onde[0], b.onde[1]))

    def com_partes(self) -> No:
        a = self.atomo()
        while (ponto := self.comer(".")) is not None:
            p = self.aqui
            if p.tipo != "nome" or p.texto not in PARTES:
                raise ErroEquacao("parte", p.onde if p.tipo == "nome" else ponto.onde, pedaco=p.texto)
            self.i += 1
            a = Parte(a, p.texto, onde=(a.onde[0], p.onde[1]))
        return a

    def atomo(self) -> No:
        p = self.aqui
        if p.tipo == "numero":
            self.i += 1
            return self._numero(p)
        if p.tipo == "nome" and p.texto not in _PALAVRAS:
            self.i += 1
            return self._funcao(p) if self.aqui.texto == "(" else Nome(p.texto, onde=p.onde)
        if p.texto == "(":
            self._descer(p)
            self.i += 1
            dentro = self.ou()
            self._fechar(p)
            self.fundo -= 1
            return dentro
        if p.tipo == "fim":
            raise ErroEquacao("incompleta", p.onde if p.onde[0] == 0 else self.pedacos[self.i - 1].onde)
        raise ErroEquacao("unidade_solta" if p.tipo == "unidade" else "falta_valor", p.onde, pedaco=p.texto)

    def _numero(self, p: _Pedaco) -> Numero:
        valor, unidade, fim = float(p.texto), Unidade(1.0, unidades.NENHUMA), p.onde[1]
        if not math.isfinite(valor):
            raise ErroEquacao("numero_grande", p.onde, pedaco=p.texto)
        if self.aqui.tipo == "unidade":
            u = self.aqui
            self.i += 1
            try:
                unidade = unidades.ler(u.texto[1:-1])
            except unidades.ErroUnidade as erro:
                raise ErroEquacao("unidade", u.onde, pedaco=str(erro)) from None
            fim = u.onde[1]
        return Numero(valor, unidade, p.texto, onde=(p.onde[0], fim))

    def _funcao(self, p: _Pedaco) -> Funcao:
        abre = self.aqui
        self._descer(abre)
        self.i += 1
        argumentos = []
        if self.aqui.texto != ")":
            argumentos.append(self.ou())
            while self.comer(","):
                argumentos.append(self.ou())
        fecha = self._fechar(abre)
        self.fundo -= 1
        return Funcao(p.texto, tuple(argumentos), onde=(p.onde[0], fecha.onde[1]))

    def _fechar(self, abre: _Pedaco) -> _Pedaco:
        p = self.aqui
        if p.texto != ")":
            if p.tipo == "fim":
                raise ErroEquacao("falta_fechar", abre.onde)
            raise ErroEquacao("virgula" if p.texto == "," else "sobra", p.onde, pedaco=p.texto)
        self.i += 1
        return p

    def _descer(self, p: _Pedaco) -> None:
        self.fundo += 1
        if self.fundo > FUNDO_MAXIMO:
            raise ErroEquacao("funda", p.onde)
