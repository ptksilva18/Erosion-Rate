"""O ESCOAMENTO NO TEMPO COM O SOLVER DE VERDADE (execucao/simular_tempo.py), onde há um instalado: um tubo reto laminar, que tem a solução exata também
quando muda. Sem o solver nesta máquina estas réguas não correm, e as de test_execucao_simular_tempo.py, com o imitado, sim."""
from __future__ import annotations

import shutil
from pathlib import Path
from threading import Event

import numpy as np
import pytest

from core.cfd import caso_disco, escrita_tempo, tempo_disco
from core.cfd.caso_escoamento import LAMINAR, CasoEscoamento
from core.cfd.caso_malha import CasoMalha
from core.cfd.caso_tempo import CasoTempo
from core.cfd.dominio import ResultadoCFD
from core.cfd.monitores import Historico, Leitura
from core.cfd.tempo_disco import ASSENTOU, ESGOTOU, TempoGravado
from execucao import processadores, simular, simular_tempo
from tests.malha_casos import AGUA, isolado
from tests.solver_imitado import instalacao_de_verdade

SOLVER = instalacao_de_verdade()
pytestmark = pytest.mark.skipif(SOLVER is None, reason="sem o solver nesta máquina")
RE = 200.0
DOIS = min(2, processadores.nucleos())


def _tubo(**tempo) -> ResultadoCFD:
    """Um tubo reto com Re = 200, em que a parede se faz sentir no eixo em poucos D/U."""
    malha = CasoMalha(h1_um=1500.0, tamanho_alvo_d=0.1, tamanho_componentes_d=0.2, tamanho_tubo_d=0.25, margem_d=0.0)
    return isolado("tubo_reto", malha, AGUA, {"v_ls": RE * AGUA.mu_l / (AGUA.rho_l * AGUA.d)}, l_montante_d=2.0, l_reciclo_d=1.0, l_alvo_d=1.0, l_jusante_d=1.0,
                   escoamento=CasoEscoamento(LAMINAR, residuo=1.0e-7, variacao_pct=1.0e-4, janela=20), tempo=CasoTempo(ligado=True, descarte=0.0, **tempo))


def _permanente(pasta: Path, conta: ResultadoCFD) -> caso_disco.EscoamentoGravado:
    return simular.simular(simular.Pedido(conta, DOIS, False, lambda _l_jusante_d: conta), SOLVER, pasta, lambda _aviso: None, Event()).escoamento


def _no_tempo(pasta: Path, conta: ResultadoCFD) -> tuple[TempoGravado, Historico]:
    """(o registro, os monitores que ficaram no disco: o último andamento é de antes do último passo)."""
    gravado = simular_tempo.simular(simular_tempo.Pedido(conta, DOIS, False), SOLVER, pasta, lambda _aviso: None, Event())
    return gravado, Leitura(pasta / tempo_disco.PASTA, 0.0, float).ler()


def _bessel(ordem: int, x: np.ndarray) -> np.ndarray:
    """J_ordem(x) = (1/π)·∫_0^π cos(ordem·θ − x·sen θ) dθ; a soma dos trapézios é exata para uma função periódica."""
    teta = np.linspace(0.0, np.pi, 401)
    y = np.cos(ordem * teta - np.asarray(x, dtype=float)[..., None] * np.sin(teta))
    return (y[..., 1:] + y[..., :-1]).sum(axis=-1) / 800.0


def _partida(tempo: np.ndarray) -> np.ndarray:
    """τ(t)/τ_∞ na parede de um tubo em que o fluido parte com a mesma velocidade em toda a seção e a vazão não muda: 1 + ½·Σ_n exp(−λ_n²·ν·t/R²),
    λ_n as raízes de J_2. `tempo` em D/U: ν·t/R² = 4·tempo/Re. A conta: u/U = 2·(1 − r²) + Σ_n A_n·[J_0(λ_n·r) − J_0(λ_n)]·exp(−λ_n²·ν·t/R²), que não
    muda a vazão, com A_n = 4/(λ_n²·J_0(λ_n)) pela ortogonalidade, e τ·R/(μ·U) = 4 + 2·Σ_n exp(…)."""
    x = np.linspace(3.0, 200.0, 20_001)
    j = _bessel(2, x)
    k = np.flatnonzero(j[1:] * j[:-1] < 0.0)
    raizes = x[k] - j[k] * (x[k + 1] - x[k]) / (j[k + 1] - j[k])
    assert raizes[:3] == pytest.approx([5.13562, 8.41724, 11.61984], abs=1e-4)              # as das tabelas
    return 1.0 + np.exp(-np.outer(tempo * 4.0 / RE, raizes ** 2)).sum(axis=1) / 2.0


def test_a_partida_de_um_tubo_laminar_segue_a_solucao_exata(tmp_path):
    """O escoamento parte da mesma velocidade em toda a seção e vai para a parábola: a tensão na parede e a queda de pressão, em cada instante, contra a
    série exata. A malha, os esquemas no tempo e no espaço, a entrada que copia o escoamento e os monitores, todos juntos."""
    conta = _tubo(courant=0.5, quadro=0.25, janela=2.0, erro_pct=0.01, duracao=8.0)
    permanente = _permanente(tmp_path / "caso", conta)
    ultima = tmp_path / "caso" / str(permanente.iteracao)
    for campo in ("U", "p"):                                       # o potencial de um tubo reto: a mesma velocidade em toda parte
        shutil.copyfile(tmp_path / "caso/0" / campo, ultima / campo)
    (ultima / "phi").unlink(missing_ok=True)
    gravado, h = _no_tempo(tmp_path / "caso", conta)
    assert gravado.fim == ESGOTOU and h.iteracao[-1] == pytest.approx(8.0 * conta.fluido.d / conta.fluido.u, rel=1e-6)
    tempo = h.iteracao * conta.fluido.u / conta.fluido.d
    exata = _partida(tempo)
    final = 64.0 / RE / 8.0 * conta.fluido.u ** 2                  # τ_∞/ρ, com λ = 64/Re
    olhar = tempo >= 0.5
    erro_tensao = h.tensao[olhar] / final / exata[olhar] - 1.0
    print(conta.malha.n_celulas, "células,", len(h), "passos; tensão, erro de", erro_tensao.min(), "a", erro_tensao.max(), "; a exata vai de", exata[olhar][0], "a", exata[-1])
    assert exata[olhar][0] > 1.5 and exata[-1] < 1.02
    assert np.abs(erro_tensao).max() < 0.01


def test_o_permanente_convergido_fica_como_esta(tmp_path):
    """Sem nada que mude, a conta no tempo devolve o escoamento de onde partiu, acaba logo e não acha erro nas médias."""
    conta = _tubo(courant=2.0, quadro=0.1, janela=0.5, erro_pct=0.1, duracao=5.0)
    permanente = _permanente(tmp_path / "caso", conta).numeros
    gravado, _h = _no_tempo(tmp_path / "caso", conta)
    n = gravado.numeros
    print(gravado, permanente)
    assert gravado.fim == ASSENTOU and gravado.ultimo <= 12 and gravado.ultimo - gravado.primeiro == 5 and n.refluxo == 0.0
    assert set(tempo_disco.quadros(tmp_path / "caso" / tempo_disco.PASTA, escrita_tempo.duracao_do_quadro(conta))) >= set(range(gravado.primeiro, gravado.ultimo + 1))
    assert n.tensao.media * conta.fluido.rho == pytest.approx(permanente.tensao_alvo.medio, rel=1e-4) and max(n.tensao.erro, n.queda.erro) < 1e-3
