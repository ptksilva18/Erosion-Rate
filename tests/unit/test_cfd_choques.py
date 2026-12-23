"""OS CHOQUES E O QUE CADA UM TIRA (core/cfd/superficie.py, impactos.py, erosao_impacto.py): a parede como uma lista de faces, o arquivo do
solver, e a Eq. 3.1 choque a choque, com as contas refeitas à mão."""
from __future__ import annotations

import math
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from core.cfd import erosao_impacto, impactos, superficie
from core.cfd.dicionario import ErroFormato
from core.cfd.impactos import Impactos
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


# ---- o arquivo dos choques ---------------------------------------------------------------------------------------------------------------
CABECALHO = '# Time                    currentProc " (position0 position1 position2) facei origProc origId d (U0 U1 U2) age"\n'
DIAMETROS = np.array([2.8e-4, 3.1e-4, 2.5e-4])


def _arquivo(pasta: Path, nome: str, linhas: list[tuple], cabecalho: str = CABECALHO) -> Path:
    """`linhas`: (processo, posição, face, partícula, velocidade, idade)."""
    corpo = "".join(f"2.3e-03\t{processo} ({x!r} {y!r} {z!r}) {face} 0 {quem} {float(DIAMETROS[quem % 3])!r} ({u!r} {v!r} {w!r}) {idade!r}\n"
                    for processo, (x, y, z), face, quem, (u, v, w), idade in linhas)
    (pasta / nome).write_text(cabecalho + corpo, "ascii")
    return pasta / nome


LINHAS = [(0, (0.1, 0.2, 0.3), 11, 1, (1.0, 0.0, 0.0), 2.0), (0, (0.4, 0.5, 0.6), 13, 0, (0.0, 2.0, 0.0), 1.0),
          (0, (0.7, 0.8, 0.9), 12, 1, (0.0, 0.0, 3.0), 1.0)]
FACES = np.array([-1] * 10 + [0, 1, 2, 3])                # as quatro últimas da malha são da parede


def test_os_choques_de_um_processo(tmp_path):
    arquivos = [_arquivo(tmp_path, "parede.dat", LINHAS[:2]), _arquivo(tmp_path, "parede_alvo.dat", LINHAS[2:])]
    i = impactos.ler_do_solver(arquivos, FACES, None, 50_001, DIAMETROS)
    # a partícula e, em cada uma, a idade; o número dela é o termo da sequência
    assert i.particula.tolist() == [50_001, 50_002, 50_002] and i.face.tolist() == [3, 2, 1]
    assert i.posicao.tolist() == [[0.4, 0.5, 0.6], [0.7, 0.8, 0.9], [0.1, 0.2, 0.3]]
    assert i.velocidade.tolist() == [[0.0, 2.0, 0.0], [0.0, 0.0, 3.0], [1.0, 0.0, 0.0]]


def test_os_choques_de_varios_processos(tmp_path):
    """A face é a da parte de cada processo; o endereço dela traz a da malha inteira somada de um, com o sinal do lado."""
    linhas = [(0, (0.0, 0.0, 0.0), 1, 0, (1.0, 0.0, 0.0), 1.0), (1, (0.0, 0.0, 0.0), 0, 1, (1.0, 0.0, 0.0), 1.0),
              (1, (0.0, 0.0, 0.0), 2, 2, (1.0, 0.0, 0.0), 1.0)]
    enderecos = [np.array([5, 12]), np.array([-14, 3, 11])]
    i = impactos.ler_do_solver([_arquivo(tmp_path, "a.dat", linhas)], FACES, enderecos, 1, DIAMETROS)
    assert i.face.tolist() == [1, 3, 0]


def test_uma_parede_sem_choques(tmp_path):
    vazio = _arquivo(tmp_path, "a.dat", [], '# Time                    currentProc ""\n')
    i = impactos.ler_do_solver([vazio, _arquivo(tmp_path, "b.dat", LINHAS)], FACES, None, 1, DIAMETROS)
    assert len(i) == 3
    nada = impactos.ler_do_solver([vazio], FACES, None, 1, DIAMETROS)
    assert len(nada) == 0 and nada.vezes_antes(np.ones(4, dtype=bool)).tolist() == []


@pytest.mark.parametrize("mudar, processos, diz", [
    (lambda l: [(0, *l[0][1:3], 7, *l[0][4:])], None, "não lançou"),                    # uma partícula que não é da rodada
    (lambda l: [(0, l[0][1], 3, *l[0][3:])], None, "não é da parede"), (lambda l: [(0, l[0][1], 99, *l[0][3:])], None, "não é da parede"),
    (lambda l: [(0, l[0][1], 5, *l[0][3:])], [np.array([12])], "o processo não tem"),
    (lambda l: [(0, l[0][1], -1, *l[0][3:])], [np.array([12])], "o processo não tem"),
    (lambda l: [(3, l[0][1], 0, *l[0][3:])], [np.array([12])], "o processo não tem")],
    ids=["outra_particula", "face_de_dentro", "face_que_nao_ha", "face_de_outro_processo", "face_negativa", "processo_que_nao_ha"])
def test_choques_que_nao_sao_desta_rodada(tmp_path, mudar, processos, diz):
    with pytest.raises(ErroFormato, match=diz):
        impactos.ler_do_solver([_arquivo(tmp_path, "a.dat", mudar(LINHAS))], FACES, processos, 1, DIAMETROS)


def test_o_diametro_confere_quem_e_a_particula(tmp_path):
    with pytest.raises(ErroFormato, match="outro diâmetro"):
        impactos.ler_do_solver([_arquivo(tmp_path, "a.dat", LINHAS)], FACES, None, 1, DIAMETROS[::-1])


@pytest.mark.parametrize("texto, diz", [
    ("# Time currentProc d\n0 0 1\n", "outras colunas"), (CABECALHO + "1 0 (1 2 3) 4 0 1 2 (1 2 3)\n", "todas as colunas"),
    (CABECALHO + "1 0 (1 2 x) 4 0 1 2 (1 2 3) 5\n", "a.dat")])
def test_um_arquivo_estragado(tmp_path, texto, diz):
    (tmp_path / "a.dat").write_text(texto, "ascii")
    with pytest.raises(ErroFormato, match=diz):
        impactos.ler_do_solver([tmp_path / "a.dat"], FACES, None, 1, DIAMETROS)


def _sorteados(n: int, faces: int, semente: int = 5) -> Impactos:
    r = np.random.default_rng(semente)
    return Impactos(np.sort(r.integers(1, 40, n)), r.integers(0, faces, n), r.random((n, 3)), r.normal(size=(n, 3)))


def test_quantas_vezes_ja_bateu():
    i, quais = _sorteados(400, 10), np.array([True, False] * 5)
    contados = {}
    for k, vezes in enumerate(i.vezes_antes(quais).tolist()):
        assert vezes == contados.get(i.particula[k], 0)
        contados[i.particula[k]] = vezes + bool(quais[i.face[k]])


def test_os_choques_vao_e_voltam_do_disco(tmp_path):
    i = _sorteados(50, 7)
    impactos.gravar(tmp_path / "choques1.npz", i)
    lido = impactos.ler(tmp_path / "choques1.npz")
    juntos = impactos.juntar([lido, i])
    for campo in ("particula", "face", "posicao", "velocidade"):
        assert np.array_equal(getattr(lido, campo), getattr(i, campo)) and len(getattr(juntos, campo)) == 100
    bom = (tmp_path / "choques1.npz").read_bytes()
    for estragado in (bom[:len(bom) // 2], b"", b"outra coisa"):
        (tmp_path / "choques1.npz").write_bytes(estragado)
        with pytest.raises(ErroFormato, match="choques1.npz"):
            impactos.ler(tmp_path / "choques1.npz")
    np.savez(tmp_path / "torto.npz", particula=np.arange(3), face=np.arange(2), posicao=np.zeros((3, 3)), velocidade=np.zeros((3, 3)))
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
    parede, r = plano(1.0, 1), erosao_impacto.resposta(replace(GAS, material="aco_carbono"))
    assert (r.k, r.n, r.rho_t, r.ductilidade) == (2.0e-9, 2.6, 7800.0, Ductilidade.DUCTIL)
    u = np.array([[30.0 * math.cos(math.radians(30.0)), 0.0, -15.0]])
    i = Impactos(np.array([1]), np.array([0]), np.array([[0.5, 0.5, 0.0]]), u)
    c = erosao_impacto.calcular(i, parede, r, 10)
    s = 0.5
    f = 0.6 * (s + 7.2 * (s - s * s)) ** 0.6 * (1.0 - math.exp(-20.0 * math.radians(30.0)))
    assert c.velocidade[0] == pytest.approx(30.0, rel=TOL) and math.degrees(c.angulo[0]) == pytest.approx(30.0, rel=TOL)
    assert c.w[0] == pytest.approx(2.0e-9 * 30.0 ** 2.6 * f / 7800.0 / 10.0, rel=TOL)
    # numa parede de 1 m² a perda por kg de areia é w/A
    assert erosao_impacto.por_face(i, c, parede)[0] == pytest.approx(c.w[0], rel=TOL)


def test_os_choques_no_limite():
    """Parada, uma partícula não tira nada e não tem ângulo; e o arredondamento de um choque rasante não o põe do lado de dentro."""
    parede, r = plano(1.0, 2), erosao_impacto.resposta(GAS)
    v = np.array([[0.0, 0.0, 0.0], [30.0, 0.0, 1.0e-14], [0.0, 0.0, -30.0]])
    i = Impactos(np.arange(1, 4), np.array([0, 1, 2]), np.zeros((3, 3)), v)
    c = erosao_impacto.calcular(i, parede, r, 3)
    assert np.isfinite(c.w).all() and c.w[:2].tolist() == [0.0, 0.0] and c.angulo.tolist() == [0.0, 0.0, math.pi / 2.0]
    assert erosao_impacto.por_face(i, c, parede) == pytest.approx([0.0, 0.0, c.w[2] / 0.25, 0.0], rel=TOL)


def test_a_erosao_por_tonelada_nao_depende_de_quantas_partem():
    """As mesmas batidas de duas vezes mais partículas dão a metade: cada uma leva a metade da areia."""
    parede, i = plano(1.0, 4), _sorteados(200, 16)
    c = [erosao_impacto.calcular(i, parede, erosao_impacto.resposta(GAS), n) for n in (100, 200)]
    assert np.allclose(c[0].w, 2.0 * c[1].w, rtol=TOL)
    dobro = Impactos(np.concatenate([i.particula, i.particula + 100]), *(np.concatenate([x, x]) for x in (i.face, i.posicao, i.velocidade)))
    duas = erosao_impacto.por_face(dobro, erosao_impacto.calcular(dobro, parede, erosao_impacto.resposta(GAS), 200), parede)
    assert np.allclose(duas, erosao_impacto.por_face(i, c[0], parede), rtol=TOL)


def test_a_resposta_e_a_da_analise_de_baixo():
    """O material do usuário e o agente erosivo entram na Eq. 3.1 do CFD como na do programa."""
    dele = replace(GAS, material="usuario", mat_rho_t=8000.0, mat_k=3.0e-9, mat_n=2.4, mat_ductilidade="fragil")
    r = erosao_impacto.resposta(dele)
    assert (r.k, r.n, r.rho_t, r.ductilidade) == (3.0e-9, 2.4, 8000.0, Ductilidade.FRAGIL)
    with pytest.raises(ErroEntrada):
        erosao_impacto.resposta(replace(dele, mat_k=None))
