"""O TRABALHO DE FUNDO do CFD: um de cada vez, numa linha de execução à parte, e a janela continua a responder.

É da janela principal, e não da janela da análise: fechar esta não para a geração. Quem começa um trabalho passa a função que o
faz (execucao/gerar_malha.gerar, execucao/prova.provar) com dois argumentos, `ao_passo(nome)` e `parar` (um Event). Os sinais
chegam na linha de execução da janela, e nunca depois de outro trabalho ter começado.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from threading import Event, Thread
from typing import Any

from PyQt6.QtCore import QObject, pyqtSignal

from core.dnv.avisos import ErroEntrada
from execucao.erros import ErroExecucao, Parado

MALHA, PROVA = "malha", "prova"
Funcao = Callable[[Callable[[str], None], Event], Any]


@dataclass(eq=False)
class Trabalho:
    tipo: str                         # MALHA ou PROVA
    ident: str = ""                   # a análise, numa malha
    nome: Any = ""                    # o nome dela, como texto guardado (gui/widgets/textos.py)
    projeto: Any = None               # o projeto aberto quando ele começou (core/projeto.Projeto)
    arquivo: Path | None = None       # e o arquivo dele
    passo: str = ""                   # o passo em que ele está (execucao/gerar_malha.PASSOS)


class ServicoCFD(QObject):
    andou = pyqtSignal(object)                # (o trabalho, com o passo novo)
    terminou = pyqtSignal(object, object)     # (o trabalho, o que a função devolveu)
    falhou = pyqtSignal(object, object)       # (o trabalho, o ErroEntrada)
    parou = pyqtSignal(object)
    _passo = pyqtSignal(object, str)          # os dois de dentro: da linha de execução do trabalho para a da janela
    _fim = pyqtSignal(object, object)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self.trabalho: Trabalho | None = None
        self._linha: Thread | None = None
        self._parar = Event()
        self._passo.connect(self._ao_passo)
        self._fim.connect(self._ao_fim)

    def comecar(self, trabalho: Trabalho, funcao: Funcao) -> None:
        if self.trabalho is not None:
            raise RuntimeError("já há um trabalho em andamento")
        self.trabalho, self._parar = trabalho, Event()
        self._linha = Thread(target=self._rodar, args=(trabalho, funcao, self._parar), name="cfd", daemon=True)
        self._linha.start()

    def _rodar(self, trabalho: Trabalho, funcao: Funcao, parar: Event) -> None:
        try:
            fim = funcao(lambda nome: self._passo.emit(trabalho, nome), parar)
        except (Parado, ErroEntrada) as erro:
            fim = erro
        except Exception as erro:  # noqa: BLE001 (um defeito do programa: sem isto o trabalho pareceria não acabar nunca)
            fim = ErroExecucao("erro.cfd.inesperado", motivo=f"{type(erro).__name__}: {erro}")
        self._fim.emit(trabalho, fim)

    def _ao_passo(self, trabalho: Trabalho, nome: str) -> None:
        trabalho.passo = nome
        self.andou.emit(trabalho)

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
        """Pede para parar; quando ele para, sai o sinal `parou`."""
        self._parar.set()

    def encerrar(self) -> None:
        """O programa vai fechar: pede para parar e espera o trabalho largar os arquivos."""
        self.parar()
        if self._linha is not None:
            self._linha.join()
