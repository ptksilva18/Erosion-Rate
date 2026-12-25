"""A vista 3D de cada componente da análise de erosão (core/geometria/componente_3d.py): os vértices na superfície exata, a casca sem buraco e com a face
para fora do fluido, a parede exposta onde a conta a põe, e a caixa de escolha na aba Model."""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pytest

from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from core.geometria import componente_3d as c3
from core.geometria import desenho_componente
from core.geometria.componentes import reducao, solda

D = 0.1
CASOS = {
    "tubo_reto": Caso(componente="tubo_reto", d=D), "curva": Caso(componente="curva", d=D, r=1.5),
    "curva_apertada": Caso(componente="curva", d=D, r=0.4), "flexivel": Caso(componente="flexivel", d=D, mbr=0.7),
    "te_cego": Caso(componente="te_cego", d=D), "reducao": Caso(componente="reducao", d=D, d2=0.06, alfa_reducao=20.0),
    "reducao_90": Caso(componente="reducao", d=D, d2=0.06, alfa_reducao=90.0),
    "solda_face": Caso(componente="solda_face", d=D, alfa_solda=40.0, h_solda=0.004), "solda_sem_h": Caso(componente="solda_face", d=D, h_solda=0.0),
    "solda_jusante": Caso(componente="solda_jusante", d=D, h_solda=0.004), "jusante_sem_h": Caso(componente="solda_jusante", d=D, h_solda=0.0),
    "sonda": Caso(componente="sonda", d=D, alfa_sonda=35.0), "sonda_90": Caso(componente="sonda", d=D, alfa_sonda=90.0),
    "sonda_rasante": Caso(componente="sonda", d=D, alfa_sonda=2.0),
    "choke": Caso(componente="choke_galeria", d=0.08), "choke_linha_alta": Caso(componente="choke_galeria", d=D, h_galeria=0.05),
    "choke_sem_linha": Caso(componente="choke_galeria", d=0.3),
}


def _triangulos(cena, item: int | None = None) -> np.ndarray:
    return np.concatenate([g.vertices[g.faces] for g in cena.grades if item is None or g.item == item])


def _normais(t: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(o centro, a normal unitária) de cada triângulo."""
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    return t.mean(axis=1), n / np.linalg.norm(n, axis=1, keepdims=True)


def _soltas(t: np.ndarray) -> np.ndarray:
    """As pontas (k, 2, 3) das arestas que são de um triângulo só."""
    q = np.round(t / D * 1.0e7).astype(np.int64)
    _v, ids = np.unique(q.reshape(-1, 3), axis=0, return_inverse=True)
    ids, n = ids.reshape(-1, 3), int(ids.max()) + 1
    pares = np.concatenate([ids[:, [0, 1]], ids[:, [1, 2]], ids[:, [2, 0]]])
    pontas = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    chave = pares[:, 0] * n + pares[:, 1]
    assert len(np.unique(chave)) == len(chave)                             # duas faces vizinhas dão a volta no mesmo sentido
    return pontas[~np.isin(chave, pares[:, 1] * n + pares[:, 0])]


@pytest.mark.parametrize("nome", CASOS)
def test_todo_componente_tem_vista_3d(nome):
    cena = c3.cena_componente(CASOS[nome])
    assert cena.tipo == "componente" and cena.por_dentro and cena.eixos is not None
    assert any(g.item == c3.EXPOSTA for g in cena.grades) or cena.marcas[0].item == c3.EXPOSTA
    for g in cena.grades:
        assert np.isfinite(g.vertices).all() and len(g.faces) and not len(g.arestas)
    t = _triangulos(cena)
    assert np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1).min() > 0.0


@pytest.mark.parametrize("nome", [n for n in CASOS if not n.startswith(("sonda", "choke", "curva_apertada"))])
def test_a_casca_so_abre_na_entrada_e_na_saida(nome):
    """As arestas soltas são os dois anéis das pontas do tubo, cada uma na distância exata do eixo dele."""
    soltas = _soltas(_triangulos(c3.cena_componente(CASOS[nome])))
    assert len(soltas) == 2 * c3.LADOS


def test_a_casca_do_choke_so_abre_na_linha():
    soltas = _soltas(_triangulos(c3.cena_componente(CASOS["choke"])))
    na_entrada = np.isclose(soltas[..., 0], -0.12 - 2.0 * 0.08).all(axis=1)
    assert na_entrada.sum() == c3.LADOS
    # as outras: dos dois lados da boca, a parede do corpo encontra a mesma reta cortada em duas, sem buraco
    x, y = soltas[~na_entrada][..., 0], soltas[~na_entrada][..., 1]
    assert np.allclose(np.abs(y), 0.04) and np.allclose(np.hypot(x, y), 0.12) and (~na_entrada).sum() == 6


def test_os_vertices_da_curva_estao_no_toro():
    cena = c3.cena_componente(CASOS["curva"])
    v = np.unique(cena.grades[0].vertices, axis=0)
    no_arco = (v[:, 0] > 1.0e-9) & (v[:, 1] < -1.0e-9)
    a = v[no_arco]
    assert len(a) > 30 * c3.LADOS
    assert np.allclose(np.hypot(np.hypot(a[:, 0], a[:, 1]) - 1.5 * D, a[:, 2]), D / 2.0, rtol=1.0e-12)
    reto = v[v[:, 0] <= 0.0]
    assert np.allclose(np.hypot(reto[:, 1] + 1.5 * D, reto[:, 2]), D / 2.0, rtol=1.0e-12)


def test_o_impacto_da_curva_e_o_do_desenho_cotado():
    caso = CASOS["curva"]
    (marca,), alfa = c3.cena_componente(caso).marcas, math.atan(1.0 / math.sqrt(2.0 * 1.5))
    assert np.allclose(marca.ponto, (2.0 * D * math.sin(alfa), -2.0 * D * math.cos(alfa), 0.0), rtol=1.0e-12)
    no_papel = [p for p in desenho_componente.desenhar(caso).pecas if type(p).__name__ == "Marca"]
    assert no_papel[0].ponto == marca.ponto[:2]


def test_numa_curva_mais_fechada_que_o_raio_do_tubo_a_parede_de_dentro_nao_passa_do_centro():
    v = _triangulos(c3.cena_componente(CASOS["curva_apertada"])).reshape(-1, 3)
    assert not ((v[:, 0] < -1.0e-9) & (v[:, 1] > 1.0e-9)).any()
    no_arco = v[(v[:, 0] > 1.0e-9) & (v[:, 1] < -1.0e-9)]
    assert np.allclose(np.hypot(np.hypot(no_arco[:, 0], no_arco[:, 1]) - 0.4 * D, no_arco[:, 2]), D / 2.0, rtol=1.0e-9)


def test_o_te_cego_sao_dois_cilindros_que_se_cortam():
    cena, r = c3.cena_componente(CASOS["te_cego"]), D / 2.0
    tronco, fundo, ramal = (g.vertices for g in cena.grades)
    assert np.allclose(np.hypot(tronco[:, 1], tronco[:, 2]), r) and np.allclose(np.hypot(ramal[:, 0], ramal[:, 2]), r)
    centro, _n = _normais(_triangulos(cena))
    # nenhuma face de um cilindro dentro do outro: um ponto do tronco no ramal teria y > 0 e x² + z² < r²
    do_tronco = centro[:len(cena.grades[0].faces)]
    dentro = (do_tronco[:, 1] > 0.0) & (np.hypot(do_tronco[:, 0], do_tronco[:, 2]) < 0.98 * r)
    assert not dentro.any()
    assert cena.grades[1].item == c3.EXPOSTA and np.allclose(fundo[:, 0], r + D)       # a parede cega, 1 D depois da boca


@pytest.mark.parametrize("nome", ["reducao", "reducao_90"])
def test_o_cone_da_reducao(nome):
    caso = CASOS[nome]
    cone, = (g.vertices for g in c3.cena_componente(caso).grades if g.item == c3.EXPOSTA)
    comprimento = reducao.comprimento_cone(caso.d, caso.d2, caso.alfa_reducao)
    assert np.allclose(cone[:c3.LADOS, 0], 0.0) and np.allclose(cone[c3.LADOS:, 0], comprimento)
    assert np.allclose(np.hypot(cone[:, 1], cone[:, 2]).reshape(2, -1), [[caso.d / 2.0], [caso.d2 / 2.0]])


def test_o_flanco_da_solda_faz_o_angulo_da_analise_com_o_escoamento():
    flanco, = (g.vertices.reshape(2, c3.LADOS, 3) for g in c3.cena_componente(CASOS["solda_face"]).grades if g.item == c3.EXPOSTA)
    raios = np.hypot(flanco[..., 1], flanco[..., 2])
    assert np.allclose(raios, [[D / 2.0], [D / 2.0 - 0.004]])
    assert np.allclose((raios[0] - raios[1]) / (flanco[1, :, 0] - flanco[0, :, 0]), math.tan(math.radians(40.0)), rtol=1.0e-9)


def test_a_jusante_da_solda_a_exposta_e_a_parede_depois_do_cordao():
    caso = CASOS["solda_jusante"]
    v = _triangulos(c3.cena_componente(caso), c3.EXPOSTA).reshape(-1, 3)
    fim = solda.perfil_do_cordao(0.0, 0.0, 0.004, math.pi / 4.0, math.pi / 4.0)[-1][0]
    assert np.allclose(np.hypot(v[:, 1], v[:, 2]), D / 2.0)
    assert v[:, 0].min() == pytest.approx(fim) and v[:, 0].max() == pytest.approx(fim + 3.0 * 0.004)


@pytest.mark.parametrize("nome", ["sonda", "sonda_90", "sonda_rasante"])
def test_a_face_da_sonda_tem_o_angulo_da_analise_e_nao_sai_do_tubo(nome):
    caso = CASOS[nome]
    cena, alfa = c3.cena_componente(caso), math.radians(caso.alfa_sonda)
    _c, n = _normais(_triangulos(cena, c3.EXPOSTA))
    assert np.allclose(n, (math.sin(alfa), -math.cos(alfa), 0.0), atol=1.0e-9)
    v = np.concatenate([_triangulos(cena, item).reshape(-1, 3) for item in (c3.EXPOSTA, c3.PECA)])
    assert np.hypot(v[:, 1], v[:, 2]).max() <= D / 2.0 * (1.0 + 1.0e-12)


def test_a_normal_das_paredes_sai_do_fluido():
    """Do tubo reto, da redução, do tê e do choke: do lado de onde a normal vem está o fluido."""
    centro, n = _normais(_triangulos(c3.cena_componente(CASOS["tubo_reto"])))
    assert ((centro * n)[:, 1:].sum(axis=1) > 0.0).all()
    cena = c3.cena_componente(CASOS["choke"])
    corpo, gaiola = (_normais(_triangulos(cena, item)) for item in (c3.EXPOSTA, c3.PECA))
    assert ((corpo[0] * corpo[1])[:, :2].sum(axis=1) > 0.0).all() and ((gaiola[0] * gaiola[1])[:, :2].sum(axis=1) < 0.0).all()


def test_o_choke_tem_as_medidas_da_galeria():
    caso = CASOS["choke"]
    cena = c3.cena_componente(caso)
    corpo, gaiola = (_triangulos(cena, item).reshape(-1, 3) for item in (c3.EXPOSTA, c3.PECA))
    assert np.allclose(np.hypot(corpo[:, 0], corpo[:, 1]), 0.12) and np.allclose(np.hypot(gaiola[:, 0], gaiola[:, 1]), 0.1)
    assert corpo[:, 2].min() == -0.05 and corpo[:, 2].max() == 0.05 == gaiola[:, 2].max()
    # o corpo não tapa a boca da linha
    centro, _n = _normais(_triangulos(cena, c3.EXPOSTA))
    assert not ((centro[:, 0] < 0.0) & (np.hypot(centro[:, 1], centro[:, 2]) < 0.97 * caso.d / 2.0)).any()


def test_as_entradas_impossiveis_param_como_no_desenho_cotado():
    for caso in (replace(CASOS["reducao"], d2=0.2), replace(CASOS["sonda"], alfa_sonda=0.0), replace(CASOS["tubo_reto"], d=0.0)):
        with pytest.raises(ErroEntrada) as no_papel:
            desenho_componente.desenhar(caso)
        with pytest.raises(ErroEntrada) as em_3d:
            c3.cena_componente(caso)
        assert em_3d.value.chave == no_papel.value.chave


@pytest.mark.parametrize("lingua", ["pt", "en", "es"])
def test_a_caixa_da_aba_model(qapp, lingua):
    from gui.desenhos.vista_modelo import CORES_COMPONENTE, VistaModelo
    from idiomas import Tradutor

    t = Tradutor(lingua, 3)
    vista = VistaModelo(t)
    for caso in CASOS.values():
        vista.escolhas["componente"] = "cotado"
        vista.mostrar(caso)
        caixa = vista.escolha_desenho
        assert [caixa.itemData(i) for i in range(caixa.count())] == ["cotado", "vista3d"] and not vista.em_3d()
        linhas = vista.legenda.rowCount()
        caixa.setCurrentIndex(1)                                            # o gesto do usuário
        assert vista.em_3d() and vista.cena3d.tipo == "componente" and vista.cores == CORES_COMPONENTE and vista.legenda.rowCount() == linhas
        assert vista.titulo.text() == t("ui.des.titulo_componente_3d", componente=t("componente." + caso.componente))
        textos = [texto for _p, texto in vista.vista3d.dados.textos] + vista.notas.text().splitlines()
        assert not any("{" in x or x.startswith(("des", "ui.")) for x in textos)
        caixa.setCurrentIndex(0)
        assert not vista.em_3d() and vista.titulo.text() == t("ui.des.titulo", componente=t("componente." + caso.componente))
    # sem componente a caixa não aparece, e a escolha fica lembrada
    vista.escolhas["componente"] = "vista3d"
    vista.mostrar(None)
    assert not vista.em_3d() and vista.escolha_desenho.count() == 0
    vista.mostrar(CASOS["curva"])
    assert vista.em_3d()
    vista.mostrar(replace(CASOS["reducao"], d2=0.2))
    assert not vista.em_3d() and vista.escolha_desenho.count() == 0 and not vista.botao_exportar.isEnabled()
