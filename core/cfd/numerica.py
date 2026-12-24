"""A NUMÉRICA do escoamento: os esquemas, os solvers lineares, a relaxação e o controle da corrida, como dicionários do solver.

OS ESQUEMAS são de segunda ordem (a referência de cálculo, Apêndice C, C.4 e C.5, pede o cuidado com a difusão numérica): a convecção
da velocidade e da turbulência toma o valor da célula de onde o fluido vem e o leva até a face com o gradiente dela («linear upwind»;
Warming e Beam, 1976), e esse gradiente se limita para o valor levado não passar dos das células vizinhas (Barth e Jespersen, 1989). Um
limitador do tipo TVD na turbulência dá os mesmos números a menos de 0.2 %, mas liga e desliga de uma iteração para a outra: numa curva,
o resíduo dela parou perto de 5·10⁻⁴; com este, chegou a 10⁻⁷ em 400 iterações e continuava a descer.

O LIMITE É SÓ DA CONVECÇÃO. O gradiente da pressão, o da velocidade na produção de turbulência e os outros são os de Gauss, inteiros.
Limitados também eles, a força da pressão sai menor que a de verdade onde o limitador age, e quanto sai depende da relaxação: a queda
de pressão de um tê cego ficou 5 a 7 % maior e mudou 2 % com a relaxação, e o resíduo da pressão parou em 4·10⁻⁴ (BUGS.md §42).

A PRESSÃO E A VELOCIDADE se acoplam pelo SIMPLEC (Van Doormaal e Raithby, 1984). Ele dispensa a relaxação da pressão numa malha de
faces perpendiculares à reta entre os centros das células; aqui ela fica. Numa face inclinada, a parte do gradiente que não segue essa
reta vem da pressão da iteração anterior, e sem relaxação ela cresceu de uma iteração para a outra no corte de um tê até a conta
divergir (BUGS.md §42). A relaxação não muda o resultado convergido: nele, a pressão de antes é a de agora.

A equação da pressão resolve-se por gradiente conjugado com um ciclo de multigrade como precondicionador: o multigrade sozinho perde
força nas células compridas e finas da parede.

O COMEÇO é o escoamento potencial na mesma malha (a velocidade que conserva a massa e não gira): poupa as primeiras iterações. A equação
dele tem a mesma matriz da pressão e se resolve do mesmo jeito. Sem o multigrade, num corte de 84 diâmetros de comprimento, ela não
convergia em 1000 iterações: o começo saía errado, depois de dez minutos (BUGS.md §43).

A GRAVAÇÃO sai de PASSO em PASSO iterações (core/cfd/convergencia.py), com os campos em binário; o programa apaga as que já não servem
enquanto o solver roda (execucao/simular.py). O solver conta esses passos por um número que ele guarda ao lado dos campos, e a divisão da
malha entre os processos às vezes o leva e às vezes não: por isso o programa o tira de onde a corrida parte, e a conta deles começa ali.
"""
from __future__ import annotations

from typing import Any

from core.cfd.caso_escoamento import K_OMEGA_SST, CasoEscoamento
from core.cfd.contorno import K, OMEGA, PRESSAO, VELOCIDADE
from core.cfd.convergencia import PASSO
from core.cfd.monitores import funcoes

PARTIDA, RESOLVE = "potentialFoam", "simpleFoam"           # os utilitários do solver; num fluido que se comprime, core/cfd/numerica_compressivel.RESOLVE
DECOMPOE, RECOMPOE = "decomposePar", "reconstructPar"
_LIMITADO = "limited"                                      # o nome do gradiente da convecção nos esquemas
CONVECCAO = f"bounded Gauss linearUpwind {_LIMITADO}"


def equacoes(modelo: str) -> tuple[str, ...]:
    """Os campos que o solver resolve."""
    return (VELOCIDADE, PRESSAO, K, OMEGA) if modelo == K_OMEGA_SST else (VELOCIDADE, PRESSAO)


def turbulencia(modelo: str) -> dict[str, Any]:
    if modelo == K_OMEGA_SST:
        return {"simulationType": "RAS", "RAS": {"RASModel": "kOmegaSST", "turbulence": True, "printCoeffs": True}}
    return {"simulationType": "laminar"}


def esquemas(modelo: str) -> dict[str, Any]:
    conveccao = {f"div(phi,{campo})": CONVECCAO for campo in equacoes(modelo) if campo != PRESSAO}
    return {"ddtSchemes": {"default": "steadyState"},
            "gradSchemes": {"default": "Gauss linear", _LIMITADO: "cellLimited Gauss linear 1"},
            "divSchemes": {"default": "none", **conveccao, "div((nuEff*dev2(T(grad(U)))))": "Gauss linear"},
            "laplacianSchemes": {"default": "Gauss linear corrected"}, "interpolationSchemes": {"default": "linear"},
            "snGradSchemes": {"default": "corrected"}, "wallDist": {"method": "meshWave"}}


def solucao(caso: CasoEscoamento, modelo: str) -> dict[str, Any]:
    transporte = [campo for campo in equacoes(modelo) if campo != PRESSAO]
    relaxacao = {campo: caso.relaxacao_u if campo == VELOCIDADE else caso.relaxacao_k for campo in transporte}
    # o alvo absoluto dos solvers lineares fica bem abaixo do resíduo pedido: quem manda é o relativo
    minimo = min(1.0e-10, caso.residuo * 1.0e-3)
    return {
        "solvers": {
            "Phi": conjugado(1.0e-8, 0.01), PRESSAO: conjugado(minimo, 0.05),
            f'"({"|".join(transporte)})"': {"solver": "smoothSolver", "smoother": "symGaussSeidel", "tolerance": minimo * 0.1,
                                            "relTol": 0.1}},
        "potentialFlow": {"nNonOrthogonalCorrectors": 2},
        "SIMPLE": {"nNonOrthogonalCorrectors": 0, "consistent": True},
        "relaxationFactors": {"fields": {PRESSAO: caso.relaxacao_p}, "equations": relaxacao}}


def conjugado(tolerancia: float, relativa: float) -> dict[str, Any]:
    ate = {"tolerance": tolerancia, "relTol": relativa}
    return {"solver": "PCG", "preconditioner": {"preconditioner": "GAMG", "smoother": "DIC", "nVcycles": 1, **ate}, **ate}


def controle(caso: CasoEscoamento, modelo: str, desde: int) -> dict[str, Any]:
    """`desde`: a iteração de onde a corrida parte. A última fica a um múltiplo de PASSO dela, para os campos se gravarem."""
    ultima = desde - (-caso.iteracoes // PASSO) * PASSO
    return {"application": RESOLVE, "startFrom": "latestTime", "startTime": 0, "stopAt": "endTime", "endTime": ultima,
            "deltaT": 1, "writeControl": "timeStep", "writeInterval": PASSO, "purgeWrite": 0, "writeFormat": "binary",
            "writePrecision": 17, "writeCompression": "off", "timePrecision": 12, "runTimeModifiable": False,
            "functions": funcoes(equacoes(modelo))}
