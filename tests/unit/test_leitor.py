"""A CONTA QUE LÊ MUITOS ARQUIVOS EM SEGUNDO PLANO (gui/leitor.py): quantos passos já deu, como acaba, e o que se larga."""
from __future__ import annotations

import time
from pathlib import Path
from threading import Event, current_thread, main_thread

import pytest

from core.dnv.avisos import ErroEntrada
from execucao.erros import ErroExecucao
from gui import leitor as modulo
from gui.leitor import Leitor, Leitura, Pedido


def _ate(qapp, condicao) -> None:
    limite = time.monotonic() + 20.0
    while not condicao():
        assert time.monotonic() < limite
        qapp.processEvents()
        time.sleep(0.001)


def _arquivo(k: int) -> Path:
    return Path(f"instante {k}")


@pytest.fixture
def leitor(qapp, monkeypatch):
    monkeypatch.setattr(modulo, "INTERVALO", 0.0)
    um = Leitor()
    um.vistas = []
    um.mudou.connect(lambda: um.vistas.append(um._leitura))
    yield um
    um.esquecer()


def test_diz_quantos_passos_e_o_resultado(leitor, qapp):
    """A conta corre fora da linha de execução da janela, e a mesma chave não a repete."""
    onde, solta = [], Event()

    def passos():
        onde.append(current_thread() is main_thread())
        yield None
        yield None
        solta.wait(10.0)
        yield "pronto"

    def pedido() -> Pedido:
        return Pedido(3, passos, _arquivo)
    assert leitor.pedir("a", pedido) == Leitura(3)
    _ate(qapp, lambda: leitor.pedir("a", pedido).lidos == 2)
    solta.set()
    _ate(qapp, lambda: leitor.pedir("a", pedido).resultado is not None)
    assert leitor.vistas == [Leitura(3, 1), Leitura(3, 2), Leitura(3, 3, "pronto")] and onde == [False]
    assert leitor.pedir("a", lambda: pytest.fail("a mesma conta outra vez")) == Leitura(3, 3, "pronto") == leitor.esperar()


def test_esperar_da_o_fim_sem_o_laco_da_janela(leitor, qapp):
    """Quem espera tem o resultado já, e os avisos do meio, que ainda vêm a caminho, não o desfazem."""
    leitor.pedir("a", lambda: Pedido(3, lambda: iter([None, None, "pronto"]), _arquivo))
    assert leitor.esperar() == Leitura(3, 3, "pronto") and leitor.vistas == []
    _ate(qapp, lambda: leitor.vistas)
    qapp.processEvents()
    assert leitor.vistas == [Leitura(3, 3, "pronto")]


@pytest.mark.parametrize("erro, esperado", [
    (ErroEntrada("erro.cfd.sem_malha"), ErroEntrada("erro.cfd.sem_malha")),
    (OSError("sem disco"), ErroExecucao("erro.cfd.arquivo_do_solver", arquivo="instante 1", motivo="sem disco")),
    (ValueError("cortado"), ErroExecucao("erro.cfd.arquivo_do_solver", arquivo="instante 1", motivo="cortado")),
    (MemoryError(), ErroExecucao("erro.cfd.memoria_da_conta")),
    (KeyError("x"), ErroExecucao("erro.cfd.inesperado", motivo="KeyError: 'x'"))])
def test_um_erro_diz_em_que_arquivo(leitor, qapp, erro, esperado):
    def passos():
        yield None
        raise erro
    leitor.pedir("a", lambda: Pedido(3, passos, _arquivo))
    dito = leitor.esperar().erro
    assert (dito.chave, dito.params) == (esperado.chave, esperado.params)
    _ate(qapp, lambda: leitor.vistas)
    assert leitor.vistas[-1].erro is dito and leitor.vistas[-1].resultado is None


def test_outra_conta_larga_a_primeira(leitor, qapp):
    """A que se largou acaba o passo em que estava, e nada do que ela diz chega; `esquecer` só volta quando ela já não lê nada."""
    solta, lidos = Event(), []

    def longa():
        for k in range(100):
            lidos.append(k)
            solta.wait(10.0)
            yield "da primeira" if k == 99 else None
    leitor.pedir("a", lambda: Pedido(100, longa, _arquivo))
    _ate(qapp, lambda: lidos)
    leitor.pedir("b", lambda: Pedido(1, lambda: iter(["da segunda"]), _arquivo))
    assert leitor.esperar().resultado == "da segunda"
    solta.set()
    leitor.esquecer()
    assert len(lidos) == 1 and not leitor._linhas
    qapp.processEvents()
    assert all(v is None or v.resultado == "da segunda" for v in leitor.vistas)
    # depois de esquecer, a mesma chave conta outra vez
    leitor.pedir("b", lambda: Pedido(1, lambda: iter(["de novo"]), _arquivo))
    assert leitor.esperar().resultado == "de novo"
