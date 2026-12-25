"""O ESTUDO DE MALHA de uma análise (core/cfd/estudo_malha.py): as malhas mais grossas geradas, simuladas e com a areia lançada, cada uma numa
pasta ao lado da do caso, e os picos juntos no registro dela.

A malha da análise já tem a erosão calculada: ela é a primeira das três. As outras duas são casos inteiros (execucao/caso_inteiro.py), iguais ao da
análise em tudo o que não é a malha: o que já está pronto no disco não se refaz, parar no meio guarda as que acabaram, e rodar de novo continua. Quando a
areia da análise anda num escoamento que muda no tempo, cada malha tem o dela, a partir do permanente dela. Uma malha cuja erosão não sai de zero, ou que
não se faz, para o estudo com o motivo.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace
from functools import partial
from pathlib import Path
from threading import Event

from core.cfd import erosao_disco, estudo_malha, lancamento, resultado_areia
from core.cfd.caso_cfd import CasoCFD
from core.cfd.dominio import ResultadoCFD
from core.cfd.estudo_malha import MALHAS, EstudoMalha, Nivel
from execucao import caso_inteiro, pastas
from execucao.ambiente import Instalacao
from execucao.caso_inteiro import Feito
from execucao.erros import ErroExecucao


@dataclass(frozen=True)
class Pedido:
    conta: ResultadoCFD
    processos: Callable[[ResultadoCFD], int]          # com quantos processos roda uma malha
    outra: Callable[[CasoCFD], ResultadoCFD]          # a mesma análise com outras entradas de CFD


@dataclass(frozen=True)
class Malha:
    """O estudo passou à malha `nivel`: 1 é a primeira mais grossa que a da análise."""

    nivel: int
    conta: ResultadoCFD


Aviso = Malha | caso_inteiro.Aviso


def pasta(caso: Path, nivel: int) -> Path:
    return pastas.ao_lado(caso, f".mesh{nivel + 1}")


def contas(pedido: Pedido) -> list[ResultadoCFD]:
    """As das malhas mais grossas; ErroEntrada quando uma delas não se faz."""
    saida = []
    for nivel in range(1, MALHAS):
        res = pedido.outra(estudo_malha.entradas(pedido.conta.entradas, nivel))
        if res.sem_malha is not None:
            raise res.sem_malha
        saida.append(res)
    return saida


def estudar(pedido: Pedido, instalacao: Instalacao, caso: Path, avisar: Callable[[Aviso], None], parar: Event) -> EstudoMalha:
    """O estudo, já no registro de `caso`. ErroEntrada com o motivo da falha. Parado quando `parar` é ligado, com o que já estava pronto
    guardado."""
    res = pedido.conta
    da_analise = caso_inteiro.da_analise(res, caso)
    grossas = contas(pedido)
    impressao = estudo_malha.impressao(lancamento.impressao(res), resultado_areia.impressao(res), res.entradas)
    niveis = [_nivel(da_analise)]
    for i, conta in enumerate(grossas, start=1):
        avisar(Malha(i, conta))
        niveis.append(_nivel(caso_inteiro.fazer(conta, pedido.processos(conta), instalacao, pasta(caso, i), avisar, parar,
                                                partial(_alongada, pedido, conta))))
        estudo = EstudoMalha(impressao, tuple(niveis))
        # o registro como está agora: o que se grava é só o estudo
        try:
            erosao_disco.escrever(caso, replace(erosao_disco.ler(caso) or da_analise.erosao, estudo=estudo))
        except OSError as erro:
            raise ErroExecucao("erro.cfd.disco", pasta=str(caso), motivo=str(erro)) from erro
    return estudo


def _alongada(pedido: Pedido, conta: ResultadoCFD, l_jusante_d: float) -> ResultadoCFD:
    return pedido.outra(replace(conta.entradas, l_jusante_d=l_jusante_d))


def _nivel(feito: Feito) -> Nivel:
    malha, pico = feito.conta.malha, feito.erosao.numeros.pico
    if pico is None:
        raise ErroExecucao("erro.cfd.estudo_sem_erosao")
    return Nivel(malha.n_celulas, malha.secao.h1, pico.e_lm, feito.erosao.numeros.erro_do_pico, pico.s, feito.escoamento.numeros.atrito,
                 feito.convergiu and feito.assentou)
