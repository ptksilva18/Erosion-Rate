"""O ESCOAMENTO COM O SOLVER DE VERDADE (execucao/simular.py), onde há um instalado: malhas pequenas, segundos cada uma. O laminar de um
tubo reto tem a solução exata, λ = 64/Re, e prova a cadeia inteira: a entrada reciclada, a malha, a leitura dos campos e a conta da
tensão. Sem o solver nesta máquina estas réguas não correm, e as de test_execucao_simular.py, com o imitado, sim."""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from threading import Event

import numpy as np
import pytest

from core.cfd import caso_disco, dominio, monitores, resultado_escoamento
from core.cfd.caso_cfd import CasoCFD
from core.cfd.caso_disco import CONVERGIU, PAROU
from core.cfd.caso_escoamento import LAMINAR, CasoEscoamento
from core.cfd.caso_malha import CasoMalha
from core.cfd.convergencia import PASSO
from core.cfd.dominio import ResultadoCFD
from core.dnv import executor
from core.dnv.caso import Caso
from execucao import medir_processos, processadores, simular
from execucao.simular import Alongada, Andamento, Pedido
from tests.malha_casos import AGUA
from tests.solver_imitado import instalacao_de_verdade

SOLVER = instalacao_de_verdade()
pytestmark = pytest.mark.skipif(SOLVER is None, reason="sem o solver nesta máquina")
RE = 200.0
DOIS = min(2, processadores.nucleos())
CURTO = dict(l_reciclo_d=1.0, l_montante_d=2.0, l_alvo_d=1.0, l_jusante_d=1.0)
LAMINAR_CURTO = CasoCFD(**CURTO, malha=CasoMalha(h1_um=4000.0, tamanho_alvo_d=0.1, tamanho_componentes_d=0.2, tamanho_tubo_d=0.25, margem_d=0.0),
                        escoamento=CasoEscoamento(LAMINAR, residuo=1.0e-7, variacao_pct=1.0e-4, janela=20))


def _calcular(entradas: CasoCFD, caso: Caso) -> ResultadoCFD:
    return dominio.calcular(entradas, caso, executor.calcular(caso))


def _laminar(**escoamento) -> ResultadoCFD:
    caso = replace(AGUA, componente="tubo_reto", v_ls=RE * AGUA.mu_l / (AGUA.rho_l * AGUA.d))
    return _calcular(replace(LAMINAR_CURTO, escoamento=replace(LAMINAR_CURTO.escoamento, **escoamento)), caso)


def _simular(pasta: Path, conta: ResultadoCFD, n: int, avisar=lambda _aviso: None, parar: Event | None = None):
    pedido = Pedido(conta, n, False, lambda l_jusante_d: _calcular(replace(conta.entradas, l_jusante_d=l_jusante_d), conta.caso))
    return simular.simular(pedido, SOLVER, pasta, avisar, parar or Event())


def test_o_laminar_tem_o_atrito_exato(tmp_path):
    """λ = 64/Re a menos do erro da malha; a pressão cai em linha reta, e a velocidade no eixo é o dobro da média."""
    conta = _laminar()
    assert conta.fluido.re == pytest.approx(RE, rel=1e-12) and conta.malha.n_celulas < 20_000
    fim = _simular(tmp_path / "caso", conta, 1)
    n = fim.escoamento.numeros
    print(conta.malha.n_celulas, "células", n.iteracao, "iterações", n.atrito, n.desvio_atrito, n.velocidade_maxima / conta.fluido.u)
    assert fim.escoamento.fim == CONVERGIU and n.atrito_tubo == pytest.approx(64.0 / RE, rel=1e-12)
    assert abs(n.desvio_atrito) < 0.01 and n.refluxo == 0.0 and n.y_mais_alvo is None
    assert n.velocidade_maxima == pytest.approx(2.0 * conta.fluido.u, rel=0.02)
    campos = resultado_escoamento.ler(fim.pasta, conta.malha, n.iteracao, conta.fluido.rho)
    a = resultado_escoamento.ao_longo(campos)
    longe = a.s > conta.fluido.d                      # a entrada fixa a velocidade na face: a primeira fila de células sente
    tensao = n.atrito_tubo * conta.fluido.rho * conta.fluido.u ** 2 / 8.0
    inclinacao = np.polyfit(a.s[longe], a.pressao[longe], 1)[0]
    assert inclinacao == pytest.approx(-4.0 * tensao / conta.fluido.d, rel=0.01)
    assert np.allclose(a.tensao[longe], tensao, rtol=0.005) and longe.sum() > 20


def test_a_parede_rugosa_segue_colebrook(tmp_path):
    """O atrito do tubo rugoso fica tão perto da fórmula de Colebrook quanto o do liso da dele, a menos de 2 %, também no meio entre o
    liso e o rugoso de todo (ks⁺ = 12), onde a lei de rugosidade do solver é outra e dá 7 % menos."""
    caso = replace(AGUA, componente="tubo_reto", v_ls=5.0)
    malha = CasoMalha(y_mais=200.0, tamanho_alvo_d=0.1, tamanho_componentes_d=0.2, tamanho_tubo_d=0.25, margem_d=0.0)
    desvios = []
    for ks in (0.0, 50.0, 500.0):
        conta = _calcular(CasoCFD(**CURTO, malha=malha, escoamento=CasoEscoamento(rugosidade_um=ks)), caso)
        n = _simular(tmp_path / str(ks), conta, 1).escoamento.numeros
        desvios.append(n.desvio_atrito)
    print(conta.malha.n_celulas, "células", conta.fluido.re, desvios)
    assert -0.08 < desvios[0] < -0.04 and max(desvios) - min(desvios) < 0.02


@pytest.mark.skipif(DOIS < 2, reason="um núcleo só")
def test_em_paralelo_da_o_mesmo(tmp_path):
    conta = _laminar()
    um, dois = (_simular(tmp_path / str(n), conta, n).escoamento.numeros for n in (1, DOIS))
    assert dois.atrito == pytest.approx(um.atrito, rel=1e-5) and dois.queda == pytest.approx(um.queda, rel=1e-5)
    assert dois.velocidade_maxima == pytest.approx(um.velocidade_maxima, rel=1e-5)


@pytest.mark.parametrize("processos, depois", [(DOIS, 1), (1, DOIS)])
def test_parar_e_continuar_da_o_mesmo(tmp_path, processos, depois):
    """Parar grava a iteração em que o solver está; a conta continua dali, com outro número de processos, até o mesmo resultado. As
    gravações da continuação contam-se de onde ela parte, com o contador dos passos levado pela divisão da malha ou não."""
    conta, parar = _laminar(), Event()

    def ouvir(aviso) -> None:
        if isinstance(aviso, Andamento) and len(aviso.historico) >= 10:
            parar.set()
    pasta = tmp_path / "caso"
    parada = _simular(pasta, _laminar(residuo=1.0e-10), processos, ouvir, parar).escoamento
    assert parada.fim == PAROU and parada.iteracao >= 10 and not (pasta / monitores.PARAR).exists()
    fim = _simular(pasta, conta, depois).escoamento
    direto = _simular(tmp_path / "direto", conta, 1).escoamento
    assert fim.fim == CONVERGIU and fim.iteracao > parada.iteracao and (fim.iteracao - parada.iteracao) % PASSO == 0
    assert fim.numeros.atrito == pytest.approx(direto.numeros.atrito, rel=1e-5)
    historico = monitores.Leitura(pasta).ler()
    assert np.array_equal(historico.iteracao[:parada.iteracao + 1], np.arange(1, parada.iteracao + 2)), "o histórico é um só"
    assert caso_disco.ler_escoamento(pasta) == fim


def test_a_entrada_nao_sente_o_alvo(tmp_path):
    """Uma curva logo depois do plano copiado devolvia a distorção dela à entrada, e a conta convergia noutro escoamento, com o atrito
    da entrada 35 % acima do de um tubo longo. Com a folga do programa, ele e a tensão na curva são os de uma folga de 5 D."""
    malha = CasoMalha(y_mais=200.0, crescimento=1.4, tamanho_alvo_d=0.15, tamanho_componentes_d=0.2, tamanho_tubo_d=0.3, margem_d=0.0)
    numeros = []
    for montante in (None, 7.0):
        conta = _calcular(CasoCFD(l_reciclo_d=2.0, l_montante_d=montante, l_jusante_d=3.0, malha=malha), AGUA)
        numeros.append(_simular(tmp_path / str(montante), conta, DOIS).escoamento.numeros)
    perto, longe = numeros
    print(perto.atrito / longe.atrito, perto.tensao_alvo.medio / longe.tensao_alvo.medio, longe.desvio_atrito)
    assert perto.atrito == pytest.approx(longe.atrito, rel=0.005)
    assert perto.tensao_alvo.medio == pytest.approx(longe.tensao_alvo.medio, rel=0.005)


def test_o_refluxo_alonga_a_saida(tmp_path):
    """A saída a meio diâmetro de um tê corta a zona em que o fluido volta: ela se alonga, e a malha nova parte dos campos de antes."""
    malha = CasoMalha(y_mais=200.0, crescimento=1.4, tamanho_alvo_d=0.15, tamanho_componentes_d=0.2, tamanho_tubo_d=0.3, margem_d=0.0)
    entradas = CasoCFD(l_reciclo_d=1.0, l_montante_d=2.0, l_jusante_d=0.5, malha=malha,
                       escoamento=CasoEscoamento(iteracoes=100, saida_tentativas=1, saida_passo_d=4.0))
    conta = _calcular(entradas, replace(AGUA, componente="te_cego"))
    avisos = []
    fim = _simular(tmp_path / "caso", conta, DOIS, avisos.append)
    alongada, = [a for a in avisos if isinstance(a, Alongada)]
    print(conta.malha.n_celulas, "células", fim.escoamento.tentativas, fim.escoamento.numeros.refluxo, fim.escoamento.iteracao)
    assert alongada.l_jusante_d == 4.5 and alongada.refluxo > 1.0e-4
    assert fim.conta.entradas.l_jusante_d == 4.5 and fim.escoamento.numeros.refluxo < alongada.refluxo


def test_medir_os_processos(tmp_path, monkeypatch):
    conta = _laminar(iteracoes=50)
    monkeypatch.setattr(medir_processos, "DURACAO", 1.0)
    fim = _simular(tmp_path / "caso", conta, 1)
    medidas = medir_processos.medir(conta, SOLVER, fim.pasta, [1], lambda _n: None, Event())
    assert [m.processos for m in medidas] == [1] and 0.0 < medidas[0].segundos < 5.0
    assert [p.name for p in tmp_path.iterdir()] == ["caso"] and caso_disco.ler_escoamento(fim.pasta) == fim.escoamento
