"""O TUBO EM QUE A HASTE ENTRA: a seção em «O» de sempre (core/cfd/malha_tubo.py), que perto da haste se aperta em volta dela (core/cfd/sonda/desenho.py).
As estações continuam planas, cada uma no lugar dela da linha de centro, e a parede é a mesma: só o lugar dos pontos em cada uma muda.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from core.cfd import secao_malha
from core.cfd.malha_tubo import Tubo
from core.cfd.sonda.coluna import Coluna
from core.cfd.sonda.desenho import Desenho


def _quarto(e1: np.ndarray, e2: np.ndarray, quarto: int) -> tuple[np.ndarray, np.ndarray]:
    """As direções y e z da haste que entra a `quarto` quartos de volta de e1; com e2 = t × e1, z é t × y."""
    return ((e1, e2), (e2, -e1), (-e1, -e2), (-e2, e1))[quarto % 4]


@dataclass(frozen=True)
class TuboComHaste(Tubo):
    desenho: Desenho | None = None
    s_haste: float = 0.0             # a estação do eixo dela [m]
    quarto: int = 0                  # ela entra pelo lado que faz `quarto` quartos de volta com e1

    @property
    def referencial(self) -> tuple[np.ndarray, np.ndarray]:
        """(a origem, no eixo do tubo; as direções x, y e z da haste nas linhas), o de core/cfd/haste.py."""
        centro, t, e1, e2 = self.varredura.triedros(np.array([self.s_haste]))[0]
        return centro, np.array([t, *_quarto(e1, e2, self.quarto)])

    def no_referencial(self, p: np.ndarray) -> np.ndarray:
        """Os pontos (…, 3) do domínio no referencial da haste [m]."""
        centro, eixos = self.referencial
        return (p - centro) @ eixos.T

    def no_dominio(self, p: np.ndarray) -> np.ndarray:
        """O caminho de volta."""
        centro, eixos = self.referencial
        return centro + p @ eixos

    @property
    def diametros_livres(self) -> np.ndarray:
        d = super().diametros_livres
        return np.sqrt(d ** 2 - 4.0 * self.desenho.haste.area_na_secao(self.estacoes - self.s_haste, d / 2.0) / np.pi)

    @property
    def coluna(self) -> Coluna:
        k0 = int(np.abs(self.estacoes - (self.s_haste - self.desenho.caixa)).argmin())
        return self.desenho.coluna(k0, self.quarto)

    @property
    def perto(self) -> np.ndarray:
        """Quais estações mudam por causa da haste."""
        d = self.desenho
        return np.flatnonzero(np.abs(self.estacoes - self.s_haste) < d.caixa + d.alcance)

    def secoes(self, quais: slice | None = None, aneis: int | None = None) -> np.ndarray:
        saida = super().secoes(quais, aneis)
        pedidas = np.arange(self.n_estacoes)[quais if quais is not None else slice(None)]
        mudam = np.flatnonzero(np.isin(pedidas, self.perto))
        if len(mudam):
            s = self.estacoes[pedidas[mudam]]
            onde = np.empty((len(s), self.secao.n_pontos, 2))
            # um ponto da seção desenhada com a haste em +e1 fica no lugar em que ele cai com ela girada
            onde[:, secao_malha.girados(self.secao, self.quarto)] = self.desenho.secoes(s - self.s_haste)
            onde = onde[:, :saida.shape[1]]
            tri = self.varredura.triedros(s)[:, None]
            y, z = _quarto(tri[:, :, 2], tri[:, :, 3], self.quarto)
            saida[mudam] = tri[:, :, 0] + onde[..., :1] * y + onde[..., 1:] * z
        return saida
