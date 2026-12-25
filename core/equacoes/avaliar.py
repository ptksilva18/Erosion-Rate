"""O VALOR DE UMA EQUAÇÃO já conferida (core/equacoes/tipos.py), num lugar: um número por ponto dele, no SI. Quem traz os dados é um `Dados`, e aqui não se
sabe o que é um tubo nem uma malha.

O QUE NÃO TEM VALOR, como a raiz de um número negativo, uma divisão por zero ou um logaritmo de zero, sai como nan e segue como nan: também numa comparação e
num if, que sem isso escolheriam o «não» em silêncio. Uma média de uma região com um deles não tem valor.

UMA REGIÃO: a média é a do volume de cada célula, ou da área de cada face,
    average = Σ w·f/Σ w,    integral = Σ w·f

UMA SEQUÊNCIA, com o peso de cada linha dela, a duração no tempo e 1 nas iterações:
    time_average = m = Σ w·f/Σ w,    time_std = √(Σ w·(f − m)²/Σ w)
As dos instantes passam de memória quando se têm todos ao mesmo tempo: ali os `Dados` são os de um só, e as funções da sequência já vêm feitas (`Seguidos`),
somadas um instante de cada vez pela conta de Welford (1962).
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Protocol

import numpy as np

from core.equacoes.catalogo import FUNCOES, NO_CAMPO, REGIOES, Catalogo, Lugar, Regra
from core.equacoes.sintaxe import PARTES, Comparacao, Conta, Funcao, Logica, Menos, Nao, No, Nome, Numero, Parte, dentro
from core.equacoes.tipos import regiao_de

MEDIA, DESVIO, MENOR, MAIOR = "time_average", "time_std", "time_minimum", "time_maximum"
_UMA_VEZ = (Regra.DERIVADA, Regra.NA_REGIAO, Regra.NA_SEQUENCIA)        # as que demoram; e uma derivada pede a de dentro dela em três lugares
_COMPARACOES = {"<": np.less, "<=": np.less_equal, ">": np.greater, ">=": np.greater_equal, "==": np.equal, "!=": np.not_equal}


class Dados(Protocol):
    def valor(self, nome: str, lugar: Lugar) -> np.ndarray | float:
        """O da variável no SI: (pontos,) ou, um vetor, (pontos, 3); um número solto vale em todos."""

    def gradiente(self, valores: Mapping[Lugar, np.ndarray], lugar: Lugar) -> np.ndarray:
        """`valores`: os de um campo em cada lugar de NO_CAMPO, (pontos, m); sai (pontos, 3, m), com a direção da derivada na segunda dimensão."""

    def regiao(self, nome: str) -> tuple[np.ndarray | slice, np.ndarray]:
        """(quais dos pontos do lugar de `nome` (core/equacoes/catalogo.REGIOES), o volume ou a área de cada um)."""

    def pontos(self, lugar: Lugar) -> int: ...

    def pesos(self, lugar: Lugar) -> np.ndarray:
        """O de cada linha de uma curva."""


@dataclass(frozen=True)
class Valor:
    v: np.ndarray                # (…,) ou, um vetor, (…, 3)
    vetor: bool = False


def avaliar(no: No, dados: Dados, lugar: Lugar, catalogo: Catalogo, feitas: Mapping[No, np.ndarray] | None = None) -> np.ndarray:
    """`no`: conferido; `feitas`: o valor das funções da sequência que já se somaram. Sai um número por ponto, com nan onde não há valor."""
    with np.errstate(all="ignore"):
        v = _Avaliador(dados, lugar, catalogo, feitas or {}).de(no).v
    return np.where(np.isfinite(v), v, np.nan)


class _Avaliador:
    def __init__(self, dados: Dados, lugar: Lugar, catalogo: Catalogo, feitas: Mapping[No, np.ndarray]) -> None:
        self.dados, self.lugar, self.catalogo, self.feitas = dados, lugar, catalogo, feitas
        self.guardados: dict[tuple[No, Lugar], Valor] = {}

    def em(self, lugar: Lugar) -> _Avaliador:
        outro = _Avaliador(self.dados, lugar, self.catalogo, self.feitas)
        outro.guardados = self.guardados
        return outro

    def de(self, no: No) -> Valor:
        match no:
            case Numero():
                return Valor(np.float64(no.valor * no.unidade.fator))
            case Nome():
                return Valor(np.asarray(self.dados.valor(no.nome, self.lugar), dtype=float), self.catalogo[no.nome].vetor)
            case Parte():
                v = self.de(no.de).v
                i = PARTES[no.qual]
                return Valor(np.linalg.norm(v, axis=-1) if i is None else v[..., i])
            case Menos():
                dentro = self.de(no.de)
                return Valor(-dentro.v, dentro.vetor)
            case Nao():
                return Valor(1.0 - self.de(no.de).v)
            case Logica():
                a, b = self.de(no.a).v, self.de(no.b).v
                return Valor(a * b if no.sinal == "and" else a + b - a * b)
            case Comparacao():
                a, b = self.de(no.a).v, self.de(no.b).v
                return Valor(np.where(np.isnan(a) | np.isnan(b), np.nan, _COMPARACOES[no.sinal](a, b)))
            case Conta():
                return self._conta(no)
            case Funcao():
                regra = FUNCOES[no.nome].regra
                fazer = getattr(self, "_" + regra.value, self._simples)
                if regra not in _UMA_VEZ:
                    return fazer(no)
                if (no, self.lugar) not in self.guardados:
                    self.guardados[no, self.lugar] = fazer(no)
                return self.guardados[no, self.lugar]
        raise TypeError(type(no).__name__)

    def _conta(self, no: Conta) -> Valor:
        a, b = self.de(no.a), self.de(no.b)
        vetor = a.vetor or b.vetor
        x, y = (v.v[..., None] if vetor and not v.vetor else v.v for v in (a, b))
        match no.sinal:
            case "+":
                return Valor(x + y, vetor)
            case "-":
                return Valor(x - y, vetor)
            case "*":
                return Valor(x * y, vetor)
            case "/":
                return Valor(np.divide(x, y), vetor)
        return Valor(np.power(x, y))

    # ---- as funções ------------------------------------------------------------------------------------------------------------
    def _simples(self, no: Funcao) -> Valor:
        """As que são uma conta em cada ponto."""
        return Valor(FUNCOES[no.nome].conta(*(self.de(x).v for x in no.argumentos)))

    def _escolha(self, no: Funcao) -> Valor:
        condicao, sim, nao = (self.de(x) for x in no.argumentos)
        c = condicao.v[..., None] if sim.vetor else condicao.v
        return Valor(np.where(np.isnan(c), np.nan, np.where(c != 0.0, sim.v, nao.v)), sim.vetor)

    def _produto(self, no: Funcao) -> Valor:
        a, b = (self.de(x).v for x in no.argumentos)
        return Valor((a * b).sum(axis=-1))

    def _vetorial(self, no: Funcao) -> Valor:
        a, b = (self.de(x).v for x in no.argumentos)
        return Valor(np.cross(a, b), True)

    def _juntar(self, no: Funcao) -> Valor:
        return Valor(np.stack(np.broadcast_arrays(*(self.de(x).v for x in no.argumentos)), axis=-1), True)

    def _derivada(self, no: Funcao) -> Valor:
        em_toda_parte = {}
        for lugar in NO_CAMPO:
            campo = self.em(lugar).de(no.argumentos[0])
            forma = (self.dados.pontos(lugar), 3 if campo.vetor else 1)
            em_toda_parte[lugar] = np.broadcast_to(campo.v if campo.vetor else campo.v[..., None], forma)
        g = self.dados.gradiente(em_toda_parte, self.lugar)
        if no.nome == "grad":
            return Valor(g[:, :, 0], True)
        if no.nome == "div":
            return Valor(np.trace(g, axis1=1, axis2=2))
        return Valor(np.stack([g[:, i, j] - g[:, j, i] for i, j in ((1, 2), (2, 0), (0, 1))], axis=1), True)

    def _na_regiao(self, no: Funcao) -> Valor:
        regiao = regiao_de(no, self.catalogo)
        lugar, (quais, pesos) = REGIOES[regiao], self.dados.regiao(regiao)
        v = np.broadcast_to(self.em(lugar).de(no.argumentos[0]).v, (self.dados.pontos(lugar),))[quais]
        match no.nome:
            case "average":
                return Valor((pesos * v).sum() / pesos.sum())
            case "integral":
                return Valor((pesos * v).sum())
            case "minimum":
                return Valor(v.min() if len(v) else np.float64(np.nan))
        return Valor(v.max() if len(v) else np.float64(np.nan))

    def _na_sequencia(self, no: Funcao) -> Valor:
        if no in self.feitas:
            return Valor(self.feitas[no])
        w = self.dados.pesos(self.lugar)
        v = np.broadcast_to(self.de(no.argumentos[0]).v, w.shape)
        contam = w > 0.0
        w, v = w[contam], v[contam]
        if len(v) == 0:
            return Valor(np.float64(np.nan))
        if no.nome == MENOR:
            return Valor(v.min())
        if no.nome == MAIOR:
            return Valor(v.max())
        media = (w * v).sum() / w.sum()
        return Valor(media if no.nome == MEDIA else np.sqrt((w * (v - media) ** 2).sum() / w.sum()))


# ---- instante a instante ----------------------------------------------------------------------------------------------------------------------------
@dataclass
class _Soma:
    """O que uma função da sequência já juntou, com todos os instantes a valer o mesmo."""

    n: int = 0
    media: np.ndarray | float = 0.0
    quadrados: np.ndarray | float = 0.0
    menor: np.ndarray | float = np.inf
    maior: np.ndarray | float = -np.inf

    def somar(self, v: np.ndarray) -> None:
        self.n += 1
        antes = v - self.media
        self.media = self.media + antes / self.n
        self.quadrados = self.quadrados + antes * (v - self.media)
        self.menor, self.maior = np.minimum(self.menor, v), np.maximum(self.maior, v)

    def valor(self, funcao: str) -> np.ndarray:
        return np.asarray({MEDIA: self.media, DESVIO: np.sqrt(self.quadrados / max(self.n, 1)), MENOR: self.menor, MAIOR: self.maior}[funcao])


@dataclass
class Seguidos:
    """As funções da sequência de uma equação, somadas um instante de cada vez. Uma que tem outra dentro precisa dela feita: passa-se por todos os instantes
    uma vez por cada nível, `passadas`, chamando `somar` em cada um e `fechar` no fim de cada passada."""

    no: No
    catalogo: Catalogo
    feitas: dict[No, np.ndarray] = field(default_factory=dict)
    _nesta: dict[No, _Soma] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self._niveis: list[list[Funcao]] = []
        _por_nivel(self.no, self._niveis)
        self._abrir()

    @property
    def passadas(self) -> int:
        """As que faltam."""
        return len(self._niveis)

    def _abrir(self) -> None:
        self._nesta = {f: _Soma() for f in self._niveis[0]} if self._niveis else {}

    def somar(self, dados: Dados, lugar: Lugar) -> None:
        with np.errstate(all="ignore"):
            for f, soma in self._nesta.items():
                soma.somar(_Avaliador(dados, lugar, self.catalogo, self.feitas).de(f.argumentos[0]).v)

    def fechar(self) -> None:
        with np.errstate(all="ignore"):
            self.feitas |= {f: soma.valor(f.nome) for f, soma in self._nesta.items()}
        self._niveis.pop(0)
        self._abrir()


def _por_nivel(no: No, niveis: list[list[Funcao]]) -> int:
    """Junta em `niveis` as funções da sequência que há em `no`, cada uma depois das que tem dentro. Diz de quantos níveis ele precisa."""
    fundo = max((_por_nivel(filho, niveis) for filho in dentro(no)), default=0)
    if not isinstance(no, Funcao) or FUNCOES[no.nome].regra is not Regra.NA_SEQUENCIA:
        return fundo
    if fundo == len(niveis):
        niveis.append([])
    niveis[fundo].append(no)
    return fundo + 1


def variaveis(no: No) -> frozenset[str]:
    """As que a equação usa, para se ler do disco só o que é preciso."""
    if isinstance(no, Nome):
        return frozenset((no.nome,)) - REGIOES.keys()
    return frozenset().union(*(variaveis(filho) for filho in dentro(no)))
