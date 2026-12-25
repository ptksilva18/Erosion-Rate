"""AS CÉLULAS DO CORTE DE UM PASSO da carcaça, em quadriláteros, no corte normal às tiras (core/cfd/carcaca/linha.py e vao.py), em milímetros. O corte
enrola-se depois em hélice (core/cfd/carcaca/enrolado.py).

A MOLDURA, de colunas ao longo do duto e fileiras da parede para o eixo: as primeiras `n_faixa` colunas estão em cima da tira, do ponto da boca no gancho ao
da boca na alma, com as camadas paralelas à parede; as outras, `n_boca`, em cima do vão, com a última fileira das camadas na linha reta da boca. As fileiras
de cima, até o miolo do tubo, não têm lugar aqui: enchem o que sobra (core/cfd/carcaca/lugar.py).

A TAMPA. Junto das pontas da malha a parede passa da carcaça a um furo liso, e ali o vão não existe. No lugar dele, embaixo da linha da boca, ficam as
camadas de uma parede que segue o círculo que toca as duas tiras na boca, com a tangente delas: `moldura` tem os pontos dela nessas colunas.

O VÃO, abaixo da linha da boca, em seis blocos: as camadas da alma, as do fundo e as do gancho, com a espessura que vai da das tiras, na boca, ao raio do
círculo do canto do bico; o miolo entre elas; e, do canto para o bico, as do fundo e as do gancho, encostadas umas nas outras. O canto do miolo junto da
dobra do fundo está na bissetriz dela, onde as camadas da alma e as do fundo se encontram.

O QUE ACOMPANHA QUEM. Cada ponto tem um peso w: 0 quando anda com esta tira, 1 com a seguinte. Quando as duas se afastam os do vão andam com a média
delas, nessa proporção, e as paredes continuam as de cada uma. Os da parede do fundo escorregam por ele, para o bico andar com o gancho: `do_fundo` é 1
neles e desce a 0 na borda das camadas (core/cfd/carcaca/lugar.py).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from core.cfd.carcaca.linha import comprimentos, repartir
from core.cfd.carcaca.vao import Vao

AMOSTRAS = 400                        # os pontos em que uma linha afastada da parede se mede
MENOS_NO_BICO = 3                     # as fileiras, ao menos, do canto do bico até ele
TIRA, PONTA_DO_BICO = 0, 1            # os pedaços lisos da parede de um vão


@dataclass(frozen=True)
class Recheio:
    """Os quadriláteros de um vão."""

    nos: np.ndarray                   # (n, 2) [mm]
    peso: np.ndarray                  # (n,): w
    do_fundo: np.ndarray              # (n,)
    na_moldura: np.ndarray            # (n, 2): a coluna e a fileira do ponto da moldura que cada um é; −1 nos que são só do vão
    quadrilateros: np.ndarray         # (q, 4), no sentido de x para y
    parede: np.ndarray                # (faces, 2): (o quadrilátero, o lado dele: do canto k ao k + 1)
    pedaco: np.ndarray                # (faces,): TIRA ou PONTA_DO_BICO
    camadas: np.ndarray               # (faces,): quantos quadriláteros há em cima de cada uma até a parede da frente ou a boca
    ate_a_boca: np.ndarray            # (faces,): se acabam na boca
    da_seguinte: np.ndarray           # (faces,): se são do gancho da tira seguinte


@dataclass(frozen=True)
class Molde:
    vao: Vao
    alturas: np.ndarray               # a distância à parede de cada fileira das camadas, com o 0 da parede [mm]
    moldura: np.ndarray               # (colunas + 1, fileiras, 2) [mm]
    peso: np.ndarray                  # (colunas + 1,): w
    n_faixa: int
    recheio: Recheio

    @property
    def colunas(self) -> int:
        return len(self.moldura) - 1

    @property
    def n_boca(self) -> int:
        return self.colunas - self.n_faixa


@dataclass(frozen=True)
class Contagem:
    """Quantos quadriláteros cada bloco tem ao longo da parede."""

    faixa: int
    boca: int                         # também ao longo do fundo
    alma: int                         # também ao longo do gancho
    bico: int


def contar(vao: Vao, espessura: float, tamanho: float) -> Contagem:
    """Os que não passam de `tamanho` [mm]."""
    m = vao.molhada
    do_gancho, do_fundo = vao.s_b - vao.s_gancho, vao.s_fundo - m.meio_da_dobra
    boca = vao.boca - espessura                             # os cantos ficam a 60° da corda, a meia espessura de cada ponta dela

    def em(comprimento: float, menos: int = 2) -> int:
        return max(menos, math.ceil(comprimento / tamanho - 1.0e-9))

    return Contagem(em(vao.s_b_a), em(max(boca, do_fundo)), em(max(m.meio_da_dobra - vao.s_a, do_gancho)),
                    em(max(vao.s_gancho, m.linha.comprimento - vao.s_fundo), MENOS_NO_BICO))


def desenhar(vao: Vao, alturas: np.ndarray, quantos: Contagem) -> Molde:
    linha, passo = vao.molhada.linha, np.array([vao.molhada.perfil.p, 0.0])
    fatia = alturas / alturas[-1]
    parede, normal = linha.em(np.linspace(vao.s_b, vao.s_a, quantos.faixa + 1))
    faixa = parede[:, None] + alturas[None, :, None] * normal[:, None]
    v = np.linspace(0.0, 1.0, quantos.boca + 1)
    boca = faixa[-1, -1] + v[:, None] * (faixa[0, -1] + passo - faixa[-1, -1])
    tampa = _entre(_do_circulo(vao, v), boca, fatia)
    tampa[0], tampa[-1] = faixa[-1], faixa[0] + passo
    moldura = np.concatenate([faixa, tampa[1:]])
    peso = np.concatenate([np.zeros(quantos.faixa), v])
    return Molde(vao, alturas, moldura, peso, quantos.faixa, _rechear(vao, moldura, fatia, quantos))


def _do_circulo(vao: Vao, v: np.ndarray) -> np.ndarray:
    """A parede da tampa: o arco, do ponto da boca na alma ao do gancho da tira seguinte."""
    linha, passo = vao.molhada.linha, vao.molhada.perfil.p
    (a, b), (n_a, n_b) = linha.em(np.array([vao.s_a, vao.s_b]))
    b = b + np.array([passo, 0.0])
    # |b − a − r·(n_a − n_b)| = 0, pela projeção na diferença das normais
    r = float((b - a) @ (n_a - n_b)) / float((n_a - n_b) @ (n_a - n_b))
    giro = math.acos(min(1.0, max(-1.0, float(n_a @ n_b))))
    peso_a, peso_b = np.sin((1.0 - v) * giro) / math.sin(giro), np.sin(v * giro) / math.sin(giro)
    return a + r * n_a - r * (peso_a[:, None] * n_a + peso_b[:, None] * n_b)


def _entre(parede: np.ndarray, borda: np.ndarray, fatia: np.ndarray) -> np.ndarray:
    """(n, fileiras, 2): as camadas entre a parede e a borda delas, ponto com ponto."""
    return parede[:, None] + fatia[None, :, None] * (borda - parede)[:, None]


class _Costura:
    """Os pontos do vão, numerados uma vez só."""

    def __init__(self) -> None:
        self.n = 0
        self.partes: list[tuple[np.ndarray, ...]] = []

    def por(self, nos: np.ndarray, peso: np.ndarray | float, do_fundo: np.ndarray | float = 0.0, moldura: np.ndarray | None = None) -> np.ndarray:
        """Os números de pontos novos (…, 2)."""
        forma = nos.shape[:-1]
        quantos = int(np.prod(forma))
        onde = np.full((quantos, 2), -1, dtype=np.int64) if moldura is None else moldura.reshape(-1, 2)
        self.partes.append((nos.reshape(-1, 2), np.broadcast_to(peso, forma).ravel(), np.broadcast_to(do_fundo, forma).ravel(), onde))
        self.n += quantos
        return np.arange(self.n - quantos, self.n).reshape(forma)

    def juntar(self) -> tuple[np.ndarray, ...]:
        return tuple(np.concatenate(x) for x in zip(*self.partes))


def _borda_da_alma(vao: Vao, espessura: float, n: int) -> np.ndarray:
    """(n + 1, 2): a borda das camadas da alma, da boca ao canto na bissetriz da dobra do fundo."""
    m, linha = vao.molhada, vao.molhada.linha
    canto, normal, anda = _bissetriz(vao)
    s = np.linspace(vao.s_a, m.meio_da_dobra, AMOSTRAS + 1)
    parede, normais = linha.em(s)
    afastada = parede + espessura * normais
    raio = m.perfil.raio_fundo
    longe = espessura if espessura <= raio else raio + (espessura - raio) / math.cos(m.perfil.phi / 2.0)
    aquem = (afastada - canto) @ anda < 0.0
    aquem[0] = True
    polilinha = np.concatenate([afastada[:int(np.argmin(aquem)) if not aquem.all() else len(aquem)], (canto + longe * normal)[None]])
    return repartir(polilinha, np.linspace(0.0, comprimentos(polilinha)[-1], n + 1))


def _bissetriz(vao: Vao) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(o meio da dobra do fundo, a normal ali, a direção de quem anda por ela)."""
    m = vao.molhada
    (canto,), _n = m.linha.em(m.meio_da_dobra)
    meio = m.perfil.phi / 2.0                               # a alma vai a φ e o fundo a 0
    return canto, np.array([math.sin(meio), -math.cos(meio)]), np.array([math.cos(meio), math.sin(meio)])


def _rechear(vao: Vao, moldura: np.ndarray, fatia: np.ndarray, q: Contagem) -> Recheio:
    m, linha, passo = vao.molhada, vao.molhada.linha, np.array([vao.molhada.perfil.p, 0.0])
    ultima, espessura = len(fatia) - 1, float(np.linalg.norm(moldura[0, -1] - moldura[0, 0]))
    u, v = np.linspace(0.0, 1.0, q.alma + 1), np.linspace(0.0, 1.0, q.boca + 1)
    c = _Costura()
    fileiras = np.arange(ultima + 1)
    colunas = q.faixa + np.arange(q.boca + 1)

    def da_moldura(coluna: np.ndarray, fileira: np.ndarray) -> np.ndarray:
        return np.stack(np.broadcast_arrays(coluna, fileira), axis=-1)

    # ---- as linhas que são da moldura
    na_alma = c.por(moldura[q.faixa], 0.0, 0.0, da_moldura(np.int64(q.faixa), fileiras))
    no_gancho = c.por(moldura[-1], 1.0, 0.0, da_moldura(np.int64(q.faixa + q.boca), fileiras))
    na_boca = np.concatenate([na_alma[-1:], c.por(moldura[colunas[1:-1], -1], v[1:-1], 0.0, da_moldura(colunas[1:-1], np.int64(ultima))), no_gancho[-1:]])
    # ---- as camadas da alma
    borda = _borda_da_alma(vao, espessura, q.alma)
    parede, _n = linha.em(vao.s_a + (m.meio_da_dobra - vao.s_a) * comprimentos(borda) / comprimentos(borda)[-1])
    alma = np.concatenate([na_alma[None], c.por(_entre(parede, borda, fatia)[1:], 0.0)])
    # ---- as do fundo: quem já está no trecho reto escorrega por ele
    (do_canto,), (sobe,) = linha.em(vao.s_fundo)
    canto = do_canto + vao.raio * sobe
    borda_f = borda[-1] + v[:, None] * (canto - borda[-1])
    s = m.meio_da_dobra + v * (vao.s_fundo - m.meio_da_dobra)
    peso_f = np.clip((s - m.comeco_do_fundo) / (vao.s_fundo - m.comeco_do_fundo), 0.0, 1.0)
    parede_f, _n = linha.em(s)
    fundo = np.concatenate([alma[-1:], c.por(_entre(parede_f, borda_f, fatia)[1:], peso_f[1:, None], (1.0 - fatia)[None])])
    # ---- as do gancho
    s = vao.s_b + u * (vao.s_gancho - vao.s_b)
    parede_g, normal_g = linha.em(s)
    borda_g = parede_g + passo + (espessura + u * (vao.raio - espessura))[:, None] * normal_g
    borda_g[-1] = canto
    novas = _entre(parede_g + passo, borda_g, fatia)[1:]
    gancho = np.concatenate([no_gancho[None], np.empty((q.alma, ultima + 1), dtype=np.int64)])
    gancho[1:-1] = c.por(novas[:-1], 1.0)
    gancho[-1, :-1] = c.por(novas[-1, :-1], 1.0)
    gancho[-1, -1] = fundo[-1, -1]
    # ---- o miolo, pelas quatro bordas dele
    a, b = u[1:-1, None, None], v[None, 1:-1, None]
    boca = moldura[colunas, -1]
    dentro = ((1.0 - b) * borda[1:-1, None] + b * borda_g[1:-1, None] + (1.0 - a) * boca[None, 1:-1] + a * borda_f[None, 1:-1]
              - (1.0 - a) * ((1.0 - b) * boca[0] + b * boca[-1]) - a * ((1.0 - b) * borda[-1] + b * canto))
    a, b = a[..., 0], b[..., 0]
    peso = b + (1.0 - a) * v[None, 1:-1] + a * peso_f[None, 1:-1] - (1.0 - a) * b - a * b
    miolo = np.empty((q.alma + 1, q.boca + 1), dtype=np.int64)
    miolo[0], miolo[-1], miolo[:, 0], miolo[:, -1] = na_boca, fundo[:, -1], alma[:, -1], gancho[:, -1]
    miolo[1:-1, 1:-1] = c.por(dentro, peso)
    # ---- do canto para o bico
    w = np.linspace(0.0, 1.0, q.bico + 1)
    parede_1, _n = linha.em(vao.s_fundo + w * (linha.comprimento - vao.s_fundo))
    parede_2, _n = linha.em((1.0 - w) * vao.s_gancho)
    parede_2 = parede_2 + passo
    meio = (parede_1 + parede_2) / 2.0
    meio[0] = canto
    um = np.concatenate([fundo[-1:], c.por(_entre(parede_1, meio, fatia)[1:], 1.0, (1.0 - fatia)[None])])
    outro = np.concatenate([gancho[-1:], np.empty((q.bico, ultima + 1), dtype=np.int64)])
    outro[1:, :-1] = c.por(_entre(parede_2, meio, fatia)[1:, :-1], 1.0)
    outro[1:, -1] = um[1:, -1]
    # ---- juntos
    nos, pesos, do_fundo, na_moldura = c.juntar()
    quadrilateros = np.concatenate([_grade(x) for x in (alma, fundo, gancho, miolo, um, outro)])
    quadrilateros = _para_o_mesmo_lado(nos, quadrilateros)
    lados = [_pares(x[:, 0]) for x in (alma, fundo, gancho, um, outro)]
    ponta = np.concatenate([_pares(um[-1]), _pares(outro[-1])])
    pares = np.concatenate([*lados, ponta])
    da_parede = _lados(quadrilateros, pares)
    pedaco = np.concatenate([np.full(sum(map(len, lados)), TIRA), np.full(len(ponta), PONTA_DO_BICO)])
    camadas, ate_a_boca = _subir(quadrilateros, da_parede, _pares(na_boca))
    do_gancho = np.repeat([False, False, True, False, True, False], [*map(len, lados), len(ponta)])
    return Recheio(nos, pesos, do_fundo, na_moldura, quadrilateros, da_parede, pedaco, camadas, ate_a_boca, do_gancho)


# ---- os quadriláteros ----------------------------------------------------------------------------------------------------------------------------------
def _grade(numeros: np.ndarray) -> np.ndarray:
    return np.stack([numeros[:-1, :-1], numeros[1:, :-1], numeros[1:, 1:], numeros[:-1, 1:]], axis=-1).reshape(-1, 4)


def _pares(numeros: np.ndarray) -> np.ndarray:
    return np.stack([numeros[:-1], numeros[1:]], axis=1)


def areas(nos: np.ndarray, quadrilateros: np.ndarray) -> np.ndarray:
    """Positivas no sentido de x para y."""
    p = nos[quadrilateros]
    a, b = p[:, 2] - p[:, 0], p[:, 3] - p[:, 1]
    return 0.5 * (a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0])


def _para_o_mesmo_lado(nos: np.ndarray, quadrilateros: np.ndarray) -> np.ndarray:
    return np.where(areas(nos, quadrilateros)[:, None] < 0.0, quadrilateros[:, ::-1], quadrilateros)


def _lados(quadrilateros: np.ndarray, pares: np.ndarray) -> np.ndarray:
    """(o quadrilátero, o lado dele) de cada par de pontos da borda."""
    n = int(quadrilateros.max()) + 1
    a, b = quadrilateros, np.roll(quadrilateros, -1, axis=1)
    chave = (np.minimum(a, b) * n + np.maximum(a, b)).ravel()
    ordem = np.argsort(chave, kind="stable")
    procura = pares.min(axis=1) * n + pares.max(axis=1)
    onde = np.searchsorted(chave[ordem], procura)
    achados = ordem[onde]
    if not np.array_equal(chave[achados], procura):
        raise ValueError("um lado que não é de quadrilátero nenhum")
    return np.stack([achados // 4, achados % 4], axis=1)


def _subir(quadrilateros: np.ndarray, parede: np.ndarray, boca: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(quantos quadriláteros se atravessam, de lado a lado, a partir de cada face da parede; se o último dá na boca)."""
    n = int(quadrilateros.max()) + 1
    a, b = quadrilateros, np.roll(quadrilateros, -1, axis=1)
    chave = (np.minimum(a, b) * n + np.maximum(a, b)).ravel()
    ordem = np.argsort(chave, kind="stable")
    igual = np.flatnonzero(chave[ordem][1:] == chave[ordem][:-1])
    do_outro = np.full(len(chave), -1, dtype=np.int64)
    do_outro[ordem[igual]], do_outro[ordem[igual + 1]] = ordem[igual + 1], ordem[igual]
    na_boca = np.isin(np.arange(len(chave)), _lados(quadrilateros, boca) @ np.array([4, 1]))
    camadas, chegou = np.zeros(len(parede), dtype=np.int64), np.zeros(len(parede), dtype=bool)
    quais, aqui = np.arange(len(parede)), parede @ np.array([4, 1])
    while len(quais):
        camadas[quais] += 1
        saida = aqui // 4 * 4 + (aqui % 4 + 2) % 4
        chegou[quais] = na_boca[saida]
        segue = do_outro[saida] >= 0
        quais, aqui = quais[segue], do_outro[saida[segue]]
    return camadas, chegou
