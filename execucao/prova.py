"""A PROVA DE UMA INSTALAÇÃO: a malha pequena de um tubo reto e o escoamento nela, de ponta a ponta, numa pasta temporária que sai no
fim. É a mesma cadeia de um caso de verdade (execucao/simular.py): se ela passa, os executáveis abrem, as bibliotecas deles estão todas
lá, os arquivos se leem e se escrevem, o verificador aprova a malha, e o solver roda dividido entre processos."""
from __future__ import annotations

import tempfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from threading import Event

from core.cfd import dominio
from core.cfd.caso_cfd import CasoCFD
from core.cfd.caso_disco import MalhaGravada
from core.cfd.caso_escoamento import CasoEscoamento
from core.cfd.caso_malha import CasoMalha
from core.cfd.dominio import ResultadoCFD
from core.dnv import executor
from core.dnv.caso import Caso
from execucao import processadores
from execucao.ambiente import Instalacao
from execucao.simular import Pedido, simular

ITERACOES = 50
PROCESSOS = 2                       # um só, na máquina que tem um núcleo só
ENTRADAS = CasoCFD(l_reciclo_d=1.0, l_montante_d=1.0, l_jusante_d=1.0, l_alvo_d=1.0, malha=CasoMalha(
    crescimento=1.5, tamanho_alvo_d=0.35, tamanho_componentes_d=0.5, tamanho_tubo_d=0.5, margem_d=0.0),
    escoamento=CasoEscoamento(iteracoes=ITERACOES, saida_tentativas=0))


@dataclass(frozen=True)
class Provada:
    malha: MalhaGravada
    iteracao: int                   # até onde o escoamento foi
    processos: int


def conta_da_prova() -> ResultadoCFD:
    caso = Caso(componente="tubo_reto")
    return dominio.calcular(ENTRADAS, caso, executor.calcular(caso))


def provar(instalacao: Instalacao, ao_passo: Callable[[str], None], parar: Event) -> Provada:
    """O que a prova fez; ErroEntrada ou Parado como em `simular`. Num erro, o texto dele traz as últimas linhas do log, que some com a
    pasta."""
    conta, n = conta_da_prova(), min(PROCESSOS, processadores.nucleos())
    pedido = Pedido(conta, n, True, lambda _l_jusante_d: conta)       # com zero tentativas, a saída não se alonga
    with tempfile.TemporaryDirectory(prefix="erosion rate ", ignore_cleanup_errors=True) as pasta:
        fim = simular(pedido, instalacao, Path(pasta) / "caso", lambda aviso: ao_passo(aviso) if isinstance(aviso, str) else None, parar)
        return Provada(fim.malha, fim.escoamento.iteracao, n)
