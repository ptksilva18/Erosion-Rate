"""AS CÉLULAS EM VOLTA DE UMA HASTE: que células da malha em «O» saem, que células entram no lugar delas, e os números dos pontos, sem nenhuma
coordenada.

A COLUNA. Num trecho de `n_x` células ao longo do tubo, as colunas do meio do núcleo da seção, prolongadas pelos anéis de cima e de baixo, fazem uma
caixa de parede a parede em volta da haste. Os NÍVEIS dela vão da parede por onde a haste entra à oposta: os anéis de cima (as camadas e a transição), as
fileiras do núcleo e os anéis de baixo. Tiram-se as células da caixa, e no lugar delas entram, em cada nível,
    a CASCA     `n_fora` camadas de células do contorno da caixa ao círculo da haste, e, para dentro dele, `n_dentro` camadas até um quadrado
    o MIOLO     n_x × n_z células, dentro do quadrado
As camadas de dentro e o miolo só existem abaixo da ponta: acima dela é a haste. A face da ponta é a do nível `ponta`.

                 caixa                         visto de cima; o círculo é a haste
         ┌─────────────────┐
         │ ╲    casca    ╱ │                   quem encosta na caixa por fora são as células da malha em «O», que não mudam:
         │   ╭─────────╮   │                   os pontos do contorno dela são os mesmos
         │   │ quadrado│   │
         │   ╰─────────╯   │
         │ ╱             ╲ │
         └─────────────────┘

OS NÚMEROS. Os pontos do contorno da caixa e os de dentro dela, nas estações e na seção, têm os da malha em «O» (os de dentro servem ao miolo). Os da casca
vêm depois de todos os outros, nível por nível, camada por camada e, em cada uma, em volta. Um ponto que fica sem célula nenhuma sai no fim
(core/cfd/sonda/malha_sonda.py).
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property

import numpy as np

from core.cfd import secao_malha
from core.cfd.secao_malha import Secao


@dataclass(frozen=True)
class Coluna:
    secao: Secao
    quarto: int                      # a haste entra pelo lado que faz `quarto` quartos de volta com e1
    k0: int                          # a primeira estação da caixa
    n_x: int                         # as células dela ao longo do tubo; as da largura são as mesmas
    abaixo: int                      # as fileiras do núcleo abaixo da ponta
    n_fora: int
    n_dentro: int

    # ---- os tamanhos -----------------------------------------------------------------------------------------------------------------
    @property
    def k1(self) -> int:
        return self.k0 + self.n_x

    @property
    def n_aneis(self) -> int:
        """Os anéis de células entre a parede e o núcleo."""
        return self.secao.n_camadas + self.secao.n_transicao

    @property
    def n_niveis(self) -> int:
        """As células de parede a parede."""
        return 2 * self.n_aneis + self.secao.n_lado

    @property
    def ponta(self) -> int:
        """O nível da face da ponta."""
        return self.n_aneis + self.secao.n_lado - self.abaixo

    @property
    def n_em_volta(self) -> int:
        """As faces em volta da haste."""
        return 4 * self.n_x

    @property
    def n_pontos_novos(self) -> int:
        return (self.n_niveis + 1) * (self.n_fora + self.n_dentro) * self.n_em_volta

    @property
    def n_da_casca(self) -> int:
        return self.n_em_volta * (self.n_fora * self.n_niveis + self.n_dentro * (self.n_niveis - self.ponta))

    @property
    def n_do_miolo(self) -> int:
        return self.n_x ** 2 * (self.n_niveis - self.ponta)

    @property
    def n_tiradas(self) -> int:
        """As células da malha em «O» que saem."""
        return self.n_x ** 2 * self.n_niveis

    @cached_property
    def fatias_das_novas(self) -> np.ndarray:
        """(células que entram,): a ordem, dentro de uma estação, das fatias em pé em que elas se dividem: as da casca em volta, a partir da última do lado
        +z antes das de montante, e o miolo depois das do lado −z. As seguidas encostam uma na outra, na primeira estação e na última."""
        n, volta = self.n_x, np.arange(self.n_em_volta)
        da_casca = 2 * ((volta - (3 * n - 1)) % self.n_em_volta)
        return np.concatenate([np.tile(da_casca, self.n_da_casca // self.n_em_volta), np.full(self.n_do_miolo, 4 * n + 1, dtype=np.int64)])

    @cached_property
    def estacoes_das_novas(self) -> np.ndarray:
        """(células que entram,): entre que estação da caixa, contada da primeira, e a seguinte está cada uma; as da casca, a da face do contorno dela."""
        i, n = np.arange(self.n_x), self.n_x
        em_volta = np.concatenate([i, np.full(n, n - 1), i[::-1], np.zeros(n, dtype=np.int64)])
        return np.concatenate([np.tile(em_volta, self.n_da_casca // self.n_em_volta), np.tile(np.repeat(i, n), self.n_niveis - self.ponta)])

    # ---- na seção ----------------------------------------------------------------------------------------------------------------------
    @cached_property
    def na_secao(self) -> np.ndarray:
        """(níveis + 1, n_x + 1): o ponto da seção em cada nível e em cada coluna, com z crescente."""
        s, n, volta = self.secao, self.secao.n_lado, self.secao.n_volta
        a = (n - self.n_x) // 2
        colunas, meio = np.arange(a, a + self.n_x + 1), n // 2
        nucleo = secao_malha.pontos_do_nucleo(s)
        m = np.arange(self.n_aneis)[:, None]
        cima = m * volta + (colunas - meio) % volta                         # o lado de +e1, de −45° a +45°
        baixo = m[::-1] * volta + (2 * n + (n - colunas) - meio) % volta     # o de −e1, que corre ao contrário
        quarto_zero = np.concatenate([cima, nucleo[::-1][:, colunas], baixo])
        return secao_malha.girados(s, self.quarto)[quarto_zero]

    @cached_property
    def quadrilateros(self) -> np.ndarray:
        """(células da seção,): se o quadrilátero é um dos da caixa."""
        p = self.na_secao
        da_caixa = np.sort(np.stack([p[:-1, :-1], p[:-1, 1:], p[1:, 1:], p[1:, :-1]], axis=-1).reshape(-1, 4), axis=1)
        todos = np.sort(secao_malha.quadrilateros(self.secao), axis=1)
        _unicos, qual = np.unique(np.concatenate([todos, da_caixa]), axis=0, return_inverse=True)
        qual = qual.ravel()
        dentro = np.isin(qual[:len(todos)], qual[len(todos):])
        if int(dentro.sum()) != len(da_caixa):
            raise ValueError("a caixa não é feita de células da seção")
        return dentro

    @cached_property
    def contorno(self) -> tuple[np.ndarray, np.ndarray]:
        """(a estação contada da primeira da caixa, a coluna) dos pontos do contorno dela, a partir do canto de montante com z menor e no sentido de x
        para z."""
        n, i = self.n_x, np.arange(self.n_x)
        zero, fim = np.zeros(n, dtype=np.int64), np.full(n, n)
        return np.concatenate([i, fim, n - i, zero]), np.concatenate([zero, i, fim, n - i])

    # ---- os pontos -----------------------------------------------------------------------------------------------------------------------
    def na_caixa(self, da_estacao: np.ndarray) -> np.ndarray:
        """(níveis + 1, n_x + 1, n_x + 1): os números dos pontos da malha em «O»; `da_estacao` (n_x + 1, pontos da seção): os de cada estação dela."""
        return da_estacao[:, self.na_secao].transpose(1, 0, 2)

    def da_casca(self, caixa: np.ndarray, primeiro: int) -> np.ndarray:
        """(níveis + 1, n_fora + n_dentro + 1, faces em volta): os números, do contorno da caixa (a camada 0) à haste (a camada n_fora) e ao quadrado (a
        última). `caixa`: os de `na_caixa`; `primeiro`: o número do primeiro ponto novo."""
        camadas = self.n_fora + self.n_dentro
        saida = np.empty((self.n_niveis + 1, camadas + 1, self.n_em_volta), dtype=np.int64)
        saida[:, 0] = caixa[:, self.contorno[0], self.contorno[1]]
        saida[:, 1:] = primeiro + np.arange(self.n_pontos_novos).reshape(self.n_niveis + 1, camadas, self.n_em_volta)
        return saida

    def do_miolo(self, caixa: np.ndarray, casca: np.ndarray) -> np.ndarray:
        """(níveis + 1, n_x + 1, n_x + 1): os números; o contorno dele é a última camada da casca."""
        saida = caixa.copy()
        saida[:, self.contorno[0], self.contorno[1]] = casca[:, -1]
        return saida

    # ---- as células ------------------------------------------------------------------------------------------------------------------------
    def celulas(self, casca: np.ndarray, miolo: np.ndarray) -> np.ndarray:
        """As que entram, (células, 8), na ordem de um hexaedro: as camadas de fora da casca, nível por nível, camada por camada e em volta; as de
        dentro, da mesma maneira, só abaixo da ponta; e o miolo, nível por nível, ao longo do tubo e na largura."""
        n, seguinte = self.n_em_volta, np.arange(1, self.n_em_volta + 1) % self.n_em_volta

        def da_casca(niveis: slice, camadas: slice) -> np.ndarray:
            p = casca[niveis, camadas]
            faces = np.stack([p[:, :-1, :], p[:, :-1, seguinte], p[:, 1:, seguinte], p[:, 1:, :]], axis=-1)
            return np.concatenate([faces[:-1], faces[1:]], axis=-1).reshape(-1, 8)       # de cima para baixo: o volume sai positivo

        m = miolo[self.ponta:]
        faces = np.stack([m[:, :-1, :-1], m[:, 1:, :-1], m[:, 1:, 1:], m[:, :-1, 1:]], axis=-1)
        novas = np.concatenate([da_casca(slice(None), slice(0, self.n_fora + 1)),
                                da_casca(slice(self.ponta, None), slice(self.n_fora, None)),
                                np.concatenate([faces[:-1], faces[1:]], axis=-1).reshape(-1, 8)])
        assert len(novas) == self.n_da_casca + self.n_do_miolo and n == casca.shape[2]
        return novas
