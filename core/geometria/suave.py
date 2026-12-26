"""OS VALORES SUAVES de um campo que o solver dá por célula: a cor passa de uma à outra sem degrau.

O VALOR DE UM NÓ, um canto que várias faces desenhadas têm em comum, é a média das células delas com o peso do inverso da área A de cada uma:

    v_nó = Σ (v_i/A_i)/Σ (1/A_i)

Com o valor de cada célula no meio dela, numa malha de linhas perpendiculares esta é a interpolação linear nas duas direções: um campo que varia a direito
sai exato, com as células de qualquer tamanho. Com a média simples o nó entre uma célula fina e uma larga ficava deslocado para a larga. Um nó em que o
valor se sabe, como a velocidade na parede, fica com ele.

ENTRE OS NÓS cada quadrilátero sai em quatro triângulos, dos lados dele ao meio, e o meio leva o valor da célula. O campo desenhado passa então pelo valor que
o solver calculou em cada uma: o maior e o menor continuam no desenho, e alisar não baixa o pico. Em cada triângulo o valor é linear.

DE UM MEIO AO OUTRO. O lado que duas células finas e compridas têm em comum é muito maior que a distância entre os meios delas, e as cores, que passavam de um
ao outro pelas pontas dele, saíam em dentes. Onde os meios estão mais perto um do outro que essas pontas, o campo vai direito entre eles: os dois triângulos do
lado passam a encostar-se pela linha dos meios. No espaço essa linha não está na superfície, que não pode sair do lugar: o lado ganha então um ponto, onde a
linha lhe passa mais perto, com o valor que ela tem ali.

UMA SUPERFÍCIE no espaço leva também a normal de cada nó, a média das faces em volta com o peso da área de cada uma, para a luz não marcar as faces. Onde
duas delas fazem mais que QUINA (o pé de um cordão de solda, o fundo de uma perna cega), a quina existe: cada face usa a média só das do lado dela.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

JUNTOS = 1.0e-9              # dois cantos mais perto do que isto, em partes da extensão de tudo, são o mesmo nó: só o arredondamento os separa
QUINA = math.radians(30.0)
RENTE = 1.0e-6               # um cruzamento mais perto da ponta do que isto, em partes do lado, é a ponta


@dataclass(frozen=True)
class Nos:
    """Os cantos de muitos quadriláteros, cada lugar contado uma vez."""

    numeros: np.ndarray          # (Q, 4): o nó de cada canto
    pontos: np.ndarray           # (N, 2 ou 3) [m]


@dataclass(frozen=True)
class Triangulos:
    """Um campo linear em cada triângulo: os N nós e depois o meio de cada quadrilátero."""

    pontos: np.ndarray           # (N + Q, 2 ou 3) [m]
    valores: np.ndarray          # (N + Q,)
    lados: np.ndarray            # (T, 3): os números dos pontos de cada um


@dataclass(frozen=True)
class Superficie:
    """Uma superfície no espaço com um valor e uma normal em cada vértice."""

    vertices: np.ndarray         # (V, 3) [m]
    normais: np.ndarray          # (V, 3), para fora
    valores: np.ndarray          # (V,)
    faces: np.ndarray            # (T, 3)


def lugares(pontos: np.ndarray) -> np.ndarray:
    """(P,): um número por ponto, o mesmo nos que estão no mesmo lugar. Em cada eixo as coordenadas em ordem separam-se onde há um vão maior que JUNTOS:
    nenhum par que só o arredondamento separa fica em números diferentes, como ficava com um arredondamento a casas fixas."""
    folga = JUNTOS * float(np.ptp(pontos, axis=0).max())
    por_eixo = []
    for coordenada in pontos.T:
        ordem = np.argsort(coordenada, kind="stable")
        grupo = np.empty(len(coordenada), dtype=np.int64)
        grupo[ordem] = np.concatenate([[0], np.cumsum(np.diff(coordenada[ordem]) > folga)])
        por_eixo.append(grupo)
    junto = por_eixo[0]
    for grupo in por_eixo[1:]:
        junto = np.unique(junto * (int(grupo.max()) + 1) + grupo, return_inverse=True)[1].reshape(-1)
    return np.unique(junto, return_inverse=True)[1].reshape(-1)


def nos(quadrilateros: np.ndarray) -> Nos:
    """`quadrilateros`: (Q, 4, 2 ou 3) [m], os cantos em volta de cada um."""
    return juntar(quadrilateros.reshape(-1, quadrilateros.shape[2]), np.arange(4 * len(quadrilateros)).reshape(-1, 4))


def juntar(vertices: np.ndarray, quadrilateros: np.ndarray) -> Nos:
    """Os de vértices que já têm número, `quadrilateros` (Q, 4): os que estão no mesmo lugar, de peças que se encostam, passam a um só."""
    numeros = lugares(vertices)
    primeiros = np.empty(int(numeros.max()) + 1, dtype=np.int64)
    primeiros[numeros[::-1]] = np.arange(len(numeros))[::-1]
    return Nos(numeros[quadrilateros], vertices[primeiros])


def areas(quadrilateros: np.ndarray) -> np.ndarray:
    """(Q,) [m²]: metade do produto das diagonais, exata num quadrilátero plano sem lados que se cruzam, e num triângulo com um canto repetido."""
    a, b = quadrilateros[:, 2] - quadrilateros[:, 0], quadrilateros[:, 3] - quadrilateros[:, 1]
    if quadrilateros.shape[2] == 2:
        return np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) / 2.0
    return np.linalg.norm(np.cross(a, b), axis=1) / 2.0


def nos_valores(n: Nos, valores: np.ndarray, area: np.ndarray, celulas: np.ndarray | None = None) -> np.ndarray:
    """(N,): o valor de cada nó. `celulas`: o número da célula de cada quadrilátero, quando uma sai em vários (os valores deles são o dela, e a área é a da
    célula inteira); sem ele, cada um é uma."""
    donas = np.arange(len(valores)) if celulas is None else np.unique(celulas, return_inverse=True)[1].reshape(-1)
    da_celula = np.bincount(donas, weights=area)
    # cada célula conta uma vez em cada nó, também quando dois quadriláteros dela o têm, ou um triângulo o repete
    pares = np.sort(n.numeros.reshape(-1) * len(da_celula) + np.repeat(donas, 4))
    no, dona = np.divmod(pares[np.diff(pares, prepend=-1) > 0], len(da_celula))
    o_valor = np.empty(len(da_celula))
    o_valor[donas] = valores
    com_area = da_celula[dona] > 0.0
    peso = np.where(com_area, 1.0 / np.where(com_area, da_celula[dona], 1.0), 0.0)
    total = np.bincount(no, weights=peso, minlength=len(n.pontos))
    soma = np.bincount(no, weights=peso * o_valor[dona], minlength=len(n.pontos))
    so_sem_area = total <= 0.0
    if so_sem_area.any():
        quantos = np.bincount(no, minlength=len(n.pontos))
        soma = np.where(so_sem_area, np.bincount(no, weights=o_valor[dona], minlength=len(n.pontos)), soma)
        total = np.where(so_sem_area, quantos, total)
    return np.divide(soma, total, out=np.zeros_like(soma), where=total > 0.0)       # 0 num ponto que nenhuma face usa


def nos_em(n: Nos, pontos: np.ndarray) -> np.ndarray:
    """(N,): se cada nó está num dos `pontos`, os da parede de um corte."""
    numeros = lugares(np.concatenate([n.pontos, pontos]))
    return np.isin(numeros[:len(n.pontos)], numeros[len(n.pontos):])


def triangulos(n: Nos, no_canto: np.ndarray, valores: np.ndarray) -> Triangulos:
    """Quatro por quadrilátero; os de área nula, de um canto repetido, não saem. `no_canto`: (N,) o valor de cada nó."""
    pontos, lados = np.concatenate([n.pontos, n.pontos[n.numeros].mean(axis=1)]), _em_leque(n.numeros, len(n.pontos))
    c = _cruzar(pontos, lados)
    (a, b), (meio, outro) = c.pontas.T, c.meios.T
    lados[c.um], lados[c.dois] = np.stack([a, outro, meio], axis=1), np.stack([b, meio, outro], axis=1)
    return Triangulos(pontos, np.concatenate([no_canto, valores]), lados)


def _em_leque(numeros: np.ndarray, primeiro_meio: int) -> np.ndarray:
    """O lado de um canto repetido não tem triângulo; numa quina os dois cantos repetidos têm números diferentes, e ele sai com área nula: não se vê."""
    seguinte = np.roll(numeros, -1, axis=1)
    meio = np.broadcast_to(primeiro_meio + np.arange(len(numeros))[:, None], numeros.shape)
    todos = np.stack([numeros, seguinte, meio], axis=2).reshape(-1, 3)
    return todos[todos[:, 0] != todos[:, 1]]


@dataclass(frozen=True)
class _Cruzamentos:
    """Os dos lados comuns a duas células com a linha entre os meios delas, onde ela é mais curta."""

    um: np.ndarray               # (C,): o triângulo do lado numa das células, em `lados`
    dois: np.ndarray             # (C,): o na outra
    pontas: np.ndarray           # (C, 2): os vértices do lado
    meios: np.ndarray            # (C, 2): os da linha
    no_lado: np.ndarray          # (C,): em que parte do lado
    na_linha: np.ndarray         # (C,): em que parte da linha


def _cruzar(pontos: np.ndarray, lados: np.ndarray) -> _Cruzamentos:
    """`lados`: os triângulos (a, b, meio) de `_em_leque`. Cada um tem um lado só de duas células, a → b: nenhum entra em dois cruzamentos."""
    chave = lados[:, :2].min(axis=1) * len(pontos) + lados[:, :2].max(axis=1)
    ordem = np.argsort(chave, kind="stable")
    outro = np.concatenate([[True], np.diff(chave[ordem]) > 0, [True]])
    primeiro = np.flatnonzero(outro[:-2] & ~outro[1:-1] & outro[2:])                 # um lado de duas células, nem mais nem menos
    i, j = ordem[primeiro], ordem[primeiro + 1]
    a, c = pontos[lados[i, 0]], pontos[lados[i, 2]]
    lado, linha, r = pontos[lados[i, 1]] - a, pontos[lados[j, 2]] - c, c - a
    aa, ab, bb, ar, br = (np.einsum("ij,ij->i", x, y) for x, y in ((lado, lado), (lado, linha), (linha, linha), (lado, r), (linha, r)))
    # onde as duas retas se cruzam ou, no espaço, onde ficam mais perto
    det = aa * bb - ab * ab
    serve = (det > RENTE * RENTE * aa * bb) & (bb < (1.0 - RENTE) * aa)
    no_lado, na_linha = (np.divide(x, det, out=np.zeros_like(det), where=serve) for x in (ar * bb - ab * br, ar * ab - aa * br))
    quais = np.flatnonzero((np.minimum(no_lado, na_linha) > RENTE) & (np.maximum(no_lado, na_linha) < 1.0 - RENTE))
    i, j = i[quais], j[quais]
    return _Cruzamentos(i, j, lados[i, :2], np.stack([lados[i, 2], lados[j, 2]], axis=1), no_lado[quais], na_linha[quais])


def _entre(v: np.ndarray, dois: np.ndarray, parte: np.ndarray) -> np.ndarray:
    p = parte.reshape(-1, *[1] * (v.ndim - 1))
    return (1.0 - p) * v[dois[:, 0]] + p * v[dois[:, 1]]


def superficie(vertices: np.ndarray, quadrilateros: np.ndarray, valores: np.ndarray) -> Superficie:
    """`quadrilateros`: (Q, 4) números dos `vertices` (P, 3) [m], com a normal para fora. Numa quina o nó sai uma vez por face, com o mesmo valor e a
    normal do lado dela."""
    n = juntar(vertices, quadrilateros)
    cantos = n.pontos[n.numeros]
    no_canto = nos_valores(n, valores, areas(cantos))
    do_no, quais, das_quinas = _normais(n, cantos)
    numeros = n.numeros.reshape(-1).copy()
    na_quina = numeros[quais]
    numeros[quais] = len(n.pontos) + np.arange(len(quais))
    normais = np.concatenate([do_no, das_quinas])
    numeros = numeros.reshape(-1, 4)
    vertices, faces = np.concatenate([n.pontos, n.pontos[na_quina], cantos.mean(axis=1)]), _em_leque(numeros, len(normais))
    normais = np.concatenate([normais, _unitarios(normais[numeros].sum(axis=1))])
    todos = np.concatenate([no_canto, no_canto[na_quina], valores])
    # um ponto em cada lado cruzado: os dois triângulos dele partem-se em quatro
    c = _cruzar(vertices, faces)
    novo, segundas = len(vertices) + np.arange(len(c.um)), []
    for t in (c.um, c.dois):
        a, b, meio = faces[t].T
        faces[t] = np.stack([a, novo, meio], axis=1)
        segundas.append(np.stack([novo, b, meio], axis=1))
    return Superficie(np.concatenate([vertices, _entre(vertices, c.pontas, c.no_lado)]),
                      np.concatenate([normais, _unitarios(_entre(normais, c.pontas, c.no_lado))]),
                      np.concatenate([todos, _entre(todos, c.meios, c.na_linha)]), np.concatenate([faces, *segundas]))


def _unitarios(v: np.ndarray) -> np.ndarray:
    modulo = np.linalg.norm(v, axis=-1, keepdims=True)
    return np.divide(v, modulo, out=np.zeros_like(v), where=modulo > 0.0)


def _normais(n: Nos, quadrilateros: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """((N, 3) a de cada nó; os cantos que estão numa quina, contados face a face; (cantos, 3) a de cada um deles)."""
    com_area = np.cross(quadrilateros[:, 2] - quadrilateros[:, 0], quadrilateros[:, 3] - quadrilateros[:, 1]) / 2.0
    das_faces, donas = _unitarios(com_area), np.repeat(np.arange(len(quadrilateros)), 4)
    no = n.numeros.reshape(-1)
    soma = np.column_stack([np.bincount(no, weights=com_area[donas, k], minlength=len(n.pontos)) for k in range(3)])
    media = _unitarios(soma)
    longe = np.einsum("ij,ij->i", media[no], das_faces[donas]) < math.cos(QUINA / 2.0)
    em_quina = np.zeros(len(n.pontos), dtype=bool)
    em_quina[no[longe]] = True                                  # nos outros, duas faces quaisquer fazem menos que QUINA
    cantos = np.flatnonzero(em_quina[no])
    return media, cantos, _nas_quinas(no[cantos], donas[cantos], com_area, das_faces) if len(cantos) else np.empty((0, 3))


def _nas_quinas(no: np.ndarray, face: np.ndarray, com_area: np.ndarray, das_faces: np.ndarray) -> np.ndarray:
    """(cantos, 3): em cada um, a média das faces do nó que fazem menos que QUINA com a dele."""
    ordem = np.argsort(no, kind="stable")
    comeco = np.flatnonzero(np.concatenate([[True], np.diff(no[ordem]) > 0]))
    quantas = np.diff(np.concatenate([comeco, [len(ordem)]]))
    grupo = np.repeat(np.arange(len(comeco)), quantas)
    lugar = np.arange(len(ordem)) - comeco[grupo]
    vizinhas = np.full((len(comeco), int(quantas.max())), -1, dtype=np.int64)
    vizinhas[grupo, lugar] = face[ordem]
    das_minhas = vizinhas[grupo]                                                    # (cantos em ordem, vizinhas)
    perto = (das_minhas >= 0) & (np.einsum("ijk,ik->ij", das_faces[das_minhas], das_faces[face[ordem]]) >= math.cos(QUINA))
    saida = np.empty((len(no), 3))
    saida[ordem] = _unitarios(np.einsum("ij,ijk->ik", perto.astype(float), com_area[das_minhas]))
    return saida
