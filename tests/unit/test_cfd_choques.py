"""OS CHOQUES E O QUE CADA UM TIRA (core/cfd/superficie.py, impactos.py, erosao_impacto.py): a parede como uma lista de faces, a lista dos
choques, e a Eq. 3.1 choque a choque, com as contas refeitas à mão."""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pytest

from core.cfd import erosao_impacto, impactos, superficie
from core.cfd.dicionario import ErroFormato
from core.cfd.impactos import Chegadas, Impactos, Levados
from core.cfd.superficie import Superficie
from core.dnv import angulo
from core.dnv.avisos import ErroEntrada
from core.dnv.materiais import Ductilidade
from tests.malha_casos import D, GAS, caso

TOL = 1.0e-12


def plano(lado: float, n: int, z: float = 0.0) -> Superficie:
    """Uma parede plana quadrada em n × n faces, com o fluido por cima: a normal aponta para baixo. Sem malha, ela não sabe o s."""
    x = np.linspace(0.0, lado, n + 1)
    a, b = np.meshgrid(x, x, indexing="ij")
    p = np.stack([a, b, np.full_like(a, z)], axis=-1)
    cantos = np.stack([p[:-1, :-1], p[:-1, 1:], p[1:, 1:], p[1:, :-1]], axis=2).reshape(-1, 4, 3)
    return Superficie(None, cantos, np.ones(n * n, dtype=bool))


# ---- a parede -----------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("nome", ["tubo_reto", "curva", "te", "reducao", "solda_face", "te_reducao"])
def test_a_parede_em_faces(nome):
    """Uma normal unitária para fora do fluido em cada face, e a volta ao arranjo por tubo na mesma ordem."""
    malha = caso(nome).malha
    s = superficie.da_malha(malha)
    volta = malha.secao.n_volta
    cegos = [i for i, tubo in enumerate(malha.tubos) if tubo.cego]
    assert len(s) == sum(tubo.n_ao_longo for tubo in malha.tubos) * volta + len(cegos) * malha.secao.n_celulas
    assert np.allclose(np.linalg.norm(s.normais, axis=1), 1.0, rtol=TOL)
    # para fora: do meio da estação ao centro da face, no lado; e a favor da perna cega, no fundo dela
    i = 0
    for tubo in malha.tubos:
        eixo = np.repeat(tubo.varredura.triedros((tubo.estacoes[:-1] + tubo.estacoes[1:]) / 2.0)[:, 0], volta, axis=0)
        aqui = slice(i, i + len(eixo))
        assert (((s.centros[aqui] - eixo) * s.normais[aqui]).sum(axis=1) > 0.0).all()
        i = aqui.stop
    for c in cegos:
        aqui, tangente = slice(i, i + malha.secao.n_celulas), malha.tubos[c].varredura.triedros(malha.tubos[c].estacoes[-1:])[0, 1]
        assert ((s.normais[aqui] * tangente).sum(axis=1) > 0.999).all()
        i = aqui.stop
    numeros = np.arange(len(s))
    na = s.na_parede(numeros)
    assert np.array_equal(np.concatenate([*(lado.ravel() for lado in na.lados), *(na.fundos[c] for c in cegos)]), numeros)
    n = malha.n_faces_parede["parede_alvo"]
    assert s.no_alvo.sum() == n and 0 < n < len(s)
    assert s.na_perna_cega.sum() == sum(malha.tubos[c].n_ao_longo * volta + malha.secao.n_celulas for c in cegos)


def test_a_area_de_um_tubo_reto():
    """As faces fazem um polígono de n lados inscrito: 2·n·R·sen(π/n) no lugar de 2πR."""
    res = caso("tubo_reto")
    s, n = superficie.da_malha(res.malha), res.malha.secao.n_volta
    assert s.areas.sum() == pytest.approx(2.0 * n * (D / 2.0) * math.sin(math.pi / n) * res.dominio.linha.comprimento, rel=1.0e-3)


def test_onde_esta_cada_face_de_uma_curva():
    """O s é o da linha de centro, e o ângulo se conta do lado de fora da curva: a face a 0° é a mais longe do centro dela."""
    res = caso("curva")
    s = superficie.da_malha(res.malha)
    onde, volta = s.lugares
    linha, raio = res.dominio.linha, 1.75 * D
    eixo = np.array([linha.ponto(float(x)) for x in onde[::97]])
    braco = s.centros[::97] - eixo
    assert np.allclose(np.linalg.norm(braco, axis=1), D / 2.0, rtol=0.02)
    tangentes = np.array([linha.tangente(float(x)) for x in onde[::97]])
    assert np.abs((braco * tangentes).sum(axis=1)).max() < 1.0e-4 * D
    # o centro da curva: a origem da curva está a um raio dela, do lado do +y
    comeco = next(float(x) for x in np.linspace(0.0, linha.comprimento, 4001) if linha.tangente(float(x))[1] > 1.0e-9)
    centro = np.array(linha.ponto(comeco)) + np.array([0.0, raio, 0.0])
    na_curva = (onde > comeco + 0.2 * raio) & (onde < comeco + math.pi / 2.0 * raio * 0.9)
    longe = np.linalg.norm((s.centros - centro)[:, :2], axis=1)
    fora, dentro = na_curva & (np.abs(volta) < 0.2), na_curva & (np.abs(volta) > math.pi - 0.2)
    assert fora.any() and dentro.any()
    assert np.allclose(longe[fora], raio + D / 2.0, rtol=0.01) and np.allclose(longe[dentro], raio - D / 2.0, rtol=0.01)


def test_onde_esta_cada_face_de_uma_perna_cega():
    """Na perna cega o s segue a reta do tronco, a partir do nó do tê: o fundo dela fica a um comprimento dela depois do nó."""
    res = caso("te")
    s = superficie.da_malha(res.malha)
    onde, _volta = s.lugares
    cega = next(tubo for tubo in res.malha.tubos if tubo.cego)
    fundo = np.arange(len(s))[-res.malha.secao.n_celulas:]
    no = float(sum(res.malha.tubos[i].estacoes[-1] for i in range(res.malha.tes[0].chega + 1)))
    assert np.allclose(onde[fundo], no + float(cega.estacoes[-1]), rtol=1.0e-9)
    # o tronco corre em x: a distância entre duas faces dela é a diferença dos s
    na_cega = np.flatnonzero(s.na_perna_cega)
    assert np.allclose(s.centros[na_cega, 0] - s.centros[na_cega[0], 0], onde[na_cega] - onde[na_cega[0]], atol=1.0e-9)


# ---- a lista dos choques ----------------------------------------------------------------------------------------------------------------------------
def _sorteados(n: int, faces: int, semente: int = 5) -> Impactos:
    r = np.random.default_rng(semente)
    return Impactos(np.sort(r.integers(1, 40, n)), r.integers(0, faces, n), r.random((n, 3)), 50.0 * r.random(n), math.pi / 2.0 * r.random(n))


def test_os_de_cada_grao_ficam_em_seguida():
    """A conta leva muitos grãos juntos, e os choques deles saem misturados: arrumam-se por grão, e os de um ficam na ordem em que foram."""
    vieram = np.array([3, 1, 3, 2, 1, 3])
    i = Impactos(vieram, np.arange(6), np.arange(18.0).reshape(6, 3), 10.0 + np.arange(6), 0.1 * np.arange(6)).em_ordem()
    assert i.particula.tolist() == [1, 1, 2, 3, 3, 3] and i.face.tolist() == [1, 4, 3, 0, 2, 5]
    assert i.velocidade.tolist() == [11.0, 14.0, 13.0, 10.0, 12.0, 15.0] and np.array_equal(i.posicao[:, 0], 3.0 * i.face)
    assert np.array_equal(i.angulo, 0.1 * i.face)


def test_uma_lista_sem_choques():
    vazio = np.empty(0, dtype=np.int64)
    nada = Impactos(vazio, vazio, np.empty((0, 3)), np.empty(0), np.empty(0))
    assert len(nada.em_ordem()) == 0 and nada.vezes_antes(np.ones(4, dtype=bool)).tolist() == []


def test_quantas_vezes_ja_bateu():
    i, quais = _sorteados(400, 10), np.array([True, False] * 5)
    contados = {}
    for k, vezes in enumerate(i.vezes_antes(quais).tolist()):
        assert vezes == contados.get(i.particula[k], 0)
        contados[i.particula[k]] = vezes + bool(quais[i.face[k]])


def test_o_que_fica_de_uma_conta_vai_e_volta_do_disco(tmp_path):
    chegadas = Chegadas(np.arange(1, 31), np.random.default_rng(6).random((30, 3)), np.linspace(1.0, 9.0, 30))
    i = Levados(_sorteados(50, 7), chegadas)
    impactos.gravar(tmp_path / "choques1.npz", i)
    lido = impactos.ler(tmp_path / "choques1.npz")
    juntos = impactos.juntar([lido, i])
    for parte, campos, n in (("choques", ("particula", "face", "posicao", "velocidade", "angulo"), 50),
                             ("chegadas", ("particula", "posicao", "velocidade"), 30)):
        antes, depois, dos_dois = (getattr(x, parte) for x in (i, lido, juntos))
        for campo in campos:
            assert np.array_equal(getattr(depois, campo), getattr(antes, campo)) and len(getattr(dos_dois, campo)) == 2 * n == len(dos_dois)
    bom = (tmp_path / "choques1.npz").read_bytes()
    for estragado in (bom[:len(bom) // 2], b"", b"outra coisa"):
        (tmp_path / "choques1.npz").write_bytes(estragado)
        with pytest.raises(ErroFormato, match="choques1.npz"):
            impactos.ler(tmp_path / "choques1.npz")
    for tortos in (Levados(replace(i.choques, face=np.arange(2)), chegadas), Levados(i.choques, replace(chegadas, velocidade=np.zeros(29)))):
        impactos.gravar(tmp_path / "torto.npz", tortos)
        with pytest.raises(ErroFormato, match="tamanhos diferentes"):
            impactos.ler(tmp_path / "torto.npz")
    with pytest.raises(OSError):
        impactos.ler(tmp_path / "nenhum.npz")


# ---- o que cada um tira --------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("ductilidade", list(Ductilidade))
def test_a_curva_do_angulo_e_a_do_programa(ductilidade):
    alfa = np.radians(np.array([0.0, 0.01, 1.0, 7.5, 20.0, 38.0, 45.0, 60.0, 89.99, 90.0]))
    esperado = [angulo.f_alfa(float(a), ductilidade) for a in alfa]
    assert erosao_impacto.f_alfa(alfa, ductilidade) == pytest.approx(esperado, rel=TOL, abs=1.0e-15)


def test_um_choque_a_mao():
    """O aço carbono: K = 2.0e-9, n = 2.6, ρ_t = 7800. Uma de dez partículas, a 30 m/s e 30° com a parede: v = K·U^n·F(30°)/ρ_t e w = v/10."""
    r = erosao_impacto.resposta(replace(GAS, material="aco_carbono"))
    assert (r.k, r.n, r.rho_t, r.ductilidade) == (2.0e-9, 2.6, 7800.0, Ductilidade.DUCTIL)
    i = Impactos(np.array([1]), np.array([0]), np.array([[0.5, 0.5, 0.0]]), np.array([30.0]), np.array([math.radians(30.0)]))
    w = erosao_impacto.calcular(i, r, 10)
    s = 0.5
    f = 0.6 * (s + 7.2 * (s - s * s)) ** 0.6 * (1.0 - math.exp(-20.0 * math.radians(30.0)))
    assert w[0] == pytest.approx(2.0e-9 * 30.0 ** 2.6 * f / 7800.0 / 10.0, rel=TOL)
    # a perda por kg de areia na face é w/A
    assert erosao_impacto.por_face(i, w, plano(2.0, 1))[0] == pytest.approx(w[0] / 4.0, rel=TOL)


def test_os_choques_no_limite():
    """Parada ou de raspão, uma partícula não tira nada de um material dúctil."""
    parede, r = plano(1.0, 2), erosao_impacto.resposta(GAS)
    i = Impactos(np.arange(1, 4), np.array([0, 1, 2]), np.zeros((3, 3)), np.array([0.0, 30.0, 30.0]), np.array([0.5, 0.0, math.pi / 2.0]))
    w = erosao_impacto.calcular(i, r, 3)
    assert w[:2].tolist() == [0.0, 0.0] and w[2] > 0.0
    assert erosao_impacto.por_face(i, w, parede) == pytest.approx([0.0, 0.0, w[2] / 0.25, 0.0], rel=TOL)


def test_a_erosao_por_tonelada_nao_depende_de_quantas_partem():
    """As mesmas batidas de duas vezes mais partículas dão a metade: cada uma leva a metade da areia."""
    parede, i = plano(1.0, 4), _sorteados(200, 16)
    w = [erosao_impacto.calcular(i, erosao_impacto.resposta(GAS), n) for n in (100, 200)]
    assert np.allclose(w[0], 2.0 * w[1], rtol=TOL)
    dobro = Impactos(np.concatenate([i.particula, i.particula + 100]), *(np.concatenate([x, x]) for x in (i.face, i.posicao, i.velocidade, i.angulo)))
    duas = erosao_impacto.por_face(dobro, erosao_impacto.calcular(dobro, erosao_impacto.resposta(GAS), 200), parede)
    assert np.allclose(duas, erosao_impacto.por_face(i, w[0], parede), rtol=TOL)


def test_a_resposta_e_a_da_analise_de_baixo():
    """O material do usuário e o agente erosivo entram na Eq. 3.1 do CFD como na do programa."""
    dele = replace(GAS, material="usuario", mat_rho_t=8000.0, mat_k=3.0e-9, mat_n=2.4, mat_ductilidade="fragil")
    r = erosao_impacto.resposta(dele)
    assert (r.k, r.n, r.rho_t, r.ductilidade) == (3.0e-9, 2.4, 8000.0, Ductilidade.FRAGIL)
    with pytest.raises(ErroEntrada):
        erosao_impacto.resposta(replace(dele, mat_k=None))
