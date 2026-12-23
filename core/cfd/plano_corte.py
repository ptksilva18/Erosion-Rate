"""O PLANO DO CORTE pelo eixo: que pontos da malha um corte por ele mostra, e onde no papel (os desenhos de
core/cfd/desenho_malha_corte.py e de core/cfd/desenho_campos.py).

O plano é o do tê ou o da curva do alvo; num alvo reto, o de simetria da malha (core/cfd/varredura.py). Ele é uma linha da malha:
nenhum ponto sai do lugar para aparecer no papel. O corte vai até MARGEM_CORTE_D além do alvo, para onde a linha de centro sai
desse plano, e tem no máximo CELULAS_CORTE ao longo: a legenda diz quanto da linha está nele.

ESTICADO: a linha de centro do alvo nem sempre cabe num plano que seja linha da malha (um riser que muda de direção, uma curva fora
do plano de um tê do mesmo corte). O papel leva então o s de cada ponto e a distância dele ao eixo: a curva aparece reta, com os
dois lados do mesmo comprimento, e a nota do desenho diz isso.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from core.cfd import janela_malha, secao_malha
from core.cfd.desenho import FRACAO_SETA, TOL_PLANO, no_papel
from core.cfd.dominio import ResultadoCFD
from core.cfd.janela_malha import Janela
from core.cfd.malha_bloco import Malha
from core.cfd.malha_tubo import Tubo
from core.geometria.malha3d import Ponto3, diferenca, escalar
from core.geometria.primitivas import Ponto, Seta, Tracado

MARGEM_CORTE_D = 0.5          # quanto o corte mostra além do alvo, em diâmetros
CELULAS_CORTE = 1500          # as mais que o corte mostra ao longo do tubo: o alvo de um riser tem dezenas de metros


@dataclass(frozen=True)
class PlanoDoCorte:
    janela: Janela
    quarto: int                      # o diâmetro da seção que ele mostra (_quarto)
    centro: Ponto3                   # o ponto da linha de centro que cai na origem do papel
    eixos: np.ndarray | None         # as direções para a direita e para cima do papel; None no corte esticado

    @property
    def plano(self) -> bool:
        return self.eixos is not None

    @property
    def diametro(self) -> np.ndarray:
        """Os números dos pontos da seção que o corte mostra, de uma parede à outra."""
        return secao_malha.diametro(self.janela.malha.secao, self.quarto)

    def partes(self) -> list[tuple[int, int, int]]:
        """(o tubo, a primeira estação dele no corte e a última), as pernas cegas no fim."""
        tubos = self.janela.malha.tubos
        return self.janela.trechos() + [(i, 0, tubos[i].n_ao_longo) for i in self.janela.cegas()]

    def papel(self, i: int, a: int, b: int) -> np.ndarray:
        """(estações de a a b do tubo i, pontos do diâmetro, 2) [m]"""
        tubo = self.janela.malha.tubos[i]
        pontos = tubo.secoes(slice(a, b + 1))[:, self.diametro]
        return _esticar(tubo, a, b, self.quarto, pontos) if self.eixos is None else (pontos - self.centro) @ self.eixos.T

    def paredes(self) -> tuple[list[tuple[Ponto, ...]], list[tuple[Ponto, ...]]]:
        """As linhas da parede de fora do alvo e as da parede dele."""
        paredes, do_alvo = [], []
        for i, a, b in self.partes():
            tubo, xy = self.janela.malha.tubos[i], self.papel(i, a, b)
            for de, ate, onde in ((a, min(tubo.alvo0, b), paredes), (max(a, tubo.alvo0), min(tubo.alvo1, b), do_alvo),
                                  (max(tubo.alvo1, a), b, paredes)):
                if ate > de:
                    onde += [em_pontos(xy[de - a:ate - a + 1, j]) for j in (0, -1)]
            if tubo.cego:
                (do_alvo if tubo.fundo_alvo else paredes).append(em_pontos(xy[-1]))
        return paredes, do_alvo

    def contorno(self) -> list[Tracado | Seta]:
        """As paredes, a do alvo no estilo dela, e o sentido do escoamento nas duas pontas, por fora do desenho."""
        paredes, do_alvo = self.paredes()
        na_parede = np.array([p for grupo in (paredes, do_alvo) for lado in grupo for p in lado])
        return [*(Tracado(tuple(grupo), estilo) for grupo, estilo in ((paredes, "parede"), (do_alvo, "erosao")) if grupo),
                *self._setas(float(np.ptp(na_parede, axis=0).max()))]

    def _setas(self, extensao: float) -> list[Seta]:
        """O comprimento é o das outras setas do CFD."""
        trechos, quanto = self.janela.trechos(), FRACAO_SETA * extensao
        setas = []
        for (i, k), chega in (((trechos[0][0], trechos[0][1]), True), ((trechos[-1][0], trechos[-1][2]), False)):
            tubo = self.janela.malha.tubos[i]
            s = float(tubo.estacoes[k])
            ponto, t, _e1, _e2 = (np.array(v) for v in tubo.varredura.em(s))
            ponta, ao_longo = (((s, 0.0), (1.0, 0.0)) if self.eixos is None
                               else (self.eixos @ (ponto - self.centro), self.eixos @ t))
            a, b = em_pontos((np.array(ponta), np.array(ponta) + (-quanto if chega else quanto) * np.array(ao_longo)))
            setas.append(Seta(b, a) if chega else Seta(a, b))
        return setas


def em_pontos(xy: Sequence[Sequence[float]] | np.ndarray) -> tuple[Ponto, ...]:
    return tuple((float(x), float(y)) for x, y in xy)


def do_corte(res: ResultadoCFD) -> PlanoDoCorte:
    malha = res.malha
    do_meio, k = janela_malha.estacao_do_meio(malha)
    tubo = malha.tubos[do_meio]
    quarto = _quarto(malha, tubo, k)
    centro, t, e1, e2 = tubo.varredura.em(float(tubo.estacoes[k]))
    fora = np.cross(t, e1 if quarto % 2 == 0 else e2)
    volta = janela_malha.em_volta_do_alvo(malha, CELULAS_CORTE, MARGEM_CORTE_D * res.caso.d)
    antes = sum(anterior.n_ao_longo for anterior in malha.tubos[:do_meio])
    janela = _no_plano(volta, antes + k, fora)
    s, folga = janela_malha.estacoes_em_fila(malha), TOL_PLANO * res.caso.d
    plano = ((janela.a == volta.a or s[janela.a] <= malha.dominio.s0_alvo + folga)
             and (janela.b == volta.b or s[janela.b] >= malha.dominio.s1_alvo - folga))      # se o alvo inteiro está nele
    if not plano:                                                                            # só o tubo do alvo
        return PlanoDoCorte(Janela(malha, max(volta.a, antes), min(volta.b, antes + tubo.n_ao_longo)), quarto, centro, None)
    return PlanoDoCorte(janela, quarto, centro, _eixos_do_papel(janela, centro, fora))


def _quarto(malha: Malha, tubo: Tubo, k: int) -> int:
    """O diâmetro da seção que o corte mostra, em quartos de volta a partir de e1: o do plano do tê do alvo, ou o mais perto do
    plano da curva em que está a estação k; num tubo reto, o de e1."""
    te = janela_malha.te_do_alvo(malha)
    if te is not None:
        return te.quarto
    s = float(tubo.estacoes[k])
    n = tubo.varredura.linha.normal(s)
    if n is None:
        return 0
    _centro, _t, e1, e2 = tubo.varredura.em(s)
    return 0 if abs(escalar(n, e1)) >= abs(escalar(n, e2)) else 1


def _no_plano(janela: Janela, meio: int, fora: np.ndarray) -> Janela:
    """O pedaço da janela em volta da estação `meio` da fila em que a linha de centro fica no plano de normal `fora`."""
    malha = janela.malha
    sai = np.concatenate([np.abs(tubo.varredura.triedros(tubo.estacoes)[0 if i == 0 else 1:, 1] @ fora) > TOL_PLANO
                          for i, tubo in enumerate(malha.tubos[:malha.n_na_linha])])
    antes, depois = np.flatnonzero(sai[janela.a:meio]), np.flatnonzero(sai[meio:janela.b + 1])
    return Janela(malha, janela.a + int(antes[-1]) + 1 if len(antes) else janela.a,
                  meio + int(depois[0]) - 1 if len(depois) else janela.b)


def _eixos_do_papel(janela: Janela, centro: Ponto3, fora: np.ndarray) -> np.ndarray:
    """As direções para a direita e para cima do papel, em linhas (core/cfd/desenho.py)."""
    (i, a, _), (j, _, b) = janela.trechos()[0], janela.trechos()[-1]
    primeiro, ultimo = janela.malha.tubos[i], janela.malha.tubos[j]
    comeco, fim = primeiro.varredura.em(float(primeiro.estacoes[a])), ultimo.varredura.em(float(ultimo.estacoes[b]))
    papel = no_papel(tuple(float(x) for x in fora), centro, comeco[1], diferenca(fim[0], comeco[0]))
    return np.array([papel.x, papel.y])


def _esticar(tubo: Tubo, a: int, b: int, quarto: int, pontos: np.ndarray) -> np.ndarray:
    """O papel dos `pontos` das estações a a b do tubo com a linha de centro esticada: (o s, a distância ao eixo) [m]."""
    s = tubo.estacoes[a:b + 1]
    triedros = tubo.varredura.triedros(s)
    do_eixo = pontos - triedros[:, None, 0]
    ao_longo = np.einsum("kij,kj->ki", do_eixo, triedros[:, 1])
    return np.stack([s[:, None] + ao_longo, np.einsum("kij,kj->ki", do_eixo, triedros[:, 2 + quarto % 2])], axis=-1)
