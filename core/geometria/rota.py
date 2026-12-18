"""A ROTA de uma linha (a flowline de produção ou a linha de anular): os nós no espaço e o componente de cada nó.

A rota é a entrada de uma análise do tipo «rota» (core/analises.py). Ela guarda só a GEOMETRIA e a escolha dos
componentes; o fluido, a areia, o material, o arranjo (GF), o diâmetro e a geometria da solda, da sonda e da
redução vêm da análise de erosão de que a rota depende (a «base», core/dnv/rota.py).

Os nós (x, y, z) estão em METROS, num sistema cartesiano destro: x para o leste, y para o norte, z para cima. O
escoamento vai do 1.º nó ao último. Entre dois nós seguidos há um trecho de tubo reto; um nó pode levar UM
componente (`COMPONENTES_NO`):
  curva          — só num nó INTERNO onde a direção muda; leva o raio R em diâmetros (Eq. 4.28); obrigatório;
  te_cego        — só num nó INTERNO onde a direção muda (o escoamento entra no tê e sai pelo ramal);
  solda_face, solda_jusante, sonda — em qualquer nó onde a direção NÃO muda (no 1.º e no último também);
  reducao        — só no ÚLTIMO nó (a linha termina na redução: a jusante dela o diâmetro é outro, e uma rota usa
                   UM diâmetro — o da base; quem segue depois da redução é outra linha, com o caso dela).
Um nó interno onde a direção muda TEM de levar curva ou tê: um canto sem componente não é um componente da norma.

O ângulo de deflexão num nó interno é o ângulo entre o trecho que chega (v1 = P_i − P_{i−1}) e o que sai
(v2 = P_{i+1} − P_i): δ = atan2(|v1 × v2|, v1 · v2), em graus, de 0° (reto) a 180° (retorno). A forma com atan2 é
EXATA quando a direção não muda (o produto vetorial dá zero exato com v1 · v2 > 0) e não perde precisão perto de 0°
e de 180°, ao contrário de acos. A conferência «a direção muda» é δ > 0 EXATO, sem tolerância: um nó quase
alinhado por arredondamento das coordenadas aparece com o δ dele (em repr) na mensagem, e o usuário corrige a
coordenada — o programa não decide em silêncio que um ângulo pequeno é zero.

O modelo de curva (Eq. 4.28) não usa a deflexão: δ é mostrado e desenhado, nunca entra na conta.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from core.dnv.avisos import ErroEntrada

LINHAS = ("producao", "anular")
COMPONENTES_NO = ("", "curva", "te_cego", "solda_face", "solda_jusante", "sonda", "reducao")
NA_MUDANCA_DE_DIRECAO = ("curva", "te_cego")
NO_TRECHO_RETO = ("solda_face", "solda_jusante", "sonda")
CHAVES_ROTA = ("linha", "nos")
CHAVES_NO = ("x", "y", "z", "componente", "r")
EIXOS = ("x", "y", "z")
TUBO_RETO = "tubo_reto"
TRECHO, NO = "trecho", "no"

Ponto3 = tuple[float, float, float]


@dataclass(frozen=True)
class No:
    x: float
    y: float
    z: float
    componente: str = ""      # "" = nenhum componente no nó
    r: float | None = None    # só na curva: o raio de curvatura [diâmetros]

    @property
    def ponto(self) -> Ponto3:
        return (self.x, self.y, self.z)

    def para_dict(self) -> dict[str, Any]:
        return {"x": self.x, "y": self.y, "z": self.z, "componente": self.componente, "r": self.r}


@dataclass(frozen=True)
class Rota:
    linha: str
    nos: tuple[No, ...]

    def para_dict(self) -> dict[str, Any]:
        return {"linha": self.linha, "nos": [no.para_dict() for no in self.nos]}


@dataclass(frozen=True)
class ItemRota:
    """Um componente da rota, na ordem do escoamento: o trecho reto de `inicio` a `fim` (os números dos nós,
    contados de 1) ou o componente do nó `inicio` (então `fim` = `inicio`)."""

    tipo: str           # TRECHO ou NO
    inicio: int         # o número do nó (de 1 a n)
    fim: int
    componente: str     # a chave do componente (core.dnv.caso.COMPONENTES)


def _numero(valor: Any, no: int, campo: str) -> float:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)) or not math.isfinite(valor):
        raise ErroEntrada("erro.rota.numero", no=no, campo=campo, valor=valor)
    return float(valor)


def comprimento(a: Ponto3, b: Ponto3) -> float:
    """O comprimento VERDADEIRO do trecho [m]: a distância euclidiana em 3D (math.dist, a raiz da soma dos
    quadrados calculada sem estouro intermediário)."""
    return math.dist(a, b)


def deflexao_graus(anterior: Ponto3, no: Ponto3, seguinte: Ponto3) -> float:
    """δ = atan2(|v1 × v2|, v1 · v2) em graus (o docstring do módulo)."""
    v1 = tuple(b - a for a, b in zip(anterior, no))
    v2 = tuple(b - a for a, b in zip(no, seguinte))
    cruz = (v1[1] * v2[2] - v1[2] * v2[1], v1[2] * v2[0] - v1[0] * v2[2], v1[0] * v2[1] - v1[1] * v2[0])
    escalar = v1[0] * v2[0] + v1[1] * v2[1] + v1[2] * v2[2]
    return math.degrees(math.atan2(math.hypot(*cruz), escalar))


def validar(entradas: Any) -> Rota:
    """As entradas guardadas (JSON) → a Rota, ou ErroEntrada com o nó e o motivo. Recusa chave desconhecida ou
    faltando (perder ou inventar campo em silêncio é perder dado), número que não é finito, dois nós seguidos no
    mesmo ponto e componente fora do lugar (o docstring do módulo)."""
    if not isinstance(entradas, dict):
        raise TypeError(type(entradas).__name__)
    faltam = [c for c in CHAVES_ROTA if c not in entradas]
    sobram = sorted(c for c in entradas if c not in CHAVES_ROTA)
    if faltam:
        raise ErroEntrada("erro.analise.campo_faltando", campo=faltam[0])
    if sobram:
        raise ErroEntrada("erro.caso_chave_desconhecida", chaves=", ".join(sobram))
    if entradas["linha"] not in LINHAS:
        raise ErroEntrada("erro.rota.linha", chave=entradas["linha"])
    brutos = entradas["nos"]
    if not isinstance(brutos, list) or len(brutos) < 2:
        raise ErroEntrada("erro.rota.poucos_nos", n=len(brutos) if isinstance(brutos, list) else 0)
    nos: list[No] = []
    for numero, bruto in enumerate(brutos, start=1):
        if not isinstance(bruto, dict):
            raise ErroEntrada("erro.rota.no_campos", no=numero, chaves=type(bruto).__name__)
        diferentes = sorted(set(bruto) ^ set(CHAVES_NO))
        if diferentes:
            raise ErroEntrada("erro.rota.no_campos", no=numero, chaves=", ".join(diferentes))
        x, y, z = (_numero(bruto[eixo], numero, eixo) for eixo in EIXOS)
        componente = bruto["componente"]
        if componente not in COMPONENTES_NO:
            raise ErroEntrada("erro.rota.componente", no=numero, chave=componente)
        r = bruto["r"]
        if componente == "curva":
            if r is None:
                raise ErroEntrada("erro.rota.r_obrigatorio", no=numero)
            r = _numero(r, numero, "R")
            if r <= 0.0:
                raise ErroEntrada("erro.rota.r_positivo", no=numero, valor=r)
        elif r is not None:
            raise ErroEntrada("erro.rota.r_sem_curva", no=numero)
        nos.append(No(x, y, z, componente, r))
    for i in range(1, len(nos)):
        if comprimento(nos[i - 1].ponto, nos[i].ponto) == 0.0:
            raise ErroEntrada("erro.rota.nos_iguais", de=i, ate=i + 1)
    ultimo = len(nos)
    for numero, no in enumerate(nos, start=1):
        interno = 1 < numero < ultimo
        delta = deflexao_graus(nos[numero - 2].ponto, no.ponto, nos[numero].ponto) if interno else 0.0
        if no.componente in NA_MUDANCA_DE_DIRECAO:
            if not interno:
                raise ErroEntrada("erro.rota.componente_na_ponta", no=numero)
            if delta == 0.0:
                raise ErroEntrada("erro.rota.sem_deflexao", no=numero)
        elif delta != 0.0:
            raise ErroEntrada("erro.rota.deflexao_sem_componente", no=numero, delta=delta)
        if no.componente == "reducao" and numero != ultimo:
            raise ErroEntrada("erro.rota.reducao_no_fim", no=numero)
    return Rota(entradas["linha"], tuple(nos))


def deflexoes(rota: Rota) -> list[float | None]:
    """δ [°] em cada nó (None no 1.º e no último, que não têm trecho dos dois lados)."""
    n = len(rota.nos)
    return [deflexao_graus(rota.nos[i - 1].ponto, rota.nos[i].ponto, rota.nos[i + 1].ponto) if 0 < i < n - 1
            else None for i in range(n)]


def comprimentos(rota: Rota) -> list[float]:
    """O comprimento verdadeiro [m] de cada trecho, na ordem."""
    return [comprimento(a.ponto, b.ponto) for a, b in zip(rota.nos, rota.nos[1:])]


def itens(rota: Rota) -> list[ItemRota]:
    """Os componentes da rota na ordem do escoamento: o componente do nó 1 (se houver), o trecho 1–2, o
    componente do nó 2, … , o componente do último nó."""
    saida: list[ItemRota] = []
    for numero, no in enumerate(rota.nos, start=1):
        if numero > 1:
            saida.append(ItemRota(TRECHO, numero - 1, numero, TUBO_RETO))
        if no.componente:
            saida.append(ItemRota(NO, numero, numero, no.componente))
    return saida
