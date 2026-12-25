"""O TRABALHO DE FUNDO do CFD: um de cada vez, numa linha de execução à parte, e a janela continua a responder.

É da janela principal, e não da janela da análise: fechar esta não para o trabalho. Quem começa um passa a função que o faz
(execucao/gerar_malha.gerar, simular.simular, simular_tempo.simular, medir_processos.medir, simular_areia.erodir, estudar_malha.estudar,
recuar.recuar, prova.provar) com dois argumentos, `avisar` e `parar` (um Event). O que ela avisa é o nome de um passo ou outra coisa que só interessa a quem a
chamou (um simular.Andamento), que sai no sinal `avisou`.
Os sinais chegam na linha de execução da janela, e nunca depois de outro trabalho ter começado.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from threading import Event, Thread
from typing import Any

from PyQt6.QtCore import QEventLoop, QObject, pyqtSignal

from core.dnv.avisos import ErroEntrada
from execucao.erros import ErroExecucao, Parado

MALHA, ESCOAMENTO, TEMPO, MEDIDA, AREIA, ESTUDO, RECUO, PROVA = "malha", "escoamento", "tempo", "medida", "areia", "estudo", "recuo", "prova"
Funcao = Callable[[Callable[[Any], None], Event], Any]


@dataclass(eq=False)
class Trabalho:
    tipo: str                         # um dos de cima
    ident: str = ""                   # a análise, menos na PROVA
    nome: Any = ""                    # o nome dela, como texto guardado (gui/widgets/textos.py)
    projeto: Any = None               # o projeto aberto quando ele começou (core/projeto.Projeto)
    arquivo: Path | None = None       # e o arquivo dele
    pasta: Path | None = None         # a do caso, menos numa MALHA e na PROVA
    passo: str = ""                   # o passo em que ele está (gerar_malha.PASSOS, simular.PASSOS, …)
    parando: bool = False             # já se pediu para ele parar


class ServicoCFD(QObject):
    andou = pyqtSignal(object)                # (o trabalho, com o passo novo ou já a parar)
    avisou = pyqtSignal(object, object)       # (o trabalho, o que não é um passo)
    terminou = pyqtSignal(object, object)     # (o trabalho, o que a função devolveu)
    falhou = pyqtSignal(object, object)       # (o trabalho, o ErroEntrada)
    parou = pyqtSignal(object)
    _aviso = pyqtSignal(object, object)       # os dois de dentro: da linha de execução do trabalho para a da janela
    _fim = pyqtSignal(object, object)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self.trabalho: Trabalho | None = None
        self._linha: Thread | None = None
        self._parar = Event()
        self._aviso.connect(self._ao_aviso)
        self._fim.connect(self._ao_fim)

    def comecar(self, trabalho: Trabalho, funcao: Funcao) -> None:
        if self.trabalho is not None:
            raise RuntimeError("já há um trabalho em andamento")
        self.trabalho, self._parar = trabalho, Event()
        self._linha = Thread(target=self._rodar, args=(trabalho, funcao, self._parar), name="cfd", daemon=True)
        self._linha.start()

    def _rodar(self, trabalho: Trabalho, funcao: Funcao, parar: Event) -> None:
        try:
            fim = funcao(lambda aviso: self._aviso.emit(trabalho, aviso), parar)
        except (Parado, ErroEntrada) as erro:
            fim = erro
        except Exception as erro:  # noqa: BLE001 (um defeito do programa: sem isto o trabalho pareceria não acabar nunca)
            fim = ErroExecucao("erro.cfd.inesperado", motivo=f"{type(erro).__name__}: {erro}")
        self._fim.emit(trabalho, fim)

    def _ao_aviso(self, trabalho: Trabalho, aviso: Any) -> None:
        if isinstance(aviso, str):
            trabalho.passo = aviso
            self.andou.emit(trabalho)
        else:
            self.avisou.emit(trabalho, aviso)

    def _ao_fim(self, trabalho: Trabalho, fim: Any) -> None:
        self._linha.join()
        self.trabalho = None
        if isinstance(fim, Parado):
            self.parou.emit(trabalho)
        elif isinstance(fim, ErroEntrada):
            self.falhou.emit(trabalho, fim)
        else:
            self.terminou.emit(trabalho, fim)

    def parar(self) -> None:
        """Pede para parar. Quando ele para, sai o sinal `parou`, ou `terminou`: um escoamento parado grava a iteração ou o instante em
        que está, e a areia guarda as rodadas inteiras; são todos um resultado."""
        self._parar.set()
        if self.trabalho is not None and not self.trabalho.parando:
            self.trabalho.parando = True
            self.andou.emit(self.trabalho)

    def esperar(self) -> None:
        """Volta quando o trabalho acaba, com a janela viva enquanto isso (um laço de eventos do Qt, sem travar a tela)."""
        if self.trabalho is None:
            return
        laco = QEventLoop()
        for sinal in (self.terminou, self.falhou, self.parou):
            sinal.connect(laco.quit)
        laco.exec()
