"""De que lado de um ponto do desenho cabe um texto: o mais longe das linhas que saem do ponto (os tubos, as chamadas das cotas, um eixo).

O texto tem o tamanho da tela, que o domínio não conhece: daqui sai só a direção, e o `encaixe` diz que ponto do retângulo do texto fica
preso ao lugar, para ele crescer para longe do desenho (core/geometria/primitivas.py, Rotulo).
"""
from __future__ import annotations

import math
from collections.abc import Iterable

from core.geometria.primitivas import Ponto

DIRECOES = 16                    # as que se comparam, a partir da direita, no sentido contrário ao dos ponteiros do relógio
# os encaixes de um texto preso por um canto: todo ele de um lado e do outro do ponto (uma linha inclinada que passa pelo ponto não o corta)
ACIMA_E_A_DIREITA, ACIMA_E_A_ESQUERDA, ABAIXO_E_A_DIREITA, ABAIXO_E_A_ESQUERDA = (0.0, 1.0), (1.0, 1.0), (0.0, 0.0), (1.0, 0.0)
POR_CIMA = (0.5, 1.0)
CASAS = 9                        # a folga em graus compara-se arredondada: um empate não se decide pelo último bit


def encaixe(lado: Ponto) -> Ponto:
    """O encaixe de um texto posto do lado `lado` (unitário) do seu ponto: ele cresce para longe dele."""
    return (1.0 - lado[0]) / 2.0, (1.0 + lado[1]) / 2.0


def canto(lado: Ponto) -> Ponto:
    """O encaixe pelo canto do texto que fica no ponto, para ele crescer do lado `lado`: o de fora de um arco nunca o corta."""
    return (0.0 if lado[0] >= 0.0 else 1.0), (1.0 if lado[1] >= 0.0 else 0.0)


def direcao(de: Ponto, para: Ponto) -> Ponto | None:
    """A direção unitária de um ponto ao outro; None quando são o mesmo (um trecho que se projeta num ponto)."""
    x, y = para[0] - de[0], para[1] - de[1]
    comprimento = math.hypot(x, y)
    return (x / comprimento, y / comprimento) if comprimento > 0.0 else None


def esquerda(d: Ponto) -> Ponto:
    return -d[1], d[0]


Caixa = tuple[float, float, float, float]          # esquerda, cima, direita, baixo [pixels da tela, y para baixo]


def _comum(a: Caixa, b: Caixa) -> float:
    """A área que duas caixas têm em comum."""
    return max(min(a[2], b[2]) - max(a[0], b[0]), 0.0) * max(min(a[3], b[3]) - max(a[1], b[1]), 0.0)


def sem_sobrepor(lugares: Iterable[list[Caixa]]) -> list[int]:
    """O lugar de cada texto, dos que ele pode ter, por ordem de preferência: o primeiro que não cobre um texto já posto. Quando todos cobrem, o que
    cobre menos (o preferido, num empate)."""
    postas: list[Caixa] = []
    escolhidos = []
    for candidatos in lugares:
        cobertos = [sum(_comum(c, p) for p in postas) for c in candidatos]
        k = cobertos.index(min(cobertos))
        escolhidos.append(k)
        postas.append(candidatos[k])
    return escolhidos


def lado_livre(linhas: Iterable[Ponto | None]) -> Ponto:
    """A direção, das DIRECOES, com a maior folga à linha mais próxima. `linhas`: as direções unitárias das que saem do ponto. Num empate vale a
    primeira a partir da direita; sem linha nenhuma, a direita."""
    angulos = [math.degrees(math.atan2(d[1], d[0])) for d in linhas if d is not None]

    def folga(graus: float) -> float:
        return round(min((abs((graus - a + 180.0) % 360.0 - 180.0) for a in angulos), default=180.0), CASAS)

    graus = max((k * 360.0 / DIRECOES for k in range(DIRECOES)), key=folga)
    return math.cos(math.radians(graus)), math.sin(math.radians(graus))
