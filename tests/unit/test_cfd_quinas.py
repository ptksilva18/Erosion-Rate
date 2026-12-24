"""AS QUINAS DA PAREDE na conta das partículas: quais células se encostam num plano de quina (core/cfd/quinas.py) e a aceleração do fluido
junto dela (core/cfd/aceleracao.py). O gradiente por células confere-se com o de uma malha qualquer, face a face, e o
peso da virada, com a integral do escoamento teórico feita em números."""
from __future__ import annotations

import math

import numpy as np
import pytest

from core.cfd import aceleracao, ordem_celulas, quinas, secao_malha, superficie
from core.cfd.malha_bloco import Malha
from tests import malha_util
from tests.malha_casos import caso

SEM_QUINA = ("tubo_reto", "curva", "riser")
COM_QUINA = ("reducao", "solda_face", "te", "te_45", "te_120", "dois_tes", "solda_te")
RAIO = 1.4e-4


def _celulas(malha: Malha) -> list[np.ndarray]:
    """Os números das células de cada tubo na ordem de malha_util.hexaedros: (camadas, da seção)."""
    saida, i = [], 0
    for tubo in malha.tubos:
        n = tubo.n_ao_longo * malha.secao.n_celulas
        saida.append(np.arange(i, i + n).reshape(tubo.n_ao_longo, -1))
        i += n
    return saida


# ---- onde elas estão --------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nome", SEM_QUINA)
def test_uma_parede_sem_quina_nao_tem_encontro(nome):
    assert quinas.encontros(caso(nome).malha) == []


@pytest.mark.parametrize("nome", COM_QUINA)
def test_as_celulas_de_um_encontro_tem_a_mesma_face(nome):
    malha = caso(nome).malha
    hexaedros, numeros, vistas = malha_util.hexaedros(malha), _celulas(malha), []
    for encontro in quinas.encontros(malha):
        a, b = (hexaedros[numeros[x.tubo][x.camada, x.na_secao]].reshape(-1, 2, 4)[:, x.ponta] for x in (encontro.a, encontro.b))
        assert len(a) == len(b) > 0 and np.array_equal(np.sort(a, axis=1), np.sort(b, axis=1))
        vistas += [(x.tubo, x.camada, x.ponta, int(c)) for x in (encontro.a, encontro.b) for c in x.na_secao]
    assert len(vistas) == len(set(vistas))
    planos = {v[:3] for v in vistas}
    assert len(vistas) == len(planos) * malha.secao.n_celulas                    # nenhuma célula de um plano de quina fica de fora
    assert len(planos) == sum(2 * len(tubo.parede.quinas) for tubo in malha.tubos) + 3 * len(malha.tes)


@pytest.mark.parametrize("nome", COM_QUINA)
def test_num_encontro_a_normal_da_parede_salta(nome):
    """Dos dois lados de cada quina as normais fazem o ângulo dela: o do cone, o do pé do cordão, o do canto da boca de um tê."""
    res = caso(nome)
    malha, parede = res.malha, superficie.da_malha(res.malha)
    normais = parede.na_parede(parede.normais).lados
    for encontro in quinas.encontros(malha):
        n_a, n_b = (normais[x.tubo][x.camada, x.na_secao[encontro.a.na_secao < malha.secao.n_volta]] for x in (encontro.a, encontro.b))
        angulo = np.degrees(np.arccos(np.clip((n_a * n_b).sum(axis=1), -1.0, 1.0)))
        if encontro.a.tubo == encontro.b.tubo:
            p, q = next(par for par in zip(malha.tubos[encontro.a.tubo].parede.pedacos, malha.tubos[encontro.a.tubo].parede.pedacos[1:])
                        if par[0].s1 == malha.tubos[encontro.a.tubo].estacoes[encontro.b.camada])
            salto = math.degrees(abs(q.nas_pontas[0] - p.nas_pontas[1]))
            assert angulo.min() > 0.5 * salto > 1.0 and angulo.max() < 1.01 * salto         # num cordão a face já segue o arco
        else:
            # do lado oposto ao ramal a parede do tronco continua reta na perna cega; do lado dele, o canto da boca é uma quina
            do_oposto = [(te.chega, te.cega) for te in malha.tes]
            assert (angulo.max() < 1.0e-3) == ((encontro.a.tubo, encontro.b.tubo) in do_oposto)
            assert (quinas.angulo(n_a, n_b).max() == 0.0) == ((encontro.a.tubo, encontro.b.tubo) in do_oposto)


# ---- o gradiente por células ---------------------------------------------------------------------------------------------------------
def _centros(hexaedros: np.ndarray) -> np.ndarray:
    cf, sf = malha_util.centro_e_area(hexaedros[:, malha_util.FACES])
    meio = cf.mean(axis=1, keepdims=True)
    v = (sf * (cf - meio)).sum(axis=2, keepdims=True)
    return (v * (0.75 * cf + 0.25 * meio)).sum(axis=1) / v.sum(axis=1)


def _um_campo(nome: str):
    """Uma velocidade que muda no espaço todo, nas células de uma malha, na ordem do solver."""
    malha = caso(nome).malha
    lugares, parede = ordem_celulas.lugares(malha), superficie.da_malha(malha)
    centros = _centros(malha.pontos()[malha_util.hexaedros(malha)])
    k = np.array([[31.0, 7.0, 13.0], [-9.0, 23.0, 5.0], [11.0, -17.0, 29.0]])
    campo = 20.0 + 6.0 * np.sin(centros @ k.T + np.array([0.3, 1.1, 2.0]))
    por_tubo = [campo[c] for c in _celulas(malha)]
    return malha, lugares, parede, lugares.no_solver(por_tubo)


def _aceleracao_de_uma_malha_qualquer(malha: Malha, u: np.ndarray, na_parede: dict[tuple[int, ...], np.ndarray]) -> np.ndarray:
    """u·∇u das células pela regra do solver, sem saber de tubos: cada face com as duas células que a têm. `na_parede`: a velocidade em cada
    face da parede, pelos números dos pontos dela; nas pontas do domínio fica a da célula."""
    celulas, pontos = malha_util.hexaedros(malha), malha.pontos()
    faces = celulas[:, malha_util.FACES]
    cf, sf = malha_util.centro_e_area(pontos[faces])
    centro = _centros(pontos[celulas])
    volume = (sf * (cf - centro[:, None])).sum(axis=(1, 2)) / 3.0
    donas: dict[tuple[int, ...], list[tuple[int, int]]] = {}
    for i, das_seis in enumerate(np.sort(faces, axis=2).tolist()):
        for j, pontos_da_face in enumerate(das_seis):
            donas.setdefault(tuple(pontos_da_face), []).append((i, j))
    soma = np.zeros((len(celulas), 3, 3))
    for chave, quem in donas.items():
        i, j = quem[0]
        if len(quem) == 2:
            outra = quem[1][0]
            a, b = (abs(float(sf[i, j] @ (cf[i, j] - centro[c]))) for c in (i, outra))
            valor = (b * u[i] + a * u[outra]) / (a + b)
        else:
            valor = na_parede.get(chave, u[i])
        for c, f in quem:
            soma[c] += np.outer(sf[c, f], valor)
    return np.einsum("ni,nij->nj", u, soma / volume[:, None, None])


def _sem_tratamento(malha: Malha, parede: superficie.Superficie, por_tubo: list[np.ndarray], na_parede: np.ndarray) -> aceleracao.Aceleracao:
    arestas = aceleracao._arestas(secao_malha.quadrilateros(malha.secao))
    tubos = [aceleracao._do_tubo(tubo.secoes(), arestas) for tubo in malha.tubos]
    return aceleracao._por_celulas(malha, tubos, parede, por_tubo, na_parede, quinas.encontros(malha))


@pytest.mark.parametrize("nome", ["reducao", "te"])
def test_a_aceleracao_das_celulas_e_a_da_regra_do_solver(nome):
    """Sem nenhum tratamento, a conta por tubos dá o mesmo que a de uma malha qualquer, face a face. No tê, as faces entre dois tubos entram."""
    malha, lugares, parede, u = _um_campo(nome)
    r = np.random.default_rng(3)
    na_parede = r.normal(size=(len(parede), 3)) * 9.0
    por_tubo = lugares.em_ordem(malha, u)
    dela = _sem_tratamento(malha, parede, por_tubo, na_parede)
    pontos = malha.pontos()
    onde = {tuple(np.round(p, 12)): i for i, p in enumerate(pontos)}
    chaves = [tuple(sorted(onde[tuple(np.round(p, 12))] for p in cantos)) for cantos in parede.cantos]
    certa = _aceleracao_de_uma_malha_qualquer(malha, np.concatenate([x.reshape(-1, 3) for x in por_tubo]), dict(zip(chaves, na_parede)))
    minha = np.concatenate([x.reshape(-1, 3) for x in dela.celulas])
    assert np.abs(minha - certa).max() < 1.0e-9 * np.abs(certa).max()


# ---- o peso da virada -----------------------------------------------------------------------------------------------------------------
def test_o_peso_da_a_parede_o_desgaste_do_escoamento_teorico():
    """∫ v² dx com v = V·(2/π)·arctan(η/|x|), somado em números, contra o da velocidade que cresce em linha reta na célula, com o peso."""
    v = 2.6
    for altura in (1.0e-4, 5.0e-4):
        x = np.geomspace(1.0e-8, 1.0e3, 400_001)
        f = (v * 2.0 / math.pi * np.arctan(altura / x)) ** 2
        certa = float(((f[1:] + f[:-1]) / 2.0 * np.diff(x)).sum()) + v * v * x[0]
        for delta in (3.0e-3, 9.0e-3):
            w = float(aceleracao.peso_da_virada(np.array([altura]), np.array([delta / 3.0]))[0])
            assert (w * v) ** 2 * delta / 3.0 == pytest.approx(certa, rel=1.0e-4)
    # uma célula curta já resolve a virada, e uma sem virada não tem o que pesar
    assert aceleracao.peso_da_virada(np.array([1.0e-3, 1.0e-3]), np.array([1.0e-4, 0.0])).tolist() == [1.0, 1.0]


def test_o_corte_em_duas_camadas():
    """A virada de duas camadas de 3 e 4 mm, à altura de 0,2 mm, com a velocidade ganha em linha reta em cada uma. A segunda coluna vira para o
    outro lado na segunda camada: ali não há o que cortar, e o peso é o de uma camada só."""
    da_quina, comprimentos = np.array([[-9.0e4, -9.0e4], [-2.0e4, 2.0e4]]), np.array([[3.0e-3, 3.0e-3], [4.0e-3, 4.0e-3]])
    u, larga = np.array([[50.0, 50.0], [40.0, 40.0]]), np.full(2, 1.0)
    corte = aceleracao._corte(da_quina, u, comprimentos, np.full((2, 2), 2.0e-4), larga)
    b, a = 2.0e4 * 4.0e-3 / 40.0, 9.0e4 * 3.0e-3 / 50.0
    espalhada = (3.0e-3 * (b * b + b * (a + b) + (a + b) ** 2) + 4.0e-3 * b * b) / 3.0 / (a + b) ** 2
    w = math.sqrt(4.0 * math.log(2.0) / math.pi * 2.0e-4 / espalhada)
    assert w < 0.5 and corte[:, 0] == pytest.approx((1.0 - w) * da_quina[:, 0], rel=1.0e-12)
    w = math.sqrt(4.0 * math.log(2.0) / math.pi * 2.0e-4 / 1.0e-3)
    assert corte[:, 1] == pytest.approx([(1.0 - w) * -9.0e4, 0.0], rel=1.0e-12)
    # a quina vira o fluido de θ/2 de cada lado: o que passa disso não é dela
    virada = 9.0e4 * 3.0e-3 / 50.0 ** 2
    menor = aceleracao._corte(da_quina, u, comprimentos, np.full((2, 2), 2.0e-4), np.full(2, 0.4 * virada))
    assert menor[:, 1] == pytest.approx(0.4 * corte[:, 1], rel=1.0e-12)
    assert np.all(aceleracao._corte(da_quina, u, comprimentos, np.full((2, 2), 2.0e-4), np.zeros(2)) == 0.0)
    assert np.all(np.isfinite(aceleracao._corte(da_quina, 0.0 * u, comprimentos, np.full((2, 2), 2.0e-4), larga)))


def test_na_parede_o_gradiente_perpendicular_e_o_da_face():
    """A parte perpendicular à parede do gradiente vem da velocidade da face e da célula, e a de ao longo dela, da célula."""
    sorte = np.random.default_rng(8)
    g, dentro, u, celula, face, n = (sorte.normal(size=(6, *forma)) for forma in ((3, 3), (3,), (3,), (3,), (3,), (3,)))
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    for i, valor in enumerate(aceleracao._na_face(g, dentro, u, celula, face, n)):
        ao_longo = g[i] - np.outer(n[i], n[i] @ g[i])
        certo = ao_longo + np.outer(n[i], (u[i] - dentro[i]) / ((face[i] - celula[i]) @ n[i]))
        assert valor == pytest.approx(u[i] @ certo, rel=1.0e-9)


def test_o_peso_na_face_da_parede_e_o_do_raio_do_grao():
    """Um fluido que segue a parede de um cone muda de direção numa camada de cada lado da boca, e em cada uma a velocidade ganha cresce de zero a V:
    L = Δ/3. Na parede a altura do centro do grão é o raio dele: w = √(12·ln 2/π·r/Δ), com Δ o passo da malha."""
    malha, lugares, parede, u = _um_campo("reducao")
    (tubo,), volta = malha.tubos, malha.secao.n_volta
    normais = parede.na_parede(parede.normais).lados[0]
    para_a_frente = np.array([1.0, 0.0, 0.0])
    segue = para_a_frente - (normais @ para_a_frente)[..., None] * normais
    segue *= 20.0 / np.linalg.norm(segue, axis=2, keepdims=True)
    campo = lugares.em_ordem(malha, u)[0] * 0.0 + 20.0 * para_a_frente
    aneis = malha.secao.n_aneis - 1
    campo[:, :aneis * volta] = np.repeat(segue[:, None], aneis, axis=1).reshape(len(segue), -1, 3)
    sem = _sem_tratamento(malha, parede, [campo], segue.reshape(-1, 3)).parede
    pesos = []
    for raio in (RAIO / 4.0, RAIO / 16.0):
        com = aceleracao.calcular(aceleracao.medir(malha), parede, [campo], segue.reshape(-1, 3), raio).parede
        k = int(np.flatnonzero(tubo.estacoes == tubo.parede.quinas[0])[0])
        faces = slice((k - 1) * volta, k * volta)                    # as do tubo reto encostadas na primeira boca
        w = (com[faces] * parede.normais[faces]).sum(axis=1) / (sem[faces] * parede.normais[faces]).sum(axis=1)
        assert w == pytest.approx(math.sqrt(12.0 * math.log(2.0) / math.pi * raio / (tubo.estacoes[k] - tubo.estacoes[k - 1])), rel=0.01)
        pesos.append(w)
    assert pesos[0] == pytest.approx(2.0 * pesos[1], rel=1.0e-9)


def test_duas_quinas_perto_dividem_as_camadas_entre_elas():
    """Cada lado de uma quina leva duas camadas; entre duas quinas, nenhuma camada é das duas, e cada uma tem pelo menos a encostada nela."""
    malha, todas = caso("reducao").malha, np.arange(4)
    n = malha.tubos[0].n_ao_longo
    depois, antes = quinas.Lado(0, 10, 0, todas), quinas.Lado(0, 9, 1, todas)
    assert aceleracao._camadas(malha, depois, [10]) == [10, 11] and aceleracao._camadas(malha, antes, [10]) == [9, 8]
    for outra, camadas in ((14, [10, 11]), (13, [10]), (12, [10]), (11, [10])):
        assert aceleracao._camadas(malha, depois, [10, outra]) == camadas
        assert aceleracao._camadas(malha, antes, [10, 20 - outra]) == [19 - k for k in camadas]
    assert aceleracao._camadas(malha, quinas.Lado(0, n - 1, 0, todas), [n - 1]) == [n - 1]        # junto da ponta do tubo só há uma
    assert aceleracao._camadas(malha, quinas.Lado(0, 0, 1, todas), [1]) == [0]


def test_do_lado_oposto_ao_ramal_nao_ha_quina():
    """Ali a parede do tronco continua reta na perna cega: a aceleração fica como estava."""
    malha, lugares, parede, u = _um_campo("te")
    te, volta = malha.tes[0], malha.secao.n_volta
    por_tubo, na_parede = lugares.em_ordem(malha, u), np.random.default_rng(4).normal(size=(len(parede), 3)) * 9.0
    encontros = quinas.encontros(malha)
    oposto = next(e for e in encontros if (e.a.tubo, e.b.tubo) == (te.chega, te.cega))
    com, sem = aceleracao.calcular(aceleracao.medir(malha), parede, por_tubo, na_parede, RAIO), _sem_tratamento(malha, parede, por_tubo, na_parede)
    for x in (oposto.a, oposto.b):
        assert np.array_equal(com.celulas[x.tubo][x.camada, x.na_secao], sem.celulas[x.tubo][x.camada, x.na_secao])
        faces = x.na_secao[x.na_secao < volta]
        a, b = (parede.na_parede(v).lados[x.tubo][x.camada] for v in (com.parede, sem.parede))
        assert np.array_equal(a[faces], b[faces]) and np.any(a[np.setdiff1d(np.arange(volta), faces)] != b[np.setdiff1d(np.arange(volta), faces)])


def test_a_curvatura_de_uma_parede_nao_e_da_quina():
    """Um fluido que segue um arco de raio ρ tem a aceleração U²/ρ para o centro dele, e nada disso é da quina."""
    rho, u, angulo = 0.006, 40.0, np.array([0.10, 0.14])
    normal = np.stack([np.cos(angulo), np.sin(angulo), 0.0 * angulo], axis=1)[:, None]        # do centro para fora
    tangente = np.stack([-np.sin(angulo), np.cos(angulo), 0.0 * angulo], axis=1)[:, None]
    for sentido in (1.0, -1.0):
        resto = aceleracao._so_da_quina(sentido * u * tangente, -u * u / rho * normal, normal, rho * normal)
        assert np.abs(resto).max() < 2.0e-3 * u * u / rho                                     # a corda no lugar do arco
    de_fora = np.full((2, 1), 7.0e4)
    resto = aceleracao._so_da_quina(u * tangente, (de_fora[..., None] - u * u / rho) * normal, normal, rho * normal)
    assert resto == pytest.approx(de_fora, rel=1.0e-2)


@pytest.mark.parametrize("nome", ["reducao", "solda_face", "te"])
def test_so_muda_a_parte_perpendicular_a_parede_nas_camadas_da_quina(nome):
    malha, lugares, parede, u = _um_campo(nome)
    por_tubo, na_parede = lugares.em_ordem(malha, u), np.random.default_rng(4).normal(size=(len(parede), 3)) * 9.0
    encontros = quinas.encontros(malha)
    com = aceleracao.calcular(aceleracao.medir(malha), parede, por_tubo, na_parede, RAIO)
    sem = _sem_tratamento(malha, parede, por_tubo, na_parede)
    perto = [np.zeros(tubo.n_ao_longo, dtype=bool) for tubo in malha.tubos]
    for encontro in encontros:
        for x in (encontro.a, encontro.b):
            segunda = x.camada + (1 if x.ponta == 0 else -1)
            perto[x.tubo][[x.camada, segunda]] = True
    normais, volta, aneis = parede.na_parede(parede.normais).lados, malha.secao.n_volta, malha.secao.n_aneis - 1
    mudou_no_lado = parede.na_parede(com.parede - sem.parede)
    for i in range(len(malha.tubos)):
        mudou = com.celulas[i] - sem.celulas[i]
        assert np.all(mudou[~perto[i]] == 0.0) and np.any(mudou[perto[i]] != 0.0)
        assert np.all(mudou_no_lado.lados[i][~perto[i]] == 0.0) and np.any(mudou_no_lado.lados[i][perto[i]] != 0.0)
        n = normais[i][:, None]
        dos_aneis = mudou[:, :aneis * volta].reshape(-1, aneis, volta, 3)
        if malha.tes:                                                # junto da esquadria a face mais perto pode ser a da coluna vizinha
            continue
        assert np.abs(dos_aneis - (dos_aneis * n).sum(axis=3, keepdims=True) * n).max() < 1.0e-9 * np.abs(dos_aneis).max()
        na_face = mudou_no_lado.lados[i]
        assert np.abs(na_face - (na_face * normais[i]).sum(axis=2, keepdims=True) * normais[i]).max() < 1.0e-9 * np.abs(na_face).max()
    assert all(np.all(valores == 0.0) for valores in mudou_no_lado.fundos.values())


# ---- o que ela recebe do escoamento -------------------------------------------------------------------------------------------------------------
def test_a_face_mais_perto_de_cada_celula():
    """A altura de uma célula em cima da parede é a distância dela ao plano da face mais perto; nos anéis, a face da mesma coluna."""
    malha = caso("tubo_reto").malha
    parede, tubo = superficie.da_malha(malha), malha.tubos[0]
    centros, normais = (parede.na_parede(v).lados[0][5] for v in (parede.centros, parede.normais))
    celulas = _centros(malha.pontos()[malha_util.hexaedros(malha)])[_celulas(malha)[0][5]]
    altura, perto = aceleracao._mais_perto(celulas, centros, normais)
    eixo = centros.mean(axis=0)
    volta, aneis = malha.secao.n_volta, malha.secao.n_aneis - 1
    corda = float(tubo.raios[5]) * math.cos(math.pi / volta)
    r = np.linalg.norm(celulas - eixo, axis=1)[:aneis * volta]
    assert altura[:aneis * volta] == pytest.approx(corda - r, rel=1.0e-3)                                        # o eixo da média
    assert np.array_equal(perto[:aneis * volta], np.tile(np.arange(volta), aneis))
    nucleo = altura[aneis * volta:]
    assert np.all(nucleo > altura[(aneis - 1) * volta:aneis * volta].min()) and np.all(nucleo <= corda)
