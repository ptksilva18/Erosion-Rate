"""RODAR um utilitário (execucao/processo.py), com o Python no lugar dele: a saída, o log, a falha e o parar no meio."""
from __future__ import annotations

import os
import sys
import threading
import time
from pathlib import Path

import pytest

from execucao import processo
from execucao.erros import ErroExecucao, Parado


class Imitada:
    """No lugar de uma Instalacao: todo utilitário é o Python destas réguas."""

    def __init__(self, executavel: str = sys.executable) -> None:
        self._executavel = executavel

    def executavel(self, _nome: str) -> Path:
        return Path(self._executavel)

    def ambiente(self, caso: Path) -> dict[str, str]:
        return {**os.environ, "CASO": str(caso), "PYTHONIOENCODING": "utf-8"}


def _rodar(caso: Path, codigo: str, parar: threading.Event | None = None, **outra) -> str:
    return processo.rodar(Imitada(**outra), caso, "blockMesh", "-c", codigo, parar=parar or threading.Event())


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
    class Falso:
        def __init__(self, *_a, **_k) -> None:
            pass

        def wait(self, _limite=None) -> int:
            return codigo

    monkeypatch.setattr(processo.subprocess, "Popen", Falso)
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


@pytest.mark.parametrize("teimoso", [False, pytest.param(True, marks=pytest.mark.skipif(
    sys.platform == "win32", reason="no Windows, terminar já é à força"))])
def test_parar_no_meio_encerra_o_processo(tmp_path, monkeypatch, teimoso):
    monkeypatch.setattr(processo, "ESPERA", 0.3)
    codigo = ("import os, pathlib, signal, time\n"
              + ("signal.signal(signal.SIGTERM, signal.SIG_IGN)\n" if teimoso else "")
              + "pathlib.Path('pid').write_text(str(os.getpid()))\ntime.sleep(60)")
    parar = threading.Event()
    pid = tmp_path / "pid"

    def mandar_parar() -> None:
        while not (pid.exists() and pid.read_text()):
            time.sleep(0.01)
        parar.set()

    linha = threading.Thread(target=mandar_parar, daemon=True)
    linha.start()
    inicio = time.monotonic()
    with pytest.raises(Parado):
        _rodar(tmp_path, codigo, parar)
    assert time.monotonic() - inicio < 30.0
    linha.join()
    (tmp_path / "log.blockMesh").unlink()               # ninguém o tem aberto: no Windows, apagar falharia
    if sys.platform != "win32":
        with pytest.raises(ProcessLookupError):
            os.kill(int(pid.read_text()), 0)
