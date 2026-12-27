"""A ENERGIA DO FLUIDO em cada célula contra a com que ele entra: a conferência que acha um escoamento que nenhum fluido faz.

O ATRITO SÓ GASTA. Sem uma bomba, um quilo do fluido não tem, em lugar nenhum, mais energia mecânica do que a com que entrou. Contada da pressão da saída, p_s,
pelo caminho sem atrito nem troca de calor que parte da entrada, ela é
    e = ∫_{p_s}^{p} v·dp + u²/2,
com a integral igual a (p − p_s)/ρ num fluido que não se comprime e a h(p, s₀) − h(p_s, s₀) num que se comprime: h é a entalpia da mistura e s₀ a entropia dela
na entrada (core/cfd/mistura_compressivel.py). O atrito aumenta a entropia, a entalpia de verdade a cada pressão nunca é menor que essa, e por isso e também só
diminui. A conta é
    a maior e do domínio / a maior e das células encostadas na entrada.

QUANTO ELA PASSA DE 1 numa simulação boa: a pressão média de um escoamento turbulento leva também a parte normal das tensões, um escoamento que muda no tempo
passa energia de um pedaço dele a outro, e a malha tem o erro dela. Nos exemplos do programa ela vai de 1.00 a 1.67 no permanente e chega a 2.42 no pior dos
instantes de um escoamento no tempo, em células soltas (BUGS.md §52 e §55). Acima de VEZES_MAXIMO sai um aviso.

O QUE ELA APANHOU. Um choke no tempo com o maior número de Courant em 40: a pressão da simulação caía a −13 MPa em duas células finas dentro de uma janela, e o
fluido saía delas a mais de 300 m/s, com 37 vezes a energia da entrada, onde o permanente tem 36 m/s. Os monitores não o mostram: a queda de pressão e a tensão média do
alvo assentaram.
"""
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from core.cfd import campos
from core.cfd.contorno import PRESSAO, VELOCIDADE
from core.cfd.fluido import Fluido
from core.cfd.malha_bloco import SAIDA, Malha
from core.cfd.ordem_celulas import Lugares

VEZES_MAXIMO = 3.0


@dataclass(frozen=True)
class Energia:
    vezes: float                     # a maior do domínio, em partes da da entrada
    velocidade: float                # a do fluido nessa célula [m/s]

    @property
    def demais(self) -> bool:
        return self.vezes > VEZES_MAXIMO


def por_quilo(pressao: np.ndarray, velocidade: np.ndarray, p_saida: float, fluido: Fluido) -> np.ndarray:
    """e em cada célula [J/kg]. `pressao`: contada da saída [Pa]; `velocidade`: o módulo [m/s]; `p_saida`: a absoluta nela, num fluido que se comprime [Pa]."""
    m = fluido.mistura
    if m is None:
        trabalho = pressao / fluido.rho
    else:
        p = pressao + p_saida
        trabalho = m.entalpia(p, m.t_isentropica(p)) - m.entalpia(p_saida, m.t_isentropica(p_saida))
    return trabalho + velocidade ** 2 / 2.0


def medir(pressao: np.ndarray, velocidade: np.ndarray, na_entrada: np.ndarray, p_saida: float, fluido: Fluido) -> Energia:
    """`na_entrada`: quais das células se encostam nela; o resto como em `por_quilo`."""
    e = por_quilo(pressao, velocidade, p_saida, fluido)
    onde = int(np.argmax(e))
    return Energia(float(e[onde] / e[na_entrada].max()), float(velocidade[onde]))


def nos_quadros(pastas: Iterable[Path], malha: Malha, lugares: Lugares, fluido: Fluido) -> Energia:
    """A pior dos instantes gravados em `pastas`. OSError, ErroFormato ou ValueError quando os campos de um não se leem ou não são os desta malha."""
    na_entrada = lugares.em_ordem(malha, np.arange(malha.n_celulas))[0][0]
    na_entrada = na_entrada[na_entrada >= 0]                 # menor que zero: um lugar do tubo que é de células avulsas
    pior = None
    for pasta in pastas:
        p, u = (campos.ler(pasta / nome) for nome in (PRESSAO, VELOCIDADE))
        if len(p.dentro) != malha.n_celulas or len(u.dentro) != malha.n_celulas:
            raise ValueError(f"{pasta.name}: não são os campos desta malha")
        na_saida = p.paredes.get(SAIDA)
        p_saida = 0.0 if na_saida is None else fluido.por_pressao * float(np.mean(na_saida))
        desta = medir(fluido.por_pressao * p.dentro - p_saida, np.linalg.norm(u.dentro, axis=1), na_entrada, p_saida, fluido)
        if pior is None or desta.vezes > pior.vezes:
            pior = desta
    if pior is None:
        raise ValueError("nenhum instante")
    return pior
