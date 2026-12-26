"""A MALHA DE UM DOMÍNIO COM UMA SONDA: a de tubos sem as células de uma caixa em volta da haste e com as da casca e do miolo
(core/cfd/sonda/coluna.py), que são as avulsas dela (core/cfd/avulsas/malha_avulsas.py), no lugar. As faces da parede das avulsas, em ordem:
    as da parede do tubo embaixo da casca    do lado por onde a haste entra, camada por camada e em volta; e do lado oposto, com as do miolo no fim
    as do lado da haste                      nível por nível e em volta
    as da ponta                              camada por camada e em volta, e depois as do miolo

A PAREDE DA SONDA, o lado e a ponta dela, é a parede-alvo quando a sonda é o alvo do corte, e a parede do tubo fica fora dela.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from functools import cached_property

import numpy as np

from core.cfd import digital, tetraedros
from core.cfd.avulsas.malha_avulsas import Caixa, MalhaComAvulsas
from core.cfd.sonda.coluna import Coluna
from core.cfd.sonda.tubo_sonda import TuboComHaste

DE_CIMA, DE_BAIXO, DE_FORA, DE_DENTRO = 0, 1, 2, 4      # as faces de uma célula da casca ou do miolo: para o nível de cima, o de baixo, a caixa e a haste


@dataclass(frozen=True)
class FacesDaSonda:
    """Onde cada parte da parede nova está, contada da primeira delas."""

    de_cima: slice
    de_baixo: slice
    lado: slice
    ponta: slice


@dataclass(frozen=True)
class MalhaComSonda(MalhaComAvulsas):
    na_haste: int = 0                # o tubo em que ela está, um TuboComHaste
    coluna: Coluna | None = None
    sonda_no_alvo: bool = False

    @property
    def antes_do_alvo(self) -> tuple[int, int]:
        """Numa sonda, a camada logo antes da caixa: a última inteira antes da haste."""
        return (self.na_haste, self.coluna.k0 - 1) if self.sonda_no_alvo else super().antes_do_alvo

    def alvo_nos_tubos(self) -> list[tuple[int, int, int]]:
        """O de uma sonda são as estações da caixa."""
        return [(self.na_haste, self.coluna.k0, self.coluna.k1)] if self.sonda_no_alvo else super().alvo_nos_tubos()

    # ---- a malha de tubos ----------------------------------------------------------------------------------------------------------------
    @property
    def tubo_da_sonda(self) -> TuboComHaste:
        return self.tubos[self.na_haste]

    @cached_property
    def caixas(self) -> tuple[Caixa, ...]:
        return (Caixa(self.na_haste, self.coluna.k0, self.coluna.k1, self.coluna.quadrilateros),)

    # ---- os tamanhos -------------------------------------------------------------------------------------------------------------------------
    @property
    def n_avulsas(self) -> int:
        return self.coluna.n_da_casca + self.coluna.n_do_miolo

    @property
    def n_pontos_novos(self) -> int:
        return self.coluna.n_pontos_novos

    @property
    def n_pontos(self) -> int:
        """Acima da ponta saem os de dentro da caixa, e os da casca só existem até a haste."""
        c = self.coluna
        return self.cheia.n_pontos + c.n_pontos_novos - c.ponta * ((c.n_x - 1) ** 2 + c.n_dentro * c.n_em_volta)

    @cached_property
    def faces_da_sonda(self) -> FacesDaSonda:
        c = self.coluna
        casca, miolo = c.n_em_volta, c.n_x ** 2
        tamanhos = (casca * c.n_fora, casca * (c.n_fora + c.n_dentro) + miolo, casca * c.ponta, casca * c.n_dentro + miolo)
        fim = np.cumsum((0, *tamanhos)).tolist()
        return FacesDaSonda(*(slice(a, b) for a, b in zip(fim, fim[1:])))

    # ---- as células ----------------------------------------------------------------------------------------------------------------------------
    @cached_property
    def _nos_nos(self) -> tuple[np.ndarray, np.ndarray]:
        """(os números, na malha cheia, dos pontos da caixa; os dos pontos da casca, contados depois de todos os da cheia): os de Coluna."""
        topo, c = self.cheia.topologia, self.coluna
        caixa = c.na_caixa(np.stack([topo.numeros(self.na_haste, k) for k in range(c.k0, c.k1 + 1)]))
        return caixa, c.da_casca(caixa, topo.n_pontos)

    @cached_property
    def celulas_avulsas(self) -> np.ndarray:
        caixa, casca = self._nos_nos
        return self.coluna.celulas(casca, self.coluna.do_miolo(caixa, casca))

    @cached_property
    def borda_das_avulsas(self) -> np.ndarray:
        c, f, volta = self.coluna, self.faces_da_sonda, self.coluna.n_em_volta
        saida = np.zeros((self.n_avulsas, 6), dtype=np.int64)
        fora = saida[:volta * c.n_fora * c.n_niveis].reshape(c.n_niveis, c.n_fora, volta, 6)
        abaixo = c.n_niveis - c.ponta
        dentro = saida[volta * c.n_fora * c.n_niveis:][:volta * c.n_dentro * abaixo].reshape(abaixo, c.n_dentro, volta, 6)
        miolo = saida[c.n_da_casca:].reshape(abaixo, c.n_x ** 2, 6)

        def numeros(quais: slice) -> np.ndarray:
            return tetraedros.PAREDE - np.arange(quais.start, quais.stop)

        fora[0, :, :, DE_CIMA] = numeros(f.de_cima).reshape(c.n_fora, volta)
        for (casca_de_dentro, do_miolo, n, onde) in ((dentro[-1], miolo[-1], f.de_baixo, DE_BAIXO), (dentro[0], miolo[0], f.ponta, DE_CIMA)):
            estes = numeros(n)
            if onde == DE_BAIXO:
                fora[-1, :, :, onde], estes = estes[:c.n_fora * volta].reshape(c.n_fora, volta), estes[c.n_fora * volta:]
            casca_de_dentro[:, :, onde] = estes[:c.n_dentro * volta].reshape(c.n_dentro, volta)
            do_miolo[:, onde] = estes[c.n_dentro * volta:]
        fora[:c.ponta, -1, :, DE_DENTRO] = numeros(f.lado).reshape(c.ponta, volta)
        return saida

    # ---- para os desenhos ------------------------------------------------------------------------------------------------------------------------
    @property
    def caixa_da_sonda(self) -> tuple[int, int, int]:
        return self.na_haste, self.coluna.k0, self.coluna.k1

    @property
    def frente_de_dentro(self) -> tuple[float, float, float] | None:
        """Para onde olha a ponta da haste."""
        if not self.sonda_no_alvo:
            return None
        tubo = self.tubo_da_sonda
        return tuple((tubo.desenho.haste.normal @ tubo.referencial[1]).tolist())

    @property
    def paredes_avulsas(self) -> list[tuple[np.ndarray, slice, bool]]:
        f = self.faces_da_sonda
        partes = ((slice(0, f.de_baixo.stop), False), (slice(f.lado.start, f.ponta.stop), self.sonda_no_alvo))
        return [(self.cantos_das_avulsas[quais], quais, no_alvo) for quais, no_alvo in partes]

    @property
    def fora_dos_tubos(self) -> tuple[np.ndarray, np.ndarray]:
        camadas = self.coluna.k0 + self.coluna.estacoes_das_novas
        return np.full(len(camadas), self.na_haste), camadas

    # ---- os pontos -------------------------------------------------------------------------------------------------------------------------------
    def pontos_de_projeto(self) -> np.ndarray:
        caixa, casca = self._nos_nos
        tubo, c = self.tubo_da_sonda, self.coluna
        todos = np.empty((self.cheia.n_pontos + c.n_pontos_novos, 3))
        todos[:self.cheia.n_pontos] = self.cheia.pontos()
        na_casca, no_miolo = self.novos_pontos
        todos[self.cheia.n_pontos:] = na_casca[:, 1:].reshape(-1, 3)
        todos[c.do_miolo(caixa, casca)[:, 1:-1, 1:-1]] = no_miolo[:, 1:-1, 1:-1]
        return todos

    @cached_property
    def novos_pontos(self) -> tuple[np.ndarray, np.ndarray]:
        """(os da casca, a partir do contorno da caixa, (níveis + 1, camadas + 1, faces em volta, 3); os do miolo, (níveis + 1, n_x + 1, n_x + 1, 3))
        [m]. Os do contorno são os da malha de tubos, ao bit."""
        tubo, c = self.tubo_da_sonda, self.coluna
        if self.de_projeto is not None:
            todos, (caixa, casca) = self.todos_os_pontos(), self._nos_nos
            return todos[casca], todos[c.do_miolo(caixa, casca)]
        caixa = c.na_caixa(np.arange((c.n_x + 1) * self.secao.n_pontos).reshape(c.n_x + 1, -1))
        nas_estacoes = tubo.secoes(slice(c.k0, c.k1 + 1)).reshape(-1, 3)[caixa]
        casca, miolo = tubo.desenho.novos(c, tubo.no_referencial(nas_estacoes))
        i, k = c.contorno
        return np.concatenate([nas_estacoes[:, i, k][:, None], tubo.no_dominio(casca)], axis=1), tubo.no_dominio(miolo)

    @cached_property
    def avulsa_no_alvo(self) -> np.ndarray:
        f = self.faces_da_sonda
        return (np.arange(f.ponta.stop) >= f.lado.start) & self.sonda_no_alvo

    def impressao(self) -> str:
        """A da malha de tubos e o que decide o lugar do que entra."""
        tubo, c = self.tubo_da_sonda, self.coluna
        dos_tubos = super().impressao()
        partes = (tubo.desenho.partes, float(tubo.s_haste), self.na_haste, c.quarto, c.k0, self.sonda_no_alvo)
        return digital.selar(hashlib.sha256(repr((digital.exata(dos_tubos), *partes)).encode("ascii")).hexdigest(), dos_tubos, partes)

    # ---- as medidas da parede da sonda -------------------------------------------------------------------------------------------------------------
    def lados_do_alvo(self) -> tuple[float, float]:
        if not self.sonda_no_alvo:
            return super().lados_do_alvo()
        p = self.cantos_das_avulsas[self.faces_da_sonda.lado.start:]
        lados = np.linalg.norm(np.roll(p, -1, axis=1) - p, axis=2)
        return float(lados[:, 1::2].max()), float(lados[:, ::2].max())

