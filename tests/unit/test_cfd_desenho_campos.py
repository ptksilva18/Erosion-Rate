"""OS DESENHOS DO ESCOAMENTO (core/cfd/desenho_campos.py, core/cfd/cena_campos.py): cada cor do papel e da vista 3D contra as células e
as faces da malha que ela mostra, com campos que são contas do lugar de cada uma."""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pytest

from core.cfd import desenho_campos, plano_corte, secao_malha
from core.cfd import janela_malha as jm
from core.cfd.cena_campos import NOMES as NOMES_3D
from core.cfd.cena_campos import PRESSAO, TENSAO, Y_MAIS, cena_campo, da_parede
from core.cfd.cena_malha import cena_malha
from core.cfd.desenho_malha import no_papel_da_secao
from core.cfd.faces_parede import NaParede
from core.cfd.resultado_escoamento import CamposDaMalha
from core.geometria.exibicao import Exibicao
from core.geometria.primitivas import Circulo, EscalaCores, Mapa, Rotulo, Seta, Tracado
from tests import malha_util
from tests.malha_casos import caso

POR_CELULA = Exibicao(suave=False)
FACES = ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))


def _campos(malha) -> CamposDaMalha:
    """Cada célula e cada face com um número que não é o de nenhuma outra."""
    sorteio, s = np.random.default_rng(11), malha.secao

    def nas_celulas():
        return [sorteio.uniform(-50.0, 90.0, (tubo.n_ao_longo, s.n_celulas)) for tubo in malha.tubos]

    def na_parede():
        return NaParede([sorteio.uniform(1.0, 200.0, (tubo.n_ao_longo, s.n_volta)) for tubo in malha.tubos],
                        {i: sorteio.uniform(1.0, 200.0, s.n_celulas) for i, tubo in enumerate(malha.tubos) if tubo.cego})
    return CamposDaMalha(malha, 100, nas_celulas(), nas_celulas(), na_parede(), na_parede(), na_parede())


def _faces_do_plano(malha, valores: list[np.ndarray], centro: np.ndarray, eixos: np.ndarray) -> dict[tuple, tuple[float, tuple]]:
    """Pela topologia: as faces de célula que ficam no plano, pelo meio delas no papel → (a média das duas células encostadas nela,
    os quatro cantos)."""
    normal, pontos, celulas = np.cross(*eixos), malha.pontos(), malha_util.hexaedros(malha)
    todos = np.concatenate([v.reshape(-1) for v in valores])
    no_plano = np.abs((pontos - centro) @ normal) < 1e-9
    achadas: dict[tuple, list] = {}
    for face in FACES:
        cantos = celulas[:, face]
        quais = np.flatnonzero(no_plano[cantos].all(axis=1))
        for celula in quais.tolist():
            papel = (pontos[cantos[celula]] - centro) @ eixos.T
            achadas.setdefault(_chave(papel), []).append((float(todos[celula]), papel))
    assert all(len(x) == 2 for x in achadas.values()), "o plano do corte tem uma célula de cada lado"
    return {chave: (math.fsum(v for v, _p in x) / 2.0, x[0][1]) for chave, x in achadas.items()}


def _chave(papel: np.ndarray) -> tuple[int, int]:
    x, y = np.round(papel.mean(axis=0) * 1e8).astype(int)
    return int(x), int(y)


def _pecas(desenho, tipo) -> list:
    return [p for p in desenho.pecas if isinstance(p, tipo)]


@pytest.mark.parametrize("nome", ["curva", "te", "te_120", "te_curva", "reducao", "solda_face", "tubo_reto"])
@pytest.mark.parametrize("campo", [desenho_campos.VELOCIDADE, desenho_campos.PRESSAO])
def test_o_corte_mostra_a_media_das_duas_celulas(nome, campo):
    res = caso(nome)
    malha, campos = res.malha, _campos(res.malha)
    corte = plano_corte.do_corte(res)
    des = desenho_campos.desenhar_corte(res, campos, campo, POR_CELULA)
    mapa, = _pecas(des, Mapa)
    valores = campos.velocidade if campo == desenho_campos.VELOCIDADE else campos.pressao
    do_plano = _faces_do_plano(malha, valores, np.array(corte.centro), corte.eixos)
    assert corte.plano and len(mapa.quadrilateros) == len(mapa.valores) == len({_chave(q) for q in mapa.quadrilateros})
    for q, valor in zip(mapa.quadrilateros, mapa.valores):
        esperado, cantos = do_plano[_chave(q)]
        assert valor == pytest.approx(esperado, rel=1e-12)
        assert sorted(np.round(q * 1e8).astype(int).tolist()) == sorted(np.round(cantos * 1e8).astype(int).tolist())
    # são todas as do pedaço que o corte mostra
    janela = corte.janela
    ao_longo = sum(b - a for _i, a, b in janela.trechos()) + sum(malha.tubos[i].n_ao_longo for i in janela.cegas())
    assert len(mapa.valores) == ao_longo * (len(corte.diametro) - 1)
    # a escala, a legenda e a parede
    escala, = _pecas(des, EscalaCores)
    menor, maior = float(mapa.valores.min()), float(mapa.valores.max())
    assert escala.faixa == mapa.faixa and (mapa.faixa.minimo, mapa.faixa.maximo, mapa.faixa.logaritmica) == (menor, maior, False)
    assert (escala.chave, escala.unidade) == desenho_campos.NOMES[campo] and escala.b[0] > escala.a[0]
    assert escala.a[1] == escala.b[1] < mapa.quadrilateros[..., 1].min() and escala.a[1] - escala.espessura < escala.a[1]
    legenda = {x.chave: x.valor for x in des.legenda}
    assert legenda == {escala.chave + "_minima": menor, escala.chave + "_maxima": maior,
                       "des.leg.cfd.desenhado": pytest.approx(janela.comprimento(), rel=1e-12)}
    da_pressao = ["des.nota.cfd_pressao"] if campo == desenho_campos.PRESSAO else []
    assert des.notas == ["des.nota.cfd_campo_corte", *da_pressao, "des.nota.cfd_por_celula"]
    assert len(_pecas(des, Seta)) == 2 and "erosao" in {p.estilo for p in _pecas(des, Tracado)}
    # com as cores suaves, os mesmos quadriláteros e os mesmos valores no meio deles; na parede, a velocidade é zero
    suave = desenho_campos.desenhar_corte(res, campos, campo)
    com_nos, = _pecas(suave, Mapa)
    assert np.array_equal(com_nos.valores, mapa.valores) and np.array_equal(com_nos.quadrilateros, mapa.quadrilateros) and mapa.suave is None
    da_velocidade = campo == desenho_campos.VELOCIDADE
    assert suave.notas == ["des.nota.cfd_campo_corte", *da_pressao, "des.nota.cfd_suave_parede" if da_velocidade else "des.nota.cfd_suave"]
    assert (com_nos.faixa.minimo, com_nos.faixa.maximo) == ((min(menor, 0.0), max(maior, 0.0)) if da_velocidade else (menor, maior)) == com_nos.extremos()
    assert {x.chave: x.valor for x in suave.legenda}[escala.chave + "_minima"] == com_nos.faixa.minimo
    na_parede = _na_parede(com_nos, [linha for p in _pecas(suave, Tracado) for linha in p.linhas])
    assert len(na_parede) > 10 and (not da_velocidade or np.all(com_nos.suave.valores[na_parede] == 0.0))
    assert da_velocidade or np.all(com_nos.suave.valores[na_parede] != 0.0)


def _na_parede(mapa, linhas) -> list[int]:
    """Que pontos dos triângulos estão nas pontas dos traços da parede."""
    dos_tracos = {tuple(np.round(np.array(p) * 1e8).astype(int).tolist()) for linha in linhas for p in linha}
    return [i for i, p in enumerate(np.round(mapa.suave.pontos * 1e8).astype(int).tolist()) if tuple(p) in dos_tracos]


def test_o_corte_esticado_diz_que_o_e():
    """Num riser fora do plano, o papel leva a distância ao longo da linha: as cores são as mesmas contas."""
    res = caso("riser_fora_do_plano")
    des = desenho_campos.desenhar_corte(res, _campos(res.malha), desenho_campos.VELOCIDADE)
    corte = plano_corte.do_corte(res)
    assert not corte.plano and des.notas == ["des.nota.cfd_campo_esticado", "des.nota.cfd_suave_parede"]
    mapa, = _pecas(des, Mapa)
    (i, a, b, _fora), = corte.partes()
    assert len(mapa.valores) == (b - a) * (len(corte.diametro) - 1)
    raio = float(res.malha.tubos[i].raios[a])
    assert np.abs(mapa.quadrilateros[..., 1]).max() == pytest.approx(raio, rel=1e-6)


@pytest.mark.parametrize("nome", ["curva", "te", "reducao", "tubo_reto"])
def test_a_secao_mostra_a_media_das_duas_camadas(nome):
    res = caso(nome)
    malha, campos = res.malha, _campos(res.malha)
    des = desenho_campos.desenhar_secao(res, campos)
    mapa, = _pecas(des, Mapa)
    i, k = jm.estacao_do_meio(malha)
    tubo = malha.tubos[i]
    camadas = [campos.velocidade[i][n] for n in (k - 1, k) if 0 <= n < tubo.n_ao_longo]
    esperado = [math.fsum(camada[j] for camada in camadas) / len(camadas) for j in range(malha.secao.n_celulas)]
    assert np.allclose(mapa.valores, esperado, rtol=1e-12)
    papel, _direita, _cima = no_papel_da_secao(tubo, k)
    assert np.array_equal(mapa.quadrilateros, papel[secao_malha.quadrilateros(malha.secao)])
    circulo, = _pecas(des, Circulo)
    # os quadriláteros enchem a seção: a área deles é a do polígono da parede
    x, y = mapa.quadrilateros[..., 0], mapa.quadrilateros[..., 1]
    area = np.abs((x * np.roll(y, -1, axis=1) - y * np.roll(x, -1, axis=1)).sum(axis=1)).sum() / 2.0
    volta = malha.secao.n_volta
    if nome != "te":                                   # no tê a estação do meio vai inclinada, e o papel a mostra de frente ao tubo
        assert area == pytest.approx(volta / 2.0 * circulo.raio ** 2 * math.sin(2.0 * math.pi / volta), rel=1e-9)
    assert bool(_pecas(des, Rotulo)) == (nome in ("curva", "te"))
    assert des.notas == ["des.nota.cfd_malha_secao", "des.nota.cfd_campo_secao", "des.nota.cfd_suave_parede"]
    # em volta, a parede: a velocidade ali é zero, e só ali
    r = np.linalg.norm(mapa.suave.pontos, axis=1)
    assert np.all(mapa.suave.valores[r > circulo.raio * (1.0 - 1e-9)] == 0.0) or nome == "te"
    assert int((mapa.suave.valores == 0.0).sum()) == volta
    por_celula, = _pecas(desenho_campos.desenhar_secao(res, campos, POR_CELULA), Mapa)
    assert por_celula.suave is None and np.array_equal(por_celula.valores, mapa.valores)
    assert (por_celula.faixa.minimo, por_celula.faixa.maximo) == (float(mapa.valores.min()), float(mapa.valores.max()))


@pytest.mark.parametrize("campo", [TENSAO, PRESSAO, Y_MAIS])
@pytest.mark.parametrize("nome", ["curva", "te", "dois_tes", "reducao"])
def test_a_parede_em_3d(nome, campo):
    """Cada triângulo leva o valor da face dele: a soma de valor × área dos triângulos é a das faces, e os extremos são os da escala."""
    res = caso(nome)
    malha, campos = res.malha, _campos(res.malha)
    valores = {TENSAO: campos.tensao, PRESSAO: campos.pressao_parede, Y_MAIS: campos.y_mais}[campo]
    cena = cena_campo(res, campos, campo)
    por_lugar = {}
    for i, tubo in enumerate(malha.tubos):
        p = tubo.pontos_da_parede()
        meio = (p[:-1] + p[1:] + np.roll(p, -1, axis=1)[:-1] + np.roll(p, -1, axis=1)[1:]) / 4.0
        por_lugar.update(zip(map(_lugar, meio.reshape(-1, 3)), valores.lados[i].ravel().tolist()))
        if tubo.cego:
            fundo = tubo.secoes(slice(-1, None))[0][secao_malha.quadrilateros(malha.secao)].mean(axis=1)
            por_lugar.update(zip(map(_lugar, fundo), valores.fundos[i].tolist()))
    vistos = set()
    for g in cena.grades:
        n = len(g.faces) // 2
        assert len(g.valores) == 2 * n and len(g.arestas) == 0 and np.array_equal(g.valores[:n], g.valores[n:])
        for a, b, valor in zip(g.faces[:n], g.faces[n:], g.valores[:n].tolist()):
            cantos = g.vertices[sorted({*a.tolist(), *b.tolist()})]
            assert len(cantos) == 4
            vistos.add(_lugar(cantos.mean(axis=0)))
            assert por_lugar[_lugar(cantos.mean(axis=0))] == valor
    assert vistos == set(por_lugar) and len(vistos) == sum(malha.n_faces_parede[r] for r in ("parede", "parede_alvo"))
    todos = list(por_lugar.values())
    assert (cena.escala.faixa.minimo, cena.escala.faixa.maximo) == cena.escala.extremos == (min(todos), max(todos))
    assert (cena.escala.chave, cena.escala.unidade) == NOMES_3D[campo]
    da_malha = cena_malha(res)
    assert cena.foco == da_malha.foco and cena.rotulos == da_malha.rotulos
    da_pressao = ["des.nota.cfd_pressao"] if campo == PRESSAO else []
    assert [n for n, _p in cena.notas] == ["des3d.nota.cfd_campo", "des.nota.cfd_suave", *da_pressao]
    # as cores suaves não passam dos valores das faces, e o do meio de cada uma é o dela
    s = cena.superficie
    assert s.valores.min() >= min(todos) and s.valores.max() <= max(todos) and set(todos) <= set(s.valores.tolist())
    por_celula = cena_campo(res, campos, campo, Exibicao(suave=False, linhas=True))
    assert por_celula.superficie is None and all(len(g.arestas) for g in por_celula.grades)
    assert [n for n, _p in por_celula.notas] == ["des3d.nota.cfd_campo", "des.nota.cfd_por_celula", *da_pressao]
    assert all(np.array_equal(a.valores, b.valores) for a, b in zip(cena.grades, por_celula.grades))


def _lugar(p: np.ndarray) -> tuple[int, ...]:
    return tuple(np.round(p * 1e8).astype(int).tolist())


def test_a_parede_em_3d_de_uma_malha_grande():
    """Só a parte que cabe em volta do alvo, com a escala do que está à vista e a nota que diz quanto."""
    res = caso("curva")
    campos, volta = _campos(res.malha), res.malha.secao.n_volta
    cena = cena_campo(res, campos, TENSAO, maximo=20 * volta + 5)
    janela = jm.em_volta_do_alvo(res.malha, 20)
    (i, a, b), = janela.trechos()
    parte = campos.tensao.lados[i][a:b]
    assert cena.escala.extremos == (float(parte.min()), float(parte.max())) and parte.size == 20 * volta
    assert dict(cena.notas)["des3d.nota.cfd_malha_parte"]


def test_sem_y_mais_no_laminar():
    campos = replace(_campos(caso("tubo_reto").malha), y_mais=None)
    assert da_parede(campos, Y_MAIS) is None and da_parede(campos, TENSAO) is campos.tensao
