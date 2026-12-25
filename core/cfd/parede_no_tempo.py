"""A PAREDE EM CADA INSTANTE da conta em que ela recua: a de projeto e a do fim de cada etapa, para os desenhos, os gráficos e o relatório. Os campos de uma
etapa leem-se do disco quando se pedem.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from functools import cached_property

import numpy as np

from core.cfd import deformacao, faces_parede
from core.cfd.dominio import ResultadoCFD
from core.cfd.recuo import ParedeDeProjeto
from core.cfd.recuo_disco import CamposDaEtapa, RecuoGravado
from core.cfd.superficie import Superficie

NA_MEMORIA = 4                       # as etapas que ficam: numa malha fina cada uma tem dezenas de megabytes


class ParedeNoTempo:
    def __init__(self, projeto: ParedeDeProjeto, gravado: RecuoGravado, ler: Callable[[int], CamposDaEtapa]) -> None:
        """`gravado` com pelo menos uma etapa; `ler`: os campos da etapa, contada de 1."""
        self.projeto, self.gravado, self._ler = projeto, gravado, ler
        self.tempos: tuple[float, ...] = gravado.historia.tempo          # o do projeto, zero, e o do fim de cada etapa [anos]
        self._lidas: dict[int, CamposDaEtapa] = {}

    @property
    def ultimo(self) -> int:
        """O número do último instante."""
        return len(self.gravado.etapas)

    def campos(self, k: int) -> CamposDaEtapa:
        """Os da etapa `k`, contada de 1. ErroEntrada quando o arquivo dela saiu do lugar."""
        if k not in self._lidas:
            campos = self._ler(k)
            while len(self._lidas) >= NA_MEMORIA:
                del self._lidas[next(iter(self._lidas))]
            self._lidas[k] = campos
        return self._lidas[k]

    def andou(self, k: int) -> np.ndarray:
        """(pontos da parede, 3) [m]: quanto cada um saiu do lugar de projeto até o instante `k`; o zero é o do projeto."""
        return self.campos(k).na_parede if k else np.zeros((len(self.projeto.beira.parede), 3))

    def fundo(self, k: int) -> np.ndarray:
        """(faces,) [m]: a profundidade de cada uma no instante `k`."""
        return self.campos(k).fundo if k else np.zeros(len(self.projeto.parede))

    def superficie(self, k: int) -> Superficie:
        return self.projeto.gasta(self.andou(k)) if k else self.projeto.parede

    def conta(self, k: int) -> ResultadoCFD:
        """A da análise com a parede do instante `k`. Os pontos de dentro da malha continuam no projeto: ela é para se ver a parede, e não para uma conta."""
        res = self.projeto.res
        if not k:
            return res
        u = np.zeros((res.malha.n_pontos, 3))
        u[self.projeto.beira.parede] = self.andou(k)
        return replace(res, malha=deformacao.deslocar(res.malha, u))

    @cached_property
    def parede_de_fora(self) -> Superficie | None:
        """A face de fora da parede de projeto, a `espessura` dela para fora, com os pontos levados como o programa leva os da parede que recua. Uma peça
        cercada pelo escoamento não tem uma, e fica onde está. None sem a espessura."""
        p = self.projeto
        if p.caso.espessura is None:
            return None
        havia = np.where(p.cercadas, 0.0, p.espessura)
        return p.gasta(deformacao.recuar(p.parede, p.beira, havia))


def ao_longo(p: ParedeNoTempo, k: int) -> tuple[np.ndarray, np.ndarray]:
    """(o s de cada célula ao longo da linha de centro [m], a maior profundidade em volta do tubo ali, no instante `k` [m]), da entrada à saída, sem as pernas
    cegas, as peças de dentro e o corpo de um choke, onde ela é nan."""
    parede = p.projeto.parede
    em_volta = faces_parede.em_volta(parede.malha, parede.na_parede(p.fundo(k)))
    return faces_parede.s_das_celulas(parede.malha), np.concatenate([_maiores(v) for v in em_volta])


def _maiores(v: np.ndarray) -> np.ndarray:
    """O de cada linha; nan numa sem valor nenhum."""
    tem = ~np.isnan(v).all(axis=1)
    maiores = np.full(len(v), np.nan)
    maiores[tem] = np.nanmax(v[tem], axis=1)
    return maiores
