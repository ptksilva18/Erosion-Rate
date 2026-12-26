"""OS ARQUIVOS DO ESCOAMENTO na pasta do caso (core/cfd/caso_disco.py), sem rodar nada:

    0/                          os campos de partida, com as condições de contorno (core/cfd/contorno.py)
    constant/                   a viscosidade do fluido, o modelo de turbulência e, em paralelo, o processo de cada célula
    system/                     o controle da corrida, os esquemas e os solvers lineares (core/cfd/numerica.py)

A IMPRESSÃO DIGITAL diz de que escoamento são os campos gravados: a malha, o fluido, a velocidade, o modelo, a rugosidade e a distância
da entrada reciclada. O que só muda por onde a conta passa (a relaxação; core/cfd/caso_escoamento.py diz quanto dela sobra no
resultado) ou onde ela para (o resíduo, os monitores) fica de fora: com outro critério, a mesma conta continua de onde parou. A mistura de um fluido que se
comprime (core/cfd/mistura_compressivel.py) entra nela; a de um incompressível é a de sempre.
"""
from __future__ import annotations

import hashlib
from dataclasses import asdict
from pathlib import Path

import numpy as np

from core.cfd import campos, contorno, decomposicao, dicionario, digital, numerica, numerica_compressivel, partida_compressivel
from core.cfd.dominio import ResultadoCFD
from core.cfd.ordem_celulas import Lugares

VERSAO = 1                 # sobe quando as mesmas entradas passam a dar outro escoamento


def impressao(res: ResultadoCFD) -> str:
    f = res.fluido
    da_malha = res.malha.impressao()
    tudo = (f.rho, f.mu, f.u, f.modelo, res.entradas.escoamento.rugosidade, res.comprimentos.l_reciclo)
    if f.mistura is not None:
        tudo += tuple(asdict(f.mistura).values())
    return digital.selar(hashlib.sha256(repr((VERSAO, digital.exata(da_malha), *tudo)).encode("ascii")).hexdigest(), VERSAO, da_malha, tudo)


def escrever(pasta: Path, res: ResultadoCFD, lugares: Lugares, processos: int, desde: int,
             semente: dict[str, np.ndarray] | None) -> None:
    """`desde`: a iteração gravada de onde a corrida parte; em zero, os campos de partida se escrevem, os de `semente` (o valor de cada
    célula) ou os de core/cfd/contorno.py, com a pressão e a temperatura de core/cfd/partida_compressivel.py num fluido que se comprime."""
    fluido, caso = res.fluido, res.entradas.escoamento
    if fluido.mistura is None:
        dicionario.escrever(pasta / "constant/transportProperties", {"transportModel": "Newtonian", "nu": fluido.nu})
        dicionario.escrever(pasta / "constant/turbulenceProperties", numerica.turbulencia(fluido.modelo))
        dicionario.escrever(pasta / "system/controlDict", numerica.controle(caso, fluido.modelo, desde))
        dicionario.escrever(pasta / "system/fvSchemes", numerica.esquemas(fluido.modelo))
        dicionario.escrever(pasta / "system/fvSolution", numerica.solucao(caso, fluido.modelo))
    else:
        dicionario.escrever(pasta / "constant/thermophysicalProperties", numerica_compressivel.propriedades(fluido))
        dicionario.escrever(pasta / "constant/turbulenceProperties", numerica_compressivel.turbulencia(fluido.modelo))
        dicionario.escrever(pasta / "system/controlDict", numerica_compressivel.controle(caso, fluido.modelo, desde))
        dicionario.escrever(pasta / "system/fvSchemes", numerica_compressivel.esquemas(fluido.modelo))
        dicionario.escrever(pasta / "system/fvSolution", numerica_compressivel.solucao(caso, fluido))
    if processos > 1:
        decomposicao.escrever(pasta, res.malha, lugares, processos)
    if desde == 0:
        tangente, linha = res.dominio.linha.tangente(0.0), None
        if fluido.mistura is not None:
            linha = partida_compressivel.em_linha(fluido, res.malha, caso.rugosidade)
            semente = partida_compressivel.campos(linha, res.malha) if semente is None else semente
        for nome, corpo in contorno.campos(fluido, tangente, res.comprimentos.l_reciclo, caso.rugosidade, linha).items():
            campos.escrever(pasta / "0" / nome, contorno.CLASSES[nome][0], corpo, None if semente is None else semente.get(nome))
