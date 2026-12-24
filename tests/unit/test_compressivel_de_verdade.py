"""UM FLUIDO QUE SE COMPRIME COM O SOLVER DE VERDADE, onde há um instalado: o balanço de um tubo com atrito perto da velocidade do som, o permanente que a
conta no tempo não mexe, e o som que sai do corte. Sem o solver nesta máquina estas réguas não correm, e as de test_execucao_compressivel.py, com o
imitado, sim."""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from threading import Event

import numpy as np
import pytest

from core.cfd import campos, contorno, escrita_tempo, ordem_celulas, partida_compressivel, resultado_escoamento, tempo_disco
from core.cfd import numerica_compressivel_no_tempo as no_tempo
from core.cfd.caso_disco import CONVERGIU, EscoamentoGravado
from core.cfd.caso_escoamento import COMPRESSIVEL, CasoEscoamento
from core.cfd.caso_malha import CasoMalha
from core.cfd.caso_tempo import CasoTempo
from core.cfd.contorno import PRESSAO
from core.cfd.dominio import ResultadoCFD
from core.cfd.malha_bloco import SAIDA
from core.cfd.monitores import Leitura
from core.cfd.tempo_disco import ASSENTOU
from execucao import processadores, simular, simular_tempo
from execucao.processo import rodar
from tests.malha_casos import GAS, isolado
from tests.solver_imitado import instalacao_de_verdade

SOLVER = instalacao_de_verdade()
pytestmark = pytest.mark.skipif(SOLVER is None, reason="sem o solver nesta máquina")
DOIS = min(2, processadores.nucleos())
PULSO = 5.0e3                                     # [Pa]


def _tubo(velocidade: float, compridas: float, tempo: CasoTempo = CasoTempo(), **escoamento) -> ResultadoCFD:
    """Um tubo reto com gás e água a 50 bara. `compridas`: o tamanho das células ao longo dele, em diâmetros."""
    malha = CasoMalha(y_mais=200.0, crescimento=1.4, tamanho_alvo_d=compridas, tamanho_componentes_d=compridas, tamanho_tubo_d=compridas, margem_d=0.0)
    base = replace(GAS, v_gs=velocidade, v_ls=1.0, rho_g=45.0, rho_l=800.0, mu_g=1.5e-5)
    return isolado("tubo_reto", malha, base, l_reciclo_d=2.0, l_montante_d=5.0, l_alvo_d=2.0, l_jusante_d=3.0, tempo=tempo,
                   escoamento=CasoEscoamento(fluido=COMPRESSIVEL, p_bara=50.0, t_c=46.85, **escoamento))


def _permanente(pasta: Path, conta: ResultadoCFD) -> EscoamentoGravado:
    return simular.simular(simular.Pedido(conta, DOIS, False, lambda _l_jusante_d: conta), SOLVER, pasta, lambda _aviso: None, Event()).escoamento


def test_o_balanco_de_um_tubo_perto_da_velocidade_do_som(tmp_path):
    """Seção a seção: a vazão e a entalpia total não mudam, e a pressão que cai é o atrito, pela tensão que o solver dá na parede, mais o que o fluido
    ganha de velocidade porque se expande. A entrada fica na pressão pedida."""
    conta = _tubo(200.0, 0.4, iteracoes=3000)
    f, m = conta.fluido, conta.fluido.mistura
    gravado = _permanente(tmp_path / "caso", conta)
    lidos = resultado_escoamento.ler(tmp_path / "caso", conta.malha, gravado.iteracao, f.por_pressao)
    longe, d, g = resultado_escoamento.ao_longo(lidos), f.d, f.rho * f.u
    p = np.concatenate([x.mean(axis=1) for x in lidos.pressao]) + lidos.p_saida
    t = np.concatenate([x.mean(axis=1) for x in lidos.temperatura])
    rho = m.rho(p, t)
    u = g / rho
    meio = (longe.s > 2.0 * d) & (longe.s < longe.s[-1] - d)
    s, tensao = longe.s[meio], longe.tensao[meio]
    molha = 4.0 / (d * np.cos(np.pi / conta.malha.secao.n_volta))                # [1/m] o perímetro sobre a área, do polígono que a malha é
    do_atrito = float(np.sum(np.diff(s) * molha * (tensao[1:] + tensao[:-1]) / 2.0))
    da_expansao = float(g * g * (1.0 / rho[meio][-1] - 1.0 / rho[meio][0]))
    queda = float(p[meio][0] - p[meio][-1])
    total = m.entalpia(p, t) + u * u / 2.0
    print(gravado.fim, gravado.iteracao, conta.malha.n_celulas, "células; Mach", f.mach, "a", float((u / m.som(p, t))[-1]), "; queda", queda, "= atrito", do_atrito,
          "+ expansão", da_expansao, "; a entalpia total varia", np.ptp(total[meio]) / (u[0] ** 2 / 2.0), "; desvio da entrada", gravado.numeros.desvio_p)
    assert gravado.fim == CONVERGIU and abs(gravado.numeros.desvio_p) < 0.01
    assert da_expansao > 0.3 * do_atrito                                       # sem ela o balanço não fechava
    assert queda == pytest.approx(do_atrito + da_expansao, rel=0.02)
    assert np.ptp(total[meio]) < 0.01 * u[0] ** 2 / 2.0


def test_o_permanente_convergido_fica_como_esta(tmp_path):
    """A saída que deixa o som sair não empurra um escoamento que já não muda, nem o tira da pressão pedida na entrada."""
    conta = _tubo(100.0, 0.8, CasoTempo(ligado=True, descarte=0.0, janela=1.0, quadro=0.1, erro_pct=0.1, duracao=6.0), iteracoes=1500)
    antes = _permanente(tmp_path / "caso", conta)
    gravado = simular_tempo.simular(simular_tempo.Pedido(conta, DOIS, False), SOLVER, tmp_path / "caso", lambda _aviso: None, Event())
    n = gravado.numeros
    print(antes.fim, antes.numeros, gravado)
    assert antes.fim == CONVERGIU and gravado.fim == ASSENTOU
    assert n.tensao.media == pytest.approx(antes.numeros.tensao_alvo.medio, rel=1.0e-3)
    assert n.queda.media == pytest.approx(antes.numeros.queda, rel=0.01) and abs(n.desvio_p) < 1.0e-4


def _onda(pasta: Path, caso: Path, conta: ResultadoCFD, permanente: EscoamentoGravado, fixa: bool) -> tuple[np.ndarray, np.ndarray]:
    """(o tempo, em idas do som de uma ponta à outra; a média da pressão na entrada menos a do permanente [Pa]) depois de um pulso no meio do tubo."""
    malha, f, onde = conta.malha, conta.fluido, ordem_celulas.lugares(conta.malha)
    escrita_tempo.preparar(pasta, caso, permanente, conta, onde)
    lida = campos.ler(pasta / "0" / PRESSAO)
    antes, valores, tubos = 0.0, [], malha.tubos
    ate = sum(float(tubo.estacoes[-1]) for tubo in tubos)
    for tubo in tubos:
        s = antes + (tubo.estacoes[:-1] + tubo.estacoes[1:]) / 2.0
        valores.append(np.repeat(PULSO * np.exp(-((s - ate / 2.0) / (0.15 * ate)) ** 2)[:, None], malha.secao.n_celulas, axis=1))
        antes += float(tubo.estacoes[-1])
    linha, na_saida = partida_compressivel.em_linha(f, malha, 0.0), float(np.mean(lida.paredes[SAIDA]))
    corpo = contorno.campos(f, conta.dominio.linha.tangente(0.0), conta.comprimentos.l_reciclo, 0.0, linha)[PRESSAO]
    queda = no_tempo.queda_medida(malha, onde, lida.dentro, na_saida)
    corpo["boundaryField"][SAIDA] = {"type": "fixedValue", "value": f"uniform {na_saida!r}"} if fixa else no_tempo.saida(f, malha, linha, na_saida, queda)
    for nome in (PRESSAO, f"{PRESSAO}_0"):
        campos.escrever(pasta / "0" / nome, contorno.CLASSES[PRESSAO][0], corpo, lida.dentro + onde.no_solver(valores))
    ida = ate / f.mistura.som(f.mistura.p0, f.mistura.t0)
    escrita_tempo.escrever(pasta, conta, onde, 1, round(4.0 * ida / escrita_tempo.duracao_do_quadro(conta)))
    rodar(SOLVER, pasta, no_tempo.RESOLVE, parar=Event())
    h = Leitura(pasta, 0.0, float).ler()
    return h.iteracao / ida, h.p_absoluta - permanente.numeros.p_saida - permanente.numeros.queda


def test_o_som_sai_do_corte(tmp_path):
    """Um pulso de pressão no meio do tubo parte-se em dois. O que vai para a entrada bate nela, porque a velocidade ali está dada, e volta; ao chegar à
    saída, os dois têm de ir embora. Com uma pressão fixa na saída eles voltavam, e o tubo ficava a soar."""
    conta = _tubo(20.0, 0.2, CasoTempo(ligado=True, descarte=0.0, quadro=0.05, courant=0.2), iteracoes=1500)
    permanente = _permanente(tmp_path / "caso", conta)
    assert permanente.fim == CONVERGIU
    tempo, sai = _onda(tmp_path / "sai", tmp_path / "caso", conta, permanente, False)
    outro, fica = _onda(tmp_path / "fica", tmp_path / "caso", conta, permanente, True)
    bate, volta = (tempo > 0.2) & (tempo < 0.9), tempo > 1.2
    a_volta = (outro > 1.2)
    print(conta.malha.n_celulas, "células;", len(tempo), "passos; o pulso na entrada", sai[bate].max(), "; depois,", np.abs(sai[volta]).max(), "e com a pressão fixa",
          np.abs(fica[a_volta]).max())
    assert sai[bate].max() == pytest.approx(PULSO, rel=0.1)                       # metade de cada lado, e o dobro onde ela bate
    # o pouco que sobra é a correção da média da entrada, que o pulso empurrou, e que a traz de volta no tempo dela
    assert np.abs(fica[a_volta]).max() > 0.5 * PULSO and np.abs(sai[volta]).max() < 0.1 * PULSO
