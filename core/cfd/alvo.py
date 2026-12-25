"""O REGISTRO DOS PONTOS QUENTES: onde a conta que o programa já fez diz que a erosão é maior, em ordem, com o lugar de
cada um na linha de centro. Nenhuma física nova: os números são os da análise base.

A ordem é a da perda anual E_L,y (no empate, ou sem areia, a relativa E_L,m; depois, a ordem do escoamento):
  rota        todos os componentes, e não só o pior;
  riser       com o raio do perfil na conta, todos os pontos calculados, cada um com o raio dele; com o MBR de projeto, a
              conta é uma só para a linha inteira, e a ordem é a do raio do perfil, do menor para o maior;
  componente  a análise de erosão isolada: ela mesma.

O lugar esperado do impacto (`lugar`) sai da geometria do modelo do componente, e é onde a malha será mais fina:
  curva e flexível  no extradorso, a um ângulo central α do começo da curva, com tan α = 1/√(2R) — onde uma partícula que
                    segue reta bate com o ângulo do modelo (core/geometria/componentes/curva.py). Quando a deflexão δ é
                    menor que α, a reta passa da curva e bate no tubo a jusante: o lugar fica no fim dela, com aviso;
  ponto de riser    no extradorso, no próprio ponto (o raio da conta é o dele);
  tê cego           o meio do fundo cego, na direção do tronco: o comprimento da perna cega é uma entrada da análise;
  redução           o cone, em volta (o meio dele, no eixo);
  solda             em volta, no pé do cordão (no eixo): o de montante quando a conta é a da face dele, porque ali a parede
                    faz com o escoamento o ângulo do modelo, e o de jusante quando é a da parede a jusante;
  sonda             o meio da face da ponta da haste; sem o diâmetro dela, o ponto da sonda no eixo;
  choke             as paredes todas da guarnição e do corpo (no eixo da gaiola, à altura da linha de entrada): a areia bate em muitas;
  trecho reto       em volta, no meio da parte reta.

A região do alvo na linha de centro (`s0` a `s1`): a do componente, quando ele tem comprimento (o arco da curva, a boca do
tê, o cone, o diâmetro da haste de uma sonda); na solda, o cordão e L_ALVO_SOLDA_D diâmetros de parede a jusante dele, sem entrar no componente seguinte: ali o
escoamento que descolou no cordão volta a encostar; um ponto, na sonda sem o diâmetro; no trecho reto, L_ALVO_RETO_D diâmetros no meio dele,
sem passar das pontas; no ponto de um riser, o arco

    L = 2·R·θ,      cos θ = (R − D/2)/(R + D/2),    isto é   θ = atan2(√(2·R·D), R − D/2)

que é o da maior corda reta que cabe no furo (ela toca a parede de dentro e bate na de fora a θ de cada lado): o trecho em
que uma partícula vinda reta ainda pode bater na parede de fora. O usuário pode dar outro comprimento nos dois últimos.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

from core.cfd.caso_choke import GALERIA
from core.cfd.caso_cfd import COMPONENTE, PONTO, CasoCFD, Identidade
from core.cfd.cordao import SOLDAS
from core.cfd.linha_centro import Arco
from core.cfd.tracado import Componente, Tracado
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from core.dnv.componentes.curva import angulo_impacto
from core.dnv.resultado import Resultado
from core.dnv.riser import ResultadoRiser
from core.dnv.rota import ResultadoRota
from core.geometria.malha3d import Ponto3, soma, vezes
from core.geometria.rota import TRECHO, TUBO_RETO

L_ALVO_RETO_D = 10.0   # o alvo num trecho reto (a perda é a mesma no trecho todo): um comprimento de trabalho, editável
L_ALVO_SOLDA_D = 1.0   # a parede do alvo a jusante de um cordão
# por que o ponto está no registro (as chaves «cfd.motivo.<x>» em idiomas/)
MAIOR_PERDA, PERDA, MENOR_RAIO, RAIO, ISOLADO = "maior_perda", "perda", "menor_raio", "raio", "isolado"
# a parede em que o impacto se espera (as chaves «cfd.parede.<x>»)
PAREDES = {"curva": "extradorso", "flexivel": "carcaca", "te_cego": "fundo_cego", "reducao": "cone",
           TUBO_RETO: "em_volta", "solda_face": "face_solda", "solda_jusante": "jusante_solda", "sonda": "face_sonda", GALERIA: "choke"}


@dataclass(frozen=True)
class PontoQuente:
    posicao: int              # 1 = o primeiro da ordem
    identidade: Identidade
    fim: int                  # o nó em que o trecho acaba (nos outros, igual a identidade.inicio)
    item: int                 # o índice na base (o da cor dos desenhos)
    motivo: str
    parede: str
    e_ly_mm_ano: float | None
    e_lm_mm_ton: float
    raio: float | None        # o raio de curvatura da conta [m] (a curva, o flexível, o ponto do riser)
    s: float                  # o lugar do impacto na linha de centro [m]
    lugar: Ponto3             # o ponto da parede em que ele se espera (ou o do eixo: o docstring do módulo)
    s0: float                 # a região do alvo na linha de centro [m]
    s1: float
    alem_da_curva: float | None = None   # o α do modelo [°], quando passa da deflexão da curva


def corda_reta(raio: float, d: float) -> float:
    """2·R·θ: o arco da linha de centro debaixo da maior corda reta que cabe no furo [m] (o docstring do módulo)."""
    if raio <= d / 2.0:
        raise ErroEntrada("erro.cfd.raio_furo", r=raio, d=d)
    return 2.0 * raio * math.atan2(math.sqrt(2.0 * raio * d), raio - d / 2.0)


def _na_curva(tracado: Tracado, c: Componente, raio: float, d: float) -> tuple[float, Ponto3, float | None]:
    """(s, o ponto no extradorso, o α que passou da curva ou None)."""
    arco = next(seg.peca for seg in tracado.linha.segmentos if seg.item == c.item and isinstance(seg.peca, Arco))
    alfa = angulo_impacto(raio / d)
    local = min(raio * alfa, arco.comprimento)
    lugar = soma(arco.ponto(local), vezes(-d / 2.0, arco.normal(local)))
    return c.s0 + local, lugar, math.degrees(alfa) if alfa > arco.angulo else None


def _do_componente(tracado: Tracado, c: Componente, caso: Caso
                   ) -> tuple[float, Ponto3, float | None, float | None]:
    """(s, o lugar, o raio da conta, o α que passou da curva) de um componente que não é o trecho reto."""
    linha, d = tracado.linha, caso.d
    if c.chave in ("curva", "flexivel"):
        raio = caso.r * d if c.chave == "curva" else caso.mbr
        s, lugar, passou = _na_curva(tracado, c, raio, d)
        return s, lugar, raio, passou
    if c.chave == "te_cego":
        return c.s_no, soma(linha.ponto(c.s_no), vezes(c.fundo, linha.tangente(c.s0))), None, None
    if c.choke is not None:
        return c.s_no, linha.ponto(c.s_no), None, None
    if c.haste is not None:
        s = (c.s0 + c.s1) / 2.0
        return s, soma(linha.ponto(s), vezes(c.haste.ponta, c.haste.direcao(linha.tangente(s)))), None, None
    s = {"solda_face": c.s0, "solda_jusante": c.s1}.get(c.chave, (c.s0 + c.s1) / 2.0)
    na_linha = linha.dentro(s)     # o pé de um cordão no primeiro ou no último nó passa da ponta da linha
    return s, soma(linha.ponto(na_linha), vezes(s - na_linha, linha.tangente(na_linha))), None, None


def _regiao(tracado: Tracado, c: Componente, d: float) -> tuple[float, float]:
    """(s0, s1) do alvo que é um componente."""
    if c.chave not in SOLDAS:
        return c.s0, c.s1
    seguintes = [k.s0 for k in tracado.componentes if k.s0 >= c.s1 and k is not c]
    return c.s0, min([c.s1 + L_ALVO_SOLDA_D * d, *seguintes])


def _no_trecho(tracado: Tracado, a: float, b: float, cfd: CasoCFD, d: float) -> tuple[float, float, float]:
    """(s, s0, s1) do alvo num trecho reto, no meio dele."""
    meio = (a + b) / 2.0
    comprimento = (cfd.l_alvo_d if cfd.l_alvo_d is not None else L_ALVO_RETO_D) * d
    if comprimento >= b - a:
        return meio, a, b
    return meio, meio - comprimento / 2.0, meio + comprimento / 2.0


def _da_rota(tracado: Tracado, res: ResultadoRota, cfd: CasoCFD) -> list[PontoQuente]:
    trechos = {item: (a, b) for item, a, b in tracado.trechos}
    componentes = {c.item: c for c in tracado.componentes}
    saida = []
    for i, calculado in enumerate(res.itens):
        item, caso, r = calculado.item, calculado.caso, calculado.resultado
        identidade = Identidade(item.tipo, item.inicio, item.componente)
        raio = passou = None
        if item.tipo == TRECHO:
            if i not in trechos:   # os componentes das duas pontas tomaram o trecho todo: não há tubo reto ali
                continue
            s, s0, s1 = _no_trecho(tracado, *trechos[i], cfd, caso.d)
            lugar = tracado.linha.ponto(s)
        else:
            c = componentes[i]
            s, lugar, raio, passou = _do_componente(tracado, c, caso)
            s0, s1 = _regiao(tracado, c, caso.d)
        saida.append(PontoQuente(0, identidade, item.fim, i, PERDA, PAREDES[item.componente], r.e_ly_mm_ano,
                                 r.e_lm_mm_ton, raio, s, lugar, s0, s1, passou))
    return _em_ordem(saida)


def _do_isolado(tracado: Tracado, caso: Caso, r: Resultado, cfd: CasoCFD) -> list[PontoQuente]:
    raio = passou = None
    if tracado.componentes:
        c = tracado.componentes[0]
        s, lugar, raio, passou = _do_componente(tracado, c, caso)
        s0, s1 = _regiao(tracado, c, caso.d)
    else:
        _item, a, b = tracado.trechos[0]
        s, s0, s1 = _no_trecho(tracado, a, b, cfd, caso.d)
        lugar = tracado.linha.ponto(s)
    return [PontoQuente(1, Identidade(COMPONENTE, 1, caso.componente), 1, 0, ISOLADO, PAREDES[caso.componente],
                        r.e_ly_mm_ano, r.e_lm_mm_ton, raio, s, lugar, s0, s1, passou)]


def _do_riser(tracado: Tracado, res: ResultadoRiser, cfd: CasoCFD) -> list[PontoQuente]:
    d = res.caso_base.d
    linha = tracado.linha

    def ponto(numero: int, raio: float, r: Resultado, motivo: str) -> PontoQuente:
        s = tracado.s_pontos[numero - 1]
        meia = (cfd.l_alvo_d * d if cfd.l_alvo_d is not None else corda_reta(raio, d)) / 2.0
        normal = linha.normal(s)
        if normal is None:   # o arco a jusante do ponto saiu reto: o de montante diz para onde a linha curva
            anterior = next(seg for i, seg in enumerate(linha.segmentos) if linha.s[i + 1] == s)
            normal = anterior.peca.normal(anterior.comprimento)
        lugar = soma(linha.ponto(s), vezes(-d / 2.0, normal))
        return PontoQuente(0, Identidade(PONTO, numero, "flexivel"), numero, numero - 1, motivo, PAREDES["flexivel"],
                           r.e_ly_mm_ano, r.e_lm_mm_ton, raio, s, lugar, s - meia, s + meia)

    if res.pontos:
        return _em_ordem([ponto(p.ponto.numero, p.ponto.r, p.resultado, PERDA) for p in res.pontos])
    finitos = [p for p in res.perfil.pontos if p.r is not None and math.isfinite(p.r)]
    if not finitos:
        raise ErroEntrada("erro.riser.sem_raio")
    por_raio = sorted(finitos, key=lambda p: p.r)
    return [replace(ponto(p.numero, p.r, res.base, MENOR_RAIO if i == 1 else RAIO), posicao=i)
            for i, p in enumerate(por_raio, start=1)]


def _em_ordem(pontos: list[PontoQuente]) -> list[PontoQuente]:
    """Da maior perda para a menor (a ordenação guarda a ordem da base no empate)."""
    ordem = sorted(pontos, key=lambda p: (-(p.e_ly_mm_ano if p.e_ly_mm_ano is not None else 0.0), -p.e_lm_mm_ton))
    return [replace(p, posicao=i, motivo=MAIOR_PERDA if i == 1 else PERDA) for i, p in enumerate(ordem, start=1)]


def registrar(tracado: Tracado, objeto: object, resultado: object, cfd: CasoCFD) -> list[PontoQuente]:
    """O registro da base, na ordem (o docstring do módulo). `objeto` e `resultado`: os da análise base calculada."""
    if isinstance(resultado, ResultadoRota):
        return _da_rota(tracado, resultado, cfd)
    if isinstance(resultado, ResultadoRiser):
        return _do_riser(tracado, resultado, cfd)
    return _do_isolado(tracado, objeto, resultado, cfd)


def escolher(registro: list[PontoQuente], identidade: Identidade | None) -> PontoQuente:
    """O ponto da identidade, ou o 1.º sem ela. Um alvo que a base não tem mais (a rota mudou) é recusado: outro no
    lugar dele, em silêncio, mandaria simular o componente errado."""
    if identidade is None:
        return registro[0]
    for ponto in registro:
        if ponto.identidade == identidade:
            return ponto
    raise ErroEntrada("erro.cfd.alvo_sumiu", n=identidade.inicio, componente=identidade.componente)
