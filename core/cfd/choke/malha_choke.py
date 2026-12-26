"""A MALHA DE UM DOMÍNIO COM UM CHOKE: a dos dois tubos sem as estações que o corpo toma, e com as células dele (core/cfd/choke/corpo.py,
obturador.py), que são as avulsas dela (core/cfd/avulsas/malha_avulsas.py), no lugar. As faces da parede das avulsas vão por pedaço da parede, na
ordem de core/cfd/choke/superficies.py, e, em cada um, na das células.

O corpo é todo da parede-alvo. As duas seções em que ele encontra os tubos são as deles, giradas: a da linha de entrada tem o ângulo zero na direção oposta à da
saída, e a do furo, na do escoamento que chega.

O FORMATO DOS BLOCOS (core/cfd/choke/corpo.Formato) escolhe-se aqui: o primeiro de FORMATOS com que a não ortogonalidade fica em BOA ou menos; sem nenhum, o de
menor. A escolha só depende das medidas: a mesma entrada dá sempre a mesma malha.
"""
from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass
from functools import cached_property

import numpy as np

from core.cfd import digital, hexaedros, secao_malha, tetraedros
from core.cfd.avulsas.malha_avulsas import Caixa, MalhaComAvulsas
from core.cfd.choke import corpo, obturador, superficies
from core.cfd.choke.corpo import Blocos, Corpo, Formato
from core.cfd.em_uma_dimensao import Gargalo
from core.cfd.guarnicao import Medidas
from core.cfd.livre import dos_hexaedros
from core.cfd.livre import medidas as qualidade_livre
from core.cfd.malha_bloco import FACES_DO_HEXAEDRO, NO_JATO

FORMATOS = (Formato(), Formato(encolhe_boca=0.72), Formato(encolhe_boca=0.68, abre_a_tampa=0.15))
BOA = 67.0                           # [°]
FRENTE = (-1, 1, 1)                  # de onde se vê o choke por dentro, no referencial dele
QUARTO_DA_ENTRADA, QUARTO_DO_FURO = 1, 2         # o ângulo do corpo é o do tubo mais tantos quartos de volta


def nao_ortogonalidade(c: Corpo) -> float:
    """A maior das faces de dentro do corpo [°]."""
    borda, n = _na_borda(c.celulas, len(c.pontos))
    return float(qualidade_livre.nao_ortogonalidade(dos_hexaedros.vistas(c.pontos, c.celulas, borda, np.zeros(n, dtype=bool))).max())


def _na_borda(celulas: np.ndarray, n_pontos: int) -> tuple[np.ndarray, int]:
    """((n, 6): as faces sem célula do outro lado, com os números de uma parede em core/cfd/tetraedros.py, 0 nas outras; quantas são)."""
    faces = celulas[:, FACES_DO_HEXAEDRO].reshape(-1, 4)
    borda = np.ones(len(faces), dtype=bool)
    for lado in hexaedros.outro_lado(faces, n_pontos):
        borda[lado] = False
    saida = np.zeros(len(faces), dtype=np.int64)
    n = int(borda.sum())
    saida[borda] = tetraedros.PAREDE - np.arange(n)
    return saida.reshape(-1, 6), n


@dataclass(frozen=True)
class MalhaComChoke(MalhaComAvulsas):
    medidas: Medidas | None = None       # com o furo até onde a malha do corpo vai
    blocos: Blocos | None = None
    origem: tuple[float, float, float] = (0.0, 0.0, 0.0)          # do referencial do choke [m]
    eixos: tuple[tuple[float, float, float], ...] = ()            # o X, o Y e o Z dele
    k_entrada: int = 0                   # a estação do primeiro tubo em que o corpo começa
    k_furo: int = 0                      # a do segundo em que ele acaba

    # ---- o corpo ------------------------------------------------------------------------------------------------------------------------------------
    def _montar(self, formato: Formato) -> Corpo:
        return obturador.vestir(self.medidas, self.blocos, corpo.montar(self.medidas, self.blocos, formato), formato.na_subida)

    @cached_property
    def _primeiro(self) -> Corpo:
        return self._montar(FORMATOS[0]) if self.de_projeto is None else self.de_projeto._primeiro

    @cached_property
    def corpo(self) -> Corpo:
        """No referencial do choke, com o melhor formato; sempre o de projeto, antes de a areia gastar a parede."""
        if self.de_projeto is not None:
            return self.de_projeto.corpo
        melhor, menor = self._primeiro, math.inf
        for i, formato in enumerate(FORMATOS):
            feito = self._primeiro if i == 0 else self._montar(formato)
            valor = nao_ortogonalidade(feito)
            if valor < menor:
                melhor, menor = feito, valor
            if menor <= BOA:
                break
        return melhor

    def no_dominio(self, x: np.ndarray) -> np.ndarray:
        return x @ np.array(self.eixos) + np.array(self.origem)

    def no_choke(self, x: np.ndarray) -> np.ndarray:
        return (x - np.array(self.origem)) @ np.array(self.eixos).T

    # ---- o que a malha com avulsas pede -------------------------------------------------------------------------------------------------------------
    @cached_property
    def caixas(self) -> tuple[Caixa, ...]:
        tudo = np.ones(self.secao.n_celulas, dtype=bool)
        return Caixa(0, self.k_entrada, self.tubos[0].n_ao_longo, tudo), Caixa(1, 0, self.k_furo, tudo)

    @property
    def n_avulsas(self) -> int:
        return len(self._primeiro.celulas)

    @property
    def n_pontos_novos(self) -> int:
        return len(self._primeiro.pontos)

    @property
    def n_pontos(self) -> int:
        """Os das estações que o corpo toma saem, menos os das duas em que ele encontra os tubos, que são dos dois."""
        n = self.secao.n_pontos
        return self.cheia.n_pontos + self.n_pontos_novos - n * (self.tubos[0].n_ao_longo - self.k_entrada + self.k_furo) - 2 * n

    @cached_property
    def celulas_avulsas(self) -> np.ndarray:
        topo, c = self.cheia.topologia, self._primeiro
        novo = topo.n_pontos + np.arange(len(c.pontos))
        novo[c.entrada[secao_malha.girados(self.secao, QUARTO_DA_ENTRADA)]] = topo.numeros(0, self.k_entrada)
        novo[c.saida[secao_malha.girados(self.secao, QUARTO_DO_FURO)]] = topo.numeros(1, self.k_furo)
        return novo[c.celulas]

    def pontos_de_projeto(self) -> np.ndarray:
        return np.concatenate([self.cheia.pontos(), self.no_dominio(self.corpo.pontos)])

    @cached_property
    def _faces(self) -> tuple[np.ndarray, np.ndarray]:
        """(a borda das avulsas; o pedaço da parede de cada face delas, na ordem de core/cfd/choke/superficies.pedacos)."""
        c = self._primeiro
        borda, _n = _na_borda(c.celulas, len(c.pontos))
        celula, face = np.nonzero(borda)
        nos = c.celulas[celula[:, None], FACES_DO_HEXAEDRO[face]]
        # as duas seções em que o corpo encontra os tubos não são parede: do outro lado há uma célula deles
        nas_emendas = np.isin(nos, c.entrada).all(axis=1) | np.isin(nos, c.saida).all(axis=1)
        borda[celula[nas_emendas], face[nas_emendas]] = 0
        celula, face, nos = celula[~nas_emendas], face[~nas_emendas], nos[~nas_emendas]
        pedaco = superficies.de_quem(self.medidas, c.pontos[nos])
        ordem = np.argsort(pedaco, kind="stable")
        borda[celula[ordem], face[ordem]] = tetraedros.PAREDE - np.arange(len(ordem))
        return borda, pedaco[ordem]

    @property
    def borda_das_avulsas(self) -> np.ndarray:
        return self._faces[0]

    @property
    def pedacos_das_avulsas(self) -> np.ndarray:
        return self._faces[1]

    @cached_property
    def avulsa_no_alvo(self) -> np.ndarray:
        return np.ones(len(self.pedacos_das_avulsas), dtype=bool)

    # ---- o começo do escoamento ----------------------------------------------------------------------------------------------------------------------
    @property
    def gargalo(self) -> Gargalo:
        return Gargalo(self.tubos[0].n_estacoes - 1, 2.0 * math.sqrt(self.medidas.area_aberta / math.pi))

    @cached_property
    def fora_dos_tubos(self) -> tuple[np.ndarray, np.ndarray]:
        """A galeria, com a boca da entrada e as janelas fechadas, tem o estado do fim da linha de entrada; o furo, o da camada do tubo dele à mesma altura."""
        x = self.corpo.pontos[self.corpo.celulas].mean(axis=1)
        raio, aberto, furo = np.hypot(x[:, 0], x[:, 1]), x[:, 2] < self.medidas.obturador, self.tubos[1]
        no_furo = raio < self.medidas.raio_furo
        tubo = np.where(no_furo, 1, np.where((raio < self.medidas.raio_gaiola) & aberto, NO_JATO, 0))
        camada = np.clip(np.searchsorted(furo.estacoes, -x[:, 2], side="right") - 1, 0, furo.n_ao_longo - 1)
        return tubo, np.where(no_furo, camada, self.k_entrada)

    # ---- para os desenhos ----------------------------------------------------------------------------------------------------------------------------
    @property
    def no_eixo_da_gaiola(self) -> tuple[int, int]:
        return 0, self.tubos[0].n_ao_longo

    @property
    def frente_de_dentro(self) -> tuple[float, float, float]:
        """Do lado da entrada, de cima: a linha de entrada à esquerda e o furo embaixo, como no corte (core/cfd/desenho_choke.py)."""
        return tuple(np.array(FRENTE, dtype=float) @ np.array(self.eixos))

    @property
    def paredes_avulsas(self) -> list[tuple[np.ndarray, slice, bool]]:
        return [(self.cantos_das_avulsas, slice(0, len(self.pedacos_das_avulsas)), True)]

    # ---- o alvo --------------------------------------------------------------------------------------------------------------------------------------
    @property
    def antes_do_alvo(self) -> tuple[int, int]:
        """A camada logo antes do corpo."""
        return 0, self.k_entrada - 1

    def alvo_nos_tubos(self) -> list[tuple[int, int, int]]:
        return [(0, self.k_entrada, self.tubos[0].n_ao_longo), (1, 0, max(self.k_furo, self.tubos[1].alvo1))]

    def lados_do_alvo(self) -> tuple[float, float]:
        """(o maior lado, o maior dos menores lados) das faces da parede do corpo [m]: ali não há um «ao longo» que sirva a todas."""
        p = self.cantos_das_avulsas
        lados = np.linalg.norm(np.roll(p, -1, axis=1) - p, axis=2)
        pares = np.maximum(lados[:, :2], lados[:, 2:])
        return float(pares.max()), float(pares.min(axis=1).max())

    def impressao(self) -> str:
        """A dos tubos e o que decide o corpo."""
        b = self.blocos
        dos_tubos = super().impressao()
        do_corpo = (self.medidas, FORMATOS, BOA, self.origem, self.eixos, self.k_entrada, self.k_furo, b.da_janela, b.na_galeria, b.da_boca, b.aberturas)
        nos_blocos = (b.linhas.angulos, b.linhas.cotas, b.linhas.raios, b.na_gaiola, b.boca, b.cotas_do_furo)
        soma = hashlib.sha256(digital.exata(dos_tubos).encode("ascii"))
        soma.update(repr(do_corpo).encode("ascii"))
        for parte in nos_blocos:
            soma.update(np.ascontiguousarray(parte, dtype="<f8").tobytes())
        return digital.selar(soma.hexdigest(), dos_tubos, do_corpo, tuple(np.asarray(parte, dtype=float) for parte in nos_blocos))
