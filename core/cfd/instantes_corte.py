"""A VELOCIDADE NO CORTE PELO EIXO em cada instante gravado do escoamento no tempo (core/cfd/tempo_disco.py), para a aba Model.

De cada instante leem-se só as células que o corte mostra (core/cfd/desenho_campos.py), e a cor de cada quadrilátero é a média das duas que se encostam
nele, como no permanente. Com todos lidos saem mais dois campos:
    a média        u_m = Σ u_k/n
    a oscilação    √(Σ (u_k − u_m)²/n),   o desvio padrão do módulo da velocidade em volta da média, onde o escoamento mais muda

A ESCALA DE CORES é uma só para todos os instantes, do menor ao maior valor da janela inteira: com uma de cada um, a mesma cor diria velocidades
diferentes ao passar de um para outro. Na parede a velocidade é zero em todos, e a média e a oscilação dela também: é o que os nós dela levam com as cores
suaves.
"""
from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import numpy as np

from core.cfd import campos, desenho_campos, ordem_celulas, plano_corte
from core.cfd.contorno import VELOCIDADE
from core.cfd.dominio import ResultadoCFD
from core.cfd.faces_no_papel import FacesNoPapel
from core.cfd.plano_corte import PlanoDoCorte
from core.geometria.exibicao import Exibicao
from core.geometria.faixa import Faixa
from core.geometria.primitivas import Desenho, Mapa

INSTANTE, MEDIA, OSCILACAO = "instante", "media", "oscilacao"
NA_PAREDE = desenho_campos.NA_PAREDE[desenho_campos.VELOCIDADE]
# o campo → a chave do nome dele, e a da nota do desenho
NOMES = {INSTANTE: "des.leg.cfd.velocidade_janela", MEDIA: "des.leg.cfd.velocidade_media", OSCILACAO: "des.leg.cfd.oscilacao"}
NOTAS = {INSTANTE: "des.nota.cfd_tempo_instante", MEDIA: "des.nota.cfd_tempo_media", OSCILACAO: "des.nota.cfd_tempo_oscilacao"}


@dataclass(frozen=True)
class Instantes:
    corte: PlanoDoCorte
    faces: FacesNoPapel
    velocidade: np.ndarray           # (instantes, quadriláteros) [m/s]
    tempos: tuple[float, ...]        # o de cada um [s]

    def valores(self, campo: str, k: int = 0) -> np.ndarray:
        """[m/s] `k`: qual, em INSTANTE."""
        if campo == INSTANTE:
            return self.velocidade[k]
        return self.velocidade.mean(axis=0) if campo == MEDIA else self.velocidade.std(axis=0)

    def mapa(self, campo: str, k: int = 0, exibicao: Exibicao = Exibicao()) -> Mapa:
        """O que se pinta; a escala de INSTANTE é a da janela inteira."""
        return self.faces.mapa(self.valores(campo, k), exibicao, NA_PAREDE, self._da_janela(exibicao) if campo == INSTANTE else None)

    @cached_property
    def _valores_da_janela(self) -> np.ndarray:
        """O menor e o maior valor de todos os instantes e o menor acima de zero, que é o mínimo de uma escala logarítmica [m/s]."""
        v = self.velocidade
        return np.array([v.min(), v.max(), v[v > 0.0].min() if np.any(v > 0.0) else v.max()])

    def extremos(self, exibicao: Exibicao) -> tuple[float, float]:
        """O menor e o maior desenhados na janela inteira [m/s]."""
        menor, maior = self._valores_da_janela[:2].tolist()
        return (min(menor, NA_PAREDE), max(maior, NA_PAREDE)) if exibicao.suave else (menor, maior)

    def _da_janela(self, exibicao: Exibicao) -> Faixa:
        return exibicao.faixa.em(self._valores_da_janela, np.array(self.extremos(exibicao)))


def ler(res: ResultadoCFD, pastas: list[Path], tempos: list[float]) -> Iterator[Instantes | None]:
    """Um passo por instante, para quem lê poder dizer quantos já leu e desistir no meio: None até ao último, e então todos. OSError, ErroFormato ou
    ValueError quando um arquivo não está lá, não se lê ou não é desta malha."""
    malha, corte = res.malha, plano_corte.do_corte(res)
    numeros = ordem_celulas.lugares(malha).em_ordem(malha, np.arange(malha.n_celulas))
    vizinhas = desenho_campos.nas_celulas_do_corte(res, corte, numeros)
    velocidade = np.empty((len(pastas), len(vizinhas)))
    for k, pasta in enumerate(pastas):
        nas_celulas = campos.ler(pasta / VELOCIDADE).dentro
        if nas_celulas.shape != (malha.n_celulas, 3):
            raise ValueError(f"{pasta.name}/{VELOCIDADE}: não é um campo desta malha")
        velocidade[k] = np.linalg.norm(nas_celulas[vizinhas], axis=2).mean(axis=1)
        yield None if k + 1 < len(pastas) else Instantes(corte, desenho_campos.faces_do_corte(corte), velocidade, tuple(tempos))


def desenhar(instantes: Instantes, campo: str, k: int = 0, exibicao: Exibicao = Exibicao()) -> Desenho:
    corte, mapa = instantes.corte, instantes.mapa(campo, k, exibicao)
    des = Desenho("cfd_campo")
    des.add(mapa, *corte.contorno())
    desenho_campos.com_escala(des, mapa, NOMES[campo], "m/s", instantes.extremos(exibicao) if campo == INSTANTE else None)
    des.notas += ["des.nota.cfd_campo_corte" if corte.plano else "des.nota.cfd_campo_esticado", NOTAS[campo], *exibicao.notas(mapa.faixa, True)]
    return des
