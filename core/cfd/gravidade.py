"""A GRAVIDADE no domínio do CFD, que puxa a areia (o escoamento de densidade constante não a sente: core/cfd/contorno.py).

Uma rota e um riser têm o z para cima (core/geometria/rota.py, riser.py). Um componente calculado sozinho não tem posição: a análise de
erosão não a pede, e a linha de centro dele começa na origem, com o escoamento em +x e a mudança de direção para +y (core/cfd/tracado.py).
A posição é uma entrada da análise de CFD, dita pelo que o fluido faz:

    deitado          a entrada na horizontal, e a curva também, num plano horizontal
    entra_subindo    a entrada para cima; depois de uma curva de 90°, a horizontal
    entra_descendo   a entrada para baixo
    vira_para_cima   a entrada na horizontal, e a curva para cima
    vira_para_baixo  a entrada na horizontal, e a curva para baixo

A gravidade é a normal, 9.80665 m/s² (a 3.ª Conferência Geral de Pesos e Medidas, 1901).
"""
from __future__ import annotations

from core.geometria.malha3d import Ponto3, vezes

G_NORMAL = 9.80665            # [m/s²]
DEITADO, ENTRA_SUBINDO, ENTRA_DESCENDO, VIRA_PARA_CIMA, VIRA_PARA_BAIXO = POSICOES = (
    "deitado", "entra_subindo", "entra_descendo", "vira_para_cima", "vira_para_baixo")
# a posição → para onde aponta o «para baixo» na linha de centro de um componente sozinho
_PARA_BAIXO: dict[str, Ponto3] = {DEITADO: (0.0, 0.0, -1.0), ENTRA_SUBINDO: (-1.0, 0.0, 0.0), ENTRA_DESCENDO: (1.0, 0.0, 0.0),
                                  VIRA_PARA_CIMA: (0.0, -1.0, 0.0), VIRA_PARA_BAIXO: (0.0, 1.0, 0.0)}


def vetor(posicao: str, isolado: bool) -> Ponto3:
    """[m/s²]. `isolado`: a base é uma análise de erosão, e não uma rota nem um riser."""
    return vezes(G_NORMAL, _PARA_BAIXO[posicao if isolado else DEITADO])
