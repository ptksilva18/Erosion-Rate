"""A areia no escoamento que muda no tempo: os quadros que os grãos recebem (execucao/meio_gravado.py), de quem é a erosão, e o erro da janela
(core/cfd/erro_da_janela.py). O solver e as trajetórias são os imitados; o movimento num escoamento que muda está em test_cfd_trajetoria_no_tempo.py."""
from __future__ import annotations

import json
import shutil
from dataclasses import replace
from pathlib import Path
from threading import Event

import numpy as np
import pytest

from core.cfd import dominio, erosao_disco, erro_da_janela, escrita_escoamento, escrita_tempo, lancamento, ordem_celulas, resultado_areia, superficie
from core.cfd import tempo_disco, trajetoria_no_tempo
from core.cfd.areia_no_fundo import NoFundo
from core.cfd.caso_areia import CasoAreia
from core.cfd.caso_escoamento import CasoEscoamento
from core.cfd.caso_tempo import CasoTempo
from core.cfd.dominio import ResultadoCFD
from core.cfd.pontos_erosao import PontoErosao
from core.dnv import executor
from core.dnv.avisos import ErroEntrada
from execucao import corrida_solver, estado, levar_graos, pastas, prova, simular, simular_areia, simular_tempo
from execucao.meio_gravado import Leitor
from tests.solver_imitado import IMITADA, imitar

BASE = prova.conta_da_prova()
AREIA = CasoAreia(particulas=5000, erro_pct=40.0, rodadas=2)
TEMPO = CasoTempo(ligado=True, descarte=0.0, janela=2.0, quadro=0.1, erro_pct=5.0, duracao=12.0)
CONTA = dominio.calcular(replace(BASE.entradas, escoamento=CasoEscoamento(iteracoes=60), areia=AREIA, tempo=TEMPO), BASE.caso, executor.calcular(BASE.caso))
PARADA = replace(CONTA, entradas=replace(CONTA.entradas, tempo=replace(TEMPO, ligado=False)))


def _no_tempo(pasta: Path, do_zero: bool = False):
    return simular_tempo.simular(simular_tempo.Pedido(CONTA, 1, do_zero), IMITADA, pasta, lambda _a: None, Event())


def _erodir(pasta: Path, conta: ResultadoCFD):
    return simular_areia.erodir(simular_areia.Pedido(conta, 1, False), pasta, lambda _a: None, Event())


def _situacao(pasta: Path, conta: ResultadoCFD) -> str:
    malha = estado.ler(pasta, True, conta.malha.impressao())
    escoado = estado.ler_escoamento(malha, escrita_escoamento.impressao(conta))
    tempo = conta.entradas.tempo
    lido = estado.ler_tempo(malha, escoado, tempo_disco.impressao(tempo, escrita_tempo.duracao_do_quadro(conta))) if tempo.ligado else None
    return estado.ler_erosao(malha, escoado, lancamento.impressao(conta), resultado_areia.impressao(conta), lido).situacao


@pytest.fixture(scope="module")
def _pronta(tmp_path_factory) -> Path:
    """A pasta do caso com o permanente e, dentro dela, o escoamento no tempo."""
    with pytest.MonkeyPatch.context() as troca:
        imitar(troca)
        troca.setattr(corrida_solver, "LEITURA", 0.0)
        pasta = tmp_path_factory.mktemp("areia_no_tempo") / "caso"
        simular.simular(simular.Pedido(PARADA, 1, False, lambda _l: PARADA), IMITADA, pasta, lambda _a: None, Event())
        _no_tempo(pasta)
    return pasta


@pytest.fixture
def pasta(_pronta, tmp_path, monkeypatch) -> Path:
    monkeypatch.setattr(corrida_solver, "LEITURA", 0.0)
    imitar(monkeypatch)
    return Path(shutil.copytree(_pronta, tmp_path / "caso"))


# ---- os quadros ----------------------------------------------------------------------------------------------------------------------------------
def test_cada_quadro_leva_a_derivada_no_tempo(pasta, monkeypatch):
    """u_k = u_0 + a·t + b·t²: a diferença central dá a derivada exata no meio, e a de um lado só, nas pontas, erra b·Δ."""
    dt = 2.0e-3
    leitor = Leitor(CONTA, pasta, superficie.da_malha(CONTA.malha), ordem_celulas.lugares(CONTA.malha))
    do_disco = leitor.campos(next(iter(tempo_disco.quadros(pasta / tempo_disco.PASTA, escrita_tempo.duracao_do_quadro(CONTA)).values())))
    n = len(do_disco.velocidade)
    a, b = (np.random.default_rng(s).normal(size=(n, 3)) for s in (1, 2))
    u = {f"q{k}": do_disco.velocidade + a * (k * dt) + b * (k * dt) ** 2 for k in range(4)}
    recebidas = []
    monkeypatch.setattr(leitor, "campos", lambda p: replace(do_disco, velocidade=u[p.name]))
    monkeypatch.setattr(leitor, "meio", lambda campos, no_tempo=None: recebidas.append((campos.velocidade, no_tempo)))
    dadas = [v for _meio, v in leitor.meios([Path(f"q{k}") for k in range(4)], dt)]
    for k, (velocidade, no_tempo) in enumerate(recebidas):
        assert np.array_equal(velocidade, u[f"q{k}"]) and np.array_equal(dadas[k], velocidade)
        certa = a + 2.0 * b * (k * dt) + (b * dt if k == 0 else -b * dt if k == 3 else 0.0)
        assert np.allclose(no_tempo, certa, rtol=1e-9, atol=1e-9)


def test_a_derivada_no_tempo_soma_se_a_aceleracao(pasta):
    """Em cada célula e em cada ponto que não é da parede, onde o fluido está sempre parado; a velocidade não muda."""
    leitor = Leitor(CONTA, pasta, superficie.da_malha(CONTA.malha), ordem_celulas.lugares(CONTA.malha))
    do_disco = leitor.campos(next(iter(tempo_disco.quadros(pasta / tempo_disco.PASTA, escrita_tempo.duracao_do_quadro(CONTA)).values())))
    n, c = len(do_disco.velocidade), np.array([3.0, -20.0, 0.7])
    parado, muda = leitor.meio(do_disco), leitor.meio(do_disco, np.tile(c, (n, 1)))
    nos_pontos, nas_celulas = (de_la - de_ca for de_la, de_ca in zip(muda.aceleracao, parado.aceleracao))
    escala = max(np.abs(x).max() for x in parado.aceleracao)
    assert np.allclose(nas_celulas, c, rtol=0.0, atol=1e-12 * escala)
    parede = leitor.medidas.pesos.na_parede
    assert parede.any() and np.abs(nos_pontos[parede]).max() == 0.0 and np.allclose(nos_pontos[~parede], c, rtol=0.0, atol=1e-12 * escala)
    assert all(np.array_equal(x, y) for x, y in zip(muda.velocidade, parado.velocidade))
    # cada célula com a dela, que o solver numera por outra ordem
    dela = np.random.default_rng(5).normal(size=(n, 3)) * escala
    somadas, malha = leitor.meio(do_disco, dela).aceleracao[1] - parado.aceleracao[1], CONTA.malha
    fins = np.cumsum([tubo.n_ao_longo * malha.secao.n_celulas for tubo in malha.tubos])
    por_tubo = [x.reshape(-1, malha.secao.n_celulas, 3) for x in np.split(somadas, fins[:-1])]
    assert np.allclose(leitor.lugares.no_solver(por_tubo), dela, rtol=0.0, atol=1e-10 * escala)


def test_os_graos_recebem_os_quadros_da_janela(pasta, monkeypatch):
    gravado, preparar, lidos, preparados = tempo_disco.ler(pasta), levar_graos.preparar, [], []
    campos = Leitor.campos
    monkeypatch.setattr(Leitor, "campos", lambda self, p: lidos.append(p.name) or campos(self, p))

    def guardar(onde, meios, fisica, duracao=None):
        preparar(onde, meios, fisica, duracao)
        preparados.append((sorted(p.name for p in onde.glob("quadro*")), json.loads((onde / levar_graos.FISICA).read_text("ascii"))["duracao"]))
    monkeypatch.setattr(levar_graos, "preparar", guardar)
    fim = _erodir(pasta, CONTA).gravada
    quais = [k for k in range(gravado.primeiro, gravado.ultimo + 1)]
    assert [round(float(nome) / gravado.quadro) for nome in lidos] == quais and len(quais) == TEMPO.intervalos + 1
    (nomes, duracao), = preparados
    assert len(nomes) == len(quais) and duracao == gravado.quadro
    assert fim.escoamento == (gravado.criada, gravado.ultimo) and fim.numeros.janela > 0.0
    assert erosao_disco.ler(pasta) == fim, "o erro da janela não voltou do registro"


def test_de_quem_e_a_erosao(pasta):
    """A do permanente e a do tempo não se confundem, e uma conta no tempo que andou mais é outra."""
    assert _situacao(pasta, CONTA) == estado.NAO_CALCULADA
    parada = _erodir(pasta, PARADA).gravada
    assert parada.numeros.janela is None and "janela" not in parada.numeros.para_dict()
    assert (_situacao(pasta, PARADA), _situacao(pasta, CONTA)) == (estado.ATUAL, estado.DE_OUTRAS)
    _erodir(pasta, CONTA)
    assert (_situacao(pasta, PARADA), _situacao(pasta, CONTA)) == (estado.DE_OUTRAS, estado.ATUAL)
    outro = replace(tempo_disco.ler(pasta), criada="2027-01-01T00:00:00+00:00")
    tempo_disco.escrever(pasta / tempo_disco.PASTA, outro)
    assert _situacao(pasta, CONTA) == estado.DE_OUTRAS


def test_sem_o_escoamento_no_tempo_a_areia_nao_anda(pasta, monkeypatch):
    shutil.rmtree(pasta / tempo_disco.PASTA)
    with pytest.raises(ErroEntrada) as e:
        _erodir(pasta, CONTA)
    assert e.value.chave == "erro.cfd.sem_escoamento_no_tempo"
    assert _erodir(pasta, PARADA).gravada.numeros is not None


def test_a_impressao_dos_choques_com_o_permanente_e_a_de_antes():
    """Um projeto de antes de haver o escoamento no tempo não perde a erosão dele."""
    sem = replace(PARADA, entradas=replace(PARADA.entradas, tempo=CasoTempo()))
    assert lancamento.impressao(sem) == lancamento.impressao(PARADA) != lancamento.impressao(CONTA)


@pytest.mark.parametrize("juntos", [2, 5, 40])
def test_os_quadros_feitos_ao_mesmo_tempo_sao_os_mesmos(pasta, juntos):
    """Com várias linhas de execução, e mais delas que quadros: na ordem, e iguais ao bit aos feitos um a um."""
    leitor = Leitor(CONTA, pasta, superficie.da_malha(CONTA.malha), ordem_celulas.lugares(CONTA.malha))
    quadros = [p for _k, p in sorted(tempo_disco.quadros(pasta / tempo_disco.PASTA, escrita_tempo.duracao_do_quadro(CONTA)).items())][:7]
    um_a_um = list(leitor.meios(quadros, 1.0e-3))
    juntos_ = list(leitor.meios(quadros, 1.0e-3, juntos))
    assert len(juntos_) == 7
    for (a, u), (b, v) in zip(um_a_um, juntos_):
        assert np.array_equal(u, v) and all(np.array_equal(x, y) for x, y in zip((*a.velocidade, *a.aceleracao, a.junto.excesso),
                                                                             (*b.velocidade, *b.aceleracao, b.junto.excesso)))


def test_um_quadro_ruim_no_meio_dos_outros(pasta):
    """A falha sai daqui, também quando os outros ainda se fazem."""
    leitor = Leitor(CONTA, pasta, superficie.da_malha(CONTA.malha), ordem_celulas.lugares(CONTA.malha))
    quadros = [p for _k, p in sorted(tempo_disco.quadros(pasta / tempo_disco.PASTA, escrita_tempo.duracao_do_quadro(CONTA)).items())][:6]
    (quadros[3] / "U").write_text("estragado", "utf-8")
    with pytest.raises(ErroEntrada) as e:
        list(leitor.meios(quadros, 1.0e-3, 3))
    assert e.value.chave == "erro.cfd.arquivo_do_solver"


def test_sem_espaco_no_disco(pasta, monkeypatch):
    """Nem o escoamento no tempo nem a areia começam a encher um disco em que não cabem, e o que já está nele conta."""
    no_disco, livre = shutil.disk_usage(pasta), 1.0e6
    monkeypatch.setattr(pastas.shutil, "disk_usage", lambda _p: no_disco._replace(free=livre))
    for conta in (lambda: _erodir(pasta, CONTA), lambda: _no_tempo(pasta, do_zero=True)):
        with pytest.raises(ErroEntrada) as e:
            conta()
        assert e.value.chave == "erro.cfd.sem_espaco" and e.value.params["livre"] == 1.0e-3 < e.value.params["precisa"]
    with pytest.raises(ErroEntrada):
        pastas.exigir_espaco(pasta, livre + 1.0)
    pastas.exigir_espaco(pasta, livre)


def test_um_quadro_que_sumiu(pasta):
    gravado = tempo_disco.ler(pasta)
    shutil.rmtree(tempo_disco.quadros(pasta / tempo_disco.PASTA, gravado.quadro)[gravado.primeiro + 3])
    with pytest.raises(ErroEntrada) as e:
        _erodir(pasta, CONTA)
    assert e.value.chave == "erro.cfd.arquivo_do_solver"


# ---- o erro da janela ------------------------------------------------------------------------------------------------------------------------------
def test_o_erro_da_janela_e_o_dos_dez_pedacos():
    intervalos, particula = 40, np.arange(1, 20_001)
    qual, parte = trajetoria_no_tempo.partidas(particula, intervalos)
    pedaco = ((qual + parte) // 4).astype(int)
    w = 1.0 + 0.3 * np.array([1, -1, 1, -1, 1, -1, 1, -1, 1, -1])[pedaco]
    x = np.array([w[pedaco == j].sum() for j in range(10)])
    certo = np.sqrt(((x - x.mean()) ** 2).sum() / 90.0) / x.mean()
    assert erro_da_janela.medir(particula, w, intervalos) == pytest.approx(certo, rel=1e-12) and certo == pytest.approx(0.1, rel=0.01)
    # sem nada que mude no tempo sobra só o acaso das partidas, que a sequência espalha por igual
    assert erro_da_janela.medir(particula, np.ones(len(particula)), intervalos) < 1.0e-3


def _aviso_da_janela(janela, graos):
    pico = PontoErosao(1e-8, graos, 100, 0.1, 0.0, (0.0, 0.0, 0.0), True, False, 30.0, 25.0, 1.0, 0.01)
    n = resultado_areia.NumerosDaErosao(5000, 0, 10, 1e-9, fundo=NoFundo(0.0, 0.0, 0.0), pontos=(pico,), estudo=(), janela=janela)
    return [a.params["erro"] for a in resultado_areia.avisos(n, CasoAreia(erro_pct=5.0), True, 0.0) if a.chave == "aviso.cfd.janela_curta"]


def test_uma_janela_curta_avisa_com_a_parte_que_e_do_escoamento():
    assert _aviso_da_janela(0.13, 0.05) == [pytest.approx(12.0, rel=1e-12)]
    assert _aviso_da_janela(0.054, 0.02) == [pytest.approx(100.0 * np.sqrt(0.054 ** 2 - 0.02 ** 2), rel=1e-12)]


@pytest.mark.parametrize("janela, graos", [(0.04, 0.02), (0.05, 0.05), (0.07, 0.05), (0.03, 0.05), (0.11, 0.08)])
def test_o_acaso_dos_graos_nao_se_diz_da_janela(janela, graos):
    # sqrt(2) x 5 % = 7.07 %; com os grãos em 8 %, 11.3 %: abaixo disso dez pedaços não separam o escoamento do acaso deles
    assert _aviso_da_janela(janela, graos) == []


def test_so_o_acaso_dos_graos_quase_nunca_avisa():
    # dez pedaços com o mesmo valor esperado e só o acaso dos grãos: perto de uma vez em trinta, e não metade delas
    x = 1.0 + 0.05 * np.sqrt(10.0) * np.random.default_rng(1).standard_normal((20_000, 10))
    s = np.sqrt(((x - x.mean(axis=1, keepdims=True)) ** 2).sum(axis=1) / 90.0) / x.mean(axis=1)
    assert np.mean([erro_da_janela.curta(janela, 0.05, 0.05) for janela in s]) == pytest.approx(0.035, abs=0.01)
    assert np.mean(s > 0.05) > 0.4
