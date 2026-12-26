"""LEVAR OS GRÃOS pelo escoamento em vários processos do Python: a conta de cada um é a de core/cfd/trajetoria.py.

O QUE CADA PROCESSO FAZ. O programa o abre com
    python -m execucao.levar_graos <pasta> <parte> <partes> [caminhos]
(no programa empacotado, que não traz um python à parte, com o executável GRAOS_EMPACOTADO, da mesma pasta: instalador/entrada_graos.py)
e ele lê da pasta o meio, ou os meios dos instantes seguidos de um escoamento que muda no tempo (core/cfd/meio_disco.py: todos usam a mesma cópia na
memória), a física e os grãos, leva a parte dele e escreve o que saiu num arquivo só dele. As partes são trechos seguidos da sequência de onde os
grãos saem: cada trecho cobre a entrada por igual, e elas demoram parecido. Enquanto anda, cada um diz quantos já partiram e quantos já acabaram.

O RESULTADO NÃO DEPENDE DE QUANTOS SÃO: o caminho de um grão é só dele, e os sorteios dele também (core/cfd/sorteio.py).

UM GRÃO QUE NÃO SAI, preso num canto sem escoamento, segue-se até a idade máxima (core/cfd/lancamento.TRAVESSIAS).
"""
from __future__ import annotations

import json
import os
import shutil
import sys
from collections.abc import Callable, Iterable
from contextlib import ExitStack
from dataclasses import asdict
from pathlib import Path
from threading import Event

import numpy as np

from core.cfd import impactos, meio_disco, trajetorias
from core.cfd.impactos import Levados
from core.cfd.injecao_areia import Graos
from core.cfd.meio_do_grao import Meio
from core.cfd.trajetoria import Caminhada, Fisica
from core.cfd.trajetoria_no_tempo import CaminhadaNoTempo
from core.cfd.trajetorias import Caderno
from execucao.arvore import Arvore
from execucao.erros import ErroExecucao, Parado
from execucao.processo import final

RAIZ = Path(__file__).resolve().parents[1]
GRAOS_EMPACOTADO = "ErosionRateSand.exe"
CAMINHOS = "caminhos"
LOG = "log.graos"
FISICA, GRAOS = "fisica.json", "graos.npz"
LEITURA = 0.5                  # de quanto em quanto tempo se olha por onde eles vão [s]
# cada processo faz a conta em uma linha de execução só: as da biblioteca de matrizes do numpy não servem a ela, e só ocupariam memória
UMA_LINHA = {nome: "1" for nome in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS")}


# ---- do lado do programa -------------------------------------------------------------------------------------------------------------------------
def preparar(pasta: Path, meios: Iterable[Meio], fisica: Fisica, duracao: float | None = None) -> None:
    """O que todos os processos leem, para qualquer número de rodadas. `meios`: o do escoamento parado, ou os dos instantes seguidos de um que muda, a
    `duracao` um do outro [s]."""
    pasta.mkdir()
    for k, meio in enumerate(meios):
        meio_disco.gravar(pasta, meio, k)
    (pasta / FISICA).write_text(json.dumps({"fisica": asdict(fisica), "duracao": duracao}), "ascii")


def levar(pasta: Path, graos: Graos, processos: int, contar: Callable[[int, int], None], parar: Event) -> tuple[Levados, int]:
    """(os choques e as chegadas ao alvo, quantos grãos não saíram). `contar`: chamada com quantos já partiram e quantos já acabaram. Parado quando `parar` é ligado;
    ErroExecucao com o motivo quando um processo falha, com o que ele escreveu em LOG ao lado da pasta."""
    _correr(pasta, graos, processos, contar, parar)
    partes, ficaram = [], 0
    for j in range(processos):
        partes.append(impactos.ler(pasta / _dos_levados(j)))
        ficaram += int(np.load(pasta / _dos_que_ficaram(j)))
    return impactos.juntar(partes), ficaram


def acompanhar(pasta: Path, graos: Graos, d: float, parar: Event) -> trajetorias.Trajetorias:
    """Os caminhos deles. `d`: o diâmetro do tubo [m]. O resto é como em `levar`."""
    _correr(pasta, graos, 1, lambda _partiram, _acabaram: None, parar, CAMINHOS)
    with np.load(pasta / f"{CAMINHOS}.npz") as lido:
        return trajetorias.montar(graos, lido["numero"], lido["lugar"], lido["modulo"], d)


def _correr(pasta: Path, graos: Graos, processos: int, contar: Callable[[int, int], None], parar: Event, *mais: str) -> None:
    np.savez(pasta / GRAOS, **{campo: getattr(graos, campo) for campo in Graos.__dataclass_fields__})
    logs = [pasta / f"{LOG}{j}" for j in range(processos)]
    with ExitStack() as pilha:
        faltam = {}
        for j, log in enumerate(logs):
            saida = pilha.enter_context(log.open("wb"))
            comando = [*_quem_leva(), str(pasta), str(j), str(processos), *mais]
            try:
                faltam[j] = pilha.enter_context(Arvore(comando, RAIZ, {**os.environ, **UMA_LINHA}, saida))
            except OSError as erro:
                raise ErroExecucao("erro.cfd.graos_nao_abre", motivo=str(erro)) from erro
        while faltam:
            if parar.is_set():
                raise Parado                                    # encerrados na saída do «with»
            espera = LEITURA
            for j, processo in list(faltam.items()):
                codigo, espera = processo.esperar(espera), 0.0   # por um deles se espera; os outros só se olham
                if codigo is not None:
                    del faltam[j]
                    if codigo != 0:
                        guardado = pasta.parent / LOG
                        shutil.copyfile(logs[j], guardado)
                        raise ErroExecucao("erro.cfd.graos", codigo=hex(codigo) if codigo > 255 else str(codigo), log=str(guardado),
                                           final=final(guardado))
            andamento = [_ultimo(log) for log in logs]
            contar(sum(a for a, _b in andamento), sum(b for _a, b in andamento))


def _quem_leva() -> list[str]:
    """O começo da linha de comando de cada processo. Empacotado, `sys.executable` é o próprio programa, e não um python."""
    if getattr(sys, "frozen", False):
        return [str(Path(sys.executable).with_name(GRAOS_EMPACOTADO))]
    return [sys.executable, "-m", "execucao.levar_graos"]


def _ultimo(log: Path) -> tuple[int, int]:
    """O que o processo disse por último numa linha inteira."""
    linhas = log.read_bytes().split(b"\n")[:-1]
    try:
        partiram, acabaram = map(int, linhas[-1].split())
    except (IndexError, ValueError):                             # ainda nada, ou o texto de um erro, que o código de saída vai dizer
        return 0, 0
    return partiram, acabaram


def _dos_levados(parte: int) -> str:
    return f"levados{parte}.npz"


def _dos_que_ficaram(parte: int) -> str:
    return f"ficaram{parte}.npy"


# ---- do lado de cada processo --------------------------------------------------------------------------------------------------------------------
def trabalhar(pasta: Path, parte: int, partes: int, caminhos: bool) -> None:
    guardado = json.loads((pasta / FISICA).read_text("ascii"))
    lida, quadros = guardado["fisica"], meio_disco.Quadros(pasta)
    fisica = Fisica(**{**lida, "peso": tuple(lida["peso"]), "constantes": tuple(lida["constantes"]), "chegada": tuple(lida["chegada"])})
    with np.load(pasta / GRAOS, allow_pickle=False) as lido:
        graos = Graos(*(lido[campo] for campo in Graos.__dataclass_fields__))
    graos = graos.parte(slice(len(graos) * parte // partes, len(graos) * (parte + 1) // partes))
    caderno = Caderno()
    olhar = caderno.anotar if caminhos else None
    conta = Caminhada(quadros(0), fisica, olhar) if len(quadros) == 1 else CaminhadaNoTempo(quadros, len(quadros), guardado["duracao"], fisica, olhar)
    conta.andar(graos, lambda partiram, acabaram: print(partiram, acabaram, flush=True))
    if caminhos:
        np.savez(pasta / f"{CAMINHOS}.npz", **dict(zip(("numero", "lugar", "modulo"), caderno.lido())))
        return
    impactos.gravar(pasta / _dos_levados(parte), Levados(conta.resultado(), conta.chegadas()))
    np.save(pasta / _dos_que_ficaram(parte), conta.ficaram)
    print(len(graos), len(graos), flush=True)


def main() -> None:
    trabalhar(Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), CAMINHOS in sys.argv[4:])


if __name__ == "__main__":
    main()
