"""OS GRÃOS EM VÁRIOS PROCESSOS (execucao/levar_graos.py), com processos de verdade: os mesmos choques com qualquer número deles, parar, e o que o
programa diz quando um deles cai. A física de cada grão está em test_cfd_trajetoria.py."""
from __future__ import annotations

import json
import math
from contextlib import suppress
from dataclasses import asdict, fields, replace
from pathlib import Path
from threading import Event

import numpy as np
import psutil
import pytest

from core.cfd import areia_no_fundo, meio_disco, tetraedros
from core.cfd.contorno import K, OMEGA
from core.cfd.impactos import Chegadas, Impactos
from core.cfd.injecao_areia import Graos
from core.cfd.meio_do_grao import Meio
from core.cfd.ricochete import GRANT_TABAKOFF
from core.cfd.trajetoria import Caminhada, Fisica
from core.cfd.trajetoria_no_tempo import CaminhadaNoTempo
from execucao import levar_graos
from execucao.erros import ErroExecucao, Parado
from tests.graos_util import FISICA, Escoamento, graos
from tests.malha_casos import GROSSA, isolado

N, U = 300, 10.0
AREIA = replace(FISICA, rho=30.0, mu=1.5e-5, turbulencia=True, modelo=GRANT_TABAKOFF, aspereza=math.radians(3.0), peso=(0.0, 0.0, -9.80665),
                chegada=areia_no_fundo.camada_de_chegada(isolado("curva", GROSSA, l_montante_d=1.0).malha))


@pytest.fixture(scope="module")
def curva() -> tuple[Meio, Graos, float]:
    """Um escoamento uniforme com redemoinhos numa curva, e grãos na entrada dela."""
    res = isolado("curva", GROSSA, l_montante_d=1.0)
    e = Escoamento(res.malha, lambda y: 0.0 * y + U, no_eixo=U, k=1.0)
    e.turbulencia[OMEGA][:] = 500.0
    assert (e.turbulencia[K] == 1.0).all()
    tubo, r = res.malha.tubos[0], np.random.default_rng(5)
    centro, t, e1, e2 = tubo.varredura.triedros(tubo.estacoes[:2].mean(keepdims=True))[0]
    lado = r.uniform(-0.6, 0.6, (N, 2)) * tubo.raios[0]
    partem = graos(np.full(N, res.malha.secao.n_celulas - 1), centro + lado[:, :1] * e1 + lado[:, 1:] * e2, U * t, r.uniform(1.0e-4, 2.0e-4, N))
    return e.meio(1.0e-4, 1.0e-4), partem, res.caso.d


@pytest.fixture
def pasta(tmp_path, curva, monkeypatch) -> Path:
    monkeypatch.setattr(levar_graos, "LEITURA", 0.05)
    levar_graos.preparar(tmp_path / "areia", curva[:1], AREIA)
    return tmp_path / "areia"


def _filhos() -> list[int]:
    """A parte de cada processo vivo que leva grãos. No Windows cada um conta por dois: o Python de um ambiente virtual abre o de base, com a mesma
    linha de comando."""
    partes = []
    for processo in psutil.Process().children(recursive=True):
        with suppress(psutil.NoSuchProcess):                        # acabou entre uma pergunta e a outra
            linha = processo.cmdline()
            if levar_graos.__name__ in linha:
                partes.append(int(linha[linha.index(levar_graos.__name__) + 2]))
    return partes


def _iguais(a: Impactos | Chegadas, b: Impactos | Chegadas) -> bool:
    return type(a) is type(b) and all(np.array_equal(getattr(a, campo.name), getattr(b, campo.name)) for campo in fields(a))


def test_o_meio_vai_ao_disco_e_volta(tmp_path, curva):
    meio = curva[0]
    densidade = tuple(np.linspace(40.0, 60.0, len(campo))[:, None] for campo in meio.velocidade)
    for nome, este, faltam in (("turbulento", meio, {"densidade"}), ("laminar", replace(meio, turbulencia=None), {"turbulencia", "densidade"}),
                               ("que_comprime", replace(meio, densidade=densidade), set())):
        (tmp_path / nome).mkdir()
        meio_disco.gravar(tmp_path / nome, este)
        lido = meio_disco.abrir(tmp_path / nome)
        for parte in ("tetra", "junto"):
            for campo in fields(getattr(este, parte)):
                antes, depois = getattr(getattr(este, parte), campo.name), getattr(getattr(lido, parte), campo.name)
                assert np.array_equal(antes, depois) and antes.dtype == depois.dtype, (parte, campo.name)
        for campo in meio_disco.CAMPOS:
            antes, depois = getattr(este, campo), getattr(lido, campo)
            assert (antes is None) == (depois is None) == (campo in faltam)
            assert antes is None or all(np.array_equal(a, b) for a, b in zip(antes, depois))
    assert isinstance(lido.tetra, tetraedros.Tetraedros)


@pytest.mark.parametrize("comprime", [True, False])
@pytest.mark.parametrize("turbulento", [True, False])
def test_quanto_ele_ocupa_no_disco(tmp_path, curva, turbulento, comprime):
    """O que se diz antes de começar é o que os arquivos dos quadros têm, fora o cabeçalho de cada um."""
    meio = curva[0] if turbulento else replace(curva[0], turbulencia=None)
    if comprime:
        meio = replace(meio, densidade=tuple(np.ones((len(campo), 1)) for campo in meio.velocidade))
    (tmp_path / "meio").mkdir()
    for k in range(2):
        meio_disco.gravar(tmp_path / "meio", meio, k)
    arquivos = [np.load(a) for a in (tmp_path / "meio").glob("quadro*/*.npy")]
    assert meio_disco.espaco(isolado("curva", GROSSA, l_montante_d=1.0).malha, turbulento, 2, comprime) == sum(a.nbytes for a in arquivos) > 0


@pytest.mark.parametrize("processos", [1, 3])
def test_os_choques_nao_dependem_de_quantos_processos_sao(pasta, curva, processos):
    """São, ao bit, os da mesma conta feita aqui, numa leva só."""
    aqui = Caminhada(curva[0], AREIA)
    aqui.andar(curva[1], lambda _p, _a: None)
    dito = []
    levados, dentro = levar_graos.levar(pasta, curva[1], processos, lambda partiram, acabaram: dito.append((partiram, acabaram)), Event())
    assert len(levados.choques) > N and _iguais(levados.choques, aqui.resultado()) and dentro == aqui.ficaram == 0
    assert levados.chegadas.particula.tolist() == list(range(1, N + 1)) and _iguais(levados.chegadas, aqui.chegadas())
    assert dito[-1] == (N, N) and all(a[0] <= b[0] and a[1] <= b[1] for a, b in zip(dito, dito[1:]))
    assert all(acabaram <= partiram <= N for partiram, acabaram in dito) and not _filhos()


def test_os_que_nao_sairam_somam_se_em_todos_os_processos(pasta, curva):
    """Cada um segue os seus até a idade máxima, aqui curta: uma parte dos grãos já saiu e a outra ainda está no tubo."""
    curta = replace(AREIA, idade_maxima=0.207)
    (pasta / levar_graos.FISICA).write_text(json.dumps({"fisica": asdict(curta), "duracao": None}), "ascii")
    aqui = Caminhada(curva[0], curta)
    aqui.andar(curva[1], lambda _p, _a: None)
    levados, dentro = levar_graos.levar(pasta, curva[1], 3, lambda _p, _a: None, Event())
    de_cada_um = [int(np.load(pasta / f"ficaram{j}.npy")) for j in range(3)]
    assert min(de_cada_um) > 0 and dentro == sum(de_cada_um) == aqui.ficaram < N and _iguais(levados.choques, aqui.resultado())


def test_mais_processos_do_que_graos(pasta, curva):
    poucos = curva[1].parte(slice(0, 2))
    um, tres = (levar_graos.levar(pasta, poucos, n, lambda _p, _a: None, Event())[0].choques for n in (1, 3))
    assert _iguais(um, tres) and set(um.particula) <= {1, 2}


def test_parar_encerra_todos(pasta, curva):
    parar, vezes = Event(), []

    def contar(_partiram: int, _acabaram: int) -> None:
        vezes.append(set(_filhos()))
        parar.set()

    with pytest.raises(Parado):
        levar_graos.levar(pasta, curva[1], 2, contar, parar)
    assert vezes == [{0, 1}] and not _filhos()


def test_um_processo_que_cai_diz_por_que(pasta, curva):
    """O texto que ele deixou vai para o lado da pasta, que sai no fim da conta."""
    (pasta / levar_graos.FISICA).write_text("{", "ascii")
    with pytest.raises(ErroExecucao) as erro:
        levar_graos.levar(pasta, curva[1], 2, lambda _p, _a: None, Event())
    guardado = pasta.parent / levar_graos.LOG
    assert erro.value.chave == "erro.cfd.graos" and erro.value.params["log"] == str(guardado) and erro.value.params["codigo"] == "1"
    assert "Error" in erro.value.params["final"] and "Traceback" in guardado.read_text("utf-8") and not _filhos()


def test_empacotado_quem_leva_e_o_executavel_dos_graos(monkeypatch, tmp_path):
    """Empacotado, `sys.executable` é o programa: abri-lo com -m abriria outra janela dele em vez de levar os grãos."""
    monkeypatch.setattr(levar_graos.sys, "executable", str(tmp_path / "ErosionRate.exe"))
    assert levar_graos._quem_leva() == [str(tmp_path / "ErosionRate.exe"), "-m", "execucao.levar_graos"]
    monkeypatch.setattr(levar_graos.sys, "frozen", True, raising=False)
    assert levar_graos._quem_leva() == [str(tmp_path / levar_graos.GRAOS_EMPACOTADO)]


def test_sem_o_python_diz_que_nao_abre(pasta, curva, monkeypatch):
    monkeypatch.setattr(levar_graos.sys, "executable", str(pasta / "nenhum"))
    with pytest.raises(ErroExecucao) as erro:
        levar_graos.levar(pasta, curva[1], 1, lambda _p, _a: None, Event())
    assert erro.value.chave == "erro.cfd.graos_nao_abre"


def test_os_caminhos(pasta, curva):
    """Cada um começa onde o grão partiu e acaba na saída do tubo, no fim da linha de centro."""
    _meio, partem, d = curva
    t = levar_graos.acompanhar(pasta, partem.parte(slice(0, 20)), d, Event())
    res = isolado("curva", GROSSA, l_montante_d=1.0)
    ultimo = res.malha.tubos[-1]
    centro, ao_longo = ultimo.varredura.triedros(ultimo.estacoes[-1:])[0][:2]
    fim = t.pontos[t.comeco[1:] - 1]
    assert len(t) == 20 and np.array_equal(t.pontos[t.comeco[:-1]], partem.posicao[:20])
    assert np.abs((fim - centro) @ ao_longo).max() < 1.0e-9 and np.linalg.norm(fim - centro, axis=1).max() < d / 2.0
    assert np.allclose(t.velocidade[t.comeco[:-1]], U, rtol=1.0e-12) and np.diff(t.comeco).min() > 2


def test_num_escoamento_que_muda_no_tempo(tmp_path, curva):
    """Os quadros vão ao disco um a um, e os choques são, ao bit, os da mesma conta feita aqui, com qualquer número de processos."""
    meio, partem, _d = curva
    meios = [replace(meio, velocidade=tuple(vezes * x for x in meio.velocidade), junto=replace(meio.junto, velocidade=vezes * meio.junto.velocidade))
             for vezes in (1.0, 1.3, 0.8)]
    aqui = CaminhadaNoTempo(meios.__getitem__, 3, 4.0e-3, AREIA)
    aqui.andar(partem, lambda _p, _a: None)
    pasta = tmp_path / "areia"
    levar_graos.preparar(pasta, iter(meios), AREIA, 4.0e-3)
    assert len(meio_disco.Quadros(pasta)) == 3
    for processos in (1, 3):
        levados, dentro = levar_graos.levar(pasta, partem, processos, lambda _p, _a: None, Event())
        assert len(levados.choques) > N and _iguais(levados.choques, aqui.resultado()) and dentro == aqui.ficaram == 0
        assert _iguais(levados.chegadas, aqui.chegadas())


def test_a_fisica_vai_e_volta_no_json(pasta, monkeypatch):
    """O processo recebe os mesmos números, ao bit, com as tuplas de volta."""
    vistas = []

    class Vista(Exception):
        pass

    def olhar(_meio, fisica, *_resto):
        vistas.append(fisica)
        raise Vista
    monkeypatch.setattr(levar_graos, "Caminhada", olhar)
    np.savez(pasta / levar_graos.GRAOS, **{campo.name: np.zeros(3) for campo in fields(Graos)})
    with pytest.raises(Vista):
        levar_graos.trabalhar(pasta, 0, 1, False)
    assert vistas == [AREIA] and isinstance(vistas[0], Fisica)
