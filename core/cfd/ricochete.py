"""O RICOCHETE: com que velocidade o grão volta da parede. A parte da velocidade contra a parede volta multiplicada por e_n, e a ao longo dela
continua multiplicada por e_t. β é o ângulo entre o caminho do grão e a parede, medido no choque.

OS MODELOS
  CONSTANTE         e_n e e_t os mesmos em todo choque, os das entradas (a referência de cálculo, C.8).
  GRANT_TABAKOFF    Grant e Tabakoff (1975): e_n e e_t são sorteados em cada choque, de normais cuja média e cujo desvio padrão dependem de β.
                    Medidos com quartzo de cerca de 200 µm numa liga de alumínio, a uns 76 m/s. Os coeficientes são os de Tabakoff e Hamed
                    (1977, Eq. 3 a 6), com β em radianos:
                        média de e_n   0.993 − 1.76·β + 1.56·β² − 0.49·β³       desvio de e_n    2.15·β − 5.02·β² + 4.05·β³ − 1.085·β⁴
                        média de e_t   0.988 − 1.66·β + 2.11·β² − 0.67·β³       desvio de e_t   −0.0005 + 0.62·β − 0.535·β² + 0.089·β³
                    Muitas publicações trocam as duas direções. A certa é esta: num choque de frente (90°) a areia volta com um quinto da
                    velocidade, e não com toda.
  FORDER            Forder, Thew e Harrison (1998), areia em aço AISI 4130, sem sorteio:
                        e_n = 0.988 − 0.78·β + 0.19·β² − 0.024·β³ + 0.027·β⁴
                        e_t = 1 − 0.78·β + 0.84·β² − 0.21·β³ + 0.028·β⁴ − 0.022·β⁵

ABAIXO DE 15° Grant e Tabakoff não mediram, e a média de e_t que o polinômio dá em β = 0, 0.988, tiraria velocidade de um grão que só roça a
parede, em cada um dos milhares de toques dele. O atrito não faz isso: o que ele tira é proporcional à parte da velocidade contra a parede. Daí
para baixo a perda, 1 − e_t, vai então com tan β, a partir da de 15°.

NENHUM GRÃO SAI MAIS DEPRESSA DO QUE CHEGOU, nem atravessa a parede: um sorteio que dá isso se refaz.

A ASPEREZA DA PAREDE (Sommerfeld e Huber, 1999). O grão bate numa faceta inclinada, e não na parede média: a inclinação dela em cada direção,
ao longo do caminho e de través, é uma normal de desvio tan Δγ. As facetas viradas para o grão recebem mais choques, na razão da área que ele vê:
com p a inclinação ao longo do caminho, o peso é sen β − p·cos β, e zero para as que ele não vê. O ricochete é o do modelo, com o β da faceta. Um
grão que sairia contra a parede média bate de novo noutra faceta: sorteia-se outra. Eles mediram Δγ = 3.7° com quartzo de 100 µm em aço sem
acabamento, e 2.6° em aço polido. Os desvios de Grant e Tabakoff já trazem a aspereza da chapa em que mediram. O ângulo com que a erosão se
calcula continua o da parede média, o dos ensaios de erosão.

Nenhum coeficiente daqui se ajusta a um ensaio de erosão.
"""
from __future__ import annotations

import math

import numpy as np
from numpy.polynomial.polynomial import polyval

from core.cfd import sorteio

CONSTANTE, GRANT_TABAKOFF, FORDER = "constante", "grant_tabakoff", "forder"
MODELOS = (CONSTANTE, GRANT_TABAKOFF, FORDER)
MENOR_MEDIDO = math.radians(15.0)
TENTATIVAS = 100
_GT_N, _GT_T = (0.993, -1.76, 1.56, -0.49), (0.988, -1.66, 2.11, -0.67)
_GT_SN, _GT_ST = (0.0, 2.15, -5.02, 4.05, -1.085), (-0.0005, 0.62, -0.535, 0.089)
_F_N, _F_T = (0.988, -0.78, 0.19, -0.024, 0.027), (1.0, -0.78, 0.84, -0.21, 0.028, -0.022)


def medias(modelo: str, beta: np.ndarray, constantes: tuple[float, float]) -> tuple[np.ndarray, np.ndarray]:
    """As médias de (e_n, e_t) no ângulo `beta` [rad]. `constantes`: as das entradas, que só o modelo CONSTANTE usa."""
    if modelo == CONSTANTE:
        return np.full_like(beta, constantes[0]), np.full_like(beta, constantes[1])
    if modelo == FORDER:
        return polyval(beta, _F_N), polyval(beta, _F_T)
    perda = 1.0 - polyval(np.maximum(beta, MENOR_MEDIDO), _GT_T)
    return polyval(beta, _GT_N), 1.0 - perda * np.minimum(np.tan(np.minimum(beta, MENOR_MEDIDO)) / math.tan(MENOR_MEDIDO), 1.0)


def desvios(modelo: str, beta: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Os desvios padrão de (e_n, e_t)."""
    if modelo != GRANT_TABAKOFF:
        return np.zeros_like(beta), np.zeros_like(beta)
    return tuple(np.maximum(polyval(beta, c), 0.0) for c in (_GT_SN, _GT_ST))


def restituicoes(modelo: str, beta: np.ndarray, constantes: tuple[float, float], grao: np.ndarray,
                 vez: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(e_n, e_t) de cada choque. `grao` e `vez`: de quem é o sorteio, e o número do choque dele (core/cfd/sorteio.py)."""
    (e_n, e_t), sigmas = medias(modelo, beta, constantes), desvios(modelo, beta)
    if modelo != GRANT_TABAKOFF:
        return e_n, e_t
    media_n, media_t = e_n.copy(), e_t.copy()
    faltam = np.arange(len(beta))
    for tentativa in range(TENTATIVAS):
        z = sorteio.normais(sorteio.RICOCHETE, grao[faltam], vez[faltam], tentativa)
        n, t = (media[faltam] + sigma[faltam] * z[i] for i, (media, sigma) in enumerate(zip((media_n, media_t), sigmas)))
        serve = (n >= 0.0) & (t >= 0.0) & ((n * np.sin(beta[faltam])) ** 2 + (t * np.cos(beta[faltam])) ** 2 <= 1.0)
        e_n[faltam[serve]], e_t[faltam[serve]] = n[serve], t[serve]
        faltam = faltam[~serve]
        if not len(faltam):
            break
    return e_n, e_t


def voltar(modelo: str, velocidade: np.ndarray, normal: np.ndarray, constantes: tuple[float, float], aspereza: float, grao: np.ndarray,
           vez: np.ndarray) -> np.ndarray:
    """A velocidade depois do choque (n, 3). `normal`: a da parede, para fora do fluido, unitária; a `velocidade` vai contra ela. `aspereza`: Δγ
    [rad]."""
    if aspereza == 0.0:
        return _na_faceta(modelo, velocidade, normal, constantes, grao, vez)
    saida = np.empty_like(velocidade)
    faltam = np.arange(len(grao))
    for tentativa in range(TENTATIVAS):
        v, n, quem = velocidade[faltam], normal[faltam], grao[faltam]
        faceta, vista = _faceta(v, n, math.tan(aspereza), quem, vez[faltam], tentativa)
        volta = _na_faceta(modelo, v, faceta, constantes, quem, vez[faltam])
        serve = vista & ((volta * n).sum(axis=1) < 0.0)
        saida[faltam[serve]] = volta[serve]
        faltam = faltam[~serve]
        if not len(faltam):
            return saida
    saida[faltam] = _na_faceta(modelo, velocidade[faltam], normal[faltam], constantes, grao[faltam], vez[faltam])
    return saida


def _faceta(v: np.ndarray, normal: np.ndarray, desvio: float, grao: np.ndarray, vez: np.ndarray, tentativa: int) -> tuple[np.ndarray, np.ndarray]:
    """(a normal da faceta sorteada, se o sorteio vale). A densidade de p é a normal vezes a = tan β menos p. Sorteia-se da normal vezes a, ou, com
    a chance dela, da metade p < 0 da normal vezes −p, que é uma de Rayleigh; a primeira passa da pedida onde p > 0, e lá se recusa a sobra."""
    contra = (v * normal).sum(axis=1)
    ao_longo = v - contra[:, None] * normal
    modulo = np.linalg.norm(ao_longo, axis=1)
    # de frente não há direção ao longo da parede, e serve qualquer uma
    eixo = np.where((np.abs(normal[:, 0]) < 0.9)[:, None], (1.0, 0.0, 0.0), (0.0, 1.0, 0.0))
    ao_longo = np.where((modulo > 0.0)[:, None], ao_longo, np.cross(normal, eixo))
    ao_longo /= np.linalg.norm(ao_longo, axis=1, keepdims=True)
    z = sorteio.normais(sorteio.FACETA, grao, vez, tentativa)
    u = sorteio.uniformes(sorteio.ESCOLHA, grao, vez, tentativa)
    da_segunda = u[0] * (contra + desvio * modulo / math.sqrt(2.0 * math.pi)) > contra
    p = np.where(da_segunda, -desvio * np.sqrt(-2.0 * np.log(u[1])), desvio * z[0])
    vista = da_segunda | (u[2] * contra < contra - np.maximum(p, 0.0) * modulo)
    faceta = normal - p[:, None] * ao_longo - (desvio * z[1])[:, None] * np.cross(normal, ao_longo)
    return faceta / np.linalg.norm(faceta, axis=1, keepdims=True), vista


def _na_faceta(modelo: str, velocidade: np.ndarray, normal: np.ndarray, constantes: tuple[float, float], grao: np.ndarray,
               vez: np.ndarray) -> np.ndarray:
    contra = (velocidade * normal).sum(axis=1)
    ao_longo = velocidade - contra[:, None] * normal
    e_n, e_t = restituicoes(modelo, np.arctan2(contra, np.linalg.norm(ao_longo, axis=1)), constantes, grao, vez)
    return e_t[:, None] * ao_longo - (e_n * contra)[:, None] * normal
