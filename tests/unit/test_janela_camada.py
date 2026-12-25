"""OS DADOS DAS CAMADAS PELA TELA: a janela de uma camada (gui/dialogs/camada.py) aberta da tabela do riser, o que ela calcula, o que falta e o que
recusa; a coluna dos dados; e, com o riser calculado na janela principal, as propriedades, a legenda e os três desenhos das camadas na aba Model."""
from __future__ import annotations

import pytest
from PyQt6.QtCore import QPointF
from PyQt6.QtWidgets import QComboBox

import idiomas
from core.geometria import corte_camadas, desenho_riser
from core.geometria import riser as riser_geo
from core.geometria.camadas import conferencia, numeros
from gui.desenhos.vista_modelo import CAMADAS_3D, CORTE_CAMADAS, DESENHOS_RISER
from gui.dialogs.camada import JanelaCamada
from gui.dialogs.riser import JanelaRiser
from gui.widgets import texto_camadas
from tests import camadas_casos as casos
from tests.unit.test_camadas_do_flexivel import BASE, DENTRO
from tests.unit.test_janela_riser import _abrir_riser, _legenda, _nova_erosao

T = idiomas.Tradutor("pt")
AS_CAMADAS = casos.camadas()
COM_DADOS = [i for i, c in enumerate(AS_CAMADAS) if "dados" in c]


def _medidas():
    return conferencia.medir(casos.D, riser_geo.validar(casos.entradas()).camadas).camadas


def _janela(i: int, bruto: dict | None = None, **outros) -> JanelaCamada:
    m = _medidas()[i]
    lugar = {"dentro": m.dentro, "espessura": m.espessura, **outros}
    return JanelaCamada(T, AS_CAMADAS[i]["tipo"], i + 1, lugar["dentro"], lugar["espessura"], bruto)


@pytest.mark.parametrize("i", COM_DADOS)
def test_a_janela_mostra_e_devolve_os_dados(qapp, i):
    """Os dados guardados voltam iguais, e as contas são as do domínio, com todos os dígitos."""
    janela = _janela(i, AS_CAMADAS[i]["dados"])
    janela.show()
    qapp.processEvents()
    assert janela.ler() == AS_CAMADAS[i]["dados"] and janela.recusa() == ""
    contas = numeros.numeros(_medidas()[i])
    esperadas = [f"{texto_camadas.nome_da_conta(n, T)}: {n.valor!r} {n.unidade}" for n in contas] or [T("ui.camada.nada")]
    assert janela.contas.text().splitlines() == esperadas
    janela.close()


def test_as_contas_seguem_o_que_se_digita(qapp):
    janela = _janela(5)
    campos = janela.pagina.campos
    assert janela.ler() is None and janela.contas.text() == T("ui.camada.nada")
    campos["n"].setText("46")
    assert T("param.camada_fios_largura") in janela.contas.text() and T("param.camada_fios_n") not in janela.contas.text()     # o que falta, pelo nome
    campos["largura"].setText("12")
    campos["angulo"].setText("30.0")
    assert T("ui.camada.conta.avanco") in janela.contas.text() and T("ui.camada.faltam", campos=T("param.camada_fios_sentido")) in janela.contas.text()
    campos["sentido"].setCurrentIndex(campos["sentido"].findData("direita"))
    assert T("ui.camada.faltam", campos="").split(":")[0] not in janela.contas.text() and janela.recusa() == ""
    # fios a mais: a recusa aparece no lugar das contas, e o OK não a guarda
    campos["n"].setText("70")
    assert "70" in janela.contas.text() and janela.recusa() != ""
    janela.show()
    janela.accept()
    assert janela.isVisible() and janela.ler()["n"] == 70
    # a vírgula, o texto e o inteiro com casas
    for texto, trecho in (("4,6", "4,6"), ("muitos", "muitos"), ("4.5", "4.5")):
        campos["n"].setText(texto)
        assert trecho in janela.contas.text() and T("param.camada_fios_n") in janela.contas.text() and janela.recusa() != ""
    campos["n"].setText("46.0")
    assert janela.ler()["n"] == 46 and janela.recusa() == ""
    janela.botao_apagar.click()
    assert janela.ler() is None and janela.contas.text() == T("ui.camada.nada")
    janela.accept()
    assert not janela.isVisible()


def test_sem_o_diametro_so_se_conferem_os_campos(qapp):
    janela = _janela(5, AS_CAMADAS[5]["dados"], dentro=None)
    assert janela.contas.text() == T("ui.camada.sem_diametro") and janela.recusa() == ""
    janela.pagina.campos["angulo"].setText("90")
    assert janela.recusa() != ""


def test_uma_camada_de_duas_formas(qapp):
    """Fita ou capa: cada uma tem os campos dela, e guarda-se a que está à vista."""
    janela = _janela(4, AS_CAMADAS[4]["dados"])
    assert [janela.forma.itemData(i) for i in range(janela.forma.count())] == ["fitas", "extrudada"] and janela.pagina.forma == "fitas"
    janela.forma.setCurrentIndex(1)
    assert janela.ler() is None and janela.pagina.forma == "extrudada"
    janela.pagina.campos["material"].setText("PA11")
    assert janela.ler() == {"forma": "extrudada", "material": "PA11", "subcamadas": []}
    janela.forma.setCurrentIndex(0)
    assert janela.ler() == AS_CAMADAS[4]["dados"]


def test_as_partes_na_tabela(qapp):
    """Um ply a mais, um a menos, o ângulo dele; e as subcamadas que não somam a espessura."""
    janela = _janela(4, AS_CAMADAS[4]["dados"])
    partes = janela.pagina.partes
    partes.botao_adicionar.click()
    assert len(janela.ler()["plies"]) == 3 and janela.ler()["plies"][2] == {"angulo": None, "sentido": None}
    assert T("param.camada_ply_sentido") in janela.contas.text()
    caixa = partes.tabela.cellWidget(2, 1)
    assert isinstance(caixa, QComboBox)
    caixa.setCurrentIndex(caixa.findData("direita"))
    assert janela.ler()["plies"][2]["sentido"] == "direita" and T("param.camada_ply_sentido") not in janela.contas.text()
    partes.tabela.item(0, 0).setText("45")
    assert janela.recusa() != ""                                       # a sobreposição e a largura dão outro ângulo
    partes.tabela.item(0, 0).setText("")
    partes.tabela.setCurrentCell(2, 0)
    partes.botao_remover.click()
    assert janela.ler() == AS_CAMADAS[4]["dados"] and janela.recusa() == ""
    capa = _janela(1, AS_CAMADAS[1]["dados"])
    capa.pagina.partes.tabela.item(1, 0).setText("5.5")
    assert "8.5" in capa.contas.text() and "8.0" in capa.contas.text() and capa.recusa() != ""


def _riser(camadas: list[dict]) -> JanelaRiser:
    return JanelaRiser(T, casos.entradas(camadas=camadas), "b1", [("b1", "Base"), ("b2", "Outra")], None, None, {"b1": casos.D})


def test_a_coluna_dos_dados_na_tabela_do_riser(qapp):
    camadas = casos.camadas()
    camadas[5]["dados"]["largura"] = None
    camadas[7]["dados"]["n"] = 70
    janela = _riser(camadas)
    tabela = janela.camadas
    textos = [tabela.tabela.item(i, 2).text() for i in range(len(camadas))]
    completos = T("ui.camada.estado.completos")
    assert textos == [completos] * 5 + [T("ui.camada.estado.faltam", n=1), completos, T("ui.camada.estado.recusados"), completos, T("ui.camada.estado.sem")]
    assert janela.ler()["camadas"] == camadas
    # o lugar de cada camada é o da pilha de dentro para fora
    assert tabela.lugar(2) == (pytest.approx(DENTRO + 2.0 * 13.5, rel=1e-12), 6.2)
    tabela.tabela.item(1, 1).setText("")
    assert tabela.lugar(2) == (None, 6.2) and tabela.tabela.item(2, 2).text() == T("ui.camada.estado.informados")
    tabela.tabela.item(1, 1).setText("8.0")
    # a base que muda leva o diâmetro com ela
    janela.base.setCurrentIndex(1)
    assert tabela.lugar(0) == (None, 5.5) and tabela.tabela.item(0, 2).text() == T("ui.camada.estado.informados")


def test_trocar_o_tipo_guarda_os_dados_para_a_volta(qapp):
    janela = _riser(casos.camadas())
    caixa = janela.camadas.caixa(5)
    caixa.setCurrentIndex(caixa.findData("capa_externa"))
    assert janela.ler()["camadas"][5] == {"tipo": "capa_externa", "espessura_mm": 4.0} and janela.camadas.tabela.item(5, 2).text() == T("ui.camada.estado.sem")
    caixa.setCurrentIndex(caixa.findData("armadura_tracao"))
    assert janela.ler()["camadas"] == casos.camadas()


def test_o_ok_da_camada_poe_os_dados_na_tabela(qapp):
    janela = _riser(casos.camadas())
    tabela = janela.camadas
    tabela.tabela.setCurrentCell(9, 0)
    tabela.botao_dados.click()
    dela = janela.janela_camada
    assert dela.tipo == "capa_externa" and dela.numero == 10 and dela.ler() is None
    dela.pagina.campos["material"].setText("PA11")
    dela.reject()
    assert "dados" not in janela.ler()["camadas"][9]                   # cancelar não muda nada
    tabela.tabela.cellDoubleClicked.emit(9, 2)
    dela = janela.janela_camada
    dela.pagina.campos["material"].setText("PA11")
    dela.accept()
    assert janela.ler()["camadas"][9]["dados"] == {"forma": "extrudada", "material": "PA11", "subcamadas": []}
    assert tabela.tabela.item(9, 2).text() == T("ui.camada.estado.completos")
    # apagar os dados: a camada volta a ser só a espessura
    tabela.tabela.setCurrentCell(0, 0)
    tabela.botao_dados.click()
    janela.janela_camada.botao_apagar.click()
    janela.janela_camada.accept()
    assert janela.ler()["camadas"][0] == {"tipo": "carcaca", "espessura_mm": 5.5}


def _no_projeto(j, qapp, camadas: list[dict]):
    _nova_erosao(j, qapp, BASE)
    dialogo = _abrir_riser(j, qapp)
    dialogo.preencher(casos.entradas(camadas=camadas), dialogo.base_id())
    dialogo.botao_calcular.click()
    qapp.processEvents()
    analise = j.analise(dialogo.id_analise)
    dialogo.close()
    qapp.processEvents()
    return analise


def test_as_camadas_na_janela_principal(janela_principal, qapp):
    j = janela_principal
    j.definir_casas(None)
    analise = _no_projeto(j, qapp, casos.camadas())
    t, camadas = j.t, riser_geo.validar(casos.entradas()).camadas
    assert analise.entradas["camadas"] == casos.camadas()
    # as propriedades: os dados de cada uma ao lado da espessura e, nos resultados, as contas
    linhas = [linha for _titulo, grupo in j.propriedades.grupos for linha in grupo]
    for i, camada in enumerate(camadas, start=1):
        delas = [valor for nome, valor in linhas if nome == t("ui.riser.prop.camada", n=i)]
        assert delas[0].startswith(f"{t('camada.' + camada.tipo)} · {camada.espessura_mm!r} mm")
        assert ("dados" in AS_CAMADAS[i - 1]) == (" · " in delas[0].split("mm", 1)[1])
    contas = dict(texto_camadas.contas_por_camada(casos.D, camadas, t))
    assert sorted(contas) == [1, 3, 4, 5, 6, 7, 8, 9]
    assert [valor for nome, valor in linhas if nome == t("ui.riser.prop.camada", n=6)][1] == contas[6]
    # os desenhos: o corte e o 3D só existem num riser com camadas, e a legenda traz as contas
    vista = j.vista_modelo
    assert [vista.escolha_desenho.itemData(i) for i in range(vista.escolha_desenho.count())] == list(DESENHOS_RISER)
    n_contas = sum(len(numeros.numeros(m)) for m in _medidas())
    for desenho in ("secao", CORTE_CAMADAS, CAMADAS_3D):
        assert vista.escolher_desenho(desenho)
        qapp.processEvents()
        legenda = _legenda(vista)
        assert len([linha for linha in legenda if linha[0][:1].isdigit()]) == n_contas, desenho
        assert vista.escolha_desenho.currentData() == desenho
    angulo = _medidas()[5].helices[0].angulo
    assert (t("ui.camada.de_camada", n=6, camada=t("camada.armadura_tracao"), conta=t("ui.camada.conta.angulo")), repr(angulo), "°") in legenda
    assert vista.em_3d() and t("des3d.nota.camadas") in vista.notas.text()


def test_sem_camadas_os_desenhos_delas_nao_se_oferecem(janela_principal, qapp):
    j = janela_principal
    _no_projeto(j, qapp, [])
    vista = j.vista_modelo
    oferecidos = [vista.escolha_desenho.itemData(i) for i in range(vista.escolha_desenho.count())]
    assert oferecidos == [d for d in DESENHOS_RISER if d not in (CORTE_CAMADAS, CAMADAS_3D)]


def test_o_texto_de_uma_camada_no_corte_arrasta_se_e_guarda_se(janela_principal, qapp):
    """O lugar de um nome no corte é outro que o dele na seção: cada desenho guarda o seu, com a análise, fora das entradas."""
    j = janela_principal
    analise = _no_projeto(j, qapp, casos.camadas())
    vista = j.vista_modelo
    antes = dict(analise.entradas)

    def nome(desenho: str, ident: str):
        assert vista.escolher_desenho(desenho)
        qapp.processEvents()
        return next(i for i in vista.cena.items() if getattr(i, "ident", "") == ident)

    na_secao = nome("secao", desenho_riser.ident_camada(3)).deslocamento()
    no_corte = nome(CORTE_CAMADAS, corte_camadas.ident_corte(3))
    no_corte.setPos(no_corte.pos() + QPointF(5.0, -7.0))
    novo = no_corte.deslocamento()
    no_corte.ao_soltar(no_corte.ident, novo)
    qapp.processEvents()
    assert nome("secao", desenho_riser.ident_camada(3)).deslocamento() == na_secao
    assert nome(CORTE_CAMADAS, corte_camadas.ident_corte(3)).deslocamento() == pytest.approx(novo, rel=1e-9)
    assert j.analise(analise.id).entradas == antes
