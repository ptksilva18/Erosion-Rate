"""A NUMÉRICA do escoamento de um fluido que SE COMPRIME: o que muda da do incompressível (core/cfd/numerica.py), como dicionários do solver.

O FLUIDO. O solver não traz a equação de Noble e Abel com esse nome, mas a de Peng e Robinson cai nela. Com κ(ω) = 0, que é ω = −0.2333…, o fator α
dela é 1 em qualquer temperatura; com P_c = 0.0778·R·T_c/b, o covolume dela é b; e com T_c → 0 a parte da atração, 5.88·R·T_c·b, some. Fica
Z = 1 + b·p/(R·T), que é v = R·T/p + b, com a entalpia, a entropia e c_p − c_v = R dela (core/cfd/mistura_compressivel.py). T_c = T_CRITICA deixa da
atração 10⁻⁹ da pressão. Num gás sem líquido, b = 0, e a equação é a do gás ideal. A viscosidade e os calores específicos são constantes.

A ENERGIA que o solver resolve é ∇·(φ·h) + ∇·(φ·u²/2) = ∇·(α_ef·∇h): a entalpia total que entra é a que sai, porque a parede não deixa passar calor
nem anda. O trabalho da tensão viscosa DENTRO do fluido fica de fora: ele só leva entalpia total de um lado para o outro da seção. A temperatura junto
da parede sai por isso até U²/(2·c_p) abaixo da que teria, 2 K a 100 m/s numa mistura com c_p = 2260 J/(kg·K).

A PRESSÃO E A VELOCIDADE acoplam-se pelo SIMPLE (Patankar e Spalding, 1972), e não pelo SIMPLEC do incompressível, com a densidade relaxada: ela é o
que segura a conta. A forma do solver para o escoamento transônico só converge devagar: num tubo a Mach 0.06 dá o mesmo, e a Mach 0.35 e 0.58, que é
onde ela faria falta, diverge com qualquer relaxação da pressão (BUGS.md §47). A relaxação não muda o resultado convergido.

A FAIXA DA PRESSÃO. Enquanto a conta se acha, o solver corta a pressão que sai de FOLGA_BAIXA a FOLGA_ALTA vezes a da entrada: sem isso uma pressão negativa
num canto da malha acabaria com ela. Num instante de uma simulação no tempo ninguém volta atrás, e uma pressão cortada fica no resultado: `cortada` a acha.
"""
from __future__ import annotations

import math
from typing import Any

import numpy as np

from core.cfd import numerica
from core.cfd.caso_escoamento import K_OMEGA_SST, CasoEscoamento
from core.cfd.contorno import DENSIDADE, PRANDTL_TURBULENTO, PRESSAO, VELOCIDADE
from core.cfd.fluido import GASES, Fluido
from core.cfd.monitores import funcoes

RESOLVE = "rhoSimpleFoam"
ENTALPIA = "h"
T_CRITICA = 1.0e-6                  # [K]
OMEGA_NULO = (1.54226 - math.sqrt(1.54226 ** 2 + 4.0 * 0.26992 * 0.37464)) / (2.0 * 0.26992)      # a raiz de κ(ω) da equação de Peng e Robinson
COVOLUME = 0.0778                   # o Ω_b dela, como o solver o escreve
PRANDTL = 0.7                       # o do gás; com a parede sem calor ele só conta na camada em que a turbulência não chega
FOLGA_BAIXA, FOLGA_ALTA = 0.05, 3.0
NO_LIMITE = 1.0e-9                  # o arredondamento com que o solver escreve um valor cortado


def cortada(faixa_p: np.ndarray, p0: float) -> np.ndarray:
    """Em que linhas do histórico a pressão está num dos dois limites em algum lugar. `faixa_p`: a menor e a maior [Pa]; `p0`: a da entrada [Pa]. O que não se mediu
    (nan) não conta."""
    return (faixa_p[:, 0] <= FOLGA_BAIXA * p0 * (1.0 + NO_LIMITE)) | (faixa_p[:, 1] >= FOLGA_ALTA * p0 * (1.0 - NO_LIMITE))


def equacoes(modelo: str) -> tuple[str, ...]:
    velocidade, pressao, *resto = numerica.equacoes(modelo)
    return velocidade, pressao, ENTALPIA, *resto


def _polinomio(valor: float) -> str:
    """Os oito coeficientes de uma constante."""
    return f"({valor!r} 0 0 0 0 0 0 0)"


def propriedades(fluido: Fluido) -> dict[str, Any]:
    m = fluido.mistura
    calor = fluido.mu * m.cp / PRANDTL
    peso = {"molWeight": GASES / m.r}
    comum = {"type": "heRhoThermo", "mixture": "pureMixture", "specie": "specie", "energy": "sensibleEnthalpy"}
    if m.b == 0.0:
        return {"thermoType": {**comum, "transport": "const", "thermo": "hConst", "equationOfState": "perfectGas"},
                "mixture": {"specie": peso, "thermodynamics": {"Cp": m.cp, "Hf": 0}, "transport": {"mu": fluido.mu, "Pr": PRANDTL}}}
    return {"thermoType": {**comum, "transport": "polynomial", "thermo": "hPolynomial", "equationOfState": "PengRobinsonGas"},
            "mixture": {"specie": peso, "thermodynamics": {"Hf": 0, "Sf": 0, "CpCoeffs<8>": _polinomio(m.cp)},
                        "equationOfState": {"Tc": T_CRITICA, "Vc": 1, "Pc": COVOLUME * m.r * T_CRITICA / m.b, "omega": OMEGA_NULO},
                        "transport": {"muCoeffs<8>": _polinomio(fluido.mu), "kappaCoeffs<8>": _polinomio(calor)}}}


def turbulencia(modelo: str) -> dict[str, Any]:
    pronta = numerica.turbulencia(modelo)
    if modelo == K_OMEGA_SST:
        pronta["RAS"]["kOmegaSSTCoeffs"] = {"Prt": PRANDTL_TURBULENTO}
    return pronta


def esquemas(modelo: str) -> dict[str, Any]:
    do_incompressivel = numerica.esquemas(modelo)
    conveccao = {f"div(phi,{campo})": numerica.CONVECCAO for campo in (*equacoes(modelo), "K") if campo != PRESSAO}
    return {**do_incompressivel, "divSchemes": {"default": "none", **conveccao, "div(((rho*nuEff)*dev2(T(grad(U)))))": "Gauss linear"}}


def solucao(caso: CasoEscoamento, fluido: Fluido) -> dict[str, Any]:
    transporte = [campo for campo in equacoes(fluido.modelo) if campo != PRESSAO]
    minimo = min(1.0e-10, caso.residuo * 1.0e-3)
    p0 = fluido.mistura.p0
    return {
        "solvers": {
            "Phi": numerica.conjugado(1.0e-8, 0.01), PRESSAO: numerica.conjugado(minimo, 0.05),
            f'"({"|".join(transporte)})"': {"solver": "smoothSolver", "smoother": "symGaussSeidel", "tolerance": minimo * 0.1, "relTol": 0.1}},
        "potentialFlow": {"nNonOrthogonalCorrectors": 2},
        "SIMPLE": {"nNonOrthogonalCorrectors": 0, "consistent": False, "transonic": False, "pMin": FOLGA_BAIXA * p0, "pMax": FOLGA_ALTA * p0},
        "relaxationFactors": {"fields": {PRESSAO: caso.relaxacao_pc, DENSIDADE: caso.relaxacao_rho},
                              "equations": {campo: caso.relaxacao_u if campo == VELOCIDADE else caso.relaxacao_k for campo in transporte}}}


def controle(caso: CasoEscoamento, modelo: str, desde: int) -> dict[str, Any]:
    return {**numerica.controle(caso, modelo, desde), "application": RESOLVE, "functions": funcoes(equacoes(modelo), True)}
