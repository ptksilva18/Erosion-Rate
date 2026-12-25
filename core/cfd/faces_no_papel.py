"""AS FACES de um desenho 2D do CFD e o MAPA de cores de um campo nelas (core/geometria/suave.py), para os papéis de core/cfd/papel_campo.py. As faces e os
nós delas são os mesmos para qualquer campo e qualquer instante: contam-se uma vez.

NA PAREDE o campo pode ter um valor que se sabe. A velocidade é zero nela toda; uma equação do usuário tem o seu em cada face da parede, e o de um nó é a média
das que se encostam nas células em volta dele, com os pesos dos outros nós.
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

    def so(self, quais: np.ndarray) -> FacesNoPapel:
        """Só algumas das faces, `quais` (Q,): se cada uma fica."""
        return self if quais.all() else FacesNoPapel(self.quadrilateros[quais], self.celulas[quais], self.parede)

    def nos_da_parede(self, na_parede: np.ndarray) -> np.ndarray:
        """(N,): o valor dos nós da parede; nan nos outros, e naqueles em que não se sabe. `na_parede` (Q,): o que o campo tem na parede da célula de cada
        face, com nan numa que não encosta nela."""
        sabe = np.flatnonzero(np.isfinite(na_parede))
        saida, numeros = np.full(len(self.nos.pontos), np.nan), self.nos.numeros[sabe]
        if len(sabe):
            usados = np.zeros(len(saida), dtype=bool)
            usados[numeros] = True
            quais = usados & self._na_parede
            saida[quais] = suave.nos_valores(suave.Nos(numeros, self.nos.pontos), na_parede[sabe], self._areas[sabe], self.celulas[sabe])[quais]
        return saida

    def mapa(self, valores: np.ndarray, exibicao: Exibicao, na_parede: float | np.ndarray | None = None, faixa: Faixa | None = None) -> Mapa:
        """`na_parede`: o valor que o campo tem nela, quando se sabe, um número ou o de cada face (`nos_da_parede`); onde não se sabe, o nó da parede fica com
        a média das células que se encostam nele. `faixa`: a de muitos mapas seguidos (core/cfd/instantes_corte.py); sem ela, a que a `exibicao` pede para
        este."""
        if not exibicao.suave:
            return Mapa(self.quadrilateros, valores, exibicao.faixa.em(valores) if faixa is None else faixa, linhas=exibicao.linhas)
        nos_nos = suave.nos_valores(self.nos, valores, self._areas, self.celulas)
        if isinstance(na_parede, np.ndarray):
            sabidos = self.nos_da_parede(na_parede)
            nos_nos = np.where(np.isnan(sabidos), nos_nos, sabidos)
        elif na_parede is not None:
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
