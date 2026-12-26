"""EM QUE PÉ ESTÃO A MALHA, O ESCOAMENTO E A EROSÃO de uma análise no disco, comparados com os que as entradas de agora dão.

Quem decide é a impressão digital (core/cfd/digital.py; a da malha, core/cfd/malha_bloco.Malha.impressao) gravada no registro da pasta: uma malha gerada com
outras entradas continua lá, inteira, mas não é a desta análise como ela está, e a tela diz isso. O escoamento tem a dele
(core/cfd/escrita_escoamento.py), e só vale com a malha que vale. A erosão tem duas: a dos choques, que só valem com o escoamento que vale,
e a da medida; com os choques certos e outra medida basta medir de novo, sem o solver (core/cfd/resultado_areia.py). A conta da parede que recua
(core/cfd/recuo_disco.py) só vale com a erosão que vale, e é a daquela, e não a de outra com as mesmas entradas: a primeira etapa é ela.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from core.cfd import caso_disco, digital, erosao_disco, recuo_disco, tempo_disco
from core.cfd.caso_disco import EscoamentoGravado, ErroRegistro, MalhaGravada
from core.cfd.erosao_disco import ErosaoGravada
from core.cfd.recuo_disco import RecuoGravado
from core.cfd.tempo_disco import TempoGravado

NAO_GERADA = "nao_gerada"
ATUAL = "atual"                    # a das entradas de agora
DE_OUTRAS = "de_outras"            # gerada com outras entradas
INCOMPLETA = "incompleta"          # a geração não chegou ao fim, ou falta um arquivo da malha
ILEGIVEL = "ilegivel"              # a pasta existe, e o registro dela não se lê
SUMIU = "sumiu"                    # o projeto diz que ela foi gerada ali, e a pasta não existe mais
SITUACOES = (NAO_GERADA, ATUAL, DE_OUTRAS, INCOMPLETA, ILEGIVEL, SUMIU)


@dataclass(frozen=True)
class EstadoMalha:
    situacao: str
    pasta: Path | None = None
    gravada: MalhaGravada | None = None
    motivo: str = ""               # o de ILEGIVEL, como o sistema ou a leitura o disse


def ler(pasta: Path | None, registrada: bool, impressao: str) -> EstadoMalha:
    """`registrada`: o projeto guarda essa pasta (senão, ela é só o lugar em que a malha ficaria)."""
    if pasta is None:
        return EstadoMalha(NAO_GERADA)
    try:
        if not pasta.exists():
            return EstadoMalha(SUMIU if registrada else NAO_GERADA, pasta)
        gravada = caso_disco.ler_registro(pasta)
        inteira = gravada is not None and all((pasta / arquivo).is_file() for arquivo in caso_disco.ARQUIVOS_DA_MALHA)
    except (OSError, ErroRegistro) as erro:
        return EstadoMalha(ILEGIVEL, pasta, motivo=str(erro))
    if not inteira:
        return EstadoMalha(INCOMPLETA, pasta)
    return EstadoMalha(ATUAL if digital.mesma(gravada.impressao, impressao) else DE_OUTRAS, pasta, gravada)


NAO_SIMULADO = "nao_simulado"      # e ATUAL, DE_OUTRAS e ILEGIVEL, como os da malha
SITUACOES_ESCOAMENTO = (NAO_SIMULADO, ATUAL, DE_OUTRAS, ILEGIVEL)


@dataclass(frozen=True)
class EstadoEscoamento:
    situacao: str
    gravado: EscoamentoGravado | None = None
    motivo: str = ""


def ler_escoamento(malha: EstadoMalha, impressao: str) -> EstadoEscoamento:
    """O escoamento da pasta de `malha`; `impressao`: a do escoamento das entradas de agora."""
    if malha.gravada is None:
        return EstadoEscoamento(NAO_SIMULADO)
    try:
        gravado = caso_disco.ler_escoamento(malha.pasta)
    except (OSError, ErroRegistro) as erro:
        return EstadoEscoamento(ILEGIVEL, motivo=str(erro))
    if gravado is None:
        return EstadoEscoamento(NAO_SIMULADO)
    vale = malha.situacao == ATUAL and digital.mesma(gravado.impressao, impressao)
    return EstadoEscoamento(ATUAL if vale else DE_OUTRAS, gravado)


@dataclass(frozen=True)
class EstadoTempo:
    """O do escoamento no tempo: `situacao` é uma de SITUACOES_ESCOAMENTO."""

    situacao: str
    gravado: TempoGravado | None = None
    motivo: str = ""


def ler_tempo(malha: EstadoMalha, escoamento: EstadoEscoamento, impressao: str) -> EstadoTempo:
    """O da pasta de `malha`; `impressao`: a de core/cfd/tempo_disco.impressao com as entradas de agora. Só vale com o permanente de onde partiu."""
    if escoamento.gravado is None:
        return EstadoTempo(NAO_SIMULADO)
    try:
        gravado = tempo_disco.ler(malha.pasta)
    except (OSError, ErroRegistro) as erro:
        return EstadoTempo(ILEGIVEL, motivo=str(erro))
    if gravado is None:
        return EstadoTempo(NAO_SIMULADO)
    vale = (escoamento.situacao == ATUAL and digital.mesma(gravado.impressao, impressao)
            and gravado.escoamento == erosao_disco.do_escoamento(escoamento.gravado))
    return EstadoTempo(ATUAL if vale else DE_OUTRAS, gravado)


NAO_CALCULADA = "nao_calculada"    # e ATUAL, DE_OUTRAS e ILEGIVEL
OUTRA_MEDIDA = "outra_medida"      # os choques valem, e o material ou o disco mudaram: falta medir de novo
SITUACOES_EROSAO = (NAO_CALCULADA, ATUAL, OUTRA_MEDIDA, DE_OUTRAS, ILEGIVEL)


@dataclass(frozen=True)
class EstadoErosao:
    situacao: str
    gravada: ErosaoGravada | None = None
    motivo: str = ""


def ler_erosao(malha: EstadoMalha, escoamento: EstadoEscoamento, choques: str, medida: str, tempo: EstadoTempo | None = None) -> EstadoErosao:
    """`choques` e `medida`: as impressões das entradas de agora; `tempo`: o escoamento no tempo, quando elas o pedem."""
    if escoamento.gravado is None:
        return EstadoErosao(NAO_CALCULADA)
    try:
        gravada = erosao_disco.ler(malha.pasta)
    except (OSError, ErroRegistro) as erro:
        return EstadoErosao(ILEGIVEL, motivo=str(erro))
    if gravada is None:
        return EstadoErosao(NAO_CALCULADA)
    # com o do tempo por fazer, a de antes é de outras entradas: a impressão dela já o diz
    de_quem = erosao_disco.do_escoamento(escoamento.gravado, None if tempo is None else tempo.gravado)
    do_mesmo = escoamento.situacao == ATUAL and (tempo is None or tempo.situacao == ATUAL) and gravada.escoamento == de_quem
    if not do_mesmo or not digital.mesma(gravada.impressao, choques):
        return EstadoErosao(DE_OUTRAS, gravada)
    return EstadoErosao(ATUAL if digital.mesma(gravada.medida, medida) else OUTRA_MEDIDA, gravada)


SITUACOES_RECUO = (NAO_CALCULADA, ATUAL, DE_OUTRAS, ILEGIVEL)


@dataclass(frozen=True)
class EstadoRecuo:
    """O da conta da parede que recua."""

    situacao: str
    gravado: RecuoGravado | None = None
    motivo: str = ""


def ler_recuo(malha: EstadoMalha, erosao: EstadoErosao, impressao: str) -> EstadoRecuo:
    """O da pasta de `malha`; `impressao`: a de core/cfd/recuo.impressao com as entradas de agora."""
    if erosao.gravada is None:
        return EstadoRecuo(NAO_CALCULADA)
    try:
        gravado = recuo_disco.ler(malha.pasta)
    except (OSError, ErroRegistro) as erro:
        return EstadoRecuo(ILEGIVEL, motivo=str(erro))
    if gravado is None:
        return EstadoRecuo(NAO_CALCULADA)
    da_mesma = erosao.situacao == ATUAL and gravado.erosao == (erosao.gravada.criada, erosao.gravada.rodadas)
    vale = da_mesma and digital.mesma(gravado.impressao, impressao)
    return EstadoRecuo(ATUAL if vale else DE_OUTRAS, gravado)
