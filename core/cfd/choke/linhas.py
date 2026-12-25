"""AS LINHAS DA GALERIA: os θ, os Z e os r em que a malha dela tem pontos (core/cfd/guarnicao.py), antes de as bocas redondas as deslocarem
(core/cfd/choke/grades.py).

Na parede da gaiola, cada janela tem n_janela células de lado no quadrado inscrito nela, e as mesmas linhas valem para todas as fileiras. Na do corpo, a boca
da entrada tem n_lado células de lado, o do núcleo da seção dos dois tubos. As linhas são as mesmas nas duas paredes; da boca só se pede que n_lado delas
caibam no quadrado que ela ocupa, BOCA_D diâmetros para cada lado do eixo, com a menor sobra. Para isso o programa varia o tamanho das células entre as
janelas e o próprio n_lado, que tem de ser par (a simetria da seção). O furo tem 4·n_lado faces em volta: n_janela em cada janela, e as que sobram repartidas entre elas.
"""
from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from core.cfd import estacoes
from core.cfd.guarnicao import Medidas
from core.cfd.estacoes import Faixa

BOCA_D = 0.39                       # meio lado do bloco da boca da entrada [D]; o quadrado inscrito nela tem 0.354
SOBRA_BOA = 0.05                    # a sobra que se aceita sem procurar um n_lado maior, em partes daquele meio lado
SOBRA_MAXIMA = 0.35                 # com mais que isto as linhas se inclinam demais entre as duas paredes
TAMANHOS = np.geomspace(0.25, 3.0, 60)        # os que se experimentam, em partes do tamanho pedido
LARGA_NO_FURO = 1.5                 # a maior face do furo da gaiola entre duas janelas, em partes do tamanho pedido
ENTRE_JANELAS = 3                   # as menos que há ali
QUADRADO = math.sqrt(0.5)           # meio lado do quadrado inscrito num círculo de raio 1


@dataclass(frozen=True)
class Tamanhos:
    n_lado: int                     # o menor número de células de lado do núcleo das seções
    n_janela: int                   # as de lado do quadrado de uma janela
    h1: float                       # a altura da primeira célula [m]
    h1_janela: float                # a da parede das janelas
    crescimento: float
    tamanho: float                  # o das células longe das paredes e das janelas [m]


@dataclass(frozen=True)
class Linhas:
    n_lado: int
    angulos: np.ndarray             # (n_em_volta,) [rad], a partir da primeira janela
    cotas: np.ndarray               # (n_alto + 1,) [m]
    raios: np.ndarray               # (n_fundo + 1,), da gaiola ao corpo [m]
    por_janela: int                 # quantos θ há de uma janela à seguinte
    fileiras: tuple[int, ...]       # a cota em que o quadrado de cada fileira começa
    boca: tuple[int, int]           # o θ e a cota em que o bloco da boca da entrada começa

    @property
    def n_em_volta(self) -> int:
        return len(self.angulos)

    @property
    def n_alto(self) -> int:
        return len(self.cotas) - 1

    @property
    def n_fundo(self) -> int:
        return len(self.raios) - 1


def menor_lado(m: Medidas, t: Tamanhos) -> int:
    """O menor n_lado que serve à seção e às janelas no furo da gaiola."""
    quadrado = 2.0 * math.asin(QUADRADO * m.raio_janela / m.raio_furo)
    face, vao = quadrado / t.n_janela, m.entre_janelas - quadrado
    larga, entre = max(face, LARGA_NO_FURO * t.tamanho / m.raio_furo), ENTRE_JANELAS
    while np.minimum(_crescem(entre, t.crescimento) * face, larga).sum() < (1.0 - 1.0e-9) * vao:
        entre += 1
    return 2 * math.ceil(max(t.n_lado, m.n_janelas * (t.n_janela + entre) / 4.0) / 2.0 - 1.0e-9)


def _crescem(n: int, g: float) -> np.ndarray:
    """O tamanho de n faces entre duas janelas, em faces delas: crescem à razão g até o meio, das duas pontas."""
    i = np.arange(n)
    return g ** np.minimum(i + 1, n - i)


def entre_duas(n: int, face: float, vao: float) -> np.ndarray:
    """(n + 1,): as pontas de n faces que enchem o `vao` entre duas janelas de faces do tamanho `face`, do mesmo jeito dos dois lados: 0 … vao."""
    de, ate = 1.0e-3, 1.0e3
    for _vez in range(200):                                          # a soma cresce com a razão
        g = math.sqrt(de * ate)
        de, ate = (g, ate) if _crescem(n, g).sum() * face < vao else (de, g)
    soma = np.concatenate([[0.0], np.cumsum(_crescem(n, g))])
    return vao * soma / soma[-1]


def _angulos(m: Medidas, t: Tamanhos, tamanho: float) -> np.ndarray:
    """Os de uma janela, a partir do canto do quadrado dela, até a seguinte; zero no meio dela."""
    meio, face = math.asin(QUADRADO * m.raio_janela / m.raio_gaiola), 2.0 / t.n_janela
    faixas = [Faixa(-math.pi, meio, meio * face), Faixa(m.entre_janelas - meio, 3.0 * math.pi, meio * face),
              Faixa(meio, m.entre_janelas - meio, tamanho / m.raio_gaiola)]
    entre = estacoes.distribuir(faixas, t.crescimento, [meio, m.entre_janelas - meio])
    return np.concatenate([np.linspace(-meio, meio, t.n_janela + 1)[:-1], entre[:-1]])


def _cotas(m: Medidas, t: Tamanhos, tamanho: float) -> tuple[np.ndarray, tuple[int, ...]]:
    meio, parede = QUADRADO * m.raio_janela, estacoes.tamanho_junto_da_parede(t.h1, t.crescimento)
    faixas = [Faixa(-m.altura / 2.0, -m.altura / 2.0, parede), Faixa(m.altura / 2.0, m.altura / 2.0, parede), Faixa(-m.altura, m.altura, tamanho)]
    faixas += [Faixa(z - meio, z + meio, 2.0 * meio / t.n_janela) for z in m.fileiras]
    saida, comecos, de = [-m.altura / 2.0], [], -m.altura / 2.0
    for z in m.fileiras:
        saida += estacoes.distribuir(faixas, t.crescimento, [de, z - meio])[1:]
        comecos.append(len(saida) - 1)
        saida += np.linspace(z - meio, z + meio, t.n_janela + 1)[1:].tolist()
        de = z + meio
    saida += estacoes.distribuir(faixas, t.crescimento, [de, m.altura / 2.0])[1:]
    return np.array(saida), tuple(comecos)


def _melhor(linhas: np.ndarray, n: int, meio: float) -> tuple[float, int]:
    """(a sobra, a primeira) das n + 1 linhas seguidas que mais perto chegam de ir de −meio a meio."""
    sobra = np.maximum(np.abs(linhas[:-n] + meio), np.abs(linhas[n:] - meio)) / meio
    i = int(sobra.argmin())
    return float(sobra[i]), i


def tracar(m: Medidas, t: Tamanhos) -> Linhas | None:
    """None quando n_lado linhas não cabem no quadrado da boca de jeito nenhum: a galeria é estreita demais para as janelas que tem."""
    em_volta, de_alto = BOCA_D * m.d / m.raio_corpo, BOCA_D * m.d
    # em altura, a linha da borda da boca não pode chegar às que não se mexem, as do piso e as do teto (core/cfd/choke/grades.py)
    maxima_em_z = min(SOBRA_MAXIMA, 0.9 * ((m.altura + m.d) / 4.0 / de_alto - 1.0))
    todos_angulos = [_angulos(m, t, x * t.tamanho) for x in TAMANHOS]
    todas_cotas = [_cotas(m, t, x * t.tamanho) for x in TAMANHOS]
    voltas = [np.concatenate([a + k * m.entre_janelas for k in range(-m.n_janelas, m.n_janelas + 1)]) + m.giro for a in todos_angulos]
    primeiro = menor_lado(m, t)
    achado: tuple[float, int, int, int, int, int] | None = None
    for n in range(primeiro, 3 * primeiro + 1, 2):
        em_theta = min(((*_melhor(v, n, em_volta), k) for k, v in enumerate(voltas) if m.n_janelas * len(todos_angulos[k]) > n), default=None)
        em_z = min(((*_melhor(c, n, de_alto), k) for k, (c, _f) in enumerate(todas_cotas) if len(c) > n + 4), default=None)
        if em_theta is None or em_z is None or em_theta[0] > SOBRA_MAXIMA or em_z[0] > maxima_em_z:
            continue
        sobra = max(em_theta[0], em_z[0])
        # uma sobra menor vale um n_lado maior só até certo ponto: as células crescem com o quadrado dele
        nota = max(sobra, SOBRA_BOA) * math.sqrt(n / primeiro)
        if achado is None or nota < achado[0]:
            achado = (nota, n, em_theta[1], em_theta[2], em_z[1], em_z[2])
        if sobra <= SOBRA_BOA:
            break
    if achado is None:
        return None
    _nota, n, i, qual, k, qual_cota = achado
    por_janela = len(todos_angulos[qual])
    cotas, fileiras = todas_cotas[qual_cota]
    angulos = np.concatenate([todos_angulos[qual] + j * m.entre_janelas for j in range(m.n_janelas)]) + m.giro
    parede = estacoes.tamanho_junto_da_parede(t.h1, t.crescimento)
    fundo = estacoes.distribuir([Faixa(0.0, 0.0, parede), Faixa(m.folga, m.folga, parede), Faixa(0.0, m.folga, t.tamanho)], t.crescimento, [0.0, m.folga])
    return Linhas(n, angulos, cotas, m.raio_gaiola + np.array(fundo), por_janela, fileiras, (i % len(angulos), k))


def cotas_do_furo(m: Medidas, t: Tamanhos, blocos: Sequence[tuple[float, float, int] | None]) -> tuple[np.ndarray, list[int | None]]:
    """(os Z das linhas do furo da gaiola, do fim dele ao obturador; onde o bloco de cada fileira começa). `blocos`: de cada fileira, (de que Z a que Z, em quantas
    células), None na fechada."""
    faixas = [Faixa(m.fim_do_furo, m.obturador, t.tamanho)] + [Faixa(a, b, (b - a) / n) for a, b, n in filter(None, blocos)]
    saida, comecos, de = [m.fim_do_furo], [], m.fim_do_furo
    for bloco in blocos:
        if bloco is None:
            comecos.append(None)
            continue
        a, b, n = bloco
        saida += estacoes.distribuir(faixas, t.crescimento, [de, a])[1:]
        comecos.append(len(saida) - 1)
        saida += np.linspace(a, b, n + 1)[1:].tolist()
        de = b
    if de < m.obturador:
        saida += estacoes.distribuir(faixas, t.crescimento, [de, m.obturador])[1:]
    return np.array(saida), comecos
