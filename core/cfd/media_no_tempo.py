"""A MÉDIA DE UM SINAL que muda no tempo (a queda de pressão, a tensão no alvo) e o erro dela.

O COMEÇO NÃO CONTA. A conta no tempo parte do escoamento permanente e leva um tempo a esquecer-se dele. O corte é o que dá à média do resto o menor erro
padrão, contado de trás para a frente (a regra MSER; White, 1997): com N valores,
    corte = argmin_{i ≤ N/2} Σ_{j≥i} (x_j − x̄_i)²/(N − i)²,   x̄_i = a média de x_i, …, x_{N−1}
Tirar o começo aumenta o erro da média, porque sobram menos valores, e diminui o desvio deles enquanto ainda houver começo: o mínimo está onde ele
acaba. Procura-se só na primeira metade: perto do fim, poucos valores seguidos parecem-se sempre, e a conta escolheria um deles. Um mínimo no fim dela
diz que o sinal ainda não assentou, e a corrida tem de continuar.
Um sinal já parado que ainda deslize um nada também põe o mínimo no fim da primeira metade, sem que isso mude a média. O corte é então o primeiro lugar,
na primeira metade, depois do qual nenhum valor se afasta da média deles mais que `tolerado`, em partes dela: nenhum começo a pode errar mais do que isso.

O ERRO DA MÉDIA. Os valores seguidos parecem-se, e N deles valem por menos: com γ_k a covariância entre dois valores a k passos um do outro,
    var(x̄) = (γ_0/N)·τ,   τ = 1 + 2·Σ_k γ_k/γ_0
A soma até ao fim só junta ruído. Ela para pela regra de Geyer (1992): os pares γ_{2m} + γ_{2m+1} de um processo reversível são positivos e
decrescem, e a soma acaba no primeiro que não é positivo, com cada um limitado pelo de antes. Num sinal que oscila sempre do mesmo jeito a conta
dá um erro maior que o de verdade.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Media:
    corte: int                        # o primeiro valor que conta
    assentou: bool                    # se o corte está antes do fim da primeira metade
    media: float
    erro: float                       # um desvio padrão da média
    independentes: float              # por quantos valores independentes valem os que contam


def uniforme(tempo: np.ndarray, valores: np.ndarray, passo: float) -> np.ndarray:
    """Os valores médios em intervalos seguidos de duração `passo`, a partir do primeiro tempo: o passo do solver muda, e a conta da covariância pede
    um só. A média é a da linha quebrada que liga os valores."""
    acumulada = np.concatenate([[0.0], np.cumsum(np.diff(tempo) * (valores[1:] + valores[:-1]) / 2.0)])
    n = int((tempo[-1] - tempo[0]) / passo * (1.0 + 1.0e-12))
    fronteiras = tempo[0] + passo * np.arange(n + 1)
    lugar = np.clip(np.searchsorted(tempo, fronteiras, side="right") - 1, 0, len(tempo) - 2)
    dentro = fronteiras - tempo[lugar]
    inclinacao = (valores[lugar + 1] - valores[lugar]) / (tempo[lugar + 1] - tempo[lugar])
    return np.diff(acumulada[lugar] + dentro * (valores[lugar] + inclinacao * dentro / 2.0)) / passo


def corte(x: np.ndarray) -> int:
    """O começo do que conta (o docstring do módulo); N/2 quando o sinal não assentou."""
    n = len(x)
    centrado = x - x[-1]                                         # um sinal quase constante perderia os algarismos na subtração
    quantos = n - np.arange(n // 2 + 1)
    soma, quadrados = (np.cumsum(y[::-1])[::-1][:n // 2 + 1] for y in (centrado, centrado ** 2))
    return int(np.argmin(np.maximum(quadrados - soma ** 2 / quantos, 0.0) / quantos ** 2))


def parado(x: np.ndarray, tolerado: float) -> int:
    """O primeiro lugar da primeira metade depois do qual nenhum valor se afasta da média deles mais que `tolerado`, em partes dela; N/2 quando não há."""
    n = len(x)
    y = x[::-1]
    media = np.cumsum(y) / np.arange(1, n + 1)
    longe = np.maximum(np.maximum.accumulate(y) - media, media - np.minimum.accumulate(y))
    perto = np.flatnonzero((longe <= tolerado * np.abs(media))[::-1][:n // 2])
    return int(perto[0]) if len(perto) else n // 2


def memoria(x: np.ndarray) -> float:
    """τ: quantos valores seguidos valem por um independente; 1 num sinal constante."""
    n = len(x)
    y = x - x.mean()
    fourier = np.fft.rfft(y, 2 * n)
    covariancia = np.fft.irfft(fourier * np.conj(fourier), 2 * n)[:n] / n
    if covariancia[0] <= 0.0:
        return 1.0
    pares = covariancia[:n // 2 * 2].reshape(-1, 2).sum(axis=1) / covariancia[0]
    fim = np.flatnonzero(pares <= 0.0)
    pares = np.minimum.accumulate(pares[:fim[0]] if len(fim) else pares)
    return max(2.0 * float(pares.sum()) - 1.0, 1.0 / n)


def calcular(x: np.ndarray, tolerado: float = 0.0) -> Media:
    """`x`: valores a intervalos iguais, pelo menos quatro."""
    if len(x) < 4:
        raise ValueError("faltam valores")
    comeco = corte(x)
    if comeco == len(x) // 2:
        comeco = parado(x, tolerado)
    resto = x[comeco:]
    valem = len(resto) / memoria(resto)
    return Media(comeco, comeco < len(x) // 2, float(resto.mean()), float(np.sqrt(resto.var() / valem)), valem)
