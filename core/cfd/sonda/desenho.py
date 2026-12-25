"""O LUGAR DOS PONTOS em volta de uma haste, com a haste na direção de +y (o referencial de core/cfd/haste.py): a seção em «O», que se aperta
em volta dela, e a casca entre a caixa e a haste (core/cfd/sonda/coluna.py).

A SEÇÃO PERTO DA HASTE é a de sempre (core/cfd/secao_malha.py) com quatro coisas a mais, que valem inteiras na caixa e somem aos poucos à distância
`alcance` dela, com o peso w de um degrau suave de 1 a 0:
    o núcleo       pode ficar maior (`meia`, a meia largura dele) e fora do eixo (`centro`), para a ponta e a caixa caberem nele
    as colunas     as da caixa são iguais, com meia largura `caixa`; as de fora crescem até a borda do núcleo
    as fileiras    apertam-se na altura da ponta: a primeira célula mede h1 dos dois lados dela, e até 14 % mais no meio, onde o lado do núcleo é um arco
    os raios       os dos lados de cima e de baixo acompanham as colunas até a parede
A ALTURA DA PONTA desce ao longo do tubo com o plano dela, y = y_t − x·tan α, até a borda da haste, e daí em diante vira aos poucos até ficar plana na borda
da caixa. Um ponto da borda da haste está no plano ao bit.

A CASCA. Em cada nível as linhas vão do contorno da caixa ao círculo da haste, numa progressão que começa em h1 na haste, e dele ao quadrado do miolo, que tem a
forma do núcleo da seção. A altura de cada ponto é a da superfície do nível ali: nas camadas da parede, um cilindro com o eixo do tubo; no resto, a que passa
pelos pontos da caixa. Na altura da ponta os pontos vão ao plano dela, e os outros níveis andam com ela, cada vez menos, até as camadas das duas paredes, que ficam
onde estão. Os mais perto da ponta andam o mesmo que ela, e as células finas dos dois lados dela têm a mesma altura em todo lugar: numa célula que é mais alta de um
lado que do outro, o centro foge para o lado mais alto, e numa muito achatada isso basta para a reta entre dois centros quase não atravessar a face (BUGS.md §49).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from core.cfd import secao_malha
from core.cfd.secao_malha import MEIO_ANGULO_LADO, Secao
from core.cfd.sonda.coluna import Coluna
from core.cfd.haste import Haste


def suave(x: np.ndarray) -> np.ndarray:
    """O degrau de 0 a 1 com a inclinação nula nas pontas."""
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


@dataclass(frozen=True)
class Desenho:
    secao: Secao
    raio: float                      # o do tubo [m]
    haste: Haste
    caixa: float                     # a meia largura dela [m]
    meia: float                      # a do núcleo [m]
    centro: float                    # a altura do meio dele [m]
    n_x: int                         # as colunas da caixa
    abaixo: int                      # as fileiras do núcleo abaixo da ponta
    n_fora: int
    n_dentro: int
    alcance: float                   # [m]
    inclina: float = 1.0             # quanto da inclinação da ponta as fileiras tomam na caixa; o resto fica na casca
    de_lado: float = 0.3             # até que parte da meia largura do núcleo, de lado, elas a tomam por inteiro
    meio_angulo: float = MEIO_ANGULO_LADO        # o do lado do núcleo, um arco [rad]
    acompanha: float = 0.0           # quanto os raios dos lados se afastam dos iguais na parede para o lugar das fileiras no núcleo
    cantos: tuple[float, float] = (math.pi / 4.0, 3.0 * math.pi / 4.0)     # em que ângulo da parede, a partir de +y, saem os raios dos cantos dele [rad]

    @property
    def partes(self) -> tuple:
        """Tudo o que decide o lugar dos pontos, para a impressão digital da malha."""
        return tuple(tuple(map(float, x)) if isinstance(x, tuple) else x if isinstance(x, int) else float(x)
                     for x in (self.raio, self.haste.raio, self.haste.ponta, self.haste.angulo_graus, self.caixa, self.meia, self.centro, self.n_x, self.abaixo,
                               self.n_fora, self.n_dentro, self.alcance, self.inclina, self.de_lado, self.meio_angulo,
                               self.acompanha, self.cantos))

    def coluna(self, k0: int, quarto: int) -> Coluna:
        return Coluna(self.secao, quarto, k0, self.n_x, self.abaixo, self.n_fora, self.n_dentro)

    # ---- a seção de cada estação --------------------------------------------------------------------------------------------------------
    def peso(self, x: np.ndarray) -> np.ndarray:
        """w, de 1 na caixa a 0 a `alcance` dela."""
        return 1.0 - suave((np.abs(x) - self.caixa) / self.alcance)

    def altura_da_ponta(self, x: np.ndarray) -> np.ndarray:
        """A da fileira da ponta em x, sem o peso (o docstring do módulo) [m]."""
        r, sobra = self.haste.raio, self.caixa - self.haste.raio
        u = np.clip((np.abs(x) - r) / sobra, 0.0, 1.0)
        # a inclinação cai de 1 a 0 com 1 − suave(u); a integral dela é u − u³ + u⁴/2
        alem = sobra * (u - u ** 3 + u ** 4 / 2.0)
        return self.haste.plano(self.inclina * np.sign(x) * (np.minimum(np.abs(x), r) + alem))

    def secoes(self, x: np.ndarray) -> np.ndarray:
        """(len(x), pontos da seção, 2): (y, z) de cada ponto da seção nas estações a x da haste, na numeração da seção com +y em e1."""
        x = np.atleast_1d(np.asarray(x, dtype=float))
        s, n = self.secao, self.secao.n_lado
        fundo = secao_malha.profundidades(s.h1, s.crescimento, s.n_camadas)
        dentro = self.raio - fundo[-1]
        w = self.peso(x)[:, None]
        de_sempre = secao_malha.CANTO * math.sqrt(0.5) * dentro              # a meia largura do núcleo sem haste
        igual = 2.0 * np.arange(n + 1) / n - 1.0
        corda = np.sin(MEIO_ANGULO_LADO * igual) / math.sin(MEIO_ANGULO_LADO)
        meio_angulo = w * self.meio_angulo + (1.0 - w) * MEIO_ANGULO_LADO
        meia = w * self.meia + (1.0 - w) * de_sempre
        centro = w * self.centro
        # as colunas e as fileiras, contadas do meio do núcleo, em partes da meia largura dele
        colunas = w * (self._colunas() / self.meia) + (1.0 - w) * corda
        parte_c = w * (self._colunas() / self.meia) + (1.0 - w) * igual
        inclinadas, planas = (((self._fileiras(ponta) - self.centro) / self.meia)[:, :, None]
                              for ponta in (self.altura_da_ponta(x), np.full(len(x), self.haste.ponta)))
        # a inclinação da ponta some, de lado, até a borda do núcleo
        some = suave((np.abs(self._colunas()) / self.meia - self.de_lado) / (1.0 - self.de_lado))
        na_caixa = inclinadas * (1.0 - some) + planas * some                   # (estações, fileira, coluna)
        w3 = w[:, :, None]
        fileiras, parte_f = w3 * na_caixa + (1.0 - w3) * corda[:, None], w3 * na_caixa + (1.0 - w3) * igual[:, None]
        barriga_c, barriga_f = _barriga(colunas, meio_angulo), _barriga(fileiras, meio_angulo[:, :, None])
        y = centro[:, None] + meia[:, None] * (fileiras + parte_f * barriga_c[:, None, :])
        z = meia[:, None] * (colunas[:, None, :] + parte_c[:, None, :] * barriga_f)
        nucleo = np.stack([y, z], axis=-1)                                    # (estações, fileira, coluna, 2)
        saida = np.empty((len(x), s.n_pontos, 2))
        saida[:, secao_malha.pontos_do_nucleo(s)] = nucleo
        # os raios: os dos lados de cima e de baixo acompanham as colunas, em ângulos do arco do lado
        volta, meio = s.n_volta, n // 2
        de_cima, de_baixo = (w * canto + (1.0 - w) * sempre for canto, sempre in zip(self.cantos, (math.pi / 4.0, 3.0 * math.pi / 4.0)))
        das_colunas = w * _arco(self._colunas() / self.meia, self.meio_angulo) + (1.0 - w) * igual
        # os raios dos lados: iguais na parede, menos a parte em que acompanham as fileiras, de cima para baixo
        das_fileiras = -_arco((self._fileiras(np.array([self.haste.ponta]))[0] - self.centro) / self.meia, self.meio_angulo)[::-1]
        do_lado = de_cima + (de_baixo - de_cima) * (igual + w * self.acompanha * (das_fileiras - igual) + 1.0) / 2.0
        theta = np.empty((len(x), volta))
        for lado, angulos in enumerate((de_cima * das_colunas, do_lado, math.pi - (math.pi - de_baixo) * das_colunas[:, ::-1],
                                        2.0 * math.pi - do_lado[:, ::-1])):
            theta[:, (lado * n + np.arange(n) - meio) % volta] = angulos[:, :n]
        direcao = np.stack([np.cos(theta), np.sin(theta)], axis=-1)
        camadas = np.arange((s.n_camadas + 1) * volta)
        saida[:, camadas] = ((self.raio - fundo)[None, :, None, None] * direcao[:, None]).reshape(len(x), -1, 2)
        borda = saida[:, (s.n_aneis - 1) * volta + np.arange(volta)]
        fim = dentro * direcao
        ultima = s.h1 * s.crescimento ** (s.n_camadas - 1)
        primeira = secao_malha.seguinte(ultima, s.crescimento, secao_malha.tamanho_nucleo(dentro, n))
        comprimento = np.linalg.norm(borda - fim, axis=2)
        t = secao_malha.progressao(comprimento.ravel(), np.full(comprimento.size, primeira), s.n_transicao).reshape(*comprimento.shape, -1)
        for i in range(1, s.n_transicao):
            saida[:, (s.n_camadas + i) * volta + np.arange(volta)] = fim * (1.0 - t[:, :, i:i + 1]) + borda * t[:, :, i:i + 1]
        return saida

    def _colunas(self) -> np.ndarray:
        """As colunas do núcleo na caixa [m]: iguais nela, e em progressão até a borda do núcleo."""
        n, fora = self.secao.n_lado, (self.secao.n_lado - self.n_x) // 2
        na_caixa = self.caixa * (2.0 * np.arange(self.n_x + 1) / self.n_x - 1.0)
        lado = self.caixa + _progressao(self.meia - self.caixa, 2.0 * self.caixa / self.n_x, fora)
        saida = np.concatenate([-lado[:0:-1], na_caixa, lado[1:]])
        assert len(saida) == n + 1
        return saida

    def _fileiras(self, ponta: np.ndarray) -> np.ndarray:
        """(len(ponta), n_lado + 1): a altura das fileiras do núcleo, de baixo para cima, com a da ponta em `ponta` [m]."""
        h1 = np.full(len(ponta), self.secao.h1)
        acima = self.secao.n_lado - self.abaixo
        baixo, cima = ponta - (self.centro - self.meia), self.centro + self.meia - ponta
        t = secao_malha.progressao(baixo, np.minimum(h1, baixo / self.abaixo), self.abaixo)
        u = secao_malha.progressao(cima, np.minimum(h1, cima / acima), acima)
        return np.concatenate([(ponta[:, None] - baixo[:, None] * t)[:, ::-1], (ponta[:, None] + cima[:, None] * u)[:, 1:]], axis=1)

    # ---- a casca e o miolo ------------------------------------------------------------------------------------------------------------------
    def estacoes_da_caixa(self) -> np.ndarray:
        """Os x das estações dela [m]."""
        return self.caixa * (2.0 * np.arange(self.n_x + 1) / self.n_x - 1.0)

    def quadrado(self) -> np.ndarray:
        """(n_x + 1, n_x + 1, 2): (x, z) dos pontos do miolo."""
        meia = secao_malha.CANTO * math.sqrt(0.5) * self.haste.raio
        igual = 2.0 * np.arange(self.n_x + 1) / self.n_x - 1.0
        corda = np.sin(MEIO_ANGULO_LADO * igual) / math.sin(MEIO_ANGULO_LADO)
        x = meia * (corda[:, None] + igual[:, None] * _barriga(corda, MEIO_ANGULO_LADO)[None, :])
        return np.stack([x, x.T], axis=-1)

    def circulo(self) -> np.ndarray:
        """(faces em volta, 2): (x, z) dos pontos da haste, na ordem de Coluna.contorno."""
        n = 4 * self.n_x
        angulo = 2.0 * math.pi * np.arange(n) / n - 3.0 * math.pi / 4.0
        return self.haste.raio * np.stack([np.cos(angulo), np.sin(angulo)], axis=1)

    def novos(self, coluna: Coluna, caixa: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """(os pontos da casca (níveis + 1, camadas, faces em volta, 3), os do miolo (níveis + 1, n_x + 1, n_x + 1, 3)), no referencial da haste [m].
        `caixa` (níveis + 1, n_x + 1, n_x + 1, 3): os da malha em «O» nela."""
        i, c = coluna.contorno
        circulo, quadrado, h1 = self.circulo(), self.quadrado(), self.secao.h1
        fora = caixa[:, i, c][:, :, [0, 2]]                                    # (níveis + 1, faces em volta, 2)
        partes = np.empty((len(caixa), self.n_fora + self.n_dentro + 1, coluna.n_em_volta, 2))
        comprimento = np.linalg.norm(fora - circulo, axis=2)
        t = secao_malha.progressao(comprimento.ravel(), np.minimum(h1, comprimento.ravel() / self.n_fora), self.n_fora)
        t = t.reshape(*comprimento.shape, -1)
        for k in range(self.n_fora + 1):
            partes[:, self.n_fora - k] = circulo + (fora - circulo) * t[:, :, k:k + 1]
        dentro = quadrado[i, c]
        comprimento = np.linalg.norm(dentro - circulo, axis=1)
        t = secao_malha.progressao(comprimento, np.minimum(h1, comprimento / self.n_dentro), self.n_dentro)
        for k in range(1, self.n_dentro + 1):
            partes[:, self.n_fora + k] = circulo + (dentro - circulo) * t[:, k:k + 1]
        casca, miolo = np.empty((*partes.shape[:3], 3)), np.empty((len(caixa), *quadrado.shape[:2], 3))
        for nivel in range(len(caixa)):
            casca[nivel] = self._por(nivel, coluna, caixa[nivel], partes[nivel])
            miolo[nivel] = self._por(nivel, coluna, caixa[nivel], quadrado)
        # na caixa a casca é a da malha em «O», e o peso da ponta ali é zero
        self._na_ponta(coluna, casca)
        self._na_ponta(coluna, miolo)
        return casca[:, 1:], miolo

    def _por(self, nivel: int, coluna: Coluna, caixa: np.ndarray, xz: np.ndarray) -> np.ndarray:
        """Os pontos do nível em cada (x, z), com a altura da superfície dele."""
        x, z = xz[..., 0], xz[..., 1]
        fundo = secao_malha.profundidades(self.secao.h1, self.secao.crescimento, self.secao.n_camadas)
        for camada, sinal in ((nivel, 1.0), (coluna.n_niveis - nivel, -1.0)):
            if camada <= self.secao.n_camadas:
                return np.stack([x, sinal * np.sqrt((self.raio - fundo[camada]) ** 2 - z * z), z], axis=-1)
        # entre as estações vizinhas da caixa e, na seção que elas dão ali, entre as colunas vizinhas
        n = self.n_x
        u = (x / self.caixa + 1.0) / 2.0 * n
        i = np.clip(u.astype(np.int64), 0, n - 1)
        u = (u - i)[..., None, None]
        ali = caixa[i][..., 1:] * (1.0 - u) + caixa[i + 1][..., 1:] * u          # (…, n_x + 1, 2): (y, z)
        c = np.clip((ali[..., 1:-1, 1] < z[..., None]).sum(axis=-1), 0, n - 1)
        a, b = (np.take_along_axis(ali, k[..., None, None], axis=-2)[..., 0, :] for k in (c, c + 1))
        v = (z - a[..., 1]) / (b[..., 1] - a[..., 1])
        return np.stack([x, a[..., 0] * (1.0 - v) + b[..., 0] * v, z], axis=-1)

    def _na_ponta(self, coluna: Coluna, pontos: np.ndarray) -> None:
        """Põe o nível da ponta no plano dela, da borda da haste para dentro ao bit e daí à caixa com o peso caindo a zero, e leva os outros com ele: a parte
        u da distância às camadas da parede anda 2u − u² do que ele anda, que tem a inclinação nula em u = 1."""
        x, y, z = pontos[coluna.ponta, ..., 0], pontos[..., 1], pontos[coluna.ponta, ..., 2]
        peso = 1.0 - suave((np.hypot(x, z) - self.haste.raio) / (self.caixa - self.haste.raio))
        nivel, plano = y[coluna.ponta].copy(), self.haste.plano(x)
        anda = (plano - nivel) * peso
        cima, baixo = self.secao.n_camadas, coluna.n_niveis - self.secao.n_camadas
        for k in range(cima + 1, baixo):
            fim = y[cima] if k <= coluna.ponta else y[baixo]
            u = (y[k] - fim) / (nivel - fim)
            y[k] += anda * u * (2.0 - u)
        na_face = peso == 1.0
        y[coluna.ponta][na_face] = plano[na_face]


def _barriga(corda: np.ndarray, meio_angulo: np.ndarray | float) -> np.ndarray:
    """Quanto o lado em arco do núcleo passa da corda dele em cada ponto; os dois em partes da meia largura."""
    raio = 1.0 / np.sin(meio_angulo)
    return np.sqrt(np.maximum(raio * raio - corda * corda, 0.0)) - np.cos(meio_angulo) * raio


def _arco(corda: np.ndarray, meio_angulo: float) -> np.ndarray:
    """O lugar de um ponto da corda no arco dela, de −1 a 1."""
    return np.arcsin(np.clip(corda * math.sin(meio_angulo), -1.0, 1.0)) / meio_angulo


def _progressao(comprimento: float, primeira: float, n: int) -> np.ndarray:
    return comprimento * secao_malha.progressao(np.array([comprimento]), np.array([min(primeira, comprimento / n)]), n)[0]
