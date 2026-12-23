"""O MELHOR NÚMERO DE PROCESSOS desta máquina (execucao/medir_processos.py, processadores.py): o que se mede, o que se escolhe e o que
fica na pasta do caso, com o solver imitado; e a contagem dos núcleos."""
from __future__ import annotations

import os
import struct
import sys
from pathlib import Path
from threading import Event

import pytest

from core.cfd import caso_disco
from core.dnv.avisos import ErroEntrada
from execucao import gerar_malha, medir_processos, processadores, prova
from execucao.erros import Parado
from execucao.medir_processos import Medida
from tests.solver_imitado import IMITADA, Andar, imitar

CONTA = prova.conta_da_prova()


@pytest.mark.parametrize("nucleos, maximo, esperados", [
    (10, 500, [10, 8, 5, 3]), (4, 500, [4, 3, 2, 1]), (64, 500, [64, 48, 32, 16]), (1, 500, [1]), (2, 500, [2, 1]), (3, 500, [3, 2, 1]),
    (10, 6, [6, 5, 3, 2])])
def test_os_candidatos(nucleos, maximo, esperados):
    """Todos os núcleos (ou o que a malha deixa), três quartos, a metade e um quarto, arredondados para cima."""
    assert medir_processos.candidatos(nucleos, maximo) == esperados


def test_o_melhor():
    """O mais rápido; entre os que empatam a menos de 5 %, o menor número."""
    def de(**medidas):
        return medir_processos.melhor([Medida(int(n[1:]), s) for n, s in medidas.items()])
    assert de(n10=1.00, n8=0.90, n5=1.20, n3=2.00) == 8
    assert de(n10=0.90, n8=0.92, n5=0.944, n3=2.00) == 5 and de(n10=0.90, n8=0.92, n5=0.946, n3=2.00) == 8


@pytest.fixture
def pasta(tmp_path, monkeypatch) -> Path:
    imitar(monkeypatch)
    monkeypatch.setattr(medir_processos, "LEITURA", 0.0)
    monkeypatch.setattr(medir_processos, "DURACAO", 0.02)
    gerar_malha.gerar(CONTA.malha, IMITADA, tmp_path / "caso", lambda _p: None, Event())
    return tmp_path / "caso"


def _medir(pasta: Path, quais=(4, 2, 1), avisar=lambda _n: None, parar: Event | None = None) -> list[Medida]:
    return medir_processos.medir(CONTA, IMITADA, pasta, list(quais), avisar, parar or Event())


def _tudo(pasta: Path) -> dict[str, bytes]:
    return {p.relative_to(pasta).as_posix(): p.read_bytes() for p in pasta.rglob("*") if p.is_file()}


def test_a_medida_corre_numa_copia(pasta, monkeypatch):
    solver, antes, ditos = imitar(monkeypatch, andar=Andar(por_olhada=1)), _tudo(pasta), []
    medidas = _medir(pasta, avisar=ditos.append)
    assert [m.processos for m in medidas] == ditos == [4, 2, 1] and all(m.segundos > 0.0 for m in medidas)
    assert [(c[0], n) for c, n in zip(solver.chamadas, solver.processos)] == [
        ("decomposePar", 1), ("potentialFoam", 4), ("simpleFoam", 4), ("decomposePar", 1), ("potentialFoam", 2), ("simpleFoam", 2),
        ("potentialFoam", 1), ("simpleFoam", 1)]
    assert _tudo(pasta) == antes and [p.name for p in pasta.parent.iterdir()] == ["caso"], "a medida mexeu no caso ou deixou a cópia"


def test_o_tempo_de_cada_iteracao(pasta, monkeypatch):
    """Do primeiro ao último instante em que se viram iterações novas, sobre quantas foram: o começo do solver fica de fora."""
    agora = [100.0]
    monkeypatch.setattr(medir_processos.time, "monotonic", lambda: agora.__setitem__(0, agora[0] + 0.4) or agora[0])
    monkeypatch.setattr(medir_processos, "DURACAO", 6.0)
    imitar(monkeypatch, andar=Andar(por_olhada=2))
    medida, = _medir(pasta, quais=(2,))
    assert medida.segundos == pytest.approx(0.2, rel=1e-9)


def test_parar_no_meio_da_medida(pasta, monkeypatch):
    imitar(monkeypatch, andar=Andar(por_olhada=1))
    antes, parar = _tudo(pasta), Event()
    with pytest.raises(Parado):
        _medir(pasta, avisar=lambda n: parar.set() if n == 2 else None, parar=parar)
    assert _tudo(pasta) == antes and not (pasta.parent / "caso.test").exists()


@pytest.mark.parametrize("como, chave", [({"falha": "decomposePar"}, "erro.cfd.passo"), ({"andar": Andar(cai_em=3, por_olhada=1)}, "erro.cfd.passo"),
                                         ({"andar": Andar(por_olhada=10**6)}, "erro.cfd.medida_curta")])
def test_a_medida_que_falha(pasta, monkeypatch, como, chave):
    imitar(monkeypatch, **como)
    antes = _tudo(pasta)
    with pytest.raises(ErroEntrada) as erro:
        _medir(pasta)
    assert erro.value.chave == chave and _tudo(pasta) == antes and not (pasta.parent / "caso.test").exists()


def test_a_copia_de_uma_medida_que_caiu_se_refaz_e_a_pasta_alheia_nao(pasta, monkeypatch):
    imitar(monkeypatch, andar=Andar(por_olhada=1))
    sobrou = pasta.parent / "caso.test"
    (sobrou / "system").mkdir(parents=True)
    caso_disco.escrever_registro(sobrou, None)
    assert _medir(pasta, quais=(1,)) and not sobrou.exists()
    sobrou.mkdir()
    (sobrou / "tese.docx").write_text("x", "utf-8")
    with pytest.raises(ErroEntrada) as erro:
        _medir(pasta, quais=(1,))
    assert erro.value.chave == "erro.cfd.pasta_alheia" and (sobrou / "tese.docx").exists()


# ---- os núcleos -------------------------------------------------------------------------------------------------------------------
@pytest.mark.skipif(sys.platform != "linux", reason="lê os arquivos do Linux")
def test_os_nucleos_do_linux(tmp_path, monkeypatch):
    """Seis processadores em três núcleos, um deles fora do que o programa pode usar; e a cota de um contêiner."""
    for cpu, nucleo in enumerate((0, 1, 2, 0, 1, 2)):
        lugar = tmp_path / f"cpu{cpu}/topology"
        lugar.mkdir(parents=True)
        (lugar / "physical_package_id").write_text("0\n")
        (lugar / "core_id").write_text(f"{nucleo}\n")
    monkeypatch.setattr(processadores, "CPUS", tmp_path)
    monkeypatch.setattr(processadores, "COTA", tmp_path / "cpu.max")
    monkeypatch.setattr(os, "sched_getaffinity", lambda _pid: {0, 1, 2, 3, 4, 5})
    assert processadores.nucleos() == 3
    monkeypatch.setattr(os, "sched_getaffinity", lambda _pid: {0, 1, 3, 4})
    assert processadores.nucleos() == 2
    for texto, esperado in (("max 100000", 2), ("150000 100000", 2), ("100000 100000", 1), ("20000 100000", 1)):
        (tmp_path / "cpu.max").write_text(texto + "\n")
        assert processadores.nucleos() == esperado, texto
    monkeypatch.setattr(processadores, "CPUS", tmp_path / "nada")         # sem os arquivos, o que o Python conta
    monkeypatch.setattr(os, "cpu_count", lambda: 7)
    assert processadores.nucleos() == 7


@pytest.mark.skipif(sys.platform != "win32", reason="pergunta ao Windows")
def test_os_nucleos_do_windows():
    assert 1 <= processadores._no_windows() <= os.cpu_count()


def test_os_registros_do_windows(monkeypatch):
    """Um registro por núcleo, cada um do tamanho que ele diz; a chamada de fora é imitada."""
    import ctypes

    corpo = b"".join(struct.pack("<LL", 0, tamanho) + bytes(tamanho - 8) for tamanho in (48, 48, 64))

    class Nucleo:
        @staticmethod
        def GetLogicalProcessorInformationEx(relacao, destino, tamanho):
            assert relacao == 0
            tamanho._obj.value = len(corpo)
            if destino is None:
                return 0
            ctypes.memmove(destino, corpo, len(corpo))
            return 1

    monkeypatch.setattr(ctypes, "windll", type("W", (), {"kernel32": Nucleo}), raising=False)
    assert processadores._no_windows() == 3
