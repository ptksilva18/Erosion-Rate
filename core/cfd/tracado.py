"""O TRAÇADO: a linha de centro exata (core/cfd/linha_centro.py) de cada análise que serve de base ao CFD, com os
componentes no lugar, no sentido do ESCOAMENTO.

A ROTA (`da_rota`): a linha vai do nó 1 ao último. Uma curva de raio R·D e deflexão δ é o arco tangente aos dois
trechos, que começa e acaba a T = R·D·tan(δ/2) do nó; o tê cego é um canto: o tronco e o ramal se cruzam no nó, e a boca
do ramal ocupa a linha do lugar em que ela se abre no tronco até o ramal voltar a ser um tubo inteiro (`boca_do_te`; num tê
de 90°, D/2 de cada lado); a redução, no último nó, é o cone de comprimento (D1 − D2)/(2·tan α) no prolongamento
do último trecho (core/geometria/componentes/reducao.py). A perna cega do tê segue o tronco, fora da linha; o comprimento dela
é uma entrada da análise, porque a base não o tem. A solda ocupa a largura do cordão, com o nó no meio dele
(core/cfd/cordao.py), e a sonda, o diâmetro da haste dela (core/cfd/haste.py); sem ele, ela é um PONTO da linha. Ao contrário do desenho
3D da rota, que mostra como canto uma curva que não cabe, o traçado RECUSA a rota em que os componentes de um trecho não
cabem nele: aquela linha não se constrói, e um domínio de CFD não pode ser outra geometria.

O RISER (`do_riser`): a catenária exata, ou os arcos pelos pontos (core/cfd/biarcos.py). Os pontos do perfil vão do topo
ao fundo; o escoamento de produção sobe. O sentido é uma entrada da análise.

UM COMPONENTE (`do_componente`, a análise de erosão isolada): o componente com a origem no começo dele, o escoamento em
+x e a mudança de direção para +y. A curva e o flexível (R = MBR/D) têm a deflexão dada na análise: a norma não a usa, e a
análise de erosão não a tem. O tubo reto não tem comprimento na análise: o dele é o do alvo. Um CHOKE (core/cfd/caso_choke.py) é uma linha com um canto no eixo
da gaiola: vai do começo do pedaço da linha de entrada que é da malha do corpo até o fim do furo, e o cone da saída, quando há um, vem depois dele e também é dele.

`Componente.s0` e `s1` são o começo e o fim do componente na linha [m]; o corte nunca passa no meio de um.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from core.cfd import biarcos
from core.cfd.caso_choke import GALERIA, Choke
from core.cfd.cordao import SOLDAS, Cordao
from core.cfd.haste import SONDA, Haste
from core.cfd.linha_centro import (
    CHOKE,
    CURVA,
    EXTENSAO,
    REDUCAO,
    RISER,
    TUBO,
    Arco,
    ArcoCatenaria,
    LinhaCentro,
    Reta,
    Segmento,
)
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from core.geometria.componentes.reducao import comprimento_cone
from core.geometria.componentes.te_cego import PERNA_CEGA_D
from core.geometria.malha3d import Ponto3, diferenca, escalar, soma, unitario, vezes
from core.geometria.riser import Perfil
from core.geometria.rota import Rota, comprimentos, deflexoes, itens

SUBINDO, DESCENDO = "subindo", "descendo"
SENTIDOS = (SUBINDO, DESCENDO)
ORIGEM: Ponto3 = (0.0, 0.0, 0.0)
LESTE: Ponto3 = (1.0, 0.0, 0.0)
NORTE: Ponto3 = (0.0, 1.0, 0.0)
NA_EMENDA = (*SOLDAS, SONDA)          # os componentes que ficam na emenda de dois tubos, sem peça deles na linha


@dataclass(frozen=True)
class Componente:
    """Um componente da linha: `item` é o índice dele na base (o da cor dos desenhos), `numero` o do nó (None na análise
    isolada). Num tê e num choke, `s_no`: o s do cruzamento dos eixos do tronco e do ramal (que só num tê de 90° é o meio da boca), ou o do eixo da
    gaiola. Só num tê,
    `fundo`, a distância dele ao fundo da perna cega, na direção do tronco [m]. Só numa solda: `cordao`, o que há entre `s0` e
    `s1`. Só numa sonda: `haste`, com o eixo no meio dos dois. Só num choke: `choke`."""

    chave: str
    item: int
    numero: int | None
    s0: float
    s1: float
    s_no: float | None = None
    fundo: float | None = None
    cordao: Cordao | None = None
    haste: Haste | None = None
    choke: Choke | None = None


@dataclass(frozen=True)
class Tracado:
    linha: LinhaCentro
    componentes: tuple[Componente, ...]   # na ordem do escoamento, sem os trechos retos
    s_pontos: tuple[float, ...] = ()      # riser: o s de cada ponto do perfil, na ordem do perfil (do topo ao fundo)
    trechos: tuple[tuple[int, float, float], ...] = ()   # rota: (o item, s0, s1) da parte reta de cada trecho


@dataclass(frozen=True)
class Boca:
    """A boca do ramal de um tê [m], medida do cruzamento dos eixos: `antes`, onde ela se abre no tronco; `depois`, onde o
    ramal volta a ser um tubo inteiro; `fundo`, onde ela acaba no tronco, o começo da perna cega."""

    antes: float
    depois: float
    fundo: float


def boca_do_te(d: float, delta: float) -> Boca:
    """O tronco e o ramal têm o mesmo diâmetro e os eixos fazem o ângulo δ [rad]. No plano dos dois, as paredes do lado do
    ramal se cruzam em dois cantos: o de montante, a (D/2)·tan(δ/2) do cruzamento nos dois eixos, e o de jusante, a
    (D/2)/tan(δ/2) nos dois. O ramal é um tubo inteiro depois do mais longe. Com δ = 90°, tudo é D/2."""
    t = math.tan(delta / 2.0)
    perto, longe = d / 2.0 * t, d / 2.0 / t
    return Boca(perto, max(perto, longe), longe)


def _recuo(rota: Rota, numero: int, delta: float | None, d: float, cordao: Cordao | None, haste: Haste | None) -> tuple[float, float]:
    """Quanto o componente do nó ocupa antes e depois dele, ao longo da linha [m]."""
    no = rota.nos[numero - 1]
    if no.componente == "curva":
        tangente = no.r * d * math.tan(math.radians(delta) / 2.0)
        return tangente, tangente
    if no.componente == "te_cego":
        boca = boca_do_te(d, math.radians(delta))
        return boca.antes, boca.depois
    if no.componente in SOLDAS and cordao is not None:
        return cordao.largura / 2.0, cordao.largura / 2.0
    if no.componente == SONDA and haste is not None:
        return haste.raio, haste.raio
    return 0.0, 0.0


def da_rota(rota: Rota, base: Caso, perna_cega_d: float = PERNA_CEGA_D, cordao: Cordao | None = None, haste: Haste | None = None) -> Tracado:
    """`perna_cega_d`: o comprimento da perna cega de cada tê, do fim da boca do ramal ao fundo [D]; `cordao`: o das soldas, e `haste`, a das
    sondas, ou None quando elas são só um ponto."""
    d = base.d
    p = [no.ponto for no in rota.nos]
    n = len(p)
    comp = comprimentos(rota)
    deltas = deflexoes(rota)
    recuos = [_recuo(rota, i, deltas[i - 1], d, cordao, haste) for i in range(1, n + 1)]
    for i in range(1, n):
        ocupado = recuos[i - 1][1] + recuos[i][0]
        if ocupado > comp[i - 1]:
            raise ErroEntrada("erro.cfd.nao_cabe", de=i, ate=i + 1, falta=ocupado - comp[i - 1])
    direcoes = [unitario(diferenca(p[i + 1], p[i])) for i in range(n - 1)]
    indice = {(item.tipo, item.inicio): i for i, item in enumerate(itens(rota))}
    segmentos: list[Segmento] = []
    lugares: list[tuple[str, int, int, int, int]] = []    # (a chave, o item, o nó, a 1.ª emenda e a última)
    retas: list[tuple[int, int]] = []                     # (o trecho, desde 1, e a emenda em que a parte reta começa)
    for i in range(1, n):
        w = direcoes[i - 1]
        # no tê, a linha segue até o nó: a boca do ramal ocupa o tubo, mas não tira tubo da linha
        tira0 = recuos[i - 1][1] if rota.nos[i - 1].componente == "curva" else 0.0
        tira1 = recuos[i][0] if rota.nos[i].componente == "curva" else 0.0
        reto = comp[i - 1] - (tira0 + tira1)
        if reto > 0.0:
            retas.append((i, len(segmentos)))
            segmentos.append(Segmento(Reta(soma(p[i - 1], vezes(tira0, w)), w, reto), TUBO, indice[("trecho", i)], d, d))
        no = rota.nos[i]
        if i + 1 == n or not no.componente:
            continue
        item = indice[("no", i + 1)]
        if no.componente == "curva":
            seguinte = direcoes[i]
            dentro = unitario(diferenca(seguinte, vezes(escalar(seguinte, w), w)))
            raio = no.r * d
            lugares.append(("curva", item, i + 1, len(segmentos), len(segmentos) + 1))
            segmentos.append(Segmento(Arco(soma(p[i], vezes(-recuos[i][0], w)), w, dentro, raio,
                                           raio * math.radians(deltas[i])), CURVA, item, d, d))
        else:
            lugares.append((no.componente, item, i + 1, len(segmentos), len(segmentos)))
    primeiro, ultimo = rota.nos[0], rota.nos[-1]
    if primeiro.componente:
        lugares.insert(0, (primeiro.componente, indice[("no", 1)], 1, 0, 0))
    if ultimo.componente == "reducao":
        item = indice[("no", n)]
        lugares.append(("reducao", item, n, len(segmentos), len(segmentos) + 1))
        segmentos.append(Segmento(Reta(p[-1], direcoes[-1], _cone(base)), REDUCAO, item, d, base.d2))
    elif ultimo.componente:
        lugares.append((ultimo.componente, indice[("no", n)], n, len(segmentos), len(segmentos)))
    linha = LinhaCentro(segmentos)
    componentes = []
    for chave, item, numero, a, b in lugares:
        s0, s1 = linha.s[a], linha.s[b]
        if chave == "te_cego":
            antes, depois = recuos[numero - 1]
            fundo = boca_do_te(d, math.radians(deltas[numero - 1])).fundo + perna_cega_d * d
            componentes.append(Componente(chave, item, numero, s0 - antes, s1 + depois, s0, fundo))
        elif chave in NA_EMENDA:
            antes, depois = recuos[numero - 1]
            componentes.append(Componente(chave, item, numero, s0 - antes, s1 + depois, cordao=cordao if chave in SOLDAS else None,
                                          haste=haste if chave == SONDA else None))
        else:
            componentes.append(Componente(chave, item, numero, s0, s1))
    trechos = []
    for i, emenda in retas:                                # a parte reta de um trecho acaba no pé do cordão ou na haste, e não no meio deles
        a = linha.s[emenda] + (recuos[i - 1][1] if rota.nos[i - 1].componente in NA_EMENDA else 0.0)
        b = linha.s[emenda + 1] - (recuos[i][0] if rota.nos[i].componente in NA_EMENDA else 0.0)
        if a < b:
            trechos.append((indice[("trecho", i)], a, b))
    return Tracado(linha, tuple(componentes), trechos=tuple(trechos))


def _cone(caso: Caso) -> float:
    comprimento = comprimento_cone(caso.d, caso.d2, caso.alfa_reducao)
    if not comprimento > 0.0:   # D2 ≥ D1 (a conta da base já o recusa) ou α = 90°
        raise ErroEntrada("erro.cfd.reducao_brusca", alfa=caso.alfa_reducao)
    return comprimento


def do_riser(perfil: Perfil, d: float, sentido: str) -> Tracado:
    """O riser no `sentido` do escoamento. O `item` de cada segmento é o índice (desde 0) do ponto de baixo do trecho,
    como nos desenhos do riser."""
    cat = perfil.catenaria
    if cat is not None:
        # no perfil, x cresce do topo (0) ao TDP (o alcance X): do TDP para o topo, a horizontal é −x
        arcos = [cat.comprimento - q.s for q in perfil.pontos]      # o σ de cada ponto; o topo é o 1.º
        segmentos = [Segmento(ArcoCatenaria(cat.a, (cat.alcance, 0.0, 0.0), (-1.0, 0.0, 0.0), arcos[i - 1], arcos[i]),
                              RISER, i, d, d) for i in range(1, len(arcos))]
        emendas = list(range(len(arcos)))
    else:
        segmentos, emendas = [], [0]
        for i, par in enumerate(biarcos.pelos_pontos([(q.x, q.y, q.z) for q in perfil.pontos]), start=1):
            segmentos += [Segmento(peca, RISER, i, d, d) for peca in par]
            emendas.append(len(segmentos))
    linha = LinhaCentro(segmentos)
    if sentido == SUBINDO:
        total = len(segmentos)
        linha = linha.invertida()
        emendas = [total - e for e in emendas]
    return Tracado(linha, (), tuple(linha.s[e] for e in emendas))


def do_componente(caso: Caso, deflexao: float, comprimento_reto: float, perna_cega_d: float = PERNA_CEGA_D,
                  cordao: Cordao | None = None, haste: Haste | None = None, choke: Choke | None = None) -> Tracado:
    """Um componente sozinho, da origem para +x. `deflexao` [°]: a da curva e a do flexível; `comprimento_reto` [m]: o do
    trecho reto, quando o componente é um tubo reto; `perna_cega_d`, `cordao` e `haste`: como em `da_rota`; `choke`: o de uma galeria."""
    d, c = caso.d, caso.componente
    if c in ("curva", "flexivel"):
        raio = caso.r * d if c == "curva" else caso.mbr
        linha = LinhaCentro([Segmento(Arco(ORIGEM, LESTE, NORTE, raio, raio * math.radians(deflexao)), CURVA, 0, d, d)])
        return Tracado(linha, (Componente(c, 0, None, 0.0, linha.comprimento),))
    if c == "te_cego":   # o ramal a 90°: o tronco até o cruzamento e o ramal depois dele, a boca D/2 de cada lado
        meio = d / 2.0
        linha = LinhaCentro([Segmento(Reta(ORIGEM, LESTE, meio), TUBO, 0, d, d),
                             Segmento(Reta((meio, 0.0, 0.0), NORTE, meio), TUBO, 0, d, d)])
        return Tracado(linha, (Componente(c, 0, None, 0.0, linha.comprimento, meio, meio + perna_cega_d * d),))
    if c == "reducao":
        linha = LinhaCentro([Segmento(Reta(ORIGEM, LESTE, _cone(caso)), REDUCAO, 0, d, caso.d2)])
        return Tracado(linha, (Componente(c, 0, None, 0.0, linha.comprimento),))
    if c == GALERIA:
        m = choke.medidas
        ate_o_eixo, d_furo = m.raio_corpo + m.comprimento_boca, 2.0 * m.raio_furo
        desce = Reta((ate_o_eixo, 0.0, 0.0), NORTE, m.altura / 2.0 + m.comprimento_furo)
        segmentos = [Segmento(Reta(ORIGEM, LESTE, ate_o_eixo), CHOKE, 0, d, d), Segmento(desce, CHOKE, 0, d_furo, d_furo)]
        if choke.cone > 0.0:
            segmentos.append(Segmento(Reta(desce.ponto(desce.comprimento), NORTE, choke.cone), REDUCAO, 0, d_furo, choke.d_saida))
        linha = LinhaCentro(segmentos)
        return Tracado(linha, (Componente(c, 0, None, 0.0, linha.comprimento, linha.s[1], choke=choke),))
    if c == "tubo_reto":
        linha = LinhaCentro([Segmento(Reta(ORIGEM, LESTE, comprimento_reto), TUBO, 0, d, d)])
        return Tracado(linha, (), trechos=((0, 0.0, comprimento_reto),))
    # a solda e a sonda: na emenda de dois tubos (o corte os alonga: core/cfd/recorte.py)
    meia = cordao.largura / 2.0 if c in SOLDAS and cordao is not None else haste.raio if c == SONDA and haste is not None else 0.0
    tubo = d + meia
    linha = LinhaCentro([Segmento(Reta((-tubo, 0.0, 0.0), LESTE, tubo), EXTENSAO, None, d, d),
                         Segmento(Reta(ORIGEM, LESTE, tubo), EXTENSAO, None, d, d)])
    return Tracado(linha, (Componente(c, 0, None, tubo - meia, tubo + meia, cordao=cordao if c in SOLDAS else None, haste=haste if c == SONDA else None),))
