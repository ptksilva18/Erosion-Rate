"""RODAR um utilitário (execucao/processo.py), com o Python no lugar dele: a saída, o log, a falha e o parar no meio."""
from __future__ import annotations

import os
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

from execucao import arvore, processo
from execucao.erros import ErroExecucao, Parado

RAIZ = Path(__file__).resolve().parents[2]
# no lugar do mpiexec: abre `n` vezes o que vem depois e espera por todos; e, no do mpirun, encerra-os quando o mandam acabar
VARIOS = ("import signal, subprocess, sys\n"
          "todos = [subprocess.Popen(sys.argv[2:]) for _ in range(int(sys.argv[1]))]\n"
          "{repassa}sys.exit(max(p.wait() for p in todos))")
REPASSA = "signal.signal(signal.SIGTERM, lambda *_: [p.terminate() for p in todos])\n"


class Imitada:
    """No lugar de uma Instalacao: todo utilitário é o Python destas réguas."""

    def __init__(self, executavel: str = sys.executable, repassa: str = "") -> None:
        self._executavel, self._varios = executavel, VARIOS.format(repassa=repassa)

    def executavel(self, _nome: str) -> Path:
        return Path(self._executavel)

    def paralelo(self, n: int) -> list[str]:
        return [] if n == 1 else [sys.executable, "-c", self._varios, str(n)]

    def ambiente(self, caso: Path, _n: int = 1) -> dict[str, str]:
        return {**os.environ, "CASO": str(caso), "PYTHONIOENCODING": "utf-8"}


def _rodar(caso: Path, codigo: str, parar: threading.Event | None = None, n: int = 1, **outra) -> str:
    return processo.rodar(Imitada(**outra), caso, "blockMesh", "-c", codigo, parar=parar or threading.Event(), n=n)


def test_a_saida_volta_e_fica_no_log(tmp_path):
    pasta = tmp_path / "um caso com espaço"
    pasta.mkdir()
    saida = _rodar(pasta, "import os, sys; print(os.getcwd() == os.environ['CASO'], 'ção', sys.stdin.read() == ''); "
                          "sys.stdout.flush(); print('erro', file=sys.stderr)")
    assert saida.split() == ["True", "ção", "True", "erro"]
    assert (pasta / "log.blockMesh").read_text("utf-8") == saida


def test_a_falha_traz_o_codigo_e_o_fim_do_log(tmp_path):
    with pytest.raises(ErroExecucao) as erro:
        _rodar(tmp_path, "import sys\nfor i in range(40): print('linha', i, '\\n')\nsys.exit(3)")
    assert erro.value.chave == "erro.cfd.passo"
    params = erro.value.params
    assert params["utilitario"] == "blockMesh" and params["codigo"] == "3" and params["log"] == str(tmp_path / "log.blockMesh")
    assert params["final"].splitlines() == [f"linha {i}" for i in range(28, 40)]


def test_o_que_nao_abre(tmp_path):
    with pytest.raises(ErroExecucao) as erro:
        _rodar(tmp_path, "", executavel=str(tmp_path / "nao_existe"))
    assert erro.value.chave == "erro.cfd.nao_abre" and erro.value.params["utilitario"] == "blockMesh"


def test_a_dll_que_falta(tmp_path, monkeypatch):
    """O Windows dá um código próprio; o Python o devolve sem sinal ou, conforme a versão, negativo."""
    monkeypatch.setattr(arvore.subprocess.Popen, "wait", lambda _processo, _limite=None: codigo)
    monkeypatch.setattr(arvore.Arvore, "encerrar", lambda _arvore: None)
    for codigo in (0xC0000135, 0xC0000135 - 2**32):
        with pytest.raises(ErroExecucao) as erro:
            _rodar(tmp_path, "")
        assert erro.value.chave == "erro.cfd.falta_dll"
    codigo = 0xC0000005
    with pytest.raises(ErroExecucao) as erro:
        _rodar(tmp_path, "")
    assert erro.value.params["codigo"] == "0xc0000005"


def test_parar_antes_de_comecar(tmp_path):
    parar = threading.Event()
    parar.set()
    with pytest.raises(Parado):
        _rodar(tmp_path, "print(1)", parar)
    assert not list(tmp_path.iterdir())


# ---- os processos que um abre ----------------------------------------------------------------------------------------------------------
# cada um escreve o número dele e segura um arquivo aberto: no Windows, enquanto um vive, o arquivo dele não se apaga
VIVER = ("import os, pathlib, signal, sys, time\n"
         "{teima}preso = open(f'preso_{{os.getpid()}}', 'w')\n"
         "pathlib.Path(f'novo_{{os.getpid()}}').write_text('x')\n"
         "os.rename(f'novo_{{os.getpid()}}', f'vivo_{{os.getpid()}}')\ntime.sleep(60)")
TEIMOSO = "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
SO_FORA_DO_WINDOWS = pytest.mark.skipif(sys.platform == "win32", reason="no Windows, terminar já é à força")
SO_NO_WINDOWS = pytest.mark.skipif(sys.platform != "win32", reason="o grupo de processos do Windows")


def _vivos(caso: Path) -> list[int]:
    return [int(p.name.removeprefix("vivo_")) for p in caso.glob("vivo_*")]


def _esperar_os_vivos(caso: Path, quantos: int) -> None:
    limite = time.monotonic() + 60.0
    while len(_vivos(caso)) < quantos:
        assert time.monotonic() < limite, "os processos não abriram"
        time.sleep(0.01)


def _conferir_que_acabaram(caso: Path, espera: float = 0.0) -> None:
    for pid in _vivos(caso):
        limite = time.monotonic() + espera
        while _vive(caso, pid):
            assert time.monotonic() < limite, f"o processo {pid} continua"
            time.sleep(0.05)


def _vive(caso: Path, pid: int) -> bool:
    if sys.platform == "win32":
        try:
            (caso / f"preso_{pid}").unlink(missing_ok=True)
        except PermissionError:
            return True
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    estado = Path(f"/proc/{pid}/stat")
    return not (estado.exists() and estado.read_text().rsplit(")", 1)[1].split()[0] == "Z")    # um morto que ninguém recolheu


@pytest.mark.parametrize("teima", ["", pytest.param(TEIMOSO, marks=SO_FORA_DO_WINDOWS)])
@pytest.mark.parametrize("n", [1, 3])
def test_parar_no_meio_encerra_todos_os_processos(tmp_path, monkeypatch, teima, n):
    """Em paralelo há um que abre os outros: nenhum fica a calcular sozinho na pasta do caso. A espera só se encurta para os que não
    obedecem: ela é também o prazo do sistema para acabar com os outros, e num computador carregado não chegava."""
    if teima:
        monkeypatch.setattr(arvore, "ESPERA", 0.3)
    parar = threading.Event()

    def mandar_parar() -> None:
        _esperar_os_vivos(tmp_path, n)
        parar.set()

    linha = threading.Thread(target=mandar_parar, daemon=True)
    linha.start()
    inicio = time.monotonic()
    with pytest.raises(Parado):
        _rodar(tmp_path, VIVER.format(teima=teima), parar, n=n)
    assert time.monotonic() - inicio < 60.0
    linha.join()
    assert len(_vivos(tmp_path)) == n
    _conferir_que_acabaram(tmp_path)
    (tmp_path / "log.blockMesh").unlink()               # ninguém o tem aberto: no Windows, apagar falharia


def _tres(caso: Path, saida) -> arvore.Arvore:
    return arvore.Arvore([*Imitada().paralelo(3), sys.executable, "-c", VIVER.format(teima="")], caso, {**os.environ}, saida)


def test_nenhum_escapa_quando_o_programa_se_atrasa(tmp_path, monkeypatch):
    """Num computador carregado o programa pode ficar parado logo depois de abrir o processo. Se ele já andasse, os que abrisse ali
    ficavam fora do grupo do Windows, e podiam continuar depois do parar."""
    abrir = subprocess.Popen

    def atrasado(*args, **mais) -> subprocess.Popen:
        aberto = abrir(*args, **mais)
        time.sleep(1.0)
        return aberto

    monkeypatch.setattr(arvore.subprocess, "Popen", atrasado)
    with (tmp_path / "log").open("wb") as saida, _tres(tmp_path, saida):
        _esperar_os_vivos(tmp_path, 3)
    assert len(_vivos(tmp_path)) == 3
    _conferir_que_acabaram(tmp_path)


def test_abrir_nao_espera_por_um_programa_ocupado(tmp_path):
    """Enquanto outras linhas de execução calculam, cada chamada ao sistema espera a vez dela: abrir não pode fazer milhares."""
    acabou = threading.Event()

    def ocupar() -> None:
        while not acabou.is_set():
            sum(range(1000))

    linhas = [threading.Thread(target=ocupar, daemon=True) for _ in range(2)]
    for linha in linhas:
        linha.start()
    try:
        with (tmp_path / "log").open("wb") as saida:
            inicio = time.monotonic()
            with arvore.Arvore([sys.executable, "-c", ""], tmp_path, {**os.environ}, saida) as aberto:
                assert time.monotonic() - inicio < 10.0
                assert aberto.esperar(60.0) == 0
    finally:
        acabou.set()
        for linha in linhas:
            linha.join()


@SO_NO_WINDOWS
def test_a_lista_do_grupo_cresce_ate_caberem_todos(tmp_path, monkeypatch):
    from execucao import grupo_windows

    with (tmp_path / "log").open("wb") as saida, _tres(tmp_path, saida) as deles:
        _esperar_os_vivos(tmp_path, 3)
        monkeypatch.setattr(grupo_windows, "_CABEM", 1)
        with monkeypatch.context() as sem_conta:
            sem_conta.setattr(grupo_windows.Grupo, "_quantos", lambda _grupo: 0)
            quais = deles._grupo._quais()
        assert len(quais) == deles._grupo._quantos() >= 4 and set(_vivos(tmp_path)) <= set(quais)
    _conferir_que_acabaram(tmp_path)


@SO_NO_WINDOWS
def test_o_que_nao_entra_no_grupo_nao_fica(tmp_path, monkeypatch):
    """Um processo suspenso que ninguém retoma ficaria no sistema para sempre, com o log aberto."""
    from execucao import grupo_windows

    def recusar(_processo: subprocess.Popen) -> None:
        raise PermissionError("não")

    abertos, abrir = [], subprocess.Popen
    monkeypatch.setattr(arvore.subprocess, "Popen", lambda *args, **mais: abertos.append(abrir(*args, **mais)) or abertos[-1])
    monkeypatch.setattr(grupo_windows, "_retomar", recusar)
    with pytest.raises(ErroExecucao) as erro:
        _rodar(tmp_path, "")
    assert erro.value.chave == "erro.cfd.nao_abre" and len(abertos) == 1 and abertos[0].returncode is not None
    (tmp_path / "log.blockMesh").unlink()


@pytest.mark.parametrize("n", [1, 3])
@pytest.mark.skipif(sys.platform not in ("linux", "win32"), reason="o sistema não tem como o fazer")
def test_quando_o_programa_cai_os_processos_acabam(tmp_path, n):
    """Um programa à parte abre o utilitário e morre sem fechar nada. O solver que ficasse escreveria na pasta que a corrida seguinte
    vai usar."""
    programa = ("import os, sys, time\nfrom pathlib import Path\nfrom execucao import processo\n"
                "from tests.unit.test_execucao_processo import REPASSA, Imitada, _esperar_os_vivos\n"
                "caso, codigo, n = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])\n"
                "with processo.aberto(Imitada(repassa=REPASSA), caso, 'blockMesh', '-c', codigo, n=n):\n"
                "    _esperar_os_vivos(caso, n)\n    os._exit(9)\n")
    fim = subprocess.run([sys.executable, "-c", programa, str(tmp_path), VIVER.format(teima=""), str(n)], cwd=RAIZ, timeout=90)
    assert fim.returncode == 9 and len(_vivos(tmp_path)) == n
    _conferir_que_acabaram(tmp_path, espera=30.0)


def test_varios_processos(tmp_path):
    """O utilitário sabe que é um de vários, e a saída de todos vai ao mesmo log."""
    saida = _rodar(tmp_path, "import sys; print(sys.argv[1:], flush=True)", n=3)
    assert saida.splitlines() == ["['-parallel']"] * 3
