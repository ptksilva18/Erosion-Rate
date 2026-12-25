"""AS GRADES DAS PAREDES de um choke: o θ e o Z de cada ponto da malha na parede de fora da gaiola, na do corpo e na do furo da gaiola. Longe das bocas são as
linhas de core/cfd/choke/linhas.py. Em cada boca redonda, o contorno do bloco de quadriláteros vai para o círculo (`abrir`), e o deslocamento de cada ponto dele
some em linha reta ao longo da linha que sai dali, até o meio do caminho para a boca seguinte.

A linha i dá a volta no eixo; a k vai de baixo para cima.
"""
from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from core.cfd.choke.discos import contorno, preencher
from core.cfd.choke.linhas import QUADRADO, Linhas, entre_duas
from core.cfd.guarnicao import Medidas

ALCANCE_DA_BOCA = 1.8               # até onde, em meias larguras da boca da entrada, as linhas se deslocam em volta do corpo
FOLGA_DA_PAREDE = 0.5               # a parte do espaço entre uma boca e o piso ou o teto em que as linhas não se mexem: ali ficam as camadas deles
CAMADAS_D = 0.06                    # e o máximo dela [D]


def voltar(angulo: np.ndarray) -> np.ndarray:
    """O mesmo ângulo, entre −π e π."""
    return np.angle(np.exp(1j * angulo))


@dataclass(frozen=True)
class Bloco:
    """O dos quadriláteros de uma boca numa grade."""

    i: int                          # a linha em que ele começa em volta
    k: int                          # e de baixo para cima
    n: int                          # as células de lado
    angulo: float                   # o θ do meio da boca
    cota: float                     # o Z dele
    altura: int | None = None       # quantas células de lado de baixo para cima, numa janela que o obturador corta; None = n

    @property
    def alto(self) -> int:
        return self.n if self.altura is None else self.altura


@dataclass(frozen=True)
class Limites:
    """Onde o deslocamento das linhas some."""

    para_menos: float               # em volta, do meio da boca para cada lado [rad]
    para_mais: float
    embaixo: float                  # o Z
    em_cima: float


def _em_volta(angulos: np.ndarray, k: int, de: int, passo: int, centro: float) -> tuple[np.ndarray, np.ndarray]:
    """(as linhas da meia volta que sai de `de` no sentido de `passo`, o ângulo de cada uma contado do `centro`, contínuo)."""
    quais = (de + passo * np.arange(angulos.shape[0] // 2)) % angulos.shape[0]
    x = voltar(angulos[quais, k] - centro)
    return quais, x[0] + np.concatenate([[0.0], np.cumsum(voltar(np.diff(x)))])


def abrir(angulos: np.ndarray, cotas: np.ndarray, raio: float, bloco: Bloco, circulo: np.ndarray, limites: Limites) -> None:
    """Leva o contorno do `bloco` para `circulo` (4·n, 2) [m], as posições dele de lado e em altura a partir do meio da boca, na ordem de
    core/cfd/choke/discos.contorno, numa parede cilíndrica de `raio`. Muda `angulos` e `cotas` (em volta, de baixo para cima)."""
    n, em_volta = bloco.n, angulos.shape[0]
    p, q, _uniforme = contorno(n)
    alvo = np.arcsin(circulo[:, 0] / raio)
    for b in np.flatnonzero(q <= bloco.alto):
        i, k = (bloco.i + p[b]) % em_volta, bloco.k + q[b]
        d_angulo = alvo[b] - voltar(angulos[i, k] - bloco.angulo)
        d_cota = bloco.cota + circulo[b, 1] - cotas[i, k]
        angulos[i, k] += d_angulo                          # o ponto do contorno, e depois as linhas que saem dele, sem ele
        cotas[i, k] += d_cota
        if p[b] in (0, n):
            sentido, limite = (1, limites.para_mais) if p[b] == n else (-1, limites.para_menos)
            quais, x = _em_volta(angulos, k, i, sentido, bloco.angulo)
            de = sentido * x[0] - sentido * d_angulo
            some = np.clip(1.0 - (sentido * x[1:] - de) / (limite - de), 0.0, 1.0)
            angulos[quais[1:], k] += d_angulo * some
            cotas[quais[1:], k] += d_cota * some
        if q[b] in (0, n):
            quais = np.arange(k + 1, cotas.shape[1]) if q[b] == n else np.arange(k - 1, -1, -1)
            limite, de = limites.em_cima if q[b] == n else limites.embaixo, cotas[i, k] - d_cota
            some = np.clip(1.0 - (cotas[i, quais] - de) / (limite - de), 0.0, 1.0)
            cotas[i, quais] += d_cota * some
            angulos[i, quais] += d_angulo * some


def encher(angulos: np.ndarray, cotas: np.ndarray, bloco: Bloco) -> None:
    """Os pontos de dentro do bloco, pela interpolação transfinita do contorno; no alto de uma janela cortada, os da borda do obturador, em linha reta."""
    onde = np.ix_((bloco.i + np.arange(bloco.n + 1)) % angulos.shape[0], bloco.k + np.arange(bloco.alto + 1))
    x = np.stack([voltar(angulos[onde] - bloco.angulo), cotas[onde]], axis=-1)
    if bloco.altura is not None:
        t = (np.arange(bloco.n + 1) / bloco.n)[:, None]
        x[:, -1] = (1.0 - t) * x[0, -1] + t * x[-1, -1]
    preencher(x)
    angulos[onde], cotas[onde] = x[..., 0] + bloco.angulo, x[..., 1]


def _limites_da_janela(m: Medidas, fileira: int, embaixo: float, em_cima: float) -> Limites:
    """Os de uma janela, com o que há `embaixo` da primeira fileira e `em_cima` da última."""
    z, meia = m.fileiras[fileira], m.entre_janelas / 2.0
    return Limites(meia, meia, z - m.passo / 2.0 if fileira else embaixo, z + m.passo / 2.0 if fileira + 1 < m.n_fileiras else em_cima)


def _folga(m: Medidas, espaco: float) -> float:
    return min(CAMADAS_D * m.d, FOLGA_DA_PAREDE * espaco)


def da_gaiola(m: Medidas, linhas: Linhas, n_janela: int, circulos: Sequence[np.ndarray]) -> tuple[np.ndarray, np.ndarray, list[Bloco]]:
    """(os θ, os Z, os blocos das janelas, fileira por fileira) da parede de fora da gaiola. `circulos`: o contorno das janelas de
    cada fileira [m]."""
    angulos = np.repeat(linhas.angulos[:, None], linhas.n_alto + 1, axis=1)
    cotas = np.repeat(linhas.cotas[None], linhas.n_em_volta, axis=0)
    embaixo = m.piso + _folga(m, m.base - m.raio_janela)
    em_cima = m.altura / 2.0 - _folga(m, m.altura / 2.0 - m.fileiras[-1] - m.raio_janela)
    blocos = [Bloco(j * linhas.por_janela, linhas.fileiras[f], n_janela, angulo, z) for f, z in enumerate(m.fileiras) for j, angulo in enumerate(m.janelas)]
    for indice, bloco in enumerate(blocos):
        abrir(angulos, cotas, m.raio_gaiola, bloco, circulos[indice // m.n_janelas], _limites_da_janela(m, indice // m.n_janelas, embaixo, em_cima))
    for bloco in blocos:
        encher(angulos, cotas, bloco)
    return angulos, cotas, blocos


def _esticar(x: np.ndarray, a: int, b: int, meio: float, limite: float) -> np.ndarray:
    """As linhas x com a de número a em −meio e a de número b em meio: o deslocamento é linear entre as duas e some em ±limite."""
    da, db = -meio - x[a], meio - x[b]
    return x + np.interp(x, [-limite, x[a], x[b], limite], [0.0, da, db, 0.0])


def do_corpo(m: Medidas, linhas: Linhas, circulo: np.ndarray) -> tuple[np.ndarray, np.ndarray, Bloco]:
    """(os θ, os Z, o bloco da boca da entrada) da parede do corpo. `circulo`: o contorno da boca, visto da linha de entrada [m]."""
    n, meia_boca = linhas.n_lado, math.asin(m.d / 2.0 / m.raio_corpo)
    boca = Bloco(linhas.boca[0], linhas.boca[1], n, 0.0, 0.0)
    quadrado, alcance = QUADRADO * m.d / 2.0, min(ALCANCE_DA_BOCA * meia_boca, 0.95 * math.pi)
    altura = m.altura / 2.0 - _folga(m, m.altura / 2.0 - m.d / 2.0)
    # em volta, contados do meio da boca e em ordem
    ordem = np.argsort(voltar(linhas.angulos))
    x = voltar(linhas.angulos)[ordem]
    a = int(np.flatnonzero(ordem == boca.i)[0])
    esticados = np.empty(len(x))
    esticados[ordem] = _esticar(x, a, a + n, math.asin(quadrado / m.raio_corpo), alcance)
    angulos = np.repeat(esticados[:, None], linhas.n_alto + 1, axis=1)
    cotas = np.repeat(_esticar(linhas.cotas, boca.k, boca.k + n, quadrado, altura)[None], linhas.n_em_volta, axis=0)
    abrir(angulos, cotas, m.raio_corpo, boca, circulo, Limites(alcance, alcance, -altura, altura))
    encher(angulos, cotas, boca)
    return angulos, cotas, boca


def do_furo(m: Medidas, cotas_retas: np.ndarray, n_volta: int, n_janela: int, blocos: Sequence[tuple[int, int | None, np.ndarray] | None]
            ) -> tuple[np.ndarray, np.ndarray, list[Bloco]]:
    """(os θ, os Z, os blocos das janelas abertas) da parede do furo da gaiola, com `n_volta` faces em volta. `blocos`: de cada fileira, (a cota em que o bloco
    dela começa, a altura dele, o contorno dela), None na fechada."""
    uniforme = 2.0 * math.pi * np.arange(n_volta) / n_volta
    meio = math.asin(QUADRADO * m.raio_janela / m.raio_furo)
    primeiras = [round(angulo / (2.0 * math.pi) * n_volta - n_janela / 2.0) for angulo in m.janelas]
    # em volta, as linhas de cada janela no quadrado dela, e as de entre duas a crescer dele até o meio
    da_janela = np.linspace(-meio, meio, n_janela + 1)[:-1]
    ajuste = np.empty(n_volta)
    for angulo, esta, seguinte in zip(m.janelas, primeiras, [*primeiras[1:], primeiras[0] + n_volta]):
        entre = entre_duas(seguinte - esta - n_janela, 2.0 * meio / n_janela, m.entre_janelas - 2.0 * meio)[:-1]
        ajuste[np.arange(esta, seguinte) % n_volta] = angulo + np.concatenate([da_janela, meio + entre])
    # do fim do furo, onde a seção é a de um tubo, até a primeira janela
    embaixo = m.fileiras[0] - m.raio_janela
    x = np.clip((cotas_retas - m.fim_do_furo - 0.1 * (embaixo - m.fim_do_furo)) / (0.9 * (embaixo - m.fim_do_furo)), 0.0, 1.0)
    angulos = uniforme[:, None] + voltar(ajuste - uniforme)[:, None] * suave(x)[None]
    cotas = np.repeat(cotas_retas[None], n_volta, axis=0)
    saida: list[Bloco] = []
    for f, bloco in enumerate(blocos):
        if bloco is None:
            continue
        k, altura, circulo = bloco
        livre = m.obturador if m.corda(f) is not None else (m.fileiras[f] + m.raio_janela + m.obturador) / 2.0
        limites = _limites_da_janela(m, f, embaixo - 0.6 * (embaixo - m.fim_do_furo), livre)
        limites = Limites(limites.para_menos, limites.para_mais, limites.embaixo, min(limites.em_cima, livre))
        for angulo, esta in zip(m.janelas, primeiras):
            saida.append(Bloco(esta % n_volta, k, n_janela, angulo, m.fileiras[f], altura))
            abrir(angulos, cotas, m.raio_furo, saida[-1], circulo, limites)
    for bloco in saida:
        encher(angulos, cotas, bloco)
    return angulos, cotas, saida


def suave(x: np.ndarray) -> np.ndarray:
    """De 0 a 1, com a inclinação zero nas duas pontas."""
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)

