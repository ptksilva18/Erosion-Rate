"""A NUMÉRICA de um fluido que SE COMPRIME num escoamento que muda NO TEMPO: a do tempo (core/cfd/numerica_no_tempo.py) com as equações, os esquemas e o
fluido de core/cfd/numerica_compressivel.py. Fica o que só aqui existe, a SAÍDA.

O QUE A SAÍDA TEM DE FAZER são duas coisas. O corte acaba ali, e o tubo de verdade não: um som que chega à saída tem de sair. Uma pressão fixa o devolveria,
e entre ela e a entrada, que tem a velocidade dada, ele ficaria indo e vindo, com uma nota que é do corte e não da tubulação. E a média da pressão na entrada
tem de ser a do caso, como no permanente (core/cfd/contorno.py), embora a queda de pressão de um escoamento que balança seja outra.

A EQUAÇÃO na saída é a de uma onda que só sai (Poinsot e Lele, 1992, no caso mais simples dela), com a correção da pressão somada:
    ∂p/∂t + (u_n + c)·(∂p/∂n − G) = (p0 − p_e)/T_p
com u_n a velocidade que sai, c a do som da mistura naquela pressão e temperatura (core/cfd/mistura_compressivel.py) e p_e a média da entrada. G é a
inclinação da pressão que o escoamento médio tem ali pelo atrito, e não por uma onda: sem ela a média da entrada pararia (u_n + c)·|G|·T_p acima de p0,
0.9 % num tubo com gás a 15 m/s (BUGS.md §47). Com o ∂p/∂t da fórmula de três níveis e ∂p/∂n = (p_s − p_c)/δ, entre a face e o centro da célula dela,
    p_s = f·P + (1 − f)·p_c,    P = [2·p' − ½·p'' + Δt·(p0 − p_e)/T_p + a·G·δ]/1.5,    f = 1.5/(1.5 + a),    a = (u_n + c)·Δt/δ
em que p' e p'' são as da face nos dois instantes de antes. É a condição mista do solver, com as expressões dele.

G mede-se no permanente de onde a conta parte, entre a última camada de células e a saída, quando ele convergiu: o escoamento que não muda fica então
como está. Se ele não convergiu, um instante dele traz também os redemoinhos, e G é a da conta em uma dimensão (core/cfd/em_uma_dimensao.py).

O TEMPO T_p. O som leva θ = ∫ds/(c − u) da saída até a entrada, e uma correção mais rápida do que a resposta dela oscilaria sozinha: T_p é VOLTAS_DO_SOM·θ. Ele
também não é menor que PASSAGENS·D/U: a correção segue a média, e não o balanço dos redemoinhos.
"""
from __future__ import annotations

from typing import Any

import numpy as np

from core.cfd import numerica_compressivel, numerica_no_tempo, secao_malha
from core.cfd.contorno import DENSIDADE, PRESSAO, TEMPERATURA, VELOCIDADE
from core.cfd.em_uma_dimensao import EmLinha
from core.cfd.fluido import Fluido
from core.cfd.malha_bloco import ENTRADA, Malha, centro_e_area
from core.cfd.monitores import funcoes
from core.cfd.ordem_celulas import Lugares

RESOLVE = "rhoPimpleFoam"
VOLTAS_DO_SOM = 4.0
PASSAGENS = 10.0              # [D/U]


def esquemas(modelo: str) -> dict[str, Any]:
    return numerica_no_tempo.no_tempo(numerica_compressivel.esquemas(modelo))


def solucao(fluido: Fluido, voltas: int) -> dict[str, Any]:
    pronta = numerica_no_tempo.solucao(numerica_compressivel.equacoes(fluido.modelo), voltas)
    p0 = fluido.mistura.p0
    return {**pronta, "solvers": {**pronta["solvers"], f'"{DENSIDADE}.*"': {"solver": "diagonal"}},
            "PIMPLE": {**pronta["PIMPLE"], "consistent": False, "transonic": False,
                       "pMin": numerica_compressivel.FOLGA_BAIXA * p0, "pMax": numerica_compressivel.FOLGA_ALTA * p0}}


def controle(modelo: str, *como: float) -> dict[str, Any]:
    """`como`: o que core/cfd/numerica_no_tempo.controle pede depois do modelo."""
    return {**numerica_no_tempo.controle(modelo, *como), "application": RESOLVE, "functions": funcoes(numerica_compressivel.equacoes(modelo), True)}


def tempo_da_pressao(fluido: Fluido, malha: Malha, linha: EmLinha) -> float:
    """T_p [s]. `linha`: a conta em uma dimensão nas estações da malha."""
    s, antes = [], 0.0
    for tubo in malha.tubos[:malha.n_na_linha]:
        s.append(antes + tubo.estacoes)
        antes += float(tubo.estacoes[-1])
    som = np.array([fluido.mistura.som(p, t) for p, t in zip(linha.p, linha.t)])
    # onde a conta chega à velocidade do som ela para; o escoamento que a simulação achou passa mais devagar ali
    contra = som * np.maximum(1.0 - linha.mach, 1.0e-2)
    theta = float(np.trapezoid(1.0 / contra, np.concatenate(s)))
    return max(VOLTAS_DO_SOM * theta, PASSAGENS * fluido.d / fluido.u)


def meia_celula(malha: Malha) -> float:
    """δ [m]: do centro das células da última camada à saída."""
    ultimo = malha.tubos[malha.n_na_linha - 1]
    return float(ultimo.estacoes[-1] - ultimo.estacoes[-2]) / 2.0


def queda_na_linha(linha: EmLinha) -> float:
    """G·δ [Pa] pela conta em uma dimensão nas estações da malha."""
    return float(linha.p[-1] - linha.p[-2]) / 2.0


def queda_medida(malha: Malha, lugares: Lugares, dentro: np.ndarray, na_saida: float) -> float:
    """G·δ [Pa] num campo da pressão: `dentro`, o de cada célula, na ordem do solver; `na_saida`, a média da saída."""
    i = malha.n_na_linha - 1
    faces = malha.tubos[i].secoes(slice(-1, None))[0][secao_malha.quadrilateros(malha.secao)]
    areas = np.linalg.norm(centro_e_area(faces)[1], axis=1)
    return na_saida - float(np.average(lugares.em_ordem(malha, dentro)[i][-1], weights=areas))


def saida(fluido: Fluido, malha: Malha, linha: EmLinha, pressao: float, queda: float) -> dict[str, Any]:
    """A condição da pressão na saída. `pressao`: a média dela no permanente de onde a conta parte [Pa]; `queda`: G·δ [Pa]."""
    m, meia = fluido.mistura, meia_celula(malha)
    return {"type": "exprMixed", "value": f"uniform {pressao!r}",
            "variables": f'("som = sqrt({m.gama * m.r!r}*{TEMPERATURA})/(1 - {m.b!r}*{DENSIDADE})"'
                         f' "anda = max(({VELOCIDADE} & normal()) + som, 0)*deltaT()/{meia!r}"'
                         f' "la{{patch\'{ENTRADA}}} = weightAverage({PRESSAO})")',
            "valueExpr": f'"(2*{PRESSAO}_0 - 0.5*{PRESSAO}_0_0 + deltaT()*({m.p0!r} - la)/{tempo_da_pressao(fluido, malha, linha)!r}'
                         f' + anda*({queda!r}))/1.5"',
            "gradientExpr": '"0"', "fractionExpr": '"1.5/(1.5 + anda)"'}
