"""OS GRÃOS NUM ESCOAMENTO QUE MUDA: o movimento e o choque são os de core/cfd/trajetoria.py, com os campos do instante em que cada grão está.

OS QUADROS. O escoamento está gravado em n instantes seguidos, a um tempo Δ um do outro: a janela, de duração (n − 1)·Δ. Entre dois quadros cada
campo varia em linha reta, também a energia da turbulência e a lei de parede. A aceleração do fluido de um quadro leva a parte que muda no tempo:
    Du/Dt = ∂u/∂t + u·∇u,   ∂u/∂t = (u_{k+1} − u_{k−1})/(2·Δ), e a diferença para o quadro vizinho nas pontas da janela

DE QUE INSTANTE CADA UM PARTE. A areia entra o tempo todo: os instantes de partida cobrem a janela por igual, pela sequência de Weyl (1916) de passo
√2 − 1, que não segue nenhuma das outras da partida (core/cfd/injecao_areia.py). O grão parte com a velocidade que o fluido tem ali nesse instante.
A janela é um pedaço de um escoamento que se repete em média: quem chega ao fim dela sem ter saído volta ao começo.

DE QUADRO EM QUADRO. Os grãos andam todos o mesmo intervalo entre dois quadros antes de passar ao seguinte: só dois ficam na memória de cada vez. O
passo de cada um acaba no fim do intervalo. O caminho de um grão continua a ser só dele, seja qual for o número de processos.
"""
from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np

from core.cfd.injecao_areia import Graos
from core.cfd.meio_do_grao import Meio
from core.cfd.trajetoria import CONTAR, LOTE, Caminhada, Fisica, _Lote

NO_FIM = 1.0e-12                     # em partes do intervalo: quem está a menos que isto do fim dele chegou lá


def partidas(numero: np.ndarray, intervalos: int) -> tuple[np.ndarray, np.ndarray]:
    """(o intervalo em que cada grão parte, que parte dele já passou), do número dele na sequência."""
    lugar = np.mod(numero * (math.sqrt(2.0) - 1.0), 1.0) * intervalos
    qual = np.minimum(lugar.astype(np.int64), intervalos - 1)
    return qual, np.clip(lugar - qual, 0.0, 1.0 - 1.0e-9)


class CaminhadaNoTempo(Caminhada):
    """`quadro`: dá o meio do grão do quadro k; `quadros`: quantos são, dois pelo menos; `duracao`: Δ [s]."""

    def __init__(self, quadro: Callable[[int], Meio], quadros: int, duracao: float, fisica: Fisica,
                 acompanhar: Callable[[np.ndarray, np.ndarray, np.ndarray], None] | None = None) -> None:
        super().__init__(quadro(0), fisica, acompanhar)
        self.quadro, self.intervalos, self.duracao = quadro, quadros - 1, duracao
        self.depois = quadro(1)
        self.voltaram = 0                                         # quantas vezes um grão chegou ao fim da janela sem ter saído

    def andar(self, graos: Graos, contar: Callable[[int, int], None]) -> None:
        qual, parte = partidas(graos.numero, self.intervalos)
        a_caminho: list[_Lote] = []
        partiram, acabaram, volta, ciclo = 0, 0, 0, 0
        while ciclo == 0 or a_caminho:
            for k in range(self.intervalos):
                novos = np.flatnonzero(qual == k) if ciclo == 0 else np.empty(0, dtype=np.int64)
                if not a_caminho and not len(novos):
                    if ciclo:
                        return
                    continue
                self.meio = self.depois if k and self._no_quadro == k else self.quadro(k)
                self.depois, self._no_quadro = self.quadro(k + 1), k + 1
                for lote in a_caminho:
                    lote.relogio[:] = 0.0
                    self._comecar(lote, np.arange(len(lote)))
                proximos = [*a_caminho, *(self._nascer(graos, novos[i:i + LOTE], parte[novos[i:i + LOTE]]) for i in range(0, len(novos), LOTE))]
                partiram += len(novos)
                a_caminho = []
                for lote in _em_lotes(proximos):
                    while len(lote):
                        acabou = self._avancar(lote)
                        acabaram += int(acabou.sum())
                        espera = ~acabou & (lote.relogio >= (1.0 - NO_FIM) * self.duracao)
                        if espera.any():
                            parado = lote.copia(espera)
                            a_caminho.append(parado)
                        if acabou.any() or espera.any():
                            lote.ficar(~acabou & ~espera)
                        volta += 1
                        if volta % CONTAR == 0:
                            contar(partiram, acabaram)
                a_caminho = _em_lotes(a_caminho)
            self.voltaram += sum(map(len, a_caminho))
            ciclo += 1

    _no_quadro = 0

    def _nascer(self, graos: Graos, quais: np.ndarray, parte: np.ndarray) -> _Lote:
        """Os que partem neste intervalo, com a velocidade do fluido na célula de onde partem, no instante de cada um."""
        celula = graos.celula[quais]
        antes, depois = (meio.velocidade[1][celula] for meio in (self.meio, self.depois))
        campos = {campo: getattr(graos, campo)[quais] for campo in Graos.__dataclass_fields__}
        campos["velocidade"] = antes + parte[:, None] * (depois - antes)
        return self._partir(Graos(**campos), slice(None), parte * self.duracao)


def _em_lotes(lotes: list[_Lote]) -> list[_Lote]:
    """Os mesmos grãos em lotes de até LOTE cada um."""
    lotes = [lote for lote in lotes if len(lote)]
    if not lotes:
        return []
    todos = lotes[0]
    todos.juntar(*lotes[1:])
    return [todos.copia(slice(i, i + LOTE)) for i in range(0, len(todos), LOTE)]
