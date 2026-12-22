"""O MATERIAL DO USUÁRIO PELA TELA (regra 3; D-2026-12-21-7): a janela principal real abre a janela de erosão, escolhe o
material do usuário, digita os números ou escolhe a análise de ensaio, Calcula, e a régua LÊ o que a tela mostra — a
tabela da janela, a árvore, o Properties, o gráfico F(α) e o Messages —, comparando ao número do domínio (a conta à mão
está em test_material_usuario.py). Também: o ensaio que muda, o projeto sem ensaio, a troca para um material da
biblioteca, a ida e volta no arquivo, o que cada escolha mostra e esconde, e as três línguas sem barra horizontal."""
from __future__ import annotations

import dataclasses

import pytest

from core import analises as an
from core.dnv import executor, materiais
from core.dnv.caso import Caso
from core.dnv.sensibilidade import curva_f_alfa
from gui.dialogs.erosao import DIGITADOS, DO_ENSAIO
from gui.widgets.celulas import exato
from idiomas import LINGUAS

PONTOS = [{"u_p": 20.0, "e": 5.1e-06}, {"u_p": 50.0, "e": 5.4e-05}, {"u_p": 200.0, "e": 0.0019}]
ENSAIO = {"pontos": PONTOS, "material": "duplex"}
BASE = Caso(d=0.15, v_ls=5.0, v_gs=20.0, carga_areia=5.0)
DIGITADO = dataclasses.replace(BASE, material="usuario", mat_rho_t=6123.4567, mat_k=3.71234e-9, mat_n=2.31,
                               mat_ductilidade="fragil")
LIGADO = dataclasses.replace(BASE, material="usuario", mat_rho_t=7750.0, mat_do_ensaio=True)


def _abrir(j, qapp):
    j.acao_erosao.trigger()
    qapp.processEvents()
    return j.dialogo_aberto


def _escolher(combo, chave, qapp) -> None:
    combo.setCurrentIndex(combo.findData(chave))
    qapp.processEvents()


def _ensaio(j, qapp, entradas: dict = ENSAIO) -> an.Analise:
    """Uma análise de ensaio nova pela janela dela, guardada pelo OK e ainda não calculada."""
    j.acoes_tipos[an.TIPO_ENSAIO].trigger()
    qapp.processEvents()
    dialogo = j.dialogo_aberto
    dialogo.preencher(entradas)
    dialogo.accept()
    qapp.processEvents()
    return j.analise(dialogo.id_analise)


def _calculada(j, qapp, caso: Caso, ensaio_id: str | None = None) -> an.Analise:
    dialogo = _abrir(j, qapp)
    dialogo.preencher(caso, ensaio_id)
    dialogo.botao_calcular.click()
    qapp.processEvents()
    assert dialogo.erro is None, dialogo.situacao.text()
    dialogo.accept()
    qapp.processEvents()
    return j.analise(dialogo.id_analise)


def _entradas(j) -> dict[str, str]:
    """As linhas do grupo das entradas no Properties, com o valor exato (o da dica e do Copy)."""
    linhas, = (linhas for titulo, linhas in j.propriedades.exatos if titulo == j.t("ui.prop.grupo.entradas"))
    return dict(linhas)


def _avisos(j, analise) -> list[str]:
    return [m.texto for m in j.mensagens.mensagens if m.gravidade == "aviso" and m.id_origem == analise.id]


def test_os_numeros_digitados(janela_principal, qapp):
    """O material escolhido na caixa, cada número marcado e digitado, o Calcular: a tabela da janela é a do domínio."""
    j, t = janela_principal, janela_principal.t
    dialogo = _abrir(j, qapp)
    dialogo.preencher(BASE)
    assert not dialogo.moldura_material.isVisible()
    _escolher(dialogo.material, materiais.USUARIO, qapp)
    assert dialogo.material.currentText() == t("material.usuario") and dialogo.moldura_material.isVisible()
    # nada marcado: o que a tela mostra apagado (os números do aço) não entra na conta
    assert [dialogo.caixas[c].isEnabled() for c in ("mat_k", "mat_n", "mat_rho_t")] == [False] * 3
    dialogo.botao_calcular.click()
    assert dialogo.situacao.text() == t("ui.ero.erro", erro=t("erro.material.falta", nome="K [(m/s)^−n]"))
    assert j.projeto.analises == []
    for campo, texto in (("mat_k", "3.71234e-9"), ("mat_n", "2.31"), ("mat_rho_t", "6123.4567")):
        dialogo.marcas[campo].click()
        dialogo.caixas[campo].lineEdit().setText(texto)
        dialogo.caixas[campo].lineEdit().textEdited.emit(texto)
    _escolher(dialogo.mat_ductilidade, "fragil", qapp)
    assert dialogo.ler_caso() == DIGITADO and dialogo.ensaio_id() is None
    dialogo.botao_calcular.click()
    qapp.processEvents()
    res = executor.calcular(DIGITADO)
    tela = {exato(dialogo.tabela.item(i, 0)): exato(dialogo.tabela.item(i, 1)) for i in range(dialogo.tabela.rowCount())}
    print(f"{len(tela)} linhas · E_L,y {tela['Annual thickness loss E_L,y [mm/year]']}")
    assert tela["Annual thickness loss E_L,y [mm/year]"] == repr(res.e_ly_mm_ano)
    assert tela[f"{t('inter.K')} [(m/s)^-n]"] == repr(3.71234e-9)
    assert tela[f"{t('inter.n')} [-]"] == repr(2.31) and tela[f"{t('inter.rho_t')} [kg/m³]"] == repr(6123.4567)
    dialogo.accept()
    # o Properties: os números do material, exatos, e a curva
    linhas = _entradas(j)
    assert linhas[t("ui.campo.material")] == t("material.usuario")
    assert linhas[t("ui.campo.mat_k")] == "3.71234e-09 (m/s)^−n" and linhas[t("ui.campo.mat_n")] == "2.31"
    assert linhas[t("ui.campo.mat_rho_t")] == "6123.4567 kg/m³"
    assert linhas[t("ui.campo.mat_ductilidade")] == t("ui.ero.ductilidade.fragil")
    assert t("ui.campo.mat_ensaio") not in linhas


def test_o_grafico_f_alfa_e_o_da_curva_do_usuario(janela_principal, qapp):
    j, t = janela_principal, janela_principal.t
    _calculada(j, qapp, DIGITADO)
    j.graficos.tipo.setCurrentIndex(j.graficos.tipo.findData("f_alfa"))
    j.graficos.desenhar()
    eixos = j.graficos.tela.figura.axes[0]
    linha = eixos.get_lines()[0]
    assert linha.get_label() == t("ui.graf.f_material", material="usuario") == f"F(α) — {t('material.usuario')}"
    assert list(zip(linha.get_xdata(), linha.get_ydata())) == curva_f_alfa(materiais.Ductilidade.FRAGIL)


def test_o_k_e_o_n_do_ensaio(janela_principal, qapp):
    """O ensaio ainda não calculado: o Calcular da erosão o calcula antes. A erosão fica debaixo dele na árvore, o
    Properties diz o ensaio e os dois números que entraram na conta."""
    j, t = janela_principal, janela_principal.t
    ensaio = _ensaio(j, qapp)
    assert j.estado(ensaio) == an.NAO_CALCULADA
    dialogo = _abrir(j, qapp)
    dialogo.preencher(LIGADO)
    assert [dialogo.mat_ensaio.itemData(i) for i in range(dialogo.mat_ensaio.count())] == [ensaio.id]
    assert dialogo.mat_ensaio.currentText() == j.nome_analise(ensaio) and dialogo.ensaio_id() == ensaio.id
    dialogo.botao_calcular.click()
    qapp.processEvents()
    assert dialogo.erro is None, dialogo.situacao.text()
    dialogo.accept()
    analise = j.analise(dialogo.id_analise)
    r = j.calculos[ensaio.id].resultado
    direto = executor.calcular(dataclasses.replace(LIGADO, mat_do_ensaio=False, mat_k=r.k, mat_n=r.n))
    print(f"K {r.k!r} · n {r.n!r} · E_L,y {j.calculos[analise.id].resultado.e_ly_mm_ano!r}")
    assert analise.depende_de == [ensaio.id] and analise.entradas == LIGADO.para_dict()
    assert j.estado(ensaio) == j.estado(analise) == an.CALCULADA
    assert j.calculos[analise.id].resultado.e_ly_mm_ano == direto.e_ly_mm_ano
    assert j.itens[analise.id].parent() is j.itens[ensaio.id]
    linhas = _entradas(j)
    assert linhas[t("ui.campo.mat_ensaio")] == j.nome_analise(ensaio)
    assert linhas[t("ui.campo.mat_k")] == f"{r.k!r} (m/s)^−n" and linhas[t("ui.campo.mat_n")] == repr(r.n)
    assert _avisos(j, analise) == [t("aviso.material.angulo")]   # 25 m/s: dentro dos 20 a 200 m/s do ensaio


def test_o_ensaio_que_muda(janela_principal, qapp):
    """Outros pontos no ensaio: a erosão fica desatualizada, o Properties não mostra um K velho, e o Recalcular dela usa o
    K novo. A análise de ensaio em uso não se apaga."""
    j, t = janela_principal, janela_principal.t
    ensaio = _ensaio(j, qapp)
    analise = _calculada(j, qapp, LIGADO, ensaio.id)
    antes = j.calculos[analise.id].resultado.e_ly_mm_ano
    j.selecionar(ensaio.id)
    j.editar_analise()
    qapp.processEvents()
    j.dialogo_aberto.preencher({"pontos": [{**p, "e": 2.0 * p["e"]} for p in PONTOS], "material": "duplex"})
    j.dialogo_aberto.accept()
    qapp.processEvents()
    assert j.estado(analise) == an.DESATUALIZADA
    j.selecionar(analise.id)
    qapp.processEvents()
    assert t("ui.campo.mat_k") not in _entradas(j) and t("ui.campo.mat_ensaio") in _entradas(j)
    j.recalcular_analise()
    depois = j.calculos[analise.id].resultado.e_ly_mm_ano
    assert j.estado(analise) == an.CALCULADA and abs(depois / antes - 2.0) < 1e-12
    j._confirmar_apagar = lambda nome: pytest.fail("não devia perguntar")
    j.selecionar(ensaio.id)
    j.apagar_analise()
    assert ensaio in j.projeto.analises


def test_o_projeto_sem_ensaio(janela_principal, qapp):
    """Sem análise de ensaio, a escolha dela fica apagada e o diz; o Calcular explica, e nada se cria."""
    j, t = janela_principal, janela_principal.t
    dialogo = _abrir(j, qapp)
    dialogo.preencher(LIGADO)
    assert not dialogo.mat_ensaio.isEnabled() and dialogo.mat_ensaio.currentText() == t("ui.ero.mat_sem_ensaio")
    assert dialogo.ensaio_id() is None
    dialogo.botao_calcular.click()
    assert dialogo.situacao.text() == t("ui.ero.erro", erro=t("erro.material.sem_ensaio"))
    assert j.projeto.analises == [] and [m.gravidade for m in j.mensagens.mensagens][-1] == "erro"


def test_a_janela_reabre_e_o_material_da_biblioteca_solta_o_ensaio(janela_principal, qapp):
    """Dois ensaios no projeto: a janela reabre com o que a análise usa, não com o primeiro. De volta a um material da
    biblioteca, a dependência sai e nenhum número do usuário fica guardado."""
    j = janela_principal
    primeiro, segundo = _ensaio(j, qapp), _ensaio(j, qapp, {**ENSAIO, "material": "ss316"})
    analise = _calculada(j, qapp, LIGADO, segundo.id)
    assert analise.depende_de == [segundo.id]
    j.editar_analise()
    qapp.processEvents()
    dialogo = j.dialogo_aberto
    assert dialogo.mat_ensaio.count() == 2 and dialogo.ensaio_id() == segundo.id != primeiro.id
    _escolher(dialogo.mat_fonte, DIGITADOS, qapp)
    assert dialogo.ensaio_id() is None
    _escolher(dialogo.material, "duplex", qapp)
    dialogo.accept()
    qapp.processEvents()
    assert analise.depende_de == [] and analise.entradas == dataclasses.replace(BASE, material="duplex").para_dict()
    assert not [campo for campo in analise.entradas if campo.startswith("mat_")]


def test_ida_e_volta_no_arquivo(janela_principal, qapp, tmp_path):
    j = janela_principal
    ensaio = _ensaio(j, qapp)
    analise = _calculada(j, qapp, LIGADO, ensaio.id)
    antes = j.calculos[analise.id].resultado.e_ly_mm_ano
    caminho = tmp_path / "material.erosao"
    assert j._gravar(caminho)
    j.abrir_arquivo(caminho)
    qapp.processEvents()
    lida = j.analise(analise.id)
    assert lida is not analise and lida.entradas == LIGADO.para_dict() and lida.depende_de == [ensaio.id]
    j.selecionar(lida.id)
    j.recalcular_analise()
    assert j.calculos[lida.id].resultado.e_ly_mm_ano == antes


def test_o_desenhar_antes_de_calcular(janela_principal, qapp):
    """A análise guardada pelo OK, sem conta: o Draw diz que o ensaio não está calculado e, com ele calculado, desenha."""
    j, t = janela_principal, janela_principal.t
    ensaio = _ensaio(j, qapp)
    dialogo = _abrir(j, qapp)
    dialogo.preencher(LIGADO, ensaio.id)
    dialogo.accept()
    qapp.processEvents()
    analise = j.analise(dialogo.id_analise)
    j.graficos.tipo.setCurrentIndex(j.graficos.tipo.findData("f_alfa"))
    j.graficos.desenhar()
    assert j.graficos.situacao.text() == t("ui.graf.erro", erro=t("erro.material.ensaio_nao_calculado"))
    j.selecionar(ensaio.id)
    j.projeto.analises.remove(analise)       # só o ensaio: o Recalcular dele não refaz a erosão
    j.recalcular_analise()
    j.projeto.analises.append(analise)
    j._atualizar_arvore()
    j.selecionar(analise.id)
    qapp.processEvents()
    assert j.estado(analise) == an.NAO_CALCULADA and j.graficos.caso.mat_k == j.calculos[ensaio.id].resultado.k
    j.graficos.desenhar()
    assert len(j.graficos.tela.figura.axes[0].get_lines()) == 2   # a curva e o ponto do caso


def test_o_tubo_reto_nao_pede_o_que_a_janela_esconde(janela_principal, qapp):
    """O material do usuário escolhido sem os números, e depois o tubo reto, que não os usa: a moldura deles some, e a conta
    sai. Antes da régua, ela era recusada por um campo que a tela não mostrava. A escolha do material fica à vista, e o
    Messages diz que o número é o do aço (D-2026-12-22-1)."""
    j, t = janela_principal, janela_principal.t
    dialogo = _abrir(j, qapp)
    dialogo.preencher(BASE)
    _escolher(dialogo.material, materiais.USUARIO, qapp)
    dialogo.botao_calcular.click()
    assert dialogo.erro.chave == "erro.material.falta"
    for fonte in (DIGITADOS, DO_ENSAIO):
        _escolher(dialogo.componente, "curva", qapp)
        _escolher(dialogo.mat_fonte, fonte, qapp)
        _escolher(dialogo.componente, "tubo_reto", qapp)
        assert not dialogo.moldura_material.isVisible() and dialogo.material.isVisible()
        dialogo.botao_calcular.click()
        direto = executor.calcular(dataclasses.replace(BASE, componente="tubo_reto"))
        assert dialogo.erro is None and dialogo.resultado.e_ly_mm_ano == direto.e_ly_mm_ano
        qapp.processEvents()
        assert set(_avisos(j, j.analise(dialogo.id_analise))) == {t("aviso.equacao_de_aco_usuario")}


@pytest.mark.parametrize("componente", ["tubo_reto", "solda_jusante"])
def test_o_material_e_o_agente_a_vista_onde_a_equacao_nao_os_usa(janela_principal, qapp, componente):
    """Um tubo reto de GRP, e um de aço com propante triturado, pela tela: o número é o do aço com quartzo, o material e o
    agente estão no Properties, e o Messages diz o que falta. Antes, o material nem aparecia, e a tela se calava."""
    j, t = janela_principal, janela_principal.t
    base = dataclasses.replace(BASE, componente=componente, h_solda=0.003)
    direto = executor.calcular(base)
    dialogo = _abrir(j, qapp)
    dialogo.preencher(base)
    assert dialogo.material.isVisible()
    dialogo.botao_calcular.click()
    qapp.processEvents()
    analise = j.analise(dialogo.id_analise)
    assert _avisos(j, analise) == [] and dialogo.situacao.text() == t("ui.ero.sem_avisos")
    _escolher(dialogo.material, "grp_epoxi", qapp)
    dialogo.botao_calcular.click()
    qapp.processEvents()
    assert dialogo.resultado.e_ly_mm_ano == direto.e_ly_mm_ano
    assert _avisos(j, analise) == [t("aviso.equacao_de_aco_baixa", material="grp_epoxi")]
    assert _entradas(j)[t("ui.campo.material")] == t("material.grp_epoxi")
    _escolher(dialogo.material, "aco_carbono", qapp)
    _escolher(dialogo.agente, "propante_triturado", qapp)
    dialogo.botao_calcular.click()
    qapp.processEvents()
    do_material, aviso = _avisos(j, analise)   # o Messages guarda as linhas de cada Calcular, na ordem
    print(aviso)
    assert do_material == t("aviso.equacao_de_aco_baixa", material="grp_epoxi")
    assert aviso == t("aviso.equacao_de_quartzo_baixa", agente="propante_triturado", k=6.0e-9, k_quartzo=2.0e-9)
    assert dialogo.resultado.e_ly_mm_ano == direto.e_ly_mm_ano


@pytest.mark.parametrize("lingua", LINGUAS)
def test_o_que_cada_escolha_mostra(janela_principal, qapp, lingua):
    """A escolha do material em todo componente; a moldura dele só com o do usuário, num componente que usa os números; o K
    e o n ou o ensaio, conforme a fonte; e a página sem barra horizontal em nenhuma das escolhas, nas três línguas."""
    j = janela_principal
    j.definir_idioma(lingua)
    _ensaio(j, qapp)
    dialogo = _abrir(j, qapp)
    vistos = 0
    for componente in ("curva", "tubo_reto", "solda_face", "solda_jusante", "sonda"):
        _escolher(dialogo.componente, componente, qapp)
        for material in ("aco_carbono", materiais.USUARIO):
            _escolher(dialogo.material, material, qapp)
            for fonte in (DIGITADOS, DO_ENSAIO):
                _escolher(dialogo.mat_fonte, fonte, qapp)
                moldura = componente not in ("tubo_reto", "solda_jusante") and material == materiais.USUARIO
                assert dialogo.material.isVisible(), (componente, material, fonte)
                assert dialogo.moldura_material.isVisible() is moldura, (componente, material, fonte)
                assert dialogo.linhas["mat_k"].isVisible() is (moldura and fonte == DIGITADOS)
                assert dialogo.linhas["mat_n"].isVisible() is (moldura and fonte == DIGITADOS)
                assert dialogo.mat_ensaio.isVisible() is (moldura and fonte == DO_ENSAIO)
                assert dialogo.linhas["mat_rho_t"].isVisible() is moldura
                assert dialogo.pagina_atual().horizontalScrollBar().maximum() == 0, (componente, material, fonte)
                vistos += 1
    assert vistos == 20


def test_o_k_recusado_so_conta_quando_esta_na_tela(janela_principal, qapp):
    """Um K que não é número segura o OK (a regra I); com o K do ensaio, a caixa sai da tela e não segura mais nada."""
    j = janela_principal
    _ensaio(j, qapp)
    dialogo = _abrir(j, qapp)
    dialogo.preencher(DIGITADO)
    dialogo.caixas["mat_k"].lineEdit().setText("2,x")
    dialogo.accept()
    qapp.processEvents()
    assert dialogo.isVisible() and len(j.projeto.analises) == 1
    _escolher(dialogo.mat_fonte, DO_ENSAIO, qapp)
    dialogo.accept()
    qapp.processEvents()
    assert not dialogo.isVisible() and j.projeto.analises[1].depende_de == [j.projeto.analises[0].id]
