"""O QUE TODA CORRIDA COMPRIDA DO SOLVER TEM EM COMUM: os sinais por onde o programa o manda acabar, os prazos, e como se vê que a conta divergiu."""
from __future__ import annotations

from collections.abc import Callable
from functools import partial
from pathlib import Path

from core import disco
from core.cfd.monitores import CONVERGIU, PARAR, Historico
from execucao.erros import Divergiu

LEITURA = 0.5              # de quanto em quanto tempo se leem os monitores [s], e
FOLGA_LEITURA = 10.0       # pelo menos tantas vezes o que a leitura demora: uma corrida comprida não prende a tela
PACIENCIA = 60.0           # quanto se espera o solver acabar depois de mandado [s]
EXPLODIU = 1.0e3           # uma velocidade tantas vezes a da entrada é uma conta que divergiu


def tirar_os_sinais(pasta: Path) -> None:
    """Os dois arquivos por onde o programa manda o solver acabar: um que ficasse acabaria a corrida seguinte no começo."""
    for nome in (CONVERGIU, PARAR):
        disco.insistir(partial((pasta / nome).unlink, missing_ok=True), disco.ESPERA)


def mandar_acabar(pasta: Path, gravando: bool = False) -> None:
    """No fim do passo em que o solver está. `gravando`: se ele grava antes os campos desse passo. Manda-se outra vez a cada olhada, até ele acabar: enquanto
    se carrega, o que numa malha grande demora, o solver apaga o arquivo que já lá esteja."""
    (pasta / (PARAR if gravando else CONVERGIU)).touch()


def explodiu(h: Historico, u: float) -> bool:
    """A velocidade não tem mais sentido, ou já não é um número."""
    return len(h) > 0 and not float(h.velocidade[-1].max()) <= EXPLODIU * u


def explicar(pasta: Path, nome: str, erro: Callable[[], Divergiu]) -> None:
    """O `erro` quando o solver `nome` parou numa operação impossível: a conta divergiu entre duas olhadas."""
    log = (pasta / f"log.{nome}").read_text("utf-8", "replace")
    if any(marca in log for marca in ("sigFpe", "Floating point exception")):
        raise erro()
