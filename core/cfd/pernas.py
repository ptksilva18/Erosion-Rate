"""AS PERNAS do domínio: a linha de centro (core/cfd/recorte.py) cortada nos tês, e as pernas cegas deles. Cada uma vira um tubo da
malha (core/cfd/malha_tubo.py). Aqui está onde cada uma começa e acaba, e onde as estações dela deixam de ser planas; os tamanhos
das células são de core/cfd/projeto_malha.py.

A ZONA INCLINADA de uma ponta num tê (core/cfd/esquadria.py) vai do nó ao canto da boca e mais uma margem, MARGEM_D diâmetros. Ela
não passa da ponta da perna, e fica com no máximo metade do espaço entre o canto da boca e o que vier depois: o canto de outro tê,
um cone, um cordão de solda ou a caixa em volta de uma sonda (a outra metade é do outro tê, da volta da malha à normal da parede, core/cfd/parede.py,
ou da seção que se aperta em volta da haste, core/cfd/sonda/desenho.py). A
ponta de um alvo que não é o tê também a encurta, quando sobra ao menos MARGEM_MINIMA_D: assim a parede-alvo começa numa seção
plana. Mais perto que isso, ela começa na estação inclinada que passa pela ponta do alvo no eixo. Com menos que MARGEM_MINIMA_D
para a zona, o tê não tem malha, e o erro diz qual é e quanto falta.

NUM CHOKE (core/cfd/caso_choke.py) a linha também dobra, no eixo da gaiola, e as duas pernas acabam ali sem tê nem zona inclinada: o corpo dele, que toma o lugar
das estações de perto da dobra, tem as células dele (core/cfd/choke/projeto.py).

A PERNA CEGA vai do nó ao fundo, na direção do tronco. As estações dela são planas junto do fundo, onde as células crescem da
primeira altura ao tamanho do tubo; essa parte toma no máximo metade do que há entre o canto da boca e o fundo.
"""
from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass, replace

from core.cfd import esquadria
from core.cfd.haste import Haste
from core.cfd.linha_centro import TUBO, LinhaCentro, Reta, Segmento, angulo_entre
from core.cfd.parede import Parede, Pedaco, juntar
from core.cfd.recorte import Dominio
from core.cfd.sonda import forma
from core.cfd.tracado import Componente
from core.cfd.varredura import Varredura, dobras, orientar
from core.dnv.avisos import ErroEntrada

MARGEM_D = 1.0             # da zona inclinada, além do canto da boca
MARGEM_MINIMA_D = 0.1      # a menor que ainda dá células com largura no canto
FOLGA_QUARTO = 1.0e-6      # quanto a dobra de um tê pode sair de uma linha da malha [rad]
DELTA_MINIMO = math.radians(45.0)    # do tronco ao ramal, e do ramal à perna cega: a não ortogonalidade é perto de 90° − δ/2
                                     # (68° com 45° e 75° com 30°, medido), e o verificador reprova acima de 70°


@dataclass(frozen=True)
class TeNoDominio:
    componente: Componente
    quarto: int                    # core/cfd/topologia.Te.quarto
    delta: float                   # o ângulo entre o tronco e o ramal [rad]
    d: float
    no_alvo: bool                  # se o alvo é ele

    @property
    def inclinacoes(self) -> esquadria.Inclinacoes:
        return esquadria.do_te(self.delta)

    def canto(self, inclinacoes: tuple[float, float]) -> float:
        """A distância do nó ao canto da boca mais longe, ao longo do eixo de um dos três tubos [m]."""
        return max(abs(f) for f in inclinacoes) * self.d / 2.0


@dataclass(frozen=True)
class Perna:
    """Um pedaço da linha de centro entre duas dobras."""

    varredura: Varredura
    emendas: tuple[float, ...]     # os s das emendas dela no domínio, um para cada um de `linha.s`
    comeco: TeNoDominio | None     # o tê em que ela começa e aquele em que acaba
    fim: TeNoDominio | None
    plana0: float                  # onde a zona inclinada do começo acaba, no s dela [m]; 0 sem tê ali
    plana1: float                  # onde a do fim começa; o comprimento dela sem tê ali
    parede: Parede                 # o perfil da parede, no s dela

    @property
    def linha(self) -> LinhaCentro:
        return self.varredura.linha

    @property
    def s0(self) -> float:
        """Onde ela começa, no s do domínio [m]."""
        return self.emendas[0]


def _alvo_nela(dom: Dominio, linha: LinhaCentro, emendas: Sequence[float]) -> tuple[float, float] | None:
    """O pedaço do alvo que está entre a primeira e a última emenda, no s da linha da perna: uma emenda cai na mesma emenda, ao
    bit. None quando não há."""
    a, b = max(dom.s0_alvo, emendas[0]), min(dom.s1_alvo, emendas[-1])
    if a >= b:
        return None
    exatas = dict(zip(emendas, linha.s))
    return tuple(exatas.get(s, s - emendas[0]) for s in (a, b))


def alvo_na_perna(perna: Perna, dom: Dominio) -> tuple[float, float] | None:
    """O pedaço da perna que é do alvo, no s dela [m]: num alvo que é um tê, a zona inclinada."""
    if perna.comeco is not None and perna.comeco.no_alvo:
        return 0.0, perna.plana0
    if perna.fim is not None and perna.fim.no_alvo:
        return perna.plana1, perna.linha.comprimento
    return _alvo_nela(dom, perna.linha, perna.emendas)


def _parede(dom: Dominio, linha: LinhaCentro, emendas: Sequence[float]) -> Parede:
    """O perfil da parede da perna: os tubos e os cones dela, com os cordões das soldas no lugar."""
    retas = [Pedaco(linha.s[i], linha.s[i + 1], seg.d0 / 2.0, seg.d1 / 2.0) for i, seg in enumerate(linha.segmentos)]
    exatas = dict(zip(emendas, linha.s))
    for c in dom.componentes:
        if c.cordao is None or not emendas[0] <= c.s0 < emendas[-1]:
            continue
        a, b = (exatas.get(s, s - emendas[0]) for s in (c.s0, c.s1))
        antes = [p for p in retas if p.s0 < a]              # o cordão está em volta de uma emenda: nenhum pedaço o contém
        depois = [p for p in retas if p.s1 > b]
        raio = antes[-1].raio1
        retas = [*antes[:-1], replace(antes[-1], s1=a), Pedaco(a, b, raio, raio, c.cordao), replace(depois[0], s0=b), *depois[1:]]
    return juntar(retas)


def _fim_da_zona(te: TeNoDominio, canto: float, sentido: float, ponta: float, obstaculos: Sequence[float],
                 do_alvo: Sequence[float]) -> float:
    """Até onde vai a zona inclinada que passa pelo `canto` da boca e se afasta do nó no `sentido` (1 ou −1) da linha. `ponta`: a
    outra ponta da perna; `obstaculos`: o que divide o espaço com ela."""
    def espaco(x: float) -> float:
        return (x - canto) * sentido

    minimo = MARGEM_MINIMA_D * te.d
    limite, parte = min([(espaco(ponta), 1.0), *((espaco(x) / 2.0, 0.5) for x in obstaculos)])
    if limite < minimo:
        falta = (minimo - limite) / parte
        if te.componente.numero is None:
            raise ErroEntrada("erro.cfd.malha_te_perto", falta=falta)
        raise ErroEntrada("erro.cfd.malha_te_perto_no", n=te.componente.numero, falta=falta)
    fim = canto + sentido * min(limite, MARGEM_D * te.d)
    return min([fim, *(x for x in do_alvo if espaco(x) >= minimo)], key=espaco)


def _por_as_zonas(dom: Dominio, varredura: Varredura, emendas: tuple[float, ...], comeco: TeNoDominio | None,
                  fim: TeNoDominio | None) -> Perna:
    linha = varredura.linha
    comprimento = linha.comprimento
    parede = _parede(dom, linha, emendas)
    canto0 = 0.0 if comeco is None else comeco.canto(comeco.inclinacoes.sai)
    canto1 = comprimento if fim is None else comprimento - fim.canto(fim.inclinacoes.chega)
    alvo = _alvo_nela(dom, linha, emendas) or ()
    quinas = list(parede.quinas)
    for s, haste in sondas(dom):
        if emendas[0] <= s < emendas[-1]:
            meia, _nucleo, _altura = forma.medidas(haste, dom.linha.diametro(s))
            quinas += [s - emendas[0] - meia, s - emendas[0] + meia]
    plana0, plana1 = 0.0, comprimento
    if comeco is not None:
        plana0 = _fim_da_zona(comeco, canto0, 1.0, comprimento, [*quinas, *([canto1] if fim is not None else [])],
                              () if comeco.no_alvo else alvo)
    if fim is not None:
        plana1 = _fim_da_zona(fim, canto1, -1.0, 0.0, [*quinas, *([canto0] if comeco is not None else [])],
                              () if fim.no_alvo else alvo)
    return Perna(varredura, emendas, comeco, fim, plana0, plana1, parede)


def sondas(dom: Dominio) -> list[tuple[float, Haste]]:
    """(o s do eixo da haste, no domínio, ela) de cada sonda com o diâmetro dado."""
    return [((c.s0 + c.s1) / 2.0, c.haste) for c in dom.componentes if c.haste is not None]


def pernas(dom: Dominio) -> list[Perna]:
    """As pernas da linha de centro, da entrada à saída; entre duas seguidas há um tê ou um choke."""
    linha = dom.linha
    segs, inicio, cortes = linha.segmentos, orientar(linha, dom.s0_alvo, dom.s1_alvo, next(iter(sondas(dom)), None)), dobras(linha)
    limites = [0, *cortes, len(segs)]
    varreduras = [Varredura(LinhaCentro(segs[a:b]) if cortes else linha, inicio[a:b]) for a, b in zip(limites, limites[1:])]
    tes: list[TeNoDominio | None] = []
    for k, antes in zip(cortes, varreduras):
        componente = next(c for c in dom.componentes if c.s_no == linha.s[k])
        if componente.choke is not None:
            tes.append(None)
            continue
        sai = segs[k].peca.tangente(0.0)
        quarto, sobra = antes.quarto_do_te(sai)
        if abs(sobra) > FOLGA_QUARTO:
            raise ErroEntrada("erro.cfd.malha_tes_girados", n=componente.numero, angulo=math.degrees(abs(sobra)))
        delta = angulo_entre(antes.linha.tangente(antes.linha.comprimento), sai)
        if not DELTA_MINIMO - FOLGA_QUARTO <= delta <= math.pi - DELTA_MINIMO + FOLGA_QUARTO:
            raise ErroEntrada("erro.cfd.malha_te_angulo", n=componente.numero, angulo=math.degrees(delta),
                              minimo=math.degrees(DELTA_MINIMO), maximo=180.0 - math.degrees(DELTA_MINIMO))
        tes.append(TeNoDominio(componente, quarto, delta, segs[k].d0, dom.s0_alvo < componente.s_no < dom.s1_alvo))
    return [_por_as_zonas(dom, varredura, linha.s[a:b + 1], antes, depois)
            for varredura, a, b, antes, depois in zip(varreduras, limites, limites[1:], [None, *tes], [*tes, None])]


def linha_cega(chega: Perna) -> Varredura:
    """A linha da perna cega do tê em que a perna `chega` acaba, do nó ao fundo, com a seção do tronco."""
    linha, te = chega.linha, chega.fim
    no, tronco, e1, _e2 = chega.varredura.em(linha.comprimento)
    peca = Reta(no, tronco, te.componente.fundo)
    return Varredura(LinhaCentro([Segmento(peca, TUBO, te.componente.item, te.d, te.d)]), [e1])
