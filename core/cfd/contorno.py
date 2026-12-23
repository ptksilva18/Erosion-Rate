"""AS CONDIÇÕES DE CONTORNO e os valores de partida de cada campo, como dicionários do solver.

    ENTRADA    copia, a cada iteração, a velocidade e a turbulência de um plano L_rec adiante (a entrada reciclada, a decisão D5 do
               plano), e multiplica a velocidade para a média dela na seção ser a do caso. O escoamento chega desenvolvido de verdade,
               sem correlação. Entre os dois planos, e numa folga depois do segundo, só há tubo reto (core/cfd/recorte.py): o ponto
               copiado é o da face mais L_rec na direção do tubo, e vale o da célula em que ele cai. As linhas da malha acompanham o
               tubo, também onde as seções dela vão inclinadas (perto de um tê ou de um cordão): a célula é a mesma da face na
               seção, a menos de uma célula ao longo.
    SAÍDA      pressão fixa em zero: a do solver é a diferença para a da saída, em p/ρ e sem o peso da coluna, que não muda o
               escoamento de um fluido de densidade constante. A velocidade e a turbulência saem como chegam; onde o fluido tenta
               voltar, ele entra parado e com a turbulência de partida, e o teste de refluxo o conta (core/cfd/monitores.py).
    PAREDE     velocidade zero. Com o modelo k-ω SST, a lei de parede sobre a primeira célula (core/cfd/camada_limite.py), lisa ou
               com a rugosidade ks, o grão de areia equivalente.

A PAREDE RUGOSA segue Colebrook (1939), a lei dos tubos comerciais, a mesma com que o resultado se confere
(core/cfd/resultado_escoamento.py). Com Re·√(λ/8) = D⁺, a soma dentro do logaritmo dela é 2.51/(√8·D⁺)·(1 + C·ks⁺), isto é, a rugosidade
abaixa a velocidade perto da parede de
    ΔU⁺ = (1/κ)·ln(1 + C·ks⁺),   C = √8/(3.7·2.51) = 0.3046,   ks⁺ = ks·u_τ/ν
A lei rugosa do solver divide o E da lei lisa por 1 + Cs·Ks⁺, a mesma forma, mas só com Ks⁺ ≥ 90; abaixo, ela usa outra, a dos ensaios de
Nikuradse com grãos iguais, que um tubo comercial não segue, e o Cs = 0.5 que ela recomenda faz o grão valer 1.6 vezes o informado. Na
primeira forma só entra o produto Cs·Ks: o caso leva Ks = ESCALA_KS·ks e Cs = C/ESCALA_KS, que a põem em toda a parede. A medida está em
25.6 do manual técnico.

A PARTIDA da turbulência é a da região logarítmica de um tubo liso desenvolvido (Pope, 2000, cap. 7), a 0.1·D da parede:
    k = u_τ²/√C_µ,    ω = u_τ/(√C_µ·κ·0.1·D),    C_µ = 0.09, κ = 0.41
com o u_τ do fator de atrito de core/cfd/camada_limite.py. Ela só decide por onde a conta começa: a entrada reciclada põe os valores
dela mesma.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from core.cfd import camada_limite
from core.cfd.caso_escoamento import K_OMEGA_SST
from core.cfd.fluido import Fluido
from core.cfd.malha_bloco import ENTRADA, PAREDE, PAREDE_ALVO, SAIDA
from core.geometria.malha3d import Ponto3, vezes

C_MU, KAPPA = 0.09, 0.41
ALTURA_PARTIDA_D = 0.1        # a distância à parede do ponto de onde sai a turbulência de partida [D]
C_COLEBROOK = math.sqrt(8.0) / (3.7 * 2.51)
ESCALA_KS = 1.0e6             # Ks⁺ ≥ 90 onde ks⁺ ≥ 9·10⁻⁵: em toda parede em que a rugosidade conte alguma coisa
VELOCIDADE, PRESSAO, K, OMEGA, NU_T = "U", "p", "k", "omega", "nut"
# o nome do campo → (a classe dele, as dimensões)
CLASSES = {VELOCIDADE: ("volVectorField", "[0 1 -1 0 0 0 0]"), PRESSAO: ("volScalarField", "[0 2 -2 0 0 0 0]"),
           K: ("volScalarField", "[0 2 -2 0 0 0 0]"), OMEGA: ("volScalarField", "[0 0 -1 0 0 0 0]"),
           NU_T: ("volScalarField", "[0 2 -1 0 0 0 0]")}


@dataclass(frozen=True)
class Partida:
    k: float                  # [m²/s²]
    omega: float              # [1/s]


def partida(fluido: Fluido) -> Partida:
    u_tau = fluido.u * math.sqrt(camada_limite.fator_atrito(max(fluido.re, camada_limite.RE_TURBULENTO)) / 8.0)
    raiz = math.sqrt(C_MU)
    return Partida(u_tau * u_tau / raiz, u_tau / (raiz * KAPPA * ALTURA_PARTIDA_D * fluido.d))


def _vetor(v: Ponto3) -> str:
    return "(" + " ".join(repr(float(c)) for c in v) + ")"


def _reciclada(campo: str, deslocamento: Ponto3, valor: str, com_media: bool) -> dict[str, Any]:
    return {"type": "mappedField", "field": campo, "sampleMode": "nearestCell", "sampleRegion": "region0", "samplePatch": "none",
            "offsetMode": "uniform", "offset": _vetor(deslocamento), "interpolationScheme": "cell", "setAverage": com_media,
            "average": valor, "value": f"uniform {valor}"}


def _saida(valor: str) -> dict[str, Any]:
    return {"type": "inletOutlet", "inletValue": f"uniform {valor}", "value": f"uniform {valor}"}


def campos(fluido: Fluido, tangente: Ponto3, l_reciclo: float, rugosidade: float) -> dict[str, dict[str, Any]]:
    """O corpo do arquivo de cada campo que o modelo resolve. `tangente`: a do escoamento na entrada; `rugosidade` [m]."""
    desloca = vezes(l_reciclo, tangente)
    media = _vetor(vezes(fluido.u, tangente))
    paredes = (PAREDE, PAREDE_ALVO)

    def corpo(nome: str, dentro: str, entrada: dict, saida: dict, parede: dict) -> dict[str, Any]:
        return {"dimensions": CLASSES[nome][1], "internalField": f"uniform {dentro}",
                "boundaryField": {ENTRADA: entrada, SAIDA: saida, **{p: parede for p in paredes}}}

    zero = "(0 0 0)"
    prontos = {VELOCIDADE: corpo(VELOCIDADE, zero, _reciclada(VELOCIDADE, desloca, media, True), _saida(zero), {"type": "noSlip"}),
               PRESSAO: corpo(PRESSAO, "0", {"type": "zeroGradient"}, {"type": "fixedValue", "value": "uniform 0"},
                              {"type": "zeroGradient"})}
    if fluido.modelo == K_OMEGA_SST:
        inicio = partida(fluido)
        for nome, valor, parede in ((K, repr(inicio.k), "kqRWallFunction"), (OMEGA, repr(inicio.omega), "omegaWallFunction")):
            prontos[nome] = corpo(nome, valor, _reciclada(nome, desloca, valor, False), _saida(valor),
                                  {"type": parede, "value": f"uniform {valor}"})
        calculado = {"type": "calculated", "value": "uniform 0"}
        parede = {"type": "nutkWallFunction", "value": "uniform 0"}
        if rugosidade > 0.0:
            parede = {"type": "nutkRoughWallFunction", "Ks": f"uniform {ESCALA_KS * rugosidade!r}",
                      "Cs": f"uniform {C_COLEBROOK / ESCALA_KS!r}", "value": "uniform 0"}
        prontos[NU_T] = corpo(NU_T, "0", calculado, calculado, parede)
    return prontos
