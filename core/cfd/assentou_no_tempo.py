"""QUANDO UMA CONTA NO TEMPO ACABA: quando a média da queda de pressão e a da tensão na parede-alvo já se sabem.

Um escoamento que muda no tempo não converge para um campo. O que assenta são as médias. De cada monitor tira-se o começo, que ainda se lembra do
permanente de onde a conta partiu, e mede-se o erro da média do resto (core/cfd/media_no_tempo.py). Os quadros do descarte (core/cfd/caso_tempo.py) saem
sempre, antes disso. A conta acaba no primeiro quadro gravado em que
    1. o começo dos dois já passou (o corte está na primeira metade);
    2. o erro de cada média é menor que o pedido, em partes dela;
    3. depois do começo já passou a janela inteira em que a areia vai andar.
A janela são os últimos quadros: neles o escoamento já não se lembra do começo.

Os monitores olham-se a intervalos iguais, um por quadro, cada valor com a média do quadro.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from core.cfd import media_no_tempo
from core.cfd.caso_tempo import CasoTempo
from core.cfd.media_no_tempo import Media
from core.cfd.monitores import P_ENTRADA, TENSAO, Historico

MINIMO = 8                 # quadros com que se tenta a conta


@dataclass(frozen=True)
class NoTempo:
    ate: float                        # o instante até onde se olhou [s]
    comeco: float                     # o de onde as médias contam, o maior dos dois monitores [s]
    medias: dict[str, Media]          # cada monitor → a média dele [m²/s²]
    assentou: bool

    def erro(self, nome: str) -> float:
        """O erro da média do monitor `nome` em partes dela."""
        m = self.medias[nome]
        return m.erro / abs(m.media) if m.media else (0.0 if m.erro == 0.0 else np.inf)


def por_quadro(h: Historico, valores: np.ndarray, quadro: float) -> np.ndarray:
    """A média de um monitor em cada quadro inteiro, desde o começo da conta."""
    # o primeiro valor é o do fim do primeiro passo: antes dele, o mesmo
    return media_no_tempo.uniforme(np.concatenate([[0.0], h.iteracao]), np.concatenate([valores[:1], valores]), quadro)


def avaliar(h: Historico, caso: CasoTempo, quadro: float, ate: float | None = None) -> NoTempo | None:
    """`quadro`: a duração de um [s]; `ate`: o instante até onde se olha, o do último quadro completo sem ele. None enquanto faltam quadros."""
    if len(h) < 2:
        return None
    n = int(h.iteracao[-1] / quadro * (1.0 + 1.0e-9)) if ate is None else round(ate / quadro)
    if n < MINIMO:
        return None
    passou = n - caso.descartados >= MINIMO
    fora = caso.descartados if passou else 0                     # até lá as médias são só para se ver como vão
    medias = {}
    for nome, valores in ((P_ENTRADA, h.p_entrada), (TENSAO, h.tensao)):
        medias[nome] = media_no_tempo.calcular(por_quadro(h, valores, quadro)[fora:n], caso.erro_pct / 100.0)
    fim, corte = n * quadro, fora + max(m.corte for m in medias.values())
    conta = NoTempo(fim, corte * quadro, medias, False)
    ok = (all(m.assentou for m in medias.values()) and all(conta.erro(nome) <= caso.erro_pct / 100.0 for nome in medias)
          and passou and n - corte >= caso.intervalos)
    return NoTempo(fim, corte * quadro, medias, ok)


def quando(h: Historico, caso: CasoTempo, quadro: float, olhado: int, minimo: int = 0) -> tuple[NoTempo | None, int | None]:
    """(a última conta que se fez, o número do primeiro quadro depois do `olhado`, e não antes de `minimo`, em que ela assentou ou None)."""
    conta = None
    for n in range(max(olhado + 1, MINIMO), int(h.iteracao[-1] / quadro * (1.0 + 1.0e-9)) + 1 if len(h) else 0):
        conta = avaliar(h, caso, quadro, n * quadro)
        if conta is not None and conta.assentou and n >= minimo:
            return conta, n
    return conta, None
