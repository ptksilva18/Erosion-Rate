"""Os formulários alinhados, pela tela: a janela-modelo das réguas (tests/janela_exemplo.py), aberta por cima da janela principal;
todo campo numérico começa na MESMA coordenada x e tem a MESMA largura — dentro de uma moldura e entre elas —, e a
escolha (combobox) começa na mesma coluna, com pelo menos a largura dos numéricos."""
from __future__ import annotations

from PyQt6.QtCore import QPoint

from gui.widgets.accessible_window import LARGURA_NUMERICA
from tests.janela_exemplo import JanelaExemplo


def test_campos_alinhados_entre_molduras(janela_principal, qapp):
    janela = JanelaExemplo(janela_principal)
    janela.open()
    qapp.processEvents()
    caixas = list(janela.campos.values())
    xs = sorted({caixa.mapTo(janela, QPoint(0, 0)).x() for caixa in caixas})
    larguras = sorted({caixa.width() for caixa in caixas})
    print(f"{len(caixas)} campos · x distintos {xs} · larguras distintas {larguras}")
    assert len(caixas) >= 10, "a régua mediu poucos campos — não prova o alinhamento entre molduras"
    assert len(xs) == 1, f"os campos começam em {len(xs)} colunas diferentes: {xs}"
    assert larguras == [LARGURA_NUMERICA]
    # a escolha (combobox) na mesma coluna e com pelo menos a largura dos numéricos
    x_modelo = janela.modelo.mapTo(janela, QPoint(0, 0)).x()
    print(f"escolha: x {x_modelo} · largura {janela.modelo.width()}")
    assert x_modelo == xs[0] and janela.modelo.width() >= LARGURA_NUMERICA
