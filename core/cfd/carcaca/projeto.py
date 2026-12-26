"""OS TAMANHOS DA MALHA DE UMA CARCAÇA: do perfil da tira (core/geometria/camadas/tira.py) ao molde do passo, à seção do tubo e à caixa em que ela entra.

O LADO DAS FACES da parede é `tamanho` raios de fora do gancho. O valor inicial, π/12, põe seis delas no quarto de volta que recebe o escoamento: cada uma
vira 15°, e o ângulo de impacto muda isso de uma para a outra.

AS CAMADAS da parede são as mesmas do tubo, da primeira célula em diante, até a espessura que o vão deixa: FRACAO do que for menor, a boca ou a profundidade
dele. Se nem duas cabem, a primeira célula encolhe até caberem, e o y⁺ sai menor que o pedido, com o aviso de sempre (core/cfd/camada_limite.py). O
encontro com o miolo do tubo fica no primeiro anel que está ALCANCE passos ou mais da face de dentro, sem passar de RAIO_OCUPADO do raio.

O BICO entre o gancho e o fundo do vão, que não tem altura, fecha onde a passagem é a maior de duas: a que o gancho deixa a PSI do ponto em que encosta, e a
de FOLGA_DO_GRAO diâmetros do maior grão. Dali para dentro não há malha: nenhum grão entra, e o fluido está parado.

AS COLUNAS E AS FACES EM VOLTA. As faces em volta têm de ser um múltiplo de 8 (a seção do tubo) e das colunas de uma volta da hélice. Entre as contagens de
colunas que servem, das que o tamanho pede a SOBRA a mais, fica a que faz menos células.

A CAIXA vai de uma ponta do domínio à outra, menos um passo de furo liso em cada uma, em que a entrada e a saída são as de um tubo. As estações dela são as das
colunas, com o passo que a carcaça tem em cada lugar (core/cfd/carcaca/passo.py). Dentro dela as primeiras
estações ainda são de furo liso, e as de mais um passo levam dele à carcaça. As de furo liso, LISO ou mais, crescem para a ponta na progressão da malha: ali
as linhas da hélice encontram um plano e fazem prismas, com o lado de uma face em volta por um e o de uma estação por outro, e a última estação mede ao
menos 1/DEITADO do lado. Mais curta, a linha entre os meios de duas células vizinhas anda quase no plano da face.
"""
from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from core.cfd import secao_malha
from core.cfd.camada_limite import PrimeiraCelula
from core.cfd.carcaca import molde, vao
from core.cfd.carcaca.enrolado import Encaixe, Enrolado
from core.cfd.carcaca.linha import molhada
from core.cfd.carcaca.molde import Contagem, Molde
from core.cfd.carcaca.passo import Passo
from core.cfd.secao_malha import Secao
from core.dnv.avisos import ErroEntrada
from core.geometria.camadas.dados import ALMA, DIREITA
from core.geometria.camadas.tira import Escondido, Perfil

MM = 1.0e-3
TAMANHO = math.pi / 12.0              # o valor inicial do lado das faces [raios de fora do gancho]
FRACAO = 0.2
MENOS_CAMADAS = 2
ALCANCE = 0.35                        # [passos]
RAIO_OCUPADO = 0.45
PSI, PSI_MAXIMO = math.radians(30.0), math.radians(50.0)
FOLGA_DO_GRAO, CABE_O_GRAO = 1.5, 1.05        # a passagem do bico pedida e a menor que serve [diâmetros do grão]
SOBRA = 12
LISO, DEITADO = 4, 6.0


@dataclass(frozen=True)
class Carcaca:
    """A carcaça do duto, com todas as cotas do lado molhado."""

    perfil: Perfil                    # com o passo nominal
    passo: Passo
    sentido: str
    frente: str
    folga_min: float                  # as do intertravamento [mm]
    folga_max: float
    escondido: Escondido | None = None        # o que o fluido não molha, que só se desenha; None sem a largura da tira


@dataclass(frozen=True)
class Projeto:
    molde: Molde
    secao: Secao
    celula: PrimeiraCelula


def bico(raio_gancho: float, d_p: float) -> float:
    """Onde o bico se fecha: quanto o arco do gancho já se afastou do ponto em que encosta [rad]. `d_p`: o maior grão [mm]."""
    pede = 1.0 - FOLGA_DO_GRAO * d_p / raio_gancho
    psi = min(max(PSI, math.acos(max(pede, -1.0))), PSI_MAXIMO)
    passagem = raio_gancho * (1.0 - math.cos(psi))
    if passagem < CABE_O_GRAO * d_p:
        raise ErroEntrada("erro.cfd.carcaca_grao", d=d_p * 1.0e3, maximo=passagem / CABE_O_GRAO * 1.0e3)
    return psi


def _em_volta(quantos: Contagem, entradas: int, pedidas: int) -> tuple[Contagem, int]:
    """(a contagem com as colunas a mais na faixa, as faces em volta): o docstring do módulo."""
    menos = quantos.faixa + quantos.boca
    melhor = None
    for m in range(menos, menos + SOBRA + 1):
        multiplo = math.lcm(entradas * m, 8)
        n = multiplo * math.ceil(pedidas / multiplo)
        if melhor is None or m * n < melhor[0]:
            melhor = m * n, m, n
    _celulas, m, n = melhor
    return Contagem(quantos.faixa + m - menos, quantos.boca, quantos.alma, quantos.bico), n


def projetar(c: Carcaca, tamanho: float, crescimento: float, celula: Callable[[float | None], PrimeiraCelula], n_volta: int, raio: float,
             d_p: float) -> Projeto:
    """`celula`: a primeira célula com a altura dada, ou a do y⁺ sem ela; `n_volta`: as faces em volta que a malha do tubo pede; `raio` e `d_p` em metros."""
    perf = c.perfil
    psi = bico(perf.raio_gancho, d_p / MM)
    try:
        do_vao = vao.medir(molhada(perf, psi))
        if do_vao.s_gancho is None:
            raise ValueError("nenhum círculo toca o fundo do vão")
    except ValueError as erro:
        raise ErroEntrada("erro.cfd.carcaca_vao", folga=perf.folga, passo=c.passo.nominal) from erro
    maxima = FRACAO * min(do_vao.boca, perf.profundidade)
    primeira = celula(None)
    cabe = maxima * MM / float(secao_malha.profundidades(1.0, crescimento, MENOS_CAMADAS)[-1])
    if primeira.h1 > cabe:
        primeira = celula(cabe)
    n = MENOS_CAMADAS
    while secao_malha.profundidades(primeira.h1, crescimento, n + 1)[-1] <= maxima * MM:
        n += 1
    alturas = secao_malha.profundidades(primeira.h1, crescimento, n) / MM
    alvo = min(alturas[-1] + ALCANCE * c.passo.nominal, RAIO_OCUPADO * raio / MM)
    fora = n + MENOS_CAMADAS
    while secao_malha.profundidades(primeira.h1, crescimento, fora)[-1] < alvo * MM:
        fora += 1
    quantos, n_volta = _em_volta(molde.contar(do_vao, float(alturas[-1]), tamanho * perf.raio_gancho), c.passo.entradas, n_volta)
    ocupado = secao_malha.profundidades(primeira.h1, crescimento, fora)[-1]
    secao = secao_malha.dimensionar(n_volta, primeira.h1, crescimento, raio, max(ocupado, secao_malha.FRACAO_CAMADAS * raio), fora)
    return Projeto(molde.desenhar(do_vao, alturas, quantos), secao, primeira)


@dataclass(frozen=True)
class Estendida:
    """A caixa ao longo de um duto."""

    estacoes: np.ndarray              # os s delas [m]
    liso: int                         # quantas são de furo liso, em cada ponta


def caixa(c: Carcaca, p: Projeto, comprimento: float, raio: float) -> Estendida:
    """Num duto deste `comprimento` e deste `raio` [m]; ErroEntrada quando ele não dá lugar a uma volta da carcaça."""
    m, nas_pontas = p.molde.colunas, c.passo.em(np.array([0.0, comprimento]))
    na_ponta = 2.0 * raio * math.sin(math.pi / p.secao.n_volta) / DEITADO
    liso = max(LISO, math.ceil(math.log(max(na_ponta * m / float(nas_pontas.min()), 1.0)) / math.log(p.secao.crescimento)))
    crescem = nas_pontas[:, None] / m * np.cumsum(p.secao.crescimento ** np.arange(1, liso + 1))
    fora = nas_pontas + crescem[:, -1]
    # o que não é da passagem tem de dar ao menos uma volta do vão de cada entrada
    menos = (2 * c.passo.entradas + 3) * m
    de, ate = c.passo.tiras(np.array([fora[0], comprimento - fora[1]]))
    cabem = math.floor((ate - de) * m) if fora.sum() < comprimento else 0
    if cabem < menos:
        raise ErroEntrada("erro.cfd.carcaca_curta", comprimento=comprimento, minimo=menos / m * float(nas_pontas.max()) + float(fora.sum()))
    s = c.passo.s((de + ate) / 2.0 + (np.arange(cabem + 1) - cabem / 2.0) / m)
    return Estendida(np.concatenate([s[0] - crescem[0, ::-1], s, s[-1] + crescem[1]]), liso)


def enrolar(c: Carcaca, p: Projeto, k0: int, no_duto: Estendida, giro: float) -> Enrolado:
    """`k0`: a estação do tubo em que a caixa começa; `giro`: o sinal do ângulo com que os pontos da seção andam em volta do escoamento, +1 à direita dele."""
    contra = c.frente == ALMA                                                # a alma de frente: a carcaça vista do outro lado
    a_direita = c.sentido == DIREITA
    # virada de ponta a ponta, uma hélice continua com a mesma mão
    kappa = (1 if a_direita else -1) * (-1 if contra else 1) * (1 if giro > 0.0 else -1)
    return Enrolado(p.molde, Encaixe(p.secao.n_volta, p.secao.n_camadas, k0, len(no_duto.estacoes) - 1, c.passo.entradas, no_duto.liso, p.molde.colunas,
                                     contra, kappa))
