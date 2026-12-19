"""A vista 3D ESQUEMÁTICA do choke de gaiola em ângulo (a aba Model da análise «choke_abertura»): as MESMAS medidas
do corte 2D (core/geometria/choke_corte.py), em metros do papel, sem escala e sem dado — o eixo da gaiola é o eixo
vertical x = y = 0 (z para cima), a entrada vem de −y pelo plano x = 0 (o x do corte 2D é o y daqui; o y do 2D é o z)
e a saída desce pelo furo da gaiola. A entrada por −y fica na metade TIRADA do corte e, na vista do ajuste, corre
para a direita e para a frente: o texto de P1, que sai para a direita do seu ponto, fica livre do corpo (pela −x ele
cobria o tubo da entrada; captura da janela real).

O corpo, o fundo, o castelo e a gaiola saem CORTADOS (malha3d.setor_anular): fica a parte entre φ = PHI_CORTE e
φ = PHI_CORTE + 180°, e a metade voltada para a câmera do «Fit view» (que olha de −x, −y e de cima, como no
isométrico; gui/vista3d/vista3d.py) é tirada, para o obturador, o furo da gaiola e as janelas se verem. As janelas
são marcas na gaiola (a cor escura, um pouco além das faces da gaiola) a cada PASSO_JANELAS graus na metade que
fica, nas duas fileiras do corte 2D; a quantidade e a largura são do esquema. O obturador e a haste são inteiros.

Cada peça leva o seu `item` (as cores da tela, CORES em gui/desenhos/vista_modelo.py): CORPO, GAIOLA, OBTURADOR,
JANELAS e LINHAS (a entrada e a saída). O caminho do escoamento é a linha (`Linha3D`) da entrada à saída pela
galeria e pela janela de baixo, como no 2D. Os textos dizem P1 na entrada e P2 na saída com os valores da análise.
"""
from __future__ import annotations

import math

from core.geometria import choke_corte as c2
from core.geometria import malha3d as m
from core.geometria.cena3d import Cena3D, Linha3D, Peca3D, Rotulo3D

CORPO, GAIOLA, OBTURADOR, JANELAS, LINHAS = 0, 1, 2, 3, 4
PHI_CORTE = -45.0                 # a parte que fica: de −45° a 135° (a metade de trás para a câmera do ajuste)
LARGURA_JANELA = 20.0             # [°] a largura de uma janela desenhada (esquema)
PASSO_JANELAS = 45.0              # [°] entre os centros das janelas
FOLGA_JANELA = 0.01               # [m do papel] quanto a marca da janela passa das faces da gaiola (o pixel é dela)


def _centros_janelas() -> list[float]:
    """Os ângulos dos centros das janelas que cabem INTEIRAS na metade que fica."""
    centros = []
    phi = PHI_CORTE + PASSO_JANELAS
    while phi + LARGURA_JANELA / 2.0 <= PHI_CORTE + 180.0:
        if phi - LARGURA_JANELA / 2.0 >= PHI_CORTE:
            centros.append(phi)
        phi += PASSO_JANELAS
    return centros


def cena_choke(p1_bara: float, p2_bara: float) -> Cena3D:
    cena = Cena3D("choke", None)
    c, h, e = c2.R_CAVIDADE, c2.MEIA_ALTURA_CAVIDADE, c2.PAREDE
    corte = (PHI_CORTE, PHI_CORTE + 180.0)
    eixo = (0.0, 0.0)

    def peca(item: int, malha: m.Malha) -> None:
        cena.pecas.append(Peca3D("choke", item, malha))

    # o corpo (a parede, o fundo com o furo da saída, o castelo com o furo da haste), cortado
    peca(CORPO, m.setor_anular(eixo, -h, h, c, c + e, *corte))
    peca(CORPO, m.setor_anular(eixo, -h - e, -h, c2.R_LINHA, c + e, *corte))
    peca(CORPO, m.setor_anular(eixo, h, h + e, c2.R_FURO_HASTE, c + e, *corte))
    # a gaiola, cortada, com as marcas das janelas nas duas fileiras
    peca(GAIOLA, m.setor_anular(eixo, -h, c2.TOPO_GAIOLA, c2.R_GAIOLA_INTERNO, c2.R_GAIOLA_EXTERNO, *corte))
    for z0, z1 in c2.JANELAS:
        for phi in _centros_janelas():
            peca(JANELAS, m.setor_anular(eixo, z0, z1, c2.R_GAIOLA_INTERNO - FOLGA_JANELA,
                                         c2.R_GAIOLA_EXTERNO + FOLGA_JANELA,
                                         phi - LARGURA_JANELA / 2.0, phi + LARGURA_JANELA / 2.0))
    # o obturador e a haste, inteiros
    peca(OBTURADOR, m.setor_anular(eixo, c2.BASE_OBTURADOR, c2.TOPO_OBTURADOR, 0.0, c2.R_OBTURADOR, 0.0, 360.0))
    peca(OBTURADOR, m.setor_anular(eixo, c2.TOPO_OBTURADOR, c2.TOPO_HASTE, 0.0, c2.R_HASTE, 0.0, 360.0))
    # a entrada (até a parede da cavidade) e a saída (do fundo para baixo)
    peca(LINHAS, m.tronco((0.0, c2.X_ENTRADA, 0.0), (0.0, -c, 0.0), c2.R_LINHA, c2.R_LINHA))
    peca(LINHAS, m.tronco((0.0, 0.0, -h - e), (0.0, 0.0, c2.Y_SAIDA), c2.R_LINHA, c2.R_LINHA))
    # o caminho do escoamento, como no corte 2D (o y do 2D é o z daqui)
    meio_janela = (c2.JANELAS[0][0] + c2.JANELAS[0][1]) / 2.0
    caminho = ((0.0, c2.X_ENTRADA, 0.0), (0.0, c2.X_GALERIA, 0.0), (0.0, c2.X_GALERIA, meio_janela),
               (0.0, 0.0, meio_janela), (0.0, 0.0, c2.Y_SAIDA))
    cena.linhas.append(Linha3D(caminho, LINHAS))
    # os textos: P1 sobre o começo da entrada, P2 no fim da saída, a gaiola e as janelas num ponto delas do lado DIREITO
    # da vista do ajuste (o corte em φ = PHI_CORTE fica à direita de quem olha de −x, −y; o texto sai para a direita do
    # ponto) e o corpo no canto de cima do lado ESQUERDO (φ = PHI_CORTE + 180°): à direita, embaixo, o texto cobria a
    # entrada (captura da janela real)
    direita = (math.cos(math.radians(PHI_CORTE)), math.sin(math.radians(PHI_CORTE)), 0.0)
    esquerda = (-direita[0], -direita[1], 0.0)
    cena.rotulos += [
        Rotulo3D((0.0, c2.X_ENTRADA, c2.R_LINHA), "des.choke.entrada", (("p1", p1_bara),)),
        Rotulo3D((0.0, 0.0, c2.Y_SAIDA), "des.choke.saida", (("p2", p2_bara),)),
        Rotulo3D(m.soma(m.vezes(c + e, esquerda), (0.0, 0.0, h + e)), "des.choke.corpo"),
        Rotulo3D(m.soma(m.vezes(c2.R_GAIOLA_EXTERNO, direita), (0.0, 0.0, c2.TOPO_GAIOLA)), "des.choke.gaiola"),
        Rotulo3D((0.0, 0.0, c2.TOPO_HASTE), "des.choke.obturador"),
        Rotulo3D((c2.R_GAIOLA_EXTERNO, 0.0, meio_janela), "des.choke.janelas"),
    ]
    cena.notas += [("des.nota.choke_esquema", ()), ("des.nota.choke_obturador", ()), ("des3d.nota.choke_corte", ())]
    return cena
