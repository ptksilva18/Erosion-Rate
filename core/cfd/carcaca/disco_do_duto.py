"""A MAIOR EROSÃO NUM DISCO DO TAMANHO DO DUTO, com a carcaça exata na malha.

A erosão de um ponto mede-se ali no disco da tira (MalhaComCarcaca.disco_da_tira), que mostra a borda dela. A perda junta-se numa faixa mais estreita que ele:
um disco maior mistura a borda com a parede ao lado, um menor não, e o pico cai com o tamanho do disco. O modelo de curva é o de uma parede lisa, e o CFD de um
furo liso mede-se numa extensão do tamanho do duto, de pelo menos 10 % do diâmetro (C.10). O que se compara com os dois é a maior erosão num disco desses, o da
página Areia (CasoAreia.disco_d), que mede a parede nas outras malhas. Os choques são os mesmos, e a conta é a de core/cfd/disco_erosao.py.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import numpy as np

from core.cfd import disco_erosao
from core.cfd.dominio import ResultadoCFD
from core.cfd.impactos import Impactos
from core.cfd.pontos_erosao import inteiro, numero
from core.cfd.superficie import Superficie


@dataclass(frozen=True)
class DiscoDoDuto:
    """O que é o mesmo para quaisquer choques."""

    raio: float              # [m]
    centros: np.ndarray      # os das faces da parede-alvo
    area: np.ndarray         # a da parede a até `raio` de cada um


@dataclass(frozen=True)
class NoDuto:
    disco: float             # o diâmetro dele [m]
    e_lm: float              # a maior erosão da parede-alvo num disco desses [m/kg]
    erro: float              # um desvio padrão, em partes de e_lm
    choques: int             # os que caíram nele

    def para_dict(self) -> dict[str, Any]:
        return asdict(self)


def preparar(res: ResultadoCFD, superficie: Superficie) -> DiscoDoDuto | None:
    """None sem uma carcaça na malha."""
    if res.malha is None or res.malha.disco_da_tira is None:
        return None
    raio, centros = res.entradas.areia.disco_d * res.caso.d / 2.0, superficie.centros[superficie.no_alvo]
    return DiscoDoDuto(raio, centros, disco_erosao.areas(superficie, centros, raio))


def medir(disco: DiscoDoDuto | None, i: Impactos, w: np.ndarray, lancadas: int) -> NoDuto | None:
    """`w`: o que cada choque tirou. None sem o disco, ou quando nada tirou parede no alvo."""
    if disco is None:
        return None
    medida = disco_erosao.medir(disco.centros, np.arange(len(disco.centros)), disco.area, disco.raio, i.posicao, w)
    onde = int(np.argmax(medida.erosao))
    maior = float(medida.erosao[onde])
    if not maior > 0.0:
        return None
    quais = np.flatnonzero(np.linalg.norm(i.posicao - disco.centros[onde], axis=1) <= disco.raio)
    desvio = disco_erosao.desvio(i.particula[quais], w[quais] / disco.area[onde], lancadas)
    return NoDuto(2.0 * disco.raio, maior, desvio / maior, int(medida.choques[onde]))


def de_dict(bruto: Any) -> NoDuto:
    """O caminho de volta do registro; ValueError, TypeError ou KeyError quando ele não está inteiro."""
    lido = dict(bruto)
    return NoDuto(choques=inteiro(lido.pop("choques")), **{nome: numero(v) for nome, v in lido.items()})
