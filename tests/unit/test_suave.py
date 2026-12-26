"""OS VALORES SUAVES (core/geometria/suave.py), a FAIXA de cores (faixa.py) e o que se diz delas (exibicao.py), contra contas feitas à mão."""
from __future__ import annotations

import math

import numpy as np

from core.geometria import suave
from core.geometria.exibicao import Exibicao
from core.geometria.faixa import Faixa, FaixaPedida


def _malha(xs, ys, z=None) -> np.ndarray:
    """(Q, 4, 2 ou 3): os retângulos entre as linhas, no sentido anti-horário."""
    q = []
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            q.append([(xs[i], ys[j]), (xs[i + 1], ys[j]), (xs[i + 1], ys[j + 1]), (xs[i], ys[j + 1])])
    q = np.array(q, dtype=float)
    return q if z is None else np.concatenate([q, z(q[..., 0], q[..., 1])[..., None]], axis=2)


XS, YS = np.array([0.0, 0.1, 0.4, 0.5, 1.3]), np.array([0.0, 0.02, 0.05, 0.3])


# ---- os nós -------------------------------------------------------------------------------------------------------------------------------------------
def test_um_canto_conta_uma_vez():
    """Também quando o arredondamento separa os pontos, em qualquer lugar dos algarismos."""
    q = _malha(XS, YS)
    n = suave.nos(q)
    assert len(n.pontos) == len(XS) * len(YS) and np.array_equal(n.pontos[n.numeros], q)
    ruido = np.random.default_rng(3).uniform(-1.0, 1.0, q.shape) * 1.0e-15
    outra = suave.nos(q + ruido)
    assert np.array_equal(outra.numeros, n.numeros)
    # dois lugares de verdade, por perto que fiquem, não se juntam
    perto = suave.nos(_malha([0.0, 1.0e-6, 1.0], [0.0, 1.0]))
    assert len(perto.pontos) == 6


def test_um_campo_que_varia_a_direito_sai_exato():
    """v = 3 + 2x − 5y, com as células de tamanhos muito diferentes: o valor de cada nó de dentro é o do lugar dele. A média simples errava."""
    q = _malha(XS, YS)
    meios = q.mean(axis=1)
    v = 3.0 + 2.0 * meios[:, 0] - 5.0 * meios[:, 1]
    n, area = suave.nos(q), suave.areas(q)
    assert np.allclose(area, [(x1 - x0) * (y1 - y0) for y0, y1 in zip(YS, YS[1:]) for x0, x1 in zip(XS, XS[1:])], rtol=1e-14)
    nos = suave.nos_valores(n, v, area)
    dentro = (n.pontos[:, 0] > 0.0) & (n.pontos[:, 0] < XS[-1]) & (n.pontos[:, 1] > 0.0) & (n.pontos[:, 1] < YS[-1])
    certo = 3.0 + 2.0 * n.pontos[:, 0] - 5.0 * n.pontos[:, 1]
    assert dentro.sum() == 6 and np.allclose(nos[dentro], certo[dentro], rtol=1e-13)
    simples = suave.nos_valores(n, v, np.ones(len(v)))
    assert np.abs(simples[dentro] - certo[dentro]).max() > 0.05


def test_a_media_a_mao():
    """Duas células de áreas 1 e 3: o nó entre elas fica com (10/1 + 30/3)/(1/1 + 1/3) = 15, e os de fora com o da célula deles."""
    q = _malha([0.0, 1.0, 4.0], [0.0, 1.0])
    n = suave.nos(q)
    nos = suave.nos_valores(n, np.array([10.0, 30.0]), suave.areas(q))
    por_x = {round(p[0], 6): v for p, v in zip(n.pontos, nos)}
    assert por_x == {0.0: 10.0, 1.0: 15.0, 4.0: 30.0}


def test_uma_celula_em_pedacos_conta_uma_vez():
    """A cortada em duas pelo plano pesa pela área inteira: o nó comum às três fica com o mesmo valor que com ela inteira."""
    inteira = _malha([0.0, 1.0, 4.0], [0.0, 1.0])
    meio = np.array([[(1.0, 0.0), (4.0, 0.0), (4.0, 0.5), (1.0, 0.5)], [(1.0, 0.5), (4.0, 0.5), (4.0, 1.0), (1.0, 1.0)]])
    pedacos = np.concatenate([inteira[:1], meio])
    n = suave.nos(pedacos)
    nos = suave.nos_valores(n, np.array([10.0, 30.0, 30.0]), suave.areas(pedacos), np.array([7, 9, 9]))
    por_lugar = {tuple(p): v for p, v in zip(n.pontos.tolist(), nos)}
    assert por_lugar[(1.0, 0.0)] == por_lugar[(1.0, 1.0)] == 15.0 and por_lugar[(1.0, 0.5)] == 30.0


def test_uma_celula_conta_uma_vez_em_cada_no():
    """No meio do lado há duas células de área 0.5, com 10 e 20, e uma de área 3 em dois pedaços, com 30: (10/0.5 + 20/0.5 + 30/3)/(1/0.5 + 1/0.5 + 1/3).
    Um triângulo, que repete um canto, conta também uma vez ao lado de um quadrado."""
    esquerda = _malha([0.0, 1.0], [0.0, 0.5, 1.0])
    direita = _malha([1.0, 4.0], [0.0, 0.5, 1.0])
    todos = np.concatenate([esquerda, direita])
    n = suave.nos(todos)
    nos = suave.nos_valores(n, np.array([10.0, 20.0, 30.0, 30.0]), suave.areas(todos), np.array([0, 1, 2, 2]))
    por_lugar = {tuple(p): v for p, v in zip(n.pontos.tolist(), nos)}
    assert math.isclose(por_lugar[(1.0, 0.5)], 70.0 / (4.0 + 1.0 / 3.0), rel_tol=1e-15)
    juntos = np.array([[(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)], [(1.0, 0.0), (3.0, 0.0), (1.0, 1.0), (1.0, 1.0)]])
    n = suave.nos(juntos)
    por_lugar = {tuple(p): v for p, v in zip(n.pontos.tolist(), suave.nos_valores(n, np.array([2.0, 4.0]), suave.areas(juntos)))}
    assert por_lugar[(1.0, 1.0)] == por_lugar[(1.0, 0.0)] == 3.0


def test_um_triangulo_e_uma_face_sem_area():
    """Um quadrilátero com um canto repetido é um triângulo: a área e o peso são os dele, e o lado sem comprimento não tem triângulo. Uma face sem área
    não pesa, e um nó só dela fica com o valor dela."""
    tri = np.array([[(0.0, 0.0), (2.0, 0.0), (0.0, 1.0), (0.0, 1.0)], [(2.0, 0.0), (2.0, 1.0), (0.0, 1.0), (0.0, 1.0)]])
    n = suave.nos(tri)
    assert np.allclose(suave.areas(tri), [1.0, 1.0])
    por_lugar = {tuple(p): v for p, v in zip(n.pontos.tolist(), suave.nos_valores(n, np.array([2.0, 4.0]), suave.areas(tri)))}
    assert por_lugar == {(0.0, 0.0): 2.0, (2.0, 0.0): 3.0, (0.0, 1.0): 3.0, (2.0, 1.0): 4.0}
    t = suave.triangulos(n, np.zeros(len(n.pontos)), np.array([2.0, 4.0]))
    assert len(t.lados) == 6 and t.pontos.shape == (6, 2)
    nula = np.array([[(0.0, 0.0), (1.0, 0.0), (1.0, 0.0), (0.0, 0.0)], [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)], [(5.0, 0.0)] * 4])
    n = suave.nos(nula)
    nos = suave.nos_valores(n, np.array([100.0, 1.0, 8.0]), suave.areas(nula))
    assert {tuple(p): v for p, v in zip(n.pontos.tolist(), nos)} == {(0.0, 0.0): 1.0, (1.0, 0.0): 1.0, (1.0, 1.0): 1.0, (0.0, 1.0): 1.0, (5.0, 0.0): 8.0}


def test_o_pico_nao_baixa():
    """O valor de cada célula fica no meio dela: o maior e o menor do campo suave são os do solver."""
    q = _malha(XS, YS)
    v = np.zeros(len(q))
    v[5] = 7.0
    n = suave.nos(q)
    t = suave.triangulos(n, suave.nos_valores(n, v, suave.areas(q)), v)
    assert (t.valores.min(), t.valores.max()) == (0.0, 7.0) and np.array_equal(t.valores[len(n.pontos):], v)
    assert np.array_equal(t.pontos[len(n.pontos):], q.mean(axis=1)) and len(t.lados) == 4 * len(q)
    # os triângulos cobrem os quadriláteros todos, sem se sobrepor: juntos têm a área deles, e um ponto qualquer está num só
    a, b, c = (t.pontos[t.lados[:, i]] for i in range(3))
    por_triangulo = ((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0]) / 2.0
    assert (por_triangulo > 0.0).all() and math.isclose(por_triangulo.sum(), suave.areas(q).sum(), rel_tol=1e-14)
    for x, y in np.random.default_rng(7).uniform((0.0, 0.0), (XS[-1], YS[-1]), (200, 2)):
        assert len(_em_que_triangulos(t, (x, y))[0]) == 1


def _em_que_triangulos(t: suave.Triangulos, onde: tuple[float, float]) -> tuple[np.ndarray, np.ndarray]:
    """(os números deles, o valor do campo ali por cada um)."""
    a, b, c = (t.pontos[t.lados[:, i]] for i in range(3))
    u, w = np.linalg.solve(np.stack([b - a, c - a], axis=2), (np.array(onde) - a)[..., None])[..., 0].T
    quais = np.flatnonzero((u >= -1.0e-9) & (w >= -1.0e-9) & (u + w <= 1.0 + 1.0e-9))
    va, vb, vc = t.valores[t.lados[quais]].T
    return quais, va + u[quais] * (vb - va) + w[quais] * (vc - va)


def test_as_cores_nao_saem_em_dentes():
    """Células de 1 por 0.05 e um campo que muda nas duas direções. No meio de um lado comprido o desenho tem a média das duas células que ele separa, e não a
    das pontas dele, que ficam dez vezes mais longe; nas pontas continua o valor dos nós. Com células quadradas nada muda."""
    xs, ys = np.arange(6.0), 0.05 * np.arange(7)
    q = _malha(xs, ys)
    v = np.array([math.sin(1.3 * x) * math.exp(8.0 * y) for x, y in q.mean(axis=1)])
    n = suave.nos(q)
    dos_nos = suave.nos_valores(n, v, suave.areas(q))
    t, celulas = suave.triangulos(n, dos_nos, v), v.reshape(len(ys) - 1, len(xs) - 1)
    por_lugar = {tuple(np.round(p, 9)): k for k, p in enumerate(n.pontos.tolist())}
    diferem = 0
    for j in range(1, len(ys) - 1):
        for i in range(len(xs) - 1):
            certo = (celulas[j - 1, i] + celulas[j, i]) / 2.0
            _quais, no_meio = _em_que_triangulos(t, (xs[i] + 0.5, ys[j]))
            assert np.allclose(no_meio, certo, rtol=1e-12)
            pontas = [dos_nos[por_lugar[(float(x), round(float(ys[j]), 9))]] for x in (xs[i], xs[i + 1])]
            assert np.allclose(_em_que_triangulos(t, (xs[i], ys[j]))[1], pontas[0], rtol=1e-9)
            diferem += abs(sum(pontas) / 2.0 - certo) > 0.1 * abs(certo)
    assert diferem > 10                                        # com as pontas o desenho passava por outro valor
    quadradas = _malha(np.arange(4.0), np.arange(4.0))
    n = suave.nos(quadradas)
    lados = suave.triangulos(n, np.zeros(len(n.pontos)), np.arange(9.0)).lados
    assert ((lados >= len(n.pontos)).sum(axis=1) == 1).all()              # cada triângulo com o meio de uma célula só


def test_so_se_cruza_um_lado_que_a_linha_dos_meios_atravessa():
    """Uma célula muito deitada em cima de outra: a linha entre os meios, mais curta que o lado comum, passa por fora dele, por uma ponta ou pela outra, e ele
    fica como estava. E um lado de três células (uma aba) também: não se sabe com qual."""
    deitada = np.array([[(0.0, -0.6), (5.0, -0.6), (5.0, 0.0), (0.0, 0.0)], [(0.0, 0.0), (5.0, 0.0), (14.0, 0.04), (9.0, 0.04)]])
    assert math.dist(*deitada.mean(axis=1)) < 5.0
    for q in (deitada, (deitada * (-1.0, 1.0))[:, ::-1]):
        n = suave.nos(q)
        t = suave.triangulos(n, np.zeros(len(n.pontos)), np.array([1.0, 2.0]))
        assert ((t.lados >= len(n.pontos)).sum(axis=1) == 1).all()
    aba = np.array([[(0.0, 0.0), (1.0, 0.0), (1.0, y), (0.0, y)] for y in (0.1, -0.1, -0.2)])
    for quantas, cruzados in ((2, 2), (3, 0)):
        n = suave.nos(aba[:quantas])
        lados = suave.triangulos(n, np.zeros(len(n.pontos)), np.arange(float(quantas))).lados
        assert ((lados >= len(n.pontos)).sum(axis=1) == 2).sum() == cruzados


def test_um_campo_a_direito_sai_exato_nos_pontos_novos():
    """v = 3 + 2x − 5y + z numa parede plana de células tortas: em cada lado partido, o valor é o do lugar dele."""
    q = _malha(np.arange(5.0), np.array([0.0, 0.1, 0.13, 0.3, 0.36, 0.5])) @ np.array([[1.0, 0.35, 0.2], [-0.1, 1.0, 0.4]])

    def campo(p: np.ndarray) -> np.ndarray:
        return 3.0 + 2.0 * p[:, 0] - 5.0 * p[:, 1] + p[:, 2]

    s = _de_quadrilateros(q, campo(q.mean(axis=1)))
    novos = slice(5 * 6 + len(q), None)
    assert len(s.vertices[novos]) == 4 * 4 and np.allclose(s.valores[novos], campo(s.vertices[novos]), rtol=1e-12)


# ---- no espaço --------------------------------------------------------------------------------------------------------------------------------------------
def _de_quadrilateros(q: np.ndarray, v: np.ndarray) -> suave.Superficie:
    return suave.superficie(q.reshape(-1, 3), np.arange(4 * len(q)).reshape(-1, 4), v)


def test_a_normal_de_um_cilindro_e_a_da_quina():
    """Numa superfície curva a normal de cada nó é a radial, e as faces não se veem; numa quina de 90° cada lado tem a dele."""
    volta, r = 24, 0.3
    w = 2.0 * math.pi * np.arange(volta + 1) / volta
    q = np.array([[(r * math.cos(a), r * math.sin(a), z0), (r * math.cos(b), r * math.sin(b), z0), (r * math.cos(b), r * math.sin(b), z1),
                   (r * math.cos(a), r * math.sin(a), z1)] for z0, z1 in ((0.0, 0.1), (0.1, 0.4)) for a, b in zip(w, w[1:])])
    s = _de_quadrilateros(q, np.arange(len(q), dtype=float))
    # nenhum canto numa quina; os lados em pé, de 0.1 e de 0.3, são maiores que a distância entre os meios, 0.078, e ganham um ponto cada um
    assert len(s.vertices) == 3 * volta + len(q) + 2 * volta and len(s.faces) == 4 * len(q) + 2 * 2 * volta
    radial = np.column_stack([s.vertices[:, :2] / np.linalg.norm(s.vertices[:, :2], axis=1)[:, None], np.zeros(len(s.vertices))])
    assert np.allclose(s.normais, radial, atol=1e-12)
    # ele está no lado, sem a superfície sair do lugar, com a média das duas faces
    nos_lados = s.vertices[-2 * volta:]
    assert np.allclose(np.linalg.norm(nos_lados[:, :2], axis=1), r, rtol=1e-12) and set(np.round(nos_lados[:, 2], 12)) == {0.05, 0.25}
    assert sorted(np.round(s.valores[-2 * volta:], 12)) == sorted((volta * j + i + volta * j + (i + 1) % volta) / 2.0 for j in (0, 1) for i in range(volta))
    area = np.linalg.norm(np.cross(s.vertices[s.faces[:, 1]] - s.vertices[s.faces[:, 0]], s.vertices[s.faces[:, 2]] - s.vertices[s.faces[:, 0]]), axis=1) / 2.0
    assert math.isclose(area.sum(), suave.areas(q).sum(), rel_tol=1e-12)
    # em faces baixas partem-se os lados deitados: a normal no meio da corda continua a radial, e com módulo 1
    baixas = q[:volta] * (1.0, 1.0, 0.2)
    s = _de_quadrilateros(np.concatenate([baixas, baixas + (0.0, 0.0, 0.02)]), np.zeros(2 * volta))
    nas_cordas = s.vertices[-volta:]
    assert np.allclose(np.linalg.norm(nas_cordas[:, :2], axis=1), r * math.cos(math.pi / volta)) and np.allclose(nas_cordas[:, 2], 0.02)
    assert np.allclose(s.normais[-volta:, :2], nas_cordas[:, :2] / (r * math.cos(math.pi / volta)), atol=1e-12)
    # um degrau: um plano deitado e um em pé
    canto = np.array([[(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 1.0, 0.0), (0.0, 1.0, 0.0)],
                      [(1.0, 0.0, 0.0), (1.0, 0.0, 1.0), (1.0, 1.0, 1.0), (1.0, 1.0, 0.0)]])
    s = _de_quadrilateros(canto, np.array([1.0, 3.0]))
    na_aresta = np.isclose(s.vertices[:, 0], 1.0) & np.isclose(s.vertices[:, 2], 0.0)
    usados = np.unique(s.faces)
    normais = {tuple(np.round(m, 12) + 0.0) for m in s.normais[np.intersect1d(np.flatnonzero(na_aresta), usados)]}
    assert normais == {(0.0, 0.0, 1.0), (-1.0, 0.0, 0.0)}
    assert set(s.valores[np.intersect1d(np.flatnonzero(na_aresta), usados)]) == {2.0}         # o valor é um só, dos dois lados


def test_os_triangulos_seguem_o_lado_das_faces():
    q = _malha(XS, YS, lambda x, y: 0.2 * x + 0.1 * y)
    s = _de_quadrilateros(q, np.ones(len(q)))
    a, b, c = (s.vertices[s.faces[:, i]] for i in range(3))
    assert (np.einsum("ij,ij->i", np.cross(b - a, c - a), s.normais[s.faces[:, 0]]) > 0.0).all()


# ---- a faixa ----------------------------------------------------------------------------------------------------------------------------------------------
def test_a_faixa_linear_e_a_logaritmica():
    linear, log = Faixa(-2.0, 6.0), Faixa(0.01, 100.0, logaritmica=True)
    assert np.allclose(linear.fracoes(np.array([-9.0, -2.0, 0.0, 6.0, 9.0])), [0.0, 0.0, 0.25, 1.0, 1.0])
    assert np.allclose(log.fracoes(np.array([-1.0, 0.0, 0.01, 0.1, 1.0, 100.0, 1.0e9])), [0.0, 0.0, 0.0, 0.25, 0.5, 1.0, 1.0])
    for faixa in (linear, log):
        assert all(math.isclose(float(faixa.fracoes(np.array([faixa.valor(f)]))[0]), f, abs_tol=1e-12) for f in (0.0, 0.2, 0.5, 0.9, 1.0))
        assert (faixa.valor(0.0), faixa.valor(1.0)) == (faixa.minimo, faixa.maximo)           # as pontas, ao bit
    assert linear.marcas() == [(0.0, -2.0), (0.25, 0.0), (0.5, 2.0), (0.75, 4.0), (1.0, 6.0)]
    assert [v for _f, v in log.marcas()] == [0.01, 0.1, 1.0, 10.0, 100.0]
    vazia = Faixa(3.0, 3.0)
    assert vazia.vazia and vazia.marcas() == [(0.5, 3.0)] and np.array_equal(vazia.fracoes(np.array([1.0, 3.0, 5.0])), np.zeros(3))
    # menos de duas potências de dez dentro dela: os espaços iguais; muitas: umas sim e outras não, e as perto das pontas saem
    assert len(Faixa(2.0, 30.0, logaritmica=True).marcas()) == 5
    muitas = Faixa(1.1e-12, 9.0, logaritmica=True).marcas()
    assert len(muitas) <= 7 and all(0.06 <= f <= 0.94 for f, _v in muitas[1:-1])


def test_a_faixa_pedida():
    v = np.array([-3.0, 0.0, 0.5, 8.0])
    assert FaixaPedida().em(v) == Faixa(-3.0, 8.0) and FaixaPedida().em(v, np.array([9.0])) == Faixa(-3.0, 9.0)
    assert FaixaPedida(minimo=1.0).em(v) == Faixa(1.0, 8.0) and FaixaPedida(maximo=2.0).em(v) == Faixa(-3.0, 2.0)
    assert FaixaPedida(logaritmica=True).em(v) == Faixa(0.5, 8.0, logaritmica=True)          # o menor acima de zero
    assert FaixaPedida(logaritmica=True).em(np.array([-3.0, 0.0])) == Faixa(-3.0, 0.0)          # não há nenhum: fica a linear
    # o campo todo do outro lado do extremo pedido: uma faixa de um valor só, e não uma ao contrário
    assert FaixaPedida(minimo=10.0).em(v) == Faixa(10.0, 10.0) and FaixaPedida(maximo=-5.0).em(v) == Faixa(-5.0, -5.0)
    assert FaixaPedida().do_comeco and not FaixaPedida(logaritmica=True).do_comeco


def test_o_que_o_desenho_diz_das_cores():
    f, log = Faixa(0.0, 1.0), Faixa(0.1, 1.0, logaritmica=True)
    assert Exibicao().notas(f) == ["des.nota.cfd_suave"] and Exibicao().notas(f, True) == ["des.nota.cfd_suave_parede"]
    assert Exibicao(suave=False).notas(f, True) == Exibicao(suave=False).notas(f, True, cortadas=True) == ["des.nota.cfd_por_celula"]
    assert Exibicao(faixa=FaixaPedida(maximo=1.0)).notas(f, True, cortadas=True) == [
        "des.nota.cfd_suave_parede", "des.nota.cfd_suave_cortadas", "des.nota.cfd_faixa_pedida"]
    assert Exibicao(faixa=FaixaPedida(maximo=1.0)).notas(f) == ["des.nota.cfd_suave", "des.nota.cfd_faixa_pedida"]
    assert Exibicao(faixa=FaixaPedida(logaritmica=True)).notas(log)[1:] == ["des.nota.cfd_log"]
    assert Exibicao(faixa=FaixaPedida(logaritmica=True)).notas(f)[1:] == ["des.nota.cfd_sem_log"]
