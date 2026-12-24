"""LANÇAR A AREIA no escoamento calculado e medir a erosão, rodada por rodada:

    1. semear          o que o grão encontra em cada ponto do escoamento gravado (core/cfd/meio_do_grao.py)
    2. lancar          os grãos partem (core/cfd/injecao_areia.py) e andam até sair, em vários processos (execucao/levar_graos.py)
    3. medir_erosao    os choques guardados e medidos (core/cfd/resultado_areia.py)
    (de novo de 2)     até o pico assentar (core/cfd/estudo_particulas.py) ou até `rodadas`: cada rodada continua a sequência das partículas de
                       onde a anterior parou, e a medida é a de todas juntas
    4. caminhos        as trajetórias de algumas, para o desenho

A conta é do programa: o solver só fez a malha e o escoamento, e aqui ele não roda. Os nomes dos passos são só dela: numa barra de estado o nome
do passo diz de que trabalho ele é (gui/tipos/linhas_malha.passos_do_trabalho).

PARAR. Uma rodada parada no meio não serve: faltam os choques dos grãos que ainda não partiram e os dos que estavam no caminho. Perde-se só ela.

CONTINUAR. Com as mesmas entradas e o mesmo escoamento, as rodadas gravadas valem: rodar de novo mede com o material e o disco de agora e, se o
pico não assentou, lança outras, até `rodadas` a mais. Uma conta que já assentou só se mede de novo, sem lançar grãos. As trajetórias são para
ver: uma falha nelas não desfaz a erosão, que já está no disco.
"""
from __future__ import annotations

import time
from collections.abc import Callable
from contextlib import suppress
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from threading import Event

import numpy as np

from core.cfd import dicionario, disco_erosao, erosao_disco, escrita_escoamento, estudo_particulas, faces_parede, impactos, lancamento
from core.cfd import meio_do_grao, ordem_celulas, resultado_areia, superficie, trajetorias
from core.cfd import campos as dos_campos
from core.cfd.caso_disco import INTERROMPIDO, PAROU, EscoamentoGravado, ErroRegistro
from core.cfd.caso_escoamento import LAMINAR
from core.cfd.contorno import K, NU_T, OMEGA, VELOCIDADE
from core.cfd.dominio import ResultadoCFD
from core.cfd.erosao_disco import ASSENTOU, ESGOTOU, ErosaoGravada
from core.cfd.estudo_malha import EstudoMalha
from core.cfd.impactos import Levados
from core.cfd.injecao_areia import Graos
from core.cfd.malha_bloco import PAREDE, PAREDE_ALVO
from core.cfd.meio_do_grao import Meio
from core.cfd.resultado_areia import MapaErosao, NumerosDaErosao
from core.cfd.superficie import Superficie
from core.dnv.avisos import ErroEntrada
from execucao import estado, levar_graos, pastas
from execucao.erros import ErroExecucao, Parado

SEMEAR, LANCAR, MEDIR, CAMINHOS = "semear", "lancar", "medir_erosao", "caminhos"
PASSOS = (SEMEAR, LANCAR, MEDIR, CAMINHOS)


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


@dataclass(frozen=True)
class _MeioPronto:
    pasta: Path                           # a dos processos (execucao/levar_graos.py)
    velocidade: np.ndarray                # a do fluido em cada célula, na ordem do solver
    lugares: ordem_celulas.Lugares


@dataclass
class _Corrida:
    """O que as etapas de uma conta dividem."""

    pedido: Pedido
    caso: Path
    avisar: Callable[[Aviso], None]
    parar: Event
    escoamento: EscoamentoGravado
    parede: Superficie
    area: np.ndarray                      # a do disco em volta de cada face
    partes: list[Levados] = field(default_factory=list)      # as rodadas
    lancadas: int = 0
    dentro: int = 0
    estudo: EstudoMalha | None = None     # o que já estava no registro continua lá: ele traz de que análise é
    meio: _MeioPronto | None = None       # o que os processos leem já está no disco

    @property
    def res(self) -> ResultadoCFD:
        return self.pedido.conta

    def passo(self, nome: str) -> None:
        if self.parar.is_set():
            raise Parado
        self.avisar(nome)

    def registro(self, fim: str, numeros: NumerosDaErosao | None) -> ErosaoGravada:
        res = self.res
        return ErosaoGravada(erosao_disco.do_escoamento(self.escoamento), lancamento.impressao(res), resultado_areia.impressao(res),
                             self.escoamento.solver, datetime.now(timezone.utc).isoformat(timespec="seconds"), fim, len(self.partes),
                             self.lancadas, self.dentro, res.entradas.areia.erro_pct, numeros, self.estudo)

    def guardar(self, fim: str, numeros: NumerosDaErosao, mapa: MapaErosao) -> ErosaoGravada:
        resultado_areia.gravar(self.caso / erosao_disco.PASTA / erosao_disco.MAPA, mapa)
        gravada = self.registro(fim, numeros)
        erosao_disco.escrever(self.caso, gravada)
        return gravada


def erodir(pedido: Pedido, caso: Path, avisar: Callable[[Aviso], None], parar: Event) -> Erodida:
    """A erosão da análise, no escoamento gravado em `caso`. `avisar` recebe o nome de cada passo e um Andamento a cada leitura. ErroEntrada com
    o motivo da falha; Parado quando `parar` é ligado antes de haver uma rodada inteira."""
    try:
        c = _abrir(pedido, caso, avisar, parar)
        try:
            return _correr(c)
        finally:
            with suppress(OSError):                             # o que não sair agora sai no começo da conta seguinte
                pastas.apagar_conta_da_areia(caso)
    except (OSError, ErroRegistro) as erro:
        raise ErroExecucao("erro.cfd.disco", pasta=str(caso), motivo=str(erro)) from erro
    except MemoryError as erro:
        raise ErroExecucao("erro.cfd.memoria", n=pedido.conta.malha.n_celulas / 1.0e6) from erro


def _abrir(pedido: Pedido, caso: Path, avisar: Callable[[Aviso], None], parar: Event) -> _Corrida:
    res = pedido.conta
    malha = estado.ler(caso, True, res.malha.impressao())
    lido = estado.ler_escoamento(malha, escrita_escoamento.impressao(res))
    if lido.situacao != estado.ATUAL or lido.gravado.numeros is None:
        raise ErroExecucao("erro.cfd.sem_escoamento")
    avisar(SEMEAR)
    parede = superficie.da_malha(res.malha)
    c = _Corrida(pedido, caso, avisar, parar, lido.gravado, parede,
                 disco_erosao.areas(parede, parede.centros, resultado_areia.raio_do_disco(res)))
    _aproveitar(c)
    return c


def ler_meio(res: ResultadoCFD, caso: Path, iteracao: int, parede: Superficie, lugares: ordem_celulas.Lugares) -> tuple[Meio, np.ndarray]:
    """(o que o grão encontra no escoamento gravado, a velocidade do fluido em cada célula, na ordem do solver). ErroEntrada quando o grão não cabe
    na malha."""
    da_malha, gravados = caso / "constant/polyMesh", caso / str(iteracao)
    try:
        lidos = {nome: dos_campos.ler(gravados / nome) for nome in (VELOCIDADE, *((K, OMEGA, NU_T) if res.fluido.modelo != LAMINAR else ()))}
        nu_w = np.zeros(len(parede))
        if NU_T in lidos:
            dono, contorno = dicionario.ler_rotulos(da_malha / "owner"), dicionario.ler_contorno(da_malha / "boundary")
            do_solver = parede.do_solver(faces_parede.localizar(res.malha, lugares, dono, contorno), contorno, len(dono))
            for regiao in (PAREDE, PAREDE_ALVO):
                na_parede = lidos[NU_T].paredes[regiao]
                if na_parede is None:
                    raise ValueError(f"{NU_T}: {regiao}")
                nu_w[do_solver[contorno[regiao]["startFace"]:][:contorno[regiao]["nFaces"]]] = na_parede
        velocidade = lidos[VELOCIDADE].dentro
        meio = meio_do_grao.montar(res.malha, lugares, parede, velocidade, {nome: lidos[nome].dentro for nome in (K, OMEGA) if nome in lidos},
                                   nu_w, res.fluido.nu, res.caso.d_p_um * 0.5e-6, lancamento.maior_raio(res))
    except ErroEntrada:
        raise
    except (ValueError, IndexError, KeyError) as erro:          # ErroFormato é um ValueError
        raise ErroExecucao("erro.cfd.arquivo_do_solver", arquivo=str(iteracao), motivo=str(erro)) from erro
    return meio, velocidade


def _aproveitar(c: _Corrida) -> None:
    """As rodadas do disco que ainda valem; as outras saem."""
    try:
        antes = erosao_disco.ler(c.caso)
    except ErroRegistro:
        antes = None
    if antes is not None and antes.escoamento == erosao_disco.do_escoamento(c.escoamento):
        c.estudo = antes.estudo
        if not c.pedido.do_zero and antes.impressao == lancamento.impressao(c.res):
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
def _meio(c: _Corrida) -> _MeioPronto:
    """O que os processos leem, escrito uma vez para todas as rodadas."""
    if c.meio is None:
        pastas.apagar_conta_da_areia(c.caso)                    # a de uma conta que caiu no meio
        lugares = ordem_celulas.lugares(c.res.malha)
        meio, velocidade = ler_meio(c.res, c.caso, c.escoamento.iteracao, c.parede, lugares)
        pasta = c.caso / erosao_disco.PASTA_DA_CONTA
        levar_graos.preparar(pasta, meio, lancamento.fisica(c.res))
        c.meio = _MeioPronto(pasta, velocidade, lugares)
    return c.meio


def _graos(c: _Corrida, primeiro: int, n: int) -> tuple[Path, Graos]:
    pronto = _meio(c)
    try:
        return pronto.pasta, lancamento.graos(c.res, pronto.velocidade, pronto.lugares, primeiro, n)
    except ValueError as erro:
        raise ErroExecucao("erro.cfd.arquivo_do_solver", arquivo=VELOCIDADE, motivo=str(erro)) from erro


def _rodada(c: _Corrida, ultima: int, antes: NumerosDaErosao | None) -> None:
    """Lança as partículas de uma rodada e guarda os choques delas."""
    c.passo(SEMEAR)
    n = c.res.entradas.areia.particulas
    pasta, graos = _graos(c, c.lancadas + 1, n)
    c.passo(LANCAR)
    comeco = time.monotonic()
    lidos, dentro = levar_graos.levar(pasta, graos, c.pedido.processos, lambda partiram, acabaram: c.avisar(
        Andamento(len(c.partes) + 1, ultima, partiram, acabaram, n, time.monotonic() - comeco, antes)), c.parar)
    c.avisar(MEDIR)
    (c.caso / erosao_disco.PASTA).mkdir(exist_ok=True)
    impactos.gravar(erosao_disco.choques(c.caso, len(c.partes) + 1), lidos)
    c.partes.append(lidos)
    c.lancadas, c.dentro = c.lancadas + n, c.dentro + dentro


def _caminhos(c: _Corrida) -> None:
    arquivo = c.caso / erosao_disco.PASTA / erosao_disco.TRAJETORIAS
    if arquivo.is_file():
        return
    c.passo(CAMINHOS)
    pasta, graos = _graos(c, 1, trajetorias.QUANTAS)
    novo = arquivo.with_name(arquivo.name + ".new")
    trajetorias.gravar(novo, levar_graos.acompanhar(pasta, graos, c.res.caso.d, c.parar))
    novo.replace(arquivo)
