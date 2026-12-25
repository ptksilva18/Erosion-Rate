"""AS PAREDES DE UM CHOKE, exatas, no referencial dele (core/cfd/guarnicao.py), e de qual delas é cada face da malha. As que uma pessoa distingue são as
PARTES; cada parte tem um ou mais PEDAÇOS lisos, e entre dois pedaços há uma quina:

    entrada      o pedaço da linha de entrada que é da malha do corpo
    corpo        a parede cilíndrica, o piso e o teto da galeria
    gaiola       a parede de fora dela
    janelas      as paredes dos furos, um pedaço cada uma
    obturador    a face e, numa janela fechada ou cortada, o lado
    furo         a parede de dentro da gaiola e do furo de saída
"""
from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from core.cfd.guarnicao import Medidas

PARTES = ENTRADA, CORPO, GAIOLA, JANELAS, OBTURADOR, FURO = ("entrada", "corpo", "gaiola", "janelas", "obturador", "furo")
NA_GALERIA = CORPO, GAIOLA           # as duas paredes entre as quais o escoamento dá a volta: as da fórmula empírica (core/dnv/componentes/choke_galeria.py)
RENTE = 1.0e-7                       # quanto um canto de uma face pode estar fora da parede dela, em partes do raio do corpo


@dataclass(frozen=True)
class Pedaco:
    parte: str
    longe: Callable[[np.ndarray], np.ndarray]        # a distância de pontos (…, 3) à parede [m]


def no_bocal(x: np.ndarray, m: Medidas, fileira: int, qual: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(a distância ao eixo da gaiola na direção da janela, o lado, a altura) de cada ponto, a partir do meio dela."""
    c, s = math.cos(m.janelas[qual]), math.sin(m.janelas[qual])
    return -c * x[..., 0] + s * x[..., 1], s * x[..., 0] + c * x[..., 1], x[..., 2] - m.fileiras[fileira]


def _fora_de(x: np.ndarray, de: float, ate: float) -> np.ndarray:
    """Quanto cada valor passa do intervalo."""
    return np.maximum(np.maximum(de - x, x - ate), 0.0)


def pedacos(m: Medidas) -> list[Pedaco]:
    r_furo, r_gaiola, r_corpo, teto = m.raio_furo, m.raio_gaiola, m.raio_corpo, m.altura / 2.0

    def raio(x: np.ndarray) -> np.ndarray:
        return np.hypot(x[..., 0], x[..., 1])

    def plano(z: float, de: float, ate: float) -> Callable[[np.ndarray], np.ndarray]:
        return lambda x: np.abs(x[..., 2] - z) + _fora_de(raio(x), de, ate)

    def cilindro(r: float, de: float, ate: float) -> Callable[[np.ndarray], np.ndarray]:
        return lambda x: np.abs(raio(x) - r) + _fora_de(x[..., 2], de, ate)

    def linha(x: np.ndarray) -> np.ndarray:
        return np.abs(np.hypot(x[..., 1], x[..., 2]) - m.d / 2.0) + np.maximum(x[..., 0], 0.0) + _fora_de(raio(x), r_corpo, math.inf)

    def janela(fileira: int, qual: int) -> Callable[[np.ndarray], np.ndarray]:
        def longe(x: np.ndarray) -> np.ndarray:
            fora, lado, alto = no_bocal(x, m, fileira, qual)
            return np.abs(np.hypot(lado, alto) - m.raio_janela) + _fora_de(fora, 0.0, math.inf) + _fora_de(raio(x), r_furo, r_gaiola)
        return longe

    return [Pedaco(ENTRADA, linha), Pedaco(CORPO, cilindro(r_corpo, m.piso, teto)), Pedaco(CORPO, plano(m.piso, r_gaiola, r_corpo)),
            Pedaco(CORPO, plano(teto, r_gaiola, r_corpo)), Pedaco(GAIOLA, cilindro(r_gaiola, m.piso, teto)),
            Pedaco(FURO, cilindro(r_furo, m.fim_do_furo, m.obturador)), Pedaco(OBTURADOR, plano(m.obturador, 0.0, r_furo)),
            Pedaco(OBTURADOR, cilindro(r_furo, m.obturador, teto)),
            *(Pedaco(JANELAS, janela(f, k)) for f in range(m.n_fileiras) for k in range(m.n_janelas))]


def de_quem(m: Medidas, cantos: np.ndarray) -> np.ndarray:
    """O pedaço, na ordem de `pedacos`, de cada face (n, 4, 3): aquele em que os quatro cantos dela estão. ValueError quando uma não está em nenhum."""
    melhor, qual = np.full(len(cantos), np.inf), np.empty(len(cantos), dtype=np.int64)
    for i, pedaco in enumerate(pedacos(m)):
        longe = pedaco.longe(cantos).max(axis=1)
        perto = longe < melhor
        melhor[perto], qual[perto] = longe[perto], i
    if np.any(melhor > RENTE * m.raio_corpo):
        raise ValueError(f"uma face a {melhor.max()} m da parede mais perto")
    return qual


def distancia(m: Medidas, x: np.ndarray, pedaco: int) -> np.ndarray:
    return pedacos(m)[pedaco].longe(x)
