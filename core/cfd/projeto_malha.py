"""O PROJETO DA MALHA: do domínio cortado (core/cfd/recorte.py) e das entradas (core/cfd/caso_malha.py) à malha estruturada
(core/cfd/malha_bloco.py), com os tamanhos, o número de células e os avisos, sem rodar nada.

O DIÂMETRO DE REFERÊNCIA é o menor da região do alvo, o do meio de um cordão de solda incluído: é nele que os tamanhos do alvo se
contam. As faces em volta do tubo são as que deixam o lado delas em `tamanho_alvo_d` diâmetros, no número múltiplo de 8 logo
acima, o mesmo em todo o domínio. A ALTURA DA PRIMEIRA CÉLULA, a mesma na malha toda, sai do maior diâmetro do domínio, em que se
escoa mais devagar (core/cfd/camada_limite.py diz por quê).

AO LONGO do tubo: o alvo, com a margem dos dois lados, tem o tamanho dele; cada curva, cada cone e cada tê, o dos componentes; o
resto, o do tubo (core/cfd/estacoes.py passa de um a outro sem salto). Num cone o tamanho conta-se na parede inclinada. Nenhuma
célula mede na parede mais que ASPECTO_MAXIMO vezes a altura da primeira: o verificador do solver recusa a malha com razão de
aspecto acima de 1000 (core/cfd/qualidade.py), e a razão de aspecto alta também dá resultado não físico (o Apêndice C, C.6). No
extradorso de uma curva a célula é 1 + D/(2·R) vezes mais comprida que na linha de centro, e o limite conta isso. Quando ele
encurta o tamanho pedido, sai um aviso com o que valeu. O lado em volta do tubo não se encurta sozinho: ele vem do número de
faces, um só na malha toda. O verificador não o vê (a conta dele é pelas direções x, y e z, e as células da parede estão
giradas em relação a elas: um lado de 3773 vezes a altura passou, medido); acima do mesmo limite sai um aviso.

NAS DUAS BOCAS DE UM CONE a parede tem uma quina, e o fluido vira junto dela numa distância da ordem da que ele está dela. Ao longo do
tubo, a célula encostada na quina mede a altura da primeira célula, e as seguintes crescem na progressão da malha: os dois tamanhos diminuem
juntos quando ela se refina. Os pés de um cordão de solda e os cantos da boca de um tê não têm isso: no cordão, células dez vezes mais curtas
no pé não mudaram o pico da erosão (BUGS.md §43), e num tê é o tamanho pedido dele que as aperta.

NUM TÊ CEGO a linha de centro se parte (core/cfd/pernas.py) e entra a perna cega, que tem o tamanho do tê; no nó ela começa com o
tamanho que a linha tem ali, e no fundo, que é parede, a última célula mede no máximo a altura da primeira célula das outras
paredes. As células do fundo são largas como a seção as faz, e ali o verificador vê a razão de aspecto: quando ela passa do limite
dele, a malha é recusada antes de ser gerada, com a conta dele.

NUM CORDÃO DE SOLDA as estações partem o arco dele em partes iguais, CELULAS_CORDAO ou mais: as que deixam a célula no tamanho
que a malha tem ali. Fora dele o tamanho cresce a partir do das partes.

AS CAMADAS ocupam no máximo metade do menor raio. Num cone e num cordão, também o que deixa separados os desvios das duas quinas
de cada pedaço da parede (core/cfd/parede.py). Num tê, o que deixa o desvio da esquadria acabar dentro da zona inclinada: com M o
comprimento dela além do canto da boca e f a maior inclinação da ponta, espessura ≤ M/(ALCANCE_QUINA·f).

NUMA SONDA as células de uma caixa em volta da haste dão lugar às que a acompanham (core/cfd/sonda/coluna.py), e a malha é uma MalhaComSonda. As estações
da caixa são as dela, todas; as faces em volta do tubo, as que ela pede; e as camadas deixam espaço para o núcleo em que ela cabe. A malha fina do alvo
vai de MARGEM diâmetros antes a depois da haste. Sem o diâmetro dela, que a análise de erosão não tem, um domínio com uma sonda, no alvo ou fora dele,
fica sem malha, com o motivo: tirar a peça do domínio seria simular outra geometria.

NUM CHOKE os dois tubos encontram o corpo dele, que tem as células dele (core/cfd/choke/projeto.py), e a malha é uma MalhaComChoke. As faces em volta dos
tubos são as que as linhas das paredes do corpo pedem, e as camadas deixam espaço, no furo, para o bloco de cada janela.

NUM DUTO FLEXÍVEL com a carcaça exata (core/cfd/caso_carcaca.py) as tiras entram na malha em hélice, e ela é uma MalhaComCarcaca (core/cfd/carcaca/no_duto.py):
as estações são as da hélice, as camadas são as que cabem no vão, e dos tamanhos ao longo do tubo só contam os das duas pontas, de furo liso.
"""
from __future__ import annotations

import math
from collections.abc import Sequence
from functools import partial

import numpy as np

from core.cfd import camada_limite, estacoes, qualidade, secao_malha
from core.cfd.camada_limite import PrimeiraCelula
from core.cfd.carcaca import no_duto
from core.cfd.carcaca.projeto import Carcaca
from core.cfd.caso_malha import CasoMalha
from core.cfd.choke import projeto as do_choke
from core.cfd.choke.linhas import Linhas
from core.cfd.choke.malha_choke import MalhaComChoke
from core.cfd.comprimentos import Comprimentos
from core.cfd.dicionario import MAIOR_INDICE_32
from core.cfd.esquadria import ALCANCE_QUINA, Esquadria
from core.cfd.estacoes import Faixa
from core.cfd.linha_centro import CURVA, REDUCAO, RISER, Segmento
from core.cfd.malha_bloco import Malha
from core.cfd.malha_tubo import Tubo
from core.cfd.parede import Pedaco, juntar
from core.cfd.pernas import Perna, alvo_na_perna, linha_cega, pernas
from core.cfd.recorte import Dominio
from core.cfd.secao_malha import Secao
from core.cfd.sonda import forma
from core.cfd.sonda.malha_sonda import MalhaComSonda
from core.cfd.sonda.projeto import NaMalha, faixa, na_perna
from core.cfd.sonda.projeto import do_dominio as sonda_do_dominio
from core.cfd.sonda.tubo_sonda import TuboComHaste
from core.cfd.topologia import Te
from core.dnv.avisos import Aviso, ErroEntrada

MULTIPLO = 8                                      # as faces em volta: a simetria da seção
CELULAS_CORDAO = 12                               # as menos ao longo de um cordão: 10° de arco cada uma, com o ângulo de 60°
ASPECTO_MAXIMO = 950.0                            # abaixo do limite do verificador, 1000, com folga para o arredondamento
ESTACOES_MAXIMO = 2_000_000                       # um tamanho digitado errado não pode prender o programa
FOLGA_EMENDA = 1.0e-9                             # duas estações obrigatórias mais perto que isto [D] são a mesma
# a memória de pico por célula, medida na v2606 com malhas de 0.23, 0.56 e 2.12 milhões de células: o gerador de blocos de 862
# a 975 bytes; o escoamento permanente com o modelo k-ω SST de 1565 a 1942. São estimativas para mostrar, e não um limite
MEMORIA_GERAR = 1000
MEMORIA_RESOLVER = 2000


def _inclinacao(seg: Segmento) -> float:
    """A da parede [rad], positiva quando o tubo fecha."""
    return math.atan((seg.d0 - seg.d1) / 2.0 / seg.comprimento)


def _na_parede(seg: Segmento, raio: float) -> float:
    """Quanto mede na parede cada metro da linha de centro, no lugar em que mede mais: 1/cos α num cone, 1 + D/(2·R) no
    extradorso de uma curva de `raio` R (infinito numa reta)."""
    return 1.0 / math.cos(_inclinacao(seg)) + max(seg.d0, seg.d1) / 2.0 / raio


def _faixas(dom: Dominio, m: CasoMalha, d_ref: float, h1: float) -> tuple[list[Faixa], bool]:
    """(as faixas de tamanho ao longo da linha, se o limite da razão de aspecto encurtou alguma): o docstring do módulo."""
    saida: list[Faixa] = []
    encurtou = False

    def por(a: float, b: float, tamanho: float) -> None:
        if saida and saida[-1].tamanho == tamanho and saida[-1].b == a:
            saida[-1] = Faixa(saida[-1].a, b, tamanho)
        else:
            saida.append(Faixa(a, b, tamanho))

    margem, fino = m.margem_d * d_ref, m.tamanho_alvo_d * d_ref
    por(dom.s0_alvo - margem, dom.s1_alvo + margem, fino)
    # um riser tem um arco por intervalo entre pontos, cada um com o raio dele: o menor vale para todos, e eles são uma faixa só
    raios = [min(seg.peca.raio(0.0), seg.peca.raio(seg.comprimento)) for seg in dom.linha.segmentos]
    do_riser = min((r for r, seg in zip(raios, dom.linha.segmentos) if seg.tipo == RISER), default=math.inf)
    for i, seg in enumerate(dom.linha.segmentos):
        a, b = dom.linha.s[i], dom.linha.s[i + 1]
        relativo = m.tamanho_componentes_d if seg.tipo in (CURVA, REDUCAO) else m.tamanho_tubo_d
        pedido = relativo * min(seg.d0, seg.d1)
        if seg.tipo == REDUCAO and a < dom.s1_alvo and b > dom.s0_alvo:
            pedido = min(pedido, fino)
        pedido *= math.cos(_inclinacao(seg))
        # todo segmento tem o limite dele, e em cada s vale o menor tamanho
        limite = ASPECTO_MAXIMO * h1 / _na_parede(seg, do_riser if seg.tipo == RISER else raios[i])
        no_alvo = dom.s0_alvo - margem <= a and b <= dom.s1_alvo + margem
        encurtou = encurtou or (min(pedido, fino) if no_alvo else pedido) > limite
        por(a, b, min(pedido, limite))
    for c in dom.componentes:
        if c.s_no is not None:                          # num tê o tubo é reto, e o limite dele já está nas faixas do tubo
            saida.append(Faixa(c.s0, c.s1, m.tamanho_componentes_d * dom.linha.diametro(c.s_no)))
    return saida, encurtou


def _das_bocas(dom: Dominio, h1: float, g: float) -> list[Faixa]:
    """O tamanho junto das duas bocas de cada cone."""
    tamanho = estacoes.tamanho_junto_da_parede(h1, g)
    return [Faixa(s, s, tamanho) for i, seg in enumerate(dom.linha.segmentos) if seg.tipo == REDUCAO for s in dom.linha.s[i:i + 2]]


def _dos_cordoes(dom: Dominio, faixas: Sequence[Faixa], g: float) -> tuple[int, list[Faixa]]:
    """(em quantas partes iguais as estações partem o cordão, a faixa de cada solda, do tamanho de uma parte); (0, []) sem
    soldas. O cordão é o mesmo em todas elas, e o número de partes também: o da que pede mais."""
    soldas = [c for c in dom.componentes if c.cordao is not None]
    if not soldas:
        return 0, []
    arco, m = soldas[0].cordao.comprimento, math.log(g)
    ali = min(f.tamanho + m * max(f.a - c.s1, c.s0 - f.b, 0.0) for f in faixas for c in soldas)
    n = max(CELULAS_CORDAO, math.ceil(arco / ali - 1.0e-9))
    return n, [Faixa(c.s0, c.s1, arco / n) for c in soldas]


def _indice(s: np.ndarray, x: float) -> int:
    """A estação que está em x."""
    return int(np.abs(s - x).argmin())


def _fixas(valores: Sequence[float], folga: float) -> list[float]:
    """As estações obrigatórias em ordem, uma só de cada grupo mais junto que `folga`; as duas pontas ficam."""
    ordem = sorted(valores)
    saida = [ordem[0]]
    for x in ordem[1:-1]:
        if x - saida[-1] > folga and ordem[-1] - x > folga:
            saida.append(x)
    return [*saida, ordem[-1]]


def _d_do_alvo(dom: Dominio) -> float:
    """O diâmetro de referência (o docstring do módulo) [m]."""
    no_alvo = [c.cordao.altura for c in dom.componentes if c.cordao is not None and c.s0 < dom.s1_alvo and c.s1 > dom.s0_alvo]
    return min(min(seg.d0, seg.d1) for seg in dom.linha.recortar(dom.s0_alvo, dom.s1_alvo)) - 2.0 * max(no_alvo, default=0.0)


def _faces_em_volta(m: CasoMalha) -> int:
    return MULTIPLO * max(1, math.ceil(math.pi / (MULTIPLO * m.tamanho_alvo_d) - 1.0e-9))


def _secao(dom: Dominio, da_linha: Sequence[Perna], m: CasoMalha, celula: PrimeiraCelula, sonda: NaMalha | None, corpo: Linhas | None) -> Secao:
    """A seção da malha, com as camadas no que cabe (o docstring do módulo)."""
    maximo = secao_malha.FRACAO_CAMADAS * min(perna.parede.menor_raio for perna in da_linha)
    pontas = []                                         # (as inclinações, a zona além do canto da boca) de cada ponta num tê
    for perna in da_linha:
        maximo = perna.parede.espessura_maxima(maximo, perna.plana0, perna.plana1)
        if perna.comeco is not None:
            f = perna.comeco.inclinacoes.sai
            pontas.append((f, perna.plana0 - perna.comeco.canto(f)))
        if perna.fim is not None:
            f, cega = perna.fim.inclinacoes.chega, perna.fim.inclinacoes.cega
            pontas.append((f, perna.linha.comprimento - perna.plana1 - perna.fim.canto(f)))
            # na perna cega, a parte plana do fundo toma no máximo metade do que há além do canto
            pontas.append((cega, (perna.fim.componente.fundo - perna.fim.canto(cega)) / 2.0))
    for f, zona in pontas:
        maximo = min(maximo, zona / (ALCANCE_QUINA * max(abs(x) for x in f)))
    n_volta = _faces_em_volta(m)
    if sonda is not None:
        maximo = min(maximo, forma.espessura_maxima(sonda.haste, sonda.d))
        n_volta = forma.faces_em_volta(sonda.haste, sonda.d, celula.h1, n_volta)
    if corpo is not None:
        n_volta = 4 * corpo.n_lado
        maximo = min(maximo, do_choke.CAMADAS_DO_FURO * min(perna.parede.menor_raio for perna in da_linha))
    secao = secao_malha.dimensionar(n_volta, celula.h1, m.crescimento, _d_do_alvo(dom) / 2.0, maximo, m.camadas)
    if secao is None:
        if m.camadas is not None:
            espessura = secao_malha.profundidades(celula.h1, m.crescimento, m.camadas)[-1]
            raise ErroEntrada("erro.cfd.malha_camadas", n=m.camadas, espessura=float(espessura) * 1.0e3,
                              maximo=maximo * 1.0e3)
        raise ErroEntrada("erro.cfd.malha_h1", h=celula.h1 * 1.0e3, maximo=maximo * 1.0e3)
    return secao


def _tubo_da_linha(dom: Dominio, perna: Perna, secao: Secao, faixas: Sequence[Faixa], g: float, no_cordao: int, sonda: NaMalha | None,
                   no_corpo: Sequence[float]) -> Tubo:
    """`no_cordao`: em quantas partes as estações partem o cordão de uma solda; `no_corpo`: onde o corpo de um choke começa e acaba, no domínio."""
    linha = perna.linha
    ali = None if sonda is None else na_perna(sonda, perna, secao)
    # o alvo que é a sonda são as paredes dela, e não um pedaço da do tubo
    alvo = None if ali is not None and sonda.no_alvo else alvo_na_perna(perna, dom)
    obrigatorias = [0.0, linha.comprimento, perna.plana0, perna.plana1, *(alvo or ()), *perna.parede.quinas]
    obrigatorias += [x for p in perna.parede.pedacos if p.cordao is not None for x in p.dividir(no_cordao)]
    obrigatorias += [x - perna.s0 for x in no_corpo if perna.emendas[0] < x < perna.emendas[-1]]
    locais = [Faixa(f.a - perna.s0, f.b - perna.s0, f.tamanho) for f in faixas]
    folga = FOLGA_EMENDA * linha.segmentos[0].d0
    if ali is None:
        s = np.array(estacoes.distribuir(locais, g, _fixas(obrigatorias, folga)))
    else:                                               # de cada lado da caixa, e as dela no meio
        caixa = ali.estacoes
        antes, depois = ([x for x in obrigatorias if x < caixa[0] - folga], [x for x in obrigatorias if x > caixa[-1] + folga])
        s = np.concatenate([estacoes.distribuir(locais, g, _fixas([*antes, float(caixa[0])], folga)), caixa[1:-1],
                            estacoes.distribuir(locais, g, _fixas([float(caixa[-1]), *depois], folga))])
    comeco = fim = None
    if perna.comeco is not None:
        comeco = Esquadria(_indice(s, perna.plana0), perna.comeco.quarto, *perna.comeco.inclinacoes.sai)
    if perna.fim is not None:
        fim = Esquadria(_indice(s, perna.plana1), perna.fim.quarto, *perna.fim.inclinacoes.chega)
    if ali is not None:
        k0 = _indice(s, float(ali.estacoes[0]))
        a, b = (k0, k0) if alvo is None else (_indice(s, alvo[0]), _indice(s, alvo[1]))
        return TuboComHaste(perna.varredura, secao, s, perna.parede, a, b, comeco, fim, desenho=ali.desenho, s_haste=ali.s, quarto=ali.quarto)
    a, b = (0, 0) if alvo is None else (_indice(s, alvo[0]), _indice(s, alvo[1]))
    return Tubo(perna.varredura, secao, s, perna.parede, a, b, comeco, fim)


def _tubo_cego(perna: Perna, secao: Secao, m: CasoMalha, h_no: float, h1: float) -> Tubo:
    """O da perna cega do tê em que `perna` acaba; `h_no`: o tamanho das células da linha no nó [m]."""
    te, g = perna.fim, m.crescimento
    fundo = te.componente.fundo
    tamanho = min((m.tamanho_alvo_d if te.no_alvo else m.tamanho_componentes_d) * te.d, ASPECTO_MAXIMO * h1)
    na_parede = estacoes.tamanho_junto_da_parede(h1, g)
    canto = te.canto(te.inclinacoes.cega)
    plana = fundo - min(estacoes.alcance(na_parede, tamanho, g), (fundo - canto) / 2.0)
    faixas = [Faixa(0.0, 0.0, h_no), Faixa(0.0, fundo, tamanho), Faixa(fundo, fundo, na_parede)]
    s = np.array(estacoes.distribuir(faixas, g, [0.0, fundo]))
    # a zona inclinada acaba na primeira estação a partir de `plana`: uma estação obrigatória ali quebraria a progressão
    comeco = Esquadria(min(int(np.searchsorted(s, plana)), len(s) - 2), te.quarto, *te.inclinacoes.cega)
    parede = juntar([Pedaco(0.0, fundo, te.d / 2.0, te.d / 2.0)])
    return Tubo(linha_cega(perna), secao, s, parede, 0, len(s) - 1 if te.no_alvo else 0, comeco, cego=True,
                fundo_alvo=te.no_alvo)


def dimensionar(dom: Dominio, c: Comprimentos, m: CasoMalha, *, rho: float, mu: float, d_p: float, carcaca: tuple[Carcaca, float] | None = None) -> Malha:
    """A malha do domínio, ou ErroEntrada com o motivo de ela não existir (o docstring do módulo). `carcaca`: a de um duto flexível, exata, e o lado das
    faces nas tiras dela [rad]."""
    sonda, choke = sonda_do_dominio(dom), do_choke.do_dominio(dom)
    da_linha = pernas(dom)
    d_ref = _d_do_alvo(dom)
    d_maximo = max(max(seg.d0, seg.d1) for seg in dom.linha.segmentos)
    da_altura = partial(camada_limite.primeira_celula, y_mais=m.y_mais, d=d_maximo, d_minimo=2.0 * min(perna.parede.menor_raio for perna in da_linha),
                        u=c.u * (c.d / d_maximo) ** 2, rho=rho, mu=mu, d_p=d_p)
    pedida = None if m.h1_um is None else m.h1_um * 1.0e-6
    if carcaca is not None:
        return no_duto.malha(dom, da_linha[0], carcaca[0], m, lambda h1: da_altura(h1=pedida if h1 is None else h1), _faces_em_volta(m),
                             lambda h1: _faixas(dom, m, d_ref, h1)[0], carcaca[1], d_p)
    celula = da_altura(h1=pedida)
    das_linhas = None
    if choke is not None:
        tamanho = min(m.tamanho_alvo_d * d_ref, ASPECTO_MAXIMO * celula.h1)
        tamanhos, das_linhas = do_choke.tracar(choke, m, celula, tamanho, _faces_em_volta(m), c.u * math.pi * c.d ** 2 / 4.0, rho, mu)
    secao = _secao(dom, da_linha, m, celula, sonda, das_linhas)
    no_corpo: tuple[float, ...] = ()
    if choke is not None:
        furo = da_linha[1]
        reto = furo.s0 + furo.parede.reto_em_volta(choke.medidas.altura / 2.0, secao.espessura)[1]
        do_corpo = choke.corpo_ate(reto)
        no_corpo = (choke.s0, choke.s_no + do_corpo.altura / 2.0 + do_corpo.comprimento_furo)
    faixas, _encurtou = _faixas(dom, m, d_ref, celula.h1)
    faixas += _das_bocas(dom, celula.h1, m.crescimento)
    no_cordao, das_soldas = _dos_cordoes(dom, faixas, m.crescimento)
    faixas += das_soldas
    if sonda is not None:
        faixas.append(faixa(sonda, secao.n_volta))
    n_ao_longo = estacoes.contar(faixas, m.crescimento, [0.0, dom.linha.comprimento])
    if n_ao_longo > ESTACOES_MAXIMO:
        raise ErroEntrada("erro.cfd.malha_estacoes", n=n_ao_longo, maximo=ESTACOES_MAXIMO)
    tubos = [_tubo_da_linha(dom, perna, secao, faixas, m.crescimento, no_cordao, sonda, no_corpo) for perna in da_linha]
    tes = []
    for i, perna in enumerate(da_linha[:-1]):
        if perna.fim is None:                           # a dobra no eixo da gaiola de um choke
            continue
        tes.append(Te(i, i + 1, len(tubos), perna.fim.quarto))
        h_no = estacoes.tamanho(faixas, m.crescimento, perna.emendas[-1])
        tubos.append(_tubo_cego(perna, secao, m, h_no, celula.h1))
    malha = Malha(dom, celula, secao, tuple(tubos), tuple(tes))
    if sonda is not None:
        qual = next(i for i, tubo in enumerate(tubos) if isinstance(tubo, TuboComHaste))
        malha = MalhaComSonda(dom, celula, secao, malha.tubos, malha.tes, qual, tubos[qual].coluna, sonda.no_alvo)
    if choke is not None:
        origem, eixos = do_choke.referencial(dom, choke)
        malha = MalhaComChoke(dom, celula, secao, malha.tubos, (), do_corpo, do_choke.em_blocos(do_corpo, tamanhos, secao, das_linhas),
                              tuple(origem.tolist()), tuple(map(tuple, eixos.tolist())), _indice(tubos[0].estacoes, no_corpo[0] - da_linha[0].s0),
                              _indice(tubos[1].estacoes, no_corpo[1] - da_linha[1].s0))
    aspecto = malha.aspecto_dos_fundos()
    if aspecto > qualidade.ASPECTO_MAXIMO:
        raise ErroEntrada("erro.cfd.malha_aspecto_fundo", valor=aspecto, maximo=qualidade.ASPECTO_MAXIMO)
    return malha


def cabe_em_32_bits(n_celulas: int) -> bool:
    """Se os índices de 32 bits do solver dão para a malha: a maior lista dele, a dos pontos das faces, tem 12 números por
    célula (3 faces, 4 pontos cada)."""
    return 12 * n_celulas <= MAIOR_INDICE_32


def avisos(malha: Malha, m: CasoMalha, liso: bool) -> list[Aviso]:
    """Os da primeira célula, o do comprimento limitado, o do lado largo em volta do tubo, o da malha que pede um solver com
    índices de 64 bits, o da simetria e, num duto flexível (`liso`), o da parede lisa no lugar da carcaça."""
    saida = list(malha.celula.avisos)
    face = 2.0 * max(float(tubo.raios.max()) for tubo in malha.tubos) * math.sin(math.pi / malha.secao.n_volta)
    if face > ASPECTO_MAXIMO * malha.celula.h1:
        saida.append(Aviso("aviso.cfd.malha_aspecto_volta", {"face": face * 1.0e3, "razao": face / malha.celula.h1,
                                                             "maximo": ASPECTO_MAXIMO}))
    if _faixas(malha.dominio, m, _d_do_alvo(malha.dominio), malha.celula.h1)[1]:
        saida.append(Aviso("aviso.cfd.malha_aspecto", {"maior": ASPECTO_MAXIMO * malha.celula.h1 * 1.0e3,
                                                      "razao": ASPECTO_MAXIMO}))
    if not cabe_em_32_bits(malha.n_celulas):
        saida.append(Aviso("aviso.cfd.malha_64_bits", {"n": malha.n_celulas / 1.0e6}))
    desvio = math.degrees(max((x for tubo in malha.tubos for x in tubo.varredura.fora_de_simetria()), default=0.0))
    if desvio > 0.0:
        saida.append(Aviso("aviso.cfd.malha_simetria_te", {"angulo": desvio}) if malha.tes else
                     Aviso("aviso.cfd.malha_simetria", {"angulo": desvio}))
    if liso:
        saida.append(Aviso("aviso.cfd.malha_lisa"))
    return saida
