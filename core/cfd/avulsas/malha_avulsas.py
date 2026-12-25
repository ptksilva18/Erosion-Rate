"""UMA MALHA COM CÉLULAS AVULSAS: a de tubos de sempre (core/cfd/malha_bloco.py), sem as células de uma ou mais CAIXAS dela e com outras no lugar. O gerador de
blocos do solver não faz esta malha: o programa grava as faces e os pontos dela, na ordem em que o solver os lê (core/cfd/livre/poliedros.py), e o verificador
dele a mede como às outras.

A NUMERAÇÃO. As células são as da malha de tubos que ficam, na ordem do programa, e depois as avulsas; a ordem no disco é a mesma. As faces da parede, as da
malha de tubos que ficam, na ordem de core/cfd/superficie.py, e depois as das avulsas, na ordem que cada malha diz (`borda_das_avulsas`).
"""
from __future__ import annotations

from abc import abstractmethod
from dataclasses import dataclass
from functools import cached_property

import numpy as np

from core.cfd import hexaedros, superficie, tetraedros
from core.cfd.livre import dos_hexaedros
from core.cfd.livre.poliedros import Poliedros
from core.cfd.malha_bloco import ENTRADA, FACES_DO_HEXAEDRO, PAREDE, PAREDE_ALVO, SAIDA, Malha


@dataclass(frozen=True)
class Caixa:
    """O que sai da malha de tubos."""

    tubo: int
    k0: int                         # da estação k0 à k1 dele
    k1: int
    quadrilateros: np.ndarray       # (células da seção,): quais das células de cada estação


@dataclass(frozen=True)
class MalhaComAvulsas(Malha):
    # ---- o que cada malha diz ---------------------------------------------------------------------------------------------------------------------
    @property
    @abstractmethod
    def caixas(self) -> tuple[Caixa, ...]: ...

    @property
    @abstractmethod
    def n_avulsas(self) -> int: ...

    @property
    @abstractmethod
    def avulsa_no_alvo(self) -> np.ndarray:
        """Se cada uma das faces da parede das avulsas é da parede-alvo."""

    @property
    @abstractmethod
    def celulas_avulsas(self) -> np.ndarray:
        """(n, 8), na ordem de um hexaedro, pelos números dos pontos da malha de tubos inteira e, depois deles, pelos dos pontos novos."""

    @property
    @abstractmethod
    def borda_das_avulsas(self) -> np.ndarray:
        """(n, 6): o que há do outro lado das faces que são da borda, com os números de core/cfd/tetraedros.py e a parede contada da primeira face delas."""

    @abstractmethod
    def pontos_de_projeto(self) -> np.ndarray:
        """Os da malha de tubos inteira e os novos [m], também os que nenhuma célula usa, antes de a areia gastar a parede."""

    @property
    @abstractmethod
    def n_pontos_novos(self) -> int: ...

    # ---- a malha de tubos ----------------------------------------------------------------------------------------------------------------------------
    @property
    def em_blocos(self) -> bool:
        return False

    @cached_property
    def cheia(self) -> Malha:
        """A malha de tubos inteira, como se as caixas não estivessem lá."""
        return Malha(self.dominio, self.celula, self.secao, self.tubos, self.tes)

    def _antes(self, tubo: int) -> int:
        """As estações dos tubos antes deste."""
        return sum(t.n_ao_longo for t in self.tubos[:tubo])

    @cached_property
    def ficam(self) -> np.ndarray:
        """(células da malha cheia,): quais ficam."""
        saida = np.ones(self.cheia.n_celulas, dtype=bool)
        for c in self.caixas:
            antes = self._antes(c.tubo)
            saida.reshape(-1, self.secao.n_celulas)[antes + c.k0:antes + c.k1, c.quadrilateros] = False
        return saida

    @cached_property
    def faces_que_ficam(self) -> np.ndarray:
        """(faces da parede da malha cheia,): quais ficam."""
        saida = np.ones(sum(self.cheia.n_faces_parede[r] for r in (PAREDE, PAREDE_ALVO)), dtype=bool)
        volta = self.secao.n_volta
        em_volta = saida[:volta * self._antes(len(self.tubos))].reshape(-1, volta)
        for c in self.caixas:
            antes = self._antes(c.tubo)
            em_volta[antes + c.k0:antes + c.k1, c.quadrilateros[:volta]] = False
        return saida

    # ---- os tamanhos ---------------------------------------------------------------------------------------------------------------------------------
    @property
    def n_dos_tubos(self) -> int:
        """As células que são da malha de tubos: as primeiras."""
        return self.cheia.n_celulas - sum((c.k1 - c.k0) * int(c.quadrilateros.sum()) for c in self.caixas)

    @property
    def n_celulas(self) -> int:
        return self.n_dos_tubos + self.n_avulsas

    @property
    def n_faces_parede(self) -> dict[str, int]:
        no_alvo, fica = superficie.do_alvo(self.cheia), self.faces_que_ficam
        avulsas = int(self.avulsa_no_alvo.sum())
        return {**self.cheia.n_faces_parede, PAREDE_ALVO: int((no_alvo & fica).sum()) + avulsas,
                PAREDE: int((~no_alvo & fica).sum()) + len(self.avulsa_no_alvo) - avulsas}

    # ---- as células ------------------------------------------------------------------------------------------------------------------------------------
    @cached_property
    def _numeracao(self) -> tuple[np.ndarray, np.ndarray]:
        """(os pontos que alguma célula usa, na numeração da malha cheia com os novos depois; as células, na numeração sem os que sobram)."""
        celulas = np.concatenate([tetraedros.celulas_dos_tubos(self.cheia)[self.ficam], self.celulas_avulsas])
        usados = np.zeros(self.cheia.n_pontos + self.n_pontos_novos, dtype=bool)
        usados[celulas] = True
        return np.flatnonzero(usados), (np.cumsum(usados) - 1)[celulas]

    @property
    def usados(self) -> np.ndarray:
        """Os pontos que alguma célula usa, em ordem, na numeração de `todos_os_pontos`."""
        return self._numeracao[0]

    @property
    def celulas(self) -> np.ndarray:
        """(n, 8), na ordem de um hexaedro."""
        return self._numeracao[1]

    @cached_property
    def borda(self) -> np.ndarray:
        """(n, 6): o que há do outro lado das faces da borda, com os números de core/cfd/tetraedros.py."""
        dos_tubos = tetraedros.borda_dos_tubos(self.cheia)[self.ficam]
        parede = dos_tubos <= tetraedros.PAREDE
        nova = np.cumsum(self.faces_que_ficam) - 1                          # o número novo de cada face da parede que fica
        dos_tubos[parede] = tetraedros.PAREDE - nova[tetraedros.PAREDE - dos_tubos[parede]]
        avulsas = self.borda_das_avulsas
        return np.concatenate([dos_tubos, np.where(avulsas <= tetraedros.PAREDE, avulsas - int(self.faces_que_ficam.sum()), avulsas)])

    # ---- os pontos -------------------------------------------------------------------------------------------------------------------------------------
    def todos_os_pontos(self) -> np.ndarray:
        """Os de `pontos_de_projeto`, com o que a areia já tirou da parede (core/cfd/deformacao.py)."""
        return self.pontos_de_projeto() if self.de_projeto is None else self.de_projeto.pontos_de_projeto() + self.desloca

    @cached_property
    def _pontos(self) -> np.ndarray:
        return self.todos_os_pontos()[self.usados]

    def pontos(self) -> np.ndarray:
        return self._pontos

    @cached_property
    def poliedros(self) -> Poliedros:
        """A malha vista pelas faces, como o solver a guarda."""
        no_alvo = np.concatenate([superficie.do_alvo(self.cheia)[self.faces_que_ficam], self.avulsa_no_alvo])
        return dos_hexaedros.vistas(self._pontos, self.celulas, self.borda, no_alvo)

    @property
    def vizinhas(self) -> np.ndarray:
        """(n, 6): a célula do outro lado de cada face; −1 na borda."""
        return hexaedros.vizinhas(self.celulas, self.n_pontos)

    @cached_property
    def cantos_das_avulsas(self) -> np.ndarray:
        """(faces da parede das avulsas, 4, 3) [m], na ordem em que a normal sai do fluido."""
        celula, face = np.nonzero(self.borda_das_avulsas <= tetraedros.PAREDE)
        saida = np.empty((len(celula), 4, 3))
        nos = self.celulas[self.n_dos_tubos + celula][np.arange(len(celula))[:, None], FACES_DO_HEXAEDRO[face]]
        saida[tetraedros.PAREDE - self.borda_das_avulsas[celula, face]] = self._pontos[nos]
        return saida

    def volume(self) -> float:
        return float(self.poliedros.volumes.sum())

    # ---- os valores por célula e por face ----------------------------------------------------------------------------------------------------------------
    @property
    def caixas_na_linha(self) -> tuple[tuple[int, int, int], ...]:
        return tuple((c.tubo, c.k0, c.k1) for c in self.caixas)

    def existem(self, i: int) -> np.ndarray:
        saida = super().existem(i)
        for c in self.caixas:
            if c.tubo == i:
                saida[c.k0:c.k1, c.quadrilateros[:self.secao.n_volta]] = False
        return saida

    def na_estacao(self, i: int, k: int) -> np.ndarray:
        """Uma face entre duas camadas existe enquanto uma das duas existir."""
        s = self.secao.n_celulas
        do_tubo = self.ficam[self._antes(i) * s:self._antes(i + 1) * s].reshape(-1, s)
        return do_tubo[max(k - 1, 0):k + 1].any(axis=0)

    def camada(self, i: int, estacao: int) -> tuple[int, int]:
        primeira, ultima = super().camada(i, estacao)
        antes, nela = (int(np.count_nonzero(~v)) for v in (self.ficam[:primeira], self.ficam[primeira:ultima]))
        return primeira - antes, ultima - antes - nela

    def em_fila(self, por_tubo: list[np.ndarray]) -> np.ndarray:
        """`por_tubo` tem no fim, depois dos tubos, os das avulsas (core/cfd/avulsas/ordem_avulsas.py)."""
        return np.concatenate([super().em_fila(por_tubo[:-1])[self.ficam], por_tubo[-1]])


__all__ = ("ENTRADA", "SAIDA", "Caixa", "MalhaComAvulsas")
