"""As réguas que medem texto medem com uma fonte DE VERDADE (o débito REGUA-FONTE-WINDOWS, BUGS.md §32).

O offscreen do Windows não acha as fontes do sistema: a família real sai vazia, todo caractere vira uma caixa da mesma
largura e uma régua de «o texto não corta» passa ou cai por causa da caixa, não do programa. Esta régua cai quando o
processo das réguas não tem fonte; o processo filho que mede as janelas confere a dele (test_janelas_acessiveis.py)."""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

from tests.harness_janelas import (
    TELA_PADRAO,
    VARIAVEL_FONTES,
    VARIAVEL_PLATAFORMA,
    VARIAVEL_TELA,
    conferir_tela,
    configurar_fontes,
    medir_fonte,
    problema_da_fonte,
    tela_e_das_reguas,
)

BOA = {"pedida": "Segoe UI", "real": "Segoe UI", "pt": 9.0, "iiii": 12.0, "WWWW": 44.0}


def test_o_processo_das_reguas_tem_fonte(qapp):
    fonte = medir_fonte(qapp)
    print(fonte)
    assert problema_da_fonte(fonte) == ""


def test_a_tela_declarada_vale_no_processo_que_mede(qapp):
    """Também no «worker» da corrida paralela, que herda a tela do processo principal: ele a reconhece como a das réguas
    (e então confere a tela e aplica a fonte). Cai quando alguém exporta QT_QPA_PLATFORM: as réguas medem outra tela."""
    assert tela_e_das_reguas(), os.environ.get(VARIAVEL_PLATAFORMA)
    conferir_tela(qapp, *TELA_PADRAO)


def test_uma_plataforma_exportada_nao_e_a_das_reguas(monkeypatch):
    monkeypatch.setenv(VARIAVEL_PLATAFORMA, "offscreen")
    assert not tela_e_das_reguas()
    monkeypatch.delenv(VARIAVEL_TELA, raising=False)
    assert not tela_e_das_reguas()
    monkeypatch.setenv(VARIAVEL_TELA, "offscreen")
    assert tela_e_das_reguas()


@pytest.mark.parametrize("troca, sistema, passa", [
    ({}, "win32", True),
    ({"real": ""}, "win32", False),                       # o offscreen do Windows sem a pasta de fontes
    ({"iiii": 36.0, "WWWW": 36.0}, "win32", False),       # a caixa no lugar da letra
    ({"real": "Arial"}, "win32", False),                  # outra fonte: as larguras não são as do programa
    ({"pt": 12.0}, "win32", False),
    ({"real": "DejaVu Sans"}, "linux", True),             # fora do Windows, a fonte do sistema serve
    ({"real": ""}, "linux", False),
])
def test_o_criterio_acusa_a_fonte_errada(troca, sistema, passa):
    assert (problema_da_fonte({**BOA, **troca}, sistema) == "") is passa


@pytest.mark.parametrize("sistema, antes, depois", [
    ("win32", None, str(Path("C:/Windows") / "Fonts")),   # sem a variável: a pasta de fontes do sistema
    ("win32", "D:/fontes", "D:/fontes"),                  # quem já a definiu fica com a sua
    ("linux", None, None),                                # nos outros sistemas nada muda
    ("darwin", None, None),
])
def test_a_pasta_de_fontes_por_sistema(monkeypatch, sistema, antes, depois):
    monkeypatch.setattr(sys, "platform", sistema)
    monkeypatch.setenv("SystemRoot", "C:/Windows")
    if antes is None:
        monkeypatch.delenv(VARIAVEL_FONTES, raising=False)
    else:
        monkeypatch.setenv(VARIAVEL_FONTES, antes)
    configurar_fontes()
    assert os.environ.get(VARIAVEL_FONTES) == depois
    if antes is None:
        os.environ.pop(VARIAVEL_FONTES, None)   # o monkeypatch não desfaz o que a função pôs
