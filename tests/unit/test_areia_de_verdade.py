"""A AREIA COM O SOLVER DE VERDADE (execucao/simular_areia.py), onde há um instalado: malhas pequenas, segundos cada uma. Uma partícula
pesada num gás leve anda em linha reta, e onde ela bate na curva e com que ângulo é geometria: isso prova a cadeia inteira, de onde cada uma
parte à face que o solver diz, com um processo e com vários. Sem o solver nesta máquina estas réguas não correm, e as de
test_execucao_areia.py, com o imitado, sim."""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from threading import Event

import numpy as np
import pytest

from core.cfd import aceleracao, dicionario, dominio, erosao_disco, escrita_areia, faces_parede, impactos, injecao_areia, ordem_celulas, superficie, trajetorias
from core.cfd.caso_areia import CasoAreia
from core.cfd.caso_cfd import CasoCFD
from core.cfd.caso_escoamento import CasoEscoamento
from core.cfd.caso_malha import CasoMalha
from core.cfd.dominio import ResultadoCFD
from core.cfd.injecao_areia import Partida
from core.cfd.malha_bloco import PAREDE, PAREDE_ALVO
from core.dnv import executor
from execucao import processadores, simular, simular_areia
from tests.malha_casos import AGUA, GAS
from tests.solver_imitado import instalacao_de_verdade

SOLVER = instalacao_de_verdade()
pytestmark = pytest.mark.skipif(SOLVER is None, reason="sem o solver nesta máquina")
DOIS = min(2, processadores.nucleos())
N = 2000                    # menos que o mínimo da tela: aqui se confere onde cada uma bate, e não a erosão
D, R = 0.1, 1.5             # o diâmetro [m] e o raio da curva [D]
# uma partícula de 2 mm num gás leve: o arrasto a pararia em 17 m, e o caminho dela tem menos de 1
LEVE = replace(GAS, componente="curva", d=D, r=R, rho_g=1.0, v_gs=60.0, d_p_um=2000.0)
CFD = CasoCFD(l_reciclo_d=1.0, l_montante_d=2.0, l_jusante_d=1.0,
              malha=CasoMalha(y_mais=300.0, crescimento=1.4, tamanho_alvo_d=0.1, tamanho_componentes_d=0.15, tamanho_tubo_d=0.25, margem_d=0.0),
              escoamento=CasoEscoamento(iteracoes=50),
              areia=CasoAreia(particulas=N, rodadas=1, espalhamento=0.0, turbulencia=False))


def _conta(**areia) -> ResultadoCFD:
    return dominio.calcular(replace(CFD, areia=replace(CFD.areia, **areia)), LEVE, executor.calcular(LEVE))


@pytest.fixture(scope="module")
def pasta(tmp_path_factory) -> Path:
    """A pasta com o escoamento, de poucas iterações: as partículas quase não o sentem."""
    caso = tmp_path_factory.mktemp("areia") / "caso"
    simular.simular(simular.Pedido(_conta(), DOIS, False, lambda _l: _conta()), SOLVER, caso, lambda _aviso: None, Event())
    return caso


def _lancar(pasta: Path, conta: ResultadoCFD, n: int) -> impactos.Impactos:
    fim = simular_areia.erodir(simular_areia.Pedido(conta, n, True), SOLVER, pasta, lambda _aviso: None, Event())
    assert fim.gravada.lancadas == N and fim.gravada.dentro <= N // 1000
    return impactos.ler(erosao_disco.choques(pasta, 1))


def _partida(pasta: Path, conta: ResultadoCFD) -> Partida:
    iteracao, = [p.name for p in pasta.iterdir() if p.name.isdigit() and p.name != "0"]
    lugares, parede = ordem_celulas.lugares(conta.malha), superficie.da_malha(conta.malha)
    contorno, dono = dicionario.ler_contorno(pasta / "constant/polyMesh/boundary"), dicionario.ler_rotulos(pasta / "constant/polyMesh/owner")
    do_solver = parede.do_solver(faces_parede.localizar(conta.malha, lugares, dono, contorno), contorno, len(dono))
    da_regiao = {r: do_solver[contorno[r]["startFace"]:][:contorno[r]["nFaces"]] for r in (PAREDE, PAREDE_ALVO)}
    visto = simular_areia.ler_fluido(conta, pasta / iteracao, lugares, parede, da_regiao)
    entrada = escrita_areia.velocidade_na_entrada(conta, visto.velocidade, lugares)
    return injecao_areia.partir(conta.malha, entrada, 1, N, LEVE.d_p_um * 1.0e-6, 0.0)


def _primeiros(i: impactos.Impactos) -> np.ndarray:
    return np.concatenate(([True], i.particula[1:] != i.particula[:-1]))


def _reta_na_curva(de: np.ndarray, ao_longo: np.ndarray) -> np.ndarray:
    """O lugar em que cada reta que parte de dentro do tubo sai dele. A curva começa na origem, com o eixo em +x, e vira para +y."""
    def fora(t: np.ndarray) -> np.ndarray:
        x, y, z = (de + t[:, None] * ao_longo).T
        do_eixo = np.where(x > 0.0, np.hypot(x, R * D - y) - R * D, y)
        return np.hypot(do_eixo, z) - D / 2.0
    antes, depois = np.zeros(len(de)), np.full(len(de), 1.0)
    for _ in range(60):                                  # a reta sai do tubo uma vez só: o caminho por fora da curva não volta a entrar
        meio = (antes + depois) / 2.0
        dentro = fora(meio) < 0.0
        antes, depois = np.where(dentro, meio, antes), np.where(dentro, depois, meio)
    return de + antes[:, None] * ao_longo


def test_o_primeiro_choque_e_onde_a_reta_encontra_a_curva(pasta):
    """O lugar, a face e o ângulo do choque são os da geometria, a menos do que o gás e o peso desviam e do que a face plana corta. As que
    passam rente à parede (uma em vinte) ficam de fora: nelas, um nada de desvio muda o lugar."""
    conta = _conta()
    i, p = _lancar(pasta, conta, 1), _partida(pasta, conta)
    k = np.flatnonzero(_primeiros(i))
    assert np.array_equal(i.particula[k], np.arange(1, N + 1)), "todas batem na curva, e nenhuma falta nem aparece duas vezes"
    ao_longo = p.velocidade / np.linalg.norm(p.velocidade, axis=1)[:, None]
    certo = _reta_na_curva(p.posicao, ao_longo)
    longe = np.linalg.norm(i.posicao[k] - certo, axis=1) / D
    # a normal exata: do eixo da curva ao lugar do choque
    x, y, z = certo.T
    r = np.hypot(x, R * D - y)
    assert x.min() > 0.0
    normal = np.stack([x / r * (r - R * D), -(R * D - y) / r * (r - R * D), z], axis=1) / (D / 2.0)
    seno = (normal * ao_longo).sum(axis=1)
    parede = superficie.da_malha(conta.malha)
    v = i.velocidade[k]
    medido = (v * parede.normais[i.face[k]]).sum(axis=1) / np.linalg.norm(v, axis=1)
    graus = np.degrees(np.arcsin(medido) - np.arcsin(seno))
    na_face = np.abs(((i.posicao - parede.centros[i.face]) * parede.normais[i.face]).sum(axis=1)) / D
    print("longe [D]", np.percentile(longe, [50, 95]), "ângulo [°]", np.degrees(np.arcsin(np.median(seno))), graus.mean(), np.percentile(np.abs(graus), [50, 95]))
    assert np.percentile(longe, 95) < 0.03 and np.median(longe) < 0.01 and na_face.max() < 1.0e-9
    assert abs(graus.mean()) < 0.5 and np.median(np.abs(graus)) < 1.5 and np.percentile(np.abs(graus), 95) < 5.0


def test_o_rebote(pasta):
    """A velocidade que o solver registra é a de antes do choque: a do choque seguinte da mesma partícula é a de depois do anterior, com as duas
    restituições das entradas."""
    conta = _conta(e_normal=0.6, e_paralela=0.9)
    i = _lancar(pasta, conta, 1)
    normal = superficie.da_malha(conta.malha).normais[i.face]
    contra = (i.velocidade * normal).sum(axis=1)
    assert contra.min() > 0.0, "nenhuma partícula bate saindo da parede"
    para_a_parede = contra[:, None] * normal
    depois = 0.9 * (i.velocidade - para_a_parede) - 0.6 * para_a_parede
    j = np.flatnonzero(~_primeiros(i))
    perto = (np.linalg.norm(i.posicao[j] - i.posicao[j - 1], axis=1) < D / 2.0) & (np.linalg.norm(i.velocidade[j], axis=1) > 20.0)
    j = j[perto]                                       # entre dois choques perto um do outro, o gás e o peso não mudam nada
    erro = np.linalg.norm(i.velocidade[j] - depois[j - 1], axis=1) / np.linalg.norm(depois[j - 1], axis=1)
    print(len(j), "pares de choques", np.percentile(erro, [50, 100]))
    assert len(j) > N and erro.max() < 0.01


def test_num_tubo_deitado_o_grao_segue_com_o_fluido(tmp_path):
    """O peso leva os grãos ao fundo, e eles seguem aos pulos com a velocidade que o fluido tem na altura do centro deles, a meio diâmetro da
    parede. Sem isso (core/cfd/fluido_do_grao.py), o grão no fundo via o fluido parado: metade dos choques vinha com menos de um sexto da
    velocidade média, e quase nenhum grão saía do tubo."""
    base = replace(GAS, componente="tubo_reto")
    conta = dominio.calcular(replace(CFD, l_reciclo_d=2.0, l_montante_d=20.0, areia=CasoAreia(particulas=N, rodadas=1)), base, executor.calcular(base))
    simular.simular(simular.Pedido(conta, DOIS, False, lambda _l: conta), SOLVER, tmp_path / "caso", lambda _aviso: None, Event())
    i = _lancar(tmp_path / "caso", conta, DOIS)
    s, _angulo = superficie.da_malha(conta.malha).lugares
    longe = s[i.face] > 10.0 * base.d
    velocidade = np.linalg.norm(i.velocidade[longe], axis=1) / base.v_gs
    print(longe.sum(), "choques depois de 10 D; velocidade / a média:", np.percentile(velocidade, [1, 10, 50, 90]), "por grão", len(i) / N)
    assert longe.sum() > N and np.percentile(velocidade, 1) > 0.4 and 0.6 < np.median(velocidade) < 1.0


@pytest.mark.skipif(DOIS < 2, reason="um núcleo só")
def test_em_paralelo_sao_os_mesmos_choques(pasta):
    """Cada processo numera as faces do pedaço dele, e a partícula passa de um a outro: os choques são os mesmos, na mesma ordem."""
    um, dois = (_lancar(pasta, _conta(), n) for n in (1, DOIS))
    assert np.array_equal(um.particula, dois.particula) and np.array_equal(um.face, dois.face)
    assert np.allclose(um.posicao, dois.posicao, rtol=0.0, atol=1.0e-9 * D) and np.allclose(um.velocidade, dois.velocidade, rtol=0.0, atol=1.0e-6)


def test_os_caminhos_passam_pelos_choques(pasta):
    """As trajetórias saem de outra corrida, com as primeiras partículas da mesma sequência: cada choque delas está no caminho desenhado, a menos
    do que ele se enxugou."""
    i, t = _lancar(pasta, _conta(), 1), trajetorias.ler(pasta / erosao_disco.PASTA / erosao_disco.TRAJETORIAS)
    longe = []
    for k in range(len(t)):
        pontos = t.pontos[t.de(k)]
        de, ate = pontos[:-1], np.diff(pontos, axis=0)
        for lugar in i.posicao[i.particula == k + 1]:
            parte = np.clip(((lugar - de) * ate).sum(axis=1) / np.maximum((ate ** 2).sum(axis=1), 1.0e-300), 0.0, 1.0)
            longe.append(np.linalg.norm(de + parte[:, None] * ate - lugar, axis=1).min() / D)
    print(len(t), "caminhos,", len(longe), "choques, o mais longe a", max(longe), "D")
    assert len(t) == trajetorias.QUANTAS and len(longe) > len(t) and max(longe) < 1.001 * trajetorias.TOLERANCIA_D


def test_numa_reducao_as_forcas_usam_a_aceleracao_do_programa(tmp_path, monkeypatch):
    """Em água, com a aceleração do fluido trocada por uma para cima, igual em todo lugar, de 200 vezes a da gravidade: os grãos, que o peso leva ao
    fundo, têm de ir para o alto (core/cfd/escrita_areia.py, os dois blocos que entregam o campo ao solver)."""
    base = replace(AGUA, componente="reducao", d2=0.05, alfa_reducao=30.0)
    conta = dominio.calcular(replace(CFD, areia=CasoAreia(particulas=N, rodadas=1, turbulencia=False)), base, executor.calcular(base))
    simular.simular(simular.Pedido(conta, DOIS, False, lambda _l: conta), SOLVER, tmp_path / "caso", lambda _aviso: None, Event())
    normais, do_programa = superficie.da_malha(conta.malha).normais, aceleracao.calcular
    para_cima = np.array([0.0, 0.0, 2.0e3])

    def trocada(*argumentos):
        certa = do_programa(*argumentos)
        return aceleracao.Aceleracao([np.broadcast_to(para_cima, a.shape).copy() for a in certa.celulas], np.broadcast_to(para_cima, certa.parede.shape).copy())

    lado = {}
    for nome in ("a do programa", "trocada"):
        if nome == "trocada":
            monkeypatch.setattr(aceleracao, "calcular", trocada)
        simular_areia.erodir(simular_areia.Pedido(conta, DOIS, True), SOLVER, tmp_path / "caso", lambda _aviso: None, Event())
        i = impactos.ler(erosao_disco.choques(tmp_path / "caso", 1))
        lado[nome] = float(normais[i.face][_primeiros(i), 2].mean())
    print(lado)
    assert lado["a do programa"] < 0.0 and lado["trocada"] > 0.5
