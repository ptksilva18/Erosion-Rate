"""AS FACES de um desenho 2D do CFD e o MAPA de cores de um campo nelas (core/geometria/suave.py), para os papéis de core/cfd/papel_campo.py. As faces e os
nós delas são os mesmos para qualquer campo e qualquer instante: contam-se uma vez.

NA PAREDE o campo pode ter um valor que se sabe. A velocidade é zero nela toda; uma equação do usuário tem o seu em cada face da parede, e o de um nó é a média
das que se encostam nas células em volta dele, com os pesos dos outros nós.

OS VALORES de um campo num papel são um por face e, depois deles, um por célula em volta das que o plano corta pelo meio, quando ele corta alguma: é das
células em volta que saem as cores suaves dali (core/cfd/no_corte.py).
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property

import numpy as np

from core.cfd.no_corte import NoCorte
from core.geometria import suave
from core.geometria.exibicao import Exibicao
from core.geometria.faixa import Faixa
from core.geometria.primitivas import Mapa, Tracado


@dataclass(frozen=True)
class FacesNoPapel:
    quadrilateros: np.ndarray        # (Q, 4, 2) [m]
    celulas: np.ndarray              # (Q,): um número por célula: o mesmo nos pedaços em que uma cortada pelo plano se dividiu
    parede: np.ndarray               # (P, 2) [m]: os pontos das linhas que são a parede
    corte: NoCorte | None = None     # as faces que são pedaços de células cortadas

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
        """Só algumas das faces e das células em volta, `quais` (Q + V,): se cada uma fica."""
        if quais.all():
            return self
        faces, em_volta = quais[:len(self.quadrilateros)], quais[len(self.quadrilateros):]
        return FacesNoPapel(self.quadrilateros[faces], self.celulas[faces], self.parede, None if self.corte is None else self.corte.so(faces, em_volta))

    def nos_da_parede(self, na_parede: np.ndarray) -> np.ndarray:
        """(N,): o valor dos nós da parede; nan nos outros, e naqueles em que não se sabe. `na_parede` (Q,): o que o campo tem na parede da célula de cada
        face, com nan numa que não encosta nela. Os nós das faces cortadas não saem daqui."""
        sabe = np.flatnonzero(np.isfinite(na_parede))
        saida, numeros = np.full(len(self.nos.pontos), np.nan), self.nos.numeros[sabe]
        if len(sabe):
            usados = np.zeros(len(saida), dtype=bool)
            usados[numeros] = True
            quais = usados & self._na_parede
            saida[quais] = suave.nos_valores(suave.Nos(numeros, self.nos.pontos), na_parede[sabe], self._areas[sabe], self.celulas[sabe])[quais]
        return saida

    def suaves(self, valores: np.ndarray, na_parede: float | np.ndarray | None) -> tuple[np.ndarray, np.ndarray]:
        """((N,) o de cada nó, (Q,) o do meio de cada face) com as cores suaves; `valores` e `na_parede` como em `mapa`."""
        q = len(self.quadrilateros)
        nos, meios = suave.nos_valores(self.nos, valores[:q], self._areas, self.celulas), valores[:q]
        por_celula = isinstance(na_parede, np.ndarray)
        if por_celula:
            sabidos = self.nos_da_parede(na_parede[:q])
            nos = np.where(np.isnan(sabidos), nos, sabidos)
        elif na_parede is not None:
            nos[self._na_parede] = na_parede
        if self.corte is not None:
            cantos, dos_meios = self.corte.valores(valores[q:], na_parede[q:] if por_celula else na_parede)
            numeros = self.nos.numeros[self.corte.quais]
            quantos = np.bincount(numeros.reshape(-1), minlength=len(nos))
            # um nó que é de várias faces tem o mesmo valor em todas: é o do lugar dele numa aresta da malha
            nos = np.where(quantos > 0, np.bincount(numeros.reshape(-1), weights=cantos.reshape(-1), minlength=len(nos)) / np.maximum(quantos, 1), nos)
            meios = meios.copy()
            meios[self.corte.quais] = dos_meios
        return nos, meios

    def desenhados(self, valores: np.ndarray, na_parede: float | np.ndarray | None) -> np.ndarray:
        """Os valores que têm nas pontas o menor e o maior das cores suaves. Sem células cortadas, os das faces e os que se sabem na parede: cada nó de dentro
        fica entre os das faces em volta dele, e não é preciso contá-lo."""
        if self.corte is not None:
            return np.concatenate(self.suaves(valores, na_parede))
        if isinstance(na_parede, np.ndarray):
            nos = self.nos_da_parede(na_parede)
            return np.concatenate([valores, nos[np.isfinite(nos)]])
        return valores if na_parede is None else np.append(valores, na_parede)

    def mapa(self, valores: np.ndarray, exibicao: Exibicao, na_parede: float | np.ndarray | None = None, faixa: Faixa | None = None) -> Mapa:
        """`valores`: (Q + V,). `na_parede`: o valor que o campo tem nela, quando se sabe, um número ou o da célula de cada um dos `valores`; onde não se sabe,
        o nó da parede fica com a média das células que se encostam nele. `faixa`: a de muitos mapas seguidos (core/cfd/instantes_corte.py); sem ela, a que a
        `exibicao` pede para este."""
        das_faces = valores[:len(self.quadrilateros)]
        if not exibicao.suave:
            return Mapa(self.quadrilateros, das_faces, exibicao.faixa.em(das_faces) if faixa is None else faixa, linhas=exibicao.linhas)
        nos, meios = self.suaves(valores, na_parede)
        return Mapa(self.quadrilateros, das_faces, exibicao.faixa.em(meios, nos) if faixa is None else faixa,
                    suave.triangulos(self.nos, nos, meios), exibicao.linhas)


def pontas(valores: np.ndarray) -> np.ndarray:
    """(3,): o menor, o maior e o menor acima de zero, que é o mínimo de uma escala logarítmica (o maior, quando nenhum passa de zero). As pontas de várias
    `pontas` juntas são as de todos os valores."""
    v = valores[np.isfinite(valores)]
    return np.array([v.min(), v.max(), v[v > 0.0].min() if (v > 0.0).any() else v.max()])


def pontos_de(tracados: list[Tracado]) -> np.ndarray:
    """(P, 2) [m]: os de todas as linhas deles."""
    return np.array([p for tracado in tracados for linha in tracado.linhas for p in linha], dtype=float).reshape(-1, 2)


def numeradas(inteiras: int, pedacos: list[np.ndarray]) -> np.ndarray:
    """As `celulas` de um desenho com `inteiras` faces que são cada uma de uma célula e, depois, os `pedacos`: (n, 2) as células de cada um."""
    if not pedacos:
        return np.arange(inteiras)
    return np.concatenate([np.arange(inteiras), inteiras + np.unique(np.concatenate(pedacos), axis=0, return_inverse=True)[1].reshape(-1)])
