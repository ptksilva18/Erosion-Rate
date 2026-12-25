"""A FORMA DA MALHA em volta da haste: os números de core/cfd/sonda/desenho.py que saem do tubo, da haste e dos tamanhos da malha, e o que ela não comporta.

DE ONDE VÊM. O desenho tem nove medidas livres. Com r o raio da haste, y_t a altura do meio da ponta e α o ângulo dela, tudo em diâmetros do tubo, elas são as
que deixam pequena a maior não ortogonalidade da malha, o que o verificador do solver recusa acima de 70°: procuraram-se em 18 hastes, uma por uma, e depois
uma regra só para todas (BUGS.md §49). Elas não mexem em medida nenhuma da haste nem do tubo: só em onde os pontos de dentro do fluido ficam.

    a folga da haste à caixa        FOLGA·(1 − e^(−r/FOLGA_R))·max(1, tan α)^0.6
    a meia largura do núcleo        b = max(B0 + B_R·r − B_Y·|y_t|, a caixa + PAREDE_DO_NUCLEO)
    a altura do meio dele           c = C_Y·y_t, sem deixar a ponta, com o que ela sobe e desce, a menos de PAREDE_DO_NUCLEO da borda dele

O QUE NÃO CABE. A haste mais fina ou mais grossa que RAIOS, a ponta que chega a mais de ALTURA_MAXIMA do eixo do tubo, contando o que a face dela sobe e desce,
o ângulo acima de ANGULO_MAXIMO, e o que faz a face de uma haste grossa subir e descer mais que SOBE_MAXIMO: dentro desses limites a regra foi medida, e fora
deles a malha se torce.

AS FACES EM VOLTA DO TUBO são também as fileiras do núcleo, e as fileiras crescem de h1, na ponta, até a borda dele. `faces_em_volta` põe as que faltam para
nenhuma crescer mais que CRESCIMENTO_MAXIMO vezes a anterior.
"""
from __future__ import annotations

import math

from core.cfd import secao_malha
from core.cfd.haste import Haste
from core.cfd.secao_malha import Secao
from core.cfd.sonda.desenho import Desenho
from core.dnv.avisos import ErroEntrada

FOLGA, FOLGA_R, FOLGA_ALFA = 0.07, 0.03, 0.6
B0, B_R, B_Y = 0.19, 0.45, 0.10
C_Y = 0.57
PAREDE_DO_NUCLEO = 0.03
INCLINA, DE_LADO, ACOMPANHA = 0.30, 0.15, 0.30     # core/cfd/sonda/desenho.Desenho
MEIO_ANGULO = math.radians(16.0)
CANTO, CANTO_ALTO, CANTO_BAIXO = 40.0, -25.0, 5.0     # o ângulo da parede em que sai o raio do canto do núcleo, com a ponta no eixo [°], e quanto muda por D
ALCANCE_D = 1.8                                  # até onde a seção muda, a partir da caixa
MENOS_COLUNAS, FORA_DA_CAIXA = 6, 6               # as da caixa, e as do núcleo que ficam fora dela
RAIOS = (0.01, 0.15)                             # o raio da haste [D]
ALTURA_MAXIMA = 0.25                             # |y_t| + r·tan α [D]
ANGULO_MAXIMO = 60.0                             # [°]
SOBE_MAXIMO = 0.16                               # r·tan α [D]
CRESCIMENTO_MAXIMO = 1.4
QUARTO = 8                                       # as faces em volta são um múltiplo dele


def conferir(haste: Haste, d: float) -> None:
    """ErroEntrada quando a malha não comporta a haste num tubo de diâmetro `d` [m] (o docstring do módulo)."""
    menor, maior = (2.0 * x * d for x in RAIOS)
    if not menor <= 2.0 * haste.raio <= maior:
        raise ErroEntrada("erro.cfd.haste_diametro", valor=2.0e3 * haste.raio, minimo=menor * 1.0e3, maximo=maior * 1.0e3)
    angulo = min(ANGULO_MAXIMO, math.degrees(math.atan(SOBE_MAXIMO * d / haste.raio)))
    if haste.angulo_graus > angulo:
        raise ErroEntrada("erro.cfd.haste_angulo", valor=haste.angulo_graus, maximo=angulo, haste=2.0e3 * haste.raio)
    sobra = ALTURA_MAXIMA * d - haste.sobe
    if abs(haste.ponta) > sobra:
        raise ErroEntrada("erro.cfd.haste_insercao", valor=0.5 - haste.ponta / d, minimo=0.5 - sobra / d, maximo=0.5 + sobra / d)


def medidas(haste: Haste, d: float) -> tuple[float, float, float]:
    """(a meia largura da caixa, a do núcleo, a altura do meio dele) [m]."""
    r, y, sobe = haste.raio / d, haste.ponta / d, haste.sobe / d
    a = r + FOLGA * -math.expm1(-r / FOLGA_R) * max(1.0, haste.inclinacao) ** FOLGA_ALFA
    b = max(B0 + B_R * r - B_Y * abs(y), a + PAREDE_DO_NUCLEO)
    baixo, alto = y + sobe + PAREDE_DO_NUCLEO - b, y - sobe - PAREDE_DO_NUCLEO + b
    c = min(max(C_Y * y, baixo), alto) if baixo <= alto else y
    return a * d, b * d, c * d


def espessura_maxima(haste: Haste, d: float) -> float:
    """A das camadas da parede [m]: a que deixa entre elas e o canto do núcleo a largura de uma fileira da caixa."""
    a, b, c = medidas(haste, d)
    return d / 2.0 - math.hypot(abs(c) + b, b) - a / 4.0


def colunas(n_lado: int, a: float, b: float) -> int:
    """As células da caixa ao longo do tubo, e na largura, com `n_lado` no lado do núcleo e as medidas de `medidas`."""
    return min(n_lado - FORA_DA_CAIXA, max(MENOS_COLUNAS, 2 * round(n_lado * a / b / 2.0)))


def _abaixo(n_lado: int, haste: Haste, b: float, c: float) -> int:
    """As fileiras abaixo da ponta: a meio caminho entre a metade delas e a parte da altura do núcleo que fica ali."""
    return round(n_lado * ((haste.ponta - c + b) / (2.0 * b) + 0.5) / 2.0)


def faces_em_volta(haste: Haste, d: float, h1: float, n_volta: int) -> int:
    """As de que a malha precisa, `n_volta` ou mais (o docstring do módulo)."""
    _a, b, c = medidas(haste, d)
    while True:
        n_lado = n_volta // 4
        if n_lado >= MENOS_COLUNAS + FORA_DA_CAIXA:
            abaixo = _abaixo(n_lado, haste, b, c)
            lados = ((haste.ponta - c + b, abaixo), (c + b - haste.ponta, n_lado - abaixo))
            if all(h1 * (CRESCIMENTO_MAXIMO ** n - 1.0) / (CRESCIMENTO_MAXIMO - 1.0) >= x for x, n in lados):
                return n_volta
        n_volta += QUARTO


def _camadas(comprimento: float, h1: float, g: float) -> int:
    """Quantas, a primeira de altura h1 e cada uma g vezes a anterior, cobrem `comprimento`."""
    return max(1, math.ceil(math.log1p(comprimento * (g - 1.0) / h1) / math.log(g) - 1.0e-9))


def desenhar(secao: Secao, d: float, haste: Haste, alcance: float) -> Desenho:
    """`alcance` [m]: até onde a seção pode mudar, a partir da caixa."""
    a, b, c = medidas(haste, d)
    y, h1, g, n = haste.ponta / d, secao.h1, secao.crescimento, secao.n_lado
    miolo = secao_malha.CANTO * math.sqrt(0.5)                             # a meia largura do quadrado, em raios da haste

    def canto(altura: float) -> float:
        return CANTO + (CANTO_ALTO if altura > 0.0 else CANTO_BAIXO) * altura

    return Desenho(secao, d / 2.0, haste, a, b, c, colunas(n, a, b), _abaixo(n, haste, b, c),
                   n_fora=_camadas(math.sqrt(2.0) * a - haste.raio, h1, g), n_dentro=_camadas((1.0 - miolo) * haste.raio, h1, g),
                   alcance=min(ALCANCE_D * d, alcance), inclina=INCLINA, de_lado=DE_LADO, meio_angulo=MEIO_ANGULO, acompanha=ACOMPANHA,
                   cantos=(math.radians(canto(y)), math.radians(180.0 - canto(-y))))
