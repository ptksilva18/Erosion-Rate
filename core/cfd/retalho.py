"""UM RETALHO de um desenho da malha: o que um corte por um plano mostra das células que não são de tubo nenhum, as em volta de uma sonda
(core/cfd/sonda/retalhos.py), as do corpo de um choke (core/cfd/choke/fatias.py) e as da carcaça de um duto flexível (core/cfd/carcaca/retalhos.py). O resto
do desenho são as estações dos tubos (core/cfd/plano_corte.py, desenho_malha.py).
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import singledispatch

import numpy as np

from core.cfd.malha_bloco import Malha


@dataclass(frozen=True)
class Cortes:
    """Onde cada canto dos quadriláteros de um retalho corta uma aresta da malha (core/cfd/fatia.py)."""

    nos: np.ndarray                  # (n, 4, 2): os pontos das pontas dela
    parte: np.ndarray                # (n, 4): em que parte dela, da primeira para a segunda


@dataclass(frozen=True)
class Solido:
    """O que o plano corta do metal em volta do fluido, que a malha não tem: só se desenha (core/cfd/carcaca/tiras_no_plano.py)."""

    metal: list[np.ndarray]          # os polígonos dele, (pontos, 3) [m] cada um
    parede: list[np.ndarray] | None  # as linhas exatas da parede do alvo, quando as da malha são cordas delas
    raio: float                      # até onde ele vai, do eixo do duto [m]
    inteiro: bool                    # se todas as medidas dele se sabem


@dataclass(frozen=True)
class Retalho:
    linhas: list[np.ndarray]         # as da malha, (pontos, 3) [m] cada uma
    quadrilateros: np.ndarray        # (n, 4, 3) [m]
    celulas: np.ndarray              # (n, 2): as duas células que dão a cor de cada um, contadas da primeira que não é de tubo nenhum
    parede: list[np.ndarray]         # as linhas que são a parede de fora do alvo, (pontos, 3) cada uma
    do_alvo: list[np.ndarray]        # as que são a do alvo
    cortes: Cortes | None = None     # quando o plano corta as células, em vez de ser uma linha da malha
    solido: Solido | None = None


def notas_do_solido(retalhos: list[Retalho]) -> list[str]:
    solidos = [r.solido for r in retalhos if r.solido is not None]
    return [*(["des.nota.cfd_metal"] if solidos else []), *([] if all(s.inteiro for s in solidos) else ["des.nota.cfd_metal_sem_largura"])]


@dataclass(frozen=True)
class Trecho:
    """O que o corte pelo eixo mostra dos tubos (core/cfd/plano_corte.py)."""

    quarto: int                              # o diâmetro da seção, em quartos de volta a partir de e1
    estacoes: list[tuple[int, int, int]]     # (o tubo, a primeira estação dele e a última)


@dataclass(frozen=True)
class PlanoDaSecao:
    """O da seção do meio do alvo, quando ela não é uma estação de um tubo."""

    centro: np.ndarray               # o que cai na origem do papel [m]
    direita: np.ndarray
    cima: np.ndarray

    def papel(self, pontos: np.ndarray) -> np.ndarray:
        """(…, 2) [m]"""
        p = pontos - self.centro
        return np.stack([p @ self.direita, p @ self.cima], axis=-1)


def da_grade(pontos: np.ndarray, celulas: np.ndarray, parede: list[np.ndarray], do_alvo: list[np.ndarray]) -> Retalho:
    """O de uma grade de (a + 1, b + 1, 3) pontos, com as duas células que se encostam em cada um dos (a, b) quadriláteros dela."""
    quadrilateros = np.stack([pontos[:-1, :-1], pontos[1:, :-1], pontos[1:, 1:], pontos[:-1, 1:]], axis=2)
    return Retalho([*pontos, *pontos.transpose(1, 0, 2)], quadrilateros.reshape(-1, 4, 3), celulas.reshape(-1, 2), parede, do_alvo)


@singledispatch
def no_plano(_malha: Malha, _pelo_eixo: bool, _trecho: Trecho | None = None) -> list[Retalho]:
    """Os do plano do corte pelo eixo ou, sem `pelo_eixo`, os da seção do meio do alvo. O `trecho` do corte só conta com uma carcaça: a sonda e o corpo de
    um choke entram inteiros."""
    return []


@singledispatch
def plano_da_secao(_malha: Malha) -> PlanoDaSecao | None:
    """None quando a seção do meio do alvo é uma estação de um tubo."""
    return None
