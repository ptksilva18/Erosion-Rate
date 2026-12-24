"""O FLUIDO QUE SE COMPRIME AO LONGO DO CORTE, em uma dimensão e com o atrito da parede: a pressão, a temperatura e o Mach em cada estação da malha,
antes de simular. Serve para duas coisas:
  - a PARTIDA da simulação: os campos começam na pressão e na temperatura desta conta. Com a pressão da entrada em todo o domínio, um corte em que ela cai
    muito passa pela velocidade do som a caminho da resposta, e a conta quebra;
  - o AVISO de que a vazão não passa: o atrito leva um escoamento subsônico para a velocidade do som, e daí ele não segue no mesmo tubo (Shapiro, 1953). A
    pressão dada na entrada não empurra então esta vazão até a saída do corte, e não há escoamento permanente que a simulação possa achar.

A EQUAÇÃO. Numa seção de área A, com a vazão por área G = ρ·u, a energia h + u²/2 a da entrada e a força da parede λ·ρ·u²/(8)·(4/D) por volume,
    dp + ρ·u·du + ρ·u²·dF = 0,    dF = λ·ds/(2·D)
    dρ/ρ = dp/(ρ·c²) − (β·u²/c_p)·dF,    β = (1/v)·(∂v/∂T)_p = R/(p·v)
porque o atrito aquece o fluido: T·ds = u²·dF. Com a massa, dρ/ρ + du/u + dA/A = 0, sobra
    dp/ds = −ρ·u²·[(1 + β·u²/c_p)·dF/ds − (1/A)·dA/ds]/(1 − Ma²)
Num gás ideal, β·u²/c_p = (γ − 1)·Ma² e ela é a de Fanno. A temperatura sai da energia, exata: com K = G²/2,
    K·(R/p)²·T² + (c_p + 2·K·b·R/p)·T + b·p + K·b² − h_0 = 0
A PRESSÃO DO SOM NA SAÍDA (`p_do_som`). Com a vazão por área e a energia dadas, o Mach cresce quando a pressão desce, e chega a 1 numa pressão só. Uma saída
subsônica não pode estar abaixo dela: é o piso da pressão da saída na simulação (core/cfd/contorno.py).

O λ é o do tubo desenvolvido com o diâmetro e o Reynolds do lugar (core/cfd/resultado_escoamento.atrito_desenvolvido, passado por quem chama).

O QUE FICA DE FORA: a perda das curvas, dos tês e dos cordões, que só faz o som chegar antes, e a seção em que a velocidade não é uma só.
"""
from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from core.cfd.mistura_compressivel import VOLTAS, Mistura

QUEDA_MAXIMA = 1.0e-3        # o quanto da pressão cai num passo da conta, no máximo
PASSO_MINIMO = 1.0e-6        # em diâmetros: abaixo dele a queda não tem fim, e o escoamento chegou à velocidade do som


@dataclass(frozen=True)
class EmLinha:
    p: np.ndarray            # em cada estação [Pa]; da do som em diante, a dela
    t: np.ndarray            # [K]
    mach: np.ndarray         # [-]
    som: float | None        # o s em que o escoamento chega à velocidade do som [m]; None quando ele passa
    p_do_som: float          # a pressão que daria Mach 1 na saída [Pa]


def _estado(m: Mistura, h0: float, g: float, p: float) -> tuple[float, float, float, float]:
    """(a temperatura, o volume de um quilo, a velocidade, o Mach) à pressão `p`, com a vazão por área `g` e a energia `h0`."""
    k, r_p = g * g / 2.0, m.r / p
    a, b, c = k * r_p * r_p, m.cp + 2.0 * k * m.b * r_p, m.b * p + k * m.b * m.b - h0
    t = -2.0 * c / (b + math.sqrt(b * b - 4.0 * a * c))
    v = r_p * t + m.b
    return t, v, g * v, g * v / m.som(p, t)


def _p_do_som(m: Mistura, h0: float, g: float) -> float:
    baixa, alta = 0.0, m.p0
    while _estado(m, h0, g, alta)[3] >= 1.0:                 # a vazão que já não cabe na pressão da entrada
        alta *= 2.0
    for _ in range(VOLTAS):
        p = (baixa + alta) / 2.0
        if p in (baixa, alta):
            break
        if _estado(m, h0, g, p)[3] >= 1.0:
            baixa = p
        else:
            alta = p
    return alta


def seguir(m: Mistura, u0: float, s: np.ndarray, d: np.ndarray, atrito: Callable[[float, float], float]) -> EmLinha:
    """`s` e `d`: as estações e o diâmetro nelas, reto entre duas; `atrito`: o λ de (a vazão por área, o diâmetro). `u0` menor que a do som."""
    vazao = m.rho(m.p0, m.t0) * u0 * d[0] ** 2               # vezes π/4
    h0 = m.entalpia(m.p0, m.t0) + u0 * u0 / 2.0

    def inclinacao(p: float, x: float, i: int) -> float | None:
        """dp/ds; None onde o escoamento já não é subsônico."""
        inclina = (d[i + 1] - d[i]) / (s[i + 1] - s[i])
        diametro = d[i] + inclina * (x - s[i])
        g = vazao / diametro ** 2
        if p <= 0.0:
            return None
        t, v, u, mach = _estado(m, h0, g, p)
        if mach >= 1.0:
            return None
        do_atrito = (1.0 + m.r * u * u / (p * v * m.cp)) * atrito(g, diametro) / (2.0 * diametro)
        return -g * u * (do_atrito - 2.0 * inclina / diametro) / (1.0 - mach * mach)

    def passo(p: float, x: float, dx: float, i: int) -> float | None:
        """Um passo de Runge-Kutta de quarta ordem; None quando ele não cabe."""
        k: list[float] = []
        for parte in (0.0, 0.5, 0.5, 1.0):
            valor = inclinacao(p + parte * dx * k[-1] if k else p, x + parte * dx, i)
            if valor is None or abs(valor) * dx > QUEDA_MAXIMA * p:
                return None
            k.append(valor)
        return p + dx * (k[0] + 2.0 * k[1] + 2.0 * k[2] + k[3]) / 6.0

    pressoes, som = [m.p0], None
    for i in range(len(s) - 1):
        p, x, dx = pressoes[-1], float(s[i]), float(s[i + 1] - s[i])            # zero entre dois tubos, no encontro de um tê
        while x < s[i + 1] and som is None:
            dx = min(dx, float(s[i + 1]) - x)
            novo = passo(p, x, dx, i)
            if novo is not None:
                p, x, dx = novo, x + dx if x + dx < s[i + 1] else float(s[i + 1]), 2.0 * dx
            elif dx <= PASSO_MINIMO * d[i]:
                som = x
            else:
                dx /= 2.0
        pressoes.append(p)
    no_lugar = [_estado(m, h0, vazao / float(x) ** 2, p) for p, x in zip(pressoes, d)] if som is None else \
        [_estado(m, h0, vazao / float(x) ** 2, p) for p, x in zip(pressoes, np.where(s <= som, d, np.interp(som, s, d)))]
    t, mach = (np.array([e[k] for e in no_lugar]) for k in (0, 3))
    return EmLinha(np.array(pressoes), t, mach, som, _p_do_som(m, h0, vazao / float(d[-1]) ** 2))
