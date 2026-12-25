"""A DIVISÃO ENTRE OS PROCESSOS de uma malha com um choke (core/cfd/decomposicao.py). O corpo parte-se no sentido do escoamento: a boca da entrada em fatias ao
longo dela; a galeria, com as janelas, em gomos em volta do eixo, dos dois lados da entrada ao mesmo tempo, como o fluido a corre; e o furo, em fatias."""
from __future__ import annotations

import numpy as np

from core.cfd import decomposicao
from core.cfd.choke.malha_choke import MalhaComChoke
from core.cfd.ordem_celulas import Lugares

FATIAS = 64                          # de cada um dos três


@decomposicao.pedacos.register
def pedacos(malha: MalhaComChoke, lugares: Lugares) -> np.ndarray:
    n, m = malha.n_dos_tubos, malha.medidas
    antes = decomposicao.antes_de_cada_tubo(malha)
    ordem = antes[lugares.tubo[:n]] + lugares.estacao[:n]
    ordem = np.where(ordem < malha.k_entrada, ordem, ordem + 3 * FATIAS)           # entre os dois tubos cabe o corpo
    x = malha.no_choke(malha.poliedros.centros[n:])
    r = np.hypot(x[:, 0], x[:, 1])
    na_boca, no_furo = r > m.raio_corpo, r < m.raio_furo
    comeco = m.raio_corpo + m.comprimento_boca
    parte = np.where(na_boca, (comeco - r) / m.comprimento_boca, np.where(no_furo, (m.obturador - x[:, 2]) / (m.obturador - m.fim_do_furo),
                                                                       np.abs(np.arctan2(x[:, 1], -x[:, 0])) / np.pi))
    fatia = np.clip((parte * FATIAS).astype(np.int64), 0, FATIAS - 1) + np.where(na_boca, 0, np.where(no_furo, 2, 1)) * FATIAS
    return np.concatenate([ordem, malha.k_entrada + fatia])
