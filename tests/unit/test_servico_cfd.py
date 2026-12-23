"""O TRABALHO DE FUNDO (gui/servico_cfd.py): um de cada vez, com os sinais na linha de execução da janela."""
from __future__ import annotations

import threading
import time

import pytest
from PyQt6.QtCore import QTimer

from execucao.erros import ErroExecucao, Parado
from gui.servico_cfd import MALHA, ServicoCFD, Trabalho


class Ouvinte:
    """O que o serviço disse, na ordem, com a linha de execução em que disse."""

    def __init__(self, servico: ServicoCFD) -> None:
        self.ditos: list[tuple] = []
        servico.andou.connect(lambda t: self._ouvir("andou", "a parar" if t.parando else t.passo))
        servico.avisou.connect(lambda _t, aviso: self._ouvir("avisou", aviso))
        servico.terminou.connect(lambda _t, fim: self._ouvir("terminou", fim))
        servico.falhou.connect(lambda _t, erro: self._ouvir("falhou", erro.chave))
        servico.parou.connect(lambda _t: self._ouvir("parou", None))

    def _ouvir(self, *dito) -> None:
        assert threading.current_thread() is threading.main_thread()
        self.ditos.append(dito)


def _esperar(qapp, servico: ServicoCFD) -> None:
    limite = time.monotonic() + 30.0
    while servico.trabalho is not None:
        assert time.monotonic() < limite, "o trabalho não acabou"
        qapp.processEvents()
        time.sleep(0.002)


def _correr(qapp, funcao) -> list[tuple]:
    servico = ServicoCFD()
    ouvinte = Ouvinte(servico)
    servico.comecar(Trabalho(MALHA), funcao)
    _esperar(qapp, servico)
    qapp.processEvents()
    return ouvinte.ditos


def test_os_passos_e_o_fim(qapp):
    def funcao(passo, _parar):
        assert threading.current_thread() is not threading.main_thread()
        passo("blocos")
        passo(3.5)                               # o que não é um passo só interessa a quem o pediu
        passo("pontos")
        return 7
    assert _correr(qapp, funcao) == [("andou", "blocos"), ("avisou", 3.5), ("andou", "pontos"), ("terminou", 7)]


def test_a_falha_e_o_defeito(qapp):
    def falhar(_passo, _parar):
        raise ErroExecucao("erro.cfd.sem_bash")

    def quebrar(_passo, _parar):
        raise KeyError("x")
    assert _correr(qapp, falhar) == [("falhou", "erro.cfd.sem_bash")]
    assert _correr(qapp, quebrar) == [("falhou", "erro.cfd.inesperado")]      # um defeito nosso também acaba o trabalho


def test_parar_e_um_de_cada_vez(qapp):
    servico = ServicoCFD()
    ouvinte = Ouvinte(servico)

    def ate_mandarem(_passo, parar):
        parar.wait(30.0)
        raise Parado
    trabalho = Trabalho(MALHA, "a")
    servico.comecar(trabalho, ate_mandarem)
    with pytest.raises(RuntimeError):
        servico.comecar(Trabalho(MALHA, "b"), ate_mandarem)
    assert servico.trabalho is trabalho
    servico.parar()
    servico.parar()                               # pedir de novo não muda nada
    _esperar(qapp, servico)
    assert ouvinte.ditos == [("andou", "a parar"), ("parou", None)]
    # o parar do primeiro não vale para o seguinte
    servico.comecar(Trabalho(MALHA, "b"), lambda _passo, parar: parar.is_set())
    _esperar(qapp, servico)
    assert ouvinte.ditos[2:] == [("terminou", False)]


def test_esperar_o_trabalho_largar_os_arquivos_com_a_janela_viva(qapp):
    servico = ServicoCFD()
    largou = []

    def funcao(_passo, parar):
        parar.wait(30.0)
        time.sleep(0.05)
        largou.append(True)
        raise Parado
    servico.comecar(Trabalho(MALHA), funcao)
    batidas = []
    relogio = QTimer()
    relogio.timeout.connect(lambda: batidas.append(True))
    relogio.start(5)
    QTimer.singleShot(20, servico.parar)
    servico.esperar()
    relogio.stop()
    assert largou == [True] and servico.trabalho is None and batidas, "a janela ficou presa"
    ServicoCFD().esperar()                        # sem trabalho, nada a esperar
