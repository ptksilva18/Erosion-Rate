"""A direção de que se vê a mancha mais gasta de uma parede com outras paredes na frente (core/cfd/vista_do_pico.py): numa cena de quadrados postos à mão e
num choke, contra o raio que sai de cada face para quem olha."""
from __future__ import annotations

from dataclasses import dataclass
from functools import cache
from types import SimpleNamespace

import numpy as np
import pytest

from core.cfd import cena_erosao, superficie, vista_do_pico
from core.cfd.malha_bloco import centro_e_area
from core.cfd.superficie import Superficie
from tests.malha_casos import choke

FALTA = ((1, 1), (1, -1), (-1, 1), (-1, -1))
SEIS = np.vstack([np.eye(3), -np.eye(3)])


@dataclass
class Quadrados:
    cantos: np.ndarray

    def __post_init__(self) -> None:
        self.centros, area = centro_e_area(self.cantos)
        self.areas = np.linalg.norm(area, axis=1)
        self.normais = area / self.areas[:, None]


def _quadrado(centro, normal, lado: float) -> np.ndarray:
    n = np.array(normal, dtype=float) / np.linalg.norm(normal)
    a = np.cross(n, [1.0, 0.0, 0.0] if abs(n[0]) < 0.9 else [0.0, 1.0, 0.0])
    a *= lado / 2.0 / np.linalg.norm(a)
    b = np.cross(n, a)
    return np.array(centro, dtype=float) + np.array([a + b, b - a, -a - b, a - b])


def _direcao(*quadrados: np.ndarray) -> tuple[float, float, float]:
    """A de quem quer ver o primeiro."""
    return vista_do_pico.direcao(Quadrados(np.stack(quadrados)), np.eye(len(quadrados))[0])


CHAO = _quadrado((0, 0, 0), (0, 0, -1), 0.1)                 # o fluido está em cima: a normal, para fora dele, desce


def _tampa(v, vira: float = 1.0) -> np.ndarray:
    """No caminho da direção v, com o lado do fluido voltado para quem olha de lá, ou, com vira = −1, para o chão."""
    v = np.array(v, dtype=float)
    return _quadrado(v, -vira * v, 0.3)


@pytest.mark.parametrize("livre", FALTA)
def test_o_canto_que_sobra(livre):
    """De cima veem-no os quatro cantos, as quatro arestas e o lado: com o lado, as arestas e três cantos tapados, fica o quarto canto. As tampas viradas ao
    contrário não se desenham, e não tapam nada."""
    de_cima = [(0, 0, 1), (1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), *[(*c, 1) for c in FALTA if c != livre]]
    assert _direcao(CHAO, *map(_tampa, de_cima)) == pytest.approx(np.array([*livre, 1.0]) / np.sqrt(3.0), abs=1e-15)
    assert _direcao(CHAO) == _direcao(CHAO, *[_tampa(v, -1.0) for v in de_cima]) == (0.0, 0.0, 1.0)


def test_dentro_de_uma_caixa_fechada():
    """Nenhuma direção a vê: fica o canto mais de frente, e nunca um que a vê por trás. Com um lado aberto, vê-se por ele."""
    face = _quadrado((0, 0, 0), (-3, -1, -2), 0.1)
    assert _direcao(face, *[_quadrado(n, -n, 2.0) for n in SEIS]) == pytest.approx(np.ones(3) / np.sqrt(3.0), abs=1e-15)
    aberta_em_cima = [_quadrado(n, -n, 4.0) for n in SEIS if n[2] <= 0.0]                  # com as paredes ao dobro da altura
    assert _direcao(face, *aberta_em_cima) == (0.0, 0.0, 1.0)


@cache
def _choke() -> tuple[object, Superficie]:
    res = choke()
    return res, superficie.da_malha(res.malha)


def _raio_livre(parede: Superficie, face: int, v: np.ndarray) -> bool:
    """O raio do meio da face para quem olha contra as metades de cada face desenhada, pela solução do sistema o + t·v = a + u·e1 + w·e2."""
    desenhadas = np.flatnonzero((parede.normais @ v < -1e-9) & (np.arange(len(parede)) != face))
    q = parede.cantos[desenhadas]
    a = np.concatenate([q[:, 0], q[:, 0]])
    e1, e2 = np.concatenate([q[:, 1], q[:, 2]]) - a, np.concatenate([q[:, 2], q[:, 3]]) - a
    sistema = np.stack([e1, e2, np.broadcast_to(-v, e1.shape)], axis=2)
    com_area = np.abs(np.linalg.det(sistema)) > 0.0
    u, w, t = np.linalg.solve(sistema[com_area], (parede.centros[face] - a[com_area])[:, :, None])[:, :, 0].T
    rente = 1e-9                                                                # a aresta de duas metades é das duas
    return not ((t > 1e-6 * np.sqrt(parede.areas[face])) & (u >= -rente) & (w >= -rente) & (u + w <= 1.0 + rente)).any()


@pytest.mark.parametrize("semente", range(6))
def test_num_choke(semente):
    """Uma mancha num lugar sorteado do corpo, da gaiola, do obturador ou do furo: a direção é a de que mais se vê dela, e o que se vê é a soma das faces com o
    raio livre."""
    _res, parede = _choke()
    meio = parede.centros[np.random.default_rng(semente).choice(np.flatnonzero(parede.no_alvo))]
    perda = np.exp(-(((parede.centros - meio) / 0.01) ** 2).sum(axis=1))
    mancha = np.flatnonzero(perda >= 0.5 * perda.max())
    assert 3 < len(mancha) <= vista_do_pico.FACES_MAXIMO
    vistas = [sum(float(parede.areas[f] * -(parede.normais[f] @ v)) for f in mancha if parede.normais[f] @ v < -1e-9 and _raio_livre(parede, f, v))
              for v in vista_do_pico.DIRECOES]
    escolhida = vista_do_pico.direcao(parede, perda)
    n = int(np.argmin(np.linalg.norm(vista_do_pico.DIRECOES - escolhida, axis=1)))
    assert vistas[n] == pytest.approx(max(vistas), rel=1e-9) and max(vistas) > 0.0


def test_o_mapa_de_um_choke_abre_de_onde_se_ve_a_mancha():
    """Com a mancha na borda da face do obturador; e as marcas pequenas, que a deixam ver em volta."""
    res, parede = _choke()
    de_baixo = parede.normais @ np.array(res.malha.eixos[2])                     # a face do obturador olha para o furo
    raio = np.linalg.norm(np.cross(parede.centros - np.array(res.malha.tubos[1].varredura.linha.ponto(0.0)), res.malha.eixos[2]), axis=1)
    face = int(np.argmax(np.where((de_baixo > 0.999) & (raio < res.malha.medidas.raio_furo), raio, -np.inf)))
    perda = 1.0e-7 * np.exp(-(((parede.centros - parede.centros[face]) / 0.01) ** 2).sum(axis=1))
    ponto = SimpleNamespace(lugar=tuple(parede.centros[face].tolist()))
    cena = cena_erosao.cena_mapa(res, parede, SimpleNamespace(no_disco=perda), (ponto,))
    assert cena.por_dentro and cena.marcas_pequenas and cena.olhar == vista_do_pico.direcao(parede, perda)
    assert any(_raio_livre(parede, f, np.array(cena.olhar)) for f in np.flatnonzero(perda >= 0.5 * perda.max()) if parede.normais[f] @ cena.olhar < 0.0)
