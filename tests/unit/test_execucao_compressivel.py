"""UM FLUIDO QUE SE COMPRIME, da pasta vazia aos números (execucao/simular.py e simular_tempo.py), com o solver imitado (tests/solver_imitado.py):
o solver que se chama, o que se lê da pressão absoluta, e a vazão que não passa. Com o de verdade, em test_compressivel_de_verdade.py."""
from __future__ import annotations

import shutil
from dataclasses import replace
from threading import Event

import numpy as np
import pytest

from core.cfd import assentou_no_tempo, caso_disco, dominio, escrita_tempo, meio_do_grao, monitores, partida_compressivel, resultado_escoamento, tempo_disco
from core.cfd import campos as dos_campos
from core.cfd.caso_areia import CasoAreia
from core.cfd.caso_disco import CONVERGIU
from core.cfd.caso_escoamento import COMPRESSIVEL, INCOMPRESSIVEL, CasoEscoamento
from core.cfd.caso_tempo import CasoTempo
from core.cfd.contorno import PRESSAO, TEMPERATURA
from core.cfd.dominio import ResultadoCFD
from core.cfd.monitores import Leitura
from core.cfd.tempo_disco import ASSENTOU
from core.dnv import executor
from execucao import corrida_solver, prova, simular, simular_areia, simular_tempo
from execucao.erros import Divergiu
from tests import solver_imitado
from tests.solver_imitado import IMITADA, NA_SAIDA, Andar, imitar
from tests.solver_no_tempo import AndarNoTempo

BASE = prova.conta_da_prova()
P0 = 50.0e5


def _conta(iteracoes: int = 400, **tempo) -> ResultadoCFD:
    """O tubo pequeno da prova, com gás e líquido, a 50 bar e 60 °C na entrada."""
    caso = CasoEscoamento(iteracoes=iteracoes, fluido=COMPRESSIVEL, p_bara=50.0, t_c=60.0)
    r = dominio.calcular(replace(BASE.entradas, escoamento=caso, tempo=CasoTempo(**tempo)), BASE.caso, executor.calcular(BASE.caso))
    assert r.malha is not None and r.fluido.mistura is not None, r.sem_malha
    return r


CONTA = _conta()


@pytest.fixture(autouse=True)
def _sem_esperar(monkeypatch):
    monkeypatch.setattr(corrida_solver, "LEITURA", 0.0)


def _simular(pasta, conta=CONTA, processos=2):
    return simular.simular(simular.Pedido(conta, processos, False, lambda _l: conta), IMITADA, pasta, lambda _a: None, Event())


def _avisa(numeros) -> set[str]:
    return {a.chave for a in resultado_escoamento.avisos(numeros)} & {"aviso.cfd.transonico", "aviso.cfd.pressao_da_entrada", "aviso.cfd.densidade"}


@pytest.mark.parametrize("processos", [1, 2])
def test_da_pasta_vazia_aos_numeros(tmp_path, monkeypatch, processos):
    solver = imitar(monkeypatch)
    solver.andar = Andar(p_entrada=lambda i: 1.0e5 * (1.0 + 0.5 ** (i / 10.0)), tensao=lambda i: 40.0 * (1.0 + 0.5 ** (i / 10.0)))
    fim = _simular(tmp_path / "caso", processos=processos)
    g, m = fim.escoamento, CONTA.fluido.mistura
    assert g.fim == CONVERGIU and "rhoSimpleFoam" in [c[0] for c in solver.chamadas] and "simpleFoam" not in [c[0] for c in solver.chamadas]
    # a queda é a diferença das duas pressões medidas, em Pa, e não se multiplica pela densidade
    h = Leitura(fim.pasta, 0).ler()
    assert g.numeros.queda == h.p_entrada[g.iteracao - 1] == pytest.approx(1.0e5, rel=1.0e-3) and set(h.p_absoluta) == {P0}
    assert (g.numeros.p_saida, g.numeros.desvio_p) == (NA_SAIDA, 0.0) and set(g.numeros.residuos) == {"Ux", "Uy", "Uz", "p", "h", "k", "omega"}
    # o Mach, a temperatura e a densidade, refeitos célula a célula com os campos que o solver imitado gravou
    lidos = resultado_escoamento.ler(fim.pasta, CONTA.malha, g.iteracao, CONTA.fluido.por_pressao)
    p, t, u = (np.concatenate(v) for v in (lidos.pressao, lidos.temperatura, lidos.velocidade))
    rho = (p + NA_SAIDA) / (m.r * t) / (1.0 + m.b * (p + NA_SAIDA) / (m.r * t))
    assert g.numeros.mach == pytest.approx(float((u / m.som(p + NA_SAIDA, t)).max()), rel=1.0e-12)
    assert g.numeros.temperatura == (float(t.min()), float(t.max())) and 310.0 < t.max() < 320.0
    assert g.numeros.densidade == pytest.approx(float(np.ptp(rho)) / CONTA.fluido.rho, rel=1.0e-12)
    assert caso_disco.ler_escoamento(fim.pasta) == g
    # a densidade já anda na conta: o quanto ela muda não é aviso; o som e a pressão da entrada são
    assert _avisa(replace(g.numeros, densidade=0.3)) == _avisa(g.numeros) == set() and \
        _avisa(replace(g.numeros, densidade=0.3, mach=None)) == {"aviso.cfd.densidade"}
    assert _avisa(replace(g.numeros, mach=0.99)) == set() and _avisa(replace(g.numeros, mach=1.01)) == {"aviso.cfd.transonico"}
    assert _avisa(replace(g.numeros, desvio_p=-0.011)) == {"aviso.cfd.pressao_da_entrada"}


def test_a_vazao_que_nao_passa_diz_se(tmp_path, monkeypatch):
    """A saída na pressão do som e a entrada a subir: o programa para o solver e diz com que pressão ela ia."""
    solver = imitar(monkeypatch)
    piso = partida_compressivel.em_linha(CONTA.fluido, CONTA.malha, 0.0).p_do_som

    def na_entrada(i):
        return P0 * (1.0 + 1.0e-4 * i)

    solver.andar = Andar(residuo=lambda _i: 1.0e-2, na_entrada=na_entrada, p_entrada=lambda i: na_entrada(i) - piso)
    with pytest.raises(Divergiu) as erro:
        _simular(tmp_path / "caso")
    assert erro.value.chave == "erro.cfd.vazao_nao_passa" and erro.value.params["pedida"] == 50.0
    assert erro.value.params["entrada"] == pytest.approx(na_entrada(erro.value.params["iteracao"]) / 1.0e5, rel=1.0e-12)
    # com a saída um nada acima, a conta segue até o fim
    solver.andar = replace(solver.andar, p_entrada=lambda i: na_entrada(i) - 1.001 * piso)
    assert _simular(tmp_path / "outro").escoamento.fim != CONVERGIU


def test_no_tempo(tmp_path, monkeypatch):
    solver = imitar(monkeypatch)
    conta = _conta(60, ligado=True, descarte=0.0, janela=3.0, quadro=0.1, erro_pct=2.0, duracao=12.0)
    permanente = _simular(tmp_path / "caso", conta).escoamento
    acima = 1.02
    solver.no_tempo = AndarNoTempo(na_entrada=lambda _q: acima * P0)
    solver.chamadas.clear()
    fim = simular_tempo.simular(simular_tempo.Pedido(conta, 2, False), IMITADA, tmp_path / "caso", lambda _a: None, Event())
    assert fim.fim == ASSENTOU and fim.escoamento == (permanente.criada, permanente.iteracao) and fim == tempo_disco.ler(tmp_path / "caso")
    chamados = [c[0] for c in solver.chamadas]
    assert "rhoPimpleFoam" in chamados and "pimpleFoam" not in chamados
    assert fim.numeros.desvio_p == pytest.approx(acima - 1.0, rel=1.0e-9)
    [aviso] = [a for a in fim.avisos() if a.chave == "aviso.cfd.tempo_pressao"]
    assert aviso.params == pytest.approx({"desvio": 2.0, "maximo": 1.0})
    assert not any(a.chave == "aviso.cfd.tempo_pressao" for a in replace(fim, numeros=replace(fim.numeros, desvio_p=-0.0099)).avisos())
    assert fim.numeros.cortada == 0.0 and [a.chave for a in fim.avisos()] == ["aviso.cfd.tempo_pressao"]
    assert 90.0 < fim.numeros.queda.media < 110.0                     # a do solver imitado, tal como ele a dá: em Pa
    # a pressão gravada é a absoluta
    gravado = tempo_disco.quadros(tmp_path / "caso" / tempo_disco.PASTA, conta.entradas.tempo.quadro * conta.fluido.d / conta.fluido.u)
    assert len(gravado) == 31 and all(dos_campos.ler(q / PRESSAO).dentro.min() > 40.0e5 for q in list(gravado.values())[:1])
    assert solver_imitado.NA_SAIDA == NA_SAIDA


def test_a_pressao_que_o_solver_cortou_diz_se(tmp_path, monkeypatch):
    """O solver leva ao limite, 5 % ou 300 % da pressão da entrada, a que sai dali, e segue. A parte do tempo em que isso acontece conta depois do começo, e avisa."""
    solver = imitar(monkeypatch)
    conta = _conta(60, ligado=True, descarte=1.0, janela=3.0, quadro=0.1, erro_pct=2.0, duracao=12.0)
    _simular(tmp_path / "caso", conta)
    dois = {32: (0.05 * P0, 51.0e5), 34: (45.0e5, 3.0 * P0)}

    def simula(faixa):
        solver.no_tempo = AndarNoTempo(faixa_p=lambda q: faixa.get(int(q), (45.0e5, 51.0e5)))
        return simular_tempo.simular(simular_tempo.Pedido(conta, 1, True), IMITADA, tmp_path / "caso", lambda _a: None, Event())

    fim = simula(dois)
    quadro = conta.entradas.tempo.quadro * conta.fluido.d / conta.fluido.u
    assert 3.0 * quadro < fim.numeros.comeco < 32.0 * quadro
    parte = 2.0 * quadro / (fim.numeros.ate - fim.numeros.comeco)
    assert fim == tempo_disco.ler(tmp_path / "caso") and fim.numeros.cortada == pytest.approx(parte, rel=1.0e-6) and 0.01 < parte < 0.2
    assert [(a.chave, a.params) for a in fim.avisos()] == [("aviso.cfd.tempo_pressao_cortada", {"parte": 100.0 * fim.numeros.cortada})]
    # antes do começo que nunca conta, ou um nada dentro da faixa, não
    fim = simula({3: (0.05 * P0, 51.0e5), 32: (0.0501 * P0, 2.999 * P0)})
    assert fim.numeros.cortada == 0.0 and fim.avisos() == []
    # um caso de antes da medida: nem ela, nem o aviso
    registro = tmp_path / "caso" / tempo_disco.PASTA / tempo_disco.REGISTRO
    registro.write_text(registro.read_text("utf-8").replace('"cortada"', '"outra"'), "utf-8")
    antigo = tempo_disco.ler(tmp_path / "caso")
    assert antigo.numeros == replace(fim.numeros, cortada=None) and antigo.avisos() == []
    pasta = tmp_path / "caso" / tempo_disco.PASTA
    shutil.rmtree(pasta / monitores.PASTA / monitores.FAIXA_P)
    h = Leitura(pasta, 0.0, float).ler()
    assert len(h) > 100 and np.isnan(h.faixa_p).all() and h.faixa_p.shape == (len(h), 2) and h.ate(h.iteracao[4]).faixa_p.shape == (5, 2)
    medido = assentou_no_tempo.avaliar(h, conta.entradas.tempo, quadro, fim.ultimo * quadro)
    assert simular_tempo.medir(h, medido, quadro, fim.primeiro, fim.ultimo, P0) == replace(fim.numeros, cortada=None, energia=None)


@pytest.mark.parametrize("courant, ligado, avisa", [(40.0, True, True), (20.0, True, False), (40.0, False, False)])
def test_o_courant_de_um_fluido_que_se_comprime(courant, ligado, avisa):
    conta = _conta(60, ligado=ligado, courant=courant)
    assert [a.params for a in conta.avisos if a.chave == "aviso.cfd.tempo_courant"] == ([{"courant": 40.0, "maximo": 20.0}] if avisa else [])
    constante = replace(conta.entradas, escoamento=replace(conta.entradas.escoamento, fluido=INCOMPRESSIVEL))
    assert not any(a.chave == "aviso.cfd.tempo_courant" for a in dominio.calcular(constante, BASE.caso, executor.calcular(BASE.caso)).avisos)


@pytest.mark.parametrize("no_tempo", [False, True])
def test_a_areia_sente_a_densidade_do_lugar(tmp_path, monkeypatch, no_tempo):
    """O que a conta dos grãos recebe: a densidade de cada célula, pela pressão absoluta e pela temperatura gravadas, e a da entrada, que é a que a ν do
    fluido tem dentro. No tempo, a de cada instante."""
    imitar(monkeypatch)
    conta = _conta(400, **({"ligado": True, "descarte": 0.0, "janela": 3.0, "quadro": 0.5, "erro_pct": 2.0, "duracao": 12.0} if no_tempo else {}))
    conta = replace(conta, entradas=replace(conta.entradas, areia=CasoAreia(particulas=5000, erro_pct=40.0)))
    pasta = tmp_path / "caso"
    onde = [pasta / str(_simular(pasta, conta, 1).escoamento.iteracao)]
    if no_tempo:
        g = simular_tempo.simular(simular_tempo.Pedido(conta, 1, False), IMITADA, pasta, lambda _a: None, Event())
        quadros = tempo_disco.quadros(pasta / tempo_disco.PASTA, escrita_tempo.duracao_do_quadro(conta))
        onde = [quadros[k] for k in range(g.primeiro, g.ultimo + 1)]
        assert len(onde) == 7
    recebidas, meio = [], meio_do_grao.Medidas.meio
    monkeypatch.setattr(meio_do_grao.Medidas, "meio", lambda self, *args: recebidas.append((args[4], args[7])) or meio(self, *args))
    simular_areia.erodir(simular_areia.Pedido(conta, 1, False), pasta, lambda _a: None, Event())
    certas = []
    for instante in onde:
        p, t = (dos_campos.ler(instante / nome).dentro for nome in (PRESSAO, TEMPERATURA))
        assert np.ptp(p) > 0.0 and np.ptp(t) > 0.0
        certas.append(conta.fluido.mistura.rho(p, t))
    recebidas.sort(key=lambda x: [np.array_equal(x[1][0], certa) for certa in certas].index(True))            # os quadros fazem-se vários ao mesmo tempo
    assert len(recebidas) == len(certas)
    for (nu, (rho, da_entrada)), certa in zip(recebidas, certas):
        assert np.array_equal(rho, certa) and da_entrada == conta.fluido.rho and nu == conta.fluido.nu
