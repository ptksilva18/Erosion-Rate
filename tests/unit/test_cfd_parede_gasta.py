"""A PAREDE QUE A AREIA GASTA, na malha (core/cfd/molas.py, deformacao.py, profundidade.py, solido.py, meio_gasto.py): cada conta contra a solução
exata dela ou contra uma busca que olha tudo."""
from __future__ import annotations

import math

import numpy as np
import pytest

from core.cfd import deformacao, lancamento, meio_do_grao, meio_gasto, molas, profundidade, recuo, solido, superficie
from core.cfd.recuo import ParedeDeProjeto
from core.dnv.avisos import ErroEntrada
from tests import malha_casos, malha_util
from tests.malha_casos import HASTE, caso

MM = 1.0e-3
RECUO = 2.0 * MM


def _projeto(nome: str) -> ParedeDeProjeto:
    res = {"sonda": malha_casos.sonda, "choke": malha_casos.choke}[nome]() if nome in ("sonda", "choke") else caso(nome)
    return ParedeDeProjeto(res, superficie.da_malha(res.malha))


def _cova(p: ParedeDeProjeto, largura_d: float, face: int | None = None) -> np.ndarray:
    """(faces,): um sino de altura 1 em volta de uma face do alvo."""
    face = int(np.flatnonzero(p.parede.no_alvo)[len(np.flatnonzero(p.parede.no_alvo)) // 2]) if face is None else face
    longe = np.linalg.norm(p.parede.centros - p.parede.centros[face], axis=1) / (largura_d * p.res.caso.d)
    return np.exp(-longe ** 2)


# ---- as molas ------------------------------------------------------------------------------------------------------------------------------------------
def test_as_molas_de_uma_fila_andam_na_conta_exata():
    """Uma fila de pontos com as duas pontas presas: a força é a mesma em todas as molas, w·Δu = c, e com w = 1/l² cada Δu é na razão de l²."""
    x = np.cumsum([0.0, 1.0, 0.1, 3.0, 0.02, 0.5, 2.0])
    pontos, u, livres = np.stack([x, 0.0 * x, 0.0 * x], axis=1), np.zeros((7, 3)), np.ones(7, dtype=bool)
    u[-1], livres[[0, -1]] = (0.3, -0.2, 0.1), False
    a, b = molas.pares(np.stack([np.arange(6), np.arange(1, 7)], axis=1)[::-1], 7)
    certo = np.concatenate([[0.0], np.cumsum(np.diff(x) ** 2)]) / (np.diff(x) ** 2).sum()
    andou = molas.equilibrar(pontos, a, b, u, livres)
    assert np.allclose(andou, certo[:, None] * u[-1], rtol=0.0, atol=1.0e-9)
    # de outra partida, o mesmo lugar; e um ponto preso a um plano só anda nele, com o que já andava na normal
    outra = molas.equilibrar(pontos, a, b, u, livres, partida=np.full((7, 3), 0.7))
    assert np.allclose(outra, andou, rtol=0.0, atol=1.0e-9)
    plano, preso = np.zeros((7, 3)), u.copy()
    plano[3], preso[3] = (0.0, 1.0, 0.0), (0.0, 0.05, 0.0)
    andou = molas.equilibrar(pontos, a, b, preso, livres, plano)
    assert andou[3, 1] == 0.05 and np.allclose(andou[:, [0, 2]], certo[:, None] * u[-1][[0, 2]], rtol=0.0, atol=1.0e-9)


def test_cada_mola_conta_uma_vez():
    a, b = molas.pares(np.array([[[0, 1], [1, 2]], [[1, 0], [2, 3]]]), 4)
    assert list(zip(a.tolist(), b.tolist())) == [(0, 1), (1, 2), (2, 3)]


# ---- a parede ------------------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nome, maior", [("tubo_reto", 1.0e-12), ("curva", 0.003), ("reducao", 0.001), ("te", 0.02), ("sonda", 0.13)])
def test_um_recuo_igual_anda_igual_em_toda_a_parede(nome, maior):
    """Cada face anda o que se pediu, também dos dois lados de uma quina, a menos do que os pontos se ajeitam ao longo da parede; o que mais sai do
    pedido são as faces do ângulo agudo da ponta de uma haste."""
    p = _projeto(nome)
    x = deformacao.recuar(p.parede, p.beira, np.full(len(p.parede), RECUO))
    erro = np.abs(deformacao.andou(p.parede, p.dos_cantos, x) / RECUO - 1.0)
    print(nome, "maior erro", erro.max(), "faces com mais de 1 %", int((erro > 0.01).sum()), "de", len(erro))
    assert np.quantile(erro, 0.9) < 0.004 and erro.max() < maior
    na_boca = np.isin(p.beira.parede, p.beira.saida)
    assert na_boca.any() and np.abs(x[na_boca] @ deformacao.na_saida(p.res.malha)).max() < 1.0e-9 * RECUO + 1.0e-15


def test_uma_cova_estreita_perde_no_desenho_e_nao_na_profundidade():
    """Um sino que cabe em poucas faces: a malha mostra-o um pouco mais raso, e o que falta entra na profundidade."""
    p = _projeto("curva")
    pedido = RECUO * _cova(p, 0.2)
    pico = int(pedido.argmax())
    x = deformacao.recuar(p.parede, p.beira, pedido)
    mostrou = p.profundidade(x, np.zeros(len(p.parede)))
    com_o_que_falta = recuo.avancar(p, np.zeros_like(x), np.zeros(len(pedido)), pedido, 1.0).fundo
    print("na malha", mostrou[pico] / pedido[pico], "com o que falta", com_o_que_falta[pico] / pedido[pico])
    assert 0.85 < mostrou[pico] / pedido[pico] < 0.99
    assert np.abs(com_o_que_falta - pedido).max() < 0.005 * RECUO


def test_as_passadas_aproximam_o_fundo_sem_ondas(monkeypatch):
    """Sem passada nenhuma a cova sai mais rasa; com elas, os pontos nunca passam muito além do que se pediu."""
    p = _projeto("curva")
    pedido, erros = RECUO * _cova(p, 0.2), []
    for passadas in (0, 1, 2):
        monkeypatch.setattr(deformacao, "PASSADAS", passadas)
        x = deformacao.recuar(p.parede, p.beira, pedido)
        erros.append(abs(deformacao.andou(p.parede, p.dos_cantos, x)[pedido.argmax()] / RECUO - 1.0))
    print(erros, np.linalg.norm(x, axis=1).max() / RECUO)
    assert erros[0] > 1.5 * erros[1] and erros[1] > 1.2 * erros[2] and np.linalg.norm(x, axis=1).max() < 1.15 * RECUO


def test_a_parede_que_se_dobra_e_recusada():
    p = _projeto("curva")
    depois = p.gasta(np.zeros((len(p.beira.parede), 3)))
    deformacao.exigir_sem_dobras(p.parede, depois)
    dobrada = superficie.Superficie(p.parede.malha, p.parede.cantos.copy(), p.parede.no_alvo)
    dobrada.cantos[7] = dobrada.cantos[7][[0, 3, 2, 1]]
    with pytest.raises(ErroEntrada) as erro:
        deformacao.exigir_sem_dobras(p.parede, dobrada)
    assert erro.value.chave == "erro.cfd.parede_dobrada"


# ---- a malha inteira -------------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nome", ["curva", "te_curto", "sonda"])
def test_a_malha_segue_a_parede(nome):
    """A parede anda o pedido, a entrada não sai do lugar, a saída fica no plano dela, nenhuma célula vira do avesso, a topologia é a mesma, e o volume
    cresce o que a parede varreu."""
    p = _projeto(nome)
    malha, pedido = p.res.malha, RECUO * _cova(p, 0.5) * p.quanto
    x = deformacao.recuar(p.parede, p.beira, pedido)
    u = deformacao.mover(malha, p.beira, x)
    gasta = deformacao.deslocar(malha, u)
    assert np.array_equal(u[p.beira.parede], x) and not u[p.beira.entrada].any()
    assert np.abs(u[p.beira.saida] @ deformacao.na_saida(malha)).max() < 1.0e-12
    assert np.allclose(gasta.pontos(), malha.pontos() + u, rtol=0.0, atol=1.0e-15)
    assert gasta.impressao() != malha.impressao() and gasta.n_celulas == malha.n_celulas
    celulas = deformacao._celulas(malha)[0]
    antes, depois = (malha_util.medir(m.pontos(), celulas)["volumes"] for m in (malha, gasta))
    novo = superficie.da_malha(gasta)
    # a camada entre as duas paredes: em cada face, o que ela andou vezes a área do meio
    varrido = float((deformacao.andou(p.parede, p.dos_cantos, x) * (p.parede.areas + novo.areas) / 2.0).sum())
    cresceu = float((depois - antes).sum())
    print(nome, "volume", cresceu, "varrido", varrido, "menor célula", depois.min())
    assert depois.min() > 0.0 and cresceu == pytest.approx(varrido, rel=0.01)
    with pytest.raises(ValueError):
        deformacao.deslocar(gasta, u)                            # o recuo conta-se sempre do projeto


def test_as_molas_partem_do_que_ja_tinham_andado():
    """Com a partida da etapa de antes, o mesmo lugar."""
    p = _projeto("curva")
    x = deformacao.recuar(p.parede, p.beira, RECUO * _cova(p, 0.3))
    do_zero = deformacao.mover(p.res.malha, p.beira, x)
    metade = deformacao.mover(p.res.malha, p.beira, x / 2.0)
    assert np.allclose(metade, do_zero / 2.0, rtol=0.0, atol=1.0e-5 * RECUO)
    assert np.allclose(deformacao.mover(p.res.malha, p.beira, x, metade), do_zero, rtol=0.0, atol=1.0e-5 * RECUO)


def test_o_grao_anda_na_malha_gasta():
    """A de projeto mede-se como sempre; a gasta, com um corte que serve uma célula torcida."""
    p = _projeto("te_curto")
    malha, raio = p.res.malha, lancamento.maior_raio(p.res)
    assert type(meio_gasto.medir(malha, p.parede, raio)) is type(meio_do_grao.medir(malha, p.parede, raio))
    x = deformacao.recuar(p.parede, p.beira, RECUO * _cova(p, 0.3))
    gasta = deformacao.deslocar(malha, deformacao.mover(malha, p.beira, x))
    assert isinstance(meio_gasto.medir(gasta, superficie.da_malha(gasta), raio), meio_gasto.MedidasGastas)


# ---- quanto ela perdeu -----------------------------------------------------------------------------------------------------------------------------------
def test_a_distancia_a_um_triangulo():
    """Um ponto em cada região dele: a face, os três lados e os três cantos."""
    a, b, c = np.array([0.0, 0.0, 0.0]), np.array([4.0, 0.0, 0.0]), np.array([0.0, 3.0, 0.0])
    casos = {(1.0, 1.0, 2.0): 2.0, (2.0, -3.0, 4.0): 5.0, (-3.0, 1.0, 4.0): 5.0, (-3.0, -4.0, 0.0): 5.0, (7.0, -4.0, 0.0): 5.0, (-4.0, 6.0, 0.0): 5.0,
             # em frente ao meio da hipotenusa, a 1 dela e 1 acima
             (2.0 + 0.6, 1.5 + 0.8, 1.0): math.sqrt(2.0), (4.0, 0.0, 0.0): 0.0}
    x = np.array(list(casos))
    longe = profundidade.ao_triangulo(x, *(np.repeat(v[None], len(x), axis=0) for v in (a, b, c)))
    assert np.allclose(longe, list(casos.values()), rtol=1.0e-12, atol=1.0e-12)


@pytest.mark.parametrize("nome", ["curva", "te_curto"])
def test_a_profundidade_e_a_distancia_a_parede_de_projeto(nome):
    """Contra uma busca que olha todas as faces."""
    p, sorteio = _projeto(nome), np.random.default_rng(11)
    quais = sorteio.choice(len(p.parede), 60, replace=False)
    x = p.parede.centros[quais] + sorteio.uniform(-4.0, 4.0, (60, 3)) * MM
    andou = np.linalg.norm(x - p.parede.centros[quais], axis=1)
    andou[:3] = 0.0
    certo = np.full(60, np.inf)
    for i, j in ((1, 2), (2, 3)):
        c = p.parede.cantos
        for k in range(60):
            em_todas = profundidade.ao_triangulo(np.repeat(x[k][None], len(c), axis=0), c[:, 0], c[:, i], c[:, j])
            certo[k] = min(certo[k], em_todas.min())
    certo[:3] = 0.0
    assert np.array_equal(profundidade.medir(p.parede, x, andou), certo)


# ---- o metal entre duas paredes --------------------------------------------------------------------------------------------------------------------------
def test_o_metal_de_uma_haste_e_o_diametro_dela():
    """Em frente a uma face do lado está a do outro lado da haste, à distância de duas apótemas do polígono que a malha faz dela."""
    p = _projeto("sonda")
    da_frente = np.where(p.cercadas, p.havia, np.nan)
    do_lado = p.cercadas & np.isfinite(da_frente)
    print("faces com metal em frente:", int(do_lado.sum()), "de", int(p.cercadas.sum()), "espessuras", np.nanmin(da_frente), np.nanmax(da_frente[do_lado]))
    assert do_lado.sum() > 0.5 * p.cercadas.sum() and (~np.isfinite(p.havia[~p.cercadas])).all()
    assert 0.9 * HASTE < np.median(da_frente[do_lado]) <= HASTE
    # com o mesmo recuo dos dois lados, sobra o que havia menos os dois
    x = deformacao.recuar(p.parede, p.beira, np.where(p.cercadas, RECUO, 0.0))
    sobra = p.sobra(x, np.zeros(len(p.parede)), np.zeros(len(p.parede)))
    tirou = p.havia[do_lado] - sobra[do_lado]
    assert np.median(tirou) == pytest.approx(2.0 * RECUO, rel=0.01)
    # e o que a malha não mostra, de um lado e do outro, também se tira
    falta = np.where(p.cercadas, 0.1 * MM, 0.0)
    com_falta = p.sobra(x, np.zeros(len(p.parede)), falta)
    assert np.allclose(sobra[do_lado] - com_falta[do_lado], 0.2 * MM, rtol=1.0e-9)


def test_dois_lados_de_uma_quina_nao_se_furam():
    """A face da ponta da haste e a do lado dela encontram-se na beira, e nenhuma é a da frente da outra."""
    p = _projeto("sonda")
    frente = solido.procurar(p.parede, p.cercadas)
    assert (p.parede.normais[frente.faces] * p.parede.normais[frente.outra]).sum(axis=1).max() < -math.cos(deformacao.QUINA)
    assert np.allclose(frente.pesos.sum(axis=1), 1.0) and frente.pesos.min() > -1.0e-6
