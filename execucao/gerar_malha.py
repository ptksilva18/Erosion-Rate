"""GERAR A MALHA de um caso, do dicionário à malha conferida:

    1. escrever     a pasta nova e os dicionários (core/cfd/caso_disco.py)
    2. blocos       o gerador de blocos do solver monta as células do desenho de referência
    3. pontos       o programa põe cada ponto no lugar dele; numa malha com uma sonda, que o gerador de blocos não faz, ele grava também as faces, e o
                    passo de antes não existe
    4. verificar    o verificador do solver mede a malha; o programa lê o relatório, compara-o com o que previu e recusa a
                    malha fora dos limites (core/cfd/qualidade.py)
    5. trocar       a malha pronta toma o lugar da anterior (execucao/pastas.py)

Parar no meio, ou uma falha, deixa a malha anterior como estava. Quando um utilitário falha ou a malha é recusada, a pasta ao
lado (o final NOVA) fica com os dicionários e os logs, sem a malha, até a próxima geração.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from threading import Event

from core.cfd import caso_disco, projeto_malha, qualidade
from core.cfd.caso_disco import MalhaGravada
from core.cfd.malha_bloco import Malha
from core.cfd.qualidade import ErroRelatorio
from core.dnv.avisos import ErroEntrada
from execucao import pastas
from execucao.ambiente import Instalacao
from execucao.erros import ErroExecucao, Parado
from execucao.processo import rodar

ESCREVER, BLOCOS, PONTOS, VERIFICAR, TROCAR = "escrever", "blocos", "pontos", "verificar", "trocar"
PASSOS = (ESCREVER, BLOCOS, PONTOS, VERIFICAR, TROCAR)


@dataclass(frozen=True)
class Gerada:
    malha: MalhaGravada
    pasta: Path
    guardada: Path | None      # onde ficou a pasta anterior, quando ela tinha arquivos que não são do programa


def gerar(malha: Malha, instalacao: Instalacao, destino: Path, ao_passo: Callable[[str], None], parar: Event) -> Gerada:
    """A malha em `destino`. ErroEntrada (ou ErroExecucao) com o motivo da falha; Parado quando `parar` é ligado no meio."""
    if instalacao.bits_indice == 32 and not projeto_malha.cabe_em_32_bits(malha.n_celulas):
        raise ErroExecucao("erro.cfd.indices_32", n=malha.n_celulas / 1.0e6)
    try:
        return _gerar(malha, instalacao, destino, ao_passo, parar)
    except Parado:
        pastas.descartar(destino)
        raise
    except ErroEntrada:
        pastas.deixar_so_os_logs(destino)
        raise
    except OSError as erro:                          # o disco cheio, a pasta sem permissão, um arquivo aberto
        pastas.descartar(destino)
        raise ErroExecucao("erro.cfd.disco", pasta=str(destino), motivo=str(erro)) from erro
    except MemoryError as erro:
        pastas.descartar(destino)
        raise ErroExecucao("erro.cfd.memoria", n=malha.n_celulas / 1.0e6) from erro


def _gerar(malha: Malha, instalacao: Instalacao, destino: Path, ao_passo: Callable[[str], None], parar: Event) -> Gerada:
    def passo(nome: str) -> None:
        if parar.is_set():
            raise Parado
        ao_passo(nome)

    passo(ESCREVER)
    nova = pastas.abrir_nova(destino)
    caso_disco.escrever_sistema(nova, malha)
    if malha.em_blocos:
        passo(BLOCOS)
        rodar(instalacao, nova, "blockMesh", "-dict", caso_disco.REFERENCIA, parar=parar)
        passo(PONTOS)
        try:
            caso_disco.por_os_pontos(nova, malha)
        except ValueError as erro:                   # ErroFormato é um ValueError
            raise ErroExecucao("erro.cfd.arquivo_do_solver", arquivo=caso_disco.PONTOS, motivo=str(erro)) from erro
    else:
        passo(PONTOS)
        caso_disco.escrever_a_malha(nova, malha)
    passo(VERIFICAR)
    texto = rodar(instalacao, nova, "checkMesh", parar=parar)
    try:
        relatorio = qualidade.ler(texto)
    except ErroRelatorio as erro:
        raise ErroExecucao("erro.cfd.arquivo_do_solver", arquivo="log.checkMesh", motivo=str(erro)) from erro
    qualidade.conferir(relatorio, celulas=malha.n_celulas, pontos=malha.n_pontos, paredes=malha.n_faces_parede,
                       volume=malha.volume())
    passo(TROCAR)
    agora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    gravada = MalhaGravada(malha.impressao(), instalacao.nome, agora, relatorio)
    caso_disco.escrever_registro(nova, gravada)
    return Gerada(gravada, destino, pastas.trocar(destino))
