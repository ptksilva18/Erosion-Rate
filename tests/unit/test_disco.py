"""O QUE O WINDOWS RECUSA POR UM INSTANTE (core/disco.py): um arquivo que outro tem aberto não troca de lugar, não muda de nome e não se
apaga. Aqui a recusa é imitada, para valer em qualquer sistema; a leitura e a gravação ao mesmo tempo são de verdade, e no Windows caíam
sem o conserto."""
from __future__ import annotations

import errno
import shutil
from pathlib import Path
from threading import Event, Thread

import pytest

from core import disco
from core.cfd import caso_disco
from core.cfd.caso_disco import CONVERGIU
from core.cfd.monitores import CONVERGIU as ACABAR
from core.dnv.avisos import ErroEntrada
from execucao import estado, pastas
from tests.solver_imitado import Andar, imitar
from tests.unit.test_execucao_pastas import GRAVADA, _caso, _marca
from tests.unit.test_execucao_simular import _conta, _pedido, _simular


class _Recusa:
    """Um gesto que o sistema recusa `vezes` vezes (sem conta, sempre) para os caminhos com um dos `nomes`."""

    def __init__(self, gesto, nomes: tuple[str, ...], vezes: float = float("inf"), codigo: int = errno.EACCES) -> None:
        self.gesto, self.nomes, self.faltam, self.codigo = gesto, nomes, vezes, codigo
        self.recusas = 0

    def __call__(self, caminho, *args, ignore_errors: bool = False, **kw):
        if Path(caminho).name in self.nomes and self.recusas < self.faltam:
            self.recusas += 1
            if ignore_errors:
                return None
            raise OSError(self.codigo, "aberto por outro programa", str(caminho))
        return self.gesto(caminho, *args, ignore_errors=ignore_errors, **kw) if ignore_errors else self.gesto(caminho, *args, **kw)


@pytest.fixture
def insistente(monkeypatch):
    """Como no Windows, com prazos de régua."""
    monkeypatch.setattr(disco, "ESPERA", 5.0)
    monkeypatch.setattr(disco, "ESPERA_LEITURA", 5.0)
    monkeypatch.setattr(disco, "PAUSA", 0.001)


# ---- insistir ----------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("codigo", [errno.EACCES, errno.EPERM, errno.ENOTEMPTY])
def test_a_recusa_que_passa(codigo):
    chamadas = []

    def gesto():
        chamadas.append(1)
        if len(chamadas) < 4:
            raise OSError(codigo, "x")
        return "feito"

    assert disco.insistir(gesto, 5.0) == "feito" and len(chamadas) == 4


def test_a_recusa_que_nao_passa_e_as_outras_falhas(monkeypatch):
    """O prazo acaba e a falha sai; o disco cheio e o arquivo que não existe saem na hora; sem prazo, o gesto se faz uma vez."""
    agora = [0.0]
    monkeypatch.setattr(disco.time, "monotonic", lambda: agora[0])
    monkeypatch.setattr(disco.time, "sleep", lambda s: agora.__setitem__(0, agora[0] + s))
    for codigo, espera, chamadas in ((errno.EACCES, 1.0, 51), (errno.EACCES, 0.0, 1), (errno.ENOSPC, 1.0, 1), (errno.ENOENT, 1.0, 1)):
        agora[0], feitas = 0.0, []

        def gesto():
            feitas.append(1)
            raise OSError(codigo, "x")

        with pytest.raises(OSError) as erro:
            disco.insistir(gesto, espera)
        assert erro.value.errno == codigo and len(feitas) == pytest.approx(chamadas, abs=1), (codigo, espera)


def test_so_o_windows_espera():
    assert (disco.ESPERA > 0.0) == (disco.ESPERA_LEITURA > 0.0) == disco.NO_WINDOWS and disco.ESPERA_LEITURA <= 1.0


# ---- o registro --------------------------------------------------------------------------------------------------------------------------
def test_o_registro_insiste_ao_gravar_e_ao_ler(tmp_path, monkeypatch, insistente):
    _caso(tmp_path / "curva", None)
    trocar, ler = _Recusa(Path.replace, ("caso.json.new",), 3), _Recusa(Path.read_bytes, ("caso.json",), 2)
    monkeypatch.setattr(Path, "replace", lambda self, para: trocar(self, para))
    monkeypatch.setattr(Path, "read_bytes", lambda self: ler(self))
    caso_disco.escrever_registro(tmp_path / "curva", GRAVADA)
    assert caso_disco.ler_registro(tmp_path / "curva") == GRAVADA and (trocar.recusas, ler.recusas) == (3, 2)


def test_ler_e_gravar_ao_mesmo_tempo(tmp_path):
    """A janela lê o registro enquanto a simulação o grava: nenhum dos dois falha, e o que se lê é sempre um registro inteiro."""
    pasta = _caso(tmp_path / "curva")
    acabou, lidos = Event(), []

    def ler() -> None:
        while not acabou.is_set():
            lidos.append(estado.ler(pasta, True, GRAVADA.impressao).situacao)

    leitor = Thread(target=ler)
    leitor.start()
    try:
        for _ in range(300):
            caso_disco.escrever_registro(pasta, GRAVADA)
    finally:
        acabou.set()
        leitor.join()
    print(len(lidos), "leituras durante 300 gravações")
    assert lidos and set(lidos) == {estado.ATUAL}


# ---- as pastas ---------------------------------------------------------------------------------------------------------------------------
def test_a_troca_da_malha_insiste(tmp_path, monkeypatch, insistente):
    destino = _caso(tmp_path / "curva", marca="anterior")
    _caso(tmp_path / "curva.new", marca="nova")
    mudar, apagar = _Recusa(Path.rename, ("curva", "curva.new"), 4), _Recusa(shutil.rmtree, ("curva.old1",), 2)
    monkeypatch.setattr(Path, "rename", lambda self, para: mudar(self, para))
    monkeypatch.setattr(pastas.shutil, "rmtree", apagar)
    assert pastas.trocar(destino) is None and (mudar.recusas, apagar.recusas) == (4, 2)
    assert _marca(destino) == "nova" and [p.name for p in tmp_path.iterdir()] == ["curva"]


def test_o_que_nao_se_apaga_nao_segura_o_resto_e_se_diz(tmp_path, monkeypatch):
    pasta = _caso(tmp_path / "curva")
    for nome in ("0", "50", "100", "postProcessing/residuals/0", "processors4/100"):
        (pasta / nome).mkdir(parents=True)
    monkeypatch.setattr(pastas.shutil, "rmtree", _Recusa(shutil.rmtree, ("50",)))
    with pytest.raises(PermissionError) as erro:
        pastas.apagar_escoamento(pasta)
    assert Path(erro.value.filename).name == "50" and pastas.iteracoes(pasta) == [50]
    assert not (pasta / "0").exists() and not (pasta / "postProcessing").exists() and not pastas.dos_processos(pasta)


# ---- a simulação -------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("continuando", [False, True])
def test_uma_corrida_nao_parte_com_sobras_de_outra(tmp_path, monkeypatch, continuando):
    """O solver parte da última iteração que acha na pasta. Com uma que não se deixa apagar, a simulação não começa, e diz o motivo; o
    registro continua dizendo a verdade: numa continuação, o escoamento de antes; do zero, nenhum."""
    imitar(monkeypatch)
    pasta = tmp_path / "caso"
    antes, _ = _simular(pasta, _pedido(_conta(iteracoes=50, residuo=1.0e-10)))
    (pasta / "70").mkdir()                                                      # a sobra, sem campos que se leiam
    solver = imitar(monkeypatch)
    monkeypatch.setattr(pastas.shutil, "rmtree", _Recusa(shutil.rmtree, ("70",)))
    with pytest.raises(ErroEntrada) as erro:
        _simular(pasta, _pedido(_conta(), do_zero=not continuando))
    assert erro.value.chave == "erro.cfd.disco" and "70" in erro.value.params["motivo"] and solver.chamadas == []
    assert caso_disco.ler_escoamento(pasta) == (antes.escoamento if continuando else None)
    assert (pasta / "50").exists() == continuando


def test_o_que_sobra_no_fim_nao_tira_o_resultado(tmp_path, monkeypatch):
    """Uma iteração velha e a pasta dos processos que não se deixam apagar: o resultado é o mesmo, e a corrida não espera por elas."""
    imitar(monkeypatch)
    certo, _ = _simular(tmp_path / "certo", _pedido(_conta()))
    recusa = _Recusa(shutil.rmtree, ("50", "processors2"))
    monkeypatch.setattr(pastas.shutil, "rmtree", recusa)
    fim, _ = _simular(tmp_path / "caso", _pedido(_conta()))
    assert fim.escoamento.fim == CONVERGIU and fim.escoamento.numeros == certo.escoamento.numeros
    assert caso_disco.ler_escoamento(tmp_path / "caso") == fim.escoamento and recusa.recusas > 2
    assert (tmp_path / "caso/processors2").exists()


def test_o_sinal_de_acabar_que_outro_tem_aberto(tmp_path, monkeypatch, insistente):
    """O antivírus abre o arquivo que o programa acabou de criar: a corrida convergiu, e o resultado é o mesmo."""
    imitar(monkeypatch)
    recusa = _Recusa(Path.unlink, (ACABAR,), 3)
    monkeypatch.setattr(Path, "unlink", lambda caminho, missing_ok=False: recusa(caminho, missing_ok=missing_ok))
    fim, _ = _simular(tmp_path / "caso", _pedido(_conta()))
    assert fim.escoamento.fim == CONVERGIU and recusa.recusas == 3 and not (tmp_path / "caso" / ACABAR).exists()


def test_a_iteracao_velha_que_outro_tem_aberta_nao_atrasa_a_corrida(tmp_path, monkeypatch, insistente):
    """Durante a corrida ninguém insiste com ela: ela sai numa das olhadas seguintes."""
    imitar(monkeypatch, andar=Andar(por_olhada=50, residuo=lambda i: 1.0 if i < 400 else 1.0e-6))
    recusa = _Recusa(shutil.rmtree, ("50",), 4)
    monkeypatch.setattr(pastas.shutil, "rmtree", recusa)
    esperas = []
    monkeypatch.setattr(disco, "PAUSA", 0.7)                      # o solver imitado também dorme, mas menos
    monkeypatch.setattr(disco.time, "sleep", esperas.append)
    fim, _ = _simular(tmp_path / "caso", _pedido(_conta(), processos=1))
    assert fim.escoamento.fim == CONVERGIU and recusa.recusas == 4 and esperas and 0.7 not in esperas
    assert pastas.iteracoes(tmp_path / "caso") == [fim.escoamento.iteracao]
