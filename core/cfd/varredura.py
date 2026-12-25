"""O TRIEDRO que leva a seção da malha pela linha de centro sem torcer: em cada s, a tangente t e duas direções unitárias
e1 e e2 = t × e1 no plano da seção.

As direções acompanham a linha sem girar em volta da tangente (o transporte paralelo). Cada peça da linha é plana: a parte
delas perpendicular ao plano da peça não muda, e a parte nele acompanha a normal n(s),

    e1(s) = (e1·n)₀·n(s) + (e1·b)₀·b,     b = t × n  (constante numa peça plana)

exato para o arco e para a catenária; numa reta, e1 não muda. Uma malha varrida assim não fica torcida.

Num TÊ a linha dobra de repente, da direção a para a b, e as direções giram com ela em volta da dobra a × b (`girar`): a parte
perpendicular ao plano dos dois não muda, e a do lado de fora da dobra, a direção de (a·b)·a − b, passa à de a − (a·b)·b.

Onde a seção começa apontando (`orientar`) sai do que está no domínio, na ordem do que a malha mais exige. A seção é simétrica em relação a e1, a e2
e às duas diagonais (core/cfd/secao_malha.py):
  - com um tê, e1 é a direção do lado de fora da dobra dele, o do alvo quando o alvo é um: a dobra tem de ser uma linha da malha.
    Dois tês a um ângulo que não é múltiplo de 90° em volta do tubo não têm essa malha (core/cfd/projeto_malha.py);
  - sem tê e com uma sonda, e1 é a direção por onde a haste dela entra: a caixa de células em volta dela é feita de linhas da malha
    (core/cfd/sonda/coluna.py). Com os dois, ela tem de entrar a um múltiplo de 90° do plano do tê (core/cfd/sonda/projeto.py);
  - sem nenhum dos dois, e1 é a direção do extradorso da curva do alvo, e a malha fica simétrica em relação ao plano dela. Num alvo reto vale
    a curva mais perto a montante, que ainda deixa o escoamento torto; sem nenhuma, a direção de baixo (a da gravidade), ou o
    leste num tubo vertical.
"""
from __future__ import annotations

import bisect
import math
from collections.abc import Sequence

import numpy as np

from core.cfd.haste import Haste
from core.cfd.linha_centro import LinhaCentro, Reta, Segmento, angulo_entre
from core.geometria.malha3d import Ponto3, diferenca, escalar, norma, soma, unitario, vetorial, vezes

BAIXO: Ponto3 = (0.0, 0.0, -1.0)
LESTE: Ponto3 = (1.0, 0.0, 0.0)
VERTICAL_TUBO = math.radians(1.0)      # a menos disto da vertical, a gravidade não dá uma direção na seção
RETO = 1.0e-9                          # uma dobra menor que esta [rad] é o arredondamento de uma emenda lisa


def _no_plano(direcao: Ponto3, t: Ponto3) -> Ponto3:
    """A parte de `direcao` perpendicular a t, unitária."""
    return unitario(diferenca(direcao, vezes(escalar(direcao, t), t)))


def _levar(seg: Segmento, e1: Ponto3, a: float, b: float) -> Ponto3:
    """e1 em s = b do segmento, dado e1 em s = a (locais)."""
    n = seg.peca.normal(a)
    if n is None:
        return e1
    binormal = vetorial(seg.peca.tangente(a), n)
    return soma(vezes(escalar(e1, n), seg.peca.normal(b)), vezes(escalar(e1, binormal), binormal))


def girar(v: Ponto3, a: Ponto3, b: Ponto3) -> Ponto3:
    """`v`, perpendicular a `a`, girado em volta de a × b do ângulo entre as duas direções; numa emenda lisa, só refeito
    perpendicular a `b`."""
    if angulo_entre(a, b) > RETO:
        dobra = unitario(vetorial(a, b))
        v = soma(vezes(escalar(v, lado_de_fora(a, b)), _no_plano(a, b)), vezes(escalar(v, dobra), dobra))
    return _no_plano(v, b)


def lado_de_fora(a: Ponto3, b: Ponto3) -> Ponto3:
    """Onde a linha dobra da direção a para a b: a direção do lado de fora, perpendicular a `a`, unitária."""
    return vezes(-1.0, _no_plano(b, a))


def dobras(linha: LinhaCentro) -> list[int]:
    """Os segmentos que começam num tê: onde a tangente salta."""
    segs = linha.segmentos
    return [k for k in range(1, len(segs))
            if angulo_entre(segs[k - 1].peca.tangente(segs[k - 1].comprimento), segs[k].peca.tangente(0.0)) > RETO]


def _curva_de_referencia(linha: LinhaCentro, a: float, b: float) -> int | None:
    """O segmento curvo do alvo [a, b] com o menor raio; sem nenhum, o último antes dele."""
    segs, s = linha.segmentos, linha.s
    curvos = [i for i, seg in enumerate(segs) if not isinstance(seg.peca, Reta)]
    dentro = [i for i in curvos if s[i] < b and s[i + 1] > a]
    if dentro:
        return min(dentro, key=lambda i: min(segs[i].peca.raio(0.0), segs[i].peca.raio(segs[i].comprimento)))
    antes = [i for i in curvos if s[i + 1] <= a]
    return max(antes) if antes else None


def _referencia(linha: LinhaCentro, a: float, b: float, sonda: tuple[float, Haste] | None) -> tuple[int, Ponto3]:
    """(o segmento em que e1 é escolhido, o e1 no começo dele): o docstring do módulo."""
    segs, tes = linha.segmentos, dobras(linha)
    if tes:
        k = next((k for k in tes if a < linha.s[k] < b), tes[0])
        chega, sai = segs[k - 1].peca.tangente(segs[k - 1].comprimento), segs[k].peca.tangente(0.0)
        return k, girar(lado_de_fora(chega, sai), chega, sai)
    if sonda is not None:
        s, haste = sonda
        k = min(bisect.bisect_right(linha.s, s) - 1, len(segs) - 1)
        return k, haste.direcao(segs[k].peca.tangente(0.0))
    curva = _curva_de_referencia(linha, a, b)
    if curva is not None:
        return curva, vezes(-1.0, segs[curva].peca.normal(0.0))
    t = segs[0].peca.tangente(0.0)
    vertical = min(angulo_entre(t, BAIXO), math.pi - angulo_entre(t, BAIXO)) < VERTICAL_TUBO
    return 0, _no_plano(LESTE if vertical else BAIXO, t)


def orientar(linha: LinhaCentro, s0_alvo: float, s1_alvo: float, sonda: tuple[float, Haste] | None = None) -> tuple[Ponto3, ...]:
    """O e1 no começo de cada segmento da linha. `sonda`: (o s do eixo da haste, num tubo reto, ela)."""
    segs = linha.segmentos
    i, direcao = _referencia(linha, s0_alvo, s1_alvo, sonda)
    inicio: list[Ponto3] = [direcao] * len(segs)
    for k in range(i, len(segs) - 1):
        fim = segs[k].comprimento
        inicio[k + 1] = girar(_levar(segs[k], inicio[k], 0.0, fim), segs[k].peca.tangente(fim), segs[k + 1].peca.tangente(0.0))
    for k in range(i - 1, -1, -1):
        fim = segs[k].comprimento
        no_fim = girar(inicio[k + 1], segs[k + 1].peca.tangente(0.0), segs[k].peca.tangente(fim))
        inicio[k] = _levar(segs[k], no_fim, fim, 0.0)
    return tuple(inicio)


class Varredura:
    """Uma linha de centro sem dobras, com o e1 no começo de cada segmento dela."""

    def __init__(self, linha: LinhaCentro, inicio: Sequence[Ponto3]) -> None:
        self.linha = linha
        self.inicio = tuple(inicio)

    def em(self, s: float) -> tuple[Ponto3, Ponto3, Ponto3, Ponto3]:
        """(o ponto da linha de centro, t, e1, e2) em s."""
        linha = self.linha
        i = min(bisect.bisect_right(linha.s, s) - 1, len(linha.segmentos) - 1)
        seg = linha.segmentos[i]
        local = min(s - linha.s[i], seg.comprimento)
        t = seg.peca.tangente(local)
        e1 = _no_plano(_levar(seg, self.inicio[i], 0.0, local), t)
        return seg.peca.ponto(local), t, e1, vetorial(t, e1)

    def triedros(self, s: np.ndarray) -> np.ndarray:
        """(len(s), 4, 3): o ponto, t, e1 e e2 de cada s."""
        s = np.asarray(s, dtype=float)
        saida = np.empty((len(s), 4, 3))
        emendas = np.array(self.linha.s)
        qual = np.minimum(np.searchsorted(emendas, s, side="right") - 1, len(emendas) - 2)
        for i in np.unique(qual):
            quais = np.flatnonzero(qual == i)
            seg = self.linha.segmentos[i]
            if isinstance(seg.peca, Reta):               # as direções são as mesmas na reta toda
                local = np.minimum(s[quais] - emendas[i], seg.comprimento)
                _p, t, e1, e2 = self.em(float(emendas[i]))
                saida[quais, 0] = np.array(seg.peca.inicio) + local[:, None] * np.array(seg.peca.direcao)
                saida[quais, 1:] = np.array([t, e1, e2])
            else:
                saida[quais] = [self.em(float(x)) for x in s[quais]]
        return saida

    def curvaturas(self, s: np.ndarray) -> np.ndarray:
        """(len(s), 3): dt/ds em cada s, para o centro da curva e do tamanho de 1/raio [1/m]; zero numa reta."""
        saida = np.zeros((len(s), 3))
        for i, x in enumerate(np.asarray(s, dtype=float).tolist()):
            n = self.linha.normal(x)
            if n is not None:
                saida[i] = np.array(n) / self.linha.raio(x)
        return saida

    def quarto_de(self, s: float, direcao: Ponto3) -> tuple[int, float]:
        """(quantos quartos de volta `direcao`, perpendicular à linha em s, faz com e1, no sentido de e2; o que sobra [rad])."""
        _p, _t, e1, e2 = self.em(s)
        angulo = math.atan2(escalar(direcao, e2), escalar(direcao, e1))
        quarto = round(angulo / (math.pi / 2.0))
        return quarto % 4, angulo - quarto * math.pi / 2.0

    def quarto_do_te(self, sai: Ponto3) -> tuple[int, float]:
        """O da direção do lado de fora da dobra do tê em que a linha acaba, com o ramal na direção `sai`."""
        return self.quarto_de(self.linha.comprimento, lado_de_fora(self.linha.tangente(self.linha.comprimento), sai))

    def fora_de_simetria(self) -> list[float]:
        """Para cada curva da linha, o ângulo [rad] entre o plano dela e o plano de simetria da seção mais perto (as simetrias
        são a cada 45°); os menores que o arredondamento saem como 0."""
        saida = []
        for i, seg in enumerate(self.linha.segmentos):
            n = seg.peca.normal(0.0)
            if n is None:
                continue
            e1 = self.inicio[i]
            psi = math.atan2(norma(vetorial(n, e1)), escalar(n, e1)) % (math.pi / 4.0)
            desvio = min(psi, math.pi / 4.0 - psi)
            saida.append(desvio if desvio > 1.0e-9 else 0.0)
        return saida
