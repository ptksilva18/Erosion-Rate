"""EM QUE PÉ ESTÃO A MALHA E O ESCOAMENTO de uma análise no disco, comparados com os que as entradas de agora dão.

Quem decide é a impressão digital (core/cfd/malha_bloco.Malha.impressao) gravada no registro da pasta: uma malha gerada com
outras entradas continua lá, inteira, mas não é a desta análise como ela está, e a tela diz isso. O escoamento tem a dele
(core/cfd/escrita_escoamento.py), e só vale com a malha que vale.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from core.cfd import caso_disco
from core.cfd.caso_disco import EscoamentoGravado, ErroRegistro, MalhaGravada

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
    return EstadoMalha(ATUAL if gravada.impressao == impressao else DE_OUTRAS, pasta, gravada)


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
    vale = malha.situacao == ATUAL and gravado.impressao == impressao
    return EstadoEscoamento(ATUAL if vale else DE_OUTRAS, gravado)
