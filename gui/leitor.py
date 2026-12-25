"""UMA CONTA QUE LÊ MUITOS ARQUIVOS DO CFD, numa linha de execução à parte: a janela continua a responder. É a dos instantes do escoamento no tempo
(core/cfd/instantes_corte.py) e a das equações do usuário (core/cfd/desenho_equacao.py). Fica na memória a última que se pediu.

Não é um trabalho do CFD (gui/servico_cfd.py): só lê, e corre ao lado de um deles.
"""
from __future__ import annotations

import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass, replace
from pathlib import Path
from threading import Event, Thread
from typing import Any

from PyQt6.QtCore import QObject, pyqtSignal

from core.dnv.avisos import ErroEntrada
from execucao.erros import ErroExecucao

INTERVALO = 0.2                       # de quanto em quanto tempo diz quantos passos já deu [s]


@dataclass(frozen=True)
class Leitura:
    total: int
    lidos: int = 0
    resultado: Any = None                         # o do último passo, quando todos estão dados
    erro: ErroEntrada | None = None


@dataclass(frozen=True)
class Pedido:
    """`passos`: um por arquivo ou por conta, None em todos menos no último, que é o resultado. Abre-se na linha de execução dele."""

    total: int
    passos: Callable[[], Iterable[Any]]
    arquivo: Callable[[int], Path]                # o de cada passo, para o erro dizer qual não se leu


def dito(erro: Exception, arquivo: Path) -> ErroEntrada:
    """O de uma conta destas, como a tela o diz. `arquivo`: o que ela lia."""
    if isinstance(erro, ErroEntrada):
        return erro
    if isinstance(erro, MemoryError):
        return ErroExecucao("erro.cfd.memoria_da_conta")
    if isinstance(erro, (OSError, ValueError, IndexError)):     # ErroFormato é um ValueError
        return ErroExecucao("erro.cfd.arquivo_do_solver", arquivo=str(arquivo), motivo=str(erro))
    return ErroExecucao("erro.cfd.inesperado", motivo=f"{type(erro).__name__}: {erro}")


class Leitor(QObject):
    mudou = pyqtSignal()                          # deu mais alguns passos, acabou ou falhou
    _andou = pyqtSignal(object, object)           # de dentro: da linha de execução da conta para a da janela

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._chave: Any = None
        self._leitura: Leitura | None = None
        self._parar = Event()                     # o da conta de agora, que também a distingue das que se largaram
        self._linhas: list[Thread] = []           # a de agora e as que ainda acabam o passo em que estavam
        self._fim: tuple[Event, Leitura] | None = None      # como acabou a última que acabou, dito pela linha de execução dela
        self._andou.connect(self._ao_andar)

    def pedir(self, chave: Any, pedido: Callable[[], Pedido]) -> Leitura:
        """Em que pé está a conta de `chave`, que começa se não é a última que se pediu."""
        if self._leitura is None or chave != self._chave:
            novo = pedido()
            self._parar.set()
            self._chave, self._leitura, self._parar = chave, Leitura(novo.total), Event()
            linha = Thread(target=self._ler, args=(self._parar, novo), name="leitura do CFD", daemon=True)
            self._linhas = [*(antiga for antiga in self._linhas if antiga.is_alive()), linha]
            linha.start()
        return self._leitura

    def esperar(self) -> Leitura:
        """Como acabou a última que se pediu: a janela pára até lá."""
        self._linhas[-1].join()
        _de, self._leitura = self._fim
        return self._leitura

    def esquecer(self) -> None:
        """Larga o que leu; uma conta no meio acaba o passo em que está, e só então os arquivos dela ficam livres."""
        self._parar.set()
        for linha in self._linhas:
            linha.join()
        self._chave, self._leitura, self._linhas, self._fim = None, None, [], None

    def _ler(self, parar: Event, pedido: Pedido) -> None:
        def acabou(leitura: Leitura) -> None:
            self._fim = parar, leitura
            self._andou.emit(parar, leitura)

        leitura, aviso = Leitura(pedido.total), time.monotonic()
        try:
            for resultado in pedido.passos():
                if parar.is_set():
                    return
                leitura = replace(leitura, lidos=leitura.lidos + 1, resultado=resultado)
                if resultado is not None:
                    acabou(leitura)
                elif time.monotonic() - aviso >= INTERVALO:
                    self._andou.emit(parar, leitura)
                    aviso = time.monotonic()
        except Exception as erro:                               # nenhum defeito deixa a tela à espera para sempre
            acabou(replace(leitura, erro=dito(erro, pedido.arquivo(leitura.lidos))))

    def _ao_andar(self, de: Event, leitura: Leitura) -> None:
        # um aviso de uma conta que se largou ainda pode chegar, ou um do meio da que a janela já esperou
        if de is self._parar and self._leitura is not None and (self._fim is None or self._fim[0] is not de or self._fim[1] is leitura):
            self._leitura = leitura
            self.mudou.emit()
