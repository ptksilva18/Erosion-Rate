"""A SEÇÃO da malha estruturada: o corte do tubo em «O», igual em todas as estações (só o raio muda numa redução).

Da parede para o eixo, três partes, com `n_volta` faces em volta do tubo (um múltiplo de 8):

  as CAMADAS     anéis concêntricos com a parede, a primeira célula de altura h1 e cada uma g vezes a anterior: as linhas são
                 raios do círculo, perpendiculares à parede (a referência de cálculo, C.6, pede a malha ortogonal na parede);
  a TRANSIÇÃO    do último anel ao núcleo: a 1.ª célula dela continua a progressão das camadas, e as seguintes caminham para o
                 tamanho do núcleo numa progressão geométrica que fecha a distância de cada linha;
  o NÚCLEO       um quadrado de lados em arco, com n_volta/4 células de cada lado. O canto fica a CANTO do raio de dentro das
                 camadas, e os lados fazem 120° nele: três blocos se encontram ali, e 120° é o que os deixa iguais.

Os cantos do núcleo ficam a 45° das direções e1 e e2 da seção: a malha é simétrica em relação a e1, a e2 e às duas diagonais
(o C.6 diz que uma malha não simétrica pode desviar o escoamento). Com n_volta múltiplo de 8, cada plano de simetria é uma
linha da malha.

A NUMERAÇÃO dos pontos de uma seção: o anel m = 0 é a parede, m = n_camadas o fim das camadas, m = n_camadas + n_transicao a
borda do núcleo; em cada anel, j = 0 … n_volta − 1, a partir de e1 no sentido de e2; depois os pontos de dentro do núcleo,
(i, k) = 1 … n_lado − 1, com i ao longo de e1 e k ao longo de e2.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

# a distância do canto do núcleo ao eixo, em raios de dentro das camadas, e o meio ângulo do lado dele. Medidos de 0.50 a 0.75
# e de 10° a 25°, com 32, 64 e 96 faces em volta: 0.6 e 15° dão a menor não ortogonalidade (26° com 96 faces) com a distorção
# abaixo de 1
CANTO = 0.6
MEIO_ANGULO_LADO = math.radians(15.0)     # o lado do núcleo é um arco de 30°: o canto do quadrado passa de 90° a 120°
FRACAO_CAMADAS = 0.5                  # as camadas ocupam no máximo metade do menor raio


@dataclass(frozen=True)
class Secao:
    n_volta: int
    n_camadas: int
    n_transicao: int
    h1: float                         # [m]
    crescimento: float

    @property
    def n_lado(self) -> int:
        return self.n_volta // 4

    @property
    def n_aneis(self) -> int:
        """Os anéis de pontos, da parede à borda do núcleo."""
        return self.n_camadas + self.n_transicao + 1

    @property
    def n_pontos(self) -> int:
        return self.n_volta * self.n_aneis + (self.n_lado - 1) ** 2

    @property
    def n_celulas(self) -> int:
        return self.n_lado ** 2 + self.n_volta * (self.n_camadas + self.n_transicao)

    @property
    def espessura(self) -> float:
        """A das camadas, juntas [m]."""
        return float(profundidades(self.h1, self.crescimento, self.n_camadas)[-1])


def profundidades(h1: float, g: float, n: int) -> np.ndarray:
    """A distância à parede de cada anel das camadas: 0, h1, h1·(1 + g), … (n + 1 valores) [m]."""
    return np.concatenate(([0.0], np.cumsum(h1 * g ** np.arange(n))))


def tamanho_nucleo(raio_dentro: float, n_lado: int, canto: float = CANTO) -> float:
    """O lado de uma célula do núcleo: a corda do lado dele em n_lado partes [m]."""
    return math.sqrt(2.0) * canto * raio_dentro / n_lado


def seguinte(altura: float, g: float, alvo: float) -> float:
    """A altura da célula seguinte a uma de `altura`: g vezes maior (ou menor), sem passar de `alvo`."""
    return min(altura * g, alvo) if altura < alvo else max(altura / g, alvo)


def dimensionar(n_volta: int, h1: float, g: float, raio: float, espessura_maxima: float,
                camadas: int | None, canto: float = CANTO) -> Secao | None:
    """A seção para o tubo de `raio`: as camadas crescem até a célula chegar ao tamanho do núcleo, ou até a espessura
    máxima (ou são as `camadas` pedidas), e a transição tem as células que faltam para nenhuma razão entre vizinhas passar
    de g. None quando nem as camadas pedidas, nem a primeira, cabem em `espessura_maxima`."""
    n_lado = n_volta // 4
    n = 1
    if camadas is not None:
        n = camadas
        if profundidades(h1, g, n)[-1] > espessura_maxima:
            return None
    else:
        if h1 > espessura_maxima:
            return None
        while True:
            fundo = float(profundidades(h1, g, n + 1)[-1])
            if fundo > espessura_maxima or h1 * g ** n > tamanho_nucleo(raio - fundo, n_lado, canto):
                break
            n += 1
    dentro = raio - float(profundidades(h1, g, n)[-1])
    alvo = tamanho_nucleo(dentro, n_lado, canto)
    # a linha mais comprida da transição é a do meio do lado do núcleo
    falta = dentro - _borda_do_nucleo(n_lado, canto, MEIO_ANGULO_LADO)[n_lado // 2, 0] * dentro
    altura, passos, soma = h1 * g ** (n - 1), 0, 0.0
    while soma < falta or passos < 2:
        altura = seguinte(altura, g, alvo)
        soma += altura
        passos += 1
    return Secao(n_volta, n, passos, h1, g)


def _borda_do_nucleo(n_lado: int, canto: float, meio_angulo: float) -> np.ndarray:
    """O lado do núcleo do lado de +e1, de −45° a +45°, com o raio de dentro das camadas igual a 1: n_lado + 1 pontos
    igualmente espaçados num arco de 2·`meio_angulo` que passa pelos dois cantos."""
    meio = canto * math.sqrt(0.5)                    # meia corda, e a distância dela ao eixo
    raio = meio / math.sin(meio_angulo)
    angulo = meio_angulo * (2.0 * np.arange(n_lado + 1) / n_lado - 1.0)
    x = meio + raio * (np.cos(angulo) - math.cos(meio_angulo))
    y = raio * np.sin(angulo)
    y = (y - y[::-1]) / 2.0                          # o par simétrico, igual ao bit
    x = (x + x[::-1]) / 2.0
    return np.column_stack([x, y])


def quadrilateros(s: Secao) -> np.ndarray:
    """As células da seção: (n_celulas, 4) números de ponto, no sentido anti-horário visto de jusante (de e1 para e2); as dos
    anéis primeiro, da parede para dentro, depois as do núcleo."""
    n, volta, j = s.n_lado, s.n_volta, np.arange(s.n_volta)
    aneis = [np.column_stack([(m + 1) * volta + j, m * volta + j, m * volta + (j + 1) % volta, (m + 1) * volta + (j + 1) % volta])
             for m in range(s.n_aneis - 1)]
    nucleo = pontos_do_nucleo(s)
    dentro = np.stack([nucleo[:-1, :-1], nucleo[1:, :-1], nucleo[1:, 1:], nucleo[:-1, 1:]], axis=-1).reshape(-1, 4)
    return np.concatenate([*aneis, dentro])


def pontos_do_nucleo(s: Secao) -> np.ndarray:
    """(n_lado + 1, n_lado + 1): os números dos pontos do núcleo e da borda dele, [i, k] com i ao longo de e1 e k ao longo de e2."""
    n, volta, borda, p = s.n_lado, s.n_volta, (s.n_aneis - 1) * s.n_volta, np.arange(s.n_lado + 1)
    nucleo = np.empty((n + 1, n + 1), dtype=np.int64)
    for lado, onde in enumerate(((n, p), (n - p, n), (0, n - p), (p, 0))):   # os lados de +e1, +e2, −e1 e −e2
        nucleo[onde] = borda + (lado * n + p - n // 2) % volta
    nucleo[1:n, 1:n] = volta * s.n_aneis + np.arange((n - 1) ** 2).reshape(n - 1, n - 1)
    return nucleo


def girados(s: Secao, quarto: int) -> np.ndarray:
    """O número do ponto em que cada ponto da seção cai com ela girada de `quarto` quartos de volta, de e1 para e2."""
    n, volta = s.n_lado, s.n_volta
    j = (np.arange(volta) + quarto * (volta // 4)) % volta
    dentro = np.arange((n - 1) ** 2).reshape(n - 1, n - 1)
    giro = np.empty_like(dentro)
    i, k = np.meshgrid(np.arange(1, n) - n // 2, np.arange(1, n) - n // 2, indexing="ij")
    ig, kg = _girar(i, k, quarto)
    giro[i + n // 2 - 1, k + n // 2 - 1] = dentro[ig + n // 2 - 1, kg + n // 2 - 1]
    return np.concatenate([(np.arange(s.n_aneis)[:, None] * volta + j).reshape(-1), volta * s.n_aneis + giro.reshape(-1)])


def lados(s: Secao, quarto: int) -> np.ndarray:
    """De que lado de um diâmetro da seção está cada ponto dela: +1 do lado da direção que faz `quarto` quartos de volta com e1
    (de e1 para e2), −1 do outro lado e 0 em cima do diâmetro, que é uma linha da malha."""
    n, volta = s.n_lado, s.n_volta
    j = (np.arange(volta) - quarto * (volta // 4)) % volta
    anel = np.where(j < volta // 4, 1, np.where((j == volta // 4) | (j == 3 * volta // 4), 0, np.where(j < 3 * volta // 4, -1, 1)))
    i = np.sign(np.arange(1, n) - n // 2)
    dentro = np.broadcast_to(i[:, None] if quarto % 2 == 0 else i, (n - 1, n - 1)) * (1 if quarto % 4 < 2 else -1)
    return np.concatenate([np.tile(anel, s.n_aneis), dentro.reshape(-1)])


def diametro(s: Secao, quarto: int) -> np.ndarray:
    """Os números dos pontos de um diâmetro da seção, da parede do lado que faz `quarto` quartos de volta com e1 à oposta."""
    n, volta, m = s.n_lado, s.n_volta, np.arange(s.n_aneis)
    j = (quarto % 4) * (volta // 4)
    dentro = np.arange((n - 1) ** 2).reshape(n - 1, n - 1)          # [i − 1, k − 1]
    meio = dentro[:, n // 2 - 1] if quarto % 2 == 0 else dentro[n // 2 - 1]
    meio = volta * s.n_aneis + (meio[::-1] if quarto % 4 < 2 else meio)
    return np.concatenate([m * volta + j, meio, m[::-1] * volta + (j + volta // 2) % volta])


def espelho(s: Secao, quarto: int) -> np.ndarray:
    """O número do ponto simétrico de cada ponto da seção em relação ao diâmetro de `lados`."""
    n, volta = s.n_lado, s.n_volta
    # θ → π + 2·quarto·90° − θ, em faces
    j = (volta // 2 + quarto * (volta // 2) - np.arange(volta)) % volta
    aneis = (np.arange(s.n_aneis)[:, None] * volta + j).reshape(-1)
    dentro = np.arange((n - 1) ** 2).reshape(n - 1, n - 1)
    dentro = dentro[::-1] if quarto % 2 == 0 else dentro[:, ::-1]
    return np.concatenate([aneis, volta * s.n_aneis + dentro.reshape(-1)])


@dataclass(frozen=True)
class Forma:
    """O que da seção não depende do raio, com o raio de dentro das camadas igual a 1."""

    direcoes: np.ndarray       # (n_volta, 2): cos e sen de cada raio
    borda: np.ndarray          # (n_volta, 2): a borda do núcleo, na ordem dos raios
    nucleo: np.ndarray         # ((n_lado − 1)², 2): os pontos de dentro dele
    canto: float = CANTO


def forma(secao: Secao, canto: float = CANTO, meio_angulo: float = MEIO_ANGULO_LADO) -> Forma:
    """Com outro `canto` ou outro ângulo do lado, a seção de uma boca do corpo de um choke (core/cfd/choke/discos.py)."""
    n, volta = secao.n_lado, secao.n_volta
    # as direções: um oitavo de volta calculado, os outros por reflexão (a simetria vale ao bit)
    oitavo = volta // 8
    c = np.array([math.cos(2.0 * math.pi * j / volta) for j in range(oitavo + 1)])
    s = np.array([math.sin(2.0 * math.pi * j / volta) for j in range(oitavo + 1)])
    c[oitavo] = s[oitavo] = math.sqrt(0.5)
    direcoes = np.empty((volta, 2))
    lado = _borda_do_nucleo(n, canto, meio_angulo)
    borda = np.empty((volta, 2))
    for j in range(volta):
        quarto, resto = divmod(j, volta // 4)
        x, y = (c[resto], s[resto]) if resto <= oitavo else (s[volta // 4 - resto], c[volta // 4 - resto])
        direcoes[j] = _girar(x, y, quarto)
        # o quarto j → o lado do núcleo: o raio j = 0 é o meio do lado de +e1
        quarto_lado, i = divmod(j + oitavo, volta // 4)
        borda[j] = _girar(lado[i, 0], lado[i, 1], quarto_lado)
    # o núcleo pela interpolação transfinita entre os quatro lados (Gordon e Hall, 1973): i ao longo de e1, k de e2. O lado
    # de +e1 dá x em função de k (lado[k, 0]), e o de +e2 dá x em função de i (lado[i, 1]); os opostos são o reflexo deles
    v = 2.0 * np.arange(n + 1) / n - 1.0
    x = np.outer(v, lado[:, 0] - lado[n, 0]) + lado[:, 1:2]
    nucleo = np.stack([x, x.T], axis=-1)[1:n, 1:n].reshape(-1, 2)
    return Forma(direcoes, borda, nucleo, canto)


def _girar(x: float, y: float, quartos: int) -> tuple[float, float]:
    """Um giro de `quartos` quartos de volta, sem arredondamento."""
    return ((x, y), (-y, x), (-x, -y), (y, -x))[quartos % 4]


def progressao(comprimento: np.ndarray, primeira: np.ndarray, n: int) -> np.ndarray:
    """Para cada linha de `comprimento` [m], as n + 1 distâncias (frações dele, de 0 a 1) da progressão geométrica de n
    células que começa com uma de altura `primeira`: a razão q resolve primeira·(1 + q + … + q^(n−1)) = comprimento. Onde a
    primeira sozinha já passa do comprimento, as n células são iguais."""
    alvo = np.asarray(comprimento, dtype=float) / np.asarray(primeira, dtype=float)
    iguais = alvo <= 1.0
    soma = lambda q: sum(q ** i for i in range(n))          # noqa: E731 (a soma direta: exata também em q = 1)
    a, b = np.zeros_like(alvo), np.ones_like(alvo)
    while np.any(soma(b)[~iguais] < alvo[~iguais]) if np.any(~iguais) else False:
        b = np.where(soma(b) < alvo, 2.0 * b, b)
    for _ in range(200):
        q = 0.5 * (a + b)
        menor = soma(q) < alvo
        a, b = np.where(menor, q, a), np.where(menor, b, q)
    q = np.where(iguais, 1.0, 0.5 * (a + b))
    partes = np.stack([q ** i for i in range(n)], axis=-1)
    partes = partes / partes.sum(axis=-1, keepdims=True)
    fracoes = np.concatenate([np.zeros((*partes.shape[:-1], 1)), np.cumsum(partes, axis=-1)], axis=-1)
    fracoes[..., -1] = 1.0
    return fracoes


def pontos_de_dentro(secao: Secao, f: Forma, raio_dentro: float) -> np.ndarray:
    """Os pontos da transição (sem o anel das camadas) e do núcleo de uma seção com `raio_dentro`, na numeração do
    docstring do módulo, a partir do anel n_camadas + 1: (n_volta·n_transicao + (n_lado − 1)², 2) [m]."""
    fim = f.direcoes * raio_dentro
    borda = f.borda * raio_dentro
    comprimento = np.hypot(*(borda - fim).T)
    comprimento = _simetrizar(comprimento, secao.n_volta)
    ultima = secao.h1 * secao.crescimento ** (secao.n_camadas - 1)
    primeira = seguinte(ultima, secao.crescimento, tamanho_nucleo(raio_dentro, secao.n_lado, f.canto))
    t = progressao(comprimento, np.full(secao.n_volta, primeira), secao.n_transicao)
    aneis = [fim * (1.0 - t[:, i:i + 1]) + borda * t[:, i:i + 1] for i in range(1, secao.n_transicao)]
    return np.concatenate([*aneis, borda, f.nucleo * raio_dentro])


def _simetrizar(valores: np.ndarray, volta: int) -> np.ndarray:
    """O valor do primeiro oitavo de volta repetido nos outros sete: a simetria ao bit."""
    j = np.arange(volta) % (volta // 4)
    return valores[np.where(j <= volta // 8, j, volta // 4 - j)]
