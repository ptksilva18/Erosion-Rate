"""A PAREDE QUE RECUA com a erosão, etapa por etapa (core/cfd/recuo.py): a primeira é a própria análise, com a erosão já calculada; cada uma das
outras é um caso inteiro (execucao/caso_inteiro.py) na geometria que a de antes deixou, numa pasta ao lado da dela.

    por etapa:  1. a erosão dá a taxa de cada face, e a taxa, quanto a parede anda até o fim da etapa, ou até furar
                2. os pontos de dentro acham o lugar deles, e cada célula se corta em tetraedros: a malha que não deixa acaba a conta aqui, antes de se
                   simular nela (core/cfd/meio_gasto.py)
                3. a malha nova vai para a pasta da etapa seguinte e o verificador do solver mede-a
                4. o escoamento parte do da etapa de antes, célula por célula: elas são as mesmas; depois, a areia

A CONTA ACABA no horizonte; quando a parede ou uma peça de dentro fura; no máximo de etapas; ou quando a malha não aguenta o recuo, que fica dito com
o motivo. As etapas prontas valem em todos os casos.

PARAR guarda as etapas prontas, e também o que a que corria já tem. Rodar de novo continua dali: as prontas leem-se do disco
(core/cfd/recuo_disco.py). DO ZERO, as etapas fazem-se outra vez, e o que nas pastas delas ainda serve aproveita-se: um escoamento que não tinha
chegado aos critérios continua.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from functools import partial
from pathlib import Path
from threading import Event

import numpy as np

from core.cfd import caso_disco, deformacao, digital, erosao_disco, lancamento, meio_gasto, recuo, recuo_disco, resultado_areia, superficie
from core.cfd.caso_disco import INTERROMPIDO, PAROU, ErroRegistro, MalhaGravada
from core.cfd.caso_recuo import PASSO
from core.cfd.dicionario import ErroFormato
from core.cfd.dominio import ResultadoCFD
from core.cfd.malha_bloco import Malha
from core.cfd.recuo import ATRAVESSOU, HORIZONTE, LIMITE, MALHA, PERFUROU, Etapa, Lugar, ParedeDeProjeto
from core.cfd.recuo_disco import CamposDaEtapa, RecuoGravado
from core.dnv.avisos import ErroEntrada
from execucao import caso_inteiro, estado, gerar_malha, pastas, simular
from execucao.ambiente import Instalacao
from execucao.caso_inteiro import Feito
from execucao.erros import ErroExecucao, Parado

RECUAR = "recuar_parede"             # o passo do programa, entre as simulações
PASSOS = (RECUAR,)


@dataclass(frozen=True)
class Pedido:
    conta: ResultadoCFD
    processos: int
    do_zero: bool = False


@dataclass(frozen=True)
class NaEtapa:
    """A conta passou à etapa `numero`, contada de 1, que começa em `inicio` [anos]."""

    numero: int
    inicio: float
    conta: ResultadoCFD


Aviso = NaEtapa | caso_inteiro.Aviso


def pasta(caso: Path, etapa: int) -> Path:
    """A do caso da etapa, contada de 1; a primeira é a própria análise."""
    return caso if etapa == 1 else pastas.ao_lado(caso, f".recede{etapa}")


@dataclass
class _Corrida:
    pedido: Pedido
    instalacao: Instalacao
    caso: Path
    avisar: Callable[[Aviso], None]
    parar: Event
    da_analise: Feito
    projeto: ParedeDeProjeto
    etapas: list[Etapa]
    taxas: list[np.ndarray]
    fundos: list[np.ndarray]
    na_parede: np.ndarray            # quanto a parede já andou no fim da última
    falta: np.ndarray                # e o que da profundidade dela a malha não mostra
    malha: np.ndarray | None         # e a malha inteira, quando já se sabe
    furo: Lugar | None = None        # onde o metal acabou

    @property
    def res(self) -> ResultadoCFD:
        return self.pedido.conta

    def guardar(self, fim: str, motivo: ErroEntrada | None = None) -> RecuoGravado:
        historia = recuo.historia(self.etapas, self.taxas, self.fundos) if self.etapas else None
        sem_recuo = self.projeto.vida_sem_recuo(self.taxas[0]) if self.etapas else None
        gravado = RecuoGravado(recuo.impressao(self.res), _de_quem(self.da_analise), self.instalacao.nome,
                               datetime.now(timezone.utc).isoformat(timespec="seconds"), fim, tuple(self.etapas), historia, sem_recuo, self.furo, motivo)
        recuo_disco.escrever(self.caso, gravado)
        return gravado


def recuar(pedido: Pedido, instalacao: Instalacao, caso: Path, avisar: Callable[[Aviso], None], parar: Event) -> RecuoGravado:
    """A conta, já no registro de `caso`. ErroEntrada com o motivo da falha. Parado quando `parar` é ligado antes de a primeira etapa acabar."""
    try:
        return _recuar(pedido, instalacao, caso, avisar, parar)
    except OSError as erro:                          # o disco cheio, a pasta sem permissão, um arquivo aberto
        raise ErroExecucao("erro.cfd.disco", pasta=str(caso), motivo=str(erro)) from erro
    except MemoryError as erro:
        raise ErroExecucao("erro.cfd.memoria", n=pedido.conta.malha.n_celulas / 1.0e6) from erro


def _recuar(pedido: Pedido, instalacao: Instalacao, caso: Path, avisar: Callable[[Aviso], None], parar: Event) -> RecuoGravado:
    res = pedido.conta
    recuo.exigir_furo_liso(res)
    da_analise = caso_inteiro.da_analise(res, caso)
    projeto = ParedeDeProjeto(res, superficie.da_malha(res.malha))
    recuo.exigir_areia(projeto)
    if da_analise.erosao.numeros.pico is None:
        raise ErroExecucao("erro.cfd.recuo_sem_erosao")
    c = _Corrida(pedido, instalacao, caso, avisar, parar, da_analise, projeto, [], [], [], np.zeros((len(projeto.beira.parede), 3)),
                 np.zeros(len(projeto.parede)), None)
    pronto = None if pedido.do_zero else _continuar(c)
    if pronto is not None:
        return pronto
    fim = None
    try:
        while fim is None:
            fim = _etapa(c)
    except Parado:
        if not c.etapas:
            raise
        fim = PAROU
    except ErroEntrada as erro:
        if erro.chave not in recuo.RECUSAS:
            raise
        return c.guardar(MALHA, erro)
    return c.guardar(fim)


def _de_quem(feito: Feito) -> tuple[str, int]:
    return feito.erosao.criada, feito.erosao.rodadas


def _continuar(c: _Corrida) -> RecuoGravado | None:
    """Lê as etapas prontas desta mesma conta; devolve o registro quando ela já tinha acabado. O que não se lê faz-se de novo."""
    try:
        gravado = recuo_disco.ler(c.caso)
    except (OSError, ErroRegistro):
        return None
    if gravado is None or not digital.mesma(gravado.impressao, recuo.impressao(c.res)) or gravado.erosao != _de_quem(c.da_analise):
        return None
    for k, etapa in enumerate(gravado.etapas, start=1):
        ultima = k == len(gravado.etapas)
        try:
            campos = recuo_disco.ler_campos(c.caso, k, len(c.projeto.parede), com_malha=ultima)
        except (OSError, ErroFormato):
            return None
        c.etapas.append(etapa)
        c.taxas.append(campos.taxa)
        c.fundos.append(campos.fundo)
        c.na_parede, c.falta, c.malha = campos.na_parede, campos.falta, campos.malha if len(campos.malha) else None
    return gravado if gravado.fim in (HORIZONTE, PERFUROU, ATRAVESSOU, LIMITE) else None


# ---- uma etapa -------------------------------------------------------------------------------------------------------------------------------
def _etapa(c: _Corrida) -> str | None:
    """A etapa seguinte às prontas. Devolve por que a conta acabou, ou None quando há outra."""
    k, inicio = len(c.etapas) + 1, c.etapas[-1].fim if c.etapas else 0.0
    feito, malha = (c.da_analise, _registro(c.caso, c.res.malha)) if k == 1 else _simular(c, k, inicio)
    _passo(c)
    mapa = resultado_areia.ler(pasta(c.caso, k) / erosao_disco.PASTA / erosao_disco.MAPA, len(c.projeto.parede))
    taxa = c.projeto.taxa(mapa.no_disco)
    avanco = recuo.avancar(c.projeto, c.na_parede, c.falta, taxa, recuo.duracao(c.projeto, taxa, k - 1, inicio))
    no_comeco, no_fim = c.projeto.gasta(c.na_parede), c.projeto.gasta(avanco.andou)
    etapa = Etapa(inicio, avanco.duracao, recuo.lugar(no_comeco, taxa), feito.erosao.numeros.erro_do_pico or 0.0,
                  recuo.lugar(no_fim, avanco.fundo), avanco.mostrado, feito.convergiu, feito.assentou, malha.qualidade.nao_ortogonal_maxima,
                  malha.qualidade.distorcao)
    fim = _por_que_acaba(c, avanco.furou, etapa)
    c.furo = None if avanco.furou is None else recuo.lugar(no_fim, avanco.fundo, avanco.furou)
    recuo_disco.gravar_campos(c.caso, k, CamposDaEtapa(taxa, avanco.fundo, avanco.falta, avanco.andou, np.zeros((0, 3))))
    c.etapas.append(etapa)
    c.taxas.append(taxa)
    c.fundos.append(avanco.fundo)
    c.na_parede, c.falta, anterior, c.malha = avanco.andou, avanco.falta, c.malha, None
    c.guardar(INTERROMPIDO if fim is None else fim)
    if fim is None:
        _mover_a_malha(c, k, anterior)
    return fim


def _por_que_acaba(c: _Corrida, furou: int | None, etapa: Etapa) -> str | None:
    caso = c.res.entradas.recuo
    if furou is not None:
        return ATRAVESSOU if c.projeto.cercadas[furou] else PERFUROU
    if etapa.fim >= caso.horizonte * (1.0 - 1.0e-12):
        return HORIZONTE
    return LIMITE if caso.por == PASSO and len(c.etapas) + 1 >= caso.maximo else None


def _passo(c: _Corrida) -> None:
    if c.parar.is_set():
        raise Parado
    c.avisar(RECUAR)


def _mover_a_malha(c: _Corrida, k: int, anterior: np.ndarray | None) -> None:
    """Os pontos de dentro para a etapa seguinte à `k`, com as células que se cortam. `anterior`: o deslocamento com que a `k` começou."""
    _passo(c)
    u = deformacao.mover(c.res.malha, c.projeto.beira, c.na_parede, anterior)
    malha = deformacao.deslocar(c.res.malha, u)
    meio_gasto.medir(malha, superficie.da_malha(malha), lancamento.maior_raio(c.res))
    recuo_disco.gravar_campos(c.caso, k, CamposDaEtapa(c.taxas[-1], c.fundos[-1], c.falta, c.na_parede, u))
    c.malha = u


def _simular(c: _Corrida, k: int, inicio: float) -> tuple[Feito, MalhaGravada]:
    """O caso da etapa `k`, na geometria que a de antes deixou."""
    if c.malha is None:                              # a conta tinha parado antes de a malha se mover
        _mover_a_malha(c, k - 1, None)
    conta, destino = replace(c.res, malha=deformacao.deslocar(c.res.malha, c.malha)), pasta(c.caso, k)
    c.avisar(NaEtapa(k, inicio, conta))
    malha = _registro(destino, conta.malha)
    if malha is None:
        gerada = gerar_malha.gerar(conta.malha, c.instalacao, destino, c.avisar, c.parar)
        c.avisar(gerada)
        malha = gerada.malha
    semente = partial(_semente, pasta(c.caso, k - 1), c.res.malha)
    return caso_inteiro.fazer(conta, c.pedido.processos, c.instalacao, destino, c.avisar, c.parar, None, semente), malha


def _registro(destino: Path, malha: Malha) -> MalhaGravada | None:
    """O da malha que está na pasta, quando é esta."""
    lida = estado.ler(destino, True, malha.impressao())
    return lida.gravada if lida.situacao == estado.ATUAL else None


def _semente(anterior: Path, malha: Malha) -> dict[str, np.ndarray]:
    """Os campos do escoamento da etapa de antes."""
    try:
        return simular.campos_gravados(anterior, caso_disco.ler_escoamento(anterior).iteracao, malha)
    except ValueError as erro:                       # ErroFormato e ErroRegistro são ValueError
        raise ErroExecucao("erro.cfd.arquivo_do_solver", arquivo=str(anterior), motivo=str(erro)) from erro
