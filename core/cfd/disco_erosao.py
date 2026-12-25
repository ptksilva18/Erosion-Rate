"""A EROSÃO MEDIDA NUM DISCO da parede, e não numa face da malha.

A erosão numa face é a dos choques que caem nela: com faces menores ela é de menos choques, e o maior valor da parede cresce sem parar com
o refino, por acaso. A referência de cálculo (C.10) pede para olhar um ponto quente numa extensão de pelo menos 10 % da medida que governa
(o diâmetro interno). Aqui, a erosão num ponto da parede é a média no disco de diâmetro `disco_d`·D em volta dele:
    Ē(x) = Σ_{|x_i − x| ≤ r} w_i / A(x),    A(x) = ∫_{|y − x| ≤ r} dA(y)
com w_i a de cada choque (core/cfd/erosao_impacto.py), no lugar exato em que ele caiu, e A a área da parede dentro do disco (numa parede
curva ou perto de uma quina ela não é π·r²). A conta não depende de como as faces cortam a parede. Os x são os centros das faces.

A ÁREA soma pedaços das faces com o lado de no máximo r/PEDACOS. Um pedaço de lado l com o centro à distância q do centro do disco conta
pela parte 1/2 + (r² − q²)/(2·r·l), de zero a um: o que está inteiro dentro conta inteiro, e o que a borda corta, em proporção. Escrita em
q², a rampa é simétrica na área, e num plano a soma dá π·r² sem viés, a menos de 0.3 % (medido: BUGS.md §43).

O ERRO ESTATÍSTICO vem de cada partícula, com todos os choques dela no disco: X_p = Σ w_i/A dos da partícula p, zero nas que não passaram por
ele. A erosão é a soma dos X_p, e o desvio padrão dela, o de N partículas independentes:
    s = √(Σ X_p² − (Σ X_p)²/N)
"""
from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

import numpy as np

from core.cfd.superficie import Superficie

PEDACOS = 8                   # quantos pedaços de face cabem, pelo menos, no raio do disco
BLOCO = 2_000                 # os centros que se resolvem de cada vez: a memória fica a mesma numa parede de qualquer tamanho
PEDACOS_MAXIMO, LOTE = 5_000_000, 20_000      # idem com os pedaços: acima de tantos, os das faces de perto de cada lote de centros


@dataclass(frozen=True)
class NoDisco:
    faces: np.ndarray             # as da lista da superfície que são centros
    erosao: np.ndarray            # [m/kg]
    choques: np.ndarray           # quantos caíram no disco


# ---- quem está perto de quem -------------------------------------------------------------------------------------------------
class Grade:
    """Os `pontos` em cubos de lado `alcance`, para achar os que estão a até essa distância de um centro sem olhar todos."""

    def __init__(self, pontos: np.ndarray, alcance: float) -> None:
        self.pontos, self.alcance = pontos, alcance
        self.origem = pontos.min(axis=0) - 2.0 * alcance
        self.n = np.floor((pontos.max(axis=0) - self.origem) / alcance).astype(np.int64) + 3
        chaves = self._chave(np.floor((pontos - self.origem) / alcance).astype(np.int64))
        self.ordem = np.argsort(chaves, kind="stable")
        self.chaves = chaves[self.ordem]

    def _chave(self, cubo: np.ndarray) -> np.ndarray:
        return (cubo[..., 0] * self.n[1] + cubo[..., 1]) * self.n[2] + cubo[..., 2]

    def perto(self, centros: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """(o centro, o ponto, a distância) de cada par a até `alcance`."""
        cubos = np.floor((centros - self.origem) / self.alcance).astype(np.int64)
        dentro = np.flatnonzero(np.all((cubos >= 1) & (cubos < self.n - 1), axis=1))       # os outros não têm ponto nenhum por perto
        quais_centros, quais_pontos = [], []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                fila = cubos[dentro] + np.array([dx, dy, 0])
                a = np.searchsorted(self.chaves, self._chave(fila) - 1, side="left")        # os três cubos seguidos em z
                b = np.searchsorted(self.chaves, self._chave(fila) + 1, side="right")
                quantos = b - a
                quais_centros.append(np.repeat(dentro, quantos))
                no_grupo = np.arange(quantos.sum()) - np.repeat(np.cumsum(quantos) - quantos, quantos)
                quais_pontos.append(self.ordem[np.repeat(a, quantos) + no_grupo])
        i, j = np.concatenate(quais_centros), np.concatenate(quais_pontos)
        distancia = np.linalg.norm(centros[i] - self.pontos[j], axis=1)
        vale = distancia <= self.alcance
        return i[vale], j[vale], distancia[vale]


def _blocos(n: int) -> Iterator[slice]:
    return (slice(a, min(a + BLOCO, n)) for a in range(0, n, BLOCO))


# ---- a área da parede num disco --------------------------------------------------------------------------------------------------
def _pedacos(superficie: Superficie, quais: np.ndarray, lado: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """As faces `quais` em pedaços de lado até `lado`: (o centro, a área, o lado) de cada um."""
    p = superficie.cantos[quais]
    maior = [np.maximum(*(np.linalg.norm(p[:, b] - p[:, a], axis=1) for a, b in pares)) for pares in (((0, 1), (3, 2)), ((0, 3), (1, 2)))]
    partes = np.column_stack([np.maximum(np.ceil(m / lado), 1.0).astype(np.int64) for m in maior])
    centros, areas = [], []
    for nu, nv in np.unique(partes, axis=0).tolist():
        faces = np.flatnonzero((partes[:, 0] == nu) & (partes[:, 1] == nv))
        u, v = np.meshgrid((np.arange(nu) + 0.5) / nu, (np.arange(nv) + 0.5) / nv, indexing="ij")
        u, v = u.reshape(1, -1, 1), v.reshape(1, -1, 1)
        a, b, c, d = p[faces].transpose(1, 0, 2)[:, :, None, :]
        em_u = (1.0 - v) * (b - a) + v * (c - d)
        em_v = (1.0 - u) * (d - a) + u * (c - b)
        area = np.linalg.norm(np.cross(em_u, em_v), axis=2)
        area *= superficie.areas[quais[faces]][:, None] / area.sum(axis=1, keepdims=True)
        centros.append(((1.0 - u) * ((1.0 - v) * a + v * d) + u * ((1.0 - v) * b + v * c)).reshape(-1, 3))
        areas.append(area.reshape(-1))
    area = np.concatenate(areas)
    return np.concatenate(centros), area, np.sqrt(area)


def areas(superficie: Superficie, centros: np.ndarray, raio: float) -> np.ndarray:
    """A área da parede a até `raio` de cada centro [m²]. Numa parede com muitos pedaços os centros vão em lotes, cada um só com as faces de perto dele."""
    muitos = float(superficie.areas.sum()) * (PEDACOS / raio) ** 2 > PEDACOS_MAXIMO
    lote = LOTE if muitos else max(len(centros), 1)
    return np.concatenate([_areas(superficie, centros[a:a + lote], raio) for a in range(0, max(len(centros), 1), lote)])


def _areas(superficie: Superficie, centros: np.ndarray, raio: float) -> np.ndarray:
    lado = raio / PEDACOS
    alcance = raio + lado
    perto = np.flatnonzero(np.any(_perto_da_caixa(superficie.cantos, centros, alcance), axis=1))
    pontos, area, lados = _pedacos(superficie, perto, lado)
    grade, saida = Grade(pontos, alcance), np.zeros(len(centros))
    for bloco in _blocos(len(centros)):
        i, j, distancia = grade.perto(centros[bloco])
        dentro = np.clip(0.5 + (raio * raio - distancia * distancia) / (2.0 * raio * lados[j]), 0.0, 1.0)
        saida[bloco] = np.bincount(i, area[j] * dentro, minlength=bloco.stop - bloco.start)
    return saida


def _perto_da_caixa(cantos: np.ndarray, centros: np.ndarray, folga: float) -> np.ndarray:
    """(faces, 1): se a caixa da face encosta na dos centros, com `folga` em volta. Uma face muito maior que o disco conta também."""
    a, b = cantos.min(axis=1), cantos.max(axis=1)
    return np.all((a <= centros.max(axis=0) + folga) & (b >= centros.min(axis=0) - folga), axis=1, keepdims=True)


# ---- a erosão ---------------------------------------------------------------------------------------------------------------------------
def medir(centros: np.ndarray, faces: np.ndarray, area: np.ndarray, raio: float, posicao: np.ndarray, w: np.ndarray) -> NoDisco:
    """`area`: a de `areas`, a mesma para qualquer conjunto de choques; `posicao` e `w`: os lugares dos choques e o que cada um tira."""
    soma, choques = np.zeros(len(centros)), np.zeros(len(centros), dtype=np.int64)
    if len(posicao):
        grade = Grade(posicao, raio)
        for bloco in _blocos(len(centros)):
            i, j, _distancia = grade.perto(centros[bloco])
            soma[bloco] = np.bincount(i, w[j], minlength=bloco.stop - bloco.start)
            choques[bloco] = np.bincount(i, minlength=bloco.stop - bloco.start)
    return NoDisco(faces, soma / area, choques)


def desvio(particula: np.ndarray, x: np.ndarray, lancadas: int) -> float:
    """O desvio padrão da soma dos `x`, os dos choques de um disco, de `lancadas` partículas (o docstring do módulo)."""
    _quais, de_quem = np.unique(particula, return_inverse=True)
    por_particula = np.bincount(de_quem, x)
    return float(np.sqrt(max((por_particula ** 2).sum() - por_particula.sum() ** 2 / lancadas, 0.0)))
