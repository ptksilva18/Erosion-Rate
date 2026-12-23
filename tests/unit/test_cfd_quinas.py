"""AS QUINAS DA PAREDE na conta das partículas: quais células se encostam num plano de quina (core/cfd/quinas.py), a velocidade na aresta e a
aceleração do fluido junto dela (core/cfd/aceleracao.py). O gradiente por células confere-se com o de uma malha qualquer, face a face, e o
peso da virada, com a integral do escoamento teórico feita em números."""
from __future__ import annotations

import math

import numpy as np
import pytest

from core.cfd import aceleracao, campos, escrita_areia, fluido_do_grao, ordem_celulas, quinas, secao_malha, superficie
from core.cfd.malha_bloco import PAREDE, PAREDE_ALVO, Malha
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
    assert quinas.encontros(caso(nome).malha) == [] and not quinas.tem(caso(nome).malha)


@pytest.mark.parametrize("nome", COM_QUINA)
def test_as_celulas_de_um_encontro_tem_a_mesma_face(nome):
    malha = caso(nome).malha
    assert quinas.tem(malha)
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


# ---- a velocidade na aresta ----------------------------------------------------------------------------------------------------------
def test_a_velocidade_na_aresta_nao_entra_em_nenhuma_parede():
    r = np.random.default_rng(8)
    v = r.normal(size=(5000, 3)) * 30.0
    n_a, n_b = (x / np.linalg.norm(x, axis=1, keepdims=True) for x in (r.normal(size=(5000, 3)), r.normal(size=(5000, 3))))
    u = quinas.sem_atravessar(v, n_a, n_b)
    entra = np.maximum((u * n_a).sum(axis=1), (u * n_b).sum(axis=1))
    assert entra.max() < 1.0e-6 * 30.0
    fora = ((v * n_a).sum(axis=1) <= 0.0) & ((v * n_b).sum(axis=1) <= 0.0)
    assert fora.sum() > 500 and np.array_equal(u[fora], v[fora])
    assert np.all((u * u).sum(axis=1) <= (v * v).sum(axis=1) * (1.0 + 1.0e-12))              # só se tira, nunca se acrescenta


def test_a_velocidade_na_boca_de_um_cone_segue_o_cone():
    """No canto de um cone de 30° que entra num tubo, a média das duas paredes entra 15° na do cone: sai a parte dela ao longo do cone."""
    n_cone, n_tubo = (np.array([[math.sin(a), math.cos(a), 0.0]]) for a in (math.radians(30.0), 0.0))
    cone, tubo = (np.array([[math.cos(a), -math.sin(a), 0.0]]) for a in (math.radians(30.0), 0.0))
    u = quinas.sem_atravessar(20.0 * (cone + tubo), n_cone, n_tubo)
    assert u == pytest.approx(20.0 * (1.0 + math.cos(math.radians(30.0))) * cone, abs=1.0e-12)
    # na boca de entrada do cone o canto é para dentro: a média entra no cone, e sai a parte ao longo dele
    v = 10.0 * (cone + tubo)
    n_antes, n_depois = np.array([[0.0, 1.0, 0.0]]), n_cone
    assert (quinas.sem_atravessar(v, n_antes, n_depois) * n_depois).sum() == pytest.approx(0.0, abs=1.0e-12)


def test_num_canto_fechado_so_fica_a_parte_ao_longo_da_aresta():
    n_a, n_b = np.array([[1.0, 0.0, 0.0]]), np.array([[-0.6, 0.8, 0.0]])                     # um canto de 37° para o fluido
    assert quinas.sem_atravessar(np.array([[0.0, 5.0, 3.0]]), n_a, n_b) == pytest.approx(np.array([[0.0, 0.0, 3.0]]), abs=1.0e-12)


def test_duas_paredes_na_mesma_direcao_sao_uma_so():
    n = np.array([[0.0, 0.6, 0.8]])
    u = quinas.sem_atravessar(np.array([[2.0, 3.0, 4.0]]), n, n)
    assert (u * n).sum() == pytest.approx(0.0, abs=1.0e-14) and u[0, 0] == 2.0


@pytest.mark.parametrize("nome", ["reducao", "solda_face", "te"])
def test_o_grao_ve_nas_faces_da_quina_uma_velocidade_so(nome):
    """As duas faces de cada quina ficam com a mesma, e o gradiente continua a levar da célula à face."""
    malha, lugares, parede, u = _um_campo(nome)
    visto = fluido_do_grao.ver(malha, lugares, parede, u, {}, np.zeros(len(parede)), 1.0e-6, RAIO)
    por_tubo, volta = parede.na_parede(visto.na_parede).lados, malha.secao.n_volta
    normais, gradiente = parede.na_parede(parede.normais).lados, parede.na_parede(visto.gradiente).lados
    dentro = lugares.em_ordem(malha, visto.velocidade)
    hexaedros, numeros = malha.pontos()[malha_util.hexaedros(malha)], _celulas(malha)
    for encontro in quinas.encontros(malha):
        quais = encontro.a.na_secao < volta
        a, b = (por_tubo[x.tubo][x.camada, x.na_secao[quais]] for x in (encontro.a, encontro.b))
        if malha.tes and (encontro.a.tubo, encontro.b.tubo) == (malha.tes[0].chega, malha.tes[0].cega):
            assert not np.array_equal(a, b)                          # ali a parede segue reta
            continue
        assert np.array_equal(a, b)
        for x in (encontro.a, encontro.b):
            j = x.na_secao[quais]
            n = normais[x.tubo][x.camada, j]
            assert (a * n).sum(axis=1).max() < 1.0e-6 * np.abs(a).max()
            centro = _centros(hexaedros[numeros[x.tubo][x.camada, j]])
            altura = ((parede.na_parede(parede.centros).lados[x.tubo][x.camada, j] - centro) * n).sum(axis=1, keepdims=True)
            assert dentro[x.tubo][x.camada, j] + gradiente[x.tubo][x.camada, j] * altura == pytest.approx(a, rel=1.0e-9, abs=1.0e-9)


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
        com = aceleracao.calcular(malha, parede, [campo], segue.reshape(-1, 3), raio, quinas.encontros(malha)).parede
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
    """Ali a parede do tronco continua reta na perna cega: a aceleração e a velocidade na parede ficam como estavam."""
    malha, lugares, parede, u = _um_campo("te")
    te, volta = malha.tes[0], malha.secao.n_volta
    por_tubo, na_parede = lugares.em_ordem(malha, u), np.random.default_rng(4).normal(size=(len(parede), 3)) * 9.0
    encontros = quinas.encontros(malha)
    oposto = next(e for e in encontros if (e.a.tubo, e.b.tubo) == (te.chega, te.cega))
    com, sem = aceleracao.calcular(malha, parede, por_tubo, na_parede, RAIO, encontros), _sem_tratamento(malha, parede, por_tubo, na_parede)
    antes = na_parede.copy()
    fluido_do_grao._nas_arestas(malha, parede, encontros, na_parede, np.zeros_like(na_parede), np.ones(len(parede)))
    for x in (oposto.a, oposto.b):
        assert np.array_equal(com.celulas[x.tubo][x.camada, x.na_secao], sem.celulas[x.tubo][x.camada, x.na_secao])
        faces = x.na_secao[x.na_secao < volta]
        for depois, de_antes in ((com.parede, sem.parede), (na_parede, antes)):
            a, b = (parede.na_parede(v).lados[x.tubo][x.camada] for v in (depois, de_antes))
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
    com = aceleracao.calcular(malha, parede, por_tubo, na_parede, RAIO, encontros)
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


# ---- o que vai para o solver ------------------------------------------------------------------------------------------------------------
def test_o_solver_recebe_a_aceleracao_so_onde_ha_quina(tmp_path):
    for nome, tem in (("reducao", True), ("curva", False)):
        malha, lugares, parede, u = _um_campo(nome)
        visto = fluido_do_grao.ver(malha, lugares, parede, u, {}, np.zeros(len(parede)), 1.0e-6, RAIO)
        no_alvo = np.flatnonzero(parede.no_alvo)
        da_regiao = {PAREDE_ALVO: no_alvo, PAREDE: np.setdiff1d(np.arange(len(parede)), no_alvo)}
        escrita_areia.escrever_fluido(tmp_path / nome, visto, da_regiao)
        funcoes = escrita_areia.controle(caso(nome))["functions"]
        arquivo = tmp_path / nome / "0" / escrita_areia.ACELERACAO
        assert (visto.aceleracao is not None) == arquivo.is_file() == ("readAcceleration" in funcoes) == ("giveAcceleration" in funcoes) == tem
        if tem:
            assert np.array_equal(campos.ler(arquivo).dentro, visto.aceleracao.celulas)
            bruto = arquivo.read_bytes()
            for regiao, quais in da_regiao.items():
                comeco = f"{regiao}\n{{\ntype fixedValue;\nvalue nonuniform List<vector>\n{len(quais)}\n(".encode()
                assert bruto.count(comeco) == 1
                assert np.array_equal(np.frombuffer(bruto.split(comeco)[1], "<f8", 3 * len(quais)).reshape(-1, 3),
                                      visto.aceleracao.parede[quais])
            assert funcoes["readAcceleration"]["fields"] == f"({escrita_areia.ACELERACAO})"
            # as forças do solver procuram a aceleração com este nome
            assert funcoes["giveAcceleration"]["field"] == escrita_areia.ACELERACAO and funcoes["giveAcceleration"]["result"] == "DUcDt"
            assert list(funcoes).index("readAcceleration") < list(funcoes).index("giveAcceleration")


def test_a_aceleracao_e_a_do_fluido_que_o_grao_encontra(monkeypatch):
    """Ela sai da velocidade à altura do centro do grão, e não da do escoamento, com o raio dele."""
    malha, lugares, parede, u = _um_campo("reducao")
    pedidos, do_programa = [], aceleracao.calcular
    monkeypatch.setattr(aceleracao, "calcular", lambda *argumentos: pedidos.append(argumentos) or do_programa(*argumentos))
    visto = fluido_do_grao.ver(malha, lugares, parede, u, {}, np.zeros(len(parede)), 1.0e-6, RAIO)
    (_malha, _parede, velocidade, _na_parede, raio, _encontros), = pedidos
    assert raio == RAIO and np.array_equal(lugares.no_solver(velocidade), visto.velocidade) and not np.array_equal(visto.velocidade, u)


def test_no_primeiro_passo_nao_ha_particula():
    """A aceleração do programa chega ao solver no fim do primeiro passo: a primeira leva não pode partir antes disso."""
    dt = 1.0e-4
    nuvem = escrita_areia.nuvem(caso("reducao").entradas.areia, 2650.0, dt, True, {})
    assert min(leva["SOI"] for leva in nuvem["subModels"]["injectionModels"].values()) == pytest.approx(0.5 * dt)


def test_a_altura_do_grao_na_celula():
    """A de uma célula de um tubo é a distância dela à parede; nos anéis soma-se o raio do grão, menos quanto mais perto do núcleo."""
    malha = caso("tubo_reto").malha
    parede, tubo = superficie.da_malha(malha), malha.tubos[0]
    centros, normais = (parede.na_parede(v).lados[0][5] for v in (parede.centros, parede.normais))
    celulas = _centros(malha.pontos()[malha_util.hexaedros(malha)])[_celulas(malha)[0][5]]
    altura, perto = aceleracao._altura_do_grao(malha, celulas, centros, normais, RAIO)
    eixo = centros.mean(axis=0)
    volta, aneis = malha.secao.n_volta, malha.secao.n_aneis - 1
    corda = float(tubo.raios[5]) * math.cos(math.pi / volta)
    r = np.linalg.norm(celulas - eixo, axis=1)[:aneis * volta]
    y = (corda - r).reshape(aneis, volta)
    assert altura[:aneis * volta].reshape(aneis, volta) == pytest.approx(y + RAIO * (1.0 - y / y[-1]), rel=1.0e-3)      # o eixo da média
    assert np.array_equal(perto[:aneis * volta], np.tile(np.arange(volta), aneis))
    n = secao_malha.quadrilateros(malha.secao).shape[0]
    nucleo = altura[aneis * volta:n]
    assert np.all(nucleo > y[-1].min()) and np.all(nucleo <= corda)
