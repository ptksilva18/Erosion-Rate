"""O vigia das corridas (scripts/roda_suite.py): os processos que sobram da suíte morrem, e só eles."""
import subprocess
import sys

import psutil
import pytest

from scripts import roda_suite


@pytest.fixture
def dormindo():
    """Um processo que não faz nada, e que o teste não deixa para trás."""
    processo = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    yield processo
    processo.kill()
    processo.wait()


def test_um_processo_que_sobrou_morre_e_diz_quem_era(dormindo):
    sobrou = psutil.Process(dormindo.pid)
    assert roda_suite._vivos({sobrou}) == [sobrou]
    quem = roda_suite._quem(sobrou)
    assert quem.startswith(f"{dormindo.pid} ") and "sleep(60)" in quem
    assert roda_suite._matar({sobrou}) == 0
    assert not sobrou.is_running() and roda_suite._quem(sobrou) == f"{dormindo.pid} ?"


def test_o_que_so_tomou_o_numero_de_um_que_acabou_nao_morre(dormindo):
    """No Windows o número de um processo que acabou vai depressa para outro, que pode ser de qualquer programa do computador."""
    acabado = psutil.Process(dormindo.pid)
    acabado._ident = (acabado.pid, 1.0)          # o de antes, com o mesmo número: começou noutra hora
    assert roda_suite._vivos({acabado}) == []
    assert roda_suite._matar({acabado}) == 0
    assert dormindo.poll() is None
