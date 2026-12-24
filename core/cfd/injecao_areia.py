"""DE ONDE CADA GRÃO PARTE: a posição e a velocidade na entrada do domínio, e o diâmetro.

A AREIA ENTRA COM O FLUIDO: a mesma concentração em toda a seção, e portanto mais partículas onde passa mais fluido. A chance de uma
partícula sair de uma face da entrada é a parte da vazão que passa por ela, e dentro da face o lugar é uniforme na área. Ela parte com a
velocidade do fluido na célula dessa face; o comprimento a montante dá a ela o caminho para achar a dela (core/cfd/comprimentos.py). A
velocidade do fluido na entrada já é a do escoamento desenvolvido: a entrada é reciclada.

OS DIÂMETROS seguem a distribuição normal em volta do d50 (a referência de cálculo, C.8), com o desvio padrão pedido. Toda partícula leva a
mesma MASSA de areia, seja qual for o diâmetro: a metade da massa está de cada lado do d50, que é o que ele quer dizer numa análise
granulométrica. A massa de cada uma é a da areia dividida pelo número de partículas, e a erosão por tonelada não depende dela.

A SEQUÊNCIA. Os quatro números de cada partícula (a face, dois para o lugar nela, o diâmetro) não são sorteados: são os da sequência de
Halton (1960), que se espalha por igual em vez de deixar buracos e montes. O termo k escreve-se numa base, e os algarismos dele, ao contrário e
depois da vírgula, são o número: na base 2, k = 6 = 110 dá 0.011 = 3/8. Cada um dos quatro tem uma base, as quatro primeiras primas.
Qualquer começo dela já está bem espalhado: as primeiras metades servem ao estudo do número de partículas (core/cfd/estudo_particulas.py),
e uma rodada nova continua a sequência de onde a anterior parou. O erro estatístico, calculado como se fossem sorteadas, fica por cima do
verdadeiro. A turbulência e os ricochetes do caminho, esses sim, são sorteados (core/cfd/sorteio.py).
"""
from __future__ import annotations

from dataclasses import dataclass
from statistics import NormalDist

import numpy as np

from core.cfd import secao_malha
from core.cfd.malha_bloco import Malha, centro_e_area

BASES = (2, 3, 5, 7)         # da face, dos dois números do lugar nela e do diâmetro
PARA_DENTRO = 1.0e-3        # quanto o grão parte para dentro da primeira célula, em partes do comprimento dela
MAXIMO_SIGMA = 6.0          # nenhum diâmetro fica mais longe do d50: na normal, seriam dois em um bilhão


@dataclass(frozen=True)
class Graos:
    """Os que partem, um por linha, na ordem da sequência."""

    numero: np.ndarray          # o termo da sequência que o lançou, contado de 1
    celula: np.ndarray          # a célula em que ele parte, na ordem de core/cfd/tetraedros.py
    posicao: np.ndarray         # (n, 3) [m]
    velocidade: np.ndarray      # (n, 3) [m/s]
    diametro: np.ndarray        # (n,) [m]

    def __len__(self) -> int:
        return len(self.numero)

    def parte(self, quais: slice) -> Graos:
        return Graos(*(getattr(self, campo)[quais] for campo in Graos.__dataclass_fields__))


def sequencia(primeira: int, n: int) -> np.ndarray:
    """Os termos `primeira` a `primeira` + n − 1 (contados de 1) da sequência de Halton: (n, 4), entre 0 e 1 sem as pontas."""
    saida = np.zeros((n, len(BASES)))
    for j, base in enumerate(BASES):
        k, casa = np.arange(primeira, primeira + n, dtype=np.int64), 1.0
        while k.any():
            casa /= base
            saida[:, j] += casa * (k % base)
            k //= base
    return saida


def diametros(u: np.ndarray, d50: float, espalhamento: float) -> np.ndarray:
    """O diâmetro que tem a fração `u` da massa abaixo dele [m]. `espalhamento`: σ/d50."""
    if espalhamento == 0.0:
        return np.full(len(u), d50)
    normal = NormalDist(d50, espalhamento * d50)
    menor = NormalDist().cdf(-MAXIMO_SIGMA)
    return np.array([normal.inv_cdf(float(x)) for x in np.clip(u, menor, 1.0 - menor)])


def partir(malha: Malha, velocidade: np.ndarray, primeira: int, n: int, d50: float, espalhamento: float) -> Graos:
    """`velocidade`: a do fluido em cada célula da primeira camada, na ordem de secao_malha.quadrilateros (células da seção, 3) [m/s].
    `primeira`: o termo da sequência da primeira partícula, contado de 1. ValueError quando não entra fluido."""
    entrada = malha.tubos[0]
    antes, depois = entrada.secoes(slice(0, 2))
    q = secao_malha.quadrilateros(malha.secao)
    _centros, areas = centro_e_area(antes[q])
    vazao = np.maximum((areas * velocidade).sum(axis=1), 0.0)
    total = vazao.sum()
    if not total > 0.0:
        raise ValueError("não entra fluido pela entrada")
    ate = np.cumsum(vazao) / total
    u = sequencia(primeira, n)
    face = np.minimum(np.searchsorted(ate, u[:, 0], side="right"), np.flatnonzero(vazao)[-1])
    resto = (u[:, 0] - (ate[face] - vazao[face] / total)) * total / vazao[face]         # uniforme em [0, 1) dentro da face
    # a face são dois triângulos: (0, 1, 2) e (0, 2, 3)
    p0, p1, p2, p3 = antes[q].transpose(1, 0, 2)
    parte, outra = (np.linalg.norm(np.cross(x - p0, y - p0), axis=1) for x, y in ((p1, p2), (p2, p3)))
    no_primeiro = resto < (parte / (parte + outra))[face]
    b, c = np.where(no_primeiro, 1, 2), np.where(no_primeiro, 2, 3)
    raiz, w = np.sqrt(u[:, 1])[:, None], u[:, 2][:, None]
    vertices = [q[face, 0], q[face, b], q[face, c]]

    def no_lugar(pontos: np.ndarray) -> np.ndarray:
        a, d, e = (pontos[v] for v in vertices)
        return (1.0 - raiz) * a + raiz * (1.0 - w) * d + raiz * w * e

    posicao = (1.0 - PARA_DENTRO) * no_lugar(antes) + PARA_DENTRO * no_lugar(depois)
    # as células da primeira camada são as primeiras da malha, na ordem da seção
    return Graos(np.arange(primeira, primeira + n), face, posicao, velocidade[face], diametros(u[:, 3], d50, espalhamento))
