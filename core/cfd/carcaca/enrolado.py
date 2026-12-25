"""O CORTE DE UM PASSO ENROLADO EM HÉLICE: quem são as células e os pontos da carcaça, sem coordenada nenhuma. A carcaça toma, na malha de um tubo, o lugar
dos `n_fora` anéis de fora de uma caixa de K estações; o miolo do tubo continua o dele, em discos planos.

A HÉLICE NA MALHA. Com E entradas e m colunas por passo, uma volta anda M = E·m colunas, e as n faces em volta são um múltiplo de M: a cada N = n/M passos
em volta, a coluna que chega a um lugar da caixa é a anterior. Um ponto é (κ, e, j, r): κ passos em volta, contados sem voltar a zero; e a tira, de 0 a
E − 1; j a coluna do molde (core/cfd/carcaca/molde.py); r a fileira, da parede para o eixo. O mesmo ponto tem dois nomes, na emenda de uma tira na outra:

    (κ, e, m, r) = (κ, e + 1, 0, r),      (κ, E − 1, m, r) = (κ + n, 0, 0, r)

O ENCONTRO COM O MIOLO é no anel `n_fora`, em que cada ponto da carcaça é um do tubo. A coluna está na estação

    q(κ, e, j) = e·m + j + ⌊κ/N + 1/2⌋

e salta de uma para a outra a cada N passos. Entre os dois passos do salto, a face da célula da carcaça e a da célula do miolo não são a mesma: cada uma se
corta pela diagonal que é um lado da outra, e as metades se encontram.

AS DUAS PONTAS da caixa são planas. Uma coluna que passaria da ponta fica nela: as células que assim se achatam somem, e das que perdem só uma aresta
fica um prisma. Na ponta todos os pontos são os do tubo.

ONDE HÁ VÃO. Perto das pontas a parede é um furo liso, `liso` estações, e dele passa à carcaça em outras `passagem`; o vão entre as tiras só existe onde a
parede já é a carcaça. Ele começa e acaba numa parede num plano que tem o eixo do tubo, a direção em que o fluido vai; acima da boca, no mesmo plano, essa
parede separa as camadas da tampa do que está dentro do vão, e não tem espessura.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property

import numpy as np

from core.cfd.carcaca.molde import PONTA_DO_BICO, Molde

# os lados de um quadrilátero do molde, na ordem de FACES_DO_HEXAEDRO, e as duas faces de κ para κ + 1
DE_ANTES, DE_DEPOIS, LADO_0 = 0, 1, 2
NA_PAREDE, PARA_O_EIXO = LADO_0 + 3, LADO_0 + 1
# as partes da parede, na ordem das faces dela
FAIXA, TAMPA, VAO, FECHO = range(4)


@dataclass(frozen=True)
class Encaixe:
    """O lugar da carcaça na malha do tubo."""

    n_volta: int
    n_fora: int                       # os anéis de células que são dela
    k0: int                           # a estação do tubo em que ela começa
    estacoes: int                     # K
    entradas: int                     # E
    liso: int                         # as estações de furo liso, em cada ponta
    passagem: int                     # as em que ele passa à carcaça
    ao_contrario: bool                # se as colunas andam contra o escoamento
    giro: int                         # +1 quando κ anda no sentido dos pontos da seção


@dataclass(frozen=True)
class Enrolado:
    molde: Molde
    encaixe: Encaixe

    # ---- as contas da hélice ------------------------------------------------------------------------------------------------------------------------
    @property
    def m(self) -> int:
        return self.molde.colunas

    @property
    def n_camadas(self) -> int:
        """As fileiras que o molde tem."""
        return len(self.molde.alturas) - 1

    @cached_property
    def passos(self) -> int:
        """N"""
        n, resto = divmod(self.encaixe.n_volta, self.encaixe.entradas * self.m)
        if resto or not n:
            raise ValueError("as faces em volta não são um múltiplo das colunas de uma volta")
        return n

    def coluna(self, kappa: np.ndarray, e: np.ndarray, j: np.ndarray) -> np.ndarray:
        """A estação q em que ela está, contada do começo da caixa na direção das colunas, também fora dela."""
        return e * self.m + j + (2 * kappa + self.passos) // (2 * self.passos)

    @cached_property
    def kappas(self) -> tuple[int, int]:
        """O primeiro e o último passo que têm algum ponto na caixa."""
        return -self.encaixe.n_volta - self.passos, (self.encaixe.estacoes + 1) * self.passos

    def salta(self, kappa: np.ndarray) -> np.ndarray:
        """Se as colunas saltam uma estação de κ para κ + 1."""
        return self.coluna(kappa + 1, 0, 0) != self.coluna(kappa, 0, 0)

    @cached_property
    def do_vao(self) -> np.ndarray:
        """(E, 2): o primeiro e o último passo do vão que fica à frente de cada tira. ValueError quando a caixa não dá lugar a uma volta dele."""
        x, e = self.encaixe, np.arange(self.encaixe.entradas)
        margem, meio = x.liso + x.passagem, self.passos // 2
        # q(κ, e, j) ≥ margem na primeira coluna da boca, e ≤ K − margem na última
        primeiro = (margem - e * self.m - self.molde.n_faixa) * self.passos - meio
        ultimo = (x.estacoes - margem - e * self.m - self.m + 1) * self.passos - meio - 1
        if np.any(ultimo - primeiro < x.n_volta):
            raise ValueError("a caixa é curta para uma volta da carcaça")
        return np.stack([primeiro, ultimo], axis=1)

    # ---- os pontos -----------------------------------------------------------------------------------------------------------------------------------
    @property
    def n_da_moldura(self) -> int:
        """Os números reservados aos pontos dela; os que nenhuma célula usa somem depois."""
        a, b = self.kappas
        return (b - a + 1) * self.encaixe.entradas * self.m * self.encaixe.n_fora

    @cached_property
    def _so_do_vao(self) -> np.ndarray:
        """Os pontos do recheio que não são da moldura."""
        return np.flatnonzero(self.molde.recheio.na_moldura[:, 0] < 0)

    @cached_property
    def _primeiro_do_vao(self) -> np.ndarray:
        """(E + 1,): o número do primeiro ponto do vão de cada tira, contado do fim dos da moldura."""
        quantos = (self.do_vao[:, 1] - self.do_vao[:, 0] + 1) * len(self._so_do_vao)
        return np.concatenate([[0], np.cumsum(quantos)])

    @property
    def n_novos(self) -> int:
        return self.n_da_moldura + int(self._primeiro_do_vao[-1])

    def na_moldura(self, tubo: np.ndarray, base: int, kappa: np.ndarray, e: np.ndarray, j: np.ndarray, r: np.ndarray) -> np.ndarray:
        """Os números dos pontos. `tubo` (K + 1, n_fora + 1, n_volta): os dos pontos da caixa, na malha do tubo; `base`: o primeiro dos novos."""
        x = self.encaixe
        kappa, e, j, r = np.broadcast_arrays(kappa, e, j, r)
        adiante = j == self.m
        volta = adiante & (e == x.entradas - 1)
        kappa, e, j = kappa + x.n_volta * volta, np.where(volta, 0, e + adiante), np.where(adiante, 0, j)
        q = self.coluna(kappa, e, j)
        no_tubo = (q <= 0) | (q >= x.estacoes) | (r == x.n_fora)
        saida = base + (((kappa - self.kappas[0]) * x.entradas + e) * self.m + j) * x.n_fora + r
        estacao = np.clip(q[no_tubo], 0, x.estacoes)
        saida[no_tubo] = tubo[x.estacoes - estacao if x.ao_contrario else estacao, r[no_tubo], x.giro * kappa[no_tubo] % x.n_volta]
        return saida

    def no_vao(self, tubo: np.ndarray, base: int, e: int, kappas: np.ndarray) -> np.ndarray:
        """(κ, pontos do recheio): os números deles à frente da tira e."""
        r = self.molde.recheio
        saida = np.empty((len(kappas), len(r.nos)), dtype=np.int64)
        novos = self._so_do_vao
        inicio = base + self.n_da_moldura + self._primeiro_do_vao[e]
        saida[:, novos] = inicio + (kappas[:, None] - self.do_vao[e, 0]) * len(novos) + np.arange(len(novos))
        velhos = np.flatnonzero(r.na_moldura[:, 0] >= 0)
        coluna, fileira = r.na_moldura[velhos].T
        saida[:, velhos] = self.na_moldura(tubo, base, kappas[:, None], np.int64(e), coluna[None], fileira[None])
        return saida

    # ---- as células ----------------------------------------------------------------------------------------------------------------------------------
    @cached_property
    def da_moldura(self) -> np.ndarray:
        """(células, 4): (κ, e, j, r) de cada uma das que existem, com κ o de antes."""
        x, (a, b) = self.encaixe, self.kappas
        kappa, e, j = (v.ravel() for v in np.meshgrid(np.arange(a, b), np.arange(x.entradas), np.arange(self.m), indexing="ij"))
        de_antes, de_depois = (np.clip(self.coluna(kappa + mais, e, j), 0, x.estacoes) != np.clip(self.coluna(kappa + mais, e, j + 1), 0, x.estacoes)
                               for mais in (0, 1))
        vale = de_antes | de_depois
        kappa, e, j = kappa[vale], e[vale], j[vale]
        inteira = np.stack([np.repeat(v, x.n_fora) for v in (kappa, e, j)] + [np.tile(np.arange(x.n_fora), len(kappa))], axis=1)
        no_vao = (inteira[:, 0] >= self.do_vao[inteira[:, 1], 0]) & (inteira[:, 0] < self.do_vao[inteira[:, 1], 1])
        sai = no_vao & (inteira[:, 2] >= self.molde.n_faixa) & (inteira[:, 3] < self.n_camadas)
        return inteira[~sai]

    @cached_property
    def do_recheio(self) -> np.ndarray:
        """(células, 3): (κ, e, o quadrilátero) de cada uma das do vão."""
        n = len(self.molde.recheio.quadrilateros)
        partes = []
        for e, (a, b) in enumerate(self.do_vao.tolist()):
            kappa = np.arange(a, b)
            partes.append(np.stack([np.repeat(kappa, n), np.full(len(kappa) * n, e), np.tile(np.arange(n), len(kappa))], axis=1))
        return np.concatenate(partes)

    @property
    def n_celulas(self) -> int:
        return len(self.da_moldura) + len(self.do_recheio)

    @property
    def do_avesso(self) -> bool:
        """Se κ e as colunas, juntos, viram a célula: a de κ + 1 vem então primeiro."""
        return (self.encaixe.giro < 0) != self.encaixe.ao_contrario

    @property
    def face_de_antes(self) -> int:
        return DE_DEPOIS if self.do_avesso else DE_ANTES

    @property
    def face_de_depois(self) -> int:
        return DE_ANTES if self.do_avesso else DE_DEPOIS

    def celulas(self, tubo: np.ndarray, base: int) -> np.ndarray:
        """(n, 8), na ordem de um hexaedro, as da moldura e depois as do vão."""
        kappa, e, j, r = self.da_moldura.T
        cantos = [self.na_moldura(tubo, base, kappa + mais, e, j + dj, r + dr) for mais in (0, 1) for dj, dr in ((0, 0), (0, 1), (1, 1), (1, 0))]
        partes = [np.stack(cantos, axis=1)]
        q = self.molde.recheio.quadrilateros
        for e_, (a, b) in enumerate(self.do_vao.tolist()):
            nos = self.no_vao(tubo, base, e_, np.arange(a, b + 1))
            partes.append(np.concatenate([nos[:-1][:, q], nos[1:][:, q]], axis=2).reshape(-1, 8))
        todas = np.concatenate(partes)
        return todas[:, [4, 5, 6, 7, 0, 1, 2, 3]] if self.do_avesso else todas

    # ---- a parede ------------------------------------------------------------------------------------------------------------------------------------
    @cached_property
    def parede(self) -> np.ndarray:
        """(faces, 5): (a célula, a face dela, a parte da parede, o pedaço liso, quantas células a pilha em cima dela tem com certeza)."""
        x, n = self.encaixe, len(self.da_moldura)
        kappa, e, j, r = self.da_moldura.T
        partes = []

        def por(celula: np.ndarray, face: np.ndarray | int, parte: int, pedaco: np.ndarray | int, camadas: np.ndarray | int) -> None:
            partes.append(np.stack(np.broadcast_arrays(celula, face, parte, pedaco, camadas), axis=1))

        faixa = j < self.molde.n_faixa
        por(np.flatnonzero((r == 0) & faixa), NA_PAREDE, FAIXA, 0, x.n_fora)
        por(np.flatnonzero((r == 0) & ~faixa), NA_PAREDE, TAMPA, 0, x.n_fora)
        recheio = self.molde.recheio
        por_passo, faces = len(recheio.quadrilateros), len(recheio.parede)
        n_passos = len(self.do_recheio) // por_passo
        celula = n + np.arange(n_passos)[:, None] * por_passo + recheio.parede[:, 0]
        por(celula.ravel(), LADO_0 + np.tile(recheio.parede[:, 1], n_passos), VAO, np.tile(recheio.pedaco == PONTA_DO_BICO, n_passos).astype(np.int64),
            np.tile(recheio.camadas + (x.n_fora - self.n_camadas) * recheio.ate_a_boca, n_passos))
        # ---- os planos em que o vão começa e acaba, dos dois lados deles
        na_tampa = ~faixa & (r < self.n_camadas)
        inicio = np.cumsum([0, *(self.do_vao[:, 1] - self.do_vao[:, 0]).tolist()])
        for i, (a, b) in enumerate(self.do_vao.tolist()):
            quadrados = np.arange(por_passo)
            por(np.flatnonzero(na_tampa & (e == i) & (kappa == a - 1)), self.face_de_depois, FECHO, 4, (x.liso + x.passagem - 1) * self.passos)
            por(n + inicio[i] * por_passo + quadrados, self.face_de_antes, FECHO, 2, b - a)
            por(n + (inicio[i + 1] - 1) * por_passo + quadrados, self.face_de_depois, FECHO, 3, b - a)
            por(np.flatnonzero(na_tampa & (e == i) & (kappa == b)), self.face_de_antes, FECHO, 5, (x.liso + x.passagem - 1) * self.passos)
        return np.concatenate(partes)

    # ---- o encontro com o miolo ----------------------------------------------------------------------------------------------------------------------
    def cortes(self, tubo: np.ndarray, base: int) -> np.ndarray:
        """(m, 4): (a célula, a face, os dois pontos da diagonal) das que encostam no miolo num salto; as células contam-se da primeira daqui."""
        kappa, e, j, r = self.da_moldura.T
        inteira = (self.coluna(kappa, e, j) >= 0) & (self.coluna(kappa + 1, e, j + 1) <= self.encaixe.estacoes)
        quais = np.flatnonzero((r == self.encaixe.n_fora - 1) & self.salta(kappa) & inteira)
        r = np.full(len(quais), self.encaixe.n_fora)
        um = self.na_moldura(tubo, base, kappa[quais], e[quais], j[quais] + 1, r)
        outro = self.na_moldura(tubo, base, kappa[quais] + 1, e[quais], j[quais], r)
        return np.stack([quais, np.full(len(quais), PARA_O_EIXO), um, outro], axis=1)

    def cortes_do_miolo(self, tubo: np.ndarray) -> np.ndarray:
        """(m, 4): (a estação da caixa, a face em volta, os dois pontos da diagonal) das células do tubo que encostam na carcaça num salto."""
        x = self.encaixe
        kappa = np.arange(x.n_volta)
        kappa = kappa[self.salta(kappa)]
        q, kappa = (v.ravel() for v in np.meshgrid(np.arange(x.estacoes), kappa, indexing="ij"))
        de, ate = (x.estacoes - (q + mais) if x.ao_contrario else q + mais for mais in (0, 1))
        um, outro = x.giro * kappa % x.n_volta, x.giro * (kappa + 1) % x.n_volta
        em_volta = np.where(x.giro > 0, um, outro)                               # a face j vai do ponto j ao j + 1
        return np.stack([np.minimum(de, ate), em_volta, tubo[de, x.n_fora, um], tubo[ate, x.n_fora, outro]], axis=1)
