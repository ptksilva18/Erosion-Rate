"""O VÃO ENTRE UMA TIRA E A SEGUINTE, no corte normal a elas (core/cfd/carcaca/linha.py): de um lado a alma e o fundo de uma, do outro o gancho da outra,
que é a mesma linha um passo adiante.

O CÍRCULO QUE CABE. Em cada ponto do lado do gancho há um só círculo que o toca ali e, por dentro do vão, toca o outro lado sem o atravessar. A ABERTURA é o
ângulo entre as duas tangentes nos pontos em que ele toca: 0 entre duas paredes paralelas, e cresce para a boca. Ele não se procura, calcula-se: com b o
ponto, n a normal e r o raio, o centro b + r·n está a r do outro lado,
    de uma reta que passa por q, com normal m       r = (b − q)·m/(1 − n·m)
    de um arco de centro C e raio R, v = b − C      r = (R² − |v|²)/(2·(v·n ∓ R)), com − quando o fluido está fora do arco e + quando está do lado do C
e vale o menor dos que tocam mesmo o trecho.

A BOCA fica onde a abertura é ABRE. Ali a camada de células da parede de cada tira passa da face de dentro para o vão, e os dois cantos da linha da boca são
pontos em que se encontram cinco quadriláteros: dois retos, da camada, e três que dividem o resto, 60° cada um quando a abertura é essa.

O CANTO DO BICO é o ponto parecido do outro lado: dele para o bico só há as camadas do fundo e do gancho, encostadas uma na outra; o miolo do vão acaba ali.
Ele tem de tocar o fundo. Num vão estreito, em que o gancho fica perto da alma, a abertura do fundo não chega a ABRE, e serve a maior que ele tem.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from core.cfd.carcaca.linha import Arco, Linha, Molhada

ABRE = math.radians(60.0)
_BUSCA = 400                          # os pontos em que se procura, antes de apertar entre dois deles


@dataclass(frozen=True)
class Toque:
    raio: float                       # o do círculo [mm]
    s: float                          # onde ele toca o outro lado
    abertura: float                   # [rad]


def tocar(linha: Linha, passo: float, s: float, desde: float) -> Toque | None:
    """O círculo que toca o gancho da tira seguinte em `s` e esta tira de `desde` em diante; None quando não há nenhum."""
    (b,), (n,) = linha.em(s)
    b = b + np.array([passo, 0.0])
    melhor = None
    for trecho, comeca in zip(linha.trechos, linha.emendas.tolist()):
        if comeca + trecho.comprimento <= desde:
            continue
        if isinstance(trecho, Arco):
            v, fora = b - np.array(trecho.centro), trecho.sinal > 0.0
            divide = 2.0 * (float(v @ n) - trecho.raio if fora else float(v @ n) + trecho.raio)
            if divide == 0.0:
                continue
            r = (trecho.raio ** 2 - float(v @ v)) / divide
            if not fora and r > trecho.raio:                   # maior que a dobra: não chega ao fundo dela
                continue
            ate = v + r * n
            angulo = (trecho.sinal * (math.atan2(ate[1], ate[0]) - trecho.de)) % (2.0 * math.pi)
            local = trecho.raio * angulo
        else:
            d = np.array(trecho.direcao)
            m = np.array([d[1], -d[0]])
            divide = 1.0 - float(n @ m)
            if divide <= 0.0:
                continue
            q = np.array(trecho.comeco)
            r = float((b - q) @ m) / divide
            local = float((b + r * n - q) @ d)
        onde = comeca + local
        if r > 0.0 and 0.0 <= local <= trecho.comprimento and onde >= desde and (melhor is None or r < melhor[0]):
            melhor = r, onde
    if melhor is None:
        return None
    _p, (do_outro,) = linha.em(melhor[1])
    return Toque(melhor[0], melhor[1], math.pi - math.acos(min(1.0, max(-1.0, float(n @ do_outro)))))


@dataclass(frozen=True)
class Vao:
    molhada: Molhada
    s_b: float                        # a boca, no gancho da tira seguinte [mm]
    s_a: float                        # a boca, na alma desta
    s_gancho: float | None            # o canto do bico, no gancho e no fundo; None quando nenhum círculo toca o fundo com abertura que baste
    s_fundo: float | None
    raio: float                       # o do círculo dele [mm]

    @property
    def s_b_a(self) -> float:
        """Quanto há de parede da boca de um lado de uma tira à do outro [mm]."""
        return self.s_a - self.s_b

    @property
    def boca(self) -> float:
        """A corda da boca [mm]."""
        (a,), _n = self.molhada.linha.em(self.s_a)
        (b,), _n = self.molhada.linha.em(self.s_b)
        return math.dist(a, b + np.array([self.molhada.perfil.p, 0.0]))


def medir(m: Molhada) -> Vao:
    """ValueError quando o vão não tem boca: as duas tiras se tocam."""
    linha, passo = m.linha, m.perfil.p
    # nenhum círculo que toca esta tira antes do meio da face de dentro é do vão
    desde = m.fim_do_gancho + m.perfil.reto / 2.0
    s = np.linspace(0.0, m.fim_do_gancho, _BUSCA + 1).tolist()
    toques = [tocar(linha, passo, x, desde) for x in s]
    dentro = [t is not None and t.abertura <= ABRE for t in toques]
    if not any(dentro):
        raise ValueError("o vão da carcaça não tem boca")
    ultimo = len(dentro) - 1 - dentro[::-1].index(True)
    boca = _apertar(linha, passo, desde, s[ultimo], s[min(ultimo + 1, _BUSCA)], lambda t: t.abertura <= ABRE)
    # o canto do bico: a maior abertura até ABRE, a partir do bico, com o círculo no fundo
    no_fundo = [t is not None and t.s >= m.meio_da_dobra and t.abertura <= ABRE for t in toques]
    quantos = no_fundo.index(False) if False in no_fundo else len(no_fundo)
    s_gancho = s_fundo = None
    raio = 0.0
    if quantos > 1:
        s_gancho = _apertar(linha, passo, desde, s[quantos - 1], s[min(quantos, _BUSCA)], lambda t: t.s >= m.meio_da_dobra and t.abertura <= ABRE)
        canto = tocar(linha, passo, s_gancho, desde)
        s_fundo, raio = canto.s, canto.raio
    return Vao(m, boca, tocar(linha, passo, boca, desde).s, s_gancho, s_fundo, raio)


def _apertar(linha: Linha, passo: float, desde: float, dentro: float, fora: float, serve) -> float:
    """O último lugar que serve entre um que serve e um que não, ao arredondamento do número."""
    while True:
        meio = (dentro + fora) / 2.0
        if not dentro < meio < fora:
            return dentro
        t = tocar(linha, passo, meio, desde)
        if t is not None and serve(t):
            dentro = meio
        else:
            fora = meio
