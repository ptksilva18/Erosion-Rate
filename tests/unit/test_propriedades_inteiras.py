"""O PROPERTIES SEM LINHA CORTADA (BUGS.md §53), na janela principal real com o projeto de exemplo: cada texto que quebra a linha tem a altura que ele pede na
largura que o painel lhe deu, em cada análise, também depois de estreitar e de alargar o painel."""
from __future__ import annotations

import pytest
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QLabel, QWidget

from core import analises as an

LONGAS = (an.TIPO_ROTA, an.TIPO_RISER, an.TIPO_CFD)      # as que cortavam: os nomes compridos e os avisos


def _cortadas(j) -> tuple[int, list[tuple]]:
    textos = [r for r in j.propriedades.findChildren(QLabel) if r.isVisible() and r.wordWrap()]
    return len(textos), [(r.text()[:60], r.width(), r.height(), r.heightForWidth(r.width())) for r in textos if r.height() < r.heightForWidth(r.width())]


@pytest.mark.parametrize("lingua", ("en", "pt"))
def test_nenhuma_linha_cortada(janela_principal, qapp, lingua):
    j = janela_principal
    j.definir_idioma(lingua)
    j.abrir_exemplo()
    vistas = 0
    for tipo in LONGAS:
        analise = next(a for a in j.projeto.analises if a.tipo == tipo)
        j.selecionar(analise.id)
        j.recalcular_analise()
        for largura in (None, 330, 620):
            if largura is not None:
                j.resizeDocks([j.dock_propriedades], [largura], Qt.Orientation.Horizontal)
            for _ in range(5):
                qapp.processEvents()
            quantas, cortadas = _cortadas(j)
            assert not cortadas, (tipo, largura, cortadas)
            vistas += quantas
    assert vistas > 200, f"a régua viu só {vistas} textos"


def test_o_texto_encolhe_quando_o_painel_alarga(janela_principal, qapp):
    """A altura mínima acompanha a largura nos dois sentidos: alargado, o texto não guarda a altura de quando era estreito."""
    from gui.widgets.propriedades import RotuloInteiro

    rotulo = RotuloInteiro("uma linha comprida que quebra em várias quando o painel é estreito " * 3)
    pai = QWidget()               # solto, o rótulo é uma janela, e o Qt não a deixa mais baixa que o mínimo
    rotulo.setParent(pai)
    pai.show()
    rotulo.show()                 # mudar de pai esconde o rótulo, e um rótulo escondido não recebe o tamanho novo
    rotulo.resize(120, 40)
    estreito = rotulo.minimumHeight()
    rotulo.resize(900, 40)
    assert estreito > rotulo.minimumHeight() == rotulo.heightForWidth(900) > 0
    rotulo.setText("curta")
    assert rotulo.minimumHeight() == rotulo.heightForWidth(rotulo.width())
