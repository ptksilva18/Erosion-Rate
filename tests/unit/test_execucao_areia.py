"""LANÇAR A AREIA e O ESTUDO DE MALHA (execucao/simular_areia.py, estudar_malha.py), do escoamento gravado ao registro da erosão: com o
solver imitado (tests/areia_imitada.py), em qualquer máquina. Com o de verdade, em test_areia_de_verdade.py."""
from __future__ import annotations

import functools
import os
import shutil
from dataclasses import replace
from pathlib import Path
from threading import Event
from types import SimpleNamespace

import numpy as np
import pytest

from core.cfd import campos, caso_disco, conferencia_erosao, dominio, erosao_disco, erosao_impacto, escrita_areia, escrita_escoamento
from core.cfd import dicionario, fluido_do_grao, impactos, injecao_areia, ordem_celulas, resultado_areia, secao_malha, superficie, trajetorias
from core.cfd.caso_areia import CasoAreia
from core.cfd.caso_cfd import CasoCFD
from core.cfd.caso_disco import INTERROMPIDO, PAROU
from core.cfd.contorno import NU_T
from core.cfd.dominio import ResultadoCFD
from core.cfd.erosao_disco import ASSENTOU, ESGOTOU
from core.cfd.malha_bloco import PAREDE, PAREDE_ALVO
from core.dnv import executor
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from execucao import estado, estudar_malha, pastas, simular, simular_areia
from execucao.erros import ErroExecucao, Parado
from execucao.simular_areia import CAMINHOS, DIVIDIR, LANCAR, MEDIR, SEMEAR, Andamento, Pedido
from tests.areia_imitada import VELOCIDADE, Areia, AreiaAndando
from tests.malha_casos import caso
from tests.solver_imitado import IMITADA, Andar, imitar, nu_na_parede, turbulencia, velocidade

DENTRO = 5                 # uma em mil delas
N = 5000                   # menos que o mínimo da tela: aqui se conferem as contas, e não a erosão
FOLGADO = 40.0             # um erro que o pico das partículas imitadas atinge na primeira rodada
APERTADO = 0.1             # e um que ele nunca atinge


def _com(conta: ResultadoCFD, objeto: dict | None = None, **areia) -> ResultadoCFD:
    """A mesma conta, na mesma malha, com outras entradas da areia; `objeto`: na análise de erosão de baixo."""
    return replace(conta, entradas=replace(conta.entradas, areia=replace(conta.entradas.areia, **areia)), caso=replace(conta.caso, **(objeto or {})))


@functools.cache
def _curva() -> ResultadoCFD:
    res = caso("curva")
    return replace(res, entradas=replace(res.entradas, areia=CasoAreia(particulas=N, erro_pct=FOLGADO)))


@pytest.fixture(scope="module")
def _pronta(tmp_path_factory) -> Path:
    """A pasta do caso com o escoamento gravado."""
    with pytest.MonkeyPatch.context() as troca:
        imitar(troca)
        troca.setattr(simular, "LEITURA", 0.0)
        pasta = tmp_path_factory.mktemp("areia") / "caso"
        simular.simular(simular.Pedido(_curva(), 1, False, lambda _l: _curva()), IMITADA, pasta, lambda _aviso: None, Event())
    return pasta


@pytest.fixture
def pasta(_pronta, tmp_path, monkeypatch) -> Path:
    monkeypatch.setattr(simular, "LEITURA", 0.0)
    monkeypatch.setattr(simular_areia, "LEITURA", 0.0)
    return Path(shutil.copytree(_pronta, tmp_path / "caso"))


class _Ouvinte:
    def __init__(self, ao_ouvir=lambda _aviso: None) -> None:
        self.avisos: list = []
        self.ao_ouvir = ao_ouvir

    def __call__(self, aviso) -> None:
        self.avisos.append(aviso)
        self.ao_ouvir(aviso)

    @property
    def passos(self) -> list[str]:
        return [a for a in self.avisos if isinstance(a, str)]

    @property
    def andamentos(self) -> list[Andamento]:
        return [a for a in self.avisos if isinstance(a, Andamento)]


def _erodir(pasta: Path, conta: ResultadoCFD, processos: int = 1, do_zero: bool = False, ouvinte: _Ouvinte | None = None,
            parar: Event | None = None):
    ouvinte = ouvinte or _Ouvinte()
    return simular_areia.erodir(Pedido(conta, processos, do_zero), IMITADA, pasta, ouvinte, parar or Event()), ouvinte


def _estado(pasta: Path, conta: ResultadoCFD) -> estado.EstadoErosao:
    malha = estado.ler(pasta, True, conta.malha.impressao())
    return estado.ler_erosao(malha, estado.ler_escoamento(malha, escrita_escoamento.impressao(conta)), escrita_areia.impressao(conta),
                             resultado_areia.impressao(conta))


def _da_erosao(pasta: Path) -> list[str]:
    return sorted(p.name for p in (pasta / "erosao").iterdir())


# ---- uma corrida inteira ----------------------------------------------------------------------------------------------------------------------
def test_o_solver_recebe_o_fluido_que_o_centro_do_grao_encontra(pasta, monkeypatch):
    """Os campos da iteração, na altura de meio d50 acima da de cada célula (core/cfd/fluido_do_grao.py), nas duas corridas do solver; a
    velocidade de partida das partículas é a deles; e cada face da parede do solver leva o valor dela."""
    escritos, partidas, certo, parte = [], [], escrita_areia.escrever_fluido, injecao_areia.partir

    def escreve(pasta, visto, da_regiao) -> None:
        escritos.append((visto, da_regiao))
        certo(pasta, visto, da_regiao)

    def partir(malha, velocidade, *args):
        partidas.append(velocidade)
        return parte(malha, velocidade, *args)
    monkeypatch.setattr(escrita_areia, "escrever_fluido", escreve)
    monkeypatch.setattr(injecao_areia, "partir", partir)
    imitar(monkeypatch)
    conta = _curva()
    _erodir(pasta, conta)
    malha, lugares, parede = conta.malha, ordem_celulas.lugares(conta.malha), superficie.da_malha(conta.malha)
    q, encostadas, todas = secao_malha.quadrilateros(malha.secao), [], []
    for tubo in malha.tubos:
        p = tubo.secoes()[:, q].mean(axis=2)
        todas.append((p[:-1] + p[1:]) / 2.0)
        encostadas.append(todas[-1][:, :malha.secao.n_volta].reshape(-1, 3))
    centros = lugares.no_solver(todas)
    esperado = fluido_do_grao.ver(malha, lugares, parede, velocidade(centros), {n: turbulencia(centros) for n in ("k", "omega")},
                                  nu_na_parede(np.concatenate(encostadas)), conta.fluido.nu, 0.5e-6 * conta.caso.d_p_um)
    assert len(escritos) == 2
    contorno = dicionario.ler_contorno(pasta / "constant/polyMesh/boundary")
    shutil.copytree(pasta / "constant", pasta / "areia/constant")
    centro_da_face, _normais, _primeira = AreiaAndando._parede(SimpleNamespace(caso=pasta / "areia"))
    for visto, da_regiao in escritos:
        for a, b in ((visto.velocidade, esperado.velocidade), (visto.gradiente, esperado.gradiente), *(
                (visto.turbulencia[n], esperado.turbulencia[n]) for n in ("k", "omega"))):
            assert np.allclose(a, b, rtol=1.0e-9, atol=1.0e-6)
        for regiao, quais in da_regiao.items():
            comeco, n = contorno[regiao]["startFace"], contorno[regiao]["nFaces"]
            assert np.abs(parede.centros[quais] - centro_da_face[comeco:comeco + n]).max() < 1.0e-9
    assert np.allclose(partidas[0], lugares.em_ordem(malha, esperado.velocidade)[0][0], rtol=1.0e-9)


def test_a_viscosidade_de_cada_face_fica_na_face_dela(pasta, monkeypatch):
    """O solver guarda as faces de cada parede na ordem dele, qualquer que ela seja."""
    conta = _curva()
    malha, lugares, parede = conta.malha, ordem_celulas.lugares(conta.malha), superficie.da_malha(conta.malha)
    certo, da_face = campos.ler, np.random.default_rng(3).uniform(1.0e-5, 9.0e-5, len(parede))
    mistura = np.random.default_rng(4).permutation(len(parede))
    da_regiao = {PAREDE: mistura[:700], PAREDE_ALVO: mistura[700:]}

    def ler(arquivo):
        campo = certo(arquivo)
        return replace(campo, paredes={r: da_face[quais] for r, quais in da_regiao.items()}) if arquivo.name == NU_T else campo
    monkeypatch.setattr(campos, "ler", ler)
    recebidas, ver = [], fluido_do_grao.ver
    monkeypatch.setattr(fluido_do_grao, "ver", lambda *args: recebidas.append(args[5]) or ver(*args))
    iteracao = max((p for p in pasta.iterdir() if p.name.isdigit()), key=lambda p: int(p.name))
    simular_areia.ler_fluido(conta, iteracao, lugares, parede, da_regiao)
    assert np.array_equal(recebidas[0], da_face)


def test_um_grao_maior_que_o_tubo_aguenta_diz_isso(pasta, monkeypatch):
    imitar(monkeypatch)
    with pytest.raises(ErroEntrada) as erro:
        _erodir(pasta, _com(_curva(), {"d_p_um": 6.0e4}))
    assert erro.value.chave == "erro.cfd.grao_grande" and not (pasta / "areia").exists()


@pytest.mark.parametrize("processos", [1, 2, 3])
def test_do_escoamento_ao_mapa(pasta, monkeypatch, processos):
    """O choque imitado cai no centro da face em que bate: lido de volta, com um processo ou com vários, ele tem de estar na face que tem
    aquele centro, com o ângulo que fez com ela."""
    solver, conta = imitar(monkeypatch), _curva()
    fim, ouvinte = _erodir(pasta, conta, processos)
    g = fim.gravada
    assert (g.fim, g.rodadas, g.lancadas, g.dentro) == (ASSENTOU, 1, N, 0) and erosao_disco.ler(pasta) == g
    assert ouvinte.passos == [SEMEAR, SEMEAR, *([DIVIDIR] if processos > 1 else []), LANCAR, MEDIR, CAMINHOS]
    # as trajetórias, à parte, correm num processo só
    assert [(c[0], n) for c, n in zip(solver.chamadas, solver.processos)] == [
        *([("decomposePar", 1)] if processos > 1 else []), (escrita_areia.SOLVER, processos), (escrita_areia.SOLVER, 1)]
    parede, i = superficie.da_malha(conta.malha), impactos.ler(erosao_disco.choques(pasta, 1))
    assert len(i) == g.numeros.impactos > 0.5 * N
    assert np.allclose(i.posicao, parede.centros[i.face], atol=1.0e-9 * conta.caso.d), "um choque voltou noutra face"
    c = erosao_impacto.calcular(i, parede, erosao_impacto.resposta(conta.caso), N)
    assert np.allclose(np.degrees(c.angulo), 30.0, atol=1.0e-6) and np.allclose(c.velocidade, VELOCIDADE, rtol=1.0e-9)
    # o mapa e os caminhos no disco são os da conta; nada do solver sobra, e o que há é tudo do programa
    lido = resultado_areia.ler(pasta / "erosao/mapa.npz", len(parede))
    assert np.array_equal(lido.no_disco, fim.mapa.no_disco) and lido.no_disco.max() == g.numeros.pico.e_lm
    assert len(trajetorias.ler(pasta / "erosao/trajetorias.npz")) == trajetorias.QUANTAS
    assert _da_erosao(pasta) == ["choques1.npz", "erosao.json", "mapa.npz", "trajetorias.npz"] and not (pasta / "areia").exists()
    assert (pasta / f"log.{escrita_areia.SOLVER}").is_file() and pastas.do_programa(pasta)
    assert _estado(pasta, conta) == estado.EstadoErosao(estado.ATUAL, g)


def test_o_numero_de_processos_nao_muda_o_resultado(pasta, monkeypatch, tmp_path):
    imitar(monkeypatch)
    outra = Path(shutil.copytree(pasta, tmp_path / "outra"))
    um, tres = _erodir(pasta, _curva(), 1)[0].gravada, _erodir(outra, _curva(), 3)[0].gravada
    assert um.numeros == tres.numeros


def test_o_andamento_das_particulas(pasta, monkeypatch):
    imitar(monkeypatch, areia=Areia(por_olhada=5, demora=2))
    _fim, ouvinte = _erodir(pasta, _com(_curva(), erro_pct=APERTADO, rodadas=2))
    primeira = [a for a in ouvinte.andamentos if a.rodada == 1]
    assert [a.lancadas for a in primeira][:3] == [0, 0, 0] and primeira[-1].lancadas == N == primeira[-1].fora
    assert all(0 <= a.fora <= a.lancadas <= a.total == N and a.ultima == 2 for a in ouvinte.andamentos)
    assert all(a.numeros is None for a in primeira)
    segunda = [a for a in ouvinte.andamentos if a.rodada == 2]
    assert segunda and all(a.numeros.lancadas == N for a in segunda), "a segunda rodada mostra o que a primeira deu"


# ---- rodada por rodada ------------------------------------------------------------------------------------------------------------------------
def test_as_rodadas_continuam_a_sequencia(pasta, monkeypatch):
    solver, conta = imitar(monkeypatch), _com(_curva(), erro_pct=APERTADO, rodadas=2)
    partidas, partir = [], injecao_areia.partir
    monkeypatch.setattr(injecao_areia, "partir", lambda malha, u, primeira, n, *resto: (
        partidas.append((primeira, n)), partir(malha, u, primeira, n, *resto))[1])
    fim, _ = _erodir(pasta, conta)
    assert (fim.gravada.fim, fim.gravada.rodadas, fim.gravada.lancadas) == (ESGOTOU, 2, 2 * N)
    # as da segunda são outras: as mesmas outra vez não juntariam nada, e o erro calculado cairia assim mesmo
    assert partidas == [(1, N), (N + 1, N), (1, trajetorias.QUANTAS)]
    partes = [impactos.ler(erosao_disco.choques(pasta, k)) for k in (1, 2)]
    assert partes[0].particula.max() <= N < partes[1].particula.min() and partes[1].particula.max() <= 2 * N
    # continuar faz outras tantas, a partir de onde ela parou, e os caminhos já estavam feitos
    solver.chamadas.clear()
    fim, ouvinte = _erodir(pasta, conta, 2)
    assert (fim.gravada.fim, fim.gravada.rodadas, fim.gravada.lancadas) == (ESGOTOU, 4, 4 * N)
    assert {a.rodada for a in ouvinte.andamentos} == {3, 4} and {a.ultima for a in ouvinte.andamentos} == {4}
    assert ouvinte.passos[:2] == [SEMEAR, MEDIR], "as rodadas de antes medem-se antes de lançar outra"
    assert [c[0] for c in solver.chamadas] == ["decomposePar", escrita_areia.SOLVER] * 2 and CAMINHOS not in ouvinte.passos
    assert impactos.ler(erosao_disco.choques(pasta, 3)).particula.min() > 2 * N and partidas[3:] == [(2 * N + 1, N), (3 * N + 1, N)]
    # com mais partículas o erro cai com a raiz do número delas, e a medida é a de todas juntas
    juntos = impactos.juntar([impactos.ler(erosao_disco.choques(pasta, k)) for k in range(1, 5)])
    assert len(juntos) == fim.gravada.numeros.impactos
    erros = {a.particulas: a.erro for a in fim.gravada.numeros.estudo}
    assert erros[4 * N] == pytest.approx(erros[N] / 2.0, rel=0.25)


def test_a_primeira_celula_da_entrada_da_a_velocidade(pasta, monkeypatch):
    """A partícula parte com a velocidade do campo do solver na célula da entrada em que está."""
    imitar(monkeypatch)
    vistas = []
    partir = injecao_areia.partir
    monkeypatch.setattr(injecao_areia, "partir", lambda malha, u, *resto: (vistas.append(u), partir(malha, u, *resto))[1])
    _erodir(pasta, _curva())
    # o escoamento imitado é uma conta do lugar da célula: u_x = 20 + 2·x, no meio da primeira camada
    malha = _curva().malha
    x = float(np.mean(malha.tubos[0].secoes(slice(0, 2))[:, :, 0]))
    assert np.allclose(vistas[0][:, 0], 20.0 + 2.0 * x, atol=1.0e-6) and len(vistas[0]) == malha.secao.n_celulas


def test_outro_material_so_se_mede_de_novo(pasta, monkeypatch):
    """O K a dobrar dá o dobro da erosão nos mesmos choques, sem abrir o solver."""
    solver, conta = imitar(monkeypatch), _com(_curva(), dict(material="usuario", mat_rho_t=7800.0, mat_k=2.0e-9, mat_n=2.6))
    antes = _erodir(pasta, conta)[0].gravada
    solver.chamadas.clear()
    outra = _com(conta, dict(mat_k=4.0e-9))
    assert _estado(pasta, outra).situacao == estado.OUTRA_MEDIDA
    fim, ouvinte = _erodir(pasta, outra)
    assert solver.chamadas == [] and ouvinte.passos == [SEMEAR, MEDIR] and fim.gravada.lancadas == N
    assert fim.gravada.numeros.pico.e_lm == pytest.approx(2.0 * antes.numeros.pico.e_lm, rel=1.0e-12)
    assert _estado(pasta, outra).situacao == estado.ATUAL and _estado(pasta, conta).situacao == estado.OUTRA_MEDIDA
    # um disco maior dilui o pico
    largo = _com(outra, disco_d=0.3)
    assert _erodir(pasta, largo)[0].gravada.numeros.pico.e_lm < fim.gravada.numeros.pico.e_lm and solver.chamadas == []


@pytest.mark.parametrize("mudar", [dict(e_normal=0.8), dict(turbulencia=False), dict(espalhamento=0.0)])
def test_outra_areia_comeca_do_zero(pasta, monkeypatch, mudar):
    solver = imitar(monkeypatch)
    _erodir(pasta, _com(_curva(), erro_pct=APERTADO, rodadas=2))
    solver.chamadas.clear()
    outra = _com(_curva(), **mudar)
    assert _estado(pasta, outra).situacao == estado.DE_OUTRAS
    fim, _ = _erodir(pasta, outra)
    assert fim.gravada.rodadas == 1 and _da_erosao(pasta) == ["choques1.npz", "erosao.json", "mapa.npz", "trajetorias.npz"]
    assert [c[0] for c in solver.chamadas] == [escrita_areia.SOLVER] * 2, "os caminhos eram os da areia de antes"


def test_do_zero_e_uma_rodada_que_sumiu(pasta, monkeypatch):
    imitar(monkeypatch)
    conta = _com(_curva(), erro_pct=APERTADO, rodadas=2)
    _erodir(pasta, conta)
    assert _erodir(pasta, conta, do_zero=True)[0].gravada.rodadas == 2
    # sem a primeira, a sequência ficaria com um buraco: começa outra vez
    erosao_disco.choques(pasta, 1).unlink()
    assert _erodir(pasta, conta)[0].gravada.rodadas == 2
    (pasta / "erosao/erosao.json").write_text("{", "utf-8")
    assert _estado(pasta, conta).situacao == estado.ILEGIVEL
    assert _erodir(pasta, conta)[0].gravada.rodadas == 2


def test_uma_queda_no_meio_nao_perde_as_rodadas_feitas(pasta, monkeypatch):
    """O programa caiu na terceira rodada: o registro diz que ela não acabou, com as duas que valem."""
    imitar(monkeypatch)
    conta = _com(_curva(), erro_pct=APERTADO, rodadas=2)
    g = _erodir(pasta, conta)[0].gravada
    erosao_disco.escrever(pasta, replace(g, fim=INTERROMPIDO, numeros=None))
    assert _estado(pasta, conta).gravada.numeros is None
    fim, _ = _erodir(pasta, replace(conta, entradas=replace(conta.entradas, areia=replace(conta.entradas.areia, rodadas=1))))
    assert (fim.gravada.fim, fim.gravada.rodadas) == (ESGOTOU, 3)


# ---- parar ----------------------------------------------------------------------------------------------------------------------------------------
def _parar_na(rodada: int, parar: Event) -> _Ouvinte:
    def ouvir(aviso) -> None:
        if isinstance(aviso, Andamento) and aviso.rodada == rodada and aviso.lancadas:
            parar.set()
    return _Ouvinte(ouvir)


def test_parar_na_primeira_rodada_nao_deixa_nada(pasta, monkeypatch):
    imitar(monkeypatch)
    parar, antes = Event(), {p.name for p in pasta.iterdir()}
    with pytest.raises(Parado):
        _erodir(pasta, _curva(), ouvinte=_parar_na(1, parar), parar=parar)
    assert {p.name for p in pasta.iterdir()} == antes | {f"log.{escrita_areia.SOLVER}"}
    assert _estado(pasta, _curva()).situacao == estado.NAO_CALCULADA


def test_parar_na_segunda_guarda_a_primeira(pasta, monkeypatch):
    imitar(monkeypatch)
    conta, parar = _com(_curva(), erro_pct=APERTADO, rodadas=3), Event()
    fim, ouvinte = _erodir(pasta, conta, ouvinte=_parar_na(2, parar), parar=parar)
    assert (fim.gravada.fim, fim.gravada.rodadas, fim.gravada.lancadas) == (PAROU, 1, N) and fim.gravada.numeros.pico is not None
    assert not (pasta / "areia").exists() and CAMINHOS not in ouvinte.passos and "trajetorias.npz" not in _da_erosao(pasta)
    fim, ouvinte = _erodir(pasta, conta)
    assert fim.gravada.rodadas == 4 and "trajetorias.npz" in _da_erosao(pasta)


# ---- o que falha ---------------------------------------------------------------------------------------------------------------------------------------
def _falha(pasta: Path, conta: ResultadoCFD, **como) -> ErroEntrada:
    with pytest.raises(ErroEntrada) as erro:
        _erodir(pasta, conta, **como)
    return erro.value


@pytest.mark.parametrize("areia, chave", [
    (Areia(cai=True), "erro.cfd.passo"), (Areia(perdidas=7), "erro.cfd.particulas_perdidas"), (Areia(sem_choques=True), "erro.cfd.arquivo_do_solver")])
def test_uma_falha_na_primeira_rodada(pasta, monkeypatch, areia, chave):
    imitar(monkeypatch, areia=areia)
    erro = _falha(pasta, _curva())
    assert erro.chave == chave and not (pasta / "erosao").exists() and not (pasta / "areia").exists()
    if areia.perdidas:
        assert erro.params["n"] == 7
    if areia.cai:
        assert "FOAM FATAL" in erro.params["final"] and Path(erro.params["log"]).read_text("utf-8").startswith("-->")


def test_uma_falha_na_segunda_guarda_a_primeira(pasta, monkeypatch):
    solver = imitar(monkeypatch)
    conta = _com(_curva(), erro_pct=APERTADO, rodadas=3)

    def ouvir(aviso) -> None:
        if isinstance(aviso, Andamento) and aviso.rodada == 2:
            solver.areia.cai = True
    assert _falha(pasta, conta, ouvinte=_Ouvinte(ouvir)).chave == "erro.cfd.passo"
    g = erosao_disco.ler(pasta)
    assert (g.fim, g.rodadas) == (PAROU, 1) and g.numeros.pico is not None
    assert _estado(pasta, conta).situacao == estado.ATUAL and not (pasta / "areia").exists()


def test_uma_falha_nos_caminhos_nao_desfaz_a_erosao(pasta, monkeypatch):
    imitar(monkeypatch)

    def ruim(*_args):
        raise OSError("disco cheio")
    monkeypatch.setattr(trajetorias, "ler_do_solver", ruim)
    fim, _ = _erodir(pasta, _curva())
    assert fim.gravada.fim == ASSENTOU and "trajetorias.npz" not in _da_erosao(pasta) and erosao_disco.ler(pasta) == fim.gravada


def test_particulas_que_nao_saem(pasta, monkeypatch):
    """Até uma em mil pode ficar; mais que isso, a rodada vai até o tempo máximo dela e o resultado diz quantas ficaram."""
    imitar(monkeypatch, areia=Areia(dentro=DENTRO))
    fim, ouvinte = _erodir(pasta, _curva())
    poucas = fim.gravada
    assert poucas.dentro == DENTRO and "areia_dentro" not in str(resultado_areia.avisos(poucas.numeros, CasoAreia(), True, 0.0))
    assert len(ouvinte.andamentos) < 10, "a rodada acaba quando quase todas saíram"
    imitar(monkeypatch, areia=Areia(dentro=DENTRO + 1))
    muitas, ouvinte = _erodir(pasta, _curva(), do_zero=True)
    assert muitas.gravada.dentro == DENTRO + 1 and len(ouvinte.andamentos) > 150
    assert "areia_dentro" in str(resultado_areia.avisos(muitas.gravada.numeros, CasoAreia(), True, 0.0))


def test_sem_escoamento_nao_ha_erosao(pasta, monkeypatch):
    solver = imitar(monkeypatch)
    e = _curva().entradas
    outro = replace(_curva(), entradas=replace(e, escoamento=replace(e.escoamento, rugosidade_um=50.0)))
    assert _falha(pasta, outro).chave == "erro.cfd.sem_escoamento"
    assert _falha(pasta.with_name("nenhuma"), _curva()).chave == "erro.cfd.sem_escoamento" and solver.chamadas == []


@pytest.mark.parametrize("do_zero", [True, False])
def test_outro_escoamento_leva_a_erosao(pasta, monkeypatch, do_zero):
    """Outro escoamento, do começo ou continuado, muda os campos em que as partículas andaram: a erosão sai com os de antes."""
    imitar(monkeypatch)
    _erodir(pasta, _curva())
    e = _curva().entradas
    mais = replace(_curva(), entradas=replace(e, escoamento=replace(e.escoamento, residuo=1.0e-7)))
    simular.simular(simular.Pedido(mais, 1, do_zero, lambda _l: mais), IMITADA, pasta, lambda _aviso: None, Event())
    assert not (pasta / "erosao").exists() and _estado(pasta, _curva()).situacao == estado.NAO_CALCULADA


def test_a_erosao_de_outro_escoamento_nao_vale(pasta, monkeypatch):
    imitar(monkeypatch)
    g = _erodir(pasta, _curva())[0].gravada
    erosao_disco.escrever(pasta, replace(g, escoamento=(g.escoamento[0], g.escoamento[1] + 50)))
    assert _estado(pasta, _curva()).situacao == estado.DE_OUTRAS
    fim, _ = _erodir(pasta, _curva())
    assert fim.gravada.rodadas == 1 and _estado(pasta, _curva()).situacao == estado.ATUAL


def test_um_disco_que_nao_liga_arquivos(pasta, monkeypatch):
    """Onde o sistema não deixa dois nomes para um arquivo (um disco de rede, um pendrive), a malha e os campos se copiam."""
    imitar(monkeypatch)

    def nao_deixa(*_args):
        raise OSError("não suportado")
    monkeypatch.setattr(os, "link", nao_deixa)
    assert _erodir(pasta, _curva())[0].gravada.fim == ASSENTOU and (pasta / "constant/polyMesh/points").is_file()


# ---- o estudo de malha -----------------------------------------------------------------------------------------------------------------------------------
def _outra(entradas: CasoCFD, objeto: Caso) -> ResultadoCFD:
    return dominio.calcular(entradas, objeto, executor.calcular(objeto))


def _estudar(pasta: Path, conta: ResultadoCFD, ouvinte=None, parar=None):
    ouvinte = ouvinte or _Ouvinte()
    pedido = estudar_malha.Pedido(conta, lambda res: 1 if res.malha.n_celulas < 20_000 else 2, lambda entradas: _outra(entradas, conta.caso))
    return estudar_malha.estudar(pedido, IMITADA, pasta, ouvinte, parar or Event()), ouvinte


def test_as_tres_malhas(pasta, monkeypatch, tmp_path):
    solver, conta = imitar(monkeypatch), _curva()
    g = _erodir(pasta, conta)[0].gravada
    estudo, ouvinte = _estudar(pasta, conta)
    assert len(estudo.niveis) == 3 and sorted(p.name for p in tmp_path.iterdir()) == ["caso", "caso.mesh2", "caso.mesh3"]
    celulas = [n.celulas for n in estudo.niveis]
    malhas = [a for a in ouvinte.avisos if isinstance(a, estudar_malha.Malha)]
    assert [m.nivel for m in malhas] == [1, 2] and [conta.malha.n_celulas, *(m.conta.malha.n_celulas for m in malhas)] == celulas
    assert celulas[0] > celulas[1] > celulas[2] and estudo.niveis[0].pico == g.numeros.pico.e_lm
    for i, nivel in enumerate(estudo.niveis):
        dela = erosao_disco.ler(pasta if i == 0 else tmp_path / f"caso.mesh{i + 1}")
        assert dela.numeros.pico.e_lm == nivel.pico and dela.numeros.pico.erro == nivel.erro
        assert nivel.inteiro
    # o registro da análise ganha só o estudo, e ele é o dela
    agora = erosao_disco.ler(pasta)
    assert replace(agora, estudo=None) == g and agora.estudo == estudo and conferencia_erosao.estudo_atual(conta, agora)
    assert not conferencia_erosao.estudo_atual(_com(conta, dict(material="aluminio")), agora)
    # de novo: nada se refaz
    solver.chamadas.clear()
    assert _estudar(pasta, conta)[0] == estudo and solver.chamadas == []


def test_uma_malha_que_precisou_de_mais_saida_nao_se_refaz(pasta, monkeypatch, tmp_path):
    """A primeira das mais grossas teve refluxo, e a saída dela se alongou: a pasta tem outra malha que a pedida, e é ela que vale."""
    solver = imitar(monkeypatch, andar=Andar(refluxo=lambda _i: 0.03 if [c[0] for c in solver.chamadas].count("blockMesh") == 1 else 0.0))
    conta = _curva()
    _erodir(pasta, conta)
    estudo, ouvinte = _estudar(pasta, conta)
    longe = [a for a in ouvinte.avisos if isinstance(a, simular.Alongada)]
    assert len(longe) == 1 and [c[0] for c in solver.chamadas].count("blockMesh") == 3
    lido = caso_disco.ler_escoamento(tmp_path / "caso.mesh2")
    assert [t[0] for t in lido.tentativas] == [simular.saida_d(conta)] and lido.numeros.refluxo == 0.0
    solver.chamadas.clear()
    assert _estudar(pasta, conta)[0] == estudo and solver.chamadas == []


def test_o_escoamento_de_uma_malha_que_nao_convergiu_continua(pasta, monkeypatch, tmp_path):
    """Como o da análise: rodar o estudo de novo dá mais iterações a ele, e a areia dele se lança outra vez."""
    solver, conta = imitar(monkeypatch), _curva()
    _erodir(pasta, conta)
    _estudar(pasta, conta)
    dela = tmp_path / "caso.mesh3"
    escoado = caso_disco.ler_escoamento(dela)
    caso_disco.escrever_registro(dela, caso_disco.ler_registro(dela), replace(escoado, fim=caso_disco.ESGOTOU))
    solver.chamadas.clear()
    estudo, _ = _estudar(pasta, conta)
    corridas = [c[0] for c in solver.chamadas if c[0] in ("simpleFoam", escrita_areia.SOLVER)]
    assert corridas == ["simpleFoam", *[escrita_areia.SOLVER] * (erosao_disco.ler(dela).rodadas + 1)], "as rodadas e os caminhos"
    assert caso_disco.ler_escoamento(dela).iteracao > escoado.iteracao and estudo.niveis[2].inteiro


def test_medir_de_novo_guarda_o_estudo_no_registro(pasta, monkeypatch):
    """O estudo é de outra medida, e a tela o diz; mas ele não some do registro enquanto o escoamento for o mesmo."""
    imitar(monkeypatch)
    _erodir(pasta, _curva())
    estudo, _ = _estudar(pasta, _curva())
    outra = _com(_curva(), dict(material="aluminio"))
    g = _erodir(pasta, outra)[0].gravada
    assert g.estudo == estudo and not conferencia_erosao.estudo_atual(outra, g)
    assert _erodir(pasta, _curva())[0].gravada.estudo == estudo


def test_parar_o_estudo_guarda_as_malhas_prontas(pasta, monkeypatch):
    imitar(monkeypatch)
    _erodir(pasta, _curva())
    parar = Event()

    def ouvir(aviso) -> None:
        if isinstance(aviso, estudar_malha.Malha) and aviso.nivel == 2:
            parar.set()
    with pytest.raises(Parado):
        _estudar(pasta, _curva(), _Ouvinte(ouvir), parar)
    g = erosao_disco.ler(pasta)
    assert len(g.estudo.niveis) == 2 and g.fim == ASSENTOU
    assert len(_estudar(pasta, _curva())[0].niveis) == 3


def test_parar_no_meio_da_areia_de_uma_malha_nao_a_conta(pasta, monkeypatch):
    """A segunda rodada da malha 3 parada: o que ela já tem não é o pico dela, e o estudo fica com as duas prontas."""
    imitar(monkeypatch)
    conta, parar, malha = _com(_curva(), erro_pct=APERTADO, rodadas=2), Event(), []
    _erodir(pasta, conta)

    def ouvir(aviso) -> None:
        if isinstance(aviso, estudar_malha.Malha):
            malha.append(aviso.nivel)
        elif isinstance(aviso, Andamento) and malha[-1:] == [2] and aviso.rodada == 2 and aviso.lancadas:
            parar.set()
    with pytest.raises(Parado):
        _estudar(pasta, conta, _Ouvinte(ouvir), parar)
    assert parar.is_set() and len(erosao_disco.ler(pasta).estudo.niveis) == 2
    parada = erosao_disco.ler(pasta.with_name(pasta.name + ".mesh3"))
    assert (parada.fim, parada.lancadas) == (PAROU, N)
    estudo, _ = _estudar(pasta, conta)
    assert len(estudo.niveis) == 3 and erosao_disco.ler(pasta.with_name(pasta.name + ".mesh3")).lancadas == 3 * N


def test_o_estudo_precisa_da_erosao(pasta, monkeypatch):
    imitar(monkeypatch)
    with pytest.raises(ErroExecucao) as erro:
        _estudar(pasta, _curva())
    assert erro.value.chave == "erro.cfd.sem_erosao"
    # de outra medida também não: o pico da primeira malha não seria comparável
    _erodir(pasta, _curva())
    with pytest.raises(ErroExecucao) as erro:
        _estudar(pasta, _com(_curva(), dict(material="aluminio")))
    assert erro.value.chave == "erro.cfd.sem_erosao"


def test_um_estudo_sem_erosao_nenhuma(pasta, monkeypatch):
    imitar(monkeypatch, areia=Areia(batem=0.0))
    fim, _ = _erodir(pasta, _curva())
    assert fim.gravada.numeros.pico is None and fim.gravada.fim == ESGOTOU and fim.gravada.numeros.impactos == 0
    with pytest.raises(ErroExecucao) as erro:
        _estudar(pasta, _curva())
    assert erro.value.chave == "erro.cfd.estudo_sem_erosao"
