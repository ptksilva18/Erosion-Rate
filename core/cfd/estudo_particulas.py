"""O ESTUDO DO NÚMERO DE PARTÍCULAS (a referência de cálculo, C.8): o pico da erosão com partes cada vez maiores das partículas lançadas.

Não pede outra simulação: qualquer começo da sequência de onde as partículas saem já cobre a entrada por igual (core/cfd/injecao_areia.py), e
o pico com as n primeiras é o que uma conta de n partículas daria. As partes são metades: tudo, a metade, um quarto, ... O pico de cada parte
é o maior valor da parede com aquelas partículas, onde quer que ele esteja: com poucas, ele muda de lugar e tende a sair maior, porque o
maior de muitos números que oscilam fica por cima deles.

A CONTA ASSENTOU quando
    o erro estatístico do pico (core/cfd/disco_erosao.desvio) não passa de `erro_pct`, e
    o pico com a metade das partículas difere do de todas em até duas vezes isso: a diferença entre os dois tem o mesmo desvio padrão do pico.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import numpy as np

from core.cfd import disco_erosao, pontos_erosao
from core.cfd.impactos import Impactos
from core.cfd.superficie import Superficie

METADES = 5                    # quantas vezes o total se parte ao meio: de 1/32 dele até ele inteiro


@dataclass(frozen=True)
class Amostra:
    particulas: int
    pico: float                # E_L,m [m/kg]
    erro: float                # um desvio padrão, em partes do pico

    def para_dict(self) -> dict[str, Any]:
        return asdict(self)


def estudar(i: Impactos, w: np.ndarray, superficie: Superficie, area: np.ndarray, raio: float, lancadas: int) -> tuple[Amostra, ...]:
    """Da menor parte para o total; sem as partes em que nenhum choque tirou nada. `w`: o que cada choque tirou
    (core/cfd/erosao_impacto.py); `area`: a do disco de cada face da parede."""
    saida = []
    todas = np.arange(len(superficie))
    for k in range(METADES, -1, -1):
        n = lancadas >> k
        quais = np.flatnonzero(i.particula <= n)
        tirado = w[quais] * (lancadas / n) if n else w[quais]
        medida = disco_erosao.medir(superficie.centros, todas, area, raio, i.posicao[quais], tirado)
        pico = int(np.argmax(medida.erosao))
        if not medida.erosao[pico] > 0.0:
            continue
        perto = np.linalg.norm(i.posicao[quais] - superficie.centros[pico], axis=1) <= raio
        erro = disco_erosao.desvio(i.particula[quais][perto], tirado[perto], n) / float(tirado[perto].sum())
        saida.append(Amostra(n, float(medida.erosao[pico]), erro))
    return tuple(saida)


def assentou(estudo: tuple[Amostra, ...], erro_pct: float) -> bool:
    if len(estudo) < 2:
        return False
    metade, tudo = estudo[-2:]
    return tudo.erro <= erro_pct / 100.0 and abs(metade.pico / tudo.pico - 1.0) <= 2.0 * erro_pct / 100.0


def de_dict(bruto: Any) -> Amostra:
    """O caminho de volta do registro; ValueError, TypeError ou KeyError quando ele não está inteiro."""
    lido = dict(bruto)
    return Amostra(pontos_erosao.inteiro(lido.pop("particulas")), **{nome: pontos_erosao.numero(v) for nome, v in lido.items()})
