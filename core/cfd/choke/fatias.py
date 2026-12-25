"""O QUE UM CORTE MOSTRA do corpo de um choke (core/cfd/retalho.py), em dois planos do referencial dele (core/cfd/guarnicao.py):
    pelo eixo        o da linha de entrada e da gaiola, Y = 0
    o da seção       perpendicular ao eixo da gaiola, no meio da parte aberta da primeira fileira de janelas, visto do lado oposto ao da saída: o
                     escoamento chega pela esquerda
Nenhum dos dois é uma linha da malha: as células saem cortadas (core/cfd/fatia.py).
"""
from __future__ import annotations

import numpy as np

from core.cfd import fatia, retalho, tetraedros
from core.cfd.choke.malha_choke import MalhaComChoke
from core.cfd.guarnicao import Medidas
from core.cfd.malha_bloco import FACES_DO_HEXAEDRO
from core.cfd.retalho import PlanoDaSecao, Retalho, Trecho


def altura_da_secao(m: Medidas) -> float:
    """O Z dela [m]."""
    embaixo = m.fileiras[0] - m.raio_janela
    return (embaixo + min(m.fileiras[0] + m.raio_janela, m.obturador)) / 2.0


@retalho.plano_da_secao.register
def plano_da_secao(malha: MalhaComChoke) -> PlanoDaSecao:
    x, y, z = np.array(malha.eixos)
    return PlanoDaSecao(np.array(malha.origem) + altura_da_secao(malha.medidas) * z, x, y)


@retalho.no_plano.register
def no_plano(malha: MalhaComChoke, pelo_eixo: bool, _trecho: Trecho | None = None) -> list[Retalho]:
    _x, y, z = np.array(malha.eixos)
    origem, normal = (np.array(malha.origem), y) if pelo_eixo else (plano_da_secao(malha).centro, z)
    celulas = malha.celulas[malha.n_dos_tubos:]
    f = fatia.cortar(malha.pontos(), celulas, origem, normal)
    lados, celula, face = f.segmentos()
    na_parede = malha.borda_das_avulsas[celula, face] <= tetraedros.PAREDE
    # um lado que não é da parede está em duas células, e conta-se uma vez
    dentro = np.flatnonzero(~na_parede)
    nos = np.sort(celulas[celula[dentro, None], FACES_DO_HEXAEDRO[face[dentro]]], axis=1)
    _nos, primeiro = np.unique(nos, axis=0, return_index=True)
    quadrilateros, donas = f.quadrilateros()
    return [Retalho(list(lados[dentro[primeiro]]), quadrilateros, np.stack([donas, donas], axis=1), [], list(lados[na_parede]))]
