"""O TEMPO DE CADA ITERAÇÃO do solver enquanto ele corre, medido pelo que os monitores já gravaram."""
from __future__ import annotations

import time

from core.cfd.monitores import Historico

MEDIA_DO_TEMPO = 10.0      # o tempo de cada iteração é a média dos últimos tantos segundos


class Relogio:
    def __init__(self) -> None:
        self._marcas: list[tuple[float, int]] = []
        self.segundos: float | None = None         # os de cada iteração; None enquanto não se sabe

    def marcar(self, h: Historico) -> None:
        if not len(h):
            return
        agora, iteracao = time.monotonic(), int(h.iteracao[-1])
        if self._marcas and self._marcas[-1][1] == iteracao:
            return
        self._marcas.append((agora, iteracao))
        while len(self._marcas) > 2 and agora - self._marcas[1][0] > MEDIA_DO_TEMPO:
            del self._marcas[0]
        (antes, de), (depois, ate) = self._marcas[0], self._marcas[-1]
        if ate > de:
            self.segundos = (depois - antes) / (ate - de)
