"""SIMULAR O ESCOAMENTO NO TEMPO, a partir do permanente que está gravado no caso:

    1. preparar_tempo    a pasta da conta (core/cfd/tempo_disco.py), com a malha do caso e os campos de partida
    2. dividir_tempo     as células entre os processos, em paralelo
    3. resolver_tempo    os passos no tempo, olhados enquanto correm
    4. juntar_tempo      os quadros da janela, dos processos num só
    5. medir_tempo       as médias e os erros delas, e a energia do fluido em cada instante da janela (core/cfd/energia.py)

QUEM DIZ QUANDO PARAR é o programa (core/cfd/assentou_no_tempo.py), que lê os monitores enquanto o solver anda. O solver grava um quadro de `quadro` em
`quadro` e vai apagando os mais velhos: no disco ficam sempre os da janela e mais uns poucos. A janela em que a areia anda são os últimos quadros
até o instante em que as médias assentaram.

PARAR E CONTINUAR. Parar manda o solver acabar no passo em que está; o que vale é o último quadro inteiro. Continuar parte dele, também com outro
número de processos, outra janela ou outro erro pedido, e as médias contam com tudo desde o começo. Uma queda no meio também continua, do último quadro
que se deixar juntar.
"""
from __future__ import annotations

import shutil
import time
from collections.abc import Callable
from contextlib import suppress
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from threading import Event

import numpy as np

from core.cfd import assentou_no_tempo, contorno, decomposicao, digital, energia, erosao_disco, escrita_escoamento, escrita_tempo, numerica
from core.cfd import numerica_compressivel, numerica_compressivel_no_tempo, numerica_no_tempo, ordem_celulas, tempo_disco
from core.cfd.assentou_no_tempo import NoTempo
from core.cfd.caso_disco import INTERROMPIDO, PAROU, EscoamentoGravado, ErroRegistro
from core.cfd.dicionario import ErroFormato
from core.cfd.dominio import ResultadoCFD
from core.cfd.monitores import P_ENTRADA, TENSAO, TENSAO_PAREDE, Historico, Leitura
from core.cfd.tempo_disco import ASSENTOU, ESGOTOU, MediaGravada, NumerosNoTempo, TempoGravado
from core.dnv.avisos import ErroEntrada
from execucao import corrida_solver, estado, pastas
from execucao.ambiente import Instalacao
from execucao.erros import Divergiu, ErroExecucao, Parado
from execucao.processo import JUNTOS, aberto, exigir_sucesso, rodar

PREPARAR, DIVIDIR, RESOLVER, JUNTAR, MEDIR = PASSOS = ("preparar_tempo", "dividir_tempo", "resolver_tempo", "juntar_tempo", "medir_tempo")
DOS_GRAOS = (*contorno.CLASSES, TENSAO_PAREDE)        # os campos que se juntam em cada quadro da janela; do último, todos, para uma continuação


@dataclass(frozen=True)
class Pedido:
    conta: ResultadoCFD
    processos: int
    do_zero: bool                     # não continuar o que está gravado


@dataclass(frozen=True)
class Andamento:
    """O que a tela mostra enquanto o solver roda. Os tempos em D/U."""

    agora: float
    ultimo: float                     # o em que a corrida acaba, se as médias não assentarem antes
    historico: Historico
    conta: NoTempo | None
    segundos: float | None            # os de relógio de cada D/U; None enquanto não se sabe


Aviso = str | Andamento


@dataclass
class _Corrida:
    pedido: Pedido
    instalacao: Instalacao
    caso: Path
    avisar: Callable[[Aviso], None]
    parar: Event
    permanente: EscoamentoGravado

    @property
    def res(self) -> ResultadoCFD:
        return self.pedido.conta

    @property
    def pasta(self) -> Path:
        return self.caso / tempo_disco.PASTA

    @property
    def quadro(self) -> float:
        return escrita_tempo.duracao_do_quadro(self.res)

    @property
    def resolve(self) -> str:
        """O nome do solver."""
        return numerica_no_tempo.RESOLVE if self.res.fluido.mistura is None else numerica_compressivel_no_tempo.RESOLVE

    def passo(self, nome: str) -> None:
        if self.parar.is_set():
            raise Parado
        self.avisar(nome)

    def registro(self, fim: str, primeiro: int, ultimo: int, numeros: NumerosNoTempo | None) -> TempoGravado:
        caso = self.res.entradas.tempo
        gravado = TempoGravado(erosao_disco.do_escoamento(self.permanente), tempo_disco.impressao(caso, self.quadro), self.instalacao.nome,
                               datetime.now(timezone.utc).isoformat(timespec="seconds"), fim, self.quadro, primeiro, ultimo,
                               caso.criterios, numeros)
        tempo_disco.escrever(self.pasta, gravado)
        return gravado


def simular(pedido: Pedido, instalacao: Instalacao, caso: Path, avisar: Callable[[Aviso], None], parar: Event) -> TempoGravado:
    """O escoamento no tempo do caso. `avisar` recebe o nome de cada passo e um Andamento a cada leitura. ErroEntrada com o motivo da falha; Parado
    quando `parar` é ligado antes de haver quadros para as médias."""
    maximo = decomposicao.maximo(pedido.conta.malha)
    if pedido.processos > maximo:
        raise ErroExecucao("erro.cfd.processos_demais", n=pedido.processos, maximo=maximo)
    malha = estado.ler(caso, True, pedido.conta.malha.impressao())
    lido = estado.ler_escoamento(malha, escrita_escoamento.impressao(pedido.conta))
    if lido.situacao != estado.ATUAL or lido.gravado.numeros is None:
        raise ErroExecucao("erro.cfd.sem_escoamento")
    try:
        return _correr(_Corrida(pedido, instalacao, caso, avisar, parar, lido.gravado))
    except OSError as erro:                          # o disco cheio, a pasta sem permissão, um arquivo aberto
        raise ErroExecucao("erro.cfd.disco", pasta=str(caso), motivo=str(erro)) from erro
    except MemoryError as erro:
        raise ErroExecucao("erro.cfd.memoria", n=pedido.conta.malha.n_celulas / 1.0e6) from erro


def _correr(c: _Corrida) -> TempoGravado:
    c.passo(PREPARAR)
    entradas, n = c.res.entradas.tempo, c.pedido.processos
    desde, lugares = _de_onde_partir(c), ordem_celulas.lugares(c.res.malha)
    if desde == 0:
        pastas.apagar_escoamento_no_tempo(c.caso)
        try:
            escrita_tempo.preparar(c.pasta, c.caso, c.permanente, c.res, lugares)
        except (ErroFormato, ValueError) as erro:
            raise ErroExecucao("erro.cfd.arquivo_do_solver", arquivo=str(c.caso / str(c.permanente.iteracao)), motivo=str(erro)) from erro
    else:
        _so_ate(c, desde)
    ja = sum(arquivo.stat().st_size for arquivo in c.pasta.rglob("*") if arquivo.is_file())
    pastas.exigir_espaco(c.caso, escrita_tempo.espaco(c.res) - ja)
    c.registro(INTERROMPIDO, 0, desde, None)
    ultimo = desde + max(round(entradas.duracao / entradas.quadro), 1)
    escrita_tempo.escrever(c.pasta, c.res, lugares, n, ultimo)
    de = "0" if desde == 0 else tempo_disco.quadros(c.pasta, c.quadro)[desde].name
    if n > 1:
        c.passo(DIVIDIR)
        rodar(c.instalacao, c.pasta, numerica.DECOMPOE, "-time", de, "-force", *JUNTOS, parar=c.parar)
    c.passo(RESOLVER)
    fim, chegou, h = _resolver(c, desde, float(de), ultimo)
    primeiro = max(chegou - entradas.intervalos, 1)
    if n > 1:
        c.avisar(JUNTAR)
        _juntar(c, desde, primeiro, chegou)
    c.avisar(MEDIR)
    no_disco = tempo_disco.quadros(c.pasta, c.quadro)
    while primeiro < chegou and primeiro not in no_disco:                   # os que uma corrida curta depois de uma queda não tem
        primeiro += 1
    if any(k not in no_disco for k in range(primeiro, chegou + 1)):
        raise ErroExecucao("erro.cfd.arquivo_do_solver", arquivo=str(tempo_disco.PASTA), motivo=f"{primeiro} … {chegou}")
    conta = assentou_no_tempo.avaliar(h, entradas, c.quadro, chegou * c.quadro)
    mistura = c.res.fluido.mistura
    numeros = medir(h, conta, c.quadro, primeiro, chegou, None if mistura is None else mistura.p0)
    gravado = c.registro(fim, primeiro, chegou, replace(numeros, energia=_energia(c, lugares, [no_disco[k] for k in range(primeiro, chegou + 1)])))
    # as sobras, que uma falha ao apagar não tira o valor do resultado: a corrida seguinte começa por elas
    with suppress(OSError):
        pastas.apagar_processos(c.pasta)
    with suppress(OSError):
        _tirar(p for k, p in no_disco.items() if not primeiro <= k <= chegou)
    return gravado


# ---- de onde partir ------------------------------------------------------------------------------------------------------------------------------
def _de_onde_partir(c: _Corrida) -> int:
    """O número do quadro de onde se continua; zero para começar do permanente."""
    try:
        antes = tempo_disco.ler(c.caso)
    except ErroRegistro:
        antes = None
    vale = (antes is not None and not c.pedido.do_zero and antes.escoamento == erosao_disco.do_escoamento(c.permanente)
            and digital.mesma(antes.impressao, tempo_disco.impressao(c.res.entradas.tempo, c.quadro)))
    if not vale:
        return 0
    if antes.fim != INTERROMPIDO:
        return antes.ultimo if antes.ultimo in tempo_disco.quadros(c.pasta, c.quadro) else 0
    for chegou in sorted((k for k in _divididos(c) if k > antes.ultimo), reverse=True)[:2]:       # a queda pode ter sido no meio da gravação do último
        with suppress(ErroExecucao):
            _juntar(c, antes.ultimo, max(chegou - c.res.entradas.tempo.intervalos, 1), chegou)
            return chegou
    no_disco = tempo_disco.quadros(c.pasta, c.quadro)
    if pastas.dos_processos(c.pasta):                             # os dali para cima são os que uma junção deixou pela metade
        return antes.ultimo if antes.ultimo in no_disco else 0
    return max(no_disco, default=0)


def _so_ate(c: _Corrida, desde: int) -> None:
    """Ficam no disco os quadros até `desde`: o solver parte do último que acha."""
    pastas.apagar_processos(c.pasta)
    _tirar(p for k, p in tempo_disco.quadros(c.pasta, c.quadro).items() if k > desde)


def _tirar(quais) -> None:
    for pasta in quais:
        shutil.rmtree(pasta)


# ---- o solver correndo ---------------------------------------------------------------------------------------------------------------------------
def _resolver(c: _Corrida, desde: int, partida: float, ultimo: int) -> tuple[str, int, Historico]:
    """(como acabou, o número do último quadro da janela, o histórico). `partida`: o instante do quadro `desde` como o solver o escreve, com que os
    monitores se comparam."""
    entradas, em_du = c.res.entradas.tempo, c.res.fluido.u / c.res.fluido.d
    corrida_solver.tirar_os_sinais(c.pasta)
    leitura = Leitura(c.pasta, partida, float)
    conta, olhado, assentou, pedido_em, espera, comecou = None, desde, None, None, corrida_solver.LEITURA, None
    minimo = _o_mais_velho(c, desde) + entradas.intervalos                 # o quadro em que já há no disco uma janela inteira
    with aberto(c.instalacao, c.pasta, c.resolve, *JUNTOS, n=c.pedido.processos) as solver:
        while True:
            codigo, comeco = solver.esperar(espera), time.monotonic()
            h = leitura.ler()
            if corrida_solver.explodiu(h, c.res.fluido.u):
                raise _divergiu(c, h)
            espera = max(corrida_solver.LEITURA, corrida_solver.FOLGA_LEITURA * (time.monotonic() - comeco))
            if assentou is None and len(h):
                nova, assentou = assentou_no_tempo.quando(h, entradas, c.quadro, olhado, minimo)
                conta = nova or conta
                olhado = max(olhado, _inteiros(h, c.quadro))
            if codigo is not None:
                break
            if pedido_em is None and (assentou is not None or c.parar.is_set()):
                pedido_em = time.monotonic()
            elif pedido_em is not None and time.monotonic() - pedido_em > corrida_solver.PACIENCIA:
                break                                                       # encerrado na saída do «with»
            if pedido_em is not None:
                corrida_solver.mandar_acabar(c.pasta)
            if len(h) and h.iteracao[-1] > partida:
                comecou = comecou or (comeco, float(h.iteracao[-1]))
                andou = float(h.iteracao[-1]) - comecou[1]
                c.avisar(Andamento(float(h.iteracao[-1]) * em_du, ultimo * entradas.quadro, h, conta,
                                   (comeco - comecou[0]) / (andou * em_du) if andou > 0.0 else None))
    if codigo:
        corrida_solver.explicar(c.pasta, c.resolve, lambda: _divergiu(c, h))
        exigir_sucesso(c.pasta, c.resolve, codigo)
    corrida_solver.tirar_os_sinais(c.pasta)
    if assentou is not None:
        return ASSENTOU, assentou, h
    gravados = {k for p in (c.pasta, *pastas.dos_processos(c.pasta)) for k in tempo_disco.quadros(p, c.quadro)}
    chegou = min(max(gravados, default=0), _inteiros(h, c.quadro))
    if chegou < max(assentou_no_tempo.MINIMO, desde):                       # nem as médias se fazem: continuar parte do que há
        raise Parado
    return PAROU if pedido_em is not None else ESGOTOU, chegou, h


def _o_mais_velho(c: _Corrida, desde: int) -> int:
    """O primeiro dos quadros seguidos que há no disco até `desde`; os de antes já saíram. O de zero é o permanente, e não conta."""
    no_disco, k = tempo_disco.quadros(c.pasta, c.quadro), max(desde, 1)
    while k - 1 in no_disco and k > 1:
        k -= 1
    return k


def _inteiros(h: Historico, quadro: float) -> int:
    """Quantos quadros inteiros o histórico já tem."""
    return int(h.iteracao[-1] / quadro * (1.0 + 1.0e-9)) if len(h) else 0


def _divergiu(c: _Corrida, h: Historico) -> Divergiu:
    return Divergiu("erro.cfd.divergiu_no_tempo", instante=float(h.iteracao[-1]) if len(h) else 0.0,
                    log=str(c.pasta / f"log.{c.resolve}"))


def _divididos(c: _Corrida) -> dict[int, Path]:
    """Os quadros que estão entre os processos: os gravados por eles e o de onde partiram."""
    return {k: p for processo in pastas.dos_processos(c.pasta) for k, p in tempo_disco.quadros(processo, c.quadro).items()}


def _juntar(c: _Corrida, desde: int, primeiro: int, ultimo: int) -> None:
    """Os quadros da janela que a corrida partida do quadro `desde` gravou. O último antes dos outros: é o que uma queda pode ter deixado pela metade."""
    gravados = {k: p.name for k, p in _divididos(c).items() if k > desde}
    if ultimo in gravados:
        rodar(c.instalacao, c.pasta, numerica.RECOMPOE, "-time", gravados[ultimo], *JUNTOS, parar=Event())
    if faltam := [gravados[k] for k in range(primeiro, ultimo) if k in gravados]:
        rodar(c.instalacao, c.pasta, numerica.RECOMPOE, "-time", ",".join(faltam), "-fields", f"({' '.join(DOS_GRAOS)})", *JUNTOS, parar=Event())


# ---- as médias -----------------------------------------------------------------------------------------------------------------------------------
def medir(h: Historico, conta: NoTempo, quadro: float, primeiro: int, ultimo: int, p0: float | None = None) -> NumerosNoTempo:
    """`primeiro`, `ultimo`: os quadros da janela em que a areia anda; `quadro`: a duração de um [s]; `p0`: a pressão da entrada pedida num fluido que se
    comprime [Pa]. Cada passo do solver pesa pela duração dele."""
    contam = (h.iteracao > conta.comeco) & (h.iteracao <= conta.ate * (1.0 + 1.0e-9))
    dura = np.diff(h.iteracao, prepend=0.0)[contam]

    def media(nome: str, valores: np.ndarray) -> MediaGravada:
        m = conta.medias[nome]
        if not m.media:
            return MediaGravada(0.0, conta.erro(nome), 0.0, 0.0)
        desvio = np.sqrt(np.average((valores[contam] - m.media) ** 2, weights=dura))
        da_janela = assentou_no_tempo.por_quadro(h, valores, quadro)[primeiro:ultimo].mean()
        return MediaGravada(m.media, conta.erro(nome), float(desvio) / abs(m.media), float(da_janela - m.media) / abs(m.media))

    da_pressao = () if p0 is None else (float(np.average(h.p_absoluta[contam], weights=dura)) / p0 - 1.0, _cortada(h.faixa_p[contam], dura, p0))
    return NumerosNoTempo(conta.ate, conta.comeco, media(P_ENTRADA, h.p_entrada), media(TENSAO, h.tensao),
                          float(np.average(h.refluxo[contam], weights=dura)), *da_pressao)


def _energia(c: _Corrida, lugares: ordem_celulas.Lugares, quadros: list[Path]) -> energia.Energia:
    try:
        return energia.nos_quadros(quadros, c.res.malha, lugares, c.res.fluido)
    except (ErroFormato, ValueError) as erro:
        raise ErroExecucao("erro.cfd.arquivo_do_solver", arquivo=str(tempo_disco.PASTA), motivo=str(erro)) from erro


def _cortada(faixa_p: np.ndarray, dura: np.ndarray, p0: float) -> float | None:
    """A parte do tempo em que o solver cortou a pressão em algum lugar; None se ela não se mediu em nenhum passo."""
    mediu = ~np.isnan(faixa_p).any(axis=1)
    return float(np.average(numerica_compressivel.cortada(faixa_p[mediu], p0), weights=dura[mediu])) if mediu.any() else None


__all__ = ["Andamento", "ErroEntrada", "Pedido", "medir", "simular"]
