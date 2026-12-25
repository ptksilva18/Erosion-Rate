"""UM CHOKE nos desenhos do corte (core/cfd/desenho.py, core/cfd/cena.py), no tamanho e na forma verdadeiros: core/cfd/guarnicao.py.

NO PAPEL é o corte pelo plano dos eixos da linha de entrada e da gaiola. Uma janela cujo eixo faz o ângulo β com esse plano mostra nele, à distância r do
eixo da gaiola, a altura 2·√(a² − r²·sen² β), com a o raio dela: a que o plano não atravessa não aparece, e a que ele atravessa só por dentro é um rebaixo.

EM 3D o corpo sai cortado pela metade (core/geometria/malha3d.setor_anular), para a gaiola e as janelas se verem. A espessura da parede do corpo é do
desenho: a análise não a tem. O obturador sai por cima dela. A borda de cada janela é a linha exata em que o furo dela corta a parede de fora da gaiola.
"""
from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np

from core.cfd.guarnicao import Medidas
from core.geometria.malha3d import LADOS, Malha, Ponto3, setor_anular, tronco, vetorial, vezes
from core.geometria.primitivas import Linha, Peca, Poligono, Ponto

PASSOS = 24                      # os pontos da borda de uma janela, no papel, de uma parede da gaiola à outra
ESPESSURA_D = 0.08               # a da parede do corpo desenhada, em diâmetros da linha de entrada
FORA_DA_GAIOLA = 2.0e-3          # quanto a marca de uma janela fica por cima da parede da gaiola, em partes do raio dela
METADE = (180.0, 360.0)          # a metade do corpo que fica [°], a do lado de Y negativo: a de baixo num choke sozinho, para quem olha de cima ver a gaiola
GAIOLA, OBTURADOR, JANELAS = -1, -2, -3      # os itens das peças que não têm a cor da perda


# ---- no papel -----------------------------------------------------------------------------------------------------------------------------------------
def no_corte(m: Medidas, papel: Callable[[float, float], Ponto]) -> list[Peca]:
    """As paredes e os sólidos do plano Y = 0. `papel`: de (X, Z), no referencial do choke, para o do desenho."""
    r_c, r_o, r_i, teto, meia = m.raio_corpo, m.raio_gaiola, m.raio_furo, m.altura / 2.0, m.d / 2.0

    def linha(a: Ponto, b: Ponto, estilo: str = "parede") -> Linha:
        return Linha(papel(*a), papel(*b), estilo)

    comeco = -r_c - m.comprimento_boca
    pecas: list[Peca] = [linha((comeco, z), (-r_c, z)) for z in (-meia, meia)]
    pecas += [linha((x * r_o, z), (x * r_c, z)) for x in (-1.0, 1.0) for z in (m.piso, teto)]
    pecas += [linha((-r_c, a), (-r_c, b), "erosao") for a, b in ((m.piso, -meia), (meia, teto))]
    pecas.append(linha((r_c, m.piso), (r_c, teto), "erosao"))
    pecas += [linha((x * r_i, m.piso), (x * r_i, m.fim_do_furo)) for x in (-1.0, 1.0)]
    for x in (-1.0, 1.0):
        pecas += [Poligono(tuple(papel(x * r, z) for r, z in pedaco)) for pedaco in _parede_da_gaiola(m, x)]
    if m.obturador < teto:
        pecas.append(Poligono(tuple(papel(x, z) for x, z in ((-r_i, m.obturador), (r_i, m.obturador), (r_i, teto), (-r_i, teto)))))
    return pecas


def _parede_da_gaiola(m: Medidas, lado: float) -> list[list[Ponto]]:
    """Os pedaços dela de um lado do eixo, X = lado·r, cada um com os cantos (r, Z) em volta."""
    a, r_i, r_o, teto = m.raio_janela, m.raio_furo, m.raio_gaiola, m.altura / 2.0
    # o seno do ângulo entre o plano e a janela que ele atravessa deste lado: duas não se tocam na parede de dentro, e não há mais de uma. As outras
    # fileiras têm as janelas nos mesmos ângulos
    senos = [abs(math.sin(theta)) for theta in m.janelas if -lado * math.cos(theta) > 0.0 and abs(math.sin(theta)) * r_i < a]
    pedacos: list[list[Ponto]] = []
    volta: list[Ponto] = [(r_o, m.piso), (r_i, m.piso)]
    for z in m.fileiras if senos else ():
        ate = min(r_o, a / senos[0]) if senos[0] > 0.0 else r_o             # onde a janela sai do plano
        r = np.linspace(r_i, ate, PASSOS + 1)
        alto = np.sqrt(np.maximum(a * a - (r * senos[0]) ** 2, 0.0))
        embaixo, em_cima = (list(zip(r.tolist(), (z + sinal * alto).tolist())) for sinal in (-1.0, 1.0))
        if ate < r_o:                                                       # um rebaixo: a parede continua por fora dele
            volta += embaixo + em_cima[-2::-1]
        else:
            pedacos.append(volta + embaixo)
            volta = em_cima[::-1]
    return [*pedacos, [*volta, (r_i, teto), (r_o, teto)]]


# ---- em 3D -----------------------------------------------------------------------------------------------------------------------------------------------
def malhas(m: Medidas, item: int, origem: Ponto3, chega: Ponto3, sai: Ponto3) -> list[tuple[int, Malha]]:
    """(o item, a malha) de cada peça. `item`: o do choke na base; `origem`: o cruzamento dos eixos [m]; `chega` e `sai`: o sentido do escoamento na
    linha de entrada e no furo."""
    e, teto, eixo, r_i = ESPESSURA_D * m.d, m.altura / 2.0, (0.0, 0.0), m.raio_furo
    fora = m.raio_corpo + e
    pecas = [(item, setor_anular(eixo, m.piso, teto, m.raio_corpo, fora, *METADE)), (item, setor_anular(eixo, m.piso - e, m.piso, r_i, fora, *METADE)),
             (item, setor_anular(eixo, teto, teto + e, 0.0, fora, *METADE)),
             (item, tronco((0.0, 0.0, m.piso), (0.0, 0.0, m.fim_do_furo), r_i, r_i)),
             (item, tronco((-m.raio_corpo - m.comprimento_boca, 0.0, 0.0), (-m.raio_corpo, 0.0, 0.0), m.d / 2.0, m.d / 2.0)),
             (GAIOLA, setor_anular(eixo, m.piso, teto, r_i, m.raio_gaiola, 0.0, 360.0))]
    if m.obturador < teto:
        pecas.append((OBTURADOR, setor_anular(eixo, m.obturador, teto + 2.0 * e, 0.0, r_i, 0.0, 360.0)))
    pecas += [(JANELAS, _marca(m, z, theta)) for z in m.fileiras for theta in m.janelas]
    z = vezes(-1.0, sai)
    eixos = np.array([chega, vetorial(z, chega), z])
    return [(qual, Malha(tuple(tuple(p) for p in (np.array(peca.vertices) @ eixos + np.array(origem)).tolist()), peca.faces)) for qual, peca in pecas]


def _marca(m: Medidas, z: float, theta: float) -> Malha:
    """A janela na parede de fora da gaiola: a distância ao plano do eixo dela é r·sen(ângulo a partir dela), e a volta é um círculo visto de frente."""
    r, phi = m.raio_gaiola, 2.0 * math.pi * np.arange(LADOS) / LADOS
    do_meio = np.concatenate([[0.0], np.arcsin(m.raio_janela * np.cos(phi) / r)])
    alto = np.concatenate([[0.0], m.raio_janela * np.sin(phi)])
    fora, angulo = r * (1.0 + FORA_DA_GAIOLA), theta + do_meio
    pontos = np.stack([-fora * np.cos(angulo), fora * np.sin(angulo), z + alto], axis=1)
    # com θ para a direita e Z para cima, o sentido anti-horário é o de quem olha para o eixo: a normal sai da gaiola
    return Malha(tuple(tuple(p) for p in pontos.tolist()), tuple((0, 1 + (k + 1) % LADOS, 1 + k) for k in range(LADOS)))

