"""O DUTO FLEXÍVEL DESCASCADO em 3D: cada camada acaba antes da que está por dentro dela, e os fios, os perfis, as fitas e a tira da carcaça aparecem
enrolados, com o ângulo, o sentido e as medidas deles. Em metros; o eixo do duto é o x, com o escoamento no sentido dele.

Cada peça é a forma do corte normal a ela (core/geometria/camadas/secoes.py) levada pela hélice, de um plano normal ao eixo a outro, a cada PASSO
graus de volta. Uma subcamada de uma capa e um ply de uma camada de fitas também acabam cada um no seu lugar. Uma camada a que faltam dados é um tubo
com a espessura dela.

O comprimento à vista de cada camada é do desenho, FRACAO do diâmetro externo; o resto é o dado. De uma camada escondida só se faz o que se pode ver:
o pedaço que aparece pelos vãos da que está por fora, a ponta de todas em x = 0 e, no furo, a face da primeira.
"""
from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from core.geometria import cena3d, grade3d
from core.geometria.camadas import conferencia, secoes
from core.geometria.camadas.dados import ESQUERDA, Extrudada, Fitas, Tira
from core.geometria.camadas.medidas import Medida
from core.geometria.camadas.secoes import Forma
from core.geometria.cena3d import Cena3D, Linha3D, Rotulo3D
from core.geometria.riser import Camada

FRACAO = 0.3                       # o pedaço à vista de cada camada, em diâmetros externos
PASSO = math.radians(7.5)
CHAMADA = 0.08                     # quanto cada linha de chamada sobe mais que a da camada seguinte, em diâmetros externos; a última sobe duas vezes isso
LADOS = 96                         # os da volta de uma camada desenhada como tubo
MM = 1.0e-3
XYZ = np.eye(3)


@dataclass(frozen=True)
class _Nivel:
    """Uma camada, ou uma subcamada ou um ply dela."""

    camada: int                    # de 0, de dentro para fora
    dentro: float                  # [mm]
    espessura: float
    forma: Forma | None            # None: um tubo
    parte: float                   # do comprimento à vista da camada


def _niveis(camada: int, m: Medida) -> list[_Nivel]:
    formas = secoes.formas(m)
    if isinstance(m.dados, Fitas) and formas:            # `Forma` conta y da face de dentro da camada, e não do ply
        return [_Nivel(camada, m.dentro, m.espessura, f, 1.0 / len(formas)) for f in formas]
    if isinstance(m.dados, Extrudada) and m.dados.subcamadas and not m.faltam:
        saida, dentro = [], m.dentro
        for sub in m.dados.subcamadas:
            saida.append(_Nivel(camada, dentro, sub.espessura, None, 1.0 / len(m.dados.subcamadas)))
            dentro += 2.0 * sub.espessura
        return saida
    return [_Nivel(camada, m.dentro, m.espessura, formas[0] if formas else None, 1.0)]


def _no_espaco(raio: np.ndarray, angulo: np.ndarray, x: np.ndarray | float) -> np.ndarray:
    """(…, 3) [m], de milímetros: o ângulo conta-se de y para z, à direita em volta de x."""
    return MM * np.stack(np.broadcast_arrays(x, raio * np.cos(angulo), raio * np.sin(angulo)), axis=-1)


def _virados(vertices: np.ndarray, faces: np.ndarray, para: np.ndarray) -> np.ndarray:
    """Os quadriláteros com a normal para o lado de `para`, uma direção só ou uma por face."""
    p = vertices[faces]
    normal = np.cross(p[:, 2] - p[:, 0], p[:, 3] - p[:, 1])
    contra = np.sum(normal * para, axis=1) < 0.0
    return np.where(contra[:, None], faces[:, ::-1], faces)


def _pela_diagonal_curta(vertices: np.ndarray, faces: np.ndarray) -> np.ndarray:
    """Os mesmos quadriláteros, a começar no canto da diagonal mais curta, que é por onde a grade os parte em dois triângulos: numa hélice deitada a
    outra passa por dentro da volta, e a peça de baixo apareceria por ela."""
    p = vertices[faces]
    uma, outra = (np.sum((p[:, i + 2] - p[:, i]) ** 2, axis=1) for i in (0, 1))
    return np.where((outra < uma)[:, None], np.roll(faces, -1, axis=1), faces)


def _por(cena: Cena3D, vertices: np.ndarray, faces: np.ndarray, item: int) -> None:
    faces = _pela_diagonal_curta(vertices, faces)
    cena.grades.append(grade3d.sem_linhas(grade3d.de_quadrilateros(vertices, faces, item)))


def _tubo(cena: Cena3D, n: _Nivel, de: float, ate: float, mais_de_dentro: bool) -> None:
    volta = 2.0 * math.pi * np.arange(LADOS) / LADOS
    raios = [n.dentro / 2.0 + n.espessura] + ([n.dentro / 2.0] if mais_de_dentro else [])
    for i, raio in enumerate(raios):
        aneis = np.stack([_no_espaco(np.full(LADOS, raio), volta if i == 0 else -volta, x) for x in (de, ate)])
        cena.grades.append(grade3d.sem_linhas(grade3d.tubo(aneis, n.camada)))


def _ponta_do_tubo(cena: Cena3D, n: _Nivel, x: float, sentido: float) -> None:
    volta = 2.0 * math.pi * np.arange(LADOS) / LADOS
    um, outro = (_no_espaco(np.full(LADOS, raio), volta, x) for raio in (n.dentro / 2.0, n.dentro / 2.0 + n.espessura))
    j = np.arange(LADOS)
    faces = np.stack([j, (j + 1) % LADOS, LADOS + (j + 1) % LADOS, LADOS + j], axis=1)
    vertices = np.concatenate([um, outro])
    _por(cena, vertices, _virados(vertices, faces, sentido * XYZ[0]), n.camada)


def _giros(f: Forma) -> np.ndarray:
    return 2.0 * math.pi * np.arange(f.helice.n) / f.helice.n


def _varrer(cena: Cena3D, n: _Nivel, linha: np.ndarray, fechada: bool, de: float, ate: float) -> None:
    """A superfície que uma linha do corte normal, (p, 2), faz pela hélice de cada peça da camada, entre dois planos normais ao eixo; a normal fica à
    direita de quem anda pela linha."""
    h, p = n.forma.helice, len(linha)
    planos = np.linspace(de, ate, max(1, math.ceil((ate - de) / h.avanco * 2.0 * math.pi / PASSO)) + 1)
    raio = np.broadcast_to(n.dentro / 2.0 + linha[:, 1], (len(planos), p))
    giro = secoes.angulos(h, linha[:, 0], planos[:, None])
    j, k = np.arange(p if fechada else p - 1), np.arange(len(planos) - 1)[:, None] * p
    seguinte = (j + 1) % p
    faces = np.stack([k + j, k + seguinte, k + p + seguinte, k + p + j], axis=-1).reshape(-1, 4)
    if h.sentido == ESQUERDA:
        faces = faces[:, ::-1]
    vertices = [_no_espaco(raio, giro + a, planos[:, None]).reshape(-1, 3) for a in _giros(n.forma).tolist()]
    _por(cena, np.concatenate(vertices), np.concatenate([faces + i * len(planos) * p for i in range(h.n)]), n.camada)


def _enroladas(cena: Cena3D, n: _Nivel, de: float, ate: float) -> None:
    """As faces de lado das peças da camada, com a normal para fora de cada uma."""
    contorno = n.forma.contorno
    x, y = contorno.T
    ao_contrario_do_relogio = float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)) > 0.0
    _varrer(cena, n, contorno if ao_contrario_do_relogio else contorno[::-1], True, de, ate)


def _pontas(cena: Cena3D, n: _Nivel, x: float, sentido: float) -> None:
    f = n.forma
    p = len(f.um)
    lados = np.concatenate([f.um, f.outro])
    raio, giro = n.dentro / 2.0 + lados[:, 1], secoes.angulos(f.helice, lados[:, 0], x)
    vertices = np.concatenate([_no_espaco(raio, giro + a, x) for a in _giros(f).tolist()])
    j = np.arange(p - 1)
    uma = np.stack([j, j + 1, p + j + 1, p + j], axis=1)
    faces = np.concatenate([uma + i * 2 * p for i in range(f.helice.n)])
    _por(cena, vertices, _virados(vertices, faces, sentido * XYZ[0]), n.camada)


def _no_furo(cena: Cena3D, n: _Nivel, primeira: Medida, ate: float) -> None:
    """A face que se vê pela ponta aberta do duto, da ponta até onde a camada começa a ter as outras faces."""
    if n.forma is None:
        _tubo(cena, n, 0.0, ate, True)
    elif isinstance(primeira.dados, Tira):
        _varrer(cena, n, *secoes.refinar(n.forma.helice, PASSO, secoes.molhada(primeira)), False, 0.0, ate)
    else:
        _enroladas(cena, n, 0.0, ate)


def cena_camadas(d: float, camadas: Sequence[Camada]) -> Cena3D:
    """`d`: o menor diâmetro interno da carcaça [m]; `camadas`: pelo menos uma. O item de cada peça é o número da camada dela, de 0."""
    medidas = conferencia.medir(d, camadas).camadas
    niveis = [n for i, m in enumerate(medidas) for n in _niveis(i, m)]
    niveis = [_Nivel(n.camada, n.dentro, n.espessura, None if n.forma is None else secoes.refinada(n.forma, PASSO), n.parte) for n in niveis]
    fora = medidas[-1].fora
    cena = Cena3D("camadas", fora * MM)
    fins = np.cumsum([FRACAO * fora * n.parte for n in reversed(niveis)])[::-1].tolist() + [0.0, 0.0]
    for i, n in enumerate(niveis):
        de, ate = fins[i + 2] if i + 2 < len(niveis) else 0.0, fins[i]
        if n.forma is None:
            _tubo(cena, n, de, ate, i == 0)
        else:
            _enroladas(cena, n, de, ate)
        if i == 0 and de > 0.0:
            _no_furo(cena, n, medidas[0], de)
        for x, sentido in ((0.0, -1.0), (ate, 1.0)):
            (_ponta_do_tubo if n.forma is None else _pontas)(cena, n, x, sentido)
    for i, camada in enumerate(camadas):
        dela = [j for j, n in enumerate(niveis) if n.camada == i]
        meio = (fins[dela[0]] + fins[dela[-1] + 1]) / 2.0
        em_cima = (medidas[i].fora / 2.0 * MM, (medidas[i].fora / 2.0 + (len(camadas) - i + 1) * CHAMADA * fora) * MM)
        cena.linhas.append(Linha3D(tuple((meio * MM, 0.0, z) for z in em_cima), None))
        # o nome corre para o lado da ponta inteira do duto: para o outro lado ele passaria por cima das camadas mais de dentro
        cena.rotulos.append(Rotulo3D((meio * MM, 0.0, em_cima[1]), "camada." + camada.tipo, para=(0.0, 0.0, em_cima[1])))
    cena.notas.append(("des3d.nota.camadas", ()))
    cena3d.por_eixos(cena, fora * MM)
    return cena
