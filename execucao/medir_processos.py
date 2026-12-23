"""COM QUANTOS PROCESSOS o solver anda mais depressa nesta máquina, para a malha de uma análise.

Não há uma conta que o diga: numa malha grande os processos disputam a memória do computador, e numa pequena eles passam o tempo a
trocar dados. A resposta é medida: numa cópia da malha, o solver faz as primeiras iterações com todos os núcleos físicos, com três
quartos, com a metade e com um quarto deles, DURACAO segundos de cada vez. Entre os que empatam (FOLGA), vale o menor número: a
velocidade é a mesma, e sobram núcleos para o resto do computador.
"""
from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from threading import Event

from core.cfd import escrita_escoamento, numerica, ordem_celulas
from core.cfd.dominio import ResultadoCFD
from core.cfd.monitores import Leitura
from execucao import pastas
from execucao.ambiente import Instalacao
from execucao.erros import ErroExecucao, Parado
from execucao.processo import JUNTOS, aberto, exigir_sucesso, rodar

DURACAO = 6.0              # o tempo de cada medida [s], e
ITERACOES = 5              # pelo menos tantas iterações dentro dela
LEITURA = 0.05
FOLGA = 0.05               # duas medidas a menos disto uma da outra são a mesma velocidade


@dataclass(frozen=True)
class Medida:
    processos: int
    segundos: float        # os de cada iteração


def candidatos(nucleos: int, maximo: int) -> list[int]:
    """Do maior ao menor; `maximo`: o que a malha deixa (core/cfd/decomposicao.py)."""
    topo = min(nucleos, maximo)
    return sorted({max(1, -(-topo * quartos // 4)) for quartos in (4, 3, 2, 1)}, reverse=True)


def melhor(medidas: list[Medida]) -> int:
    menor = min(m.segundos for m in medidas)
    return min(m.processos for m in medidas if m.segundos <= menor * (1.0 + FOLGA))


def medir(conta: ResultadoCFD, instalacao: Instalacao, caso: Path, quais: list[int], avisar: Callable[[int], None],
          parar: Event) -> list[Medida]:
    """Uma Medida de cada número de `quais`. `caso`: a pasta com a malha desta conta. `avisar` recebe cada número antes de medi-lo.
    ErroEntrada com o motivo da falha; Parado quando `parar` é ligado."""
    copia = pastas.abrir_copia(caso)
    try:
        lugares = ordem_celulas.lugares(conta.malha)
        medidas = []
        for n in quais:
            if parar.is_set():
                raise Parado
            avisar(n)
            pastas.apagar_escoamento(copia)
            escrita_escoamento.escrever(copia, conta, lugares, n, 0, None)
            medidas.append(Medida(n, _uma(instalacao, copia, n, parar)))
        return medidas
    except OSError as erro:
        raise ErroExecucao("erro.cfd.disco", pasta=str(copia), motivo=str(erro)) from erro
    finally:
        pastas.apagar_copia(caso)


def _uma(instalacao: Instalacao, copia: Path, n: int, parar: Event) -> float:
    if n > 1:
        rodar(instalacao, copia, numerica.DECOMPOE, "-time", "0", "-force", *JUNTOS, parar=parar)
    rodar(instalacao, copia, numerica.PARTIDA, *JUNTOS, parar=parar, n=n)
    leitura, marcas = Leitura(copia), []                   # (quando se leu, a última iteração feita)
    with aberto(instalacao, copia, numerica.RESOLVE, *JUNTOS, n=n) as solver:
        while True:
            codigo, h = solver.esperar(LEITURA), leitura.ler()
            if parar.is_set():
                raise Parado                               # encerrado na saída do «with»
            if len(h) and (not marcas or marcas[-1][1] != h.iteracao[-1]):
                marcas.append((time.monotonic(), int(h.iteracao[-1])))
            if codigo is not None or (len(marcas) > 1 and marcas[-1][1] - marcas[0][1] >= ITERACOES
                                      and marcas[-1][0] - marcas[0][0] >= DURACAO):
                break
    if codigo:
        exigir_sucesso(copia, numerica.RESOLVE, codigo)
    if len(marcas) < 2:                                    # todas as iterações entre duas leituras
        raise ErroExecucao("erro.cfd.medida_curta", n=n)
    return (marcas[-1][0] - marcas[0][0]) / (marcas[-1][1] - marcas[0][1])
