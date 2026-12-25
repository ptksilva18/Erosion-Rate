"""OS DISCOS: como as linhas da malha enchem um círculo cujo contorno é o de um quadrado de n × n células da galeria (core/cfd/choke/linhas.py) — uma janela da
gaiola ou a boca da entrada. É a seção em «O» dos tubos (core/cfd/secao_malha.py), com as camadas junto da parede e um núcleo de n × n, com os pontos
arrumados como a galeria os vê: (p, q), de 0 a n, com p para o lado em que θ cresce e q para +Z
(core/cfd/guarnicao.py).

O NÚCLEO é mais largo que o dos tubos (`canto`): ali as linhas entram na galeria, e um núcleo estreito as inclinaria demais.

UMA JANELA CORTADA PELO OBTURADOR tem a borda dele numa linha da malha, reta, de um lado ao outro do círculo (`com_corda`). As linhas abaixo e acima dela
repartem o que sobra: no contorno, cada um dos dois arcos em partes iguais; no núcleo, cada um dos dois lados pela interpolação transfinita. Na metade da
gaiola que dá para a galeria o disco é o inteiro, e de um ao outro as linhas passam aos poucos na espessura dela.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from core.cfd import secao_malha
from core.cfd.secao_malha import Secao


@dataclass(frozen=True)
class Disco:
    aneis: np.ndarray               # (camadas + 1, n + 1, n + 1, 2) [m]: no contorno do quadrado, os pontos dos anéis, da parede ao núcleo; nan dentro dele
    nucleo: np.ndarray              # (n + 1, n + 1, 2) [m]: o núcleo, com a borda, que é o último anel

    @property
    def n(self) -> int:
        return self.nucleo.shape[0] - 1

    @property
    def camadas(self) -> int:
        """As células da parede ao núcleo."""
        return len(self.aneis) - 1

    @property
    def cheios(self) -> np.ndarray:
        """(camadas + 1, n + 1, n + 1, 2): os anéis, com o núcleo dentro deles."""
        return np.where(np.isnan(self.aneis), self.nucleo, self.aneis)


def contorno(n: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(p, q, o ângulo) dos 4·n pontos do contorno do quadrado, na ordem dos raios da seção: j = 0 no meio do lado p = n, no sentido de p para q."""
    j = np.arange(4 * n)
    lado, r = np.divmod(j + n // 2, n)
    lado %= 4
    p = np.choose(lado, [np.full_like(r, n), n - r, np.zeros_like(r), r])
    q = np.choose(lado, [r, np.full_like(r, n), n - r, np.zeros_like(r)])
    return p, q, 2.0 * np.pi * j / (4 * n)


def preencher(x: np.ndarray) -> None:
    """Põe no interior de x[0 … a, 0 … b, …] a interpolação transfinita do contorno dele (Gordon e Hall, 1973)."""
    a, b, resto = x.shape[0] - 1, x.shape[1] - 1, [1] * (x.ndim - 2)
    u = (np.arange(a + 1) / a).reshape(-1, 1, *resto)
    v = (np.arange(b + 1) / b).reshape(1, -1, *resto)
    dentro = ((1.0 - u) * x[:1] + u * x[-1:] + (1.0 - v) * x[:, :1] + v * x[:, -1:]
              - (1.0 - u) * (1.0 - v) * x[0, 0] - u * (1.0 - v) * x[-1, 0] - (1.0 - u) * v * x[0, -1] - u * v * x[-1, -1])
    x[1:-1, 1:-1] = dentro[1:-1, 1:-1]


def plano(secao: Secao, raio: float, canto: float = secao_malha.CANTO, meio_angulo: float = secao_malha.MEIO_ANGULO_LADO) -> np.ndarray:
    """(pontos da seção, 2) [m]: os de core/cfd/secao_malha.py num círculo de `raio`, na numeração dela."""
    f = secao_malha.forma(secao, canto, meio_angulo)
    fundo = secao_malha.profundidades(secao.h1, secao.crescimento, secao.n_camadas)
    camadas = ((raio - fundo)[:, None, None] * f.direcoes[None]).reshape(-1, 2)
    return np.concatenate([camadas, secao_malha.pontos_de_dentro(secao, f, raio - fundo[-1])])


def arrumar(secao: Secao, pontos: np.ndarray) -> Disco:
    """Os pontos de uma seção, na numeração dela, como um disco."""
    n = secao.n_lado
    p, q, _angulo = contorno(n)
    aneis = np.full((secao.n_aneis, n + 1, n + 1, 2), np.nan)
    aneis[:, p, q] = pontos[:secao.n_aneis * secao.n_volta].reshape(secao.n_aneis, secao.n_volta, 2)
    return Disco(aneis, pontos[secao_malha.pontos_do_nucleo(secao)])


# ---- o obturador no meio de uma janela -------------------------------------------------------------------------------------------------------
def linha_da_corda(n: int, corda: float) -> int:
    """O q da linha que fica na corda, de 1 a n − 1: o que deixa os dois arcos do contorno com faces do mesmo tamanho, ou o mais perto disso. `corda`: em raios."""
    return min(max(round(n / 2.0 + math.asin(corda) * 2.0 * n / math.pi), 1), n - 1)


def angulos_com_corda(n: int, corda: float) -> np.ndarray:
    """O ângulo de cada ponto do contorno, com os dois da linha da corda nela."""
    p, q, _uniforme = contorno(n)
    k, meio = linha_da_corda(n, corda), math.asin(corda)
    em_cima, embaixo = 3 * n - 2 * k, n + 2 * k                       # as faces do arco acima da corda, e as do de baixo
    j = (np.arange(4 * n) - (k - n // 2)) % (4 * n)                  # contadas da ponta direita da corda
    saida = np.where(j <= em_cima, meio + j * (math.pi - 2.0 * meio) / em_cima,
                     math.pi - meio + (j - em_cima) * (math.pi + 2.0 * meio) / embaixo)
    if not (q[j == 0][0] == q[j == em_cima][0] == k and p[j == 0][0] == n and p[j == em_cima][0] == 0):
        raise AssertionError("a corda fora da linha dela")
    return saida


def com_corda(disco: Disco, raio: float, corda: float) -> Disco:
    """O disco com a linha q = `linha_da_corda` na altura `corda` (em raios), reta.

    No contorno do quadrado, cada ponto do núcleo guarda, do ponto do círculo no mesmo raio, a parte dele em cada direção: contada do eixo de lado, e da corda
    em altura. Os anéis entre os dois guardam a parte do caminho e o desvio da reta, que some na linha da corda."""
    n, k, altura = disco.n, linha_da_corda(disco.n, corda), corda * raio
    p, q, uniforme = contorno(n)
    angulo = angulos_com_corda(n, corda)
    antes, circulo = np.stack([np.cos(uniforme), np.sin(uniforme)], axis=1) * raio, np.stack([np.cos(angulo), np.sin(angulo)], axis=1) * raio
    borda = disco.aneis[-1, p, q]
    parte = np.empty_like(antes)
    for eixo in range(2):                                            # no meio de um lado a parte da outra direção é 0/0: fica a dos dois lados dele
        no_meio = np.abs(antes[:, eixo]) < 1.0e-9 * raio
        parte[~no_meio, eixo] = borda[~no_meio, eixo] / antes[~no_meio, eixo]
        quais = np.flatnonzero(no_meio)
        parte[quais, eixo] = (parte[(quais - 1) % (4 * n), eixo] + parte[(quais + 1) % (4 * n), eixo]) / 2.0
    nova = np.stack([circulo[:, 0] * parte[:, 0], altura + (circulo[:, 1] - altura) * parte[:, 1]], axis=1)
    na_corda = q == k
    na_corda &= (p == 0) | (p == n)
    circulo[na_corda, 1] = nova[na_corda, 1] = altura
    aneis = np.full_like(disco.aneis, np.nan)
    caminho = np.linalg.norm(disco.aneis[:, p, q] - antes, axis=2) / np.linalg.norm(borda - antes, axis=1)
    desvio = disco.aneis[:, p, q] - (antes + caminho[..., None] * (borda - antes))
    longe = np.abs(np.arange(4 * n)[:, None] - np.flatnonzero(na_corda)[None])
    peso = np.minimum(np.minimum(longe, 4 * n - longe).min(axis=1) / 2.0, 1.0)
    aneis[:, p, q] = circulo + caminho[..., None] * (nova - circulo) + peso[:, None] * desvio
    nucleo = np.full_like(disco.nucleo, np.nan)
    nucleo[p, q] = aneis[-1, p, q]
    de, ate = nucleo[0, k], nucleo[n, k]
    ao_longo = (nucleo[:, 0] + nucleo[:, n]) / 2.0                   # os pontos da corda no núcleo repartem-na como os dos lados de cima e de baixo
    t = (ao_longo[:, 0] - ao_longo[0, 0]) / (ao_longo[-1, 0] - ao_longo[0, 0])
    nucleo[:, k] = de + t[:, None] * (ate - de)
    preencher(nucleo[:, :k + 1])
    preencher(nucleo[:, k:])
    return Disco(aneis, nucleo)


def andam(de: Disco, ate: Disco) -> np.ndarray:
    """(4n,): quanto cada ponto da parede anda pelo círculo dela, de um disco ao outro [rad]."""
    p, q, _uniforme = contorno(de.n)
    um, outro = (np.arctan2(d.aneis[0, p, q, 1], d.aneis[0, p, q, 0]) for d in (de, ate))
    return (outro - um + math.pi) % (2.0 * math.pi) - math.pi


def no_caminho(de: Disco, ate: Disco, raio: float, quanto: float) -> Disco:
    """O disco que fica entre os dois."""
    x = entre_discos(de, ate, raio, np.array([quanto]))[..., 0, :]
    return Disco(np.where(np.isnan(de.aneis), np.nan, x), x[-1])


def entre_discos(de: Disco, ate: Disco, raio: float, quanto: np.ndarray) -> np.ndarray:
    """(camadas + 1, n + 1, n + 1, len(quanto), 2): os pontos dos dois, com `quanto` de 0 no primeiro a 1 no segundo. Os da parede andam pelo círculo dela, e
    levam com eles os das camadas, cada vez menos até o núcleo."""
    x = de.cheios[..., None, :] + (ate.cheios - de.cheios)[..., None, :] * quanto[:, None]
    p, q, _uniforme = contorno(de.n)
    angulo = np.arctan2(de.aneis[0, p, q, 1], de.aneis[0, p, q, 0])[:, None] + andam(de, ate)[:, None] * quanto
    dos_aneis = x[:, p, q]                                           # (camadas + 1, 4n, len(quanto), 2)
    desvio = raio * np.stack([np.cos(angulo), np.sin(angulo)], axis=-1) - dos_aneis[0]
    longe = np.linalg.norm(dos_aneis - dos_aneis[:1], axis=-1)
    x[:, p, q] = dos_aneis + (1.0 - longe / longe[-1:])[..., None] * desvio
    return x


def canto_de_baixo(n: int) -> int:
    """O lugar no contorno do canto (p, q) = (n, 0)."""
    return 4 * n - n // 2
