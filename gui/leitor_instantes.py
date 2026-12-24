"""A LEITURA DOS INSTANTES do escoamento no tempo para a aba Model (core/cfd/instantes_corte.py), numa linha de execução à parte: são centenas de
arquivos, e a janela continua a responder. Fica na memória a última que se pediu.

Não é um trabalho do CFD (gui/servico_cfd.py): só lê, e corre ao lado de um deles.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, replace
from pathlib import Path
from threading import Event, Thread
from typing import Any

from PyQt6.QtCore import QObject, pyqtSignal

from core.cfd import instantes_corte
from core.cfd.dominio import ResultadoCFD
from core.cfd.instantes_corte import Instantes
from core.dnv.avisos import ErroEntrada
from execucao.erros import ErroExecucao

INTERVALO = 0.2                       # de quanto em quanto tempo diz quantos já leu [s]


@dataclass(frozen=True)
class Leitura:
    total: int
    lidos: int = 0
    instantes: Instantes | None = None            # quando todos estão lidos
    erro: ErroEntrada | None = None


class LeitorDeInstantes(QObject):
    mudou = pyqtSignal()                          # leu mais alguns, acabou ou falhou
    _andou = pyqtSignal(object, object)           # de dentro: da linha de execução da leitura para a da janela

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._chave: Any = None
        self._leitura: Leitura | None = None
        self._linha: Thread | None = None
        self._parar = Event()
        self._andou.connect(self._ao_andar)

    def pedir(self, chave: Any, res: ResultadoCFD, pastas: list[Path], tempos: list[float]) -> Leitura:
        """Em que pé está a leitura de `chave`, que começa se não é a última que se pediu."""
        if chave != self._chave:
            self.esquecer()
            self._chave, self._leitura, self._parar = chave, Leitura(len(pastas)), Event()
            self._linha = Thread(target=self._ler, args=(chave, self._parar, res, pastas, tempos), name="instantes", daemon=True)
            self._linha.start()
        return self._leitura

    def esquecer(self) -> None:
        """Larga o que leu; uma leitura no meio acaba no arquivo em que está."""
        self._parar.set()
        if self._linha is not None:
            self._linha.join()
        self._chave = self._leitura = self._linha = None

    def _ler(self, chave: Any, parar: Event, res: ResultadoCFD, pastas: list[Path], tempos: list[float]) -> None:
        leitura, dito = Leitura(len(pastas)), time.monotonic()
        try:
            for instantes in instantes_corte.ler(res, pastas, tempos):
                if parar.is_set():
                    return
                leitura = replace(leitura, lidos=leitura.lidos + 1, instantes=instantes)
                if instantes is not None or time.monotonic() - dito >= INTERVALO:
                    self._andou.emit(chave, leitura)
                    dito = time.monotonic()
        except (OSError, ValueError, IndexError) as erro:       # ErroFormato é um ValueError
            self._andou.emit(chave, replace(leitura, erro=ErroExecucao(
                "erro.cfd.arquivo_do_solver", arquivo=str(pastas[leitura.lidos]), motivo=str(erro))))

    def _ao_andar(self, chave: Any, leitura: Leitura) -> None:
        if chave == self._chave:                                # um aviso de uma leitura que se largou ainda pode chegar
            self._leitura = leitura
            self.mudou.emit()
