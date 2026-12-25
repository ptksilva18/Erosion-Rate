"""AS FACES de um desenho 2D do CFD e o MAPA de cores de um campo nelas (core/geometria/suave.py), para os desenhos de core/cfd/desenho_campos.py e
core/cfd/instantes_corte.py. As faces e os nós delas são os mesmos para qualquer campo e qualquer instante: contam-se uma vez.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property

import numpy as np

from core.geometria import suave
from core.geometria.exibicao import Exibicao
from core.geometria.faixa import Faixa
from core.geometria.primitivas import Mapa, Tracado


@dataclass(frozen=True)
class FacesNoPapel:
    quadrilateros: np.ndarray        # (Q, 4, 2) [m]
    celulas: np.ndarray              # (Q,): um número por célula: o mesmo nos pedaços em que uma cortada pelo plano se dividiu
    parede: np.ndarray               # (P, 2) [m]: os pontos das linhas que são a parede

    @cached_property
    def nos(self) -> suave.Nos:
        return suave.nos(self.quadrilateros)

    @cached_property
    def _areas(self) -> np.ndarray:
        return suave.areas(self.quadrilateros)

    @cached_property
    def _na_parede(self) -> np.ndarray:
        return suave.nos_em(self.nos, self.parede)

    def mapa(self, valores: np.ndarray, exibicao: Exibicao, na_parede: float | None = None, faixa: Faixa | None = None) -> Mapa:
        """`na_parede`: o valor que o campo tem nela, quando se sabe; sem ele, o nó da parede fica com a média das células que se encostam nele. `faixa`: a
        de muitos mapas seguidos (core/cfd/instantes_corte.py); sem ela, a que a `exibicao` pede para este."""
        if not exibicao.suave:
            return Mapa(self.quadrilateros, valores, exibicao.faixa.em(valores) if faixa is None else faixa, linhas=exibicao.linhas)
        nos_nos = suave.nos_valores(self.nos, valores, self._areas, self.celulas)
        if na_parede is not None:
            nos_nos[self._na_parede] = na_parede
        return Mapa(self.quadrilateros, valores, exibicao.faixa.em(valores, nos_nos) if faixa is None else faixa,
                    suave.triangulos(self.nos, nos_nos, valores), exibicao.linhas)


def pontos_de(tracados: list[Tracado]) -> np.ndarray:
    """(P, 2) [m]: os de todas as linhas deles."""
    return np.array([p for tracado in tracados for linha in tracado.linhas for p in linha], dtype=float).reshape(-1, 2)


def numeradas(inteiras: int, pedacos: list[np.ndarray]) -> np.ndarray:
    """As `celulas` de um desenho com `inteiras` faces que são cada uma de uma célula e, depois, os `pedacos`: (n, 2) as células de cada um."""
    if not pedacos:
        return np.arange(inteiras)
    return np.concatenate([np.arange(inteiras), inteiras + np.unique(np.concatenate(pedacos), axis=0, return_inverse=True)[1].reshape(-1)])
