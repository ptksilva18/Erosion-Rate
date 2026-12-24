"""A MISTURA QUE SE COMPRIME: a equação de estado e a energia do fluido de um escoamento em que a densidade muda (a referência de cálculo, Apêndice C, C.7:
a mistura de gás e líquido é um fluido só, e o que se pede são as funções da pressão e da temperatura).

O ESTADO DA ENTRADA é o da análise de erosão de baixo: a pressão p0, a temperatura T0, a densidade do gás ρ_g e a do líquido ρ_l nelas, e as velocidades
superficiais. Gás e líquido andam juntos, à mesma velocidade e à mesma temperatura (o equilíbrio homogêneo). A parte da massa que é gás,
    x = ρ_g·V_gs/(ρ_m·V_m),
não muda pelo caminho: nada evapora nem condensa. O volume de um quilo da mistura é o do gás mais o do líquido,
    v = 1/ρ = x·p0·T/(ρ_g·T0·p) + (1 − x)/ρ_l = R·T/p + b,    R = x·p0/(ρ_g·T0),  b = (1 − x)/ρ_l
com o gás ideal de fator Z constante, o da entrada (ele está dentro de ρ_g), e o líquido incompressível. É a equação de Noble e Abel: a de um gás ideal com
o volume b fora do alcance dele. No estado da entrada ela dá a densidade da mistura da análise, exata.

A ENERGIA. Com c_p = x·c_pg + (1 − x)·c_l, constante,
    h = c_p·T + b·p,    s = c_p·ln T − R·ln p,    c² = (∂p/∂ρ)_s = γ·R·T·[v/(v − b)]²,    γ = c_p/(c_p − R)
As gotas seguram a temperatura do gás: com muito líquido c_p é bem maior que R, γ fica perto de 1 e c² perto de p/(α·ρ), a velocidade do som de Wood (1930) a
temperatura constante (core/cfd/fluido.py).

A GARGANTA. Sem atrito nem troca de calor, a vazão por área que cabe num lugar mais estreito não passa da que lá chega à velocidade do som. `na_area` acha o
estado subsônico numa área menor que a da entrada, com h + u²/2, s e ρ·u·A os dela; quando ele não existe, o escoamento não passa, e é o erro de quem pede a
simulação.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

VOLTAS = 200                # da bissecção: ela acaba antes, quando os dois lados são o mesmo número


@dataclass(frozen=True)
class Mistura:
    p0: float               # a pressão absoluta na entrada [Pa]
    t0: float               # a temperatura nela [K]
    r: float                # R [J/(kg·K)]
    b: float                # [m³/kg]
    cp: float               # [J/(kg·K)]

    @property
    def gama(self) -> float:
        return self.cp / (self.cp - self.r)

    # `rho`, `entalpia` e `som` servem também a arranjos de pressões e temperaturas
    def rho(self, p: float, t: float) -> float:
        """[kg/m³]"""
        return 1.0 / (self.r * t / p + self.b)

    def entalpia(self, p: float, t: float) -> float:
        """[J/kg]"""
        return self.cp * t + self.b * p

    def som(self, p: float, t: float) -> float:
        """[m/s]"""
        do_gas = self.r * t / p
        return (self.gama * self.r * t) ** 0.5 * (do_gas + self.b) / do_gas

    def t_isentropica(self, p: float) -> float:
        """A temperatura à pressão `p` sem atrito nem troca de calor, a partir da entrada [K]."""
        return self.t0 * (p / self.p0) ** (self.r / self.cp)

    def velocidade(self, p: float, u0: float) -> float:
        """A velocidade à pressão `p` pelo mesmo caminho, com `u0` na entrada; zero acima da pressão em que ele para [m/s]."""
        queda = self.entalpia(self.p0, self.t0) - self.entalpia(p, self.t_isentropica(p))
        return math.sqrt(max(u0 * u0 + 2.0 * queda, 0.0))

    def garganta(self, u0: float) -> float:
        """A pressão em que a velocidade chega à do som [Pa]. `u0`: a da entrada, menor que a do som nela."""
        baixa, alta = 0.0, self.p0
        for _ in range(VOLTAS):
            p = (baixa + alta) / 2.0
            if p in (baixa, alta):
                break
            if self.velocidade(p, u0) >= self.som(p, self.t_isentropica(p)):
                baixa = p
            else:
                alta = p
        return alta

    def vazao_maxima(self, u0: float) -> float:
        """A maior vazão por área que passa, em partes da da entrada [-]."""
        p = self.garganta(u0)
        return self.rho(p, self.t_isentropica(p)) * self.velocidade(p, u0) / (self.rho(self.p0, self.t0) * u0)

    def na_area(self, u0: float, estreita: float) -> tuple[float, float] | None:
        """(a pressão [Pa], o Mach) num lugar com a área da entrada dividida por `estreita` >= 1; None quando a vazão não cabe nele."""
        entra = self.rho(self.p0, self.t0) * u0 * estreita
        baixa, alta = self.garganta(u0), self.p0
        if self.vazao_maxima(u0) < estreita:
            return None
        for _ in range(VOLTAS):                             # entre as duas, ρ·u cresce quando a pressão desce
            p = (baixa + alta) / 2.0
            if p in (baixa, alta):
                break
            if self.rho(p, self.t_isentropica(p)) * self.velocidade(p, u0) >= entra:
                baixa = p
            else:
                alta = p
        return baixa, self.velocidade(baixa, u0) / self.som(baixa, self.t_isentropica(baixa))


def da_entrada(p0: float, t0: float, rho_g: float, rho_l: float | None, x: float, cp_gas: float, c_liquido: float) -> Mistura:
    """`x`: a parte da massa que é gás; `rho_l`: None num gás sem líquido."""
    b = 0.0 if x >= 1.0 or rho_l is None else (1.0 - x) / rho_l
    return Mistura(p0, t0, x * p0 / (rho_g * t0), b, x * cp_gas + (1.0 - x) * c_liquido)
