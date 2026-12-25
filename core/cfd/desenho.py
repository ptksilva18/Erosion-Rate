"""Os desenhos 2D da análise de CFD, como peças do domínio (core/geometria/primitivas.py), sem Qt.

O REGISTRO (`desenhar_registro`): a base (o isométrico da rota ou o perfil do riser, sem as cotas), com os pontos quentes
numerados na ordem do registro e o corte por cima, numa faixa larga (o estilo «corte»). Só o alvo e os primeiros da ordem que
não caem uns por cima dos outros levam número (`marcados`); a lista inteira está na legenda e na aba Results. Cada número tem
o nome dele (`ident_ponto`): a tela o deixa arrastar e, com um clique, escolher o alvo. O número do ponto quente fica do lado
de fora da linha, e o do nó em que ele está, do outro lado: juntos, um cairia por cima do outro ou por baixo da marca.

O CORTE (`desenhar_corte`): o domínio em ESCALA. Quando a linha de centro inteira cabe num plano (`plano_da_linha`), o papel é
esse plano: as paredes saem a D/2 da linha de centro (as de um arco são arcos de raio R ± D/2; as da catenária, a curva
paralela por pontos; as do tê se cruzam nos cantos da boca, core/cfd/tracado.py, e a perna cega vai até o fundo dela). O cordão
de uma solda sai na forma dele, nas duas paredes (core/cfd/cordao.py), e a haste de uma sonda, na dela
(core/cfd/desenho_haste.py). Um choke sai cortado pelo plano dos eixos da linha de entrada e da gaiola (core/cfd/desenho_choke.py). Um plano vertical
aparece com a vertical para cima; um horizontal, visto de cima. Uma linha que não cabe num plano sai na projeção isométrica
(core/geometria/isometrico.py), só com a linha de centro. Nos dois, as cotas levam o comprimento ao longo da linha de centro,
que numa parte curva é maior que a distância entre as duas pontas da cota.

Os tamanhos que não são dado (o afastamento das cotas e dos textos, as setas) são frações da extensão: esquemáticos.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

from core.cfd.alvo import PontoQuente
from core.cfd.caso_cfd import Identidade
from core.cfd.desenho_choke import no_corte
from core.cfd.desenho_haste import sombra
from core.cfd.dominio import ResultadoCFD
from core.cfd.haste import SONDA
from core.cfd.linha_centro import Arco as ArcoLinha
from core.cfd.linha_centro import CHOKE, VERTICAL, LinhaCentro, Reta, Segmento, angulo_entre
from core.cfd.recorte import Dominio
from core.cfd.tracado import Componente
from core.dnv.riser import ResultadoRiser
from core.dnv.rota import ResultadoRota
from core.geometria import desenho_riser, isometrico
from core.geometria.malha3d import Ponto3, diferenca, escalar, norma, soma, unitario, vetorial, vezes
from core.geometria.primitivas import Arco, Cota, Desenho, Junta, Linha, Marca, Poligono, Ponto, Rotulo, Seta
from core.geometria.rota import NO

N_MARCADOS = 10            # quantos pontos quentes, no máximo, levam número no desenho da base
PASSO_GRAUS = 2.0          # a maior mudança de direção de uma corda, numa curva desenhada por pontos
TOL_PLANO = 1.0e-9         # quanto uma direção unitária pode sair do plano (o arredondamento das coordenadas)
FRACAO_COTA = 0.06         # o afastamento das cotas à parede do tubo, em fração da extensão do desenho
FRACAO_NOME = 0.10         # quanto os nomes, no corte, ficam além das cotas, idem
FRACAO_TEXTO = 0.04        # o afastamento dos números dos pontos quentes à linha, idem
FRACAO_ENTRE = 0.07        # a menor distância entre dois pontos com número, idem
FRACAO_SETA = 0.08         # o comprimento das setas do escoamento, idem
CORTE = "corte"            # o estilo da faixa do corte
COTAS = (("cota:montante", "des.cota.cfd.montante"), ("cota:alvo", "des.cota.cfd.alvo"),
         ("cota:jusante", "des.cota.cfd.jusante"))


def ident_ponto(p: PontoQuente) -> str:
    """O nome do número de um ponto quente no arranjo: o lugar dele na base, que não muda quando a ordem muda."""
    return f"quente:{p.identidade.tipo}:{p.identidade.inicio}"


def ident_corte(nome: str, alvo: PontoQuente) -> str:
    """O nome de um texto ou de uma cota do corte no arranjo. Cada alvo tem o seu corte: arrastar uma cota num deles não a
    tira do lugar no corte de outro."""
    return f"{nome}@{alvo.identidade.tipo}:{alvo.identidade.inicio}"


def marcados(registro: list[PontoQuente], alvo: PontoQuente, lugares: dict[Identidade, Ponto],
             distancia: float) -> list[PontoQuente]:
    """Os pontos que levam número no desenho da base: o alvo e, na ordem do registro, os que ficam a pelo menos `distancia`
    no papel de todos os já postos, até N_MARCADOS. Num riser os primeiros são vizinhos, e os números cairiam uns por cima
    dos outros."""
    saida = [alvo]
    for p in registro:
        if len(saida) == N_MARCADOS:
            break
        if all(math.dist(lugares[p.identidade], lugares[q.identidade]) >= distancia for q in saida):
            saida.append(p)
    return sorted(saida, key=lambda p: p.posicao)


# ---- onde os textos ficam ----------------------------------------------------------------------------------------
def _direcao(v: Ponto) -> Ponto:
    n = math.hypot(*v)
    return (v[0] / n, v[1] / n) if n > 0.0 else (1.0, 0.0)   # uma reta que o papel vê de ponta: qualquer direção serve


def _esquerda(v: Ponto) -> Ponto:
    """A direção 90° à esquerda de `v` no papel."""
    return -v[1], v[0]


def para_fora(entra: Ponto, sai: Ponto) -> Ponto:
    """O lado de fora da linha no papel, unitário, entre as direções em que ela entra num lugar e sai dele. Onde ela dobra, o
    oposto do lado para que ela vira; onde ela é reta, para cima, ou para a esquerda quando ela é quase vertical."""
    (ax, ay), (bx, by) = _direcao(entra), _direcao(sai)
    if math.hypot(ax - bx, ay - by) > TOL_PLANO:
        return _direcao((ax - bx, ay - by))
    nx, ny = _esquerda((ax, ay))
    return (nx, ny) if ny - nx / 2.0 > 0.0 else (-nx, -ny)


def encaixe(lado: Ponto) -> Ponto:
    """O encaixe de um texto posto do lado `lado` (unitário) do seu ponto: ele cresce para longe dele."""
    return (1.0 - lado[0]) / 2.0, (1.0 + lado[1]) / 2.0


def _escalar(a: Ponto, b: Ponto) -> float:
    return a[0] * b[0] + a[1] * b[1]


Nome = tuple[str, tuple[tuple[str, object], ...]]   # (a chave do texto, os campos dele)


def nome_componente(c: Componente) -> Nome:
    if c.numero is None:
        return "des.cfd.componente", (("componente", c.chave),)
    return "des.cfd.componente_no", (("componente", c.chave), ("n", c.numero))


def nome_alvo(res: ResultadoCFD) -> Nome:
    """O número do alvo e, quando ele é um componente do corte, o nome do componente."""
    n = ("n", res.alvo.posicao)
    c = next((c for c in res.dominio.componentes if c.item == res.alvo.item), None)
    if c is None:
        return "des.cfd.alvo", (n,)
    if c.numero is None:
        return "des.cfd.alvo_componente", (n, ("componente", c.chave))
    return "des.cfd.alvo_componente_no", (n, ("componente", c.chave), ("no", c.numero))


def _rotulo(onde: Ponto, lado: Ponto, longe: float, chave: str, campos: tuple[tuple[str, object], ...],
            ident: str) -> Rotulo:
    return Rotulo(onde, chave, campos, ident=ident, afastamento=(longe * lado[0], longe * lado[1]), encaixe=encaixe(lado))


# ---- o registro, por cima da base ------------------------------------------------------------------------------
def amostrar(seg: Segmento, passo_graus: float) -> list[float]:
    """Os s de um segmento por onde o desenho passa: as duas pontas e, numa curva, tantos no meio que entre dois seguidos a
    direção muda no máximo `passo_graus`."""
    if isinstance(seg.peca, Reta):
        return [0.0, seg.comprimento]
    if isinstance(seg.peca, ArcoLinha):
        giro = seg.peca.angulo
    else:   # a catenária: a curva mais fechada está numa das pontas
        giro = seg.comprimento / min(seg.peca.raio(0.0), seg.peca.raio(seg.comprimento))
    cordas = max(1, math.ceil(math.degrees(giro) / passo_graus))
    return [seg.comprimento * j / cordas for j in range(cordas)] + [seg.comprimento]


def _corte_na_rota(dom: Dominio) -> list[Ponto]:
    return [isometrico.projetar(seg.peca.ponto(s)) for seg in dom.linha.segmentos for s in amostrar(seg, PASSO_GRAUS)]


def _corte_no_riser(res: ResultadoCFD, papel: list[Ponto]) -> list[Ponto]:
    """O corte no plano desenvolvido (u, z) do perfil. Entre dois pontos do perfil, sobre a corda que o desenho mostra; as
    extensões, no prolongamento da ponta: o passo horizontal delas é |t_horizontal|, no sentido em que a linha anda no u."""
    dom, s = res.dominio, res.tracado.s_pontos
    adiante = 1.0 if s[-1] > s[0] else -1.0           # o u cresce do topo para o fundo, a ordem dos pontos do perfil
    ordem = sorted(range(len(s)), key=lambda i: s[i])

    def no_perfil(x: float) -> Ponto:
        for i, j in zip(ordem, ordem[1:]):
            if x <= s[j]:
                f = (x - s[i]) / (s[j] - s[i])
                return papel[i][0] + f * (papel[j][0] - papel[i][0]), papel[i][1] + f * (papel[j][1] - papel[i][1])
        return papel[ordem[-1]]

    pontos = [no_perfil(dom.base0), *(papel[i] for i in ordem if dom.base0 < s[i] < dom.base1), no_perfil(dom.base1)]

    def prolongar(onde: Ponto, t: Ponto3, quanto: float) -> Ponto:
        return onde[0] + adiante * math.hypot(t[0], t[1]) * quanto, onde[1] + t[2] * quanto

    if dom.extensao_montante > 0.0:
        pontos.insert(0, prolongar(pontos[0], dom.linha.tangente(0.0), -dom.extensao_montante))
    if dom.extensao_jusante > 0.0:
        pontos.append(prolongar(pontos[-1], dom.linha.tangente(dom.linha.comprimento), dom.extensao_jusante))
    return pontos


def desenhar_registro(res: ResultadoCFD) -> Desenho | None:
    """A base com os pontos quentes e o corte; None quando a base é um componente só (o corte já é ele)."""
    if isinstance(res.base, ResultadoRota):
        base = isometrico.desenhar(res.base.rota)
        faixa = _corte_na_rota(res.dominio)
        lugares = {p.identidade: isometrico.projetar(p.lugar) for p in res.registro}
        linha = res.tracado.linha
        nos = {isometrico.ident_no(p.identidade.inicio): p for p in res.registro if p.identidade.tipo == NO}

        def lado(p: PontoQuente) -> Ponto:
            return para_fora(*(isometrico.projetar(linha.tangente(linha.dentro(s))) for s in (p.s0, p.s1)))
    elif isinstance(res.base, ResultadoRiser):
        base = desenho_riser.desenhar_perfil(res.base.perfil)
        papel = [(p.u, p.z) for p in res.base.perfil.pontos]
        faixa = _corte_no_riser(res, papel)
        lugares = {p.identidade: papel[p.identidade.inicio - 1] for p in res.registro}
        nos = {}
        cordas = [(b[0] - a[0], b[1] - a[1]) for a, b in zip(papel, papel[1:])]

        def lado(p: PontoQuente) -> Ponto:   # a corda antes do ponto e a depois dele; nas pontas, a única que há
            i = p.identidade.inicio - 1
            return para_fora(cordas[max(i - 1, 0)], cordas[min(i, len(cordas) - 1)])
    else:
        return None
    des = Desenho("cfd_registro")
    # a faixa primeiro: o tubo sai por cima dela
    des.add(*(Linha(a, b, CORTE) for a, b in zip(faixa, faixa[1:]) if a != b))
    escala = isometrico.extensao([*faixa, *lugares.values()], res.dominio.linha.comprimento)
    longe = FRACAO_TEXTO * escala
    for peca in base.pecas:
        if isinstance(peca, Rotulo) and peca.ident in nos:   # o número do nó, do outro lado do ponto quente que está nele
            quente = nos[peca.ident]
            (x, y), onde = lado(quente), lugares[quente.identidade]
            peca = replace(peca, encaixe=encaixe((-x, -y)),
                           afastamento=(onde[0] - peca.ponto[0] - longe * x, onde[1] - peca.ponto[1] - longe * y))
        if not isinstance(peca, (Cota, Marca)):
            des.add(peca)
    for p in marcados(res.registro, res.alvo, lugares, FRACAO_ENTRE * escala):
        onde, no_alvo = lugares[p.identidade], p.identidade == res.alvo.identidade
        des.add(Marca(onde) if no_alvo else Junta(onde, p.item))
        des.add(_rotulo(onde, lado(p), longe, "des.cfd.alvo" if no_alvo else "des.cfd.ponto",
                        (("n", p.posicao),), ident_ponto(p)))
    des.notas += ["des.nota.cfd_faixa", "des.nota.cfd_clique"]
    return des


# ---- o corte, em escala ------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Plano:
    """O plano do desenho: a origem e os dois eixos do papel, unitários e perpendiculares."""

    origem: Ponto3
    x: Ponto3
    y: Ponto3

    def papel(self, p: Ponto3) -> Ponto:
        v = diferenca(p, self.origem)
        return escalar(v, self.x), escalar(v, self.y)

    def direcao(self, v: Ponto3) -> Ponto:
        return escalar(v, self.x), escalar(v, self.y)


def plano_da_linha(linha: LinhaCentro) -> Plano | None:
    """O plano em que a linha de centro inteira cabe (o docstring do módulo), ou None. Uma linha reta cabe em muitos: vale o
    vertical, ou, se ela mesma é vertical, o de x e z."""
    direcoes: list[Ponto3] = []
    for seg in linha.segmentos:
        direcoes += [seg.peca.tangente(0.0), seg.peca.tangente(seg.comprimento)]
        n = seg.peca.normal(0.0)
        if n is not None:   # meia volta: as duas tangentes são paralelas, e a normal diz o plano
            direcoes.append(n)
    t0 = direcoes[0]
    fora = next((c for c in (vetorial(t0, v) for v in direcoes) if norma(c) > TOL_PLANO), None)
    if fora is None:
        fora = vetorial(t0, VERTICAL)
        if norma(fora) <= TOL_PLANO:
            fora = (0.0, 1.0, 0.0)
    fora = unitario(fora)
    if any(abs(escalar(v, fora)) > TOL_PLANO for v in direcoes):
        return None
    origem = linha.ponto(0.0)
    return no_papel(fora, origem, t0, diferenca(linha.ponto(linha.comprimento), origem))


def no_papel(fora: Ponto3, origem: Ponto3, t0: Ponto3, avanco: Ponto3) -> Plano:
    """O papel no plano de normal `fora`. `t0`: a direção do escoamento no começo; `avanco`: do começo ao fim."""
    if abs(escalar(fora, VERTICAL)) <= TOL_PLANO:   # um plano vertical: a vertical para cima, o escoamento para a direita
        x = unitario(vetorial(VERTICAL, fora))
        return Plano(origem, vezes(-1.0, x) if escalar(avanco, x) < 0.0 else x, VERTICAL)
    if norma(vetorial(fora, VERTICAL)) <= TOL_PLANO:   # horizontal: visto de cima, a entrada para a direita
        return Plano(origem, t0, vetorial(VERTICAL, t0))
    return Plano(origem, t0, vetorial(fora, t0))


def _somar(p: Ponto, k: float, v: Ponto) -> Ponto:
    return p[0] + k * v[0], p[1] + k * v[1]


@dataclass(frozen=True)
class _Pontas:
    """Quanto cada parede de um segmento reto anda além das pontas dele [m] (negativo: para antes): os cantos de um tê."""

    esquerda0: float = 0.0
    esquerda1: float = 0.0
    direita0: float = 0.0
    direita1: float = 0.0


def _paredes_retas(des: Desenho, a: Ponto, b: Ponto, w: Ponto, r0: float, r1: float, p: _Pontas) -> None:
    n = _esquerda(w)
    comprimento = math.dist(a, b)
    for sinal, antes, depois in ((1.0, p.esquerda0, p.esquerda1), (-1.0, p.direita0, p.direita1)):
        if comprimento + antes + depois > 0.0:   # num tê isolado, uma das paredes não tem comprimento
            des.add(Linha(_somar(_somar(a, sinal * r0, n), -antes, w), _somar(_somar(b, sinal * r1, n), depois, w)))


def _paralela(plano: Plano, arco: ArcoLinha, afastamento: float, estilo: str) -> Arco:
    """O arco do papel paralelo à linha de centro, `afastamento` para fora da curva (negativo: para dentro)."""
    cx, cy = plano.papel(arco.centro)
    ax, ay = plano.papel(arco.inicio)
    tx, ty = plano.direcao(arco.direcao)
    inicio = math.atan2(ay - cy, ax - cx)
    anti_horario = (ax - cx) * ty - (ay - cy) * tx > 0.0
    fim = inicio + (arco.angulo if anti_horario else -arco.angulo)
    return Arco((cx, cy), arco.raio_curva + afastamento, min(inicio, fim), max(inicio, fim), estilo)


def _giros(plano: Plano, linha: LinhaCentro) -> list[float]:
    """O ângulo [rad] em que a linha dobra em cada emenda, positivo para a esquerda no papel; zero onde ela é tangente. Só
    um tê dobra a linha sem um arco (core/cfd/tracado.py)."""
    saida = [0.0]
    for antes, depois in zip(linha.segmentos, linha.segmentos[1:]):
        u, v = antes.peca.tangente(antes.comprimento), depois.peca.tangente(0.0)
        delta = angulo_entre(u, v)
        if delta <= TOL_PLANO:
            saida.append(0.0)
            continue
        (ux, uy), (vx, vy) = plano.direcao(u), plano.direcao(v)
        saida.append(delta if ux * vy - uy * vx > 0.0 else -delta)
    return [*saida, 0.0]


def _tubo_em_escala(des: Desenho, plano: Plano, dom: Dominio) -> None:
    linha = dom.linha
    giros = _giros(plano, linha)
    for i, seg in enumerate(linha.segmentos):
        r0, r1 = seg.d0 / 2.0, seg.d1 / 2.0
        a, b = plano.papel(seg.peca.ponto(0.0)), plano.papel(seg.peca.ponto(seg.comprimento))
        if isinstance(seg.peca, Reta):
            w = plano.direcao(seg.peca.direcao)
            # chegando a um tê: a parede do lado do ramal para no canto de montante, a outra segue até o fundo da perna cega
            if seg.tipo == CHOKE:                         # as paredes são as dele, mais abaixo
                des.add(Linha(a, b, "eixo"))
                continue
            chega, sai = giros[i + 1], giros[i]
            t1, t0 = math.tan(abs(chega) / 2.0), math.tan(abs(sai) / 2.0)
            cega = next(c.fundo for c in dom.componentes if c.s_no == linha.s[i + 1]) if chega else 0.0
            lado1 = (-r1 * t1, cega) if chega else (0.0, 0.0)             # (do lado do ramal, do outro)
            lado0 = (-r0 * t0, -r0 / t0) if sai else (0.0, 0.0)           # o ramal: os cantos de montante e de jusante
            esquerda1, direita1 = lado1 if chega > 0.0 else lado1[::-1]
            esquerda0, direita0 = lado0 if sai > 0.0 else lado0[::-1]
            _paredes_retas(des, a, b, w, r0, r1, _Pontas(esquerda0, esquerda1, direita0, direita1))
            des.add(Linha(a, _somar(b, cega, w), "eixo"))
            if chega:   # a perna cega: a parede do lado do ramal, do canto de jusante da boca ao fundo, e o fundo
                fundo, n = _somar(b, cega, w), _esquerda(w)
                ramal = math.copysign(r1, chega)
                des.add(Linha(_somar(_somar(b, r1 / t1, w), ramal, n), _somar(fundo, ramal, n)),
                        Linha(_somar(fundo, r1, n), _somar(fundo, -r1, n), "erosao"))
        elif isinstance(seg.peca, ArcoLinha):
            des.add(_paralela(plano, seg.peca, -r0, "parede"), _paralela(plano, seg.peca, r0, "parede"),
                    _paralela(plano, seg.peca, 0.0, "eixo"))
        else:   # a catenária: a linha e as duas paralelas, por pontos
            linhas: tuple[list[Ponto], list[Ponto], list[Ponto]] = ([], [], [])
            for s in amostrar(seg, PASSO_GRAUS):
                c, n = plano.papel(seg.peca.ponto(s)), _esquerda(plano.direcao(seg.peca.tangente(s)))
                for pontos, k in zip(linhas, (0.0, r0, -r0)):
                    pontos.append(_somar(c, k, n))
            for pontos, estilo in zip(linhas, ("eixo", "parede", "parede")):
                des.add(*(Linha(p, q, estilo) for p, q in zip(pontos, pontos[1:])))
    for c in (c for c in dom.componentes if c.cordao is not None):
        meio = (c.s0 + c.s1) / 2.0
        no_eixo, w, raio = plano.papel(linha.ponto(meio)), plano.direcao(linha.tangente(meio)), linha.diametro(meio) / 2.0
        n, perfil = _esquerda(w), c.cordao.perfil(PASSO_GRAUS)
        des.add(*(Poligono(tuple(_somar(_somar(no_eixo, x, w), lado * (raio - y), n) for x, y in perfil)) for lado in (1.0, -1.0)))
    for c in (c for c in dom.componentes if c.haste is not None):
        meio = (c.s0 + c.s1) / 2.0
        des.add(sombra(c.haste, linha.ponto(meio), linha.tangente(meio), linha.diametro(meio) / 2.0, plano.papel))
    for c in (c for c in dom.componentes if c.choke is not None):
        centro, x, z = plano.papel(linha.ponto(c.s_no)), plano.direcao(linha.tangente(c.s0)), plano.direcao(linha.tangente(c.s1))
        des.add(*no_corte(c.choke.medidas, lambda a, b, o=centro, u=x, v=z: _somar(_somar(o, a, u), -b, v)))


def _secoes(des: Desenho, plano: Plano, dom: Dominio, reciclo: float) -> None:
    """Os planos de entrada e de saída, as pontas do alvo e o plano de onde a entrada copia o escoamento."""
    linha = dom.linha
    for s, estilo in ((0.0, "parede"), (linha.comprimento, "parede"), (dom.s0_alvo, "tangente"), (dom.s1_alvo, "tangente"),
                      (reciclo, "trajetoria")):
        c, n = plano.papel(linha.ponto(s)), _esquerda(plano.direcao(linha.tangente(s)))
        r = linha.diametro(s) / 2.0
        des.add(Linha(_somar(c, r, n), _somar(c, -r, n), estilo))


def desenhar_corte(res: ResultadoCFD) -> Desenho:
    dom = res.dominio
    linha = dom.linha
    des = Desenho("cfd_corte")
    plano = plano_da_linha(linha)
    papel = isometrico.projetar if plano is None else plano.papel
    direcao = isometrico.projetar if plano is None else plano.direcao   # a projeção isométrica é linear
    faixa = [papel(seg.peca.ponto(s)) for seg in linha.segmentos for s in amostrar(seg, PASSO_GRAUS)]
    escala = isometrico.extensao(faixa, linha.comprimento)
    if plano is None:
        des.add(*(Linha(a, b, "parede") for a, b in zip(faixa, faixa[1:]) if a != b))
        des.add(*(Junta(papel(linha.ponto(s)), None) for s in (0.0, linha.comprimento)))
    else:
        _tubo_em_escala(des, plano, dom)
        _secoes(des, plano, dom, res.comprimentos.l_reciclo)
    entrada, saida = papel(linha.ponto(0.0)), papel(linha.ponto(linha.comprimento))
    quanto = FRACAO_SETA * escala
    for ponta, s, chega in ((entrada, 0.0, True), (saida, linha.comprimento, False)):   # as setas ficam fora do tubo
        t = linha.tangente(s)
        outra = papel(soma(linha.ponto(s), vezes(-quanto if chega else quanto, t)))
        des.add(Seta(outra, ponta) if chega else Seta(ponta, outra))
    # as cotas de montante e de jusante do lado de fora da primeira curva, a do alvo do lado de dentro; os textos crescem para
    # longe do tubo, e os nomes ficam do lado de fora, além das cotas
    direcoes = [_direcao(direcao(seg.peca.tangente(s))) for seg in linha.segmentos for s in (0.0, seg.comprimento)]
    vira = next((v for v in direcoes if math.dist(v, direcoes[0]) > TOL_PLANO), direcoes[0])
    lado = 1.0 if _escalar(_esquerda(direcoes[0]), para_fora(direcoes[0], vira)) > 0.0 else -1.0
    longe = FRACAO_COTA * escala + res.caso.d / 2.0
    trechos = ((0.0, dom.s0_alvo, lado), (dom.s0_alvo, dom.s1_alvo, -lado), (dom.s1_alvo, linha.comprimento, lado))
    for (ident, chave), (a, b, onde) in zip(COTAS, trechos):
        if b > a:
            pa, pb = papel(linha.ponto(a)), papel(linha.ponto(b))
            nx, ny = _esquerda(_direcao((pb[0] - pa[0], pb[1] - pa[1])))
            des.add(Cota(pa, pb, onde * longe, chave, b - a, "m", ident=ident_corte(ident, res.alvo),
                         encaixe=encaixe((onde * nx, onde * ny))))

    def fora(s0: float, s1: float) -> Ponto:
        entra, sai = _direcao(direcao(linha.tangente(s0))), _direcao(direcao(linha.tangente(s1)))
        if math.dist(entra, sai) > TOL_PLANO:
            return para_fora(entra, sai)
        nx, ny = _esquerda(entra)
        return lado * nx, lado * ny

    alem = longe + FRACAO_NOME * escala
    for c in dom.componentes:
        if c.item != res.alvo.item:   # o do alvo leva um texto só, com o número dele
            meio = papel(linha.ponto(c.s_no if c.s_no is not None else (c.s0 + c.s1) / 2.0))
            des.add(_rotulo(meio, fora(c.s0, c.s1), alem, *nome_componente(c), ident_corte(f"comp:{c.item}", res.alvo)))
    lugar = papel(res.alvo.lugar)
    des.add(Marca(lugar), _rotulo(lugar, fora(dom.s0_alvo, dom.s1_alvo), alem, *nome_alvo(res),
                                  ident_corte("alvo", res.alvo)))
    _legenda(des, res)
    des.notas.append("des.nota.cfd_plano" if plano is not None else "des.nota.cfd_isometrico")
    des.notas.append("des.nota.cfd_cotas")
    if any(c.chave == SONDA and c.haste is None for c in dom.componentes):
        des.notas.append("des.nota.cfd_sem_medida")
    return des


def _legenda(des: Desenho, res: ResultadoCFD) -> None:
    dom = res.dominio
    des.anotar("des.leg.cfd.montante", dom.l_montante, "m", "corte")
    des.anotar("des.leg.cfd.alvo", dom.l_alvo, "m", "corte")
    des.anotar("des.leg.cfd.jusante", dom.l_jusante, "m", "corte")
    des.anotar("des.leg.cfd.total", dom.linha.comprimento, "m", "corte")
    des.anotar("des.leg.d", res.caso.d, "m", "base")
    if res.alvo.raio is not None:
        des.anotar("des.leg.cfd.raio_conta", res.alvo.raio, "m", "base")
        des.anotar("des.leg.cfd.menor_raio", res.menor_raio, "m", "geometria")
    if any(c.fundo is not None for c in dom.componentes):
        des.anotar("des.leg.cfd.perna", res.entradas.perna_cega_d * res.caso.d, "m", "corte")
    cordao = next((c.cordao for c in dom.componentes if c.cordao is not None), None)   # o mesmo em todas as soldas
    if cordao is not None:
        des.anotar("des.leg.cfd.h_cordao", cordao.altura, "m", "corte")
        des.anotar("des.leg.cfd.alfa_cordao", cordao.angulo_graus, "°", "corte")
    choke = next((c.choke for c in dom.componentes if c.choke is not None), None)
    if choke is not None:
        m = choke.medidas
        des.anotar("des.leg.cfd.choke.d_corpo", 2.0 * m.raio_corpo, "m", "base")
        des.anotar("des.leg.cfd.choke.d_gaiola", 2.0 * m.raio_gaiola, "m", "base")
        des.anotar("des.leg.cfd.choke.h_galeria", m.altura, "m", "corte")
        des.anotar("des.leg.cfd.choke.d_furo", 2.0 * m.raio_furo, "m", "corte")
        des.anotar("des.leg.cfd.choke.d_janela", m.d_janela, "m", "corte")
        des.anotar("des.leg.cfd.choke.abertura", m.abertura, "m", "corte")
        des.anotar("des.leg.cfd.choke.area_aberta", m.area_aberta * 1.0e4, "cm²", "corte")
    haste = next((c.haste for c in dom.componentes if c.haste is not None), None)      # a mesma em todas as sondas
    if haste is not None:
        des.anotar("des.leg.cfd.d_haste", 2.0 * haste.raio, "m", "corte")
        des.anotar("des.leg.cfd.insercao", res.entradas.insercao_d * res.caso.d, "m", "corte")
        des.anotar("des.leg.cfd.alfa_haste", haste.angulo_graus, "°", "base")
        des.anotar("des.leg.cfd.giro_haste", haste.giro_graus, "°", "corte")
