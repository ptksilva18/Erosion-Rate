"""A PARTE DA MALHA que um desenho mostra: os tubos da linha de centro em fila, contados em células da entrada à saída, e um
intervalo deles em volta do alvo. Uma perna cega entra inteira quando o nó do tê dela está no intervalo.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from core.cfd.malha_bloco import Malha
from core.cfd.topologia import Te


@dataclass(frozen=True)
class Janela:
    malha: Malha
    a: int                         # a primeira e a última estação da fila; a emenda de dois tubos conta uma vez
    b: int

    @property
    def inteira(self) -> bool:
        return (self.a, self.b) == (0, self.malha.n_ao_longo)

    @property
    def com_avulsas(self) -> bool:
        """Se as células que não são de tubo nenhum estão nela."""
        delas = das_avulsas(self.malha)
        return delas is not None and self.a < delas[1] and self.b > delas[0]

    def trechos(self) -> list[tuple[int, int, int]]:
        """(o tubo, a primeira estação dele no intervalo e a última) dos tubos da linha de centro."""
        saida, antes = [], 0
        for t in range(self.malha.n_na_linha):
            n = self.malha.tubos[t].n_ao_longo
            i, f = max(self.a - antes, 0), min(self.b - antes, n)
            if f > i:
                saida.append((t, i, f))
            antes += n
        return saida

    def cegas(self) -> list[int]:
        """As pernas cegas dos tês do intervalo: um nó na ponta dele não conta."""
        dentro = {t for t, _i, _f in self.trechos()}
        return [te.cega for te in self.malha.tes if te.chega in dentro and te.sai in dentro]

    def comprimento(self) -> float:
        """O da linha de centro desenhada [m]."""
        return float(sum(self.malha.tubos[t].estacoes[f] - self.malha.tubos[t].estacoes[i] for t, i, f in self.trechos()))


def estacoes_em_fila(malha: Malha) -> np.ndarray:
    """O s de cada estação da fila, contado da entrada [m]."""
    partes, antes = [np.zeros(1)], 0.0
    for tubo in malha.tubos[:malha.n_na_linha]:
        partes.append(antes + tubo.estacoes[1:])
        antes += float(tubo.estacoes[-1])
    return np.concatenate(partes)


def do_alvo(malha: Malha) -> tuple[int, int]:
    """A primeira e a última estação do alvo na fila."""
    antes = np.cumsum([0, *(tubo.n_ao_longo for tubo in malha.tubos)])
    pontas = [int(antes[i]) + k for i, *estacoes in malha.alvo_nos_tubos() for k in estacoes]
    return min(pontas), max(pontas)


def das_avulsas(malha: Malha) -> tuple[int, int] | None:
    """A primeira e a última estação da fila entre as quais há células que não são de tubo nenhum; None sem elas."""
    if not malha.caixas_na_linha:
        return None
    antes = np.cumsum([0, *(tubo.n_ao_longo for tubo in malha.tubos)])
    pontas = [int(antes[i]) + k for i, *estacoes in malha.caixas_na_linha for k in estacoes]
    return min(pontas), max(pontas)


def te_do_alvo(malha: Malha) -> Te | None:
    """O tê que é o alvo; None quando o alvo é outra coisa."""
    return next((te for te in malha.tes if malha.tubos[te.cega].fundo_alvo), None)


def estacao_do_meio(malha: Malha) -> tuple[int, int]:
    """O tubo e a estação dele mais perto do meio do alvo; num tê e num choke, a do cruzamento dos eixos, no fim do tubo que chega: o meio do
    alvo só cai nela quando a dobra é de 90°."""
    te = te_do_alvo(malha)
    if te is not None:
        return te.chega, malha.tubos[te.chega].n_ao_longo
    if malha.no_eixo_da_gaiola is not None:
        return malha.no_eixo_da_gaiola
    meio = (malha.dominio.s0_alvo + malha.dominio.s1_alvo) / 2.0
    k = int(np.abs(estacoes_em_fila(malha) - meio).argmin())
    for i, tubo in enumerate(malha.tubos[:malha.n_na_linha]):
        if k <= tubo.n_ao_longo:
            return i, k
        k -= tubo.n_ao_longo
    raise ValueError(k)


def em_volta_do_alvo(malha: Malha, celulas: int, margem: float | None = None) -> Janela:
    """No máximo `celulas` ao longo da linha e das pernas cegas, em volta do meio do alvo; com `margem` [m], também sem passar
    dela para os dois lados do alvo."""
    a0, a1 = do_alvo(malha)
    baixo, alto = 0, malha.n_ao_longo
    if margem is not None:
        s = estacoes_em_fila(malha)
        baixo = int(np.searchsorted(s, s[a0] - margem))
        alto = int(np.searchsorted(s, s[a1] + margem, side="right")) - 1
    nas_cegas = sum(malha.tubos[t].n_ao_longo for t in Janela(malha, baixo, alto).cegas())
    if alto - baixo + nas_cegas > celulas:
        cabem = min(max(1, celulas - nas_cegas), alto - baixo)
        baixo = min(max((a0 + a1 - cabem) // 2, baixo), alto - cabem)
        alto = baixo + cabem
    delas = das_avulsas(malha)
    if delas is not None and malha.aneis_das_avulsas is None:     # um pedaço da linha que é só de avulsas não se parte
        baixo, alto = (fora if delas[0] < k < delas[1] else k for k, fora in ((baixo, delas[0]), (alto, delas[1])))
    return Janela(malha, baixo, alto)
