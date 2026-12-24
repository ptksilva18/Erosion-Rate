"""OS ARQUIVOS DA CONTA NO TEMPO na pasta dela (core/cfd/tempo_disco.py), sem rodar nada: a malha do caso, os campos de partida e os dicionários.

A PARTIDA são os campos da última iteração do permanente, tenha ele convergido ou não: a conta esquece-se deles (core/cfd/assentou_no_tempo.py), e partir
de perto poupa tempo. Os arquivos dela copiam-se como o solver os gravou, com as condições de contorno, que são as mesmas nas duas contas: a entrada
reciclada copia o escoamento do outro plano no mesmo instante. Num fluido que se comprime a pressão da saída é outra (core/cfd/numerica_compressivel_no_tempo.py),
e com ela vai a do instante de antes, que a fórmula dela lê: na partida, é a do permanente. A de dois instantes antes o solver tira das duas ao dar o
primeiro passo, aqui e em cada continuação. Ela não se grava: v2606 lê duas vezes um campo de dois instantes antes que ache no disco, e no fim não o tem.
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path

import numpy as np

from core.cfd import campos, contorno, decomposicao, dicionario, numerica, numerica_compressivel, numerica_compressivel_no_tempo, numerica_no_tempo
from core.cfd import partida_compressivel
from core.cfd.caso_disco import ARQUIVOS_DA_MALHA, CONVERGIU, EscoamentoGravado
from core.cfd.caso_escoamento import LAMINAR
from core.cfd.contorno import PRESSAO
from core.cfd.dominio import ResultadoCFD
from core.cfd.malha_bloco import SAIDA
from core.cfd.ordem_celulas import Lugares

PRIMEIRO_PASSO = 1.0e-3         # do quadro: o solver acerta-o pelo Courant logo a seguir
FOLGA = 20                      # quadros a mais que ficam no disco: os que o solver grava enquanto o programa vê que a conta já podia acabar


def duracao_do_quadro(res: ResultadoCFD) -> float:
    """[s]"""
    return res.entradas.tempo.quadro * res.fluido.d / res.fluido.u


def espaco(res: ResultadoCFD) -> float:
    """Quantos bytes a conta chega a ter no disco: os quadros da janela e os da folga entre os processos, com tudo o que o solver grava de cada um (a
    velocidade, a pressão, a turbulência e as vazões, as do instante e as de antes, e num fluido que se comprime também a temperatura e a densidade), e os
    da janela já juntos."""
    celulas, da_janela = res.malha.n_celulas, res.entradas.tempo.intervalos + 1
    turbulento, comprime = res.fluido.modelo != LAMINAR, res.fluido.mistura is not None
    faces = 3                                                    # as de uma malha de hexaedros, por célula
    do_solver = 2 * 3 + 1 + (5 if turbulento else 0) + 2 * faces + (5 + turbulento if comprime else 0)
    dos_graos = 3 + 1 + (3 if turbulento else 0) + (1 + turbulento if comprime else 0)
    return 8.0 * celulas * (do_solver * (da_janela + FOLGA) + dos_graos * da_janela)


def preparar(pasta: Path, caso: Path, permanente: EscoamentoGravado, res: ResultadoCFD, lugares: Lugares) -> None:
    """A malha do caso e os campos de partida em `pasta`, que ainda não existe. OSError ou ErroFormato quando um campo não se lê."""
    de_partida = caso / str(permanente.iteracao)
    pasta.mkdir()
    for arquivo in ARQUIVOS_DA_MALHA:
        (pasta / arquivo).parent.mkdir(parents=True, exist_ok=True)
        try:
            os.link(caso / arquivo, pasta / arquivo)
        except OSError:                                          # um disco sem ligações entre arquivos
            shutil.copyfile(caso / arquivo, pasta / arquivo)
    (pasta / "0").mkdir()
    for nome in contorno.CLASSES:
        if (de_partida / nome).is_file():
            shutil.copyfile(de_partida / nome, pasta / "0" / nome)
    if res.fluido.mistura is not None:
        _pressao(pasta / "0", res, lugares, permanente.fim == CONVERGIU)


def _pressao(pasta: Path, res: ResultadoCFD, lugares: Lugares, convergiu: bool) -> None:
    """A do permanente com a saída da conta no tempo, neste instante e no de antes."""
    fluido, lida = res.fluido, campos.ler(pasta / PRESSAO)
    linha = partida_compressivel.em_linha(fluido, res.malha, res.entradas.escoamento.rugosidade)
    dentro, na_saida = np.broadcast_to(lida.dentro, res.malha.n_celulas), float(np.mean(lida.paredes[SAIDA]))
    queda = numerica_compressivel_no_tempo.queda_medida(res.malha, lugares, dentro, na_saida) if convergiu else \
        numerica_compressivel_no_tempo.queda_na_linha(linha)
    corpo = contorno.campos(fluido, res.dominio.linha.tangente(0.0), res.comprimentos.l_reciclo, res.entradas.escoamento.rugosidade, linha)[PRESSAO]
    corpo["boundaryField"][SAIDA] = numerica_compressivel_no_tempo.saida(fluido, res.malha, linha, na_saida, queda)
    for nome in (PRESSAO, f"{PRESSAO}_0"):
        campos.escrever(pasta / nome, contorno.CLASSES[PRESSAO][0], corpo, dentro)


def escrever(pasta: Path, res: ResultadoCFD, lugares: Lugares, processos: int, ate: int) -> None:
    """Os dicionários de uma corrida que parte do último quadro gravado e vai até o de número `ate`."""
    modelo, caso, quadro = res.fluido.modelo, res.entradas.tempo, duracao_do_quadro(res)
    como = (caso.courant, PRIMEIRO_PASSO * quadro, ate * quadro, quadro, caso.intervalos + 1 + FOLGA)
    if res.fluido.mistura is None:
        dicionario.escrever(pasta / "constant/transportProperties", {"transportModel": "Newtonian", "nu": res.fluido.nu})
        dicionario.escrever(pasta / "constant/turbulenceProperties", numerica.turbulencia(modelo))
        dicionario.escrever(pasta / "system/controlDict", numerica_no_tempo.controle(modelo, *como))
        dicionario.escrever(pasta / "system/fvSchemes", numerica_no_tempo.esquemas(modelo))
        dicionario.escrever(pasta / "system/fvSolution", numerica_no_tempo.solucao(numerica.equacoes(modelo), caso.voltas))
    else:
        dicionario.escrever(pasta / "constant/thermophysicalProperties", numerica_compressivel.propriedades(res.fluido))
        dicionario.escrever(pasta / "constant/turbulenceProperties", numerica_compressivel.turbulencia(modelo))
        dicionario.escrever(pasta / "system/controlDict", numerica_compressivel_no_tempo.controle(modelo, *como))
        dicionario.escrever(pasta / "system/fvSchemes", numerica_compressivel_no_tempo.esquemas(modelo))
        dicionario.escrever(pasta / "system/fvSolution", numerica_compressivel_no_tempo.solucao(res.fluido, caso.voltas))
    if processos > 1:
        decomposicao.escrever(pasta, res.malha, lugares, processos)
