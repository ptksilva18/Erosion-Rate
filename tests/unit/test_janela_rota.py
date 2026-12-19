"""A ROTA PELA TELA (regra 3): a janela principal real cria uma análise de erosão (a base), abre Tools → New route
analysis…, preenche os nós (digitando na tabela ou importando um CSV), Calcula e a régua LÊ o que a tela mostra — a
tabela da janela, a árvore (a rota debaixo da base), o Properties, a aba Results, as cotas e as cores do isométrico
na aba Model e as barras da aba Charts —, comparando cada texto ao repr do número do domínio (core/dnv/rota.py, que
é o executor ao bit). Também: a célula que não é número, o Recalcular que refaz a base antes, a ida e volta no
arquivo, a troca de língua e a base que não se apaga enquanto a rota depende dela."""
from __future__ import annotations

from dataclasses import replace

from core import analises as an
from core.dnv import rota as rota_dnv
from core.dnv.caso import Caso
from core.geometria import rota as rg
from gui.desenhos import escala
from gui.widgets.formatacao import nome_item_rota
from gui.widgets.tabela_nos import COL_R, COL_X, COL_Y

BASE = Caso(componente="tubo_reto", d=0.15, v_ls=3.0, v_gs=8.0, carga_areia=2.0, h_solda=0.003, alfa_sonda=30.0)


def no(x, y, z, componente="", r=None) -> dict:
    return {"x": x, "y": y, "z": z, "componente": componente, "r": r}


NOS = [no(0.0, 0.0, 0.0, "sonda"), no(12.5, 0.0, 0.0, "curva", 1.5), no(12.5, 0.0, -7.25, "te_cego"),
       no(12.5, 6.0, -7.25)]


def _nova_erosao(janela, qapp, caso: Caso, calcular: bool = True) -> an.Analise:
    janela.acao_erosao.trigger()
    qapp.processEvents()
    dialogo = janela.dialogo_aberto
    dialogo.preencher(caso)
    if calcular:
        dialogo.botao_calcular.click()
        dialogo.close()
    else:
        dialogo.accept()
    qapp.processEvents()
    return janela.analise(dialogo.id_analise)


def _abrir_rota(janela, qapp):
    janela.acao_rota.trigger()
    qapp.processEvents()
    dialogo = janela.dialogo_aberto
    assert dialogo is not None and dialogo.isVisible()
    return dialogo


def _tabela(tabela) -> list[tuple[str, ...]]:
    return [tuple(tabela.item(i, j).text() for j in range(tabela.columnCount())) for i in range(tabela.rowCount())]


def test_rota_calculada_pela_tela(janela_principal, qapp):
    j = janela_principal
    j.definir_casas(None)   # todos os dígitos: a tela em repr (D-2026-12-19-4); as 3 casas: test_casas_decimais.py
    t = j.t
    base = _nova_erosao(j, qapp, BASE)
    dialogo = _abrir_rota(j, qapp)
    assert dialogo.base.currentData() == base.id and dialogo.base.currentText() == j.nome_analise(base)
    # digitar na tabela: começa com 2 nós, apaga e escreve os 4 nós como o usuário escreve
    dialogo.nos.definir([])
    for linha, n in enumerate(NOS):
        dialogo.nos.botao_adicionar.click()
        caixa = dialogo.nos.caixa(linha)
        caixa.setCurrentIndex(caixa.findData(n["componente"]))
        for coluna, eixo in ((COL_X, "x"), (COL_Y, "y"), (COL_Y + 1, "z")):
            dialogo.nos.tabela.item(linha, coluna).setText(repr(n[eixo]))
        if n["r"] is not None:
            dialogo.nos.tabela.item(linha, COL_R).setText(repr(n["r"]))
    assert dialogo.ler() == {"linha": "producao", "nos": NOS}
    dialogo.botao_calcular.click()
    qapp.processEvents()
    # o domínio, direto
    rota = rg.validar({"linha": "producao", "nos": NOS})
    res = rota_dnv.calcular(rota, BASE)
    esperado = [(nome_item_rota(c.item, t), repr(c.resultado.e_lm_mm_ton), repr(c.resultado.e_ly_mm_ano), "")
                for c in res.itens]
    lido = _tabela(dialogo.tabela)
    print("\n".join(" | ".join(linha) for linha in lido))
    assert lido == esperado
    pior = res.pior
    assert dialogo.situacao.text().splitlines()[0] == t("ui.rota.pior", item=nome_item_rota(pior.item, t),
                                                         valor=pior.resultado.e_ly_mm_ano)
    # a análise nasceu no projeto, debaixo da base, calculada e selecionada
    analise = j.analise(dialogo.id_analise)
    assert analise.tipo == "rota" and analise.depende_de == [base.id] and analise.entradas == dialogo.ler()
    assert j.estado(analise) == an.CALCULADA and j.id_selecionado == analise.id
    item_base = j.itens[base.id]
    assert item_base.childCount() == 1 and item_base.child(0) is j.itens[analise.id]
    assert j.itens[analise.id].text(0) == "Route 1 — Production line"
    dialogo.close()
    qapp.processEvents()
    # a aba Results: E_L,m, E_L,y por componente, em repr
    resultados = j.resultados
    nomes = [resultados.variavel.itemText(i) for i in range(resultados.variavel.count())]
    assert nomes == [f"{t('res.e_lm_mm_ton')} [mm/ton]", f"{t('res.e_ly_mm_ano')} [{t('unidade.mm_ano')}]"]
    resultados.variavel.setCurrentIndex(1)
    assert [(resultados.tabela.item(i, 0).text(), resultados.tabela.item(i, 1).text())
            for i in range(resultados.tabela.rowCount())] == [(n, y) for n, _m, y, _e in esperado]
    # o Properties: as entradas (o nó com o componente e o R) e o E_L,y de cada componente
    grupo = t("ui.prop.grupo.entradas")
    assert j.propriedades.valor(grupo, t("ui.rota.base")) == j.nome_analise(base)
    assert j.propriedades.valor(grupo, t("ui.rota.prop.no", n=2)) == "(12.5, 0.0, 0.0) m · Pipe bend · R = 1.5 D"
    titulo = t("ui.prop.grupo.resultados")
    u_ano = t("unidade.mm_ano")
    for calculado in res.itens:
        item, y = calculado.item, calculado.resultado.e_ly_mm_ano
        if item.tipo == rg.TRECHO:
            rotulo, valor = t("ui.rota.prop.trecho", de=item.inicio, ate=item.fim), f"E_L,y = {y!r} {u_ano}"
        else:
            rotulo = t("ui.rota.prop.no", n=item.inicio)
            valor = f"{t('componente.' + item.componente)}: E_L,y = {y!r} {u_ano}"
        assert j.propriedades.valor(titulo, rotulo) == valor
    # a aba Model: o isométrico com as cotas verdadeiras e cada componente na cor da sua E_L,y
    vista = j.vista_modelo
    assert vista.titulo.text() == "Production line — isometric"
    assert vista.textos_cotas == [f"L = {c!r} m" for c in rg.comprimentos(rota)] == \
        ["L = 12.5 m", "L = 7.25 m", "L = 6.0 m"]
    taxas = {i: c.resultado.e_ly_mm_ano for i, c in enumerate(res.itens)}
    assert vista.cores == escala.cores(taxas) and len(vista.cores) == len(res.itens)
    assert vista.cores[res.itens.index(pior)] == "#d7191c"   # o maior: a última parada (vermelho)
    legenda = [(vista.legenda.item(i, 0).text(), vista.legenda.item(i, 1).text())
               for i in range(vista.legenda.rowCount())]
    assert ("Total route length (true length)", repr(25.75)) in legenda
    assert ("Deflection at node 2 (not used by the bend model)", "90.0") in legenda
    u = nomes[1]
    for c in res.itens:
        assert (f"{nome_item_rota(c.item, t)} — {u}", repr(c.resultado.e_ly_mm_ano)) in legenda
    # a aba Charts: as barras por componente, os mesmos números
    graficos = j.graficos
    assert graficos.tipo.currentData() == "rota"
    # a caixa Chart só lista o que vale para uma rota (D-2026-12-19-3): as barras e a validação
    assert [graficos.tipo.itemData(i) for i in range(graficos.tipo.count())] == ["rota", "validacao"]
    assert graficos.barras == [(nome_item_rota(c.item, t), c.resultado.e_ly_mm_ano) for c in res.itens]
    assert graficos.situacao.text().splitlines()[0] == dialogo.situacao.text().splitlines()[0]


def test_celula_que_nao_e_numero(janela_principal, qapp):
    j = janela_principal
    _nova_erosao(j, qapp, BASE)
    dialogo = _abrir_rota(j, qapp)
    dialogo.nos.tabela.item(1, COL_X).setText("1,5")
    dialogo.botao_calcular.click()
    qapp.processEvents()
    t = j.t
    texto = t("ui.ero.erro", erro=t("erro.rota.celula", no=2, campo="x", texto="1,5"))
    assert dialogo.situacao.text() == texto and dialogo.tabela.rowCount() == 0
    assert j.mensagens.mensagens[-1].texto == texto and j.mensagens.mensagens[-1].gravidade == "erro"
    assert [a.tipo for a in j.projeto.analises] == ["erosao"]  # nada guardado


def test_rota_errada_vai_ao_messages_e_ao_estado(janela_principal, qapp):
    j = janela_principal
    _nova_erosao(j, qapp, BASE)
    dialogo = _abrir_rota(j, qapp)
    dialogo.nos.definir([no(0.0, 0.0, 0.0), no(1.0, 0.0, 0.0), no(1.0, 1.0, 0.0)])  # canto sem curva
    dialogo.botao_calcular.click()
    qapp.processEvents()
    t = j.t
    motivo = t("erro.rota.deflexao_sem_componente", no=2, delta=90.0)
    assert dialogo.situacao.text() == t("ui.ero.erro", erro=motivo)
    analise = j.analise(dialogo.id_analise)
    assert j.estado(analise) == an.ERRO_ENTRADA and j.itens[analise.id].toolTip(1) == motivo
    assert j.vista_modelo.titulo.text() == t("ui.des.erro", erro=motivo)


def test_importar_csv(janela_principal, qapp, tmp_path):
    j = janela_principal
    _nova_erosao(j, qapp, BASE)
    dialogo = _abrir_rota(j, qapp)
    arquivo = tmp_path / "rota.csv"
    arquivo.write_text("x;y;z;component;r\n0;0;0;sonda;\n12.5;0;0;curva;1.5\n12.5;0;-7.25;te_cego;\n"
                       "12.5;6;-7.25;;\n", encoding="utf-8")
    assert dialogo.importar_csv(arquivo)
    assert dialogo.nos.ler() == NOS
    assert dialogo.situacao.text() == j.t("ui.rota.csv_lido", n=4, caminho=str(arquivo))
    ruim = tmp_path / "ruim.csv"
    ruim.write_text("x;y;z;component;r\n1;2;3;elbow;\n", encoding="utf-8")
    assert not dialogo.importar_csv(ruim)
    assert dialogo.nos.ler() == NOS  # o arquivo recusado não mexe na tabela
    t = j.t
    assert dialogo.situacao.text() == t("ui.ero.erro", erro=t("erro.csv.componente", linha=2, texto="elbow"))


def test_recalcular_refaz_a_base_antes_e_ida_e_volta(janela_principal, qapp, tmp_path):
    j = janela_principal
    base = _nova_erosao(j, qapp, BASE)
    dialogo = _abrir_rota(j, qapp)
    dialogo.nos.definir(NOS)
    dialogo.accept()  # OK sem calcular: a rota entra no projeto, não calculada
    qapp.processEvents()
    rota = j.projeto.analises[1]
    assert rota.depende_de == [base.id] and j.estado(rota) == an.NAO_CALCULADA
    caminho = tmp_path / "rota.json"
    assert j._gravar(caminho)
    j.abrir_arquivo(caminho)
    qapp.processEvents()
    base_lida, rota_lida = j.projeto.analises
    assert (base_lida.para_dict(), rota_lida.para_dict()) == (base.para_dict(), rota.para_dict())
    assert j.estado(base_lida) == an.NAO_CALCULADA and j.estado(rota_lida) == an.NAO_CALCULADA
    # o Model já desenha a rota (sem cor): abrir não calcula
    j.selecionar(rota_lida.id)
    assert j.vista_modelo.desenho is not None and j.vista_modelo.cores == {}
    assert j.graficos.situacao.text() == j.t("ui.graf.sem_rota")
    # Recalcular na rota: a base é calculada ANTES, depois a rota
    n = len(j.mensagens.mensagens)
    j.acao_recalcular.trigger()
    qapp.processEvents()
    t = j.t
    registro = [m.texto for m in j.mensagens.mensagens[n:] if m.gravidade == "info"]
    assert registro == [t("ui.log.calculado", nome=j.nome_analise(base_lida)),
                        t("ui.log.calculado", nome=j.nome_analise(rota_lida))]
    assert j.estado(base_lida) == an.CALCULADA and j.estado(rota_lida) == an.CALCULADA
    esperado = rota_dnv.calcular(rg.validar(rota_lida.entradas), Caso.de_dict(base_lida.entradas))
    assert [c.resultado.como_dict() for c in j.calculos[rota_lida.id].resultado.itens] == \
        [c.resultado.como_dict() for c in esperado.itens]
    # a base não se apaga enquanto a rota depende dela
    j.selecionar(base_lida.id)
    j.acao_apagar.trigger()
    assert len(j.projeto.analises) == 2 and j.mensagens.mensagens[-1].gravidade == "erro"
    # mudar a base deixa a rota desatualizada
    base_lida.entradas = replace(BASE, carga_areia=3.0).para_dict()
    j._atualizar_arvore()
    assert j.estado(rota_lida) == an.DESATUALIZADA


def test_troca_de_lingua(janela_principal, qapp):
    j = janela_principal
    _nova_erosao(j, qapp, BASE)
    dialogo = _abrir_rota(j, qapp)
    dialogo.nos.definir(NOS)
    dialogo.botao_calcular.click()
    dialogo.close()
    qapp.processEvents()
    j.definir_idioma("pt")
    qapp.processEvents()
    rota = j.projeto.analises[1]
    assert j.itens[rota.id].text(0) == "Rota 1 — Linha de produção"
    assert j.vista_modelo.titulo.text() == "Linha de produção — isométrico"
    assert [nome for nome, _ in j.graficos.barras[:3]] == ["Nó 1 — Sonda intrusiva de erosão", "Tubo reto 1–2",
                                                          "Nó 2 — Curva"]
    t = j.t
    da_rota = [m.texto for m in j.mensagens.mensagens if m.gravidade == "info" and m.id_origem == rota.id]
    assert da_rota[-1] == t("ui.log.calculado", nome="Rota 1 — Linha de produção")  # a linha antiga, em pt
    j.definir_idioma("es")
    qapp.processEvents()
    assert j.itens[rota.id].text(0) == "Ruta 1 — Línea de producción"
    j.definir_idioma("en")
