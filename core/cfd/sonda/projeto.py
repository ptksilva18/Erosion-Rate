"""ONDE A HASTE CABE no domínio, e o que ela pede à malha: a caixa de células em volta dela (core/cfd/sonda/coluna.py) precisa de um tubo reto, de diâmetro
constante, e a seção, que se aperta em volta dela, de mais um pedaço em que a parede não muda, ALCANCE_MINIMO_D diâmetros ou mais de cada lado da caixa.
Nesse pedaço o tubo pode ser uma curva: cada estação continua plana, e a seção dela é que muda.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from core.cfd.estacoes import Faixa
from core.cfd.haste import SONDA, Haste
from core.cfd.pernas import FOLGA_QUARTO, Perna, sondas
from core.cfd.recorte import Dominio
from core.cfd.secao_malha import Secao
from core.cfd.sonda import forma
from core.cfd.sonda.desenho import Desenho
from core.dnv.avisos import ErroEntrada

ALCANCE_MINIMO_D = 1.0


@dataclass(frozen=True)
class NaMalha:
    """A sonda do domínio."""

    haste: Haste
    s: float                         # a estação do eixo dela, no domínio [m]
    d: float                         # o diâmetro do tubo ali [m]
    no_alvo: bool


@dataclass(frozen=True)
class NaPerna:
    """A sonda no tubo em que está."""

    desenho: Desenho
    s: float                         # a estação do eixo dela, no s do tubo [m]
    quarto: int

    @property
    def estacoes(self) -> np.ndarray:
        """As da caixa, no s do tubo [m]."""
        return self.s + self.desenho.estacoes_da_caixa()


def do_dominio(dom: Dominio) -> NaMalha | None:
    """A sonda, se o domínio tem uma; ErroEntrada quando não há malha para ela."""
    componentes = [c for c in dom.componentes if c.chave == SONDA]
    if not componentes:
        return None
    if componentes[0].haste is None:
        raise ErroEntrada("erro.cfd.sem_haste")
    if len(componentes) > 1:
        raise ErroEntrada("erro.cfd.duas_sondas", n=componentes[0].numero, outro=componentes[1].numero)
    (s, haste), = sondas(dom)
    d = dom.linha.diametro(s)
    forma.conferir(haste, d)
    return NaMalha(haste, s, d, dom.s0_alvo < s < dom.s1_alvo)


def faixa(sonda: NaMalha, n_volta: int) -> Faixa:
    """O tamanho das células da caixa ao longo do tubo, na linha do domínio."""
    a, b, _c = forma.medidas(sonda.haste, sonda.d)
    return Faixa(sonda.s - a, sonda.s + a, 2.0 * a / forma.colunas(n_volta // 4, a, b))


def na_perna(sonda: NaMalha, perna: Perna, secao: Secao) -> NaPerna | None:
    """None quando ela está noutra perna."""
    s = sonda.s - perna.s0
    if not 0.0 < s < perna.linha.comprimento:
        return None
    a, _b, _c = forma.medidas(sonda.haste, sonda.d)
    de, ate = perna.parede.reto_em_volta(s, secao.espessura)
    alcance = min(s - a - max(de, perna.plana0), min(ate, perna.plana1) - s - a)
    falta = ALCANCE_MINIMO_D * sonda.d - alcance
    if falta > 0.0:
        raise ErroEntrada("erro.cfd.haste_perto", falta=falta)
    if not perna.linha.so_retas(s - a, s + a):
        raise ErroEntrada("erro.cfd.haste_na_curva", meia=a)
    quarto, sobra = perna.varredura.quarto_de(s, sonda.haste.direcao(perna.linha.tangente(s)))
    if abs(sobra) > FOLGA_QUARTO:
        raise ErroEntrada("erro.cfd.haste_girada", angulo=math.degrees(abs(sobra)))
    return NaPerna(forma.desenhar(secao, sonda.d, sonda.haste, alcance), s, quarto)
