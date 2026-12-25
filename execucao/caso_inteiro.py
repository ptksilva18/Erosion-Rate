"""UM CASO INTEIRO de uma análise: o escoamento, o que muda no tempo quando ela o pede, e a areia. Serve a quem faz outros casos ao lado do da
análise, cada um na pasta dele (execucao/estudar_malha.py e recuar.py).

O que já está pronto no disco não se refaz: parar no meio guarda o que acabou, e pedir de novo continua. Um escoamento que convergiu não se toca
(continuá-lo jogaria fora a areia lançada nele), também quando a corrida de antes teve de alongar a saída; um que não chegou aos critérios continua,
como o da análise.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from threading import Event

from core.cfd import caso_disco, escrita_escoamento, escrita_tempo, lancamento, resultado_areia, tempo_disco
from core.cfd.caso_disco import CONVERGIU, EscoamentoGravado
from core.cfd.dominio import ResultadoCFD
from core.cfd.erosao_disco import ASSENTOU, ErosaoGravada
from core.cfd.resultado_escoamento import REFLUXO_MINIMO
from core.cfd.tempo_disco import TempoGravado
from execucao import estado, simular, simular_areia, simular_tempo
from execucao.ambiente import Instalacao
from execucao.erros import ErroExecucao, Parado
from execucao.simular import Semente

Aviso = simular.Aviso | simular_tempo.Aviso | simular_areia.Aviso


@dataclass(frozen=True)
class Feito:
    conta: ResultadoCFD                # a do pedido, ou a da última saída alongada
    escoamento: EscoamentoGravado
    tempo: TempoGravado | None         # None quando a análise não o pede
    erosao: ErosaoGravada

    @property
    def convergiu(self) -> bool:
        """Se o escoamento em que a areia andou chegou aos critérios dele."""
        return self.escoamento.fim == CONVERGIU if self.tempo is None else self.tempo.fim == tempo_disco.ASSENTOU

    @property
    def assentou(self) -> bool:
        return self.erosao.fim == ASSENTOU


def da_analise(res: ResultadoCFD, caso: Path) -> Feito:
    """O da própria análise, como está no disco. ErroExecucao quando ela não tem uma erosão com números das entradas de agora."""
    escoado = _escoamento(res, caso)
    tempo = _tempo(res, escoado, caso) if res.entradas.tempo.ligado else None
    erosao = estado.ler_erosao(estado.ler(caso, True, res.malha.impressao()), escoado, lancamento.impressao(res), resultado_areia.impressao(res), tempo)
    if erosao.situacao != estado.ATUAL or erosao.gravada.numeros is None:
        raise ErroExecucao("erro.cfd.sem_erosao")
    return Feito(res, escoado.gravado, None if tempo is None else tempo.gravado, erosao.gravada)


def fazer(conta: ResultadoCFD, processos: int, instalacao: Instalacao, destino: Path, avisar: Callable[[Aviso], None], parar: Event,
          alongar: Callable[[float], ResultadoCFD] | None, semente: Semente | None = None) -> Feito:
    """O caso em `destino`. `alongar`: a mesma análise com outro comprimento a jusante [D], ou None para não mexer na saída; `semente`: os campos de
    onde o escoamento parte quando não há o que continuar. Parado quando `parar` é ligado, com o que já estava pronto guardado."""
    conta, escoado = _no_disco(conta, destino, alongar)
    if not _acabou(conta, escoado, alongar is not None):
        pedido = simular.Pedido(conta, processos, False, alongar, semente)
        feita = simular.simular(pedido, instalacao, destino, avisar, parar)
        conta, escoado = feita.conta, feita.escoamento
        if escoado.fim == caso_disco.PAROU:
            raise Parado
    tempo = _no_tempo(conta, processos, instalacao, destino, avisar, parar) if conta.entradas.tempo.ligado else None
    areia = simular_areia.erodir(simular_areia.Pedido(conta, processos, False), destino, avisar, parar)
    if areia.gravada.fim == caso_disco.PAROU:
        raise Parado
    return Feito(conta, escoado, tempo, areia.gravada)


def _no_disco(conta: ResultadoCFD, destino: Path, alongar: Callable[[float], ResultadoCFD] | None) -> tuple[ResultadoCFD, EscoamentoGravado | None]:
    """(a análise do caso, o escoamento dela que já está na pasta): com a saída mais longe, quando uma corrida de antes a alongou."""
    escoado = _escoamento(conta, destino)
    if escoado.situacao == estado.ATUAL:
        return conta, escoado.gravado
    alongadas = escoado.gravado.tentativas if escoado.gravado is not None else ()
    if alongar is not None and alongadas and alongadas[0][0] == simular.saida_d(conta):
        longa = alongar(alongadas[-1][0] + conta.entradas.escoamento.saida_passo_d)
        if longa.malha is not None and (escoado := _escoamento(longa, destino)).situacao == estado.ATUAL:
            return longa, escoado.gravado
    return conta, None


def _acabou(conta: ResultadoCFD, escoado: EscoamentoGravado | None, alonga: bool) -> bool:
    """O escoamento convergiu com os critérios de agora, e não há saída a alongar."""
    caso = conta.entradas.escoamento
    return (escoado is not None and escoado.fim == CONVERGIU and escoado.criterios == caso.criterios
            and (not alonga or escoado.numeros.refluxo <= REFLUXO_MINIMO or len(escoado.tentativas) >= caso.saida_tentativas))


def _escoamento(conta: ResultadoCFD, destino: Path) -> estado.EstadoEscoamento:
    return estado.ler_escoamento(estado.ler(destino, True, conta.malha.impressao()), escrita_escoamento.impressao(conta))


def _no_tempo(conta: ResultadoCFD, processos: int, instalacao: Instalacao, destino: Path, avisar: Callable[[Aviso], None], parar: Event) -> TempoGravado:
    """O escoamento no tempo do caso: o que já assentou com os critérios de agora não se toca, porque a areia lançada nele sairia."""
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
