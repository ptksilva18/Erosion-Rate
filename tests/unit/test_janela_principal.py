"""A janela principal pelo caminho da tela: o leiaute, os resultados selecionáveis, os avisos uma vez."""
from __future__ import annotations

from PyQt6.QtCore import Qt


def test_leiaute(janela_principal):
    j = janela_principal
    assert j.centralWidget() is j.abas_centrais
    assert [j.abas_centrais.tabText(i) for i in range(j.abas_centrais.count())] == ["Model", "Results", "Charts"]
    areas = {
        "Project": Qt.DockWidgetArea.LeftDockWidgetArea,
        "Properties": Qt.DockWidgetArea.RightDockWidgetArea,
        "Messages": Qt.DockWidgetArea.BottomDockWidgetArea,
    }
    for dock in (j.dock_projeto, j.dock_propriedades, j.dock_mensagens):
        assert dock.isVisible(), dock.windowTitle()
        assert j.dockWidgetArea(dock) == areas[dock.windowTitle()]
    menus = [a.text().replace("&", "") for a in j.menuBar().actions()]
    assert menus == ["File", "Edit", "View", "Tools", "Help"]
    # a área de trabalho é a MAIOR: pelo menos metade da altura e metade da largura da janela
    c = j.abas_centrais
    print(f"janela {j.width()}x{j.height()} · centro {c.width()}x{c.height()} · mensagens {j.dock_mensagens.height()} · "
          f"projeto {j.dock_projeto.width()} · propriedades {j.dock_propriedades.width()}")
    assert c.height() >= 0.5 * j.height() and c.width() >= 0.5 * j.width()
    assert j.minimumWidth() <= 1093 and j.minimumHeight() <= 582  # cabe em 1366 × 728 a 125 %


def test_resultados_selecionaveis(janela_principal):
    painel = janela_principal.resultados
    painel.definir({"Pressure": [(0.0, 100.0), (10.0, 99.5)], "Temperature": [(0.0, 60.0)]})
    assert [painel.variavel.itemText(i) for i in range(painel.variavel.count())] == ["Pressure", "Temperature"]
    assert painel.tabela.rowCount() == 2
    painel.variavel.setCurrentText("Temperature")
    assert painel.tabela.rowCount() == 1 and painel.tabela.item(0, 1).text() == "60.000"
    assert painel.tabela.item(0, 1).toolTip() == "60.0"   # o exato na dica (D-2026-12-19-4)


def test_avisos_uma_vez(janela_principal):
    painel = janela_principal.mensagens
    painel.limpar()
    mostradas = painel.mostrar_avisos(["a", "b", "a", "", "c", "b"], "Erosion 1", "id1")
    assert mostradas == ["a", "b", "c"]
    assert [(m.gravidade, m.origem, m.id_origem, m.texto) for m in painel.mensagens] == \
        [("aviso", "Erosion 1", "id1", x) for x in "abc"]
    assert [painel.tabela.item(i, 3).text() for i in range(painel.tabela.rowCount())] == ["a", "b", "c"]
    assert {painel.tabela.item(i, 1).text() for i in range(3)} == {janela_principal.t("ui.msg.gravidade.aviso")}


def test_geometria_volta(qapp, tmp_path):
    from PyQt6.QtCore import QSettings

    from gui.main import MainWindow

    ini = str(tmp_path / "config.ini")
    primeira = MainWindow(QSettings(ini, QSettings.Format.IniFormat))
    primeira.show()
    primeira.resize(900, 600)
    qapp.processEvents()
    primeira.close()
    qapp.processEvents()
    segunda = MainWindow(QSettings(ini, QSettings.Format.IniFormat))
    segunda.show()
    qapp.processEvents()
    assert (segunda.width(), segunda.height()) == (900, 600)
    segunda.close()
    for j in (primeira, segunda):
        j.deleteLater()
    qapp.processEvents()
