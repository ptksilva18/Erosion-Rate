"""INSISTIR num gesto de disco que o Windows recusa por um instante.

Lá, um arquivo aberto não troca de lugar, não muda de nome e não se apaga. Quem o tem aberto pode ser a janela, que lê o registro do caso
no instante em que a simulação o grava; um antivírus; o indexador do sistema; ou um solver que acabou de ser encerrado. Isso passa em
milissegundos, e uma simulação de horas não pode falhar por causa dele: o gesto se repete até dar certo ou até o prazo.

Nos outros sistemas esses gestos não dependem de quem tem o arquivo aberto. Uma recusa lá é de permissão, não passa, e o gesto se faz
uma vez só.
"""
from __future__ import annotations

import errno
import os
import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")
NO_WINDOWS = os.name == "nt"
ESPERA = 10.0 if NO_WINDOWS else 0.0             # o prazo de quem grava, renomeia ou apaga [s]
ESPERA_LEITURA = 1.0 if NO_WINDOWS else 0.0      # o de quem lê, na linha de execução da janela [s]
PAUSA = 0.02
PASSAM = (errno.EACCES, errno.EPERM, errno.ENOTEMPTY)      # aberto por outro; e a pasta com um arquivo que ainda está saindo


def insistir(gesto: Callable[[], T], espera: float) -> T:
    """O que `gesto` devolve. O OSError dele, quando a recusa não é das que passam ou quando o prazo `espera` [s] acabou."""
    fim = time.monotonic() + espera
    while True:
        try:
            return gesto()
        except OSError as erro:
            if erro.errno not in PASSAM or time.monotonic() >= fim:
                raise
        time.sleep(PAUSA)
