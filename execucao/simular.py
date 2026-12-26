"""SIMULAR O ESCOAMENTO de uma análise, da malha aos números conferidos:

    (a malha)       a das entradas de agora, gerada antes quando a do disco não é ela (execucao/gerar_malha.py)
    1. preparar     os dicionários e os campos de partida (core/cfd/escrita_escoamento.py)
    2. dividir      as células entre os processos, em paralelo
    3. partir       o escoamento potencial, de onde a conta começa
    4. resolver     as iterações, olhadas enquanto correm
    5. juntar       os campos dos processos num só
    6. medir        os números e as conferências (core/cfd/resultado_escoamento.py)

QUEM DIZ QUANDO PARAR é o programa (core/cfd/convergencia.py), que lê os monitores enquanto o solver anda e manda o solver acabar por um
arquivo na pasta do caso. O resultado é o da primeira gravação em que a conta convergiu: o solver grava os campos de PASSO em PASSO
iterações, contadas de onde a corrida parte, antes de passar à seguinte, e as gravações que já não servem o programa apaga pelo caminho.

PARAR E CONTINUAR. Parar manda o solver gravar a iteração em que está e acabar; um solver que não responde é encerrado, e fica a última
gravada. Rodar de novo com as mesmas entradas continua dali, também com outro número de processos ou outro critério, porque os campos
ficam juntos; e continua do que sobrou quando o programa ou o computador caiu no meio.

O REFLUXO. Uma conta que acabou com o fluido voltando pela saída não vale como está: a saída se alonga (`saida_passo_d`), a malha se
refaz, os campos passam a ela (core/cfd/partida.py) e a conta continua, até não haver refluxo ou até `saida_tentativas`.

UMA FALHA depois de o solver ter gravado alguma coisa (ele foi encerrado por fora, o disco encheu, os campos não se juntaram) não joga fora
o que ele fez: o escoamento fica como interrompido, e continuar parte da última gravação. Uma conta que divergiu não serve para isso.
Nesse caso, numa falha antes da primeira gravação, ou parando antes dela, ficam a malha e, numa continuação, o escoamento de antes, como
estavam.
"""
from __future__ import annotations

import time
from collections.abc import Callable
from contextlib import suppress
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from pathlib import Path
from threading import Event

import numpy as np

from core.cfd import caso_disco, contorno, convergencia, decomposicao, digital, escrita_escoamento, numerica, numerica_compressivel, ordem_celulas
from core.cfd import partida, partida_compressivel
from core.cfd import campos as dos_campos
from core.cfd import resultado_escoamento as resultado
from core.cfd.caso_disco import CONVERGIU, ESGOTOU, INTERROMPIDO, PAROU, EscoamentoGravado, MalhaGravada
from core.cfd.convergencia import PASSO, Convergencia
from core.cfd.dominio import ResultadoCFD
from core.cfd.fluido import PA_POR_BAR
from core.cfd.malha_bloco import Malha
from core.cfd.monitores import Historico, Leitura
from core.dnv.avisos import ErroEntrada
from execucao import corrida_solver, estado, gerar_malha, pastas
from execucao.ambiente import Instalacao
from execucao.erros import Divergiu, ErroExecucao, Parado
from execucao.processo import JUNTOS, aberto, exigir_sucesso, rodar
from execucao.relogio import Relogio

Semente = Callable[[], dict[str, np.ndarray]]       # os campos de partida, na ordem do solver: lidos só quando a conta parte deles
PREPARAR, DIVIDIR, PARTIR, RESOLVER, JUNTAR, MEDIR = "preparar", "dividir", "partir", "resolver", "juntar", "medir"
PASSOS = (PREPARAR, DIVIDIR, PARTIR, RESOLVER, JUNTAR, MEDIR)
PACIENCIA_ITERACOES = 10   # quantas iterações dele se esperam, além de corrida_solver.PACIENCIA, para o solver gravar e acabar


@dataclass(frozen=True)
class Pedido:
    conta: ResultadoCFD                               # o domínio, com a malha e o fluido
    processos: int
    do_zero: bool                                     # não continuar o que está gravado
    alongar: Callable[[float], ResultadoCFD] | None   # a mesma análise com outro comprimento a jusante [D]; None para não mexer na saída
    semente: Semente | None = None                    # de onde partir quando não há o que continuar; sem ela, do escoamento potencial


@dataclass(frozen=True)
class Andamento:
    """O que a tela mostra enquanto o solver roda."""

    ultima: int                       # a iteração em que a corrida acaba, se não convergir antes
    historico: Historico
    conta: Convergencia | None
    segundos: float | None            # os de cada iteração; None enquanto não se sabe


@dataclass(frozen=True)
class Alongada:
    """A saída foi alongada e a malha nova está no disco: a análise tem de passar a ter esse comprimento."""

    l_jusante_d: float
    refluxo: float


Aviso = str | gerar_malha.Gerada | Andamento | Alongada      # o que `simular` conta enquanto trabalha


@dataclass(frozen=True)
class Simulada:
    conta: ResultadoCFD               # a do pedido, ou a da última saída alongada
    malha: MalhaGravada
    escoamento: EscoamentoGravado
    pasta: Path


@dataclass
class _Corrida:
    """O que as etapas de uma corrida dividem."""

    pedido: Pedido
    instalacao: Instalacao
    pasta: Path
    avisar: Callable[[Aviso], None]
    parar: Event
    tentativas: list[tuple[float, float]] = field(default_factory=list)     # as saídas alongadas, com as de antes de uma continuação
    alongadas: int = 0                # quantas nesta corrida

    def passo(self, nome: str) -> None:
        if self.parar.is_set():
            raise Parado
        self.avisar(nome)


def simular(pedido: Pedido, instalacao: Instalacao, destino: Path, avisar: Callable[[Aviso], None], parar: Event) -> Simulada:
    """O escoamento em `destino`. `avisar` recebe o nome de cada passo (os da malha também), cada malha Gerada, um Andamento a cada
    leitura e cada saída Alongada. ErroEntrada com o motivo da falha; Parado quando `parar` é ligado antes de haver um escoamento."""
    c = _Corrida(pedido, instalacao, destino, avisar, parar)
    if pedido.processos > decomposicao.maximo(pedido.conta.malha):
        raise ErroExecucao("erro.cfd.processos_demais", n=pedido.processos, maximo=decomposicao.maximo(pedido.conta.malha))
    try:
        res, semente = pedido.conta, None
        malha = _malha_no_disco(c, res)
        while True:
            fim = _correr(c, res, malha, semente)
            alongada = _alongar(c, res, fim) if fim.fim != PAROU and fim.numeros.refluxo > resultado.REFLUXO_MINIMO else None
            if alongada is None:
                return Simulada(res, malha, fim, destino)
            res, malha, semente = alongada
    except OSError as erro:                          # o disco cheio, a pasta sem permissão, um arquivo aberto
        raise ErroExecucao("erro.cfd.disco", pasta=str(destino), motivo=str(erro)) from erro
    except MemoryError as erro:
        raise ErroExecucao("erro.cfd.memoria", n=pedido.conta.malha.n_celulas / 1.0e6) from erro


def _malha_no_disco(c: _Corrida, res: ResultadoCFD) -> MalhaGravada:
    lida = estado.ler(c.pasta, True, res.malha.impressao())
    if lida.situacao == estado.ATUAL:
        return lida.gravada
    return _gerar_malha(c, res)


def _gerar_malha(c: _Corrida, res: ResultadoCFD) -> MalhaGravada:
    gerada = gerar_malha.gerar(res.malha, c.instalacao, c.pasta, c.avisar, c.parar)
    c.avisar(gerada)
    return gerada.malha


# ---- uma corrida ------------------------------------------------------------------------------------------------------------
def _correr(c: _Corrida, res: ResultadoCFD, malha: MalhaGravada, semente: dict[str, np.ndarray] | None) -> EscoamentoGravado:
    caso, impressao = res.entradas.escoamento, escrita_escoamento.impressao(res)
    c.passo(PREPARAR)
    anterior, desde = _de_onde_partir(c, res.malha, impressao, semente is None and not c.pedido.do_zero)
    if desde:
        c.tentativas = list(anterior.tentativas)
    elif semente is None and c.pedido.semente is not None:
        semente = c.pedido.semente()

    def registro(fim: str, iteracao: int, numeros: resultado.NumerosDoEscoamento | None) -> EscoamentoGravado:
        agora = datetime.now(timezone.utc).isoformat(timespec="seconds")
        return EscoamentoGravado(impressao, c.instalacao.nome, agora, fim, iteracao, caso.criterios,
                                 tuple(c.tentativas), numeros)

    resolvendo = False
    try:
        _so_a_partida(c.pasta, desde)
        caso_disco.escrever_registro(c.pasta, malha, registro(INTERROMPIDO, desde, None))
        n = c.pedido.processos
        escrita_escoamento.escrever(c.pasta, res, ordem_celulas.lugares(res.malha), n, desde, semente)
        if n > 1:
            c.passo(DIVIDIR)
            rodar(c.instalacao, c.pasta, numerica.DECOMPOE, "-time", str(desde), "-force", *JUNTOS, parar=c.parar)
        if desde == 0 and semente is None:
            c.passo(PARTIR)
            rodar(c.instalacao, c.pasta, numerica.PARTIDA, *JUNTOS, parar=c.parar, n=n)
        c.passo(RESOLVER)
        resolvendo = True
        fim, iteracao, h = _resolver(c, res, desde)
        # daqui em diante há um escoamento gravado: parar já não o joga fora
        if n > 1:
            c.avisar(JUNTAR)
            rodar(c.instalacao, c.pasta, numerica.RECOMPOE, "-time", str(iteracao), *JUNTOS, parar=Event())
        c.avisar(MEDIR)
        numeros = _medir(c.pasta, res, h.ate(iteracao), iteracao)
    except (Parado, ErroEntrada, OSError, MemoryError) as erro:
        if not resolvendo or isinstance(erro, Divergiu) or not _gravadas(c.pasta, desde):
            _desfazer(c.pasta, malha, anterior, desde)
        raise                                          # senão, o registro no disco já diz INTERROMPIDO
    feito = registro(fim, iteracao, numeros)
    caso_disco.escrever_registro(c.pasta, malha, feito)
    # as sobras, que uma falha ao apagar não tira o valor do resultado: a corrida seguinte começa por elas
    with suppress(OSError):
        pastas.apagar_processos(c.pasta)
    with suppress(OSError):
        pastas.apagar_iteracoes(c.pasta, [i for i in pastas.iteracoes(c.pasta) if i != iteracao])
    with suppress(OSError):
        pastas.apagar_erosao(c.pasta)                  # as partículas andaram no escoamento de antes
    return feito


def _so_a_partida(pasta: Path, desde: int) -> None:
    """Fica no disco só a iteração `desde`, de onde a corrida parte, e os monitores de antes dela; com zero, nada. O solver parte da última
    iteração que acha, e uma sobra de outra corrida seria ela: OSError quando alguma não se deixa apagar."""
    if desde == 0:
        pastas.apagar_escoamento(pasta)
        return
    pastas.apagar_processos(pasta)
    pastas.apagar_iteracoes(pasta, [i for i in pastas.iteracoes(pasta) if i != desde])
    pastas.apagar_contador(pasta, desde)
    pastas.apagar_monitores(pasta, desde)


def _desfazer(pasta: Path, malha: MalhaGravada, anterior: EscoamentoGravado | None, desde: int) -> None:
    """A corrida não deu em nada: uma continuação volta ao escoamento de onde partiu; uma que partiu do zero não deixa nenhum."""
    # o disco pode ser a causa da falha: o que não se fizer aqui fica para a corrida seguinte, que lê o registro INTERROMPIDO
    with suppress(OSError):
        _so_a_partida(pasta, desde)
    with suppress(OSError):
        caso_disco.escrever_registro(pasta, malha, None if desde == 0 else replace(anterior, iteracao=desde))


def _de_onde_partir(c: _Corrida, malha: Malha, impressao: str, continuar: bool) -> tuple[EscoamentoGravado | None, int]:
    """(o escoamento gravado, a iteração dele de onde se continua); (…, 0) para partir do começo."""
    try:
        anterior = caso_disco.ler_escoamento(c.pasta)
    except caso_disco.ErroRegistro:
        anterior = None
    if not continuar or anterior is None or not digital.mesma(anterior.impressao, impressao):
        return anterior, 0
    if anterior.fim == INTERROMPIDO:
        _juntar_o_que_sobrou(c, _ultima_inteira(c.pasta, malha))
    return anterior, _ultima_inteira(c.pasta, malha)


def _ultima_inteira(pasta: Path, malha: Malha) -> int:
    """A última iteração da pasta do caso com todos os campos por inteiro, ou 0: a queda pode ter sido no meio da gravação."""
    nomes = [nome for nome in contorno.CLASSES if (pasta / "0" / nome).is_file()]
    for iteracao in reversed(pastas.iteracoes(pasta)):
        try:
            tamanhos = [np.shape(dos_campos.ler(pasta / str(iteracao) / nome).dentro)[:1] for nome in nomes]
        except (OSError, ValueError):
            continue
        if all(n == (malha.n_celulas,) for n in tamanhos):
            return iteracao
    return 0


def _juntar_o_que_sobrou(c: _Corrida, no_caso: int) -> None:
    """A última gravação dos processos de uma corrida que caiu no meio, a mais nova que se deixar juntar. `no_caso`: a que já está junta."""
    dos = {i for p in pastas.dos_processos(c.pasta) for i in pastas.iteracoes(p) if i > no_caso}
    for iteracao in sorted(dos, reverse=True):
        try:
            rodar(c.instalacao, c.pasta, numerica.RECOMPOE, "-time", str(iteracao), *JUNTOS, parar=c.parar)
            return
        except ErroExecucao:
            pastas.apagar_iteracoes(c.pasta, (iteracao,))


# ---- o solver correndo ----------------------------------------------------------------------------------------------------------
def _resolver(c: _Corrida, res: ResultadoCFD, desde: int) -> tuple[str, int, Historico]:
    """(como acabou, a iteração do resultado, o histórico)."""
    caso, pasta = res.entradas.escoamento, c.pasta
    piso = None if res.fluido.mistura is None else partida_compressivel.em_linha(res.fluido, res.malha, caso.rugosidade).p_do_som
    resolve, ultima = _resolve(res), numerica.controle(caso, res.fluido.modelo, desde)["endTime"]
    corrida_solver.tirar_os_sinais(pasta)
    leitura, relogio = Leitura(pasta, desde), Relogio()
    olhada, convergiu, pedido_em, espera = desde, None, None, corrida_solver.LEITURA
    with aberto(c.instalacao, pasta, resolve, *JUNTOS, n=c.pedido.processos) as solver:
        while True:
            codigo, comeco = solver.esperar(espera), time.monotonic()
            h = leitura.ler()
            if corrida_solver.explodiu(h, res.fluido.u):              # o solver seguiria até o fim, com números cada vez maiores
                raise _divergiu(pasta, resolve, h)
            if piso is not None and convergencia.presa_no_som(h, res.fluido.mistura.p0, piso):
                raise Divergiu("erro.cfd.vazao_nao_passa", iteracao=int(h.iteracao[-1]), entrada=float(h.p_absoluta[-1]) / PA_POR_BAR,
                               pedida=res.fluido.mistura.p0 / PA_POR_BAR)
            espera = max(corrida_solver.LEITURA, corrida_solver.FOLGA_LEITURA * (time.monotonic() - comeco))
            if convergiu is None and len(h):
                convergiu = convergencia.quando(h, caso, olhada)
                olhada = convergiu if convergiu is not None else desde + (int(h.iteracao[-1]) - desde) // PASSO * PASSO
                _apagar_as_velhas(pasta, desde, olhada)
            if codigo is not None:
                break
            relogio.marcar(h)
            if pedido_em is None and (convergiu is not None or c.parar.is_set()):
                pedido_em = time.monotonic()
            elif pedido_em is not None and time.monotonic() - pedido_em > corrida_solver.PACIENCIA + PACIENCIA_ITERACOES * (relogio.segundos or 0.0):
                break                                   # encerrado na saída do «with»
            if pedido_em is not None:
                corrida_solver.mandar_acabar(pasta, gravando=convergiu is None)
            c.avisar(Andamento(ultima, h, convergencia.avaliar(h, caso), relogio.segundos))
    if codigo:
        corrida_solver.explicar(pasta, resolve, lambda: _divergiu(pasta, resolve, h))
        exigir_sucesso(pasta, resolve, codigo)
    corrida_solver.tirar_os_sinais(pasta)
    if convergiu is not None:
        return CONVERGIU, convergiu, h
    gravadas = _gravadas(pasta, desde)
    if not gravadas:                                    # o solver foi encerrado antes da primeira gravação
        raise Parado
    return PAROU if pedido_em is not None else ESGOTOU, max(gravadas), h


def _gravadas(pasta: Path, desde: int) -> set[int]:
    """As iterações que a corrida que partiu de `desde` gravou, na pasta do caso ou nas dos processos."""
    return {i for p in (pasta, *pastas.dos_processos(pasta)) for i in pastas.iteracoes(p) if i > desde}


def _apagar_as_velhas(pasta: Path, desde: int, olhada: int) -> None:
    """Das iterações gravadas nesta corrida ficam a última olhada e a de antes dela, que serve se a queda for no meio da gravação."""
    with suppress(OSError):                             # a que outro programa tem aberta sai numa das olhadas seguintes
        pastas.apagar_iteracoes(pasta, [i for i in _gravadas(pasta, desde) if i < olhada - PASSO], espera=0.0)


def _resolve(res: ResultadoCFD) -> str:
    return numerica.RESOLVE if res.fluido.mistura is None else numerica_compressivel.RESOLVE


def _divergiu(pasta: Path, resolve: str, h: Historico) -> Divergiu:
    return Divergiu("erro.cfd.divergiu", iteracao=int(h.iteracao[-1]) if len(h) else 0, log=str(pasta / f"log.{resolve}"))


# ---- depois do solver --------------------------------------------------------------------------------------------------------------
def _medir(pasta: Path, res: ResultadoCFD, h: Historico, iteracao: int) -> resultado.NumerosDoEscoamento:
    caso = res.entradas.escoamento
    try:
        lidos = resultado.ler(pasta, res.malha, iteracao, res.fluido.por_pressao)
    except ValueError as erro:                         # ErroFormato é um ValueError
        raise ErroExecucao("erro.cfd.arquivo_do_solver", arquivo=str(iteracao), motivo=str(erro)) from erro
    return resultado.medir(lidos, res.fluido, res.comprimentos.l_reciclo, caso.rugosidade, h, convergencia.avaliar(h, caso))


def saida_d(res: ResultadoCFD) -> float:
    """O comprimento a jusante do alvo [D], o das entradas ou o que o programa escolheu."""
    return res.comprimentos.l_jusante / res.caso.d if res.entradas.l_jusante_d is None else res.entradas.l_jusante_d


def _alongar(c: _Corrida, res: ResultadoCFD, fim: EscoamentoGravado) -> tuple[ResultadoCFD, MalhaGravada, dict | None] | None:
    """(o domínio com a saída mais longe, a malha dele no disco, os campos de partida); None quando não há mais tentativas ou quando
    a malha mais comprida não se faz."""
    caso = res.entradas.escoamento
    if c.pedido.alongar is None or c.alongadas >= caso.saida_tentativas:
        return None
    antes = saida_d(res)
    nova = c.pedido.alongar(antes + caso.saida_passo_d)
    if nova.malha is None:
        return None
    semente = partida.transportar(res.malha, nova.malha, campos_gravados(c.pasta, fim.iteracao, res.malha))
    malha = _gerar_malha(c, nova)
    c.tentativas.append((antes, fim.numeros.refluxo))
    c.alongadas += 1
    c.avisar(Alongada(antes + caso.saida_passo_d, fim.numeros.refluxo))
    return nova, malha, semente


def campos_gravados(pasta: Path, iteracao: int, malha: Malha) -> dict[str, np.ndarray]:
    """Os de uma iteração do caso, por célula, na ordem do solver. OSError ou ErroFormato quando um não se lê."""
    onde = pasta / str(iteracao)
    return {nome: _por_celula(dos_campos.ler(onde / nome).dentro, nome, malha) for nome in contorno.CLASSES if (onde / nome).is_file()}


def _por_celula(valores: np.ndarray, nome: str, malha: Malha) -> np.ndarray:
    """Um campo que o solver gravou com um valor só, com ele em cada célula."""
    forma = (malha.n_celulas, 3) if nome == contorno.VELOCIDADE else (malha.n_celulas,)
    return np.array(np.broadcast_to(valores, forma))
