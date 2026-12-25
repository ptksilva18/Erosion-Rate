"""A AREIA QUE CHEGA AO ALVO PELO FUNDO DO TUBO, e a que velocidade.

Num tubo deitado e comprido o peso leva os grãos ao fundo. Se o ricochete não os levanta de novo, cada salto é mais baixo que o anterior, e o grão
acaba encostado na parede, com a velocidade do fluido dali: a areia chega ao alvo devagar e rasante, e a perda, que cresce com a velocidade
elevada a n, sai menor. É o que faz um ricochete com restituições constantes numa parede lisa. Numa parede de verdade o rebote varia de um choque
ao outro e a aspereza lhe muda o ângulo: com pouca, os grãos ficam na metade de baixo do tubo, e com muita espalham-se pela seção (Laín,
Sommerfeld e Quintero, 2009).

A MEDIDA sai do lugar em que cada grão entra na primeira camada de células do alvo (core/cfd/trajetoria.py). O fundo da seção é o quarto dela em
volta da direção para onde o peso puxa, e o teto, o quarto do outro lado:
    parte        os grãos que entram pelo fundo, menos os que entram pelo teto, em partes dos lançados; zero quando mais deles entram pelo
                 teto. Um escoamento que os espalha por igual, ou por igual para cima e para baixo, dá zero; o que o peso junta embaixo, não
    velocidade   a média da deles, os do fundo [m/s], ao lado da do fluido na seção
Um tubo em pé, em que o peso puxa ao longo dele, não tem fundo.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np

from core.cfd.impactos import Chegadas
from core.cfd.malha_bloco import Malha
from core.cfd.pontos_erosao import numero
from core.geometria.malha3d import Ponto3

QUARTO = math.cos(math.radians(45.0))    # até 45° para cada lado
EM_PE = 0.01                             # a parte do peso que puxa contra a parede, abaixo da qual a seção não tem fundo


@dataclass(frozen=True)
class NoFundo:
    parte: float                         # em partes das partículas lançadas
    velocidade: float                    # [m/s]; zero quando ninguém entra pelo fundo
    do_fluido: float                     # a velocidade média dele onde o alvo começa [m/s]

    def para_dict(self) -> dict[str, Any]:
        return asdict(self)


def de_dict(bruto: Any) -> NoFundo:
    """O caminho de volta do registro; ValueError ou TypeError quando ele não está inteiro."""
    return NoFundo(**{nome: numero(valor) for nome, valor in dict(bruto).items()})


def camada_de_chegada(malha: Malha) -> tuple[int, ...]:
    """As células da primeira camada do alvo, na ordem do programa, em trechos seguidos: a primeira de cada um e a que vem depois da última dele, em ordem.
    Numa sonda, a camada logo antes dela. Um tubo tem um trecho só; com a carcaça na malha, os das células das tiras vêm depois do do miolo."""
    i, estacao = malha.antes_do_alvo
    tubo, camada = malha.fora_dos_tubos
    soltas = malha.n_celulas - len(tubo) + np.flatnonzero((tubo == i) & (camada == estacao))
    trechos = np.split(soltas, np.flatnonzero(np.diff(soltas) > 1) + 1) if len(soltas) else []
    return (*malha.camada(i, estacao), *(int(v) for trecho in trechos for v in (trecho[0], trecho[-1] + 1)))


def medir(malha: Malha, peso: Ponto3, u: float, chegadas: Chegadas, lancadas: int) -> NoFundo:
    """`u`: a velocidade média do fluido onde o alvo começa [m/s]."""
    i, estacao = malha.antes_do_alvo
    tubo = malha.tubos[i]
    centro, eixo = tubo.varredura.triedros(tubo.estacoes[estacao:estacao + 1])[0][:2]
    para_baixo = np.asarray(peso) / np.linalg.norm(peso)
    para_baixo = para_baixo - (para_baixo @ eixo) * eixo
    tamanho = float(np.linalg.norm(para_baixo))
    if tamanho <= EM_PE:
        return NoFundo(0.0, 0.0, u)
    braco = chegadas.posicao - centro
    braco = braco - (braco @ eixo)[:, None] * eixo       # no plano da seção: é por ela que se entra na camada, menos nas tiras em hélice de uma carcaça
    desce, limite = braco @ para_baixo / tamanho, QUARTO * np.linalg.norm(braco, axis=1)
    no_fundo, no_teto = desce > limite, desce < -limite
    media = float(chegadas.velocidade[no_fundo].mean()) if no_fundo.any() else 0.0
    return NoFundo(max(int(no_fundo.sum()) - int(no_teto.sum()), 0) / lancadas, media, u)
