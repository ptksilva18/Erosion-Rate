"""A MALHA GRAVADA para as contas das equações: as medidas das células e das faces, que faces são a parede e as bocas, e o gradiente.

AS ORDENS. As células vão na ordem do solver. As faces da parede, na de core/cfd/superficie.Superficie, a das cenas e a do mapa da erosão; as das bocas, as da
entrada e depois as da saída.

O GRADIENTE numa célula é o de mínimos quadrados: o que menos erra a variação até cada vizinha e, na borda, até o centro de cada face, com o peso 1/d²,
    g_c = argmin Σ_j (φ_j − φ_c − g·d_j)²/|d_j|² = (Σ_j e_j·e_jᵀ)⁻¹·Σ_j e_j·(φ_j − φ_c)/|d_j|,     e_j = d_j/|d_j|
Um campo que varia a direito sai exato em qualquer malha. O gradiente de Gauss, o que o solver usa na conta dele (core/cfd/livre/gauss.py), erra o de um campo
assim nas células tortas: nas malhas do projeto de exemplo, de 15 a 33 % na pior de cada cem.
Numa face da borda é o da célula encostada nela com a parte que atravessa a face trocada: com d o vetor do centro da célula ao da face e n a normal,
    g = g_c + n·(φ_f − φ_c − g_c·d)/(n·d)
A derivada na direção de d fica a dos dois valores que se têm, e a que corre ao longo da face, a da célula.
"""
from __future__ import annotations

from functools import cached_property
from pathlib import Path

import numpy as np

from core.cfd import dicionario, faces_parede, ordem_celulas, superficie
from core.cfd.dominio import ResultadoCFD
from core.cfd.livre import poliedros
from core.cfd.malha_bloco import ENTRADA, SAIDA
from core.cfd.ordem_celulas import Lugares
from core.cfd.superficie import Superficie
from core.equacoes.catalogo import Lugar


class MalhaLida:
    """OSError, ErroFormato ou ValueError quando os arquivos não estão lá, não se leem ou não são os da malha de `res`."""

    def __init__(self, res: ResultadoCFD, caso: Path) -> None:
        self.res, self.malha = res, poliedros.ler(caso)
        if self.malha.n_celulas != res.malha.n_celulas:
            raise ValueError(f"{self.malha.n_celulas} células, esperadas {res.malha.n_celulas}")
        self.lugares: Lugares = ordem_celulas.lugares(res.malha)
        self.parede: Superficie = superficie.da_malha(res.malha)
        contorno = dicionario.ler_contorno(caso / poliedros.PASTA / "boundary")
        do_solver = self.parede.do_solver(faces_parede.localizar(res.malha, self.lugares, self.malha.dona, contorno), contorno, self.malha.n_faces)
        da_parede = np.empty(len(self.parede), dtype=np.int64)
        quais = np.flatnonzero(do_solver >= 0)
        da_parede[do_solver[quais]] = quais
        self.n_entrada = self.malha.regiao(ENTRADA).n
        # o número de cada face na malha
        self.faces = {Lugar.PAREDE: da_parede,
                      Lugar.BOCAS: np.concatenate([np.arange(self.malha.n_faces)[self.malha.regiao(boca).faces] for boca in (ENTRADA, SAIDA)])}

    @cached_property
    def fechos_do_vao(self) -> np.ndarray | None:
        """Quais faces da parede só fecham o vão atrás de uma tira da carcaça, onde as tiras começam e acabam: não são parede do duto, e o y⁺ não se
        lê nelas (core/cfd/resultado_escoamento.py)."""
        fechos = self.res.malha.fechos_do_vao
        return None if fechos is None else np.concatenate([np.zeros(len(self.parede) - len(fechos), dtype=bool), fechos])      # as avulsas vêm no fim

    def pontos(self, lugar: Lugar) -> int:
        return self.malha.n_celulas if lugar is Lugar.FLUIDO else len(self.faces[lugar])

    def centros(self, lugar: Lugar) -> np.ndarray:
        """[m]"""
        return self.malha.centros if lugar is Lugar.FLUIDO else self.malha.centros_das_faces[self.faces[lugar]]

    def areas(self, lugar: Lugar) -> np.ndarray:
        """[m²]"""
        return np.linalg.norm(self.malha.areas[self.faces[lugar]], axis=1)

    def normais(self, lugar: Lugar) -> np.ndarray:
        """As unitárias, para fora do fluido."""
        area = self.malha.areas[self.faces[lugar]]
        return area / np.linalg.norm(area, axis=1, keepdims=True)

    def da_borda(self, na_borda: np.ndarray, lugar: Lugar) -> np.ndarray:
        """`na_borda`: um valor por face da borda, na ordem do solver."""
        return na_borda[self.faces[lugar] - self.malha.n_dentro]

    # ---- o gradiente ------------------------------------------------------------------------------------------------------------------------
    @cached_property
    def _vizinhas(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """(de cada face, o vetor unitário da célula dona à vizinha ou, na borda, ao centro da face; a distância; de cada célula, (Σ e·eᵀ)⁻¹)."""
        m = self.malha
        d = np.concatenate([m.centros[m.vizinha], m.centros_das_faces[m.n_dentro:]]) - m.centros[m.dona]
        distancia = np.linalg.norm(d, axis=1)
        e = d / distancia[:, None]
        return e, distancia, np.linalg.inv(m.somar(e[:, :, None] * e[:, None, :], sem_sinal=True))

    def gradiente(self, nas_celulas: np.ndarray, na_parede: np.ndarray, nas_bocas: np.ndarray, lugar: Lugar) -> np.ndarray:
        """(pontos, 3, m): a segunda dimensão é a direção da derivada."""
        na_borda = np.empty((self.malha.n_faces - self.malha.n_dentro, nas_celulas.shape[1]))
        for onde, valores in ((Lugar.PAREDE, na_parede), (Lugar.BOCAS, nas_bocas)):
            na_borda[self.faces[onde] - self.malha.n_dentro] = valores
        (e, distancia, inversa), m = self._vizinhas, self.malha
        subida = np.concatenate([nas_celulas[m.vizinha], na_borda]) - nas_celulas[m.dona]
        # vista da vizinha a subida e o vetor trocam os dois de sinal, e o produto é o mesmo
        das_celulas = inversa @ m.somar(e[:, :, None] * (subida / distancia[:, None])[:, None, :], sem_sinal=True)
        if lugar is Lugar.FLUIDO:
            return das_celulas
        dona, n = self.malha.dona[self.faces[lugar]], self.normais(lugar)
        d = self.centros(lugar) - self.malha.centros[dona]
        g, salto = das_celulas[dona], (na_parede if lugar is Lugar.PAREDE else nas_bocas) - nas_celulas[dona]
        falta = (salto - np.einsum("fjm,fj->fm", g, d)) / (n * d).sum(axis=1, keepdims=True)
        return g + n[:, :, None] * falta[:, None, :]
