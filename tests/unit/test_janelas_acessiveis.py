"""A régua pela tela das janelas: a janela principal real, o diálogo aberto pelo menu, os gestos do
usuário, em quatro telas (a área útil física × a escala do sistema). Cada tela num processo filho.
As medidas são impressas — o «passou» sem os números não é evidência.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from PyQt6.QtWidgets import QLabel

from gui.widgets.accessible_window import JanelaAcessivel

RAIZ = Path(__file__).resolve().parents[2]
TELAS = [(1366, 728, 1.0), (1366, 728, 1.25), (1920, 1040, 1.0), (1920, 1040, 1.25)]


@pytest.mark.parametrize("largura,altura,escala", TELAS, ids=[f"{l}x{a}@{int(e * 100)}" for l, a, e in TELAS])
def test_janelas_acessiveis(largura, altura, escala, tmp_path):
    saida = tmp_path / "medidas.json"
    proc = subprocess.run(
        [sys.executable, str(RAIZ / "tests" / "harness_janelas.py"), "--largura", str(largura),
         "--altura", str(altura), "--escala", str(escala), "--saida", str(saida)],
        cwd=RAIZ, capture_output=True, env={**os.environ, "PYTHONIOENCODING": "utf-8"}, encoding="utf-8", timeout=180,
    )
    assert proc.returncode == 0, f"o arnês caiu:\n{proc.stdout}\n{proc.stderr}"
    resultado = json.loads(saida.read_text(encoding="utf-8"))
    print(json.dumps(resultado["tela"]), json.dumps(resultado["principal"]))
    for medida in resultado["medidas"]:
        print(medida["gesto"], medida["moldura"], "rolagem", medida["rolagem_vertical_max"])
    assert len(resultado["medidas"]) >= 6, "a régua mediu menos gestos do que faz — não prova nada"
    assert resultado["falhas"] == [], "\n".join(resultado["falhas"])


def test_a_janela_nasce_com_lugar_para_os_titulos(qapp):
    """Páginas estreitas com títulos longos, uma delas escondida, que só aparece depois: cabem todos, sem as setas do Qt."""
    janela, titulos = JanelaAcessivel("titulos"), [f"Página de número {i}" for i in range(10)]
    for titulo in titulos:
        janela.adicionar_aba(QLabel(titulo), titulo)
    janela.abas.setTabVisible(4, False)
    janela.show()
    qapp.processEvents()
    barra, nasceu = janela.abas.tabBar(), janela.width()
    assert not janela.abas.isTabVisible(4) and 0 < barra.sizeHint().width() <= barra.width()
    janela.abas.setTabVisible(4, True)
    qapp.processEvents()
    print(f"janela {janela.width()} px, títulos {barra.sizeHint().width()} de {barra.width()} px")
    assert janela.width() == nasceu and barra.sizeHint().width() <= barra.width()
    assert all(barra.rect().contains(barra.tabRect(i)) for i in range(len(titulos)))
    janela.reject()
