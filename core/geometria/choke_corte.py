"""O corte ESQUEMÁTICO de um choke de gaiola em ângulo — a aba Model da análise «choke_abertura» (DNV-RP-O501,
secção 4.12.3, Figura 4-8: a orientação vale para chokes de obturador e gaiola e de gaiola e luva).

A análise da abertura mínima não tem nenhuma dimensão do choke (as entradas são P1, P2, ρ_1,m, ρ_2,m e a carga de
areia): o desenho é um ESQUEMA, sem escala e sem cota, que mostra onde cada grandeza da conta está — P1 na entrada,
P2 na saída e o estrangulamento (V_c) nas janelas da gaiola. Todas as medidas abaixo são do esquema, em múltiplos do
diâmetro da linha desenhada (D_ESQ = 1 m do papel), e nenhuma entra em conta. A posição do obturador é ilustrativa:
ela NÃO representa a abertura (o Cv da guarnição contra o curso do obturador depende do projeto da guarnição, que a
análise não tem); a nota do desenho diz isso.

O corte é o plano vertical que contém a entrada (x para a direita, y para cima; o eixo da gaiola é x = 0): a entrada
horizontal pela esquerda, a galeria entre o corpo e a gaiola, as janelas da gaiola, o furo da gaiola com o obturador
guiado por dentro e a haste que sai pelo castelo, e a saída para baixo pelo furo da gaiola. As MESMAS medidas
servem à vista 3D (core/geometria/choke_3d.py), que gira o corpo, a gaiola e o obturador em volta do eixo x = 0.
"""
from __future__ import annotations

from core.geometria.primitivas import Desenho, Linha, Poligono, Rotulo, Seta

# ---- as medidas do esquema [m do papel] (nenhuma é dado: a nota do desenho diz) ----------------------------------
R_LINHA = 0.5                   # o raio interno da entrada e da saída (D_ESQ = 1)
R_CAVIDADE = 1.5                # o raio da cavidade do corpo (a galeria fica entre ele e a gaiola)
MEIA_ALTURA_CAVIDADE = 1.5      # a cavidade vai de y = −1.5 a y = +1.5
PAREDE = 0.3                    # a espessura da parede do corpo, do fundo e do castelo
R_GAIOLA_INTERNO = 0.5          # o furo da gaiola (o mesmo da saída)
R_GAIOLA_EXTERNO = 0.65
TOPO_GAIOLA = 1.0               # a gaiola vai do fundo da cavidade (y = −1.5) a y = +1.0
JANELAS = ((-0.9, -0.5), (-0.3, 0.1))   # as faixas de y das duas fileiras de janelas da gaiola
R_OBTURADOR = 0.48
BASE_OBTURADOR = -0.4           # ilustrativa: a fileira de cima tapada, a de baixo aberta (não é a abertura)
TOPO_OBTURADOR = 1.2
R_HASTE = 0.08
R_FURO_HASTE = 0.1              # o furo do castelo por onde a haste sai
TOPO_HASTE = 2.6
X_ENTRADA = -6.0                # onde a entrada desenhada começa (longe: o texto de P1 cabe antes do corpo)
Y_SAIDA = -5.0                  # onde a saída desenhada termina
SETA = 0.6                      # o comprimento das setas do escoamento
X_TEXTOS = 2.4                  # a coluna dos nomes das peças, à direita do corpo
X_GALERIA = -1.1                # onde o caminho do escoamento desce pela galeria

COMPONENTE = "choke_abertura"


def _retangulo(x0: float, x1: float, y0: float, y1: float) -> Poligono:
    return Poligono(((x0, y0), (x1, y0), (x1, y1), (x0, y1)))


def _parede_com_vaos(x0: float, x1: float, y0: float, y1: float,
                     vaos: tuple[tuple[float, float], ...]) -> list[Poligono]:
    """A parede vertical de x0 a x1 e de y0 a y1, cortada nos vãos (faixas de y, em ordem, dentro de [y0, y1])."""
    pecas = []
    baixo = y0
    for a, b in vaos:
        pecas.append(_retangulo(x0, x1, baixo, a))
        baixo = b
    pecas.append(_retangulo(x0, x1, baixo, y1))
    return pecas


def _chamada(desenho: Desenho, de: tuple[float, float], y_texto: float, chave: str) -> None:
    """A linha de chamada da peça até o nome dela, na coluna X_TEXTOS."""
    desenho.add(Linha(de, (X_TEXTOS, y_texto), "tangente"), Rotulo((X_TEXTOS, y_texto), chave))


def desenhar(p1_bara: float, p2_bara: float) -> Desenho:
    """O corte esquemático com P1 [bara] na entrada e P2 [bara] na saída (os textos levam os valores da análise)."""
    des = Desenho(COMPONENTE)
    c, h, e = R_CAVIDADE, MEIA_ALTURA_CAVIDADE, PAREDE
    # o corpo: as paredes, o fundo com o furo da saída e o castelo com o furo da haste
    des.add(*_parede_com_vaos(-c - e, -c, -h - e, h + e, ((-R_LINHA, R_LINHA),)))
    des.add(_retangulo(c, c + e, -h - e, h + e))
    des.add(_retangulo(-c, -R_LINHA, -h - e, -h), _retangulo(R_LINHA, c, -h - e, -h))
    des.add(_retangulo(-c, -R_FURO_HASTE, h, h + e), _retangulo(R_FURO_HASTE, c, h, h + e))
    # a entrada e a saída (as paredes da linha) com as linhas de centro
    des.add(Linha((X_ENTRADA, -R_LINHA), (-c - e, -R_LINHA)), Linha((X_ENTRADA, R_LINHA), (-c - e, R_LINHA)),
            Linha((X_ENTRADA, 0.0), (0.0, 0.0), "eixo"))
    des.add(Linha((-R_LINHA, -h - e), (-R_LINHA, Y_SAIDA)), Linha((R_LINHA, -h - e), (R_LINHA, Y_SAIDA)),
            Linha((0.0, TOPO_HASTE), (0.0, Y_SAIDA), "eixo"))
    # a gaiola (as duas paredes do corte, com as janelas) e o obturador com a haste
    for x0, x1 in ((-R_GAIOLA_EXTERNO, -R_GAIOLA_INTERNO), (R_GAIOLA_INTERNO, R_GAIOLA_EXTERNO)):
        des.add(*_parede_com_vaos(x0, x1, -h, TOPO_GAIOLA, JANELAS))
    des.add(_retangulo(-R_OBTURADOR, R_OBTURADOR, BASE_OBTURADOR, TOPO_OBTURADOR),
            _retangulo(-R_HASTE, R_HASTE, TOPO_OBTURADOR, TOPO_HASTE))
    # o caminho do escoamento: a entrada, a galeria, a janela de baixo, o furo da gaiola e a saída
    meio_janela = (JANELAS[0][0] + JANELAS[0][1]) / 2.0
    caminho = ((X_ENTRADA + SETA, 0.0), (X_GALERIA, 0.0), (X_GALERIA, meio_janela), (0.0, meio_janela),
               (0.0, Y_SAIDA + SETA))
    des.add(*(Linha(a, b, "trajetoria") for a, b in zip(caminho, caminho[1:])))
    des.add(Seta((X_ENTRADA, 0.0), (X_ENTRADA + SETA, 0.0)), Seta((0.0, Y_SAIDA + SETA), (0.0, Y_SAIDA)))
    # os textos: P1 e P2 com os valores da análise, e os nomes das peças com as linhas de chamada
    des.add(Rotulo((X_ENTRADA, R_LINHA + 0.9), "des.choke.entrada", (("p1", p1_bara),)),
            Rotulo((R_LINHA + 0.3, Y_SAIDA + 1.2), "des.choke.saida", (("p2", p2_bara),)))
    _chamada(des, (c + e / 2.0, h + e / 2.0), h + 1.0, "des.choke.corpo")
    _chamada(des, ((R_GAIOLA_INTERNO + R_GAIOLA_EXTERNO) / 2.0, TOPO_GAIOLA - 0.2), 0.9, "des.choke.gaiola")
    _chamada(des, (R_OBTURADOR / 2.0, (BASE_OBTURADOR + TOPO_OBTURADOR) / 2.0), 0.1, "des.choke.obturador")
    _chamada(des, (R_GAIOLA_EXTERNO, meio_janela), -0.9, "des.choke.janelas")
    des.notas.append("des.nota.choke_esquema")
    des.notas.append("des.nota.choke_obturador")
    return des
