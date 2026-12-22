"""A PROVA DE UMA INSTALAÇÃO: a malha pequena de um tubo reto, gerada e verificada de ponta a ponta numa pasta temporária, que sai
no fim. É a mesma cadeia de uma malha de verdade (execucao/gerar_malha.py): se ela passa, os executáveis abrem, as bibliotecas
deles estão todas lá, os arquivos se leem e se escrevem, e o verificador aprova a malha."""
from __future__ import annotations

import tempfile
from collections.abc import Callable
from pathlib import Path
from threading import Event

from core.cfd import dominio
from core.cfd.caso_cfd import CasoCFD
from core.cfd.caso_disco import MalhaGravada
from core.cfd.caso_malha import CasoMalha
from core.cfd.malha_bloco import Malha
from core.dnv import executor
from core.dnv.caso import Caso
from execucao.ambiente import Instalacao
from execucao.gerar_malha import gerar

ENTRADAS = CasoCFD(l_reciclo_d=1.0, l_montante_d=1.0, l_jusante_d=1.0, l_alvo_d=1.0, malha=CasoMalha(
    crescimento=1.5, tamanho_alvo_d=0.35, tamanho_componentes_d=0.5, tamanho_tubo_d=0.5, margem_d=0.0))


def malha_da_prova() -> Malha:
    caso = Caso(componente="tubo_reto")
    return dominio.calcular(ENTRADAS, caso, executor.calcular(caso)).malha


def provar(instalacao: Instalacao, ao_passo: Callable[[str], None], parar: Event) -> MalhaGravada:
    """A malha da prova, como ficou gravada; ErroEntrada ou Parado como em `gerar`. Num erro, o texto dele traz as últimas
    linhas do log, que some com a pasta."""
    with tempfile.TemporaryDirectory(prefix="erosion rate ", ignore_cleanup_errors=True) as pasta:
        return gerar(malha_da_prova(), instalacao, Path(pasta) / "caso", ao_passo, parar).malha
