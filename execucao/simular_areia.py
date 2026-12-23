"""LANÇAR A AREIA no escoamento calculado e medir a erosão, rodada por rodada:

    1. semear          de onde cada partícula parte (core/cfd/injecao_areia.py)
    2. dividir_areia   a malha entre os processos, em paralelo
    3. lancar          o solver leva as partículas, olhado enquanto corre
    4. medir_erosao    os choques lidos, guardados e medidos (core/cfd/resultado_areia.py)
    (de novo de 1)     até o pico assentar (core/cfd/estudo_particulas.py) ou até `rodadas`: cada rodada continua a sequência das partículas de
                       onde a anterior parou, e a medida é a de todas juntas
    5. caminhos        as trajetórias de algumas, para o desenho

Os nomes dos passos são só dela: numa barra de estado o nome do passo diz de que trabalho ele é (gui/tipos/linhas_malha.passos_do_trabalho).

A RODADA ACABA quando no máximo DENTRO_MAXIMO das partículas ainda estão dentro: o programa vê isso no que o solver escreve e o manda gravar
e acabar, com um arquivo na pasta dele. Uma rodada parada no meio não serve, mesmo com os choques que o solver já gravou: faltam os das
partículas que ainda não partiram e os das que estavam no caminho. Perde-se só ela.

CONTINUAR. Com as mesmas entradas e o mesmo escoamento, as rodadas gravadas valem: rodar de novo mede com o material e o disco de agora e, se o
pico não assentou, lança outras, até `rodadas` a mais. Uma conta que já assentou só se mede de novo, sem o solver. As trajetórias são para ver:
uma falha nelas não desfaz a erosão, que já está no disco.
"""
from __future__ import annotations

import re
import time
from collections.abc import Callable
from contextlib import suppress
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from threading import Event

import numpy as np

from core.cfd import dicionario, disco_erosao, erosao_disco, escrita_areia, escrita_escoamento, estudo_particulas, faces_parede, fluido_do_grao
from core.cfd import impactos, injecao_areia, numerica, ordem_celulas, resultado_areia, superficie, trajetorias
from core.cfd import campos as dos_campos
from core.cfd.caso_disco import INTERROMPIDO, PAROU, EscoamentoGravado, ErroRegistro
from core.cfd.caso_escoamento import LAMINAR
from core.cfd.contorno import K, NU_T, OMEGA, VELOCIDADE
from core.cfd.dominio import ResultadoCFD
from core.cfd.erosao_disco import ASSENTOU, ESGOTOU, ErosaoGravada
from core.cfd.estudo_malha import EstudoMalha
from core.cfd.fluido_do_grao import Visto
from core.cfd.impactos import Impactos
from core.cfd.injecao_areia import Partida
from core.cfd.malha_bloco import PAREDE, PAREDE_ALVO
from core.cfd.monitores import PARAR
from core.cfd.resultado_areia import DENTRO_MAXIMO, MapaErosao, NumerosDaErosao
from core.cfd.superficie import Superficie
from core.dnv.avisos import ErroEntrada
from execucao import estado, pastas
from execucao.ambiente import Instalacao
from execucao.erros import ErroExecucao, Parado
from execucao.processo import JUNTOS, aberto, exigir_sucesso, rodar

SEMEAR, DIVIDIR, LANCAR, MEDIR, CAMINHOS = "semear", "dividir_areia", "lancar", "medir_erosao", "caminhos"
PASSOS = (SEMEAR, DIVIDIR, LANCAR, MEDIR, CAMINHOS)
LEITURA = 0.5                  # de quanto em quanto tempo se lê o que o solver escreve [s]


@dataclass(frozen=True)
class Pedido:
    conta: ResultadoCFD
    processos: int
    do_zero: bool              # não aproveitar as rodadas gravadas


@dataclass(frozen=True)
class Andamento:
    """O que a tela mostra enquanto as partículas correm."""

    rodada: int                # contada de 1, com as que já estavam no disco
    ultima: int                # a em que a conta acaba, se o pico não assentar antes
    lancadas: int              # as desta rodada que já partiram
    fora: int                  # as que já saíram
    total: int                 # as da rodada
    segundos: float            # desde que a rodada começou
    numeros: NumerosDaErosao | None      # os das rodadas de antes


Aviso = str | Andamento


@dataclass(frozen=True)
class Erodida:
    gravada: ErosaoGravada
    mapa: MapaErosao


@dataclass
class _Corrida:
    """O que as etapas de uma conta dividem."""

    pedido: Pedido
    instalacao: Instalacao
    caso: Path
    avisar: Callable[[Aviso], None]
    parar: Event
    escoamento: EscoamentoGravado
    lugares: ordem_celulas.Lugares
    parede: Superficie
    do_solver: np.ndarray                 # o lugar na parede de cada face da malha gravada
    da_regiao: dict[str, np.ndarray]      # as faces de cada parede do solver, na ordem dele
    fluido: Visto                         # o que o centro do grão encontra
    area: np.ndarray                      # a do disco em volta de cada face
    partes: list[Impactos] = field(default_factory=list)
    lancadas: int = 0
    dentro: int = 0
    estudo: EstudoMalha | None = None     # o que já estava no registro continua lá: ele traz de que análise é

    @property
    def res(self) -> ResultadoCFD:
        return self.pedido.conta

    def passo(self, nome: str) -> None:
        if self.parar.is_set():
            raise Parado
        self.avisar(nome)

    def registro(self, fim: str, numeros: NumerosDaErosao | None) -> ErosaoGravada:
        res = self.res
        return ErosaoGravada(erosao_disco.do_escoamento(self.escoamento), escrita_areia.impressao(res), resultado_areia.impressao(res),
                             self.instalacao.nome, datetime.now(timezone.utc).isoformat(timespec="seconds"), fim, len(self.partes),
                             self.lancadas, self.dentro, res.entradas.areia.erro_pct, numeros, self.estudo)

    def guardar(self, fim: str, numeros: NumerosDaErosao, mapa: MapaErosao) -> ErosaoGravada:
        resultado_areia.gravar(self.caso / erosao_disco.PASTA / erosao_disco.MAPA, mapa)
        gravada = self.registro(fim, numeros)
        erosao_disco.escrever(self.caso, gravada)
        return gravada


def erodir(pedido: Pedido, instalacao: Instalacao, caso: Path, avisar: Callable[[Aviso], None], parar: Event) -> Erodida:
    """A erosão da análise, no escoamento gravado em `caso`. `avisar` recebe o nome de cada passo e um Andamento a cada leitura. ErroEntrada com
    o motivo da falha; Parado quando `parar` é ligado antes de haver uma rodada inteira."""
    try:
        c = _abrir(pedido, instalacao, caso, avisar, parar)
        try:
            return _correr(c)
        finally:
            with suppress(OSError):                             # o que não sair agora sai no começo da conta seguinte
                pastas.fechar_solver_da_areia(caso)
    except ErroExecucao as erro:
        if "log" in erro.params:                                # o do solver foi para junto dos outros do caso
            erro.params["log"] = str(caso / Path(erro.params["log"]).name)
        raise
    except (OSError, ErroRegistro) as erro:
        raise ErroExecucao("erro.cfd.disco", pasta=str(caso), motivo=str(erro)) from erro
    except MemoryError as erro:
        raise ErroExecucao("erro.cfd.memoria", n=pedido.conta.malha.n_celulas / 1.0e6) from erro


def _abrir(pedido: Pedido, instalacao: Instalacao, caso: Path, avisar: Callable[[Aviso], None], parar: Event) -> _Corrida:
    res = pedido.conta
    malha = estado.ler(caso, True, res.malha.impressao())
    lido = estado.ler_escoamento(malha, escrita_escoamento.impressao(res))
    if lido.situacao != estado.ATUAL or lido.gravado.numeros is None:
        raise ErroExecucao("erro.cfd.sem_escoamento")
    avisar(SEMEAR)
    da_malha, lugares = caso / "constant/polyMesh", ordem_celulas.lugares(res.malha)
    parede = superficie.da_malha(res.malha)
    try:
        dono, contorno = dicionario.ler_rotulos(da_malha / "owner"), dicionario.ler_contorno(da_malha / "boundary")
        do_solver = parede.do_solver(faces_parede.localizar(res.malha, lugares, dono, contorno), contorno, len(dono))
        da_regiao = {regiao: do_solver[contorno[regiao]["startFace"]:][:contorno[regiao]["nFaces"]] for regiao in (PAREDE, PAREDE_ALVO)}
        fluido = ler_fluido(res, caso / str(lido.gravado.iteracao), lugares, parede, da_regiao)
    except ErroEntrada:                                         # o grão não cabe nesta malha
        raise
    except (ValueError, IndexError, KeyError) as erro:          # ErroFormato é um ValueError
        raise ErroExecucao("erro.cfd.arquivo_do_solver", arquivo=str(lido.gravado.iteracao), motivo=str(erro)) from erro
    c = _Corrida(pedido, instalacao, caso, avisar, parar, lido.gravado, lugares, parede, do_solver, da_regiao, fluido,
                 disco_erosao.areas(parede, parede.centros, resultado_areia.raio_do_disco(res)))
    _aproveitar(c)
    return c


def ler_fluido(res: ResultadoCFD, iteracao: Path, lugares: ordem_celulas.Lugares, parede: Superficie,
               da_regiao: dict[str, np.ndarray]) -> Visto:
    """O que o centro do grão encontra no escoamento gravado em `iteracao`. `da_regiao`: as faces de cada parede do solver, na ordem dele."""
    lidos = {nome: dos_campos.ler(iteracao / nome) for nome in (VELOCIDADE, *((K, OMEGA, NU_T) if res.fluido.modelo != LAMINAR else ()))}
    nu_w = np.zeros(len(parede))
    if NU_T in lidos:
        for regiao, quais in da_regiao.items():
            na_parede = lidos[NU_T].paredes[regiao]
            if na_parede is None:
                raise ValueError(f"{NU_T}: {regiao}")
            nu_w[quais] = na_parede
    turbulencia = {nome: lidos[nome].dentro for nome in (K, OMEGA) if nome in lidos}
    return fluido_do_grao.ver(res.malha, lugares, parede, lidos[VELOCIDADE].dentro, turbulencia, nu_w, res.fluido.nu, res.caso.d_p_um * 0.5e-6)


def _aproveitar(c: _Corrida) -> None:
    """As rodadas do disco que ainda valem; as outras saem."""
    try:
        antes = erosao_disco.ler(c.caso)
    except ErroRegistro:
        antes = None
    if antes is not None and antes.escoamento == erosao_disco.do_escoamento(c.escoamento):
        c.estudo = antes.estudo
        if not c.pedido.do_zero and antes.impressao == escrita_areia.impressao(c.res):
            try:
                c.partes = [impactos.ler(erosao_disco.choques(c.caso, k)) for k in range(1, antes.rodadas + 1)]
                c.lancadas, c.dentro = antes.lancadas, antes.dentro
                return
            except (OSError, dicionario.ErroFormato):           # uma rodada que sumiu leva as outras: a sequência ficaria com um buraco
                c.partes = []
    pastas.apagar_erosao(c.caso)


def _correr(c: _Corrida) -> Erodida:
    areia = c.res.entradas.areia
    numeros = mapa = None
    if c.partes:
        c.avisar(MEDIR)
        numeros, mapa = _medir(c)
    ultima = len(c.partes) + (0 if numeros is not None and estudo_particulas.assentou(numeros.estudo, areia.erro_pct) else areia.rodadas)
    parou = False
    while len(c.partes) < ultima:
        erosao_disco.escrever(c.caso, c.registro(INTERROMPIDO, None))
        try:
            _rodada(c, ultima, numeros)
        except (Parado, ErroEntrada, OSError, MemoryError) as erro:
            if not c.partes:
                pastas.fechar_solver_da_areia(c.caso)           # o log fica: ele diz por que parou
                pastas.apagar_erosao(c.caso)
                raise
            if not isinstance(erro, Parado):                    # as rodadas de antes valem
                with suppress(OSError):
                    c.guardar(PAROU, numeros, mapa)
                raise
            parou = True
            break
        numeros, mapa = _medir(c)
        if estudo_particulas.assentou(numeros.estudo, areia.erro_pct):
            break
    assentou = estudo_particulas.assentou(numeros.estudo, areia.erro_pct)
    gravada = c.guardar(PAROU if parou else ASSENTOU if assentou else ESGOTOU, numeros, mapa)
    with suppress(Parado, ErroEntrada, OSError, MemoryError):
        _caminhos(c)
    return Erodida(gravada, mapa)


def _medir(c: _Corrida) -> tuple[NumerosDaErosao, MapaErosao]:
    return resultado_areia.medir(c.res, c.parede, c.area, impactos.juntar(c.partes), c.lancadas, c.dentro)


# ---- uma rodada ----------------------------------------------------------------------------------------------------------------------------
def _partir(c: _Corrida, primeira: int, n: int) -> Partida:
    try:
        entrada = escrita_areia.velocidade_na_entrada(c.res, c.fluido.velocidade, c.lugares)
        return injecao_areia.partir(c.res.malha, entrada, primeira, n, c.res.caso.d_p_um * 1.0e-6, c.res.entradas.areia.espalhamento)
    except ValueError as erro:
        raise ErroExecucao("erro.cfd.arquivo_do_solver", arquivo=VELOCIDADE, motivo=str(erro)) from erro


def _abrir_solver(c: _Corrida) -> Path:
    pasta = pastas.abrir_solver_da_areia(c.caso, c.escoamento.iteracao)
    escrita_areia.escrever_fluido(pasta, c.fluido, c.da_regiao)
    return pasta


def _rodada(c: _Corrida, ultima: int, antes: NumerosDaErosao | None) -> None:
    """Lança as partículas de uma rodada e guarda os choques delas."""
    c.passo(SEMEAR)
    n = c.res.entradas.areia.particulas
    partida, pasta = _partir(c, c.lancadas + 1, n), _abrir_solver(c)
    processos = c.pedido.processos
    escrita_areia.escrever(pasta, c.res, partida, c.lugares, processos)
    dos_processos = None
    if processos > 1:
        c.passo(DIVIDIR)
        rodar(c.instalacao, pasta, numerica.DECOMPOE, "-time", "0", "-force", *JUNTOS, parar=c.parar)
    c.passo(LANCAR)
    dentro = _lancar(c, pasta, processos, n, lambda lancadas, fora, segundos: c.avisar(
        Andamento(len(c.partes) + 1, ultima, lancadas, fora, n, segundos, antes)))
    c.avisar(MEDIR)
    try:
        if processos > 1:
            # um só processo grava num arquivo com o nome de sempre; vários, num bloco por processo
            lista = next(iter(sorted(pasta.glob(f"processors{processos}*/constant/polyMesh/faceProcAddressing"))), None)
            if lista is None:
                raise ErroExecucao("erro.cfd.arquivo_do_solver", arquivo="faceProcAddressing", motivo="")
            dos_processos = dicionario.ler_rotulos_dos_processos(lista)
        arquivos = sorted((pasta / "postProcessing").glob(f"lagrangian/{trajetorias.NUVEM}/{escrita_areia.CHOQUES}/*/*.dat"))
        if not arquivos:
            raise ErroExecucao("erro.cfd.arquivo_do_solver", arquivo=escrita_areia.CHOQUES, motivo="")
        lidos = impactos.ler_do_solver(arquivos, c.do_solver, dos_processos, c.lancadas + 1, partida.diametro)
    except ValueError as erro:
        raise ErroExecucao("erro.cfd.arquivo_do_solver", arquivo=escrita_areia.CHOQUES, motivo=str(erro)) from erro
    (c.caso / erosao_disco.PASTA).mkdir(exist_ok=True)
    impactos.gravar(erosao_disco.choques(c.caso, len(c.partes) + 1), lidos)
    c.partes.append(lidos)
    c.lancadas, c.dentro = c.lancadas + n, c.dentro + dentro


_DENTRO = re.compile(rb"Current number of parcels\s*=\s*(\d+)")
_LANCADAS = re.compile(rb"parcels added\s*=\s*(\d+)")


class _Leitura:
    """O que o solver já escreveu das partículas, lido aos poucos: as que ele lançou e as que estão dentro no último passo inteiro."""

    def __init__(self, log: Path) -> None:
        self.log, self.lido, self.resto = log, 0, b""
        self.lancadas, self.dentro = 0, 0
        self._no_passo = [0, 0]                                 # as do passo que ele está escrevendo

    def ler(self) -> None:
        with self.log.open("rb") as arquivo:
            arquivo.seek(self.lido)
            novo = arquivo.read()
        self.lido += len(novo)
        linhas = (self.resto + novo).split(b"\n")
        self.resto = linhas.pop()                               # a que ele ainda está escrevendo
        for linha in linhas:
            if (achado := _DENTRO.search(linha)) is not None:   # uma vez por passo, no começo do que ele diz da nuvem
                self.fechar_o_passo()
                self._no_passo = [0, int(achado.group(1))]
            elif (achado := _LANCADAS.search(linha)) is not None:       # depois dela, uma por leva: quantas ela já lançou
                self._no_passo[0] += int(achado.group(1))

    def fechar_o_passo(self) -> None:
        self.lancadas, self.dentro = self._no_passo


def _lancar(c: _Corrida, pasta: Path, processos: int, n: int, contar: Callable[[int, int, float], None]) -> int:
    """Quantas partículas ficaram dentro."""
    acabar, comeco = pasta / PARAR, time.monotonic()
    leitura = _Leitura(pasta / f"log.{escrita_areia.SOLVER}")
    with aberto(c.instalacao, pasta, escrita_areia.SOLVER, *JUNTOS, n=processos) as solver:
        while (codigo := solver.esperar(LEITURA)) is None:
            if c.parar.is_set():
                raise Parado                                    # encerrado na saída do «with»
            leitura.ler()
            if leitura.lancadas >= n and leitura.dentro <= DENTRO_MAXIMO * n and not acabar.exists():
                acabar.touch()
            contar(leitura.lancadas, max(leitura.lancadas - leitura.dentro, 0), time.monotonic() - comeco)
    exigir_sucesso(pasta, escrita_areia.SOLVER, codigo)
    leitura.ler()
    leitura.fechar_o_passo()
    if leitura.lancadas != n:                                   # uma partícula que o solver não achou em que célula pôr
        raise ErroExecucao("erro.cfd.particulas_perdidas", n=n - leitura.lancadas)
    return leitura.dentro


# ---- os caminhos ---------------------------------------------------------------------------------------------------------------------------
def _caminhos(c: _Corrida) -> None:
    arquivo = c.caso / erosao_disco.PASTA / erosao_disco.TRAJETORIAS
    if arquivo.is_file():
        return
    c.passo(CAMINHOS)
    partida, pasta = _partir(c, 1, trajetorias.QUANTAS), _abrir_solver(c)
    escrita_areia.escrever(pasta, c.res, partida, c.lugares, 1, caminhos=True)
    _lancar(c, pasta, 1, trajetorias.QUANTAS, lambda *_quantas: None)
    tempos = [p for p in pasta.iterdir() if (p / "lagrangian").is_dir()]
    if len(tempos) == 1:
        novo = arquivo.with_name(arquivo.name + ".new")
        trajetorias.gravar(novo, trajetorias.ler_do_solver(tempos[0], partida, c.res.caso.d))
        novo.replace(arquivo)
