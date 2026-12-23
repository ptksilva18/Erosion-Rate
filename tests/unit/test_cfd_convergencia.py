"""OS MONITORES do escoamento e quando ele convergiu (core/cfd/monitores.py, convergencia.py): a leitura dos arquivos enquanto o solver
os escreve, e os critérios, refeitos à mão."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pytest

from core.cfd import convergencia, monitores
from core.cfd.caso_escoamento import CasoEscoamento
from core.cfd.monitores import Historico, Leitura

ARQUIVOS = {monitores.RESIDUOS: "solverInfo.dat", monitores.FAIXA: "fieldMinMax.dat"}
CABECALHOS = {monitores.RESIDUOS: "# Solver information\n# Time \tU_solver\tUx_initial\tUx_final\tUx_iters\tUy_initial\tUy_final\t"
                                  "Uy_iters\tUz_initial\tUz_final\tUz_iters\tU_converged\tp_solver\tp_initial\tp_final\tp_iters\tp_converged\n",
              monitores.FAIXA: "# Field minima and maxima\n# Time \tmin(U)\tmax(U)\n"}


def _linha(nome: str, i: int, p: float) -> str:
    """Como o solver as escreve: os nomes dos solvers no meio dos números, os vetores entre parênteses."""
    return {monitores.RESIDUOS: f"{i}\tsmoothSolver\t{0.1 / i!r}\t1e-9\t2\t{0.2 / i!r}\t1e-9\t2\t{0.3 / i!r}\t1e-9\t2\tfalse\tPCG\t{0.4 / i!r}"
                                "\t1e-9\t5\tfalse",
            monitores.FAIXA: f"{i}\t(-1 -20 -3)\t(10 5 2.5)", monitores.P_ENTRADA: f"{i}\t{p!r}", monitores.TENSAO: f"{i}\t{2.0 * p!r}",
            monitores.VAZAO_ENTRADA: f"{i}\t-0.5", monitores.VAZAO: f"{i}\t0.49", monitores.VAZAO_ABS: f"{i}\t0.53"}[nome]


def _escrever(caso: Path, corrida: int, de: int, ate: int, p: float = 7.0, so: tuple[str, ...] = monitores.LIDOS) -> None:
    for nome in so:
        arquivo = caso / "postProcessing" / nome / str(corrida) / ARQUIVOS.get(nome, "surfaceFieldValue.dat")
        novo = not arquivo.exists()
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        with arquivo.open("a", encoding="ascii") as saida:
            if novo:
                saida.write(CABECALHOS.get(nome, "# Region type : patch inlet\n# Time \tvalue\n"))
            saida.writelines(_linha(nome, i, p) + "\n" for i in range(de, ate + 1))


def test_o_que_se_le(tmp_path):
    _escrever(tmp_path, 0, 1, 3)
    h = Leitura(tmp_path).ler()
    assert len(h) == 3 and h.iteracao.tolist() == [1, 2, 3]
    assert {n: r.tolist() for n, r in h.residuos.items()} == {
        "Ux": [0.1, 0.1 / 2, 0.1 / 3], "Uy": [0.2, 0.2 / 2, 0.2 / 3], "Uz": [0.3, 0.3 / 2, 0.3 / 3], "p": [0.4, 0.4 / 2, 0.4 / 3]}
    assert h.velocidade.tolist() == [[10.0, 20.0, 3.0]] * 3              # o maior módulo, também quando é o do menor valor
    assert h.p_entrada.tolist() == [7.0] * 3 and h.tensao.tolist() == [14.0] * 3
    assert h.vazao_entrada.tolist() == [0.5] * 3 and h.vazao.tolist() == [0.49] * 3
    # saem 0.51 e voltam 0.02: a soma é 0.49, e a dos módulos, 0.53
    assert h.refluxo == pytest.approx([0.02 / 0.5] * 3, rel=1e-12)
    assert h.ate(2).iteracao.tolist() == [1, 2] and len(h.ate(0)) == 0 and h.ate(2).residuos["p"].tolist() == [0.4, 0.2]


def test_sem_nada_ainda(tmp_path):
    leitura = Leitura(tmp_path)
    assert len(leitura.ler()) == 0
    _escrever(tmp_path, 0, 1, 1, so=monitores.LIDOS[:3])                 # nem todos os arquivos nascem juntos
    assert len(leitura.ler()) == 0


def test_a_leitura_enquanto_o_solver_escreve(tmp_path):
    """Cada leitura só lê o que há de novo; a linha pela metade espera; e a iteração só vale quando todos a têm."""
    leitura = Leitura(tmp_path)
    _escrever(tmp_path, 0, 1, 2)
    assert len(leitura.ler()) == 2
    _escrever(tmp_path, 0, 3, 4, so=monitores.LIDOS[:-1])
    assert len(leitura.ler()) == 2
    arquivo = tmp_path / "postProcessing" / monitores.VAZAO_ABS / "0/surfaceFieldValue.dat"
    with arquivo.open("a", encoding="ascii") as saida:
        saida.write("3\t0.53\n4\t0.")
    assert leitura.ler().iteracao.tolist() == [1, 2, 3]
    lidos = leitura._arquivos[arquivo].lido
    assert lidos == arquivo.stat().st_size - len("4\t0.")
    with arquivo.open("a", encoding="ascii") as saida:
        saida.write("61\n")
    h = leitura.ler()
    assert h.iteracao.tolist() == [1, 2, 3, 4] and h.refluxo[-1] == pytest.approx((0.61 - 0.49) / 2.0 / 0.5)


def test_uma_corrida_retomada(tmp_path):
    """A de antes foi até 230 e só gravou a 200: as linhas depois dela não valem, nem enquanto a nova não escreveu nada."""
    _escrever(tmp_path, 0, 1, 230, p=7.0)
    leitura = Leitura(tmp_path, desde=200)
    assert leitura.ler().iteracao[-1] == 200
    assert Leitura(tmp_path).ler().iteracao[-1] == 230
    _escrever(tmp_path, 200, 201, 210, p=9.0)
    for lida in (leitura.ler(), Leitura(tmp_path).ler()):
        assert lida.iteracao.tolist() == list(range(1, 211))
        assert lida.p_entrada[199] == 7.0 and lida.p_entrada[200] == 9.0


# ---- os critérios -------------------------------------------------------------------------------------------------------------------
def _historico(n: int, residuo=lambda i: 1.0e-6, p=lambda i: 100.0, tensao=lambda i: 2.0, vazao=lambda i: 1.0,
               velocidade=(10.0, 0.1, 5.0)) -> Historico:
    i = np.arange(1, n + 1)

    def de(f) -> np.ndarray:
        return np.array([f(int(k)) for k in i], dtype=float)
    return Historico(i, {c: de(residuo) for c in ("Ux", "Uy", "Uz", "p", "k", "omega")}, np.tile(velocidade, (n, 1)), de(p), de(tensao),
                     np.ones(n), de(vazao), np.zeros(n))


CASO = CasoEscoamento(residuo=1.0e-4, variacao_pct=0.5, janela=20)


def test_o_residuo_de_cada_componente_pesa_pela_velocidade_dela():
    """r·max|U_i|/max|U|: a que quase não existe não decide, e as outras equações ficam como o solver as dá."""
    h = _historico(30, residuo=lambda i: 3.0e-4)
    conta = convergencia.avaliar(h, CASO)
    assert conta.residuos == pytest.approx({"Ux": 3.0e-4, "Uy": 3.0e-6, "Uz": 1.5e-4, "p": 3.0e-4, "k": 3.0e-4, "omega": 3.0e-4}, rel=1e-14)
    assert convergencia.pesados(_historico(1, velocidade=(0.0, 0.0, 0.0)))["Ux"].tolist() == [0.0]


def test_vale_o_maior_das_dez_ultimas():
    assert convergencia.avaliar(_historico(40, residuo=lambda i: 1.0 if i == 30 else 1.0e-9), CASO).residuos_ok
    assert not convergencia.avaliar(_historico(40, residuo=lambda i: 1.0 if i == 31 else 1.0e-9), CASO).residuos_ok


def test_os_monitores_na_janela():
    def conta(**como):
        return convergencia.avaliar(_historico(40, **como), CASO)
    # do menor ao maior das 20 últimas (21 a 40), sobre o maior
    c = conta(p=lambda i: 100.0 + (i >= 21) * (i - 21) * 0.02, tensao=lambda i: -2.0 if i < 21 else -2.0 - 0.001 * (i % 2),
              vazao=lambda i: 0.996 if i == 25 else 1.001)
    assert c.variacoes == pytest.approx({monitores.P_ENTRADA: 0.38 / 100.38, monitores.TENSAO: 0.001 / 2.001, monitores.VAZAO: 0.004},
                                        rel=1e-9)
    assert c.monitores_ok and c.convergiu and c.janela_cheia
    assert not conta(p=lambda i: 100.0 + (i == 21) * 0.6).monitores_ok and conta(p=lambda i: 100.0 + (i == 20) * 0.6).monitores_ok
    assert not conta(vazao=lambda i: 1.0051 if i == 40 else 1.0).monitores_ok
    assert convergencia.avaliar(_historico(40, p=lambda i: 0.0), CASO).variacoes[monitores.P_ENTRADA] == 0.0


def test_sem_a_janela_inteira_nao_convergiu():
    c = convergencia.avaliar(_historico(19), CASO)
    assert c.residuos_ok and not c.janela_cheia and not c.convergiu
    assert convergencia.avaliar(_historico(20), CASO).convergiu
    assert convergencia.avaliar(_historico(20), CASO, 0) is None and convergencia.avaliar(_historico(40), CASO, 19).iteracao == 19


@pytest.mark.parametrize("ate", [150, 163, 199, 260])
def test_quando_e_a_primeira_multipla_do_passo(ate):
    """O resíduo passa do alvo na 101: as dez últimas cabem todas depois dela na 110, e a primeira olhada depois é a 150."""
    h = _historico(ate, residuo=lambda i: 1.0 if i <= 100 else 1.0e-6)
    assert convergencia.quando(h, CASO, 0) == 150
    assert convergencia.quando(h, CASO, 150) == (200 if ate >= 200 else None)
    assert convergencia.quando(h, CASO, 62) == 112, "numa continuação, contam-se de onde ela parte"
    assert convergencia.quando(h.ate(149), CASO, 0) is None and convergencia.quando(h.ate(0), CASO, 0) is None


def test_o_residuo_nao_e_um_numero():
    """Uma conta que divergiu dá «nan»: ela não converge."""
    c = convergencia.avaliar(_historico(40, residuo=lambda i: math.nan), CASO)
    assert not c.residuos_ok and not c.convergiu
    assert not convergencia.avaliar(_historico(40, p=lambda i: math.nan), CASO).monitores_ok
