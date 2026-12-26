"""A FORMA DE CADA PEÇA ENROLADA (um fio, um perfil, uma fita, a tira da carcaça) no corte normal a ela, e o que ela dá em cada corte do duto. Só
desenho: nada daqui entra numa conta.

No corte normal, x corre na perpendicular à peça, com o sentido do escoamento, e y do furo para fora, a partir da face de dentro da camada [mm]. A
peça são duas linhas de pontos, uma de cada lado dela (`Forma`). As outras da camada são cópias dela, a um vão umas das outras.

Desenrolada a camada no diâmetro médio, com s em volta do duto e z ao longo dele, a peça que faz o ângulo φ com o eixo e gira para o lado σ (+1 à
direita) tem
    x = z·sen φ − σ·s·cos φ
e daí, com r_m o raio médio,
    no corte por um plano com o eixo do duto (s = 0)       z = x/sen φ
    no corte por um plano normal ao eixo (z constante)     s/r_m = σ·(z·sen φ − x)/(r_m·cos φ)
O ângulo é o do meio da camada em toda a espessura dela.

AS FORMAS: a do fio e a do perfil retangular é um retângulo; a do perfil em Z, a alma com uma aba de cada lado, de comprimento igual ao trespasse; a
da fita, uma faixa que sobe por cima das vizinhas em degraus, um para cada volta que ela cobre. Os cantos saem vivos. De um perfil em C ou em T a
camada não tem as medidas da forma: no lugar dele fica o vão que ele ocupa (`so_o_vao`).
"""
from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from core.geometria.camadas import helice, tira
from core.geometria.camadas.dados import ALMA, RETANGULAR, Z, Fios, Fitas, Perfis, Tira
from core.geometria.camadas.medidas import Helice, Medida
from core.geometria.camadas.tira import RENTE

PASSO_DA_VOLTA = math.radians(5.0)     # o de uma linha que dá a volta no duto


@dataclass(frozen=True)
class Forma:
    """`um` e `outro`: (n, 2) cada, ponto com ponto; entre os dois está o material."""

    helice: Helice
    um: np.ndarray
    outro: np.ndarray

    @property
    def contorno(self) -> np.ndarray:
        """(2n, 2): o polígono, sem repetir o primeiro ponto."""
        return np.concatenate([self.um, self.outro[::-1]])


def _de_faixa(x: list[float], cima: list[float], baixo: list[float]) -> tuple[np.ndarray, np.ndarray]:
    return np.column_stack([x, cima]), np.column_stack([x, baixo])


def _em_z(h: Helice, dados: Perfis, espessura: float) -> tuple[np.ndarray, np.ndarray]:
    b, e, aba = h.largura, espessura, dados.aba
    trespasse = b + dados.folga - h.vao
    return _de_faixa([0.0, trespasse, trespasse, b - trespasse, b - trespasse, b], [e, e, e, e, aba, aba], [e - aba, e - aba, 0.0, 0.0, 0.0, 0.0])


def _fita(h: Helice, y: float, altura: float) -> tuple[np.ndarray, np.ndarray]:
    """A de um ply que vai de `y` a `y + altura`. As voltas empilhadas repartem-no por igual; um degrau desce ao longo da espessura de uma, ou de meio vão."""
    b, v = h.largura, h.vao
    niveis = max(1, math.ceil(b / v * (1.0 - RENTE)))
    cada = altura / niveis
    desce = min(cada, v / 2.0, b - (niveis - 1) * v if niveis > 1 else b)
    x, embaixo = [0.0], [(niveis - 1) * cada]
    for m in range(niveis - 1, 0, -1):
        x += [b - m * v, min(b - m * v + desce, b)]
        embaixo += [m * cada, (m - 1) * cada]
    baixo = y + np.array([*embaixo, 0.0])
    return _de_faixa([*x, b], (baixo + cada).tolist(), baixo.tolist())


def so_o_vao(medida: Medida) -> bool:
    return isinstance(medida.dados, Perfis) and medida.dados.perfil not in (RETANGULAR, Z)


def formas(medida: Medida) -> tuple[Forma, ...]:
    """Uma, ou uma por ply; vazia quando a camada não se enrola ou lhe falta algum dado."""
    if medida.faltam or not medida.helices:
        return ()
    h, dados, e = medida.helices[0], medida.dados, medida.espessura
    if isinstance(dados, Fitas):
        cada = e / len(medida.helices)
        return tuple(Forma(uma, *_fita(uma, j * cada, cada)) for j, uma in enumerate(medida.helices))
    if isinstance(dados, Tira):
        um, outro = tira.lados(medida.perfil, medida.escondido)
        if dados.frente == ALMA:                        # a tira ao contrário: a alma, e não o gancho, recebe o escoamento
            um, outro = outro * (-1.0, 1.0), um * (-1.0, 1.0)
        return (Forma(h, um, outro),)
    if isinstance(dados, Fios) or dados.perfil == RETANGULAR:
        return (Forma(h, *_de_faixa([0.0, h.largura], [e, e], [0.0, 0.0])),)
    if so_o_vao(medida):
        return (Forma(h, *_de_faixa([0.0, h.vao], [e, e], [0.0, 0.0])),)
    return (Forma(h, *_em_z(h, dados, e)),)


def molhada(medida: Medida) -> np.ndarray:
    """(n, 2): a linha da carcaça que o fluido molha, de uma tira à seguinte, no sentido em que a tira fica à esquerda de quem anda por ela."""
    linha = tira.molhado(medida.perfil)
    return linha[::-1] * (-1.0, 1.0) if medida.dados.frente == ALMA else linha


def _raio_do_giro(h: Helice) -> float:
    """r_m·cos φ: quanto de x corresponde a um radiano em volta do duto."""
    return h.d_medio / 2.0 * math.cos(math.radians(h.angulo))


def _sinal(h: Helice) -> float:
    return helice.sinal(h.sentido)


def refinar(h: Helice, passo: float, *linhas: np.ndarray) -> tuple[np.ndarray, ...]:
    """As mesmas linhas, ponto com ponto, com outros no meio onde uma delas dá mais de `passo` [rad] em volta do duto de um ponto ao seguinte."""
    maior = np.max([np.abs(np.diff(linha[:, 0])) for linha in linhas], axis=0) / _raio_do_giro(h)
    partes = np.maximum(1, np.ceil(maior / passo * (1.0 - RENTE))).astype(int)
    onde = np.concatenate([[0.0], *(i + np.arange(1, n + 1) / n for i, n in enumerate(partes.tolist()))])
    antes = np.arange(len(linhas[0]), dtype=float)
    return tuple(np.column_stack([np.interp(onde, antes, linha[:, j]) for j in (0, 1)]) for linha in linhas)


def refinada(f: Forma, passo: float = PASSO_DA_VOLTA) -> Forma:
    return Forma(f.helice, *refinar(f.helice, passo, f.um, f.outro))


def angulos(h: Helice, x: np.ndarray, z: np.ndarray | float) -> np.ndarray:
    """O ângulo em volta do eixo do duto [rad] dos pontos a `x` da peça no plano `z`, positivo no sentido dos ponteiros para quem olha para onde o
    escoamento vai."""
    return _sinal(h) * (z * math.sin(math.radians(h.angulo)) - x) / _raio_do_giro(h)


def no_corte_transversal(f: Forma, dentro: float) -> list[np.ndarray]:
    """O polígono de cada peça da camada, (n, 2) [mm], com o eixo do duto na origem, visto por quem olha para onde o escoamento vai. `dentro`: o
    diâmetro interno da camada."""
    cheia = refinada(f).contorno
    raio = dentro / 2.0 + cheia[:, 1]
    # no papel os ângulos crescem ao contrário dos ponteiros
    uma = -angulos(f.helice, cheia[:, 0], 0.0)
    cada = 2.0 * math.pi * np.arange(f.helice.n) / f.helice.n
    return [np.column_stack([raio * np.cos(uma + a), raio * np.sin(uma + a)]) for a in cada.tolist()]


def no_corte_longitudinal(f: Forma, dentro: float, comprimento: float) -> list[np.ndarray]:
    """Os polígonos entre z = 0 e `comprimento`, (n, 2) [mm]: z ao longo do duto e a distância ao eixo."""
    seno = math.sin(math.radians(f.helice.angulo))
    contorno = np.column_stack([f.contorno[:, 0] / seno, dentro / 2.0 + f.contorno[:, 1]])
    passo, menor, maior = f.helice.vao / seno, contorno[:, 0].min(), contorno[:, 0].max()
    copias = range(math.ceil(-maior / passo), math.floor((comprimento - menor) / passo) + 1)
    cortadas = (entre(contorno + (k * passo, 0.0), lambda p: p[:, 0], lambda p: comprimento - p[:, 0]) for k in copias)
    return [c for c in cortadas if len(c) > 2]


def entre(poligono: np.ndarray, *lados: Callable[[np.ndarray], np.ndarray]) -> np.ndarray:
    """A parte do polígono (n, d) em que nenhum dos `lados` é negativo: cada um diz a distância, com sinal, dos pontos a uma reta ou a um plano. Vazio
    quando não sobra nenhuma."""
    for lado in lados:
        fica = lado(poligono)
        saida: list[np.ndarray] = []
        for i in range(len(poligono)):
            j = (i + 1) % len(poligono)
            if fica[i] >= 0.0:
                saida.append(poligono[i])
            if fica[i] * fica[j] < 0.0:
                saida.append(poligono[i] + (poligono[j] - poligono[i]) * fica[i] / (fica[i] - fica[j]))
        poligono = np.array(saida).reshape(-1, poligono.shape[1])
    return poligono
