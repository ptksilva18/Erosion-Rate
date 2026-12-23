"""A AREIA QUE CORRE PELO FUNDO DO TUBO antes de chegar ao alvo, e por que a erosão dela sai menor que a de um ensaio.

Num tubo deitado e comprido o peso leva os grãos ao fundo. O ricochete da conta, liso e igual em todo choque (core/cfd/caso_areia.py), não os
levanta de novo: cada salto é mais baixo que o anterior, e o grão segue encostado, com a velocidade do fluido dali. Numa parede de verdade a
aspereza muda o ângulo de cada rebote e devolve grãos ao meio do tubo: com pouca aspereza eles ficam na metade de baixo, e com muita se
espalham pela seção (Laín, Sommerfeld e Quintero, 2009). A areia da conta chega então ao alvo devagar e rasante, e a perda, que cresce com
a velocidade elevada a n, sai menor que a medida: num cotovelo depois de 155 diâmetros de tubo deitado, com ar a 29 e a 34 m/s, 0.30 e 0.27
vez a do ensaio (BUGS.md §43).

A MEDIDA sai dos choques nos TRECHO_D diâmetros de linha antes do alvo. O fundo de cada seção é o quarto dela em volta da direção para onde o
peso puxa, e o teto, o quarto do outro lado:
    parte        as partículas que batem no fundo, menos as que batem no teto, em partes das lançadas; zero quando mais delas batem no
                 teto. A turbulência leva grãos aos dois lados por igual, e isso se cancela; o que o peso junta embaixo, não
    velocidade   a média da velocidade dos choques no fundo [m/s], ao lado da do fluido na seção
Um tubo em pé, em que o peso puxa ao longo dele, não tem fundo.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np

from core.cfd.impactos import Impactos
from core.cfd.pontos_erosao import numero
from core.cfd.superficie import Superficie
from core.geometria.malha3d import Ponto3

TRECHO_D = 5.0
QUARTO = math.cos(math.radians(45.0))    # até 45° para cada lado
EM_PE = 0.01                             # a parte do peso que puxa contra a parede, abaixo da qual a seção não tem fundo


@dataclass(frozen=True)
class NoFundo:
    parte: float                         # em partes das partículas lançadas
    velocidade: float                    # [m/s]; zero quando nenhuma bate no fundo
    do_fluido: float                     # a velocidade média dele onde o alvo começa [m/s]

    def para_dict(self) -> dict[str, Any]:
        return asdict(self)


def de_dict(bruto: Any) -> NoFundo:
    """O caminho de volta do registro; ValueError ou TypeError quando ele não está inteiro."""
    return NoFundo(**{nome: numero(valor) for nome, valor in dict(bruto).items()})


def fundo_e_teto(superficie: Superficie, peso: Ponto3) -> tuple[np.ndarray, np.ndarray]:
    """Um bool por face, dos lados dos tubos: se ela está no quarto de baixo da seção, e se está no de cima."""
    para_baixo = superficie.normais @ (np.asarray(peso) / np.linalg.norm(peso))
    fundo = np.zeros(len(superficie), dtype=bool)
    teto, i = fundo.copy(), 0
    for lado in superficie.na_parede(para_baixo).lados:
        # numa seção, a face que mais olha para baixo mede quanto do peso puxa contra a parede; as outras vão com o cosseno do ângulo até ela
        maior, menor = lado.max(axis=1, keepdims=True), lado.min(axis=1, keepdims=True)
        quais = slice(i, i + lado.size)
        fundo[quais] = ((lado >= QUARTO * maior) & (maior > EM_PE)).ravel()
        teto[quais] = ((lado <= QUARTO * menor) & (menor < -EM_PE)).ravel()
        i = quais.stop
    return fundo, teto


def medir(superficie: Superficie, peso: Ponto3, s0_alvo: float, d: float, u: float, i: Impactos, lancadas: int) -> NoFundo:
    """`s0_alvo`: onde o alvo começa na linha de centro do domínio [m]; `d` e `u`: ali, o diâmetro [m] e a velocidade média do fluido [m/s]."""
    s, _volta = superficie.lugares
    antes = (s < s0_alvo) & (s >= s0_alvo - TRECHO_D * d) & ~superficie.na_perna_cega
    no_fundo, no_teto = (np.flatnonzero((quais & antes)[i.face]) for quais in fundo_e_teto(superficie, peso))
    a_mais = len(np.unique(i.particula[no_fundo])) - len(np.unique(i.particula[no_teto]))
    media = float(np.linalg.norm(i.velocidade[no_fundo], axis=1).mean()) if len(no_fundo) else 0.0
    return NoFundo(max(a_mais, 0) / lancadas, media, u)
