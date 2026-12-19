"""O RISER FLEXÍVEL PELA TELA (regra 3): a janela principal real cria a análise de erosão do flexível (a base), abre
Tools → New flexible riser analysis…, escolhe a catenária estática (ou importa os pontos de um CSV), digita as camadas
da seção, Calcula, e a régua LÊ o que a tela mostra — a tabela da janela, a árvore (o riser debaixo da base), o
Properties, a aba Results, o perfil e a seção na aba Model (as cotas, a legenda, as cores), os gráficos R(s) e E(s)
na aba Charts e o painel Messages —, comparando cada texto ao repr do número do domínio (core/dnv/riser.py, que é o
executor ao bit). As duas escolhas do raio da conta (D-2026-12-19-1): o MBR de projeto (o padrão) e o raio local do
perfil (marcado). Também: a célula que não é número, a base que não é flexível, a ida e volta no arquivo com o
Recalcular e a troca de língua."""
from __future__ import annotations

from core import analises as an
from core.dnv import executor, sensibilidade, vida
from core.dnv import riser as riser_dnv
from core.dnv.caso import Caso
from core.geometria import riser as riser_geo
from gui.desenhos import escala
from gui.widgets.formatacao import linhas_intermediarios, linhas_saidas, unidade
from tests.unit.test_janela_graficos import _texto_cabe

BASE = Caso(componente="flexivel", d=0.15, mbr=3.0, v_ls=3.0, v_gs=8.0, carga_areia=2.0, t_fita_mm=1.0)
CATENARIA = {"h": 1000.0, "theta": 10.0, "passo": 50.0}
CAMADAS = [{"tipo": "carcaca", "espessura_mm": 8.0}, {"tipo": "barreira_pressao", "espessura_mm": 10.0}]
# um perfil por pontos com um trecho de raio MENOR que o MBR de projeto (3 m) e um trecho reto no fim
PONTOS = [{"x": 0.0, "y": 0.0, "z": 0.0}, {"x": 1.0, "y": 0.0, "z": -1.0}, {"x": 1.5, "y": 0.5, "z": -2.5},
          {"x": 1.5, "y": 0.5, "z": -5.0}, {"x": 1.5, "y": 0.5, "z": -7.5}]


def _nova_erosao(janela, qapp, caso: Caso) -> an.Analise:
    janela.acao_erosao.trigger()
    qapp.processEvents()
    dialogo = janela.dialogo_aberto
    dialogo.preencher(caso)
    dialogo.botao_calcular.click()
    dialogo.close()
    qapp.processEvents()
    return janela.analise(dialogo.id_analise)


def _abrir_riser(janela, qapp):
    janela.acao_riser.trigger()
    qapp.processEvents()
    dialogo = janela.dialogo_aberto
    assert dialogo is not None and dialogo.isVisible()
    return dialogo


def _digitar_catenaria(dialogo) -> None:
    """Como o usuário: a origem na caixa, os três números digitados, as camadas pelos botões e pela caixa."""
    dialogo.fonte.setCurrentIndex(dialogo.fonte.findData("catenaria"))
    for chave, valor in CATENARIA.items():
        dialogo.campos[chave].setText(repr(valor))
    for linha, camada in enumerate(CAMADAS):
        dialogo.camadas.botao_adicionar.click()
        caixa = dialogo.camadas.caixa(linha)
        caixa.setCurrentIndex(caixa.findData(camada["tipo"]))
        dialogo.camadas.tabela.item(linha, 1).setText(repr(camada["espessura_mm"]))


def _entradas(r_do_perfil: bool) -> dict:
    return {"fonte": "catenaria", "pontos": [], **CATENARIA, "r_do_perfil": r_do_perfil, "camadas": CAMADAS}


def _tabela(tabela) -> list[tuple[str, ...]]:
    return [tuple(tabela.item(i, j).text() for j in range(tabela.columnCount())) for i in range(tabela.rowCount())]


def _legenda(vista) -> list[tuple[str, str, str]]:
    return [tuple(vista.legenda.item(i, j).text() for j in range(3)) for i in range(vista.legenda.rowCount())]


def _texto_r(r) -> str:
    return "" if r is None else ("∞" if r == float("inf") else repr(r))


def _linhas_do_grafico(eixos):
    return [linha for linha in eixos.get_lines() if linha.get_label() and not linha.get_label().startswith("_")]


def _tres_graficos_do_caso_que_governa(g, t, res) -> None:
    """Com o riser selecionado, a sensibilidade, a vida e o F(α) da aba Charts são os do caso que governa
    (res.caso_governante; a escolha do dono de 2026-12-19): a régua lê a curva, o ponto e o texto e compara ao
    domínio refeito à mão com esse caso."""
    caso = res.caso_governante
    gov = res.governante
    linha_caso = (t("ui.graf.riser.caso_mbr", mbr=res.caso_base.mbr) if gov is None else
                  t("ui.graf.riser.caso_ponto", ponto=gov.ponto.numero, s=gov.ponto.s, r=gov.ponto.r))
    ref = executor.calcular(caso)
    assert ref.e_ly_mm_ano == res.resultado.e_ly_mm_ano          # o caso reproduz o resultado que vale, ao bit
    # a sensibilidade ao raio de curvatura (o campo MBR do caso: o MBR de projeto, ou o R local do ponto)
    g.tipo.setCurrentIndex(g.tipo.findData("sensibilidade"))
    assert g.moldura_sensibilidade.isVisibleTo(g)
    g.campo.setCurrentIndex(g.campo.findData("mbr"))
    g.saida.setCurrentIndex(g.saida.findData("e_ly_mm_ano"))
    g.n.setValue(11)
    g.desenhar()
    grade = sensibilidade.grade(g.inicio.value(), g.fim.value(), 11)
    curva, ponto = _linhas_do_grafico(g.tela.figura.axes[0])
    assert list(curva.get_xdata()) == grade
    assert list(curva.get_ydata()) == [p.saida("e_ly_mm_ano") for p in sensibilidade.variar(caso, "mbr", grade)]
    assert list(ponto.get_xdata()) == [caso.mbr] and list(ponto.get_ydata()) == [ref.e_ly_mm_ano]
    linhas = g.situacao.text().splitlines()
    assert linhas[:2] == [linha_caso, t("ui.graf.ponto_texto", x=caso.mbr, y=ref.e_ly_mm_ano)]
    # a vida até a espessura da fita da carcaça
    g.tipo.setCurrentIndex(g.tipo.findData("vida"))
    g.espessura.setValue(caso.t_fita_mm)
    g.horizonte.setValue(1000.0)
    g.desenhar()
    anos = vida.vida_anos(caso.t_fita_mm, ref.e_ly_mm_ano)
    assert g.situacao.text().splitlines()[:3] == [linha_caso, t("ui.graf.taxa_texto", taxa=ref.e_ly_mm_ano),
                                                  t("ui.graf.vida_texto", anos=anos, e_adm=caso.t_fita_mm)]
    curva = _linhas_do_grafico(g.tela.figura.axes[0])[0]
    assert list(curva.get_ydata()) == [e for _, e in vida.curva_perda(ref.e_ly_mm_ano, 1000.0)]
    # o F(α) do material com o ângulo de impacto do caso
    g.tipo.setCurrentIndex(g.tipo.findData("f_alfa"))
    g.desenhar()
    alfa = sensibilidade.alfa_do_caso_graus(caso, ref)
    f = ref.intermediarios["F_alpha"].valor
    _, ponto = _linhas_do_grafico(g.tela.figura.axes[0])
    assert list(ponto.get_xdata()) == [alfa] and list(ponto.get_ydata()) == [f]
    assert g.situacao.text().splitlines() == [linha_caso, t("ui.graf.f_texto", alfa=alfa, f=f)]
    # o mesmo riser de novo (recalculado, ou outro riser): o gráfico escolhido fica
    g.definir_riser(res)
    assert g.tipo.currentData() == "f_alfa" and g.situacao.text().splitlines()[0] == linha_caso
    # a caixa Chart só lista o que vale para um riser (D-2026-12-19-3: «único que não fez» era a rota), e cada
    # gráfico da lista desenha alguma coisa, sem o texto de «selecione outra análise»
    tipos = [g.tipo.itemData(i) for i in range(g.tipo.count())]
    assert tipos == ["riser_raio", "riser_perda", "sensibilidade", "vida", "f_alfa", "validacao"]
    vazios = {t(chave) for chave in ("ui.graf.sem_caso", "ui.graf.sem_rota", "ui.graf.sem_riser")}
    for tipo in tipos:
        g.tipo.setCurrentIndex(g.tipo.findData(tipo))
        g.desenhar()
        eixos = g.tela.figura.axes[0]
        assert eixos.get_lines() or eixos.patches or eixos.collections, tipo
        assert g.situacao.text() not in vazios and t("ui.graf.sem_taxa") not in g.situacao.text(), tipo
    g.definir_riser(res)   # recalculado: a validação, escolhida, também fica
    assert g.tipo.currentData() == "validacao"


def test_riser_catenaria_com_o_mbr_de_projeto(janela_principal, qapp):
    j = janela_principal
    j.definir_casas(None)   # View → Decimal places → todos os dígitos: a tela inteira em repr (D-2026-12-19-4)
    t = j.t
    base = _nova_erosao(j, qapp, BASE)
    dialogo = _abrir_riser(j, qapp)
    assert dialogo.base.currentData() == base.id and dialogo.base.currentText() == j.nome_analise(base)
    assert dialogo.fonte.currentData() == "catenaria" and not dialogo.r_do_perfil.isChecked()  # o padrão
    _digitar_catenaria(dialogo)
    assert dialogo.ler() == _entradas(False)
    dialogo.botao_calcular.click()
    qapp.processEvents()
    # o domínio, direto
    res = riser_dnv.calcular(riser_geo.validar(_entradas(False)), BASE)
    assert res.pontos == [] and res.resultado is res.base   # o MBR de projeto: uma conta só, a da base
    cat = res.perfil.catenaria
    print(f"a = {cat.a!r} m · comprimento {cat.comprimento!r} m · alcance {cat.alcance!r} m · "
          f"{len(res.perfil.pontos)} pontos · E_L,y = {res.base.e_ly_mm_ano!r} mm/ano")
    esperado = [(str(p.numero), repr(p.s), _texto_r(p.r), "") for p in res.perfil.pontos]
    assert _tabela(dialogo.tabela) == esperado
    assert esperado[-1][2] == repr(cat.a)   # o menor raio é a, no TDP (o último ponto)
    assert dialogo.situacao.text().splitlines() == [t("ui.riser.resumo_mbr", taxa=res.base.e_ly_mm_ano),
                                                    t("ui.ero.sem_avisos")]
    # a análise nasceu no projeto, debaixo da base, calculada e selecionada
    analise = j.analise(dialogo.id_analise)
    assert analise.tipo == an.TIPO_RISER and analise.depende_de == [base.id] and analise.entradas == _entradas(False)
    assert j.estado(analise) == an.CALCULADA and j.id_selecionado == analise.id
    assert j.itens[base.id].child(0) is j.itens[analise.id] and j.itens[analise.id].text(0) == "Flexible riser 1"
    dialogo.close()
    qapp.processEvents()
    # o Properties: as entradas e o resultado
    entradas = t("ui.prop.grupo.entradas")
    p = j.propriedades
    assert p.valor(entradas, t("ui.riser.base")) == j.nome_analise(base)
    assert p.valor(entradas, t("ui.riser.fonte")) == "Static catenary"
    assert p.valor(entradas, t("ui.riser.h")) == "1000.0 m"
    assert p.valor(entradas, t("ui.riser.theta")) == "10.0 °"
    assert p.valor(entradas, t("ui.riser.passo")) == "50.0 m"
    assert p.valor(entradas, t("des.leg.riser.r_conta")) == "Design MBR of the base"
    assert p.valor(entradas, t("ui.riser.familia")) == "Not given"
    assert p.valor(entradas, t("ui.riser.prop.camada", n=2)) == "Internal pressure sheath · 10.0 mm"
    resultados = t("ui.prop.grupo.resultados")
    menor = res.perfil.menor_raio
    assert p.valor(resultados, t("des.leg.riser.r_min")) == f"{menor.r!r} m · s = {menor.s!r} m"
    for nome, valor in linhas_saidas(res.base, t):
        assert p.valor(resultados, nome) == repr(valor)
    # a aba Results: as saídas e os intermediários da base, em repr
    tab = j.resultados
    assert [tab.variavel.itemText(i) for i in range(tab.variavel.count())] == [t("ui.resultados.saidas"),
                                                                             t("ui.resultados.intermediarios")]
    tab.variavel.setCurrentIndex(1)
    assert [(tab.tabela.item(i, 0).text(), tab.tabela.item(i, 1).text()) for i in range(tab.tabela.rowCount())] \
        == [(n, repr(v)) for n, v in linhas_intermediarios(res.base, t)]
    # a aba Model: o perfil, as cotas verdadeiras, sem cor (uma perda só)
    vista = j.vista_modelo
    assert vista.escolha_desenho.isVisible() and vista.escolha_desenho.currentData() == "perfil"
    assert vista.titulo.text() == "Flexible riser — profile"
    assert vista.textos_cotas == [f"h = {cat.h!r} m", f"X = {cat.alcance!r} m"]
    assert vista.cores == {}
    u = unidade("mm/ano", t)
    legenda = _legenda(vista)
    print("\n".join(" | ".join(linha) for linha in legenda))
    assert legenda == [("Riser length from the top to the TDP (arc)", repr(cat.comprimento), "m"),
                       ("Catenary parameter a (the smallest radius, at the TDP)", repr(cat.a), "m"),
                       ("Horizontal distance from the top to the TDP X", repr(cat.alcance), "m"),
                       ("Smallest radius of curvature of the profile", repr(menor.r), "m"),
                       ("Position of the smallest radius from the top s", repr(menor.s), "m"),
                       ("Design minimum bend radius (MBR) of the base", "3.0", "m"),
                       ("Radius used in the calculation", "Design MBR of the base", ""),
                       (t("res.e_ly_mm_ano"), repr(res.base.e_ly_mm_ano), u)]
    assert t("des.nota.riser_sem_cor") in vista.notas.text().splitlines()
    # a seção: o D da base e as camadas em escala, o diâmetro externo pela soma compensada
    vista.escolha_desenho.setCurrentIndex(vista.escolha_desenho.findData("secao"))
    qapp.processEvents()
    assert vista.titulo.text() == "Flexible riser — cross-section" and vista.textos_cotas == ["D = 0.15 m"]
    assert _legenda(vista) == [("Carcass", "8.0", "mm"), ("Internal pressure sheath", "10.0", "mm"),
                               ("Minimum inner diameter of the carcass D", "0.15", "m"),
                               ("Outer diameter (D + 2 × the layers)", repr(0.15 + 2.0 * 18.0 / 1000.0), "m")]
    # a aba Charts: o raio ao longo do riser, depois a perda (uma só, com o MBR de projeto)
    g = j.graficos
    assert g.tipo.currentData() == "riser_raio" and g.riser is j.calculos[analise.id].resultado
    assert g.situacao.text().splitlines() == [t("ui.graf.riser.mbr_texto", mbr=3.0),
                                              t("ui.graf.riser.r_min_texto", r=menor.r, s=menor.s, ponto=menor.numero)]
    g.tipo.setCurrentIndex(g.tipo.findData("riser_perda"))
    g.desenhar()
    assert g.situacao.text() == t("ui.graf.riser.perda_mbr", taxa=res.base.e_ly_mm_ano)
    # a sensibilidade, a vida e o F(α): o caso da base, com o MBR de projeto
    _tres_graficos_do_caso_que_governa(g, t, res)
    # a lista do riser (o item mais longo é o do raio) cabe na caixa em cada língua
    j.abas_centrais.setCurrentIndex(2)
    for lingua in ("en", "pt", "es", "en"):
        j.definir_idioma(lingua)
        for _ in range(3):  # a coluna segue os pedidos de layout na fila (RolagemVertical)
            qapp.processEvents()
        cabe, medida = _texto_cabe(g.tipo)
        print(f"{lingua} tipo (riser): {medida}")
        assert cabe, f"{lingua}: {medida}"
    t = j.t
    # vindo de uma análise de erosão, o riser abre no raio ao longo do riser
    g.definir_caso(BASE, False)
    g.definir_riser(res)
    assert g.tipo.currentData() == "riser_raio"
    # um riser ainda não calculado: a sensibilidade pede o riser calculado, não «nenhuma análise de erosão»
    g.definir_riser(None)
    g.tipo.setCurrentIndex(g.tipo.findData("sensibilidade"))
    g.desenhar()
    assert g.situacao.text() == t("ui.graf.sem_riser")


def test_riser_com_o_raio_local_do_perfil(janela_principal, qapp):
    j = janela_principal
    j.definir_casas(None)   # todos os dígitos: a tela em repr (D-2026-12-19-4)
    t = j.t
    _nova_erosao(j, qapp, BASE)
    dialogo = _abrir_riser(j, qapp)
    _digitar_catenaria(dialogo)
    dialogo.r_do_perfil.setChecked(True)
    n = len(j.mensagens.mensagens)
    dialogo.botao_calcular.click()
    qapp.processEvents()
    res = riser_dnv.calcular(riser_geo.validar(_entradas(True)), BASE)
    gov = res.governante
    print(f"{len(res.pontos)} pontos calculados · governa o ponto {gov.ponto.numero} (R = {gov.ponto.r!r} m) · "
          f"E_L,y = {gov.resultado.e_ly_mm_ano!r} mm/ano")
    taxas = {c.ponto.numero: c.resultado.e_ly_mm_ano for c in res.pontos}
    assert len(taxas) == len(res.perfil.pontos)   # na catenária todo ponto tem raio finito
    assert _tabela(dialogo.tabela) == [(str(p.numero), repr(p.s), _texto_r(p.r), repr(taxas[p.numero]))
                                       for p in res.perfil.pontos]
    assert dialogo.situacao.text().splitlines() == [
        t("ui.riser.resumo_local", taxa=gov.resultado.e_ly_mm_ano, ponto=gov.ponto.numero, s=gov.ponto.s,
          r=gov.ponto.r),
        t("ui.ero.n_avisos", n=len(res.avisos))]
    # os avisos no Messages, cada um uma vez, como o domínio os dá
    avisos = [m.texto for m in j.mensagens.mensagens[n:] if m.gravidade == "aviso"]
    assert avisos == [t(a.chave, **a.params) for a in res.avisos]
    assert [a.chave for a in res.avisos] == ["aviso.riser.r_do_perfil", "aviso.riser.catenaria_estatica",
                                             "aviso.riser.r_acima_mbr", "aviso.riser.r_acima_50d"]
    analise = j.analise(dialogo.id_analise)
    dialogo.close()
    qapp.processEvents()
    # a aba Results: as saídas no ponto que governa e a perda anual de cada ponto
    tab = j.resultados
    titulo_perda = f"{t('res.e_ly_mm_ano')} [{unidade('mm/ano', t)}]"
    assert [tab.variavel.itemText(i) for i in range(tab.variavel.count())] == \
        [t("ui.riser.res.saidas_ponto", ponto=gov.ponto.numero), t("ui.resultados.intermediarios"), titulo_perda]
    assert [(tab.tabela.item(i, 0).text(), tab.tabela.item(i, 1).text()) for i in range(tab.tabela.rowCount())] \
        == [(n_, repr(v)) for n_, v in linhas_saidas(gov.resultado, t)]
    tab.variavel.setCurrentIndex(2)
    assert [(tab.tabela.item(i, 0).text(), tab.tabela.item(i, 1).text()) for i in range(tab.tabela.rowCount())] \
        == [(t("ui.riser.res.ponto", ponto=c.ponto.numero, s=c.ponto.s, r=c.ponto.r), repr(c.resultado.e_ly_mm_ano))
            for c in res.pontos]
    # a aba Model: cada trecho na cor da perda do seu ponto de baixo; a legenda diz o ponto que governa
    vista = j.vista_modelo
    assert vista.cores == escala.cores({numero - 1: e for numero, e in taxas.items()})
    assert vista.cores[gov.ponto.numero - 1] == "#d7191c"   # o maior: vermelho
    assert (f"{t('res.e_ly_mm_ano')} — governing point {gov.ponto.numero}", repr(gov.resultado.e_ly_mm_ano),
            unidade("mm/ano", t)) in _legenda(vista)
    assert ("Radius used in the calculation", "Local radius of the profile", "") in _legenda(vista)
    assert t("des.nota.riser_cores") in vista.notas.text().splitlines()
    assert j.propriedades.valor(t("ui.prop.grupo.entradas"), t("des.leg.riser.r_conta")) == \
        "Local radius of the profile"
    # a aba Charts: o raio e a perda ao longo do riser
    g = j.graficos
    g.tipo.setCurrentIndex(g.tipo.findData("riser_perda"))
    g.desenhar()
    assert g.situacao.text() == t("ui.graf.riser.perda_texto", taxa=gov.resultado.e_ly_mm_ano,
                                  ponto=gov.ponto.numero, s=gov.ponto.s, r=gov.ponto.r)
    # a sensibilidade, a vida e o F(α): o caso do ponto que governa (o raio local dele no lugar do MBR)
    assert g.riser.caso_governante == res.caso_governante
    _tres_graficos_do_caso_que_governa(g, t, g.riser)
    assert j.estado(analise) == an.CALCULADA


def test_pontos_importados_de_csv(janela_principal, qapp, tmp_path):
    j = janela_principal
    j.definir_casas(None)   # todos os dígitos: a tela em repr (D-2026-12-19-4)
    t = j.t
    _nova_erosao(j, qapp, BASE)
    dialogo = _abrir_riser(j, qapp)
    dialogo.fonte.setCurrentIndex(dialogo.fonte.findData("pontos"))
    assert dialogo.pontos.isVisible() and not dialogo.catenaria.isVisible()
    arquivo = tmp_path / "riser.csv"
    # as colunas em outra ordem e o separador «;»: o cabeçalho diz qual é qual
    arquivo.write_text("z;x;y\n" + "".join(f"{p['z']!r};{p['x']!r};{p['y']!r}\n" for p in PONTOS), encoding="utf-8")
    assert dialogo.importar_csv(arquivo)
    assert dialogo.pontos.ler() == PONTOS
    assert dialogo.situacao.text() == t("ui.riser.csv_lido", n=5, caminho=str(arquivo))
    ruim = tmp_path / "ruim.csv"
    ruim.write_text("x;y;depth\n1;2;3\n", encoding="utf-8")
    assert not dialogo.importar_csv(ruim)
    assert dialogo.pontos.ler() == PONTOS   # o arquivo recusado não mexe na tabela
    assert dialogo.situacao.text() == t("ui.ero.erro", erro=t("erro.csv.cabecalho", linha=1, esperado="x, y, z"))
    n = len(j.mensagens.mensagens)
    dialogo.botao_calcular.click()
    qapp.processEvents()
    entradas = {"fonte": "pontos", "pontos": PONTOS, "h": None, "theta": None, "passo": None, "r_do_perfil": False,
                "camadas": []}
    assert dialogo.ler() == entradas
    res = riser_dnv.calcular(riser_geo.validar(entradas), BASE)
    raios = [p.r for p in res.perfil.pontos]
    print("R dos pontos:", raios)
    assert raios[0] is None and raios[-1] is None and raios[3] == float("inf")   # as pontas; o trecho reto
    menor = res.perfil.menor_raio
    assert menor.r < BASE.mbr
    assert _tabela(dialogo.tabela) == [(str(p.numero), repr(p.s), _texto_r(p.r), "") for p in res.perfil.pontos]
    assert _tabela(dialogo.tabela)[3][2] == "∞"
    avisos = [m.texto for m in j.mensagens.mensagens[n:] if m.gravidade == "aviso"]
    assert avisos == [t("aviso.riser.r_abaixo_mbr", r=menor.r, ponto=menor.numero, s=menor.s, mbr=3.0)]
    dialogo.close()
    qapp.processEvents()
    vista = j.vista_modelo
    assert vista.textos_cotas == []   # sem catenária: sem cotas de h e X
    legenda = _legenda(vista)
    assert legenda[0] == ("Riser length (sum of the chords between the points)", repr(res.perfil.pontos[-1].s), "m")
    assert t("des.nota.riser_menger") in vista.notas.text().splitlines()
    # a seção sem camadas: só o furo
    vista.escolha_desenho.setCurrentIndex(vista.escolha_desenho.findData("secao"))
    qapp.processEvents()
    assert _legenda(vista) == [("Minimum inner diameter of the carcass D", "0.15", "m")]


def test_celulas_que_nao_sao_numero(janela_principal, qapp):
    j = janela_principal
    t = j.t
    _nova_erosao(j, qapp, BASE)
    dialogo = _abrir_riser(j, qapp)
    _digitar_catenaria(dialogo)
    casos = [
        (lambda: dialogo.campos["theta"].setText("10,5"), t("erro.riser.campo_texto", campo="θ", texto="10,5")),
        (lambda: dialogo.camadas.tabela.item(1, 1).setText("1e"), t("erro.riser.celula_camada", camada=2, texto="1e")),
    ]
    for gesto, motivo in casos:
        _digitar_de_novo(dialogo)
        gesto()
        dialogo.botao_calcular.click()
        qapp.processEvents()
        texto = t("ui.ero.erro", erro=motivo)
        assert dialogo.situacao.text() == texto and dialogo.tabela.rowCount() == 0
        assert j.mensagens.mensagens[-1].texto == texto and j.mensagens.mensagens[-1].gravidade == "erro"
    dialogo.fonte.setCurrentIndex(dialogo.fonte.findData("pontos"))
    dialogo.pontos.definir(PONTOS)
    dialogo.pontos.tabela.item(2, 1).setText("")
    dialogo.botao_calcular.click()
    qapp.processEvents()
    assert dialogo.situacao.text() == t("ui.ero.erro", erro=t("erro.riser.celula_ponto", ponto=3, campo="y", texto=""))
    assert [a.tipo for a in j.projeto.analises] == ["erosao"]   # nada guardado


def _digitar_de_novo(dialogo) -> None:
    dialogo.fonte.setCurrentIndex(dialogo.fonte.findData("catenaria"))
    for chave, valor in CATENARIA.items():
        dialogo.campos[chave].setText(repr(valor))
    dialogo.camadas.definir(CAMADAS)


def test_so_a_erosao_de_flexivel_serve_de_base(janela_principal, qapp):
    j = janela_principal
    t = j.t
    _nova_erosao(j, qapp, Caso(componente="tubo_reto", d=0.15, v_ls=3.0, v_gs=8.0, carga_areia=2.0))
    dialogo = _abrir_riser(j, qapp)
    assert dialogo.base.count() == 0 and dialogo.sem_base.text() == t("ui.riser.sem_base")
    _digitar_catenaria(dialogo)
    dialogo.botao_calcular.click()
    qapp.processEvents()
    assert dialogo.situacao.text() == t("ui.ero.erro", erro=t("erro.base.sem_base"))
    analise = j.analise(dialogo.id_analise)
    assert j.estado(analise) == an.ERRO_CALCULO   # as entradas valem; falta a base (como na rota)
    dialogo.close()
    qapp.processEvents()
    # o Model desenha o perfil (não precisa da base) e recusa a seção (precisa do D da base)
    vista = j.vista_modelo
    assert vista.titulo.text() == "Flexible riser — profile" and vista.cores == {}
    vista.escolha_desenho.setCurrentIndex(vista.escolha_desenho.findData("secao"))
    qapp.processEvents()
    assert vista.titulo.text() == t("ui.des.riser.sem_base")
    assert j.graficos.situacao.text() == t("ui.graf.sem_riser")


def test_ida_e_volta_no_arquivo_recalcular_e_lingua(janela_principal, qapp, tmp_path):
    j = janela_principal
    j.definir_casas(None)   # todos os dígitos: a tela em repr (D-2026-12-19-4)
    base = _nova_erosao(j, qapp, BASE)
    dialogo = _abrir_riser(j, qapp)
    _digitar_catenaria(dialogo)
    dialogo.r_do_perfil.setChecked(True)
    dialogo.accept()   # OK sem calcular: o riser entra no projeto, não calculado
    qapp.processEvents()
    riser = j.projeto.analises[1]
    assert riser.depende_de == [base.id] and riser.entradas == _entradas(True) and j.estado(riser) == an.NAO_CALCULADA
    caminho = tmp_path / "riser.json"
    assert j._gravar(caminho)
    j.abrir_arquivo(caminho)
    qapp.processEvents()
    base_lida, riser_lido = j.projeto.analises
    assert (base_lida.para_dict(), riser_lido.para_dict()) == (base.para_dict(), riser.para_dict())
    assert j.estado(base_lida) == an.NAO_CALCULADA and j.estado(riser_lido) == an.NAO_CALCULADA
    j.selecionar(riser_lido.id)
    assert j.vista_modelo.desenho is not None and j.vista_modelo.cores == {}   # abrir não calcula
    n = len(j.mensagens.mensagens)
    j.acao_recalcular.trigger()   # a base antes, depois o riser
    qapp.processEvents()
    t = j.t
    assert [m.texto for m in j.mensagens.mensagens[n:] if m.gravidade == "info"] == \
        [t("ui.log.calculado", nome=j.nome_analise(base_lida)), t("ui.log.calculado", nome=j.nome_analise(riser_lido))]
    esperado = riser_dnv.calcular(riser_geo.validar(riser_lido.entradas), Caso.de_dict(base_lida.entradas))
    calculado = j.calculos[riser_lido.id].resultado
    assert [c.resultado.como_dict() for c in calculado.pontos] == [c.resultado.como_dict() for c in esperado.pontos]
    assert j.vista_modelo.cores != {}
    # a troca de língua: a árvore, o Model e a Charts
    j.definir_idioma("pt")
    qapp.processEvents()
    assert j.itens[riser_lido.id].text(0) == "Riser flexível 1"
    assert j.vista_modelo.titulo.text() == "Riser flexível — perfil"
    gov = esperado.governante
    assert j.graficos.situacao.text().splitlines()[0] == "MBR de projeto da base: 3.0 m."
    j.graficos.tipo.setCurrentIndex(j.graficos.tipo.findData("riser_perda"))
    j.graficos.desenhar()
    assert j.graficos.situacao.text() == (f"Maior perda anual: {gov.resultado.e_ly_mm_ano!r} mm/ano no ponto "
                                          f"{gov.ponto.numero} (s = {gov.ponto.s!r} m, R = {gov.ponto.r!r} m).")
    j.definir_idioma("es")
    qapp.processEvents()
    assert j.itens[riser_lido.id].text(0) == "Riser flexible 1"
    j.definir_idioma("en")


def test_familia_preenche_a_pilha_e_confere(janela_principal, qapp):
    """D-2026-12-19-6 pela tela: a família na caixa, «Fill typical layers» só com a tabela vazia, as espessuras em
    branco recusam o cálculo com o número da camada, os avisos da conferência no resumo, no Messages e no
    Properties, a família no Properties e na legenda da seção, e os números iguais aos sem camadas."""
    j = janela_principal
    j.definir_casas(None)
    t = j.t
    _nova_erosao(j, qapp, BASE)
    dialogo = _abrir_riser(j, qapp)
    assert dialogo.familia.currentData() is None and dialogo.familia.currentText() == "Not given"
    assert [dialogo.familia.itemText(i) for i in range(dialogo.familia.count())] == [
        "Not given", "II — Rough bore pipe", "III — Rough bore reinforced pipe"]
    assert not dialogo.botao_pilha.isEnabled()                     # sem família
    dialogo.familia.setCurrentIndex(dialogo.familia.findData("III"))
    assert dialogo.botao_pilha.isEnabled()                         # família e tabela vazia
    dialogo.botao_pilha.click()
    tabela = dialogo.camadas.tabela
    assert [dialogo.camadas.caixa(i).currentData() for i in range(tabela.rowCount())] == [
        "carcaca", "barreira_pressao", "armadura_pressao", "armadura_tracao", "armadura_tracao", "capa_externa"]
    assert [tabela.item(i, 1).text() for i in range(tabela.rowCount())] == [""] * 6
    assert dialogo.situacao.text() == "6 typical layers of family III filled in: type the thicknesses."
    assert not dialogo.botao_pilha.isEnabled()                     # a tabela tem camadas: o botão não as apaga
    dialogo.fonte.setCurrentIndex(dialogo.fonte.findData("catenaria"))
    for chave, valor in CATENARIA.items():
        dialogo.campos[chave].setText(repr(valor))
    dialogo.botao_calcular.click()
    qapp.processEvents()
    assert dialogo.situacao.text() == t("ui.ero.erro", erro=t("erro.riser.celula_camada", camada=1, texto=""))
    # as espessuras digitadas; a camada 3 trocada por isolamento: falta a armadura de pressão da família III, e o
    # isolamento (3) fica dentro das armaduras de tração (4 e 5)
    for linha, espessura in enumerate((8.0, 10.0, 6.0, 4.0, 4.0, 12.0)):
        tabela.item(linha, 1).setText(repr(espessura))
    dialogo.camadas.caixa(2).setCurrentIndex(dialogo.camadas.caixa(2).findData("isolamento"))
    entradas = dialogo.ler()
    assert entradas["familia"] == "III"
    dialogo.botao_calcular.click()
    qapp.processEvents()
    res = dialogo.calculo.resultado
    secao = [a for a in res.avisos if a.chave.startswith("aviso.secao.")]
    assert [(a.chave, a.params) for a in secao] == [("aviso.secao.falta.armadura_pressao", {"familia": "III"}),
                                                    ("aviso.secao.ordem.tracao_isolamento", {"dentro": 5, "fora": 3})]
    assert res.avisos[-2:] == secao                                # por último, depois dos da conta
    sem_camadas = riser_dnv.calcular(riser_geo.validar({**entradas, "camadas": [], "familia": None}), BASE)
    assert res.base.como_dict() == sem_camadas.base.como_dict()  # a seção não muda número nenhum
    assert dialogo.situacao.text().splitlines()[-1] == t("ui.ero.n_avisos", n=len(res.avisos))
    textos = [t(a.chave, **a.params) for a in secao]
    assert textos == ["Cross-section: family III has a pressure armour, and the layers have none.",
                      "Cross-section: layer 5 (tensile armour) is outside layer 3 (insulation); the insulation goes "
                      "between the tensile armours and the outer sheath."]
    painel = [m.texto for m in j.mensagens.mensagens if m.gravidade == "aviso"]
    assert all(texto in painel for texto in textos)
    analise = j.analise(dialogo.id_analise)
    assert analise.entradas["familia"] == "III"
    dialogo.close()
    qapp.processEvents()
    p = j.propriedades
    assert p.valor(t("ui.prop.grupo.entradas"), t("ui.riser.familia")) == "III — Rough bore reinforced pipe"
    assert p.valor(t("ui.prop.grupo.entradas"), t("ui.riser.prop.camada", n=3)) == "Insulation · 6.0 mm"
    vista = j.vista_modelo
    vista.escolha_desenho.setCurrentIndex(vista.escolha_desenho.findData("secao"))
    qapp.processEvents()
    assert _legenda(vista)[-1] == ("Product family", "III — Rough bore reinforced pipe", "")
    # um riser novo abre direto na seção: a coluna da unidade estica até a borda (BUGS.md §20: ela ficava na largura
    # do texto, a legenda estreita, até a próxima mudança de tamanho). As MESMAS 9 linhas na legenda (6 camadas, os
    # dois diâmetros e a família): com outro número de linhas a altura da legenda muda, e essa mudança de tamanho
    # escondia o defeito
    dialogo = _abrir_riser(j, qapp)
    dialogo.fonte.setCurrentIndex(dialogo.fonte.findData("catenaria"))
    for chave, valor in CATENARIA.items():
        dialogo.campos[chave].setText(repr(valor))
    dialogo.familia.setCurrentIndex(dialogo.familia.findData("III"))
    dialogo.botao_pilha.click()
    for linha in range(6):
        dialogo.camadas.tabela.item(linha, 1).setText("5.0")
    dialogo.botao_calcular.click()
    qapp.processEvents()
    dialogo.close()
    qapp.processEvents()
    assert vista.escolha_desenho.currentData() == "secao" and vista.legenda.isVisible()
    assert vista.legenda.rowCount() == 9
    cabecalho = vista.legenda.horizontalHeader()
    print("legenda:", [cabecalho.sectionSize(i) for i in range(3)], "área", vista.legenda.viewport().width())
    assert cabecalho.length() >= vista.legenda.viewport().width()
    # sem família: a chave nem vai às entradas, e o botão fica apagado mesmo com a tabela vazia
    dialogo = _abrir_riser(j, qapp)
    dialogo.familia.setCurrentIndex(0)   # «Not given»
    assert dialogo.familia.currentData() is None
    assert "familia" not in dialogo.ler() and not dialogo.botao_pilha.isEnabled()
    dialogo.familia.setCurrentIndex(dialogo.familia.findData("II"))
    assert dialogo.botao_pilha.isEnabled()
    dialogo.camadas.botao_adicionar.click()
    assert not dialogo.botao_pilha.isEnabled()                     # uma camada na tabela
    dialogo.camadas.remover()
    assert dialogo.botao_pilha.isEnabled()                         # vazia de novo
    dialogo.close()
    qapp.processEvents()
