"""A PAREDE de uma malha com uma sonda, face a face (core/cfd/avulsas/parede_avulsas.py): as faces das avulsas vão na ordem de core/cfd/sonda/malha_sonda.py, e
o lugar de uma da haste diz-se como o das outras: o s da linha de centro e o ângulo em volta do tubo do centro dela.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property

import numpy as np

from core.cfd import faces_parede, superficie
from core.cfd.avulsas import parede_avulsas
from core.cfd.avulsas.parede_avulsas import SuperficieComAvulsas
from core.cfd.faces_parede import NaParede
from core.cfd.malha_bloco import centro_e_area
from core.cfd.sonda.malha_sonda import MalhaComSonda
from core.cfd.superficie import Ponta, Superficie


@dataclass(frozen=True)
class SuperficieComSonda(SuperficieComAvulsas):
    malha: MalhaComSonda

    def lugares_das_avulsas(self) -> tuple[np.ndarray, np.ndarray]:
        malha, tubo = self.malha, self.malha.tubo_da_sonda
        antes = sum(float(t.estacoes[-1]) for t in malha.tubos[:malha.na_haste])
        centro, t, e1, e2 = tubo.varredura.triedros(np.array([tubo.s_haste]))[0]
        braco = self.centros[self.n_dos_tubos:] - centro
        return antes + tubo.s_haste + braco @ t, np.arctan2(braco @ e2, braco @ e1)

    @cached_property
    def na_sonda(self) -> np.ndarray:
        """(faces,): as da haste, o lado e a ponta."""
        return np.arange(len(self)) >= self.n_dos_tubos + self.malha.faces_da_sonda.lado.start

    @cached_property
    def ponta(self) -> Ponta:
        tubo, faces = self.malha.tubo_da_sonda, np.zeros(len(self), dtype=bool)
        faces[self.faces(self.malha.faces_da_sonda.ponta)] = True
        haste, raio = tubo.desenho.haste, tubo.desenho.raio
        if self.malha.de_projeto is not None:                      # a areia já lhe mudou a forma: a área e a projeção são as das faces dela
            t = np.array(tubo.referencial[1][0])
            return Ponta(faces, float(self.areas[faces].sum()), abs(float(self.areas[faces] @ self.normais[faces] @ t)) / (np.pi * raio ** 2))
        return Ponta(faces, haste.area_da_ponta, (haste.raio / raio) ** 2 * haste.inclinacao)


@superficie.da_malha.register
def da_malha(malha: MalhaComSonda) -> Superficie:
    return parede_avulsas.montar(SuperficieComSonda, malha)


@faces_parede.em_volta.register
def em_volta(malha: MalhaComSonda, valores: NaParede) -> list[np.ndarray]:
    """As faces da parede do tubo embaixo da casca entram na estação em que o centro delas cai; as linhas mais curtas acabam com nan. A haste fica fora."""
    saida, i, c = list(valores.lados[:malha.n_na_linha]), malha.na_haste, malha.coluna
    tubo, ali = malha.tubo_da_sonda, malha.faces_da_sonda.de_baixo.stop
    centro, t, _e1, _e2 = tubo.varredura.triedros(np.array([tubo.s_haste]))[0]
    s = tubo.s_haste + (centro_e_area(malha.cantos_das_avulsas[:ali])[0] - centro) @ t
    estacao = np.clip(np.searchsorted(tubo.estacoes, s, side="right") - 1, c.k0, c.k1 - 1)
    ordem = np.argsort(estacao, kind="stable")
    quantas = np.bincount(estacao, minlength=tubo.n_ao_longo)
    coluna = np.arange(ali) - np.repeat(np.cumsum(quantas) - quantas, quantas)
    a_mais = np.full((tubo.n_ao_longo, int(quantas.max())), np.nan)
    a_mais[estacao[ordem], coluna] = valores.avulsas[:ali][ordem]
    saida[i] = np.concatenate([saida[i], a_mais], axis=1)
    return saida
