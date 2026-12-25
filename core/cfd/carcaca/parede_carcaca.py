"""A PAREDE de uma malha com a carcaça, face a face (core/cfd/avulsas/parede_avulsas.py). O lugar de uma face das tiras diz-se como o das outras: o s da linha
de centro e o ângulo em volta do tubo do centro dela. Entre as faces de uma volta do tubo contam as de todas as profundidades do vão naquele s.

AS PARTES de uma tira (core/cfd/carcaca/linha.PARTES) têm nome: a areia tira mais da que olha para o escoamento. A face estreita em que a malha acaba dentro do
bico, onde o gancho e o fundo do vão se encontram, conta com o fundo. A carcaça vai pelo corte inteiro, e um ponto de maior erosão pode cair numa tira logo
depois do alvo: a parte de uma face diz-se em qualquer tira, e a erosão de cada parte (`por_parte`) mede-se só nas do alvo.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property

import numpy as np

from core.cfd import faces_parede, superficie
from core.cfd.avulsas import parede_avulsas
from core.cfd.avulsas.parede_avulsas import SuperficieComAvulsas
from core.cfd.carcaca.enrolado import FAIXA, VAO
from core.cfd.carcaca.linha import FUNDO, PARTES
from core.cfd.carcaca.malha_carcaca import MalhaComCarcaca
from core.cfd.carcaca.molde import TIRA
from core.cfd.faces_parede import NaParede
from core.cfd.superficie import Superficie


@dataclass(frozen=True)
class SuperficieComCarcaca(SuperficieComAvulsas):
    malha: MalhaComCarcaca

    @cached_property
    def partes(self) -> np.ndarray:
        """(faces,): a parte da tira em que cada face está, na ordem de core/cfd/carcaca/linha.PARTES; −1 nas que não são de uma tira e nas que ainda não
        têm a forma dela."""
        x, saida = self.malha.enrolado, np.full(len(self), -1, dtype=np.int64)
        celula, _face, parte, pedaco, _camadas = x.parede.T
        molhada, moldura, recheio = x.molde.vao.molhada, x.molde.moldura[:, 0], x.molde.recheio
        faixa = np.flatnonzero(parte == FAIXA)
        k, e, j, _r = x.da_moldura[celula[faixa]].T
        formada = self.malha.lugar.e_carcaca(k, e, j)
        da_coluna = molhada.parte((moldura[:x.molde.n_faixa] + moldura[1:x.molde.n_faixa + 1]) / 2.0)
        saida[self.n_dos_tubos + faixa[formada]] = da_coluna[j[formada]]
        quadrilatero, lado = recheio.parede.T
        nos = recheio.quadrilateros[quadrilatero]
        linhas = np.arange(len(nos))
        do_vao = molhada.parte((recheio.nos[nos[linhas, lado]] + recheio.nos[nos[linhas, (lado + 1) % 4]]) / 2.0)
        vao = np.flatnonzero(parte == VAO)
        saida[self.n_dos_tubos + vao] = np.where(pedaco[vao] == TIRA, np.tile(do_vao, len(vao) // len(do_vao)), PARTES.index(FUNDO))
        return saida

    @cached_property
    def por_parte(self) -> dict[str, np.ndarray]:
        """As do alvo que têm faces: um mais curto que uma volta da tira pode não ter todas."""
        faces = {nome: (self.partes == i) & self.no_alvo for i, nome in enumerate(PARTES)}
        return {nome: dela for nome, dela in faces.items() if dela.any()}

    def parte_da_face(self, face: int) -> str | None:
        parte = int(self.partes[face])
        return None if parte < 0 else PARTES[parte]

    def lugares_das_avulsas(self) -> tuple[np.ndarray, np.ndarray]:
        malha, tubo = self.malha, self.malha.tubo_da_carcaca
        antes = sum(float(t.estacoes[-1]) for t in malha.tubos[:malha.na_carcaca])
        estacao, _angulo = malha.lugares_da_parede
        s = np.interp(estacao, np.arange(len(tubo.estacoes)), tubo.estacoes)
        unicos, onde = np.unique(s, return_inverse=True)
        centro, t, e1, e2 = tubo.varredura.triedros(unicos)[onde].transpose(1, 0, 2)
        braco = self.centros[self.n_dos_tubos:] - centro
        return antes + s + (braco * t).sum(axis=1), np.arctan2((braco * e2).sum(axis=1), (braco * e1).sum(axis=1))


@superficie.da_malha.register
def da_malha(malha: MalhaComCarcaca) -> Superficie:
    return parede_avulsas.montar(SuperficieComCarcaca, malha)


@faces_parede.em_volta.register
def em_volta(malha: MalhaComCarcaca, valores: NaParede) -> list[np.ndarray]:
    """As faces das tiras entram na estação em que estão; as linhas mais curtas acabam com nan."""
    saida, i = list(valores.lados[:malha.n_na_linha]), malha.na_carcaca
    tubo = malha.tubo_da_carcaca
    estacao = np.minimum(malha.lugares_da_parede[0].astype(np.int64), tubo.n_ao_longo - 1)
    ordem = np.argsort(estacao, kind="stable")
    quantas = np.bincount(estacao, minlength=tubo.n_ao_longo)
    coluna = np.arange(len(estacao)) - np.repeat(np.cumsum(quantas) - quantas, quantas)
    a_mais = np.full((tubo.n_ao_longo, int(quantas.max())), np.nan)
    a_mais[estacao[ordem], coluna] = valores.avulsas[ordem]
    saida[i] = np.concatenate([saida[i], a_mais], axis=1)
    return saida
