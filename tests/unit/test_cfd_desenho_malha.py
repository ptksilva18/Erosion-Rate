"""OS DESENHOS DA MALHA: que parte dela cada um mostra (core/cfd/janela_malha.py), a seção (core/cfd/desenho_malha.py), o corte pelo
eixo (core/cfd/desenho_malha_corte.py) e a vista 3D (core/cfd/cena_malha.py, core/geometria/grade3d.py), contra os pontos da malha."""
from __future__ import annotations

import math

import numpy as np
import pytest

from core.cfd import janela_malha as jm
from core.cfd import secao_malha
from core.cfd.cena_malha import cena_malha
from core.cfd.desenho import FRACAO_SETA
from core.cfd.desenho_malha import FOLGA_TEXTO, desenhar_secao
from core.cfd.desenho_malha_corte import desenhar_corte
from core.cfd.plano_corte import MARGEM_CORTE_D
from core.cfd.malha_bloco import PAREDE_ALVO
from core.geometria import grade3d
from core.geometria.primitivas import Circulo, Rotulo, Seta, Tracado
from tests.malha_casos import caso

FILAS = ["curva", "te", "dois_tes", "te_curva", "curva_te", "solda_na_ponta", "solda_te", "riser", "riser_fora_do_plano"]


def _segmentos(linhas) -> list[tuple]:
    """Os lados das linhas quebradas, cada um com as pontas em ordem; os de comprimento zero saem."""
    return [tuple(sorted((a, b))) for linha in linhas for a, b in zip(linha, linha[1:]) if a != b]


def _comprimento(linhas) -> float:
    return math.fsum(math.dist(a, b) for a, b in _segmentos(linhas))


def _sem_repetir(pontos: np.ndarray) -> np.ndarray:
    """Os pontos a menos de um milionésimo de milímetro um do outro, um só."""
    return np.unique(np.round(pontos * 1e9).astype(np.int64), axis=0) * 1e-9


def _grupos(desenho) -> dict[str, tuple]:
    return {p.estilo: p.linhas for p in desenho.pecas if isinstance(p, Tracado)}


# ---- a parte da malha ------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nome", FILAS)
def test_as_estacoes_em_fila(nome):
    """Da entrada à saída, sem repetir as emendas; o alvo começa e acaba nas estações dele (num tê, onde elas deixam de ser planas), e
    o meio é o dele."""
    malha = caso(nome).malha
    dom, s = malha.dominio, jm.estacoes_em_fila(malha)
    assert len(s) == malha.n_ao_longo + 1 and np.all(np.diff(s) > 0.0)
    assert s[0] == 0.0 and s[-1] == pytest.approx(dom.linha.comprimento, rel=1e-12)
    a, b = jm.do_alvo(malha)
    te = jm.te_do_alvo(malha)
    if te is None:
        assert (s[a], s[b]) == pytest.approx((dom.s0_alvo, dom.s1_alvo), rel=1e-12)
    else:
        n = malha.tubos[te.chega].n_ao_longo
        assert (a, b) == (malha.tubos[te.chega].fim.plana, n + malha.tubos[te.sai].comeco.plana)
        assert s[a] <= dom.s0_alvo < dom.s1_alvo <= s[b]
    tubo, k = jm.estacao_do_meio(malha)
    if te is not None:
        assert (tubo, k) == (te.chega, n)                                            # a do nó
    else:
        distancias = np.abs(s - (dom.s0_alvo + dom.s1_alvo) / 2.0)
        assert distancias[sum(t.n_ao_longo for t in malha.tubos[:tubo]) + k] == distancias.min() and tubo < malha.n_na_linha


def test_a_janela_em_volta_do_alvo():
    res = caso("dois_tes")
    malha = res.malha                                    # três tubos na linha e duas pernas cegas; o alvo é o primeiro tê
    n1, n2, n3, c1, c2 = (t.n_ao_longo for t in malha.tubos)
    inteira = jm.em_volta_do_alvo(malha, 10 ** 9)
    assert inteira.inteira and inteira.cegas() == [3, 4] and inteira.trechos() == [(0, 0, n1), (1, 0, n2), (2, 0, n3)]
    assert inteira.comprimento() == pytest.approx(malha.dominio.linha.comprimento, rel=1e-12)
    # um intervalo que acaba num nó não leva a perna dele
    assert jm.Janela(malha, 0, n1).cegas() == [] and jm.Janela(malha, n1 - 1, n1 + n2).cegas() == [3]
    assert jm.Janela(malha, n1 - 2, n1 + 3).trechos() == [(0, n1 - 2, n1), (1, 0, 3)]
    # com um teto de células: as da perna do alvo contam, e o resto fica em volta do meio dele
    a, b = jm.do_alvo(malha)
    for teto in (c1 + 1, c1 + 9, c1 + c2 + n2 + 40):
        janela = jm.em_volta_do_alvo(malha, teto)
        usadas = janela.b - janela.a + sum(malha.tubos[t].n_ao_longo for t in janela.cegas())
        assert usadas <= teto and 0 <= janela.a < janela.b <= malha.n_ao_longo
    pequena = jm.em_volta_do_alvo(malha, c1 + c2 + 8)
    assert (pequena.a + pequena.b) // 2 == (a + b) // 2 and pequena.b - pequena.a == 8
    assert jm.em_volta_do_alvo(malha, 1).trechos()                          # sempre sobra o que desenhar
    # com margem: nenhuma estação além dela, e a primeira de fora já passaria
    s, d = jm.estacoes_em_fila(malha), res.caso.d
    com = jm.em_volta_do_alvo(malha, 10 ** 9, d)
    assert s[a] - s[com.a] <= d < s[a] - s[com.a - 1] and s[com.b] - s[b] <= d < s[com.b + 1] - s[b]


# ---- a seção ------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nome", ["curva", "te", "reducao", "solda_face", "riser", "tubo_reto"])
def test_a_secao_mostra_cada_lado_uma_vez(nome):
    """Os lados desenhados são os das células da estação, sem os da parede, que é um círculo; e nada sai do tamanho."""
    res = caso(nome)
    malha, des = res.malha, desenhar_secao(res)
    i, k = jm.estacao_do_meio(malha)
    tubo = malha.tubos[i]
    volta = malha.secao.n_volta
    pontos = tubo.secoes(slice(k, k + 1))[0]
    q = secao_malha.quadrilateros(malha.secao)
    lados = np.unique(np.sort(np.concatenate([q[:, (j, (j + 1) % 4)] for j in range(4)]), axis=1), axis=0)
    lados = lados[~np.all(lados < volta, axis=1)]                                           # o anel 0 é a parede
    desenhados = _segmentos(_grupos(des)["malha"])
    assert len(desenhados) == len(set(desenhados)) == len(lados)
    centro, t, _e1, _e2 = (np.array(v) for v in tubo.varredura.em(float(tubo.estacoes[k])))
    no_plano = pontos - np.outer((pontos - centro) @ t, t)
    reais = np.sort(np.linalg.norm(no_plano[lados[:, 0]] - no_plano[lados[:, 1]], axis=1))
    assert np.allclose(np.sort([math.dist(a, b) for a, b in desenhados]), reais, rtol=0.0, atol=1e-12)
    circulo, = (p for p in des.pecas if isinstance(p, Circulo))
    assert circulo.raio == tubo.raios[k] and circulo.centro == (0.0, 0.0)
    assert des.notas == ["des.nota.cfd_malha_secao", "des.nota.cfd_malha_prevista"]
    legenda = {x.chave: x.valor for x in des.legenda}
    assert legenda["des.leg.cfd.celulas"] == malha.n_celulas and legenda["des.leg.cfd.volta"] == volta
    assert legenda["des.leg.cfd.h1"] == malha.celula.h1 * 1e3 and legenda["des.leg.cfd.ao_longo"] == malha.n_ao_longo
    # onde o diâmetro muda, o y⁺ do lugar mais estreito também
    varia = malha.celula.d_minimo < malha.celula.d
    assert legenda["des.leg.cfd.y_mais"] == malha.celula.y_mais
    assert legenda.get("des.leg.cfd.y_mais_estreito") == (malha.celula.y_mais_no_estreito if varia else None)


@pytest.mark.parametrize("nome, chave", [("curva", "des.cfd.extradorso"), ("te", "des.cfd.ramal"), ("te_45", "des.cfd.ramal"),
                                         ("curva_te", "des.cfd.extradorso")])
def test_o_lado_que_a_secao_diz(nome, chave):
    """O extradorso é o lado mais longe do centro da curva, e o ramal, o de onde sai o outro tubo, no papel de quem olha para
    jusante com a vertical para cima."""
    res = caso(nome)
    malha = res.malha
    i, k = jm.estacao_do_meio(malha)
    tubo = malha.tubos[i]
    centro, t, _e1, _e2 = (np.array(v) for v in tubo.varredura.em(float(tubo.estacoes[k])))
    if chave == "des.cfd.ramal":
        te = jm.te_do_alvo(malha)
        lado = np.array(malha.tubos[te.sai].varredura.linha.tangente(0.0))                 # para onde o ramal vai
    else:                                                                                   # contra a curvatura, medida nas tangentes
        s, h = float(tubo.estacoes[k]), 1.0e-4
        linha = tubo.varredura.linha
        lado = np.array(linha.tangente(s - h)) - np.array(linha.tangente(s + h))
    lado = lado - (lado @ t) * t
    lado /= np.linalg.norm(lado)
    cima = np.array((0.0, 0.0, 1.0)) - t[2] * t
    cima /= np.linalg.norm(cima)
    rotulo, = (p for p in desenhar_secao(res).pecas if isinstance(p, Rotulo))
    longe = tubo.raios[k] * (1.0 + 2.0 * FOLGA_TEXTO)
    assert rotulo.chave == chave
    assert rotulo.ponto == pytest.approx((longe * lado @ np.cross(t, cima), longe * lado @ cima), abs=1e-6)


# ---- o corte ------------------------------------------------------------------------------------------------------------------------
def _ponta(malha, n: int) -> tuple[np.ndarray, np.ndarray]:
    """(o ponto do eixo, a direção) da estação n da fila."""
    s = float(jm.estacoes_em_fila(malha)[n])
    linha = malha.dominio.linha
    return np.array(linha.ponto(s)), np.array(linha.tangente(s))


def _direcao(tubo, k: int) -> np.ndarray:
    return np.array(tubo.varredura.em(float(tubo.estacoes[k]))[1])


def _plano_do_alvo(malha) -> tuple[np.ndarray, np.ndarray]:
    """(o centro da estação do meio, a normal do plano do corte) pelas direções da linha de centro: as dos dois tubos do tê ou as das
    pontas do alvo; num alvo reto, a perpendicular à primeira direção da seção."""
    i, k = jm.estacao_do_meio(malha)
    tubo = malha.tubos[i]
    centro, t, e1, _e2 = (np.array(v) for v in tubo.varredura.em(float(tubo.estacoes[k])))
    te = jm.te_do_alvo(malha)
    if te is not None:
        normal = np.cross(_direcao(malha.tubos[te.chega], -1), _direcao(malha.tubos[te.sai], 0))
    else:
        normal = np.cross(_direcao(tubo, tubo.alvo0), _direcao(tubo, tubo.alvo1))
    tamanho = float(np.linalg.norm(normal))
    return centro, normal / tamanho if tamanho > 1e-9 else np.cross(t, e1)


@pytest.mark.parametrize("nome", ["curva", "te", "te_45", "te_120", "te_curva", "curva_te", "reducao", "solda_face", "solda_na_ponta",
                                  "tubo_reto", "riser"])
def test_o_corte_e_o_plano_da_malha(nome):
    """Os pontos do papel são os da malha que ficam no plano do corte, com as mesmas distâncias entre eles; as linhas não se
    repetem; e a parede do alvo tem o comprimento que ela tem na malha. Em te_curva, uma curva para fora do plano do tê, o corte acaba
    onde ela começa."""
    res = caso(nome)
    malha, des, d = res.malha, desenhar_corte(res), res.caso.d
    assert des.notas == ["des.nota.cfd_malha_corte", "des.nota.cfd_malha_prevista"]
    grupos = _grupos(des)
    segmentos = _segmentos(grupos["malha"])
    assert len(segmentos) == len(set(segmentos))
    papel = _sem_repetir(np.array([p for linhas in grupos.values() for linha in linhas for p in linha]))
    centro, normal = _plano_do_alvo(malha)
    # o pedaço esperado: até a margem dos dois lados, enquanto a direção da linha de centro fica no plano
    s = jm.estacoes_em_fila(malha)
    direcoes = np.concatenate([tubo.varredura.triedros(tubo.estacoes)[0 if i == 0 else 1:, 1]
                               for i, tubo in enumerate(malha.tubos[:malha.n_na_linha])])
    a, b = jm.do_alvo(malha)
    com_margem = jm.em_volta_do_alvo(malha, 10 ** 9, MARGEM_CORTE_D * d)
    inicio, fim = a, b
    while abs(direcoes[fim] @ normal) > 1e-6:                      # a parede-alvo do tê entra na curva
        fim -= 1
    while inicio > com_margem.a and abs(direcoes[inicio - 1] @ normal) < 1e-6:
        inicio -= 1
    while fim < com_margem.b and abs(direcoes[fim + 1] @ normal) < 1e-6:
        fim += 1
    assert inicio == com_margem.a and (fim < com_margem.b) == (nome == "te_curva")
    janela = jm.Janela(malha, inicio, fim)
    no_plano = []
    for tubo, x, y in [*((malha.tubos[n], x, y) for n, x, y in janela.trechos()),
                       *((malha.tubos[n], 0, malha.tubos[n].n_ao_longo) for n in janela.cegas())]:
        p = tubo.secoes(slice(x, y + 1)).reshape(-1, 3)
        no_plano.append(p[np.abs((p - centro) @ normal) < 1e-9 * d])
    reais = _sem_repetir(np.concatenate(no_plano))
    assert len(papel) == len(reais)
    # a mesma figura: a matriz de inércia em volta do meio e as distâncias a ele
    p, r = papel - papel.mean(axis=0), reais - reais.mean(axis=0)
    assert np.allclose(np.sort(np.linalg.norm(p, axis=1)), np.sort(np.linalg.norm(r, axis=1)), rtol=0.0, atol=3e-9)
    assert np.allclose(np.linalg.eigvalsh(p.T @ p), np.linalg.eigvalsh(r.T @ r)[1:], rtol=1e-7)
    # a parede do alvo: as duas geratrizes do plano, e o fundo num tê
    esperado = 0.0
    for tubo, x, y in [*((malha.tubos[n], x, y) for n, x, y in janela.trechos()),
                       *((malha.tubos[n], 0, malha.tubos[n].n_ao_longo) for n in janela.cegas())]:
        x, y = max(x, tubo.alvo0), min(y, tubo.alvo1)
        if y > x:
            fora = tubo.secoes(slice(x, y + 1), aneis=1)
            corte = np.abs((fora - centro) @ normal).max(axis=0) < 1e-9 * d
            assert corte.sum() == 2
            esperado += np.linalg.norm(np.diff(fora[:, corte], axis=0), axis=2).sum()
        if tubo.fundo_alvo:
            esperado += 2.0 * tubo.raios[-1]
    assert _comprimento(grupos["erosao"]) == pytest.approx(esperado, rel=1e-9)
    legenda = {x.chave: x.valor for x in des.legenda}
    assert legenda["des.leg.cfd.desenhado"] == pytest.approx(s[fim] - s[inicio], rel=1e-12)
    # as setas do escoamento: uma acaba no eixo da primeira estação e a outra sai do da última, nas direções da linha de centro; o papel
    # pode girar e espelhar a figura, e as distâncias e os ângulos entre elas não mudam
    (ca, ta), (cb, tb) = _ponta(malha, inicio), _ponta(malha, fim)
    chega, sai = (p for p in des.pecas if isinstance(p, Seta))
    da, db = np.subtract(chega.b, chega.a), np.subtract(sai.b, sai.a)
    entre = np.subtract(sai.a, chega.b)
    quanto = FRACAO_SETA * np.ptp(np.array([p for n in ("parede", "erosao") for x in grupos.get(n, ()) for p in x]), axis=0).max()
    assert np.linalg.norm(da) == pytest.approx(quanto) == np.linalg.norm(db)
    esperados = [np.linalg.norm(cb - ca), ta @ (cb - ca) * quanto, tb @ (cb - ca) * quanto, ta @ tb * quanto ** 2]
    assert [np.linalg.norm(entre), da @ entre, db @ entre, da @ db] == pytest.approx(esperados, rel=1e-9, abs=1e-12)


def test_o_corte_esticado():
    """Um riser que muda de plano no alvo: o papel leva o s e a distância ao eixo, e a nota diz isso."""
    res = caso("riser_fora_do_plano")
    malha, des = res.malha, desenhar_corte(res)
    assert des.notas == ["des.nota.cfd_malha_esticada", "des.nota.cfd_malha_prevista"]
    s, d = jm.estacoes_em_fila(malha), res.caso.d
    a, b = jm.do_alvo(malha)
    alvo = _grupos(des)["erosao"]
    assert len(alvo) == 2 and {round(y / (d / 2.0), 12) for linha in alvo for _x, y in linha} == {-1.0, 1.0}
    for linha in alvo:
        assert np.allclose([x for x, _y in linha], s[a:b + 1], rtol=0.0, atol=1e-12)
    assert _comprimento(alvo) == pytest.approx(2.0 * (malha.dominio.s1_alvo - malha.dominio.s0_alvo), rel=1e-12)
    chega, sai = (p for p in des.pecas if isinstance(p, Seta))
    pontas = [*chega.a, *chega.b, *sai.a, *sai.b]
    xs = [x for linhas in _grupos(des).values() for linha in linhas for x, _y in linha]
    quanto = FRACAO_SETA * (max(xs) - min(xs))
    assert pontas == pytest.approx([min(xs) - quanto, 0.0, min(xs), 0.0, max(xs), 0.0, max(xs) + quanto, 0.0], abs=1e-9)


# ---- a vista 3D ------------------------------------------------------------------------------------------------------------------
def _triangulos(grade: grade3d.Grade3D) -> tuple[np.ndarray, np.ndarray]:
    """(o centro, o vetor área) de cada um."""
    p = grade.vertices[grade.faces]
    return p.mean(axis=1), 0.5 * np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])


def _da_saida(malha) -> tuple[np.ndarray, np.ndarray]:
    faces = secao_malha.quadrilateros(malha.secao)
    return _triangulos(grade3d.de_quadrilateros(malha.tubos[malha.n_na_linha - 1].secoes(slice(-1, None))[0], faces, None))


@pytest.mark.parametrize("nome", ["curva", "te", "dois_tes", "reducao", "solda_face"])
def test_a_vista_3d_e_a_parede_da_malha(nome):
    """As faces da vista, com a seção de saída, fecham o volume da malha com as normais todas para fora; e as do alvo são as da
    parede-alvo."""
    res = caso(nome)
    malha, cena = res.malha, cena_malha(res)
    partes = [_triangulos(g) for g in cena.grades] + [_da_saida(malha)]
    centro = np.concatenate([c for c, _a in partes])
    area = np.concatenate([a for _c, a in partes])
    assert np.abs(area.sum(axis=0)).max() <= 1e-12 * np.linalg.norm(area, axis=1).sum()
    # o volume entre as faces planas de dois triângulos: o das células, a menos da flecha de cada quadrilátero torto
    assert float((centro * area).sum()) / 3.0 == pytest.approx(malha.volume(), rel=2e-3)
    paredes = sum(len(g.faces) for g in cena.grades[:-1]) // 2
    assert paredes == malha.n_faces_parede["parede"] + malha.n_faces_parede[PAREDE_ALVO]
    do_alvo = [g for g in cena.grades if g.item is not None]
    assert {g.item for g in do_alvo} == {res.alvo.item} and sum(len(g.faces) for g in do_alvo) // 2 == malha.n_faces_parede[PAREDE_ALVO]
    assert [r.chave for r in cena.rotulos][:2] == ["des.cfd.entrada", "des.cfd.saida"]
    assert [n for n, _p in cena.notas] == ["des3d.nota.cfd_malha", "des.nota.cfd_malha_prevista"]
    ponto, raio = cena.foco
    alvo = np.concatenate([g.vertices for g in do_alvo])
    assert np.linalg.norm(alvo - np.array(ponto), axis=1).max() < raio


def test_a_vista_3d_de_uma_malha_grande():
    """Só o que cabe em volta do alvo, com a nota que diz quanto: a entrada e a saída ficam fora, e sem o nome."""
    res = caso("curva")
    volta = res.malha.secao.n_volta
    cena = cena_malha(res, 20 * volta + 5)
    faces = sum(len(g.faces) for g in cena.grades[:-1]) // 2
    assert faces == 20 * volta and not [r for r in cena.rotulos if r.chave.startswith("des.cfd.")]
    nota = dict(cena.notas)["des3d.nota.cfd_malha_parte"]
    s = jm.estacoes_em_fila(res.malha)
    janela = jm.em_volta_do_alvo(res.malha, 20)
    assert dict(nota) == {"desenhado": pytest.approx(s[janela.b] - s[janela.a]), "total": res.dominio.linha.comprimento}


def test_uma_grade():
    """Um tubo de 3 anéis de 4 pontos: 8 quadriláteros, 16 triângulos, 12 + 8 lados, sem a diagonal, e as normais para fora."""
    volta = [(1.0, 0.0), (0.0, 1.0), (-1.0, 0.0), (0.0, -1.0)]
    aneis = np.array([[(x, y, z) for x, y in volta] for z in (0.0, 1.0, 3.0)])
    g = grade3d.tubo(aneis, 5)
    assert (g.vertices.shape, g.faces.shape, g.arestas.shape, g.item) == ((12, 3), (16, 3), (20, 2), 5)
    centro, area = _triangulos(g)
    assert np.all((centro[:, :2] * area[:, :2]).sum(axis=1) > 0.0)
    assert np.linalg.norm(area, axis=1).sum() == pytest.approx(4.0 * math.sqrt(2.0) * 3.0)
