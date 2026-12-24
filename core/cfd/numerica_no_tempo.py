"""A NUMÉRICA do escoamento NO TEMPO: o que muda da do permanente (core/cfd/numerica.py), como dicionários do solver.

O TEMPO anda pela fórmula de três níveis para trás, implícita e de segunda ordem («backward»), a que a referência de cálculo pede para não somar
difusão que o escoamento não tem (Apêndice C, C.4). O passo muda para o maior número de Courant do domínio não passar de `courant`:
    Co = ½·Σ_faces |q_f|·Δt/V
e ajusta-se para cair em cada instante que se grava.

OS ESQUEMAS no espaço são os do permanente, com uma diferença: aqui a convecção é ∇·(φ·x) inteira. A forma «limitada» do permanente tira dela
x·∇·φ, que a meio das iterações não é zero e atrapalha; no tempo, a massa conserva-se em cada passo, e as duas dão o mesmo.

A PRESSÃO E A VELOCIDADE se acoplam em cada passo por voltas de PISO (Issa, 1986) dentro das do PIMPLE. Uma volta de fora só (`voltas` = 1) é o PISO
puro, que pede um Courant perto de 1; com mais, os termos que ficam da volta anterior (o que o gradiente leva até a face, a parte inclinada da
pressão, a viscosidade turbulenta) refazem-se dentro do mesmo passo, e o Courant pode ser maior. A equação da pressão da última volta resolve-se
até o fundo, porque dela sai a massa que o passo seguinte leva. Não há relaxação: num passo de tempo ela seria um erro.
"""
from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from core.cfd import numerica
from core.cfd.contorno import PRESSAO
from core.cfd.monitores import funcoes

RESOLVE = "pimpleFoam"
CORRECOES = 2              # as da pressão em cada volta
NO_FUNDO = 1.0e-3          # o alvo relativo da pressão na última correção
ABSOLUTO = 1.0e-9


def esquemas(modelo: str) -> dict[str, Any]:
    return no_tempo(numerica.esquemas(modelo))


def no_tempo(do_permanente: dict[str, Any]) -> dict[str, Any]:
    conveccao = {nome: esquema.removeprefix("bounded ") for nome, esquema in do_permanente["divSchemes"].items()}
    return {**do_permanente, "ddtSchemes": {"default": "backward"}, "divSchemes": conveccao}


def solucao(equacoes: Iterable[str], voltas: int) -> dict[str, Any]:
    """`equacoes`: os campos que o solver resolve."""
    transporte = "|".join(campo for campo in equacoes if campo != PRESSAO)
    liso = {"solver": "smoothSolver", "smoother": "symGaussSeidel", "tolerance": ABSOLUTO}
    return {
        "solvers": {PRESSAO: numerica.conjugado(ABSOLUTO, 0.05), f"{PRESSAO}Final": numerica.conjugado(ABSOLUTO, NO_FUNDO),
                    f'"({transporte})"': {**liso, "relTol": 0.01}, f'"({transporte})Final"': {**liso, "relTol": NO_FUNDO}},
        "PIMPLE": {"momentumPredictor": True, "nOuterCorrectors": voltas, "nCorrectors": CORRECOES, "nNonOrthogonalCorrectors": 1,
                   "turbOnFinalIterOnly": False},
        "relaxationFactors": {"equations": {'".*"': 1}}}


def controle(modelo: str, courant: float, primeiro: float, ate: float, quadro: float, ficam: int) -> dict[str, Any]:
    """A corrida parte do último instante gravado. `primeiro`: o primeiro passo; `ate`: o instante em que ela acaba; `quadro`: de quanto em quanto tempo
    se grava [s]; `ficam`: quantos dos quadros gravados ficam no disco, os últimos."""
    return {"application": RESOLVE, "startFrom": "latestTime", "startTime": 0, "stopAt": "endTime", "endTime": ate, "deltaT": primeiro,
            "adjustTimeStep": True, "maxCo": courant, "writeControl": "adjustable", "writeInterval": quadro, "purgeWrite": ficam,
            "writeFormat": "binary", "writePrecision": 17, "writeCompression": "off", "timePrecision": 12, "runTimeModifiable": False,
            "functions": funcoes(numerica.equacoes(modelo))}
