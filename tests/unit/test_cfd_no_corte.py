"""AS CORES SUAVES DE UM PLANO QUE CORTA AS CÉLULAS (core/cfd/no_corte.py): os pesos contra uma busca feita tetraedro a tetraedro, um campo que varia a
direito numa grade, e as seções de uma carcaça e de um choke contra as médias contadas nó a nó."""
from __future__ import annotations

import itertools
import math
from types import SimpleNamespace

import numpy as np
import pytest

from core.cfd import desenho_campos, fatia, instantes_corte, no_corte, papel_campo
from core.cfd.avulsas.ordem_avulsas import lugares
from core.cfd.desenho_equacao import EquacaoNoPapel
from core.cfd.malha_bloco import FACES_DO_HEXAEDRO
from core.cfd.retalho import Retalho
from core.cfd.tetraedros import PAREDE
from core.geometria.exibicao import Exibicao
from core.geometria.faixa import FaixaPedida
from core.geometria.primitivas import Mapa
from tests.malha_casos import carcaca, choke

SUAVE, POR_CELULA = Exibicao(), Exibicao(suave=False)
SECAO, CORTE = papel_campo.da_secao, papel_campo.do_corte
PLANOS = {"secao_da_carcaca": ("carcaca", SECAO), "secao_do_choke": ("choke", SECAO), "corte_do_choke": ("choke", CORTE)}


@pytest.fixture(scope="module")
def malhas():
    return {"carcaca": carcaca(), "choke": choke()}


# ---- os pesos ---------------------------------------------------------------------------------------------------------------------------------------------
def _pelo_tetraedro(cantos: np.ndarray, centro: np.ndarray, x: np.ndarray, nos: list[float], no_centro: float) -> float:
    """O valor em `x`, procurado nos 24 tetraedros um a um, com as coordenadas de um sistema de quatro equações; no de menor saída, quando nenhum o tem."""
    melhor = None
    for face in FACES_DO_HEXAEDRO.tolist():
        meio, da_face = cantos[face].mean(axis=0), math.fsum(nos[c] for c in face) / 4.0
        for a, b in zip(face, face[1:] + face[:1]):
            vertices = np.array([centro, meio, cantos[a], cantos[b]])
            sistema = np.vstack([vertices.T, np.ones(4)])
            if abs(np.linalg.det(vertices[1:] - vertices[0])) < 1.0e-12 * float(np.ptp(cantos, axis=0).max()) ** 3:
                continue
            partes = np.linalg.solve(sistema, [*x, 1.0])
            if melhor is None or partes.min() > melhor[0]:
                melhor = partes.min(), float(partes @ [no_centro, da_face, nos[a], nos[b]])
    return melhor


def test_os_pesos_contra_cada_tetraedro():
    """Em células tortas ao acaso, em pontos de dentro: o do tetraedro que tem o ponto. No centro só conta a célula, e num nó, só ele."""
    r = np.random.default_rng(3)
    cubo = np.array([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)], dtype=float) * (3.0, 1.0, 0.2)
    cantos = cubo + r.uniform(-0.04, 0.04, (60, 8, 3))
    cantos[40:, 5:7] = cantos[40:, 1:3]                                  # prismas: uma face que se fecha numa aresta
    centro = no_corte.volume_e_centro(cantos)[1]
    mistura = r.dirichlet(np.ones(8), 60)
    onde = np.einsum("ij,ijk->ik", mistura, cantos)
    pesos, nos, no_centro = no_corte._pesos(cantos, onde), r.uniform(-5.0, 9.0, (60, 8)), r.uniform(-5.0, 9.0, 60)
    assert pesos.min() >= 0.0 and np.allclose(pesos.sum(axis=1), 1.0, atol=1e-14)
    conferidos = 0
    for k in range(60):
        dentro, certo = _pelo_tetraedro(cantos[k], centro[k], onde[k], nos[k].tolist(), float(no_centro[k]))
        if dentro > 1.0e-9:
            assert float(pesos[k] @ [*nos[k], no_centro[k]]) == pytest.approx(certo, rel=1e-9, abs=1e-11)
            conferidos += 1
    assert conferidos > 50
    assert np.allclose(no_corte._pesos(cantos, centro), np.eye(9)[8], atol=1e-12)
    for c in range(8):
        num_no = no_corte._pesos(cantos, cantos[:, c])
        num_no[40:, 1:3], num_no[40:, 5:7] = num_no[40:, 1:3] + num_no[40:, 5:7], 0.0                # os dois de cada par são o mesmo
        assert np.allclose(num_no[:40], np.eye(9)[c], atol=1e-9) and np.allclose(num_no[40:], np.eye(9)[c - 4 if c in (5, 6) else c], atol=1e-9)


@pytest.mark.parametrize("qual", ["carcaca", "choke"])
def test_o_volume_e_o_centro_de_cada_celula(malhas, qual):
    """Contra os do solver, que toma cada face torta como plana: a menos de 0.01 % no volume e de 1 % do tamanho da célula no centro, também nos prismas da
    carcaça; e, numa célula de faces planas, os exatos."""
    malha = malhas[qual].malha
    volume, centro = no_corte.volume_e_centro(malha.pontos()[malha.celulas])
    prismas = np.array([len(set(c)) < 8 for c in malha.celulas.tolist()])
    assert prismas.sum() == {"carcaca": 192, "choke": 0}[qual]
    assert np.abs(volume / malha.poliedros.volumes - 1.0).max() < 1.0e-4
    assert (np.linalg.norm(centro - malha.poliedros.centros, axis=1) / np.cbrt(volume)).max() < 0.01
    # a pirâmide truncada de base 2 e topo 1, com a altura 3: V = 7, e o centro a 11/28 da altura
    base, topo = [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(-0.5, -0.5, 3), (0.5, -0.5, 3), (0.5, 0.5, 3), (-0.5, 0.5, 3)]
    v, c = no_corte.volume_e_centro(np.array([base + topo], dtype=float) + (5.0, 0.0, 0.0))
    assert v[0] == pytest.approx(7.0, rel=1e-14) and c[0].tolist() == pytest.approx([5.0, 0.0, 3.0 * 11.0 / 28.0], abs=1e-14)


# ---- uma grade ---------------------------------------------------------------------------------------------------------------------------------------------
def _grade(xs, ys, zs) -> SimpleNamespace:
    """O que `montar` lê de uma malha, numa caixa de células retas; as faces de x = 0 são a parede."""
    n = np.arange(len(xs) * len(ys) * len(zs)).reshape(len(xs), len(ys), len(zs))
    pontos = np.array(list(itertools.product(xs, ys, zs)), dtype=float)
    c = [n[:-1, :-1, :-1], n[1:, :-1, :-1], n[1:, 1:, :-1], n[:-1, 1:, :-1], n[:-1, :-1, 1:], n[1:, :-1, 1:], n[1:, 1:, 1:], n[:-1, 1:, 1:]]
    celulas = np.stack(c, axis=-1).reshape(-1, 8)
    na_parede = np.isclose(pontos[celulas][:, FACES_DO_HEXAEDRO][..., 0], xs[0]).all(axis=2)
    return SimpleNamespace(pontos=lambda: pontos, celulas=celulas, n_pontos=len(pontos), n_dos_tubos=0, borda_das_avulsas=np.where(na_parede, PAREDE, 0))


def _cortada(malha, origem, normal) -> tuple[fatia.Fatia, no_corte.NoCorte]:
    f = fatia.cortar(malha.pontos(), malha.celulas, np.array(origem), np.array(normal) / np.linalg.norm(normal))
    q, donas = f.quadrilateros()
    return f, no_corte.montar(malha, [Retalho([], q, np.stack([donas, donas], axis=1), [], [], f.cortes())], 0)


XS, YS, ZS = np.array([0.0, 0.1, 0.15, 0.4, 0.5, 0.9]), np.array([0.0, 0.02, 0.1, 0.13, 0.3]), np.array([0.0, 0.3, 0.35, 0.7, 1.0])


def test_um_campo_que_varia_a_direito_sai_exato():
    """v = 3 + 2x − 5y + 7z num plano inclinado que corta células de tamanhos muito diferentes: o valor é o do lugar, nos cantos e nos meios. Só junto da
    borda da grade os nós não têm células de todos os lados."""
    malha = _grade(XS, YS, ZS)
    f, c = _cortada(malha, (0.42, 0.11, 0.5), (1.0, 0.7, 0.45))

    def campo(p: np.ndarray) -> np.ndarray:
        return 3.0 + 2.0 * p[..., 0] - 5.0 * p[..., 1] + 7.0 * p[..., 2]

    q, donas = f.quadrilateros()
    cantos, meios = c.valores(campo(malha.pontos()[malha.celulas[c.celulas]].mean(axis=1)), None)
    pontas = np.array([XS[[0, -1]], YS[[0, -1]], ZS[[0, -1]]])
    fora = np.isclose(malha.pontos()[:, :, None], pontas).any(axis=(1, 2))                   # os nós da borda
    inteiras = ~fora[malha.celulas[donas]].any(axis=1)
    assert inteiras.sum() >= 4 and np.allclose(cantos[inteiras], campo(q[inteiras]), rtol=1e-12)
    assert np.allclose(meios[inteiras], campo(q[inteiras].mean(axis=1)), rtol=1e-12)
    # os cantos que cortam uma aresta de dentro também saem, em qualquer célula
    de_dentro = ~fora[f.cortes().nos].any(axis=2)
    assert de_dentro.sum() > 4 * inteiras.sum() and np.allclose(cantos[de_dentro], campo(q)[de_dentro], rtol=1e-12)


def test_pelo_centro_o_valor_e_o_da_celula():
    """O plano que passa pelos centros mostra os valores calculados; o que passa quase na célula do lado, um valor entre os das duas."""
    malha = _grade(XS, YS, ZS)
    v = np.random.default_rng(5).uniform(0.0, 9.0, len(malha.celulas))
    f, c = _cortada(malha, (0.0, 0.0, (ZS[2] + ZS[3]) / 2.0), (0.0, 0.0, 1.0))
    _cantos, meios = c.valores(v[c.celulas], None)
    assert np.allclose(meios, v[f.quadrilateros()[1]], rtol=1e-12)
    f, c = _cortada(malha, (0.0, 0.0, ZS[2] + 1.0e-7), (0.0, 0.0, 1.0))
    _cantos, meios = c.valores(v[c.celulas], None)
    # a face entre as duas camadas: a média dos quatro nós dela, e não o valor da célula
    por_camada = v.reshape(len(XS) - 1, len(YS) - 1, len(ZS) - 1)
    a_1h = np.concatenate([[np.inf], 1.0 / np.diff(ZS), [np.inf]])[2:4]
    na_face = (por_camada[..., 1] * a_1h[0] + por_camada[..., 2] * a_1h[1]) / a_1h.sum()
    certo = _nos_da_grade(na_face, 1.0 / np.outer(np.diff(XS), np.diff(YS)))
    esperado = (certo[:-1, :-1] + certo[1:, :-1] + certo[1:, 1:] + certo[:-1, 1:]) / 4.0
    assert np.allclose(meios, esperado.reshape(-1), atol=1e-5) and np.abs(meios - v[f.quadrilateros()[1]]).max() > 1.0


def _nos_da_grade(v: np.ndarray, peso: np.ndarray) -> np.ndarray:
    soma, total = np.zeros((v.shape[0] + 1, v.shape[1] + 1)), np.zeros((v.shape[0] + 1, v.shape[1] + 1))
    for i, j, di, dj in itertools.product(range(v.shape[0]), range(v.shape[1]), (0, 1), (0, 1)):
        soma[i + di, j + dj] += peso[i, j] * v[i, j]
        total[i + di, j + dj] += peso[i, j]
    return soma / total


def test_um_prisma_conta_uma_vez_em_cada_no():
    """Um cubo de 1 m, um prisma encostado nele, com meio m³, e uma caixa de 2 m³ debaixo do prisma: nos nós em que se encontram, a média com 1/V. O nó da
    aresta em que a face do prisma se fecha está nele duas vezes."""
    xz = [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (1, -2), (2, -2)]
    pontos = np.array([(x, y, z) for y in (0.0, 1.0) for x, z in xz], dtype=float)
    cubo, prisma, caixa = ((a, b, b + 7, a + 7, c, d, d + 7, c + 7) for a, b, c, d in ((0, 1, 3, 4), (1, 2, 4, 2), (5, 6, 1, 2)))
    malha = SimpleNamespace(pontos=lambda: pontos, celulas=np.array([cubo, prisma, caixa]), n_pontos=14, n_dos_tubos=0,
                            borda_das_avulsas=np.zeros((3, 6), dtype=int))
    f, c = _cortada(malha, (0.0, 0.5, 0.0), (0.0, 1.0, 0.0))
    v = np.array([3.0, 10.0, -4.0])
    cantos, meios = c.valores(v, None)
    por_lugar = {tuple(p): x for p, x in zip(f.quadrilateros()[0].reshape(-1, 3).tolist(), cantos.ravel().tolist())}
    esperados = {(0, 0): 3.0, (0, 1): 3.0, (1, 0): (3.0 + 10.0 / 0.5 - 4.0 / 2.0) / 3.5, (2, 0): (10.0 / 0.5 - 4.0 / 2.0) / 2.5,
                 (1, 1): (3.0 + 10.0 / 0.5) / 3.0, (1, -2): -4.0, (2, -2): -4.0}
    assert por_lugar == pytest.approx({(x, 0.5, z): valor for (x, z), valor in esperados.items()}, rel=1e-14)
    assert meios[[0, 2]].tolist() == pytest.approx([3.0, -4.0], rel=1e-14) and len(meios) == 3


def test_na_parede_e_sem_valor():
    """Na parede, o valor que se sabe: um para todas, ou o de cada célula, com o peso dela. Uma célula em que o campo não tem valor não conta em nó nenhum."""
    malha = _grade(XS, YS, ZS)
    v = np.random.default_rng(6).uniform(1.0, 9.0, len(malha.celulas))
    f, c = _cortada(malha, (0.0, 0.0, 0.5), (0.02, 0.01, 1.0))
    q, donas = f.quadrilateros()
    na_parede = q[..., 0] == 0.0
    cantos, _meios = c.valores(v[c.celulas], 0.0)
    assert na_parede.sum() == 2 * (len(YS) - 1) and (cantos[na_parede] == 0.0).all() and (cantos[~na_parede] > 0.0).all()
    # o de cada célula: 10 em todas menos numa, que não o sabe
    encosta = np.isclose(malha.pontos()[malha.celulas][..., 0].min(axis=1), 0.0)
    dela = np.where(encosta, 10.0, np.nan)
    assert np.allclose(c.valores(v[c.celulas], dela[c.celulas])[0][na_parede], 10.0)
    sem_uma = dela.copy()
    sem_uma[donas[0]] = np.nan
    assert np.allclose(c.valores(v[c.celulas], sem_uma[c.celulas])[0][na_parede], 10.0)
    ninguem = np.full(len(c.celulas), np.nan)
    assert np.allclose(c.valores(v[c.celulas], ninguem)[0], c.valores(v[c.celulas], None)[0])
    # sem uma célula: os nós dela ficam com a média das outras, e o resto não muda
    fora = donas == donas[len(donas) // 2]
    tem = c.celulas != donas[len(donas) // 2]
    menos = c.so(~fora, tem)
    todas = np.where(np.arange(len(v)) == donas[len(donas) // 2], 1.0e6, v)
    cantos, meios = menos.valores(todas[c.celulas][tem], None)
    assert cantos.max() < 9.0 and meios.max() < 9.0 and np.array_equal(menos.quais, np.arange((~fora).sum()))
    antes_cantos, antes_meios = (x[~fora] for x in c.valores(v[c.celulas], None))
    longe = ~np.isin(malha.celulas[donas[~fora]], malha.celulas[donas[fora][0]]).any(axis=1)
    assert longe.any() and np.array_equal(cantos[longe], antes_cantos[longe]) and np.array_equal(meios[longe], antes_meios[longe])


# ---- a carcaça e o choke ---------------------------------------------------------------------------------------------------------------------------------
def _nos_a_mao(malha, quais: set[int], v: np.ndarray) -> dict[int, float]:
    """O valor de cada um dos nós `quais`, com zero nos da parede: as células que o têm, uma a uma."""
    volumes, donas = no_corte.volume_e_centro(malha.pontos()[malha.celulas])[0], {}
    for celula in np.flatnonzero(np.isin(malha.celulas, list(quais)).any(axis=1)).tolist():
        for no in set(malha.celulas[celula].tolist()) & quais:
            donas.setdefault(no, []).append(celula)
    celula, face = np.nonzero(malha.borda <= PAREDE)
    parede = set(malha.celulas[celula[:, None], FACES_DO_HEXAEDRO[face]].ravel().tolist())
    return {no: 0.0 if no in parede else math.fsum(v[c] / volumes[c] for c in dele) / math.fsum(1.0 / volumes[c] for c in dele) for no, dele in donas.items()}


@pytest.mark.parametrize("nome", PLANOS)
def test_contra_as_celulas_da_malha(malhas, nome):
    """A velocidade num plano que corta as células: em cada canto, o valor a direito entre os dois nós da aresta que ali passa; no meio, o do tetraedro."""
    qual, papel_de = PLANOS[nome]
    malha, papel = malhas[qual].malha, papel_de(malhas[qual])
    faces, r = papel.faces, np.random.default_rng(8)
    c, v = faces.corte, r.uniform(1.0, 40.0, malha.n_celulas)
    valores = papel.pegar(lugares(malha).em_ordem(malha, v)).mean(axis=1)
    q = len(faces.quadrilateros)
    assert len(valores) == q + len(c.celulas) and np.array_equal(valores[q:], v[c.celulas]) and np.array_equal(valores[c.quais], v[c.celulas[c.dele]])
    mapa = faces.mapa(valores, SUAVE, 0.0)
    numeros, no_meio = faces.nos.numeros[c.quais], mapa.suave.valores[len(faces.nos.pontos):][c.quais]
    escolhidos, pontos = r.permutation(len(c.quais))[:80].tolist(), malha.pontos()
    dos_nos = np.unique(malha.celulas[c.celulas[c.dele]])
    a_mao = _nos_a_mao(malha, {int(n) for k in escolhidos for n in malha.celulas[c.celulas[c.dele[k]]]}, v)
    centros, retalhos = no_corte.volume_e_centro(pontos[malha.celulas[c.celulas[c.dele[escolhidos]]]])[1], []
    for k, centro in zip(escolhidos, centros):
        celula = int(c.celulas[c.dele[k]])
        no_espaco = []
        for j in range(4):
            a, b = dos_nos[c.arestas[k, j]].tolist()
            t = float(c.parte[k, j])
            no_espaco.append((1.0 - t) * pontos[a] + t * pontos[b])
            assert mapa.suave.valores[numeros[k, j]] == pytest.approx((1.0 - t) * a_mao[a] + t * a_mao[b], rel=1e-10, abs=1e-12)
        nos = malha.celulas[celula].tolist()
        dentro, certo = _pelo_tetraedro(pontos[nos], centro, np.mean(no_espaco, axis=0), [a_mao[n] for n in nos], float(v[celula]))
        if dentro > -1.0e-9:
            assert no_meio[k] == pytest.approx(certo, rel=1e-8, abs=1e-9)
            retalhos.append(k)
        # o papel é o do lugar: as distâncias entre os cantos são as mesmas
        no_papel = faces.quadrilateros[c.quais[k]]
        assert math.dist(no_papel[0], no_papel[2]) == pytest.approx(math.dist(no_espaco[0], no_espaco[2]), rel=1e-6, abs=1e-9)
    assert len(retalhos) > 70


@pytest.mark.parametrize("nome", PLANOS)
def test_o_mapa_de_um_plano_que_corta(malhas, nome):
    """Com uma cor por célula, o valor da célula de cada pedaço; com as cores suaves, sempre entre o menor e o maior das em volta, com a nota que o diz."""
    qual, papel_de = PLANOS[nome]
    malha = malhas[qual].malha
    v = np.random.default_rng(9).uniform(1.0, 40.0, malha.n_celulas)
    por_tubo = lugares(malha).em_ordem(malha, v)
    campos = SimpleNamespace(velocidade=por_tubo, pressao=por_tubo)
    desenhar = desenho_campos.desenhar_secao if papel_de is SECAO else lambda *a: desenho_campos.desenhar_corte(*a[:2], desenho_campos.VELOCIDADE, *a[2:])
    for exibicao, nota in ((SUAVE, "des.nota.cfd_suave_cortadas"), (POR_CELULA, "des.nota.cfd_por_celula")):
        des = desenhar(malhas[qual], campos, exibicao)
        mapa, = [p for p in des.pecas if isinstance(p, Mapa)]
        faces = papel_de(malhas[qual]).faces
        assert np.array_equal(mapa.valores[faces.corte.quais], v[faces.corte.celulas[faces.corte.dele]]) and des.notas[-1] == nota
        assert len(mapa.valores) == len(mapa.quadrilateros) and [x.valor for x in des.legenda[:2]] == list(mapa.extremos())
        if exibicao.suave:
            assert mapa.suave.valores.min() == 0.0 and mapa.suave.valores.max() < v[faces.corte.celulas].max()


def test_a_escala_dos_instantes_e_a_do_que_se_desenha(malhas):
    """Num choke, em que o plano corta as células, o menor e o maior da janela inteira são os dos mapas de todos os instantes."""
    papel = CORTE(malhas["choke"])
    r = np.random.default_rng(10)
    instantes = instantes_corte.Instantes(papel, r.uniform(1.0, 40.0, (3, len(papel.faces.quadrilateros) + len(papel.faces.corte.celulas))), (0.1, 0.2, 0.3))
    for exibicao in (SUAVE, POR_CELULA, Exibicao(faixa=FaixaPedida(logaritmica=True))):
        mapas = [instantes.mapa(instantes_corte.INSTANTE, k, exibicao) for k in range(3)]
        desenhado = np.concatenate([m.suave.valores if exibicao.suave else m.valores for m in mapas])
        assert instantes.extremos(exibicao) == (desenhado.min(), desenhado.max())
        minimo = desenhado[desenhado > 0.0].min() if exibicao.faixa.logaritmica else desenhado.min()
        assert all((m.faixa.minimo, m.faixa.maximo) == (minimo, desenhado.max()) for m in mapas)


def test_uma_equacao_sem_valor_em_algumas_celulas(malhas):
    """O pedaço de uma célula sem valor não sai, nem conta nos nós dos outros; a escala dos instantes é a do que se desenha neles."""
    papel = SECAO(malhas["choke"])
    faces, r = papel.faces, np.random.default_rng(12)
    c, q = faces.corte, len(faces.quadrilateros)
    das_celulas = r.uniform(-20.0, 40.0, (2, len(c.celulas)))
    das_celulas[1, r.permutation(len(c.celulas))[:900]] = np.nan
    das_celulas[1, np.isfinite(das_celulas[1])] -= 100.0
    valores = np.empty((2, q + len(c.celulas)))
    valores[:, c.quais], valores[:, q:] = das_celulas[:, c.dele], das_celulas
    e = EquacaoNoPapel(None, SimpleNamespace(papel=papel, na_parede=np.empty(0, dtype=int)), valores, np.empty((2, 0)), (0.1, 0.2))
    mapas = [e.mapa(SUAVE, k) for k in range(2)]
    tem = np.isfinite(das_celulas[1])
    assert [len(m.quadrilateros) for m in mapas] == [q, int(tem[c.dele].sum())] and np.isfinite(mapas[1].suave.valores).all()
    assert e.extremos(SUAVE) == (mapas[1].suave.valores.min(), mapas[0].suave.valores.max()) and mapas[0].faixa == mapas[1].faixa
    assert e.extremos(POR_CELULA) == (np.nanmin(valores[:, :q]), np.nanmax(valores[:, :q]))
    # um nó à mão: a média das que têm valor, com os pesos delas
    no = int(np.bincount(c.no[~tem[c.dona]], minlength=len(c.na_parede)).argmax())
    com = (c.no == no) & tem[c.dona]
    esperado = float((das_celulas[1][c.dona[com]] * c.peso[com]).sum() / c.peso[com].sum())
    menos = c.so(tem[c.dele], tem)
    assert menos._media(das_celulas[1][tem], np.ones(int(tem.sum()), dtype=bool))[no] == pytest.approx(esperado, rel=1e-13)
