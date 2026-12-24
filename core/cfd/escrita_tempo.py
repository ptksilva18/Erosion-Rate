"""OS ARQUIVOS DA CONTA NO TEMPO na pasta dela (core/cfd/tempo_disco.py), sem rodar nada: a malha do caso, os campos de partida e os dicionários.

A PARTIDA são os campos da última iteração do permanente, tenha ele convergido ou não: a conta esquece-se deles (core/cfd/assentou_no_tempo.py), e partir
de perto poupa tempo. Os arquivos dela copiam-se como o solver os gravou, com as condições de contorno, que são as mesmas nas duas contas: a entrada
reciclada copia o escoamento do outro plano no mesmo instante.
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path

from core.cfd import contorno, decomposicao, dicionario, numerica, numerica_no_tempo
from core.cfd.caso_disco import ARQUIVOS_DA_MALHA
from core.cfd.caso_escoamento import LAMINAR
from core.cfd.dominio import ResultadoCFD
from core.cfd.ordem_celulas import Lugares

PRIMEIRO_PASSO = 1.0e-3         # do quadro: o solver acerta-o pelo Courant logo a seguir
FOLGA = 20                      # quadros a mais que ficam no disco: os que o solver grava enquanto o programa vê que a conta já podia acabar


def duracao_do_quadro(res: ResultadoCFD) -> float:
    """[s]"""
    return res.entradas.tempo.quadro * res.fluido.d / res.fluido.u


def espaco(res: ResultadoCFD) -> float:
    """Quantos bytes a conta chega a ter no disco: os quadros da janela e os da folga entre os processos, com tudo o que o solver grava de cada um (a
    velocidade, a pressão, a turbulência e as vazões, as do instante e as de antes), e os da janela já juntos."""
    celulas, da_janela = res.malha.n_celulas, res.entradas.tempo.intervalos + 1
    turbulento = res.fluido.modelo != LAMINAR
    faces = 3                                                    # as de uma malha de hexaedros, por célula
    do_solver = 2 * 3 + 1 + (5 if turbulento else 0) + 2 * faces
    dos_graos = 3 + 1 + (3 if turbulento else 0)
    return 8.0 * celulas * (do_solver * (da_janela + FOLGA) + dos_graos * da_janela)


def preparar(pasta: Path, caso: Path, iteracao: int) -> None:
    """A malha do caso e os campos de partida em `pasta`, que ainda não existe."""
    pasta.mkdir()
    for arquivo in ARQUIVOS_DA_MALHA:
        (pasta / arquivo).parent.mkdir(parents=True, exist_ok=True)
        try:
            os.link(caso / arquivo, pasta / arquivo)
        except OSError:                                          # um disco sem ligações entre arquivos
            shutil.copyfile(caso / arquivo, pasta / arquivo)
    (pasta / "0").mkdir()
    for nome in contorno.CLASSES:
        if (caso / str(iteracao) / nome).is_file():
            shutil.copyfile(caso / str(iteracao) / nome, pasta / "0" / nome)


def escrever(pasta: Path, res: ResultadoCFD, lugares: Lugares, processos: int, ate: int) -> None:
    """Os dicionários de uma corrida que parte do último quadro gravado e vai até o de número `ate`."""
    modelo, caso, quadro = res.fluido.modelo, res.entradas.tempo, duracao_do_quadro(res)
    dicionario.escrever(pasta / "constant/transportProperties", {"transportModel": "Newtonian", "nu": res.fluido.nu})
    dicionario.escrever(pasta / "constant/turbulenceProperties", numerica.turbulencia(modelo))
    dicionario.escrever(pasta / "system/controlDict", numerica_no_tempo.controle(modelo, caso.courant, PRIMEIRO_PASSO * quadro, ate * quadro, quadro,
                                                                                caso.intervalos + 1 + FOLGA))
    dicionario.escrever(pasta / "system/fvSchemes", numerica_no_tempo.esquemas(modelo))
    dicionario.escrever(pasta / "system/fvSolution", numerica_no_tempo.solucao(modelo, caso.voltas))
    if processos > 1:
        decomposicao.escrever(pasta, res.malha, lugares, processos)
