"""O ESTUDO DE MALHA e OS CAMINHOS (core/cfd/estudo_malha.py, trajetorias.py): as malhas mais grossas que se pedem, a conta de Roache contra
o exemplo publicado, quando ela não vale, e as linhas do desenho."""
from __future__ import annotations

import math
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from core.cfd import dicionario, dominio, estudo_malha, trajetorias
from core.cfd.caso_areia import CasoAreia
from core.cfd.caso_cfd import CasoCFD
from core.cfd.caso_malha import CasoMalha
from core.cfd.dicionario import ErroFormato
from core.cfd.estudo_malha import EstudoMalha, Nivel
from core.cfd.injecao_areia import Partida
from core.cfd.trajetorias import Trajetorias
from core.dnv import executor
from core.dnv.avisos import ErroEntrada
from tests.areia_imitada import gravar_enderecos, gravar_nuvem
from tests.malha_casos import caso

TOL = 1.0e-12


# ---- as malhas ------------------------------------------------------------------------------------------------------------------------------
def test_as_malhas_mais_grossas():
    """Cada uma 1.5 vezes mais grossa que a anterior, em tudo; o crescimento das camadas é o das mesmas alturas vistas de 1.5 em 1.5."""
    m = CasoMalha(y_mais=50.0, crescimento=1.2, tamanho_alvo_d=0.05, tamanho_componentes_d=0.08, tamanho_tubo_d=0.2)
    base = CasoCFD(malha=m)
    assert estudo_malha.entradas(base, 0) == base
    for nivel in (1, 2):
        g = estudo_malha.entradas(base, nivel).malha
        r = 1.5 ** nivel
        assert (g.y_mais, g.tamanho_alvo_d, g.tamanho_componentes_d, g.tamanho_tubo_d) == pytest.approx((50.0 * r, 0.05 * r, 0.08 * r, 0.2 * r), rel=TOL)
        assert g.crescimento == pytest.approx(1.2 ** r, rel=TOL) and g.h1_um is None and g.margem_d == m.margem_d
    # o resto da análise não muda, nem a areia: só a malha
    assert replace(estudo_malha.entradas(base, 2), malha=m) == base


def test_a_primeira_celula_muda_a_parte():
    """Com as duas razões diferentes a primeira célula varre outra faixa: com `razao_malha` = 1, só ela muda."""
    base = CasoCFD(malha=CasoMalha(h1_um=100.0, camadas=9), areia=CasoAreia(razao_malha=1.0, razao_primeira=3.0))
    g = estudo_malha.entradas(base, 2).malha
    assert g == replace(base.malha, h1_um=pytest.approx(900.0, rel=TOL)) and not estudo_malha.semelhantes(base)
    grossa = estudo_malha.entradas(replace(base, areia=CasoAreia()), 1).malha
    assert (grossa.camadas, grossa.h1_um) == (6, pytest.approx(150.0, rel=TOL))
    assert estudo_malha.semelhantes(CasoCFD()) and not estudo_malha.semelhantes(replace(base, areia=CasoAreia())), "camadas contadas à mão"


def test_a_impressao_do_estudo():
    """Os choques, a medida e as duas razões; o que mais houver nas entradas já está nas duas primeiras."""
    base = CasoCFD()
    outras = [("a", "b", replace(base, areia=CasoAreia(razao_malha=2.0))), ("a", "b", replace(base, areia=CasoAreia(razao_primeira=2.0))),
              ("c", "b", base), ("a", "c", base)]
    todas = [estudo_malha.impressao("a", "b", base), *(estudo_malha.impressao(*o) for o in outras)]
    assert len(set(todas)) == 5 and estudo_malha.impressao("a", "b", replace(base, areia=CasoAreia(rodadas=9))) == todas[0]


def test_uma_malha_que_nao_cabe_nos_limites_se_recusa():
    base = CasoCFD(malha=CasoMalha(tamanho_tubo_d=2.0), areia=CasoAreia(razao_malha=3.0))
    with pytest.raises(ErroEntrada):
        estudo_malha.entradas(base, 2)


def test_as_tres_malhas_de_uma_curva_sao_a_mesma_com_outro_passo():
    """As células caem perto de 1.5³ de cada uma para a outra, e a primeira cresce 1.5 vezes."""
    res = caso("curva_y50")
    contas = [res] + [dominio.calcular(estudo_malha.entradas(res.entradas, n), res.caso, executor.calcular(res.caso)) for n in (1, 2)]
    celulas, h1 = [c.malha.n_celulas for c in contas], [c.malha.secao.h1 for c in contas]
    assert all(2.2 < a / b < 4.6 for a, b in zip(celulas, celulas[1:])), celulas
    assert all(b / a == pytest.approx(1.5, rel=0.02) for a, b in zip(h1, h1[1:]))


# ---- a conta de Roache ------------------------------------------------------------------------------------------------------------------------
def _niveis(picos: tuple[float, ...], celulas: tuple[int, ...], erro: float = 0.0) -> tuple[Nivel, ...]:
    return tuple(Nivel(n, 1.0e-4, pico, erro, 1.0, 0.01, True) for pico, n in zip(picos, celulas))


def test_o_exemplo_publicado():
    """Celik e outros (2008), a primeira coluna do quadro: φ = 6.063, 5.972 e 5.863, r21 = 1.5 e r32 = 1.333 dão p = 1.53, o extrapolado
    6.1685 e o índice de 2.2 %."""
    niveis = _niveis((6.063, 5.972, 5.863), (8_000_000, 2_370_370, 1_000_000))
    conta = estudo_malha.roache(niveis)
    assert conta.ordem == pytest.approx(1.53, abs=0.005) and conta.extrapolado == pytest.approx(6.1685, abs=5.0e-4)
    assert conta.indice == pytest.approx(0.022, abs=5.0e-4)
    # e a equação que define a ordem fecha
    r21, r32 = (8_000_000 / 2_370_370) ** (1 / 3), 2.370370 ** (1 / 3)
    p = conta.ordem
    assert p == pytest.approx((math.log((5.972 - 5.863) / (6.063 - 5.972)) + math.log((r21 ** p - 1) / (r32 ** p - 1))) / math.log(r21), rel=1e-12)


@pytest.mark.parametrize("ordem", [0.7, 1.0, 2.0, 3.0])
@pytest.mark.parametrize("sinal", [1.0, -1.0])
def test_a_ordem_de_um_erro_conhecido(ordem, sinal):
    """φ(h) = 5 + a·h^p, com o passo do estudo (1.5) e com um que muda de uma malha para a outra: ela devolve p e 5."""
    for h in ((1.0, 1.5, 2.25), (1.0, 1.4, 2.3)):
        celulas = tuple(round(1.0e9 / x ** 3) for x in h)
        conta = estudo_malha.roache(_niveis(tuple(5.0 + sinal * 0.1 * x ** ordem for x in h), celulas))
        assert conta.ordem == pytest.approx(ordem, rel=1.0e-5) and conta.extrapolado == pytest.approx(5.0, rel=1.0e-6)
        assert conta.indice == pytest.approx(1.25 * 0.1 / (5.0 + sinal * 0.1), rel=1.0e-4)


@pytest.mark.parametrize("picos, celulas", [
    ((5.0, 5.2, 5.1), (800, 200, 50)),              # vai e volta
    ((5.0, 5.3, 5.4), (800, 200, 50)),              # muda mais nas finas do que nas grossas
    ((5.0, 5.0, 5.4), (800, 200, 50)), ((5.0, 5.2, 5.2), (800, 200, 50)), ((5.0, 5.2, 5.6), (200, 200, 50)), ((5.0, 5.2), (800, 200))])
def test_quando_ela_nao_vale(picos, celulas):
    niveis = _niveis(picos, celulas)
    assert estudo_malha.roache(niveis) is None
    assert estudo_malha.dispersao(niveis) == pytest.approx((max(picos) - min(picos)) / picos[0], rel=TOL)


def test_a_diferenca_que_o_acaso_da():
    assert estudo_malha.no_ruido(_niveis((1.0, 1.05, 2.0), (3, 2, 1), 0.02)), "0.05 é menos que 2·√(0.02² + 0.021²) = 0.058"
    assert not estudo_malha.no_ruido(_niveis((1.0, 1.06, 2.0), (3, 2, 1), 0.02))


def test_os_avisos_do_estudo():
    bom = EstudoMalha("x", _niveis((5.0, 5.1, 5.3), (27_000, 8000, 2370)))
    chaves = lambda *a: [x.chave.removeprefix("aviso.cfd.") for x in estudo_malha.avisos(*a)]      # noqa: E731
    assert chaves(bom, True, True) == [] and chaves(None, False, True) == chaves(bom, False, True) == ["sem_estudo_malha"]
    assert chaves(replace(bom, niveis=bom.niveis[:2]), True, True) == ["estudo_malha_parcial"]
    assert chaves(bom, True, False) == ["malha_nao_converge"], "sem malhas semelhantes não há ordem que se calcule"
    vai_e_volta = EstudoMalha("x", _niveis((5.0, 5.5, 5.3), (27_000, 8000, 2370)))
    aviso, = estudo_malha.avisos(vai_e_volta, True, True)
    assert aviso.chave == "aviso.cfd.malha_nao_converge" and aviso.params["dispersao"] == pytest.approx(10.0, rel=TOL)
    # três picos que só o acaso separa: refinar a malha não os mudaria, e o aviso seria falso. Os números são os do ensaio E-1 (BUGS.md §43)
    iguais = EstudoMalha("x", _niveis((0.3363, 0.3382, 0.3252), (2_119_680, 635_904, 224_352), 0.026))
    assert estudo_malha.roache(iguais.niveis) is None and chaves(iguais, True, True) == chaves(iguais, True, False) == []
    so_as_finas = EstudoMalha("x", _niveis((0.3363, 0.3382, 0.2900), (2_119_680, 635_904, 224_352), 0.026))
    assert chaves(so_as_finas, True, True) == ["malha_nao_converge"], "a terceira está fora do acaso"
    metade = replace(bom, niveis=(bom.niveis[0], *(replace(n, inteiro=False) for n in bom.niveis[1:])))
    aviso, = estudo_malha.avisos(metade, True, True)
    assert aviso.chave == "aviso.cfd.estudo_malha_nao_inteiro" and aviso.params["malhas"] == "2, 3"


# ---- os caminhos ----------------------------------------------------------------------------------------------------------------------------------
def test_enxugar_uma_linha():
    """Os pontos numa reta saem, a quina fica, e nenhum dos que saíram fica mais longe que a tolerância da linha que sobra."""
    x = np.linspace(0.0, 1.0, 101)
    quina = np.column_stack([np.concatenate([x, np.ones(100)]), np.concatenate([np.zeros(101), x[1:]]), np.zeros(201)])
    assert np.flatnonzero(trajetorias.enxugar(quina, 1.0e-6)).tolist() == [0, 100, 200]
    t = np.linspace(0.0, 6.0, 3000)
    espiral = np.column_stack([np.cos(t), np.sin(t), 0.1 * t])
    ficam = trajetorias.enxugar(espiral, 1.0e-3)
    linha = espiral[ficam]
    a, b = linha[:-1], linha[1:]
    u = ((espiral[:, None] - a) * (b - a)).sum(axis=2) / ((b - a) ** 2).sum(axis=1)
    longe = np.linalg.norm(espiral[:, None] - (a + np.clip(u, 0.0, 1.0)[..., None] * (b - a)), axis=2).min(axis=1)
    assert longe.max() <= 1.0e-3 and 20 < ficam.sum() < 150
    # uma linha que volta ao começo, e as curtas
    volta = np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 0.0]])
    assert trajetorias.enxugar(volta, 0.1).all() and trajetorias.enxugar(volta[:2], 0.1).all() and trajetorias.enxugar(volta[:1], 0.1).all()
    # um ricochete de frente: o ponto da parede está na reta das pontas, e fora do pedaço entre elas
    frente = np.array([[0.0, 0.0, 0.0], [2.0, 0.0, 0.0], [1.0, 0.0, 0.0]])
    assert trajetorias.enxugar(frente, 0.1).all() and trajetorias.enxugar(frente[::-1], 0.1).all()


def _nuvem(pasta: Path, lugares: np.ndarray, velocidade: np.ndarray, quem: np.ndarray) -> Path:
    gravar_nuvem(pasta / "0.5", lugares, velocidade, quem)
    return pasta / "0.5"


PARTIDA = Partida(np.array([[0.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 2.0, 0.0]]), np.tile([3.0, 4.0, 0.0], (3, 1)), np.full(3, 1.0e-4))


def test_os_caminhos_que_o_solver_grava(tmp_path):
    """Os pontos chegam misturados, na ordem em que o solver os escreveu; cada linha começa de onde a partícula partiu. A segunda não
    andou: fica um ponto só."""
    lugares = np.array([[1.0, 0.0, 0.0], [1.0, 2.0, 0.0], [2.0, 0.0, 0.0], [2.0, 3.0, 0.0], [2.0, 1.0, 0.0]])
    u = np.array([[1.0, 0.0, 0.0], [2.0, 0.0, 0.0], [0.0, 3.0, 0.0], [0.0, 0.0, 6.0], [4.0, 0.0, 0.0]])
    t = trajetorias.ler_do_solver(_nuvem(tmp_path, lugares, u, np.array([0, 2, 0, 2, 0])), PARTIDA, 0.1)
    assert len(t) == 3 and t.comeco.tolist() == [0, 3, 4, 7]
    assert t.pontos[t.de(0)].tolist() == [[0.0, 0.0, 0.0], [2.0, 0.0, 0.0], [2.0, 1.0, 0.0]] and t.velocidade[t.de(0)].tolist() == [5.0, 3.0, 4.0]
    assert t.pontos[t.de(1)].tolist() == [[0.0, 1.0, 0.0]] and t.velocidade[t.de(2)].tolist() == [5.0, 2.0, 6.0]
    trajetorias.gravar(tmp_path / "t.npz", t)
    lido = trajetorias.ler(tmp_path / "t.npz")
    assert all(np.array_equal(getattr(lido, c), getattr(t, c)) for c in ("pontos", "velocidade", "comeco"))


def test_caminhos_estragados(tmp_path):
    lugares = np.zeros((2, 3))
    with pytest.raises(ErroFormato, match="não lançou"):
        trajetorias.ler_do_solver(_nuvem(tmp_path / "a", lugares, lugares, np.array([0, 3])), PARTIDA, 0.1)
    onde = _nuvem(tmp_path / "b", lugares, lugares, np.array([0, 1])) / "lagrangian/kinematicCloudTracks/positions"
    bom = onde.read_bytes()
    for ruim, diz in ((bom[:-10], "não tem as 2 partículas"), (bom.replace(b"format      binary", b"format      ascii"), "não é binário"),
                      (bom.replace(b")\n(", b"]\n("), "outra forma de linha")):
        assert ruim != bom
        onde.write_bytes(ruim)
        with pytest.raises(ErroFormato, match=diz):
            dicionario.ler_lugares(onde)
    trajetorias.gravar(tmp_path / "t.npz", Trajetorias(np.zeros((3, 3)), np.zeros(3), np.array([0, 2])))
    with pytest.raises(ErroFormato, match="tamanhos diferentes"):
        trajetorias.ler(tmp_path / "t.npz")


def test_o_endereco_das_faces_de_cada_processo(tmp_path):
    partes = [np.array([1, -5, 40, 41]), np.array([], dtype=np.int64), np.array([28, 41])]             # 40 e 41 são os bytes de «(» e «)»
    arquivo = tmp_path / "faceProcAddressing"
    gravar_enderecos(arquivo, partes)
    bom = arquivo.read_bytes()
    lidas = dicionario.ler_rotulos_dos_processos(arquivo)
    assert [p.tolist() for p in lidas] == [p.tolist() for p in partes]
    for ruim, diz in ((bom.replace(b"decomposedBlockData", b"labelList"), "vários processos"), (bom[:-12], "sem os bytes"),
                      (bom.replace(b"LSB", b"MSB"), "outra arquitetura")):
        assert ruim != bom
        arquivo.write_bytes(ruim)
        with pytest.raises(ErroFormato, match=diz):
            dicionario.ler_rotulos_dos_processos(arquivo)
