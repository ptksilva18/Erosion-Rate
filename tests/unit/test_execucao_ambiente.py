"""ACHAR a instalação do solver e montar o ambiente dela (execucao/ambiente.py), com pastas de mentira dos dois sistemas: a régua do
Windows corre no Linux e a do Linux corre no Windows, menos o que lê o etc/bashrc, que precisa do bash."""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

from core.cfd import dicionario
from execucao import ambiente
from execucao.erros import ErroExecucao

SEM_BASH = pytest.mark.skipif(sys.platform == "win32", reason="o etc/bashrc da instalação só se lê no Linux")
CONTROLE = """/* o cabeçalho
   em duas linhas */
Documentation { docBrowser "xdg-open"; }   // o navegador
InfoSwitches
{
    allowSpaceInFileName 0;
    writePrecision 6;
}
"""


def _instalar(raiz: Path, plataforma: str, versao: int | None = 2606) -> Path:
    """Uma instalação de mentira: o executável, o número da versão no arquivo dela, e o etc."""
    binarios = raiz / "platforms" / plataforma / "bin"
    binarios.mkdir(parents=True, exist_ok=True)
    (binarios / ("blockMesh.exe" if plataforma.startswith("win64") else "blockMesh")).write_bytes(b"")
    (raiz / "etc").mkdir(exist_ok=True)
    (raiz / "etc" / "controlDict").write_text(CONTROLE, "utf-8", newline="\n")
    (raiz / "etc" / "bashrc").write_text(f"export WM_PROJECT_DIR='{raiz}'\nexport ARGUMENTOS=$#\nexport QUEBRA=$'a\\nb'\n", "utf-8",
                                         newline="\n")
    if versao is not None:
        (raiz / "META-INFO").mkdir(exist_ok=True)
        (raiz / "META-INFO" / "api-info").write_text(f"api={versao}\npatch=0\n", "utf-8")
    return raiz


NATIVA = "win64MingwDPInt32Opt"
DO_LINUX = "linux64GccDPInt32Opt"


@pytest.fixture
def windows(monkeypatch, tmp_path):
    """O programa como se estivesse num Windows vazio: nada instalado, e um disco fixo só."""
    monkeypatch.setattr(ambiente, "WINDOWS", True)
    monkeypatch.setattr(ambiente, "_do_registro_do_windows", lambda: [])
    disco = tmp_path / "C"
    disco.mkdir()
    monkeypatch.setattr(ambiente, "_discos_fixos", lambda: [disco])
    for nome in ("APPDATA", "LOCALAPPDATA", "ProgramW6432", "ProgramFiles", "WM_PROJECT_DIR", "MSMPI_BIN"):
        monkeypatch.delenv(nome, raising=False)
    monkeypatch.setenv("ProgramFiles", str(disco / "Program Files"))
    return disco


@pytest.fixture
def linux(monkeypatch):
    monkeypatch.setattr(ambiente, "WINDOWS", False)
    monkeypatch.delenv("WM_PROJECT_DIR", raising=False)


# ---- achar -----------------------------------------------------------------------------------------------------------------
def test_o_windows_sem_nada_instalado(windows):
    assert ambiente.procurar() == []


def test_as_pastas_dos_instaladores_do_windows(windows, monkeypatch):
    """A de Program Files (o instalador de hoje), a da raiz do disco e a que só a lista de programas instalados conhece; a mais
    nova primeiro, e cada uma uma vez, mesmo achada por dois caminhos."""
    nova = _instalar(windows / "Program Files/Keysight/OpenFOAM/v2606/msys64/home/ofuser/OpenFOAM/OpenFOAM-v2606", NATIVA)
    velha = _instalar(windows / "OpenFOAM/v2212/msys64/home/ofuser/OpenFOAM/OpenFOAM-v2212", NATIVA, 2212)
    outra = _instalar(windows / "Dados/cfd/OpenFOAM-v2412", NATIVA, 2412)
    monkeypatch.setattr(ambiente, "_do_registro_do_windows",
                        lambda: [windows / "Dados/cfd", windows / "Program Files/Keysight/OpenFOAM/v2606", windows / "sumiu"])
    achadas = ambiente.procurar()
    assert [(i.raiz, i.versao, i.nome, i.nativa_windows) for i in achadas] == [
        (nova, 2606, "v2606", True), (outra, 2412, "v2412", True), (velha, 2212, "v2212", True)]
    assert achadas[0].executavel("checkMesh") == nova / "platforms" / NATIVA / "bin" / "checkMesh.exe"


def test_o_linux_acha_a_da_variavel_de_ambiente(linux, monkeypatch, tmp_path):
    raiz = _instalar(tmp_path / "OpenFOAM-v2606", DO_LINUX)
    monkeypatch.setenv("WM_PROJECT_DIR", str(raiz))
    achadas = [i for i in ambiente.procurar() if i.raiz == raiz]
    assert len(achadas) == 1 and not achadas[0].nativa_windows and achadas[0].bits_indice == 32
    assert achadas[0].executavel("blockMesh") == raiz / "platforms" / DO_LINUX / "bin" / "blockMesh"


@pytest.mark.parametrize("apontada", ["", "OpenFOAM-v2606", "OpenFOAM-v2606/etc", f"OpenFOAM-v2606/platforms/{DO_LINUX}/bin"])
def test_a_pasta_apontada_pode_ser_a_de_cima_ou_uma_de_dentro(linux, tmp_path, apontada):
    raiz = _instalar(tmp_path / "OpenFOAM-v2606", DO_LINUX)
    assert ambiente.em(tmp_path / apontada).raiz == raiz


def test_das_debaixo_da_pasta_apontada_a_mais_nova(linux, tmp_path):
    _instalar(tmp_path / "OpenFOAM-v2512", DO_LINUX, 2512)
    nova = _instalar(tmp_path / "OpenFOAM-v2606", DO_LINUX)
    assert ambiente.em(tmp_path).raiz == nova


def test_o_que_nao_e_uma_instalacao_se_recusa(linux, tmp_path):
    """Uma pasta qualquer, a que não existe, a de precisão simples, a do outro sistema e a sem versão."""
    _instalar(tmp_path / "simples/OpenFOAM-v2606", "linux64GccSPInt32Opt")
    _instalar(tmp_path / "windows/OpenFOAM-v2606", NATIVA)
    _instalar(tmp_path / "sem_versao/copia", DO_LINUX, None)
    (tmp_path / "vazia").mkdir()
    for pasta in ("vazia", "nao_existe", "simples", "windows", "sem_versao/copia"):
        with pytest.raises(ErroExecucao) as erro:
            ambiente.em(tmp_path / pasta)
        assert erro.value.chave == "erro.cfd.sem_instalacao_em" and erro.value.params["pasta"] == str(tmp_path / pasta)


@pytest.mark.parametrize("nome, versao", [("OpenFOAM-v2606", 2606), ("openfoam2606", 2606), ("OpenFOAM-v2412-a", 2412)])
def test_a_versao_pelo_nome_da_pasta(linux, tmp_path, nome, versao):
    assert ambiente.em(_instalar(tmp_path / nome, DO_LINUX, None)).versao == versao


def test_das_compilacoes_a_otimizada_e_o_tamanho_dos_indices(linux, tmp_path):
    raiz = _instalar(tmp_path / "OpenFOAM-v2606", "linux64GccDPInt64Debug")
    assert ambiente.em(raiz).bits_indice == 64                         # a única que há
    _instalar(raiz, DO_LINUX)
    _instalar(raiz, "linux64GccSPDPInt32Opt")                         # a de precisão mista também tem pontos de 64 bits
    achada = ambiente.em(raiz)
    assert achada.binarios.parent.name == DO_LINUX and achada.bits_indice == 32


# ---- o ambiente --------------------------------------------------------------------------------------------------------------
def test_o_ambiente_do_windows(windows, monkeypatch, tmp_path):
    raiz = _instalar(windows / "OpenFOAM/OpenFOAM-v2606", NATIVA)
    mpi = tmp_path / "Microsoft MPI" / "Bin"
    mpi.mkdir(parents=True)
    (mpi / "mpiexec.exe").write_bytes(b"")
    monkeypatch.setenv("MSMPI_BIN", str(mpi))
    monkeypatch.setenv("FOAM_CONTROLDICT", "de outra")
    monkeypatch.setenv("WM_OPTIONS", "de outra")
    monkeypatch.setenv("MPI_BUFFER_SIZE", "1")
    monkeypatch.setenv("PATH", "o de antes")
    env = ambiente.em(raiz).ambiente(tmp_path / "caso com espaço")
    assert {n: v for n, v in env.items() if n.upper().startswith(("FOAM_", "WM_", "MPI_"))} == {
        "WM_PROJECT": "OpenFOAM", "WM_PROJECT_DIR": str(raiz), "WM_PROJECT_VERSION": "v2606", "FOAM_SIGFPE": "1"}
    assert env["PATH"].split(os.pathsep) == [str(raiz / "platforms" / NATIVA / "bin"), str(mpi), "o de antes"]
    assert os.environ["FOAM_CONTROLDICT"] == "de outra"                # o do programa fica como estava


def test_a_pasta_do_mpi_sem_o_executavel_nao_serve(windows, monkeypatch, tmp_path):
    monkeypatch.setenv("MSMPI_BIN", str(tmp_path))
    assert ambiente.pastas_do_mpi() == []
    instalado = windows / "Program Files" / "Microsoft MPI" / "Bin"
    instalado.mkdir(parents=True)
    (instalado / "mpiexec.exe").write_bytes(b"")
    assert ambiente.pastas_do_mpi() == [instalado]


@SEM_BASH
def test_o_ambiente_do_linux(linux, monkeypatch, tmp_path):
    raiz = _instalar(tmp_path / "OpenFOAM-v2606", DO_LINUX)
    monkeypatch.setenv("WM_OPTIONS", "de outra")
    monkeypatch.setenv("FOAM_CONTROLDICT", "de outra")
    env = ambiente.em(raiz).ambiente(tmp_path / "caso")
    assert env["WM_PROJECT_DIR"] == str(raiz) and env["FOAM_SIGFPE"] == "1"
    assert env["ARGUMENTOS"] == "0" and env["QUEBRA"] == "a\nb"
    assert "WM_OPTIONS" not in env and "FOAM_CONTROLDICT" not in env


@SEM_BASH
@pytest.mark.parametrize("instalacao, caso", [("OpenFOAM-v2606", "um caso"), ("a pasta/OpenFOAM-v2606", "caso")])
def test_o_espaco_no_caminho_no_linux(linux, tmp_path, instalacao, caso):
    raiz = _instalar(tmp_path / instalacao, DO_LINUX)
    controle = ambiente.em(raiz).ambiente(tmp_path / caso)["FOAM_CONTROLDICT"]
    assert dicionario.ler_texto(controle) == {"Documentation": {"docBrowser": "xdg-open"},
                                              "InfoSwitches": {"allowSpaceInFileName": 1, "writePrecision": 6}}


@SEM_BASH
def test_uma_instalacao_quebrada_diz_o_motivo(linux, tmp_path):
    raiz = _instalar(tmp_path / "OpenFOAM-v2606", DO_LINUX)
    (raiz / "etc" / "bashrc").write_text("echo faltou um pedaço >&2\n", "utf-8")
    with pytest.raises(ErroExecucao) as erro:
        ambiente.em(raiz).ambiente(tmp_path)
    assert erro.value.chave == "erro.cfd.bashrc" and erro.value.params["motivo"] == "faltou um pedaço"
    com_espaco = _instalar(tmp_path / "a pasta" / "OpenFOAM-v2606", DO_LINUX)
    (com_espaco / "etc" / "controlDict").write_text("InfoSwitches { writePrecision 6; }\n", "utf-8")
    with pytest.raises(ErroExecucao) as erro:
        ambiente.em(com_espaco).ambiente(tmp_path)
    assert erro.value.chave == "erro.cfd.espaco"
