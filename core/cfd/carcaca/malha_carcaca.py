"""A MALHA DE UM DUTO COM A CARCAÇA: a de tubos sem os anéis de fora de uma caixa de estações, e no lugar deles as células da carcaça enrolada
(core/cfd/carcaca/enrolado.py e lugar.py), que são as avulsas dela (core/cfd/avulsas/malha_avulsas.py). As faces da parede das avulsas, em ordem: as de cima
das tiras, as das tampas junto das pontas, as de dentro dos vãos e as dos planos em que eles começam e acabam.

A PAREDE-ALVO são as faces dela entre as duas estações do alvo do tubo, contadas pela coluna em que estão.
"""
from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass
from functools import cached_property

import numpy as np

from core.cfd import digital, malha_bloco, superficie, tetraedros
from core.cfd.avulsas.malha_avulsas import Caixa, MalhaComAvulsas
from core.cfd.carcaca.enrolado import FAIXA, FECHO, Enrolado
from core.cfd.carcaca.lugar import Lugar
from core.cfd.carcaca.passo import Passo
from core.cfd.livre import costura, dos_hexaedros
from core.cfd.livre.poliedros import Poliedros
from core.cfd.malha_tubo import Tubo
from core.geometria.camadas.tira import Escondido
from core.geometria.malha3d import vezes

MM = 1.0e-3
RUGOSIDADE_D = 1.0 / 250.0                # a regra prática da API RP 17B para um furo com carcaça: a rugosidade é o diâmetro interno dividido por 250


@dataclass(frozen=True)
class MalhaComCarcaca(MalhaComAvulsas):
    na_carcaca: int = 0                       # o tubo em que ela está
    enrolado: Enrolado | None = None
    passo: Passo | None = None
    escondido: Escondido | None = None        # o da tira, para os desenhos (core/cfd/carcaca/tiras_no_plano.py); None quando não se sabe

    # ---- a malha de tubos ---------------------------------------------------------------------------------------------------------------------------
    @property
    def tubo_da_carcaca(self) -> Tubo:
        return self.tubos[self.na_carcaca]

    @cached_property
    def lugar(self) -> Lugar:
        return Lugar(self.enrolado, self.tubo_da_carcaca, self.passo)

    @cached_property
    def caixas(self) -> tuple[Caixa, ...]:
        x = self.enrolado.encaixe
        return (Caixa(self.na_carcaca, x.k0, x.k0 + x.estacoes, np.arange(self.secao.n_celulas) < x.n_fora * self.secao.n_volta),)

    @property
    def aneis_das_avulsas(self) -> int:
        return self.enrolado.encaixe.n_fora

    @cached_property
    def _da_caixa(self) -> np.ndarray:
        """(K + 1, n_fora + 1, n_volta): os números, na malha cheia, dos pontos em que a carcaça e o tubo se encontram e dos que ficam entre eles."""
        x, topo = self.enrolado.encaixe, self.cheia.topologia
        return np.stack([topo.numeros(self.na_carcaca, x.k0 + q)[:(x.n_fora + 1) * x.n_volta] for q in range(x.estacoes + 1)]).reshape(
            x.estacoes + 1, x.n_fora + 1, x.n_volta)

    # ---- os tamanhos --------------------------------------------------------------------------------------------------------------------------------
    @property
    def n_avulsas(self) -> int:
        return self.enrolado.n_celulas

    @property
    def n_pontos_novos(self) -> int:
        return self.enrolado.n_novos

    @property
    def n_pontos(self) -> int:
        return len(self.usados)

    # ---- as células ---------------------------------------------------------------------------------------------------------------------------------
    @cached_property
    def celulas_avulsas(self) -> np.ndarray:
        return self.enrolado.celulas(self._da_caixa, self.cheia.n_pontos)

    @cached_property
    def borda_das_avulsas(self) -> np.ndarray:
        saida = np.zeros((self.n_avulsas, 6), dtype=np.int64)
        celula, face = self.enrolado.parede.T[:2]
        saida[celula, face] = tetraedros.PAREDE - np.arange(len(celula))
        return saida

    @cached_property
    def _pelas_faces(self) -> tuple[Poliedros, np.ndarray]:
        """(a malha vista pelas faces, a célula do outro lado de cada face)."""
        x, tubo = self.enrolado, self._da_caixa
        nova = np.cumsum(self.ficam) - 1
        antes, m = self._antes(self.na_carcaca) + x.encaixe.k0, self.secao.n_celulas
        do_miolo = x.cortes_do_miolo(tubo)
        celula = nova[(antes + do_miolo[:, 0]) * m + x.encaixe.n_fora * self.secao.n_volta + do_miolo[:, 1]]
        das_tiras = x.cortes(tubo, self.cheia.n_pontos)
        cortes = np.concatenate([np.column_stack([celula, np.full(len(celula), tetraedros.DA_PAREDE), do_miolo[:, 2:]]),
                                 np.column_stack([self.n_dos_tubos + das_tiras[:, 0], das_tiras[:, 1:]])])
        numeros = np.zeros(self.cheia.n_pontos + self.n_pontos_novos, dtype=np.int64)
        numeros[self.usados] = np.arange(len(self.usados))
        cortes[:, 2:] = numeros[cortes[:, 2:]]
        no_alvo = np.concatenate([superficie.do_alvo(self.cheia)[self.faces_que_ficam], self.avulsa_no_alvo])
        nomes = [(nome, nome in (malha_bloco.PAREDE, malha_bloco.PAREDE_ALVO)) for nome in malha_bloco.REGIOES]
        return costura.de_celulas(self.pontos(), self.celulas, dos_hexaedros.regioes(self.borda, no_alvo), nomes, cortes)

    @property
    def poliedros(self) -> Poliedros:
        return self._pelas_faces[0]

    @property
    def vizinhas(self) -> np.ndarray:
        """(n, 6): a célula do outro lado de cada face; −1 na borda e numa face cortada."""
        return self._pelas_faces[1]

    # ---- os pontos ----------------------------------------------------------------------------------------------------------------------------------
    def pontos_de_projeto(self) -> np.ndarray:
        x, tubo = self.enrolado.encaixe, self.tubo_da_carcaca
        caixa = tubo.secoes(slice(x.k0, x.k0 + x.estacoes + 1), aneis=x.n_fora + 1).reshape(x.estacoes + 1, x.n_fora + 1, x.n_volta, 3)
        novos = self.lugar.novos(caixa)
        return np.concatenate([self.cheia.pontos(), novos])

    # ---- a parede -----------------------------------------------------------------------------------------------------------------------------------
    def lados_do_alvo(self) -> tuple[float, float]:
        """(o maior lado no corte da tira, o maior ao longo dela) das faces da parede-alvo, sem as dos planos em que os vãos acabam [m]."""
        p = self.cantos_das_avulsas[self.avulsa_no_alvo & ~self.fechos_do_vao]
        lados = np.linalg.norm(np.roll(p, -1, axis=1) - p, axis=2)
        return float(lados[:, ::2].max()), float(lados[:, 1::2].max())

    @cached_property
    def folga(self) -> tuple[float, float]:
        """A menor e a maior entre duas tiras, em toda a volta e em todo o comprimento [mm]."""
        _kappa, _e, folga = self.lugar.folgas()
        return float(folga.min()), float(folga.max())

    @property
    def disco_da_tira(self) -> float:
        """4·R·sen(θ/4), com R e θ o raio e o giro da dobra que olha para o escoamento: com o centro no meio do arco dela, ele acaba nas duas pontas."""
        perf = self.enrolado.molde.vao.molhada.perfil
        contra = self.enrolado.encaixe.ao_contrario
        raio, giro = (perf.raio_alma, perf.phi) if contra else (perf.raio_gancho, math.pi / 2.0)
        return 4.0 * raio * math.sin(giro / 4.0) * MM

    def tiras_na_entrada(self, ate: float) -> tuple[int, int]:
        """A segunda fica o mais longe que couber; ao menos uma tira adiante da primeira."""
        x, s = self.enrolado.encaixe, self.tubo_da_carcaca.estacoes
        primeira = x.k0 + x.liso + x.passagem
        cabem = (int(np.searchsorted(s, ate, side="right")) - 2 - primeira) // self.enrolado.m
        return primeira, primeira + self.enrolado.m * max(cabem, 1)

    @cached_property
    def em_cima_das_tiras(self) -> np.ndarray:
        return self.enrolado.parede[:, 2] == FAIXA

    @cached_property
    def fechos_do_vao(self) -> np.ndarray:
        return self.enrolado.parede[:, 2] == FECHO

    @property
    def rugosidade_equivalente(self) -> float:
        return RUGOSIDADE_D * 2.0 * self.lugar.raio

    @cached_property
    def lugares_da_parede(self) -> tuple[np.ndarray, np.ndarray]:
        """(a estação do tubo, sem arredondar; o ângulo em volta dele) de cada face da parede das avulsas."""
        x, t = self.enrolado, self.enrolado.encaixe
        celula, face = x.parede.T[:2]
        kappa = np.empty(len(celula))
        coluna = np.empty(len(celula))
        n = len(x.da_moldura)
        da_moldura = celula < n
        k, e, j, _r = x.da_moldura[celula[da_moldura]].T
        kappa[da_moldura], coluna[da_moldura] = k + 0.5, e * x.m + j + 0.5
        k, e, qual = x.do_recheio[celula[~da_moldura] - n].T
        q = x.molde.recheio.quadrilateros[qual]
        no_molde = x.molde.recheio.nos[:, 0][q].mean(axis=1)
        passo = x.molde.vao.molhada.perfil.p
        kappa[~da_moldura], coluna[~da_moldura] = k + 0.5, (e + (no_molde - self.lugar.comeco) / passo) * x.m
        kappa += np.select([face == x.face_de_antes, face == x.face_de_depois], [-0.5, 0.5], 0.0)
        coluna = np.clip(coluna + kappa / x.passos, 0.0, t.estacoes)
        return t.k0 + (t.estacoes - coluna if t.ao_contrario else coluna), (2.0 * math.pi * t.giro * kappa / t.n_volta) % (2.0 * math.pi)

    @cached_property
    def avulsa_no_alvo(self) -> np.ndarray:
        estacao, _angulo = self.lugares_da_parede
        return (estacao >= self.tubo_da_carcaca.alvo0) & (estacao < self.tubo_da_carcaca.alvo1)

    @property
    def paredes_avulsas(self) -> list[tuple[np.ndarray, slice | np.ndarray, bool]]:
        return self.paredes_avulsas_em([(self.na_carcaca, 0, self.tubo_da_carcaca.n_ao_longo)])

    def paredes_avulsas_em(self, trechos: list[tuple[int, int, int]]) -> list[tuple[np.ndarray, slice | np.ndarray, bool]]:
        estacao, _angulo = self.lugares_da_parede
        dentro = np.zeros(len(estacao), dtype=bool)
        for tubo, a, b in trechos:
            if tubo == self.na_carcaca:
                dentro |= (estacao >= a) & ((estacao < b) | (b == self.tubo_da_carcaca.n_ao_longo))
        partes = ((np.flatnonzero(dentro & (self.avulsa_no_alvo == no_alvo)), no_alvo) for no_alvo in (False, True))
        return [(self.cantos_das_avulsas[quais], quais, no_alvo) for quais, no_alvo in partes if len(quais)]

    @property
    def frente_de_dentro(self) -> tuple[float, float, float]:
        """O que o fluido vê das tiras só se vê com o tubo aberto: do lado de dentro da curva, para ver o de fora, em que a areia bate; num duto reto, de
        cima."""
        tubo, dom = self.tubo_da_carcaca, self.dominio
        s = (dom.s0_alvo + dom.s1_alvo) / 2.0
        n = dom.linha.normal(s)
        return vezes(-1.0, tubo.varredura.em(s)[2]) if n is None else n              # num tubo deitado, e1 aponta para baixo (core/cfd/varredura.py)

    @property
    def faces_por_estacao(self) -> int:
        return max(self.secao.n_volta, math.ceil(len(self.enrolado.parede) / self.enrolado.encaixe.estacoes))

    @property
    def fora_dos_tubos(self) -> tuple[np.ndarray, np.ndarray]:
        x, t = self.enrolado, self.enrolado.encaixe
        k, e, j, _r = x.da_moldura.T
        estacao = np.concatenate([np.clip(x.coluna(k, e, j), 0, t.estacoes - 1),
                                  np.clip(x.coluna(x.do_recheio[:, 0], x.do_recheio[:, 1], x.molde.n_faixa), 0, t.estacoes - 1)])
        return np.full(len(estacao), self.na_carcaca), t.k0 + (t.estacoes - 1 - estacao if t.ao_contrario else estacao)

    def impressao(self) -> str:
        """A da malha de tubos e o que decide o lugar do que entra."""
        x = self.enrolado
        m = x.molde
        dos_tubos = super().impressao()
        da_tira = (x.encaixe, m.vao.molhada.perfil, self.passo, m.n_faixa, len(m.recheio.nos))
        soma = hashlib.sha256(repr((digital.exata(dos_tubos), *da_tira)).encode("ascii"))
        for parte in (m.moldura, m.recheio.nos):
            soma.update(np.ascontiguousarray(parte, dtype="<f8").tobytes())
        return digital.selar(soma.hexdigest(), dos_tubos, da_tira, np.asarray(m.moldura, dtype=float), np.asarray(m.recheio.nos, dtype=float))
