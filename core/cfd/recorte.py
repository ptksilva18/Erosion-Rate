"""O CORTE: o pedaço da linha de centro que vira o domínio do CFD, em volta do ponto quente, com os componentes reais que
caem dentro dele.

Parte de [s0 − L_montante, s1 + L_jusante], com s0 e s1 as pontas do alvo (core/cfd/alvo.py) e os comprimentos de
core/cfd/comprimentos.py, e se ALONGA até valer tudo isto:

  1. nenhum componente fica cortado no meio;
  2. entre a entrada e o primeiro componente há pelo menos L_reto de tubo reto: a entrada reciclada copia o escoamento de um
     plano adiante, um componente entre os dois entraria na cópia, e um logo depois do plano já mexe nele
     (core/cfd/comprimentos.py);
  3. entre o fim do último componente e a saída há pelo menos L_jusante.

Alongar pode trazer mais um componente para dentro, e a conferência recomeça com ele. Encurtar, nunca.

Onde a linha acaba antes, o corte segue com tubo reto do mesmo diâmetro, na direção da ponta (`extensao_montante` e
`extensao_jusante`), com aviso. Num riser, que é curvo o tempo todo, a entrada ganha L_reto de tubo reto tangente à linha
(`reto_entrada`), porque a reciclagem precisa dele; o comprimento a montante pedido continua inteiro na curva real.

O componente mais perto que ficou de fora, a montante, sai com a distância dele à entrada: a entrada reciclada dá o
escoamento de um tubo reto muito longo, e um componente logo antes dela ainda o perturbaria. Mais perto que o comprimento de
entrada de Bhatti e Shah, vai com aviso, que diz o comprimento a montante que o traz para dentro.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace

from core.cfd.alvo import PontoQuente
from core.cfd.comprimentos import Comprimentos
from core.cfd.linha_centro import EXTENSAO, RISER, LinhaCentro, Reta, Segmento
from core.cfd.tracado import Componente, Tracado
from core.dnv.avisos import Aviso, ErroEntrada
from core.geometria.malha3d import diferenca, vezes


@dataclass(frozen=True)
class Peca:
    """Um pedaço do domínio com o s [m] da entrada dele: o tipo, o item da base, o menor raio de curvatura e os diâmetros
    nas pontas."""

    tipo: str
    item: int | None
    s0: float
    s1: float
    raio: float
    d0: float
    d1: float


@dataclass(frozen=True)
class Dominio:
    """O domínio com o s [m] contado da ENTRADA dele."""

    linha: LinhaCentro
    componentes: tuple[Componente, ...]     # os que estão dentro, com s0 e s1 no s do domínio
    s0_alvo: float
    s1_alvo: float
    base0: float                            # o pedaço da linha da base que está dentro, no s dela
    base1: float
    extensao_montante: float                # o tubo reto posto antes da linha da base (inclui `reto_entrada`) [m]
    extensao_jusante: float
    reto_entrada: float                     # a parte dele que só existe para a reciclagem [m]
    fora: Componente | None                 # o componente a montante mais perto que ficou de fora
    distancia_fora: float | None            # do fim dele à entrada [m]
    avisos: tuple[Aviso, ...] = ()

    @property
    def l_montante(self) -> float:
        return self.s0_alvo

    @property
    def l_alvo(self) -> float:
        return self.s1_alvo - self.s0_alvo

    @property
    def l_jusante(self) -> float:
        return self.linha.comprimento - self.s1_alvo

    def pecas(self) -> list[Peca]:
        """As peças do domínio, da entrada à saída, para a tela: os segmentos seguidos do mesmo tipo e do mesmo item
        numa só (o riser tem um segmento por intervalo entre pontos; a extensão, um de cada lado de uma solda)."""
        saida: list[Peca] = []
        for i, seg in enumerate(self.linha.segmentos):
            s0, s1 = self.linha.s[i], self.linha.s[i + 1]
            raio = min(seg.peca.raio(0.0), seg.peca.raio(seg.comprimento))
            anterior = saida[-1] if saida else None
            if anterior is not None and anterior.tipo == seg.tipo and (seg.tipo == RISER or anterior.item == seg.item):
                saida[-1] = replace(anterior, s1=s1, raio=min(anterior.raio, raio), d1=seg.d1)
            else:
                saida.append(Peca(seg.tipo, seg.item, s0, s1, raio, seg.d0, seg.d1))
        return saida


def _entrada(componentes: tuple[Componente, ...], a: float, reto: float) -> float:
    """O s da entrada, no s da base (negativo antes do começo dela): as regras 1 e 2."""
    while True:
        dentro = [c.s0 for c in componentes if c.s1 >= a]
        if not dentro or not min(dentro) - reto < a:
            return a
        a = min(dentro) - reto


def _saida(componentes: tuple[Componente, ...], b: float, jusante: float) -> float:
    """O s da saída: as regras 1 e 3."""
    while True:
        dentro = [c.s1 for c in componentes if c.s0 < b]
        if not dentro or not max(dentro) + jusante > b:
            return b
        b = max(dentro) + jusante


def _reto_na_entrada(linha: LinhaCentro, a: float, extensao: float, reto: float, s0_alvo: float) -> float:
    """O tubo reto que falta para haver L_reto de reta entre a entrada e o alvo, com `extensao` já posta antes de s = a."""
    falta = reto - extensao
    if falta <= 0.0 or (a + falta <= s0_alvo and linha.so_retas(a, a + falta)):
        return 0.0
    return falta


def _para_o_dominio(linha: LinhaCentro, base0: float, base1: float, nova: LinhaCentro, desvio: int
                    ) -> Callable[[float], float]:
    """O s da base → o s do domínio. Uma emenda da base cai na MESMA emenda do domínio, ao bit: um arredondamento ali
    poria um fio do componente vizinho dentro do alvo. `desvio`: quantos segmentos vêm antes do primeiro da base."""
    emendas = [base0, *(s for s in linha.s if base0 < s < base1), base1]
    exatas = dict(zip(emendas, nova.s[desvio:]))
    ext = nova.s[desvio]
    return lambda s: exatas[s] if s in exatas else ext + (s - base0)


def recortar(tracado: Tracado, alvo: PontoQuente, c: Comprimentos, isolado: bool) -> Dominio:
    linha = tracado.linha
    pedido0, pedido1 = alvo.s0 - c.l_montante, alvo.s1 + c.l_jusante
    # a reciclagem não pode ter o alvo no meio; no riser, quem a garante é o tubo reto posto na entrada
    inicio = pedido0 if tracado.s_pontos else min(pedido0, alvo.s0 - c.l_reto)
    a = _entrada(tracado.componentes, inicio, c.l_reto)
    b = _saida(tracado.componentes, pedido1, c.l_jusante)
    base0, base1 = max(a, 0.0), min(b, linha.comprimento)
    ext0, ext1 = base0 - a, b - base1
    reto = _reto_na_entrada(linha, base0, ext0, c.l_reto, alvo.s0)
    ext0 += reto
    segmentos = linha.recortar(base0, base1)
    if ext0 > 0.0:
        t = segmentos[0].peca.tangente(0.0)
        d = segmentos[0].d0
        segmentos.insert(0, Segmento(Reta(diferenca(segmentos[0].peca.ponto(0.0), vezes(ext0, t)), t, ext0), EXTENSAO,
                                     None, d, d))
    if ext1 > 0.0:
        ultimo = segmentos[-1]
        segmentos.append(Segmento(Reta(ultimo.peca.ponto(ultimo.comprimento), ultimo.peca.tangente(ultimo.comprimento),
                                       ext1), EXTENSAO, None, ultimo.d1, ultimo.d1))
    for seg in segmentos:
        menor = min(seg.peca.raio(0.0), seg.peca.raio(seg.comprimento))
        if menor <= max(seg.d0, seg.d1) / 2.0:   # a parede de dentro da curva não existe: não há tubo a simular
            raise ErroEntrada("erro.cfd.raio_furo", r=menor, d=seg.d0)

    nova = LinhaCentro(segmentos)
    no_dominio = _para_o_dominio(linha, base0, base1, nova, 1 if ext0 > 0.0 else 0)
    dentro = tuple(replace(k, s0=no_dominio(k.s0), s1=no_dominio(k.s1),
                           s_no=None if k.s_no is None else no_dominio(k.s_no))
                   for k in tracado.componentes if k.s1 >= a and k.s0 < b)
    de_fora = [k for k in tracado.componentes if k.s1 < a]
    fora = max(de_fora, key=lambda k: k.s1) if de_fora else None
    distancia = None if fora is None else a - fora.s1
    dominio = Dominio(nova, dentro, no_dominio(alvo.s0), no_dominio(alvo.s1), base0, base1, ext0, ext1,
                      reto, fora, distancia)
    # o comprimento a montante que traria o componente de fora para dentro, com a reciclagem antes dele
    traz = None if fora is None else (alvo.s0 - fora.s0 + c.l_reto) / c.d
    return replace(dominio, avisos=_avisos(dominio, c, pedido0 - a, b - pedido1, isolado, traz))


def _avisos(dom: Dominio, c: Comprimentos, mais0: float, mais1: float, isolado: bool,
            traz: float | None) -> tuple[Aviso, ...]:
    """`mais0` e `mais1`: quanto as três regras alongaram o corte a montante e a jusante [m]; `traz`: o comprimento a
    montante que põe o componente de fora dentro do corte [D]."""
    avisos = []
    if mais0 > 0.0:
        avisos.append(Aviso("aviso.cfd.montante_alongado", {"mais": mais0, "reto": c.l_reto}))
    if mais1 > 0.0:
        avisos.append(Aviso("aviso.cfd.jusante_alongado", {"mais": mais1}))
    if isolado:
        avisos.append(Aviso("aviso.cfd.isolado", {}))
    else:
        posto = dom.extensao_montante - dom.reto_entrada
        if posto > 0.0:
            avisos.append(Aviso("aviso.cfd.extensao_montante", {"valor": posto}))
        if dom.extensao_jusante > 0.0:
            avisos.append(Aviso("aviso.cfd.extensao_jusante", {"valor": dom.extensao_jusante}))
    if dom.reto_entrada > 0.0:
        avisos.append(Aviso("aviso.cfd.reto_entrada", {"valor": dom.reto_entrada}))
    if dom.fora is not None and c.l_desenvolvimento is not None and dom.distancia_fora < c.l_desenvolvimento:
        avisos.append(Aviso("aviso.cfd.fora_perto", {"componente": dom.fora.chave, "n": dom.fora.numero,
                                                     "distancia": dom.distancia_fora, "l_h": c.l_desenvolvimento,
                                                     "traz": traz}))
    return tuple(avisos)
