"""O ESTUDO DE MALHA de uma análise (core/cfd/estudo_malha.py): as malhas mais grossas geradas, simuladas e com a areia lançada, cada uma numa
pasta ao lado da do caso, e os picos juntos no registro dela.

A malha da análise já tem a erosão calculada: ela é a primeira das três. As outras duas são casos inteiros, iguais ao da análise em tudo o que
não é a malha, e o que já está pronto no disco não se refaz: parar no meio guarda as que acabaram, e rodar de novo continua. Um escoamento
que convergiu não se toca (continuá-lo jogaria fora a areia lançada nele), também quando a corrida de antes teve de alongar a saída; um que
não chegou aos critérios continua, como o da análise. Quando a areia da análise anda num escoamento que muda no tempo, cada malha tem o dela, a partir
do permanente dela. Uma malha cuja erosão não sai de zero, ou que não se faz, para o estudo com o motivo.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace
from functools import partial
from pathlib import Path
from threading import Event

from core.cfd import caso_disco, erosao_disco, escrita_escoamento, escrita_tempo, estudo_malha, lancamento, resultado_areia, tempo_disco
from core.cfd.caso_cfd import CasoCFD
from core.cfd.caso_disco import CONVERGIU, EscoamentoGravado
from core.cfd.dominio import ResultadoCFD
from core.cfd.erosao_disco import ASSENTOU, ErosaoGravada
from core.cfd.estudo_malha import MALHAS, EstudoMalha, Nivel
from core.cfd.resultado_escoamento import REFLUXO_MINIMO
from core.cfd.tempo_disco import TempoGravado
from execucao import estado, pastas, simular, simular_areia, simular_tempo
from execucao.ambiente import Instalacao
from execucao.erros import ErroExecucao, Parado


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


Aviso = Malha | simular.Aviso | simular_tempo.Aviso | simular_areia.Aviso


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
    escoamento, tempo, erosao = _da_analise(res, caso)
    grossas = contas(pedido)
    impressao = estudo_malha.impressao(lancamento.impressao(res), resultado_areia.impressao(res), res.entradas)
    niveis = [_nivel(res, escoamento, tempo, erosao)]
    for i, conta in enumerate(grossas, start=1):
        avisar(Malha(i, conta))
        destino, processos = pasta(caso, i), pedido.processos(conta)
        conta, escoado = _no_disco(pedido, conta, destino)
        if not _acabou(conta, escoado):
            feita = simular.simular(simular.Pedido(conta, processos, False, partial(_alongada, pedido, conta)), instalacao, destino, avisar,
                                    parar)
            conta, escoado = feita.conta, feita.escoamento
            if escoado.fim == caso_disco.PAROU:
                raise Parado
        tempo = _no_tempo(conta, processos, instalacao, destino, avisar, parar) if conta.entradas.tempo.ligado else None
        areia = simular_areia.erodir(simular_areia.Pedido(conta, processos, False), destino, avisar, parar)
        if areia.gravada.fim == caso_disco.PAROU:
            raise Parado
        niveis.append(_nivel(conta, escoado, tempo, areia.gravada))
        estudo = EstudoMalha(impressao, tuple(niveis))
        # o registro como está agora: o que se grava é só o estudo
        try:
            erosao_disco.escrever(caso, replace(erosao_disco.ler(caso) or erosao, estudo=estudo))
        except OSError as erro:
            raise ErroExecucao("erro.cfd.disco", pasta=str(caso), motivo=str(erro)) from erro
    return estudo


def _no_tempo(conta: ResultadoCFD, processos: int, instalacao: Instalacao, destino: Path, avisar: Callable[[Aviso], None], parar: Event) -> TempoGravado:
    """O escoamento no tempo de uma malha grossa: o que já assentou com os critérios de agora não se toca, porque a areia lançada nele sairia."""
    lido, entradas = _tempo(conta, _escoamento(conta, destino), destino), conta.entradas.tempo
    if lido.situacao == estado.ATUAL and lido.gravado.fim == tempo_disco.ASSENTOU and lido.gravado.criterios == entradas.criterios:
        return lido.gravado
    gravado = simular_tempo.simular(simular_tempo.Pedido(conta, processos, False), instalacao, destino, avisar, parar)
    if gravado.fim == caso_disco.PAROU:
        raise Parado
    return gravado


def _tempo(conta: ResultadoCFD, escoado: estado.EstadoEscoamento, destino: Path) -> estado.EstadoTempo:
    return estado.ler_tempo(estado.ler(destino, True, conta.malha.impressao()), escoado,
                            tempo_disco.impressao(conta.entradas.tempo, escrita_tempo.duracao_do_quadro(conta)))


def _alongada(pedido: Pedido, conta: ResultadoCFD, l_jusante_d: float) -> ResultadoCFD:
    return pedido.outra(replace(conta.entradas, l_jusante_d=l_jusante_d))


def _no_disco(pedido: Pedido, conta: ResultadoCFD, destino: Path) -> tuple[ResultadoCFD, EscoamentoGravado | None]:
    """(a análise da malha, o escoamento dela que já está na pasta): com a saída mais longe, quando uma corrida de antes a alongou."""
    escoado = _escoamento(conta, destino)
    if escoado.situacao == estado.ATUAL:
        return conta, escoado.gravado
    alongadas = escoado.gravado.tentativas if escoado.gravado is not None else ()
    if alongadas and alongadas[0][0] == simular.saida_d(conta):
        longa = _alongada(pedido, conta, alongadas[-1][0] + conta.entradas.escoamento.saida_passo_d)
        if longa.malha is not None and (escoado := _escoamento(longa, destino)).situacao == estado.ATUAL:
            return longa, escoado.gravado
    return conta, None


def _escoamento(conta: ResultadoCFD, destino: Path) -> estado.EstadoEscoamento:
    return estado.ler_escoamento(estado.ler(destino, True, conta.malha.impressao()), escrita_escoamento.impressao(conta))


def _acabou(conta: ResultadoCFD, escoado: EscoamentoGravado | None) -> bool:
    """O escoamento convergiu com os critérios de agora, e não há saída a alongar."""
    caso = conta.entradas.escoamento
    return (escoado is not None and escoado.fim == CONVERGIU and escoado.criterios == caso.criterios
            and (escoado.numeros.refluxo <= REFLUXO_MINIMO or len(escoado.tentativas) >= caso.saida_tentativas))


def _da_analise(res: ResultadoCFD, caso: Path) -> tuple[EscoamentoGravado, TempoGravado | None, ErosaoGravada]:
    escoamento = _escoamento(res, caso)
    tempo = _tempo(res, escoamento, caso) if res.entradas.tempo.ligado else None
    erosao = estado.ler_erosao(estado.ler(caso, True, res.malha.impressao()), escoamento, lancamento.impressao(res),
                               resultado_areia.impressao(res), tempo)
    if erosao.situacao != estado.ATUAL or erosao.gravada.numeros is None:
        raise ErroExecucao("erro.cfd.sem_erosao")
    return escoamento.gravado, None if tempo is None else tempo.gravado, erosao.gravada


def _nivel(res: ResultadoCFD, escoamento: EscoamentoGravado, tempo: TempoGravado | None, erosao: ErosaoGravada) -> Nivel:
    """Num escoamento no tempo, o erro do pico é o maior dos dois: o dos grãos e o do pedaço dele em que andaram (core/cfd/erro_da_janela.py)."""
    pico, assentou = erosao.numeros.pico, escoamento.fim == CONVERGIU if tempo is None else tempo.fim == tempo_disco.ASSENTOU
    if pico is None:
        raise ErroExecucao("erro.cfd.estudo_sem_erosao")
    return Nivel(res.malha.n_celulas, res.malha.secao.h1, pico.e_lm, max(pico.erro, erosao.numeros.janela or 0.0), pico.s, escoamento.numeros.atrito,
                 assentou and erosao.fim == ASSENTOU)
