"""AS CONTAS DE CADA CAMADA no diâmetro em que ela está, e as recusas. Os comprimentos em milímetros.

O DIÂMETRO MÉDIO D_m da camada é o do meio da espessura dela; o de cada ply de uma camada de fitas, o do meio da parte dele, com as partes iguais.

O QUE NÃO BATE É RECUSADO (ErroEntrada): dois dados do mesmo ângulo que não dão o mesmo (core/geometria/camadas/helice.py), fios que não cabem na
volta, abas que se intertravam mais que a metade do perfil, subcamadas que não somam a espessura. O que falta não é erro: sai em `faltam`, e só o que
depende dele não se calcula.

OS PERFIS QUE SE INTERTRAVAM são mais largos que o vão: a diferença é o trespasse, a largura em que a aba de um fica por cima da do vizinho,
    trespasse = largura + folga − vão
AS FITAS de um ply: a sobreposição é o que sobra da largura além do vão. A espessura média de um ply é a da fita vezes largura/vão, e a maior, a da
fita vezes o número de voltas que se empilham, o menor inteiro que não é menor que largura/vão.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from core.dnv.avisos import ErroEntrada
from core.geometria.camadas import helice, tira
from core.geometria.camadas.dados import PLANO, RETANGULAR, Dados, Extrudada, Fios, Fitas, Perfis, Tira
from core.geometria.camadas.tira import RENTE, Escondido, Perfil

ANGULO, AVANCO = "angulo", "avanco"


@dataclass(frozen=True)
class Helice:
    """Fios, perfis, uma tira ou as fitas de um ply, enrolados."""

    d_medio: float
    angulo: float                      # [°] do eixo do duto
    avanco: float                      # o de uma volta de um mesmo
    vao: float                         # do meio de um ao do vizinho, na perpendicular a eles
    n: int
    largura: float
    sentido: str | None

    @property
    def preenchimento(self) -> float:
        return self.largura / self.vao

    @property
    def abertura(self) -> float:
        """Entre um e o vizinho; negativa quando se sobrepõem."""
        return self.vao - self.largura


@dataclass(frozen=True)
class Medida:
    """Uma camada medida. `helices`: uma, ou uma por ply; vazia quando falta um dado delas ou a camada não se enrola."""

    dentro: float                      # o diâmetro interno
    espessura: float
    dados: Dados | None
    helices: tuple[Helice, ...] = ()
    faltam: tuple[str, ...] = ()
    perfil: Perfil | None = None       # o da tira da carcaça
    escondido: Escondido | None = None

    @property
    def d_medio(self) -> float:
        return self.dentro + self.espessura

    @property
    def fora(self) -> float:
        return self.dentro + 2.0 * self.espessura


def _angulo(d_medio: float, dados: Fios | Perfis, camada: int) -> float | None:
    """O do avanço quando ele existe, depois de conferido com o dado."""
    if dados.avanco is None:
        return dados.angulo
    do_avanco = helice.angulo_do_avanco(d_medio, dados.avanco)
    if dados.angulo is not None and abs(do_avanco - dados.angulo) > helice.TOLERANCIA:
        raise ErroEntrada("erro.camada.angulo_avanco", camada=camada, angulo=dados.angulo, avanco=dados.avanco, outro=do_avanco)
    return do_avanco


def _enrolar(d_medio: float, angulo: float, n: int, largura: float, sentido: str | None, avanco: float | None = None) -> Helice:
    return Helice(d_medio, angulo, helice.avanco_do_angulo(d_medio, angulo) if avanco is None else avanco, helice.vao(d_medio, angulo, n), n, largura, sentido)


def _do_vao(d_medio: float, v: float, n: int, largura: float, camada: int) -> float:
    """O ângulo de `n` vãos iguais; ErroEntrada quando eles não cabem na volta."""
    angulo = helice.angulo_do_vao(d_medio, v, n)
    if angulo is None or angulo == 0.0:
        raise ErroEntrada("erro.camada.nao_cabem", camada=camada, n=n, largura=largura, vao=math.pi * d_medio / n)
    return angulo


def _conferido(pedido: float | None, do_vao: float, camada: int) -> float:
    if pedido is not None and abs(pedido - do_vao) > helice.TOLERANCIA:
        raise ErroEntrada("erro.camada.angulo_largura", camada=camada, angulo=pedido, outro=do_vao)
    return do_vao if pedido is None else pedido


def _ausentes(dados: Dados, chaves: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(chave for chave in chaves if getattr(dados, chave) is None)


def _fios(dados: Fios, d_medio: float, camada: int) -> tuple[tuple[Helice, ...], tuple[str, ...]]:
    angulo = _angulo(d_medio, dados, camada)
    faltam = _ausentes(dados, ("n", "largura")) + ((ANGULO,) if angulo is None else ()) + _ausentes(dados, ("sentido",))
    if any(chave != "sentido" for chave in faltam):
        return (), faltam
    feita = _enrolar(d_medio, angulo, dados.n, dados.largura, dados.sentido, dados.avanco)
    if dados.largura > feita.vao * (1.0 + RENTE):
        raise ErroEntrada("erro.camada.nao_cabem", camada=camada, n=dados.n, largura=dados.largura, vao=feita.vao)
    return (feita,), faltam


def _perfis(dados: Perfis, d_medio: float, espessura: float, camada: int) -> tuple[tuple[Helice, ...], tuple[str, ...]]:
    angulo, retangular = _angulo(d_medio, dados, camada), dados.perfil == RETANGULAR
    faltam = _ausentes(dados, ("perfil", "n", "largura"))
    if retangular and not faltam and dados.folga is not None:
        angulo = _conferido(angulo, _do_vao(d_medio, dados.largura + dados.folga, dados.n, dados.largura, camada), camada)
    faltam += () if retangular else _ausentes(dados, ("aba",))
    faltam += (ANGULO,) if angulo is None else ()
    faltam += () if retangular else _ausentes(dados, ("folga",))
    if dados.aba is not None and not retangular and 2.0 * dados.aba > espessura * (1.0 + RENTE):
        raise ErroEntrada("erro.camada.aba", camada=camada, aba=dados.aba, maximo=espessura / 2.0)
    if faltam:
        return (), faltam + _ausentes(dados, ("sentido",))
    feita = _enrolar(d_medio, angulo, dados.n, dados.largura, dados.sentido, dados.avanco)
    if retangular:
        if dados.largura > feita.vao * (1.0 + RENTE):
            raise ErroEntrada("erro.camada.nao_cabem", camada=camada, n=dados.n, largura=dados.largura, vao=feita.vao)
    elif not 0.0 < dados.largura + dados.folga - feita.vao <= dados.largura / 2.0:
        raise ErroEntrada("erro.camada.trespasse", camada=camada, trespasse=dados.largura + dados.folga - feita.vao, maximo=dados.largura / 2.0)
    return (feita,), _ausentes(dados, ("sentido",))


def _fitas(dados: Fitas, dentro: float, espessura: float, camada: int) -> tuple[tuple[Helice, ...], tuple[str, ...]]:
    faltam = _ausentes(dados, ("n", "largura", "espessura")) + (() if dados.plies else ("plies",))
    if dados.sobreposicao is None and any(ply.angulo is None for ply in dados.plies):
        faltam += ("sobreposicao",)
    if faltam:
        return (), faltam
    if dados.sobreposicao is not None and not dados.sobreposicao < dados.largura:
        raise ErroEntrada("erro.camada.sobreposicao", camada=camada, sobreposicao=dados.sobreposicao, largura=dados.largura)
    saida = []
    for j, ply in enumerate(dados.plies):
        d_medio = dentro + (2 * j + 1) * espessura / len(dados.plies)
        angulo = ply.angulo
        if dados.sobreposicao is not None:
            angulo = _conferido(angulo, _do_vao(d_medio, dados.largura - dados.sobreposicao, dados.n, dados.largura, camada), camada)
        saida.append(_enrolar(d_medio, angulo, dados.n, dados.largura, ply.sentido))
    return tuple(saida), ("sentido",) if any(ply.sentido is None for ply in dados.plies) else ()


def _tira(dados: Tira, dentro: float, espessura: float) -> Medida:
    d_medio = dentro + espessura
    if dados.passo is None or dados.entradas is None:
        return Medida(dentro, espessura, dados, faltam=tira.faltam(dados) + tira.faltam(dados, ("largura",)))
    avanco = dados.passo * dados.entradas
    angulo = helice.angulo_do_avanco(d_medio, avanco)
    feita = Helice(d_medio, angulo, avanco, helice.vao(d_medio, angulo, dados.entradas), dados.entradas, dados.passo * math.sin(math.radians(angulo)),
                   dados.sentido)
    faltam = tira.faltam(dados)
    if faltam:
        return Medida(dentro, espessura, dados, (feita,), faltam + tira.faltam(dados, ("largura",)))
    perfil = tira.perfil(dados, espessura, math.sin(math.radians(angulo)))
    if dados.largura is None:
        return Medida(dentro, espessura, dados, (feita,), ("largura",), perfil)
    return Medida(dentro, espessura, dados, (feita,), (), perfil, tira.escondido(dados, perfil))


def medir(dados: Dados | None, dentro: float, espessura: float, camada: int) -> Medida:
    """`dentro`: o diâmetro interno da camada; `camada`: o número dela, para o erro."""
    if dados is None:
        return Medida(dentro, espessura, None)
    if isinstance(dados, Tira):
        return _tira(dados, dentro, espessura)
    if isinstance(dados, Extrudada):
        partes = [s.espessura for s in dados.subcamadas]
        if None in partes:
            return Medida(dentro, espessura, dados, faltam=("subcamadas",))
        if partes and abs(math.fsum(partes) - espessura) > RENTE * espessura:
            raise ErroEntrada("erro.camada.subcamadas", camada=camada, soma=math.fsum(partes), espessura=espessura)
        return Medida(dentro, espessura, dados)
    if isinstance(dados, Fios):
        helices, faltam = _fios(dados, dentro + espessura, camada)
    elif isinstance(dados, Perfis):
        helices, faltam = _perfis(dados, dentro + espessura, espessura, camada)
    else:
        helices, faltam = _fitas(dados, dentro, espessura, camada)
    return Medida(dentro, espessura, dados, helices, faltam)


def espessura_das_fitas(dados: Fitas, helices: tuple[Helice, ...]) -> tuple[float, float]:
    """A média e a maior da camada, com as sobreposições de cada ply."""
    voltas = [h.preenchimento for h in helices]
    return dados.espessura * math.fsum(voltas), dados.espessura * math.fsum(max(1, math.ceil(v * (1.0 - RENTE))) for v in voltas)


def fibras(dados: Fitas, h: Helice) -> tuple[float, ...]:
    """Os ângulos das fibras com o eixo do duto [°], entre −90 e 90: as da fita unidirecional, ou as do urdume e da trama do tecido plano."""
    if dados.fibras is None or dados.tecido is None or h.sentido is None:
        return ()
    da_fita = helice.sinal(h.sentido) * h.angulo
    uma = [dados.fibras] + ([dados.fibras + 90.0] if dados.tecido == PLANO else [])
    return tuple(math.remainder(da_fita + f, 180.0) for f in uma)
