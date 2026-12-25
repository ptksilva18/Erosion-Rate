"""A CENA 3D da rota e do riser (a aba Model, fase 5): as peças de malha (core/geometria/malha3d.py), a linha de
centro colorida, as marcas dos componentes dos nós, os textos, os eixos e o fundo — em METROS, no sistema da rota
(x leste, y norte, z para cima), sem Qt. A MESMA geometria do isométrico e do perfil: os nós da rota
(core/geometria/rota.py) e os pontos do perfil do riser (core/geometria/riser.py), sem projeção.

Cada peça leva o `item` que a tela usa para a cor, o MESMO índice dos desenhos 2D: na rota, a posição do componente
em `core.geometria.rota.itens` (o trecho reto, a curva do nó…); no riser, o índice (desde 0) do ponto de BAIXO do
trecho (core/geometria/desenho_riser.py). A tela pinta pela E_L,y calculada daquele item; sem conta, neutro.

O tubo tem o diâmetro VERDADEIRO, na mesma escala dos comprimentos: numa rota de quilômetros com D de centímetros
ele some na vista inteira. Por isso a linha de centro também sai (`linhas`), pintada como o tubo, e a tela a desenha
com uma largura fixa NA TELA (em pixels): ela continua à vista em qualquer aproximação, e o tubo aparece quando se
chega perto. Nenhuma das duas é exagerada.

A ROTA (`cena_rota`):
  - o nó é o ponto onde as linhas de centro dos trechos se cruzam (o vértice do isométrico). Uma CURVA com o raio
    R (em diâmetros, Eq. 4.28) e a deflexão δ do nó desenha-se como o arco de raio R·D tangente aos dois trechos:
    a tangente T = R·D·tan(δ/2) recua o fim de cada trecho, e o arco vai de P − T·w_a a P + T·w_b em volta do
    centro C = (P − T·w_a) + R·D·n, com n a parte de w_b perpendicular a w_a, normalizada:
        A(θ) = C − R·D·cos θ·n + R·D·sin θ·w_a,  θ de 0 a δ
    (A(0) e A(δ) são os dois pontos de tangência: a régua confere à mão). O arco sai em N = ⌈δ/PASSO_ARCO_GRAUS⌉
    cordas iguais; os vértices estão no arco, as cordas são a resolução do desenho.
  - uma curva só se desenha assim quando CABE: em cada trecho, T do nó de cima + T do nó de baixo ≤ o comprimento do
    trecho, com TODAS as curvas no seu próprio R (sem ordem de prioridade: a regra é simétrica). Uma curva que não
    cabe desenha-se como canto (a junta redonda) e a nota diz os nós — a conta usa o R como foi dado, sempre.
  - o canto (o tê cego e a curva que não cabe) é a junta redonda: o tubo termina no nó e uma esfera de raio r o
    fecha (exata, o docstring de malha3d). O tê cego ganha ainda o lado FECHADO do tê: um toco de TOCO_D·D na
    direção do trecho que chega, tampado.
  - a solda e a sonda são um colar em volta do tubo no nó (raio FATOR_COLAR·r, comprimento COLAR_D·D); a redução, no
    último nó, um tronco de cone de REDUCAO_D·D do raio D/2 ao D2/2 da base. Esses tamanhos NÃO são dado: são a
    marca do componente, como a junta do isométrico (a nota diz).
  - sem o D (a análise de erosão base falta ou não é lida), só a linha de centro pelos nós e a nota.

O RISER (`cena_riser`): o tubo pelos pontos do perfil, emendado em mitra (até LIMITE_MITRA_GRAUS; acima, a junta
redonda). O diâmetro desenhado (`diametro_riser`): o externo das camadas quando o usuário as deu, senão o D da base
(a conta, core/dnv/riser.py, só usa o D). Na catenária, o fundo é o plano z = 0 (o TDP).

Os tamanhos que não são dado (os eixos de referência, a sobra do fundo) são frações da extensão da cena.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from core.geometria import malha3d as m
from core.geometria.faixa import Faixa
from core.geometria.grade3d import Grade3D
from core.geometria.malha3d import Malha, Ponto3
from core.geometria.riser import Camada, Perfil
from core.geometria.rota import NO, TRECHO, Rota, comprimentos, deflexoes, itens
from core.geometria.suave import Superficie

PASSO_ARCO_GRAUS = 5.0   # a maior corda de um arco de curva, em graus de arco
FATOR_COLAR = 1.25       # o raio do colar da solda e da sonda, em raios do tubo (marca)
COLAR_D = 0.25           # o comprimento do colar, em D (marca)
TOCO_D = 1.0             # o lado fechado do tê cego, em D (marca)
REDUCAO_D = 1.0          # o comprimento da redução desenhada, em D (marca)
FRACAO_EIXOS = 0.15      # o comprimento dos eixos de referência, em fração da extensão da cena
FRACAO_FUNDO = 0.15      # quanto o fundo passa da linha, idem
TUBO, CURVA, JUNTA, TOCO, TAMPA, COLAR, REDUCAO = "tubo", "curva", "junta", "toco", "tampa", "colar", "reducao"
HASTE = "haste"            # a de uma sonda (core/cfd/desenho_haste.py)
CHOKE = "choke"            # as peças de um (core/geometria/choke_3d.py, core/cfd/desenho_choke.py)
EIXOS = (("des.rota.eixo_x", (1.0, 0.0, 0.0)), ("des.rota.eixo_y", (0.0, 1.0, 0.0)),
         ("des.rota.eixo_z", (0.0, 0.0, 1.0)))


@dataclass(frozen=True)
class Peca3D:
    tipo: str
    item: int | None
    malha: Malha


@dataclass(frozen=True)
class Linha3D:
    """Um pedaço da linha de centro de um item só (a tela o desenha com a largura fixa em pixels)."""

    pontos: tuple[Ponto3, ...]
    item: int | None


@dataclass(frozen=True)
class Trilhas3D:
    """Muitos pedaços de reta, cada um com um valor, que dá a cor dele na Escala3D da cena."""

    pares: np.ndarray                  # (K, 2, 3): as duas pontas de cada um [m]
    valores: np.ndarray                # (K,)


@dataclass(frozen=True)
class Marca3D:
    """O lugar de um componente de nó (ou do menor raio do riser): um ponto do tamanho fixo na tela."""

    ponto: Ponto3
    item: int | None


@dataclass(frozen=True)
class Rotulo3D:
    ponto: Ponto3
    chave: str
    campos: tuple[tuple[str, object], ...] = ()
    para: Ponto3 | None = None         # um ponto do lado, na cena, para o qual o texto corre; sem ele, para a direita da tela


@dataclass(frozen=True)
class Fundo:
    """O plano horizontal z = `z`, de x0 a x1 e de y0 a y1 [m]."""

    z: float
    x0: float
    x1: float
    y0: float
    y1: float


@dataclass(frozen=True)
class Escala3D:
    """Que valor é cada cor das grades que têm valores."""

    faixa: Faixa
    chave: str
    unidade: str
    extremos: tuple[float, float]      # o menor e o maior valor do que se desenha: a faixa que o usuário escolheu pode ser outra
    nome: str = ""                     # o que o usuário deu à grandeza, no lugar do da `chave`


@dataclass
class Cena3D:
    tipo: str                         # "rota", "riser", "choke", "cfd", "cfd_malha" ou "cfd_campo"
    diametro: float | None            # o diâmetro do tubo desenhado [m]; None = só a linha de centro
    pecas: list[Peca3D] = field(default_factory=list)
    linhas: list[Linha3D] = field(default_factory=list)
    marcas: list[Marca3D] = field(default_factory=list)
    rotulos: list[Rotulo3D] = field(default_factory=list)
    fundo: Fundo | None = None
    eixos: tuple[Ponto3, float] | None = None   # a origem e o comprimento dos eixos de referência
    notas: list[tuple[str, tuple[tuple[str, object], ...]]] = field(default_factory=list)
    grades: list[Grade3D] = field(default_factory=list)      # a malha do CFD (core/cfd/cena_malha.py)
    foco: tuple[Ponto3, float] | None = None    # o centro e o raio [m] do que a vista ajustada mostra; None = a cena inteira
    escala: Escala3D | None = None              # a das cores, quando as grades ou as trilhas levam um campo do CFD (core/cfd/cena_campos.py)
    superficie: Superficie | None = None        # as mesmas grades com as cores suaves; None: cada face tem a cor do valor dela
    trilhas: Trilhas3D | None = None            # os caminhos das partículas (core/cfd/cena_erosao.py)
    frente: Ponto3 | None = None                # a direção para onde olha o que não pode ficar escondido na vista ajustada; None = a de sempre
    marcas_pequenas: bool = False               # as de um mapa: a cor que elas apontam tem de se ver em volta
    olhar: Ponto3 | None = None                 # a direção para quem olha, exata, em vez de um canto escolhido por `frente`
    por_dentro: bool = False                    # as faces das grades voltadas para quem olha não se desenham: o tubo aberto

    def pontos(self) -> list[Ponto3]:
        """Os pontos que dão a caixa da cena (as malhas, as linhas, as marcas, os cantos do fundo; sem os eixos). De uma grade,
        os dois cantos da caixa dela: os vértices passam de cem mil."""
        saida: list[Ponto3] = [p for linha in self.linhas for p in linha.pontos]
        saida += [marca.ponto for marca in self.marcas]
        for peca in self.pecas:
            saida.extend(peca.malha.vertices)
        for grade in self.grades:
            saida += [tuple(grade.vertices.min(axis=0).tolist()), tuple(grade.vertices.max(axis=0).tolist())]
        if self.trilhas is not None:
            saida += [tuple(getattr(self.trilhas.pares, qual)(axis=(0, 1)).tolist()) for qual in ("min", "max")]
        if self.fundo is not None:
            f = self.fundo
            saida += [(f.x0, f.y0, f.z), (f.x1, f.y1, f.z)]
        return saida

    def caixa(self) -> tuple[Ponto3, Ponto3]:
        """Os cantos (mínimo, máximo) da caixa alinhada aos eixos que contém a cena."""
        pontos = self.pontos()
        return (tuple(min(p[i] for p in pontos) for i in range(3)),
                tuple(max(p[i] for p in pontos) for i in range(3)))


def _extensao(caixa: tuple[Ponto3, Ponto3], reserva: float) -> float:
    """A diagonal da caixa; `reserva` quando ela é um ponto."""
    diagonal = m.norma(m.diferenca(caixa[1], caixa[0]))
    return diagonal if diagonal > 0.0 else reserva


def por_eixos(cena: Cena3D, reserva: float) -> None:
    """Os eixos de referência num canto da caixa, recuados de FRACAO_EIXOS·extensão em x e em y."""
    caixa = cena.caixa()
    comprimento = FRACAO_EIXOS * _extensao(caixa, reserva)
    origem = (caixa[0][0] - comprimento, caixa[0][1] - comprimento, caixa[0][2])
    cena.eixos = (origem, comprimento)
    for chave, direcao in EIXOS:
        cena.rotulos.append(Rotulo3D(m.soma(origem, m.vezes(comprimento, direcao)), chave))


def linhas_por_item(pontos: list[Ponto3], itens_trecho: list[int | None]) -> list[Linha3D]:
    """A linha de centro de um tubo varrido em pedaços de um item só (o ponto de troca entra nos dois)."""
    saida: list[Linha3D] = []
    inicio = 0
    for i in range(1, len(itens_trecho) + 1):
        if i == len(itens_trecho) or itens_trecho[i] != itens_trecho[inicio]:
            saida.append(Linha3D(tuple(pontos[inicio:i + 1]), itens_trecho[inicio]))
            inicio = i
    return saida


def varrer(cena: Cena3D, pontos: list[Ponto3], itens_trecho: list[int | None], tipos: list[str],
           raio: float) -> None:
    """O tubo pelos pontos (um item e um tipo por trecho), cortado onde a deflexão passa de LIMITE_MITRA_GRAUS:
    ali a junta redonda (a esfera de raio r, com o item do trecho que chega)."""
    inicio = 0
    for i in range(1, len(pontos) - 1):
        w_a = m.unitario(m.diferenca(pontos[i], pontos[i - 1]))
        w_b = m.unitario(m.diferenca(pontos[i + 1], pontos[i]))
        if m.deflexao_graus(w_a, w_b) > m.LIMITE_MITRA_GRAUS:
            _varrer_corrida(cena, pontos[inicio:i + 1], itens_trecho[inicio:i], tipos[inicio:i], raio)
            cena.pecas.append(Peca3D(JUNTA, itens_trecho[i - 1], m.esfera(pontos[i], raio)))
            inicio = i
    _varrer_corrida(cena, pontos[inicio:], itens_trecho[inicio:], tipos[inicio:], raio)


def _varrer_corrida(cena: Cena3D, pontos: list[Ponto3], itens_trecho: list[int | None], tipos: list[str],
                    raio: float) -> None:
    for malha, item, tipo in zip(m.tubo_varrido(pontos, raio), itens_trecho, tipos):
        cena.pecas.append(Peca3D(tipo, item, malha))


def tangentes_das_curvas(rota: Rota, d: float) -> tuple[dict[int, float], list[int]]:
    """{o número do nó: T = R·D·tan(δ/2) [m]} das curvas que CABEM e a lista dos nós das que não cabem (o docstring
    do módulo: em cada trecho, a soma das tangentes das duas pontas ≤ o comprimento, todas no seu R)."""
    deltas = deflexoes(rota)
    tangentes = {numero: no.r * d * math.tan(math.radians(deltas[numero - 1]) / 2.0)
                 for numero, no in enumerate(rota.nos, start=1) if no.componente == "curva"}
    nao_cabem: set[int] = set()
    for de, comprimento in enumerate(comprimentos(rota), start=1):
        if tangentes.get(de, 0.0) + tangentes.get(de + 1, 0.0) > comprimento:
            nao_cabem.update(n for n in (de, de + 1) if n in tangentes)
    return {n: t for n, t in tangentes.items() if n not in nao_cabem}, sorted(nao_cabem)


def arco(p: Ponto3, w_a: Ponto3, w_b: Ponto3, raio_curva: float, tangente: float, delta_graus: float
         ) -> list[Ponto3]:
    """Os pontos do arco de raio `raio_curva` [m] tangente às direções unitárias w_a (chega) e w_b (sai) no vértice
    p, da tangência de entrada p − T·w_a à de saída p + T·w_b (as duas calculadas assim, sem passar pelo centro), com
    N = ⌈δ/PASSO_ARCO_GRAUS⌉ cordas iguais (o docstring do módulo)."""
    entrada = m.soma(p, m.vezes(-tangente, w_a))
    saida = m.soma(p, m.vezes(tangente, w_b))
    n = m.unitario(m.diferenca(w_b, m.vezes(m.escalar(w_b, w_a), w_a)))
    centro = m.soma(entrada, m.vezes(raio_curva, n))
    cordas = max(1, math.ceil(delta_graus / PASSO_ARCO_GRAUS))
    delta = math.radians(delta_graus)
    pontos = [entrada]
    for j in range(1, cordas):
        theta = delta * j / cordas
        pontos.append(m.soma(m.soma(centro, m.vezes(-raio_curva * math.cos(theta), n)),
                             m.vezes(raio_curva * math.sin(theta), w_a)))
    pontos.append(saida)
    return pontos


def colar(cena: Cena3D, p: Ponto3, w: Ponto3, d: float, item: int, largura: float | None = None) -> None:
    """A marca de uma solda ou de uma sonda no ponto p de um tubo de direção w (o docstring do módulo). `largura` [m]: a ao longo
    do tubo, quando ela é conhecida."""
    meio = (COLAR_D * d if largura is None else largura) / 2.0
    raio = FATOR_COLAR * d / 2.0
    a, b = m.soma(p, m.vezes(-meio, w)), m.soma(p, m.vezes(meio, w))
    cena.pecas += [Peca3D(COLAR, item, m.tronco(a, b, raio, raio)),
                   Peca3D(COLAR, item, m.disco(a, m.vezes(-1.0, w), raio)),
                   Peca3D(COLAR, item, m.disco(b, w, raio))]


def cena_rota(rota: Rota, d: float | None, d2: float | None = None) -> Cena3D:
    """A cena 3D da rota com o tubo de diâmetro `d` [m] (o D da base) e a redução até `d2` [m] (o D2 da base); sem
    `d`, só a linha de centro (o docstring do módulo)."""
    cena = Cena3D("rota", d)
    lista = itens(rota)
    indice_trecho = {item.inicio: i for i, item in enumerate(lista) if item.tipo == TRECHO}
    indice_no = {item.inicio: i for i, item in enumerate(lista) if item.tipo == NO}
    p = [no.ponto for no in rota.nos]
    n = len(p)
    w = [m.unitario(m.diferenca(p[j + 1], p[j])) for j in range(n - 1)]
    for numero, ponto in enumerate(p, start=1):
        chave = "des.rota.no_entrada" if numero == 1 else "des.rota.no_saida" if numero == n else "des.rota.no"
        cena.rotulos.append(Rotulo3D(ponto, chave, (("n", numero),)))
        if numero in indice_no:
            cena.marcas.append(Marca3D(ponto, indice_no[numero]))
    if d is None:
        for numero in range(1, n):
            cena.linhas.append(Linha3D((p[numero - 1], p[numero]), indice_trecho[numero]))
        cena.notas.append(("des3d.nota.sem_d", ()))
        por_eixos(cena, max(comprimentos(rota)))
        return cena
    raio = d / 2.0
    tangentes, nao_cabem = tangentes_das_curvas(rota, d)
    deltas = deflexoes(rota)
    corrida: list[Ponto3] = [p[0]]
    itens_corrida: list[int | None] = []
    tipos: list[str] = []

    def fechar() -> None:
        if len(corrida) >= 2:
            varrer(cena, corrida, itens_corrida, tipos, raio)
            cena.linhas.extend(linhas_por_item(corrida, itens_corrida))

    for numero in range(1, n):          # o trecho do nó `numero` ao seguinte
        direcao = w[numero - 1]
        fim = m.soma(p[numero], m.vezes(-tangentes.get(numero + 1, 0.0), direcao))
        if fim != corrida[-1]:          # um trecho todo tomado pelas tangentes das curvas não tem parte reta
            corrida.append(fim)
            itens_corrida.append(indice_trecho[numero])
            tipos.append(TUBO)
        seguinte = numero + 1
        no = rota.nos[seguinte - 1]
        if seguinte == n:
            break
        if seguinte in tangentes:       # a curva que cabe: o arco tangente
            pontos = arco(p[seguinte - 1], direcao, w[seguinte - 1], no.r * d, tangentes[seguinte],
                          deltas[seguinte - 1])
            corrida.extend(pontos[1:])
            itens_corrida.extend([indice_no[seguinte]] * (len(pontos) - 1))
            tipos.extend([CURVA] * (len(pontos) - 1))
        elif no.componente in ("curva", "te_cego"):   # o canto: a junta redonda
            fechar()
            item = indice_no[seguinte]
            cena.pecas.append(Peca3D(JUNTA, item, m.esfera(p[seguinte - 1], raio)))
            if no.componente == "te_cego":
                ponta = m.soma(p[seguinte - 1], m.vezes(TOCO_D * d, direcao))
                cena.pecas += [Peca3D(TOCO, item, m.tronco(p[seguinte - 1], ponta, raio, raio)),
                               Peca3D(TAMPA, item, m.disco(ponta, direcao, raio))]
            corrida, itens_corrida, tipos = [p[seguinte - 1]], [], []
        elif no.componente:             # a solda e a sonda num nó reto
            colar(cena, p[seguinte - 1], direcao, d, indice_no[seguinte])
    fechar()
    primeiro, ultimo = rota.nos[0], rota.nos[-1]
    if primeiro.componente:             # só solda ou sonda (a validação da rota)
        colar(cena, p[0], w[0], d, indice_no[1])
    if ultimo.componente == "reducao":
        if d2 is None:
            raise ValueError("a redução precisa do D2")
        ponta = m.soma(p[-1], m.vezes(REDUCAO_D * d, w[-1]))
        cena.pecas.append(Peca3D(REDUCAO, indice_no[n], m.tronco(p[-1], ponta, raio, d2 / 2.0)))
    elif ultimo.componente:
        colar(cena, p[-1], w[-1], d, indice_no[n])
    cena.notas.append(("des3d.nota.escala", ()))
    if any(no.componente == "curva" for no in rota.nos):
        cena.notas.append(("des3d.nota.rota_curvas", (("passo", PASSO_ARCO_GRAUS),)))
    if nao_cabem:
        cena.notas.append(("des3d.nota.nao_cabem", (("nos", ", ".join(str(k) for k in nao_cabem)),)))
    if any(no.componente and no.componente != "curva" for no in rota.nos):
        cena.notas.append(("des3d.nota.marcas", ()))
    por_eixos(cena, max(comprimentos(rota)))
    return cena


def diametro_riser(d: float, camadas: tuple[Camada, ...]) -> float:
    """O diâmetro do tubo do riser desenhado [m]: o externo das camadas, D + 2·Σt/1000 (as espessuras em mm, somadas
    com math.fsum, como a seção em core/geometria/desenho_riser.py), ou o D da base sem camadas."""
    return d + 2.0 * math.fsum(c.espessura_mm for c in camadas) / 1000.0 if camadas else d


def cena_riser(perfil: Perfil, diametro: float | None) -> Cena3D:
    """A cena 3D do perfil do riser com o tubo de `diametro` [m]; sem ele, só a linha de centro (o docstring do
    módulo). O item de cada trecho é o índice (desde 0) do seu ponto de baixo, como no desenho do perfil."""
    cena = Cena3D("riser", diametro)
    p = [(q.x, q.y, q.z) for q in perfil.pontos]
    itens_trecho: list[int | None] = list(range(1, len(p)))
    if diametro is None:
        cena.linhas.extend(linhas_por_item(p, itens_trecho))
        cena.notas.append(("des3d.nota.sem_d", ()))
    else:
        varrer(cena, p, itens_trecho, [TUBO] * len(itens_trecho), diametro / 2.0)
        cena.linhas.extend(linhas_por_item(p, itens_trecho))
        cena.notas.append(("des3d.nota.escala", ()))
    catenaria = perfil.catenaria
    menor = perfil.menor_raio
    no_fim = menor is not None and menor.numero == len(p)
    cena.rotulos.append(Rotulo3D(p[0], "des.riser.topo"))
    if no_fim:
        cena.rotulos.append(Rotulo3D(p[-1], "des.riser.tdp_r_min" if catenaria is not None else "des.riser.fim_r_min",
                                     (("r", menor.r),)))
    else:
        cena.rotulos.append(Rotulo3D(p[-1], "des.riser.tdp" if catenaria is not None else "des.riser.fim"))
    if menor is not None:
        cena.marcas.append(Marca3D(p[menor.numero - 1], None))
        if not no_fim:
            cena.rotulos.append(Rotulo3D(p[menor.numero - 1], "des.riser.r_min", (("r", menor.r),)))
    reserva = perfil.pontos[-1].s
    if catenaria is not None:
        caixa = cena.caixa()
        sobra = FRACAO_FUNDO * _extensao(caixa, reserva)
        cena.fundo = Fundo(0.0, caixa[0][0] - sobra, caixa[1][0] + sobra, caixa[0][1] - sobra, caixa[1][1] + sobra)
        cena.notas.append(("des3d.nota.riser_fundo", ()))
    por_eixos(cena, reserva)
    return cena
