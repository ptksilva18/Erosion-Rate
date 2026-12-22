"""AS ANÁLISES DE gui/tipos/ PELA TELA (regra 3): a janela principal real abre cada uma pelo menu Tools, preenche a janela,
Calcula e a régua LÊ o que a tela mostra — o resumo na janela, a aba Results, o Properties, a aba Model, a aba Charts, a
árvore e o Messages —, comparando cada texto ao número do domínio (a conta de cada análise refeita à mão está em
test_ensaio_ajuste.py, test_sonda_inversa.py, test_gestao_areia.py e test_choke_diagnostico.py). Também: a base que muda
de componente, a base que muda de entrada, a ida e volta no arquivo, a troca de língua e a janela que mostra campos a
mais sem ganhar a barra horizontal."""
from __future__ import annotations

import dataclasses

import pytest
from PyQt6.QtWidgets import QLabel

from core import analises as an
from core.dnv import choke_diagnostico, ensaio_ajuste, gestao_areia, sonda_inversa
from core.dnv.caso import Caso
from gui.desenhos.vista_modelo import VistaModelo
from gui.graficos import gestao_areia as grafico_gestao
from gui.graficos import sonda_inversa as grafico_sonda
from gui.graficos.painel import POR_SELECAO, PainelGraficos
from gui.tipos.registro import DEFINICOES
from gui.widgets.celulas import exato
from gui.widgets.textos import chave
from idiomas import LINGUAS, Tradutor

SONDA = Caso(componente="sonda", d=0.15, v_ls=2.0, v_gs=12.0, rho_l=800.0, rho_g=100.0, d_p_um=100.0,
             unidade_areia="ton_ano", carga_areia=5.0, material="aco_carbono", alfa_sonda=45.0)
CURVA = Caso(componente="curva", d=0.15, v_ls=2.0, v_gs=12.0, rho_g=100.0, unidade_areia="ton_ano", carga_areia=5.0)
PONTOS = [{"u_p": 20.0, "e": 5.1e-06}, {"u_p": 50.0, "e": 5.4e-05}, {"u_p": 200.0, "e": 0.0019}]
ENSAIO = {"pontos": PONTOS, "material": "duplex"}
MEDIDA = {"e_medida_mm_ano": 0.8}
GESTAO = {"e_adm_mm": 1.5, "vida_anos": 20.0, "capacidade": "por_acumulo", "volume_ano_m3": 1.0,
          "volume_acumulo_m3": 3.0, "intervalo_anos": 0.5, "rho_saturada": 2000.0, "rho_agua": 1000.0,
          "risco_sem": "alto", "risco_com": "medio", "salvaguardas": ["monitor_areia", "inspecao"]}
SINTOMAS = {"sintomas": ["vazao_fechado", "vazao_maior"]}


def _erosao(j, qapp, caso: Caso) -> an.Analise:
    j.acao_erosao.trigger()
    qapp.processEvents()
    dialogo = j.dialogo_aberto
    dialogo.preencher(caso)
    dialogo.accept()
    qapp.processEvents()
    return j.analise(dialogo.id_analise)


def _abrir(j, qapp, tipo: str):
    j.acoes_tipos[tipo].trigger()
    qapp.processEvents()
    dialogo = j.dialogo_aberto
    assert dialogo is not None and dialogo.isVisible() and dialogo.TIPO == tipo
    return dialogo


def _calcular(j, qapp, tipo: str, entradas: dict) -> tuple[an.Analise, object]:
    """A janela preenchida, o Calcular e o OK: (a análise guardada, a janela)."""
    dialogo = _abrir(j, qapp, tipo)
    dialogo.preencher(entradas)
    dialogo.botao_calcular.click()
    qapp.processEvents()
    assert dialogo.erro is None, dialogo.situacao.text()
    dialogo.accept()
    qapp.processEvents()
    assert not dialogo.isVisible()
    return j.analise(dialogo.id_analise), dialogo


def _telas(tabela) -> list[tuple[str, str]]:
    return [(tabela.item(i, 0).text(), tabela.item(i, 1).text()) for i in range(tabela.rowCount())]


def _exatos(tabela) -> list[tuple[str, str]]:
    return [(exato(tabela.item(i, 0)), exato(tabela.item(i, 1))) for i in range(tabela.rowCount())]


def _secao(j, qapp, nome: str) -> list[tuple[str, str]]:
    """As linhas exatas da aba Results com a variável `nome` escolhida."""
    caixa = j.resultados.variavel
    assert caixa.findText(nome) >= 0, (nome, [caixa.itemText(i) for i in range(caixa.count())])
    caixa.setCurrentIndex(caixa.findText(nome))
    qapp.processEvents()
    return _exatos(j.resultados.tabela)


def _curva(j, rotulo: str):
    """A linha do gráfico de rótulo `rotulo`: (os x, os y)."""
    eixos = j.graficos.tela.figura.axes[0]
    linha = next(x for x in eixos.get_lines() if x.get_label() == rotulo)
    return list(linha.get_xdata()), list(linha.get_ydata())


def _avisos(j, analise) -> list[str]:
    return [m.texto for m in j.mensagens.mensagens if m.gravidade == "aviso" and m.id_origem == analise.id]


def test_o_menu_abre_todas(janela_principal, qapp):
    j = janela_principal
    assert list(j.acoes_tipos) == list(DEFINICOES) == [an.TIPO_ENSAIO, an.TIPO_SONDA_INVERSA, an.TIPO_GESTAO,
                                                       an.TIPO_DIAGNOSTICO, an.TIPO_CFD]
    for lingua in LINGUAS:
        j.definir_idioma(lingua)
        for tipo, acao in j.acoes_tipos.items():
            assert acao.text() == j.t(DEFINICOES[tipo].chave_acao) and acao in j.menu_ferramentas.actions()
            dialogo = _abrir(j, qapp, tipo)
            assert dialogo.windowTitle() == j.t(dialogo.TITULO)
            dialogo.reject()
    assert j.projeto.analises == []   # abrir e cancelar não cria análise


def test_ensaio_de_material(janela_principal, qapp):
    j, t = janela_principal, janela_principal.t
    analise, dialogo = _calcular(j, qapp, an.TIPO_ENSAIO, ENSAIO)
    r = ensaio_ajuste.calcular(ensaio_ajuste.validar(ENSAIO))
    assert analise.entradas == ENSAIO and j.estado(analise) == an.CALCULADA
    nome = t("material.duplex")
    ajuste = [(t("ui.ens.res.n"), r.n), (t("ui.ens.res.k"), r.k),
              (t("ui.ens.res.n_ref", material=nome), r.material.n), (t("ui.ens.res.k_ref", material=nome), r.material.k)]
    print(ajuste)
    assert _telas(dialogo.tabela) == [(n, t.numero(v)) for n, v in ajuste]
    assert _exatos(dialogo.tabela) == [(n, repr(v)) for n, v in ajuste]
    assert _secao(j, qapp, t("ui.ens.sec.ajuste")) == [(n, repr(v)) for n, v in ajuste]
    u = t.exato()
    for secao, valor in (("ajustada", "ajustada"), ("razao", "razao"), ("razao_ref", "razao_referencia")):
        assert _secao(j, qapp, t("ui.ens.sec." + secao)) == \
            [(u("ui.ens.res.ponto", u=p.u_p), repr(getattr(p, valor))) for p in r.pontos]
    assert _secao(j, qapp, t("ui.ens.sec.local")) == [
        (u("ui.ens.res.par", de=20.0, ate=50.0), repr(r.pontos[0].n_local)),
        (u("ui.ens.res.par", de=50.0, ate=200.0), repr(r.pontos[1].n_local))]
    entradas = t("ui.prop.grupo.entradas")
    for i, ponto in enumerate(PONTOS, start=1):
        assert j.propriedades.valor_exato(entradas, t("ui.ens.prop.u_p", n=i)) == f"{ponto['u_p']!r} m/s"
        assert j.propriedades.valor_exato(entradas, t("ui.ens.prop.e", n=i)) == f"{ponto['e']!r} kg/kg"
    # o gráfico: os três pontos medidos e a curva ajustada, K·U_p^n
    assert j.graficos.tipo.currentData() == "ensaio_curva"
    assert _curva(j, t("ui.ens.leg.medida")) == ([20.0, 50.0, 200.0], [p["e"] for p in PONTOS])
    x, y = _curva(j, t("ui.ens.leg.ajuste"))
    assert all(e == pytest.approx(r.k * v ** r.n, rel=1e-12) for v, e in zip(x, y)) and (x[0], x[-1]) == (20.0, 200.0)
    # sem desenho: a aba Model diz qual é o tipo
    assert j.vista_modelo.titulo.text() == t("ui.des.sem_desenho_tipo", tipo=t("ui.analise.tipo.ensaio_material"))


def test_areia_pela_sonda(janela_principal, qapp):
    j, t = janela_principal, janela_principal.t
    _erosao(j, qapp, CURVA)
    base = _erosao(j, qapp, SONDA)
    analise, dialogo = _calcular(j, qapp, an.TIPO_SONDA_INVERSA, MEDIDA)
    # só a análise de sonda serve de base, e o Calcular calculou a base antes
    assert [dialogo.base.itemData(i) for i in range(dialogo.base.count())] == [base.id]
    assert analise.depende_de == [base.id] and j.estado(base) == j.estado(analise) == an.CALCULADA
    r = sonda_inversa.calcular(sonda_inversa.validar(MEDIDA), SONDA)
    nome = t("ui.sin.res.areia")
    areia = [(f"{nome} [{t('unidade.' + u)}]", v)
             for u, v in (("kg_s", r.m_p), ("g_s", r.g_s), ("ton_ano", r.ton_ano), ("ppmv", r.ppmv))]
    print(areia)
    assert _telas(dialogo.tabela) == [(n, t.numero(v)) for n, v in areia]
    assert _exatos(dialogo.tabela) == [(n, repr(v)) for n, v in areia]
    lidas = _secao(j, qapp, t("ui.sin.sec.areia"))
    assert lidas[:4] == [(n, repr(v)) for n, v in areia] and lidas[5] == (t("ui.sin.res.razao"), repr(r.razao_base))
    conferencia = dict(_secao(j, qapp, t("ui.sin.sec.conferencia")))
    e_ly = conferencia[f"{t('res.e_ly_mm_ano')} [{t('unidade.mm_ano')}]"]
    assert e_ly == repr(r.fechado.e_ly_mm_ano) and float(e_ly) == pytest.approx(0.8, rel=1e-12)
    # o Model: o componente da base, com a nota que o diz; o Charts: a curva e o ponto de operação
    assert j.vista_modelo.titulo.text() == t("ui.des.titulo", componente=t("componente.sonda"))
    assert j.vista_modelo.notas.text().splitlines()[-1] == t("ui.des.nota_base", nome=j.nome_analise(base))
    assert _curva(j, t("ui.graf.ponto_operacao")) == ([r.v_m], [r.ton_ano])
    x, y = _curva(j, t("ui.sin.leg.curva"))
    assert list(zip(x, y)) == [p[:2] for p in sonda_inversa.curva_velocidade(r, grafico_sonda.ALCANCE * r.v_m)]
    assert t("ui.sin.graf.ponto", v=r.v_m, e=0.8, ton=r.ton_ano) in j.graficos.situacao.text()


def test_gestao_de_areia(janela_principal, qapp):
    j, t = janela_principal, janela_principal.t
    _erosao(j, qapp, SONDA)
    base = _erosao(j, qapp, CURVA)
    analise, dialogo = _calcular(j, qapp, an.TIPO_GESTAO, GESTAO)
    assert [dialogo.base.itemData(i) for i in range(dialogo.base.count())] == [base.id]   # a sonda não é tubulação
    assert analise.entradas == GESTAO
    r = gestao_areia.calcular(gestao_areia.validar(GESTAO), CURVA)
    ton = f"[{t('unidade.ton_ano')}]"
    limite = t("ui.ges.limite." + r.limite)
    resumo = [(f"{t('ui.ges.res.aceitavel')} {ton}", repr(r.aceitavel_ton_ano)), (t("ui.ges.res.limite"), limite),
              (f"{t('ui.ges.res.atual')} {ton}", repr(r.atual_ton_ano)), (t("ui.ges.res.utilizacao"), repr(r.utilizacao))]
    print(resumo)
    assert _exatos(dialogo.tabela) == resumo
    areia = dict(_secao(j, qapp, t("ui.ges.sec.areia")))
    assert areia[f"{t('ui.ges.res.erosao')} {ton}"] == repr(r.erosao_ton_ano)
    assert areia[f"{t('ui.ges.res.capacidade')} {ton}"] == repr(r.capacidade_ton_ano)
    assert areia[t("ui.ges.res.classe")] == t.exato()("ui.ges.classe", n=3, inicio=10.0, fim=20.0)
    assert dict(_secao(j, qapp, t("ui.ges.sec.capacidade")))[t("ui.ges.res.rho_seca")] == repr(r.rho_seca)
    risco = _secao(j, qapp, t("ui.ges.sec.risco"))
    assert risco == [(t("ui.ges.risco_sem").rstrip(":"), t("ui.ges.risco.alto")),
                     (t("ui.ges.risco_com").rstrip(":"), t("ui.ges.risco.medio")),
                     (t("ui.ges.res.salvaguardas"), t("ui.ges.salvaguarda.monitor_areia")),
                     (t("ui.ges.res.salvaguardas"), t("ui.ges.salvaguarda.inspecao"))]
    # os avisos do domínio no Messages, um a um
    assert _avisos(j, analise) == [t(a.chave, **a.params) for a in r.avisos] and len(r.avisos) >= 1
    # o Model da curva e o Charts: a erosão, a capacidade e o ponto de operação
    assert j.vista_modelo.titulo.text() == t("ui.des.titulo", componente=t("componente.curva"))
    assert _curva(j, t("ui.ges.leg.atual")) == ([r.v_m], [r.atual_ton_ano])
    assert _curva(j, t("ui.ges.leg.capacidade"))[1] == [r.capacidade_ton_ano] * 2
    inicio, fim = (f * r.v_m for f in grafico_gestao.FAIXA)
    assert list(zip(*_curva(j, t("ui.ges.leg.erosao")))) == [p[:2] for p in gestao_areia.curva_velocidade(r, inicio, fim)]
    assert "outside a range" not in j.graficos.situacao.text()


@pytest.mark.parametrize("tipo,entradas,componente", [(an.TIPO_GESTAO, GESTAO, CURVA), (an.TIPO_SONDA_INVERSA, None, SONDA)],
                         ids=["gestao", "sonda"])
def test_o_grafico_diz_os_pontos_fora_de_uma_faixa(janela_principal, qapp, tipo, entradas, componente):
    """As curvas contra a velocidade vão até o dobro da base: com gás a 120 m/s, passam dos 200 m/s da Tabela 4-1, e a nota
    diz quantos pontos são (D-2026-12-22-2: a curva seguia sem dizer). A perda medida é pequena: a areia deduzida nos pontos
    de velocidade baixa fica abaixo de 500 ppmV."""
    j, t = janela_principal, janela_principal.t
    _erosao(j, qapp, dataclasses.replace(componente, v_ls=0.0, v_gs=120.0))
    _calcular(j, qapp, tipo, entradas or {"e_medida_mm_ano": 0.1})
    x, _ = _curva(j, t("ui.ges.leg.erosao" if tipo == an.TIPO_GESTAO else "ui.sin.leg.curva"))
    fora = sum(v > 200.0 for v in x)
    aviso = t("ui.graf.fora_de_faixa", n=fora, total=len(x))
    print(j.graficos.situacao.text())
    assert len(x) == 101 and 0 < fora < 101 and aviso in j.graficos.situacao.text()
    assert f"{fora} of 101" in aviso and "outside a range" in aviso


def test_avisos_do_lado_inseguro_na_tela(janela_principal, qapp):
    """D-2026-12-21-6: a gestão com os valores iniciais da janela numa carcaça de fita de 1 mm (0.5 mm contra 0.1 mm
    toleráveis) e a sonda com o F(α) = 1 na base avisam no Messages; as notas novas estão na janela, nas três línguas."""
    j = janela_principal
    flexivel = dataclasses.replace(CURVA, componente="flexivel", mbr=2.0, t_fita_mm=1.0)
    _erosao(j, qapp, flexivel)
    dialogo = _abrir(j, qapp, an.TIPO_GESTAO)
    iniciais = dialogo.iniciais()
    dialogo.reject()
    gestao, _ = _calcular(j, qapp, an.TIPO_GESTAO, iniciais)
    _erosao(j, qapp, dataclasses.replace(SONDA, f_conservador=True))
    sonda, _ = _calcular(j, qapp, an.TIPO_SONDA_INVERSA, MEDIDA)
    curva = sonda_inversa.calcular(sonda_inversa.validar(MEDIDA), SONDA).ton_ano
    deduzida = sonda_inversa.calcular(sonda_inversa.validar(MEDIDA), dataclasses.replace(SONDA, f_conservador=True))
    f = next(a.params["f"] for a in deduzida.avisos if a.chave == "aviso.sonda_inversa.f_conservador")
    for lingua in LINGUAS:
        j.definir_idioma(lingua)
        t = j.t
        assert t("aviso.gestao.carcaca_acima", valor=0.5, toleravel=0.1) in _avisos(j, gestao)
        esperado = t("aviso.sonda_inversa.f_conservador", f=f, deduzida=deduzida.ton_ano, da_curva=curva)
        assert esperado in _avisos(j, sonda)
        dialogo = _abrir(j, qapp, an.TIPO_GESTAO)
        dialogo.escolher(dialogo.capacidade, gestao_areia.POR_ANO)
        qapp.processEvents()
        visiveis = [r.text() for r in dialogo.findChildren(QLabel) if r.isVisible()]
        dialogo.reject()
        assert t("ui.ges.nota_erosao") in visiveis and t("ui.ges.nota_capacidade") in visiveis


def test_diagnostico_de_choke(janela_principal, qapp):
    j, t = janela_principal, janela_principal.t
    analise, dialogo = _calcular(j, qapp, an.TIPO_DIAGNOSTICO, SINTOMAS)
    r = choke_diagnostico.calcular(choke_diagnostico.validar(SINTOMAS))
    lidas = _telas(dialogo.tabela)
    print(lidas)
    assert [n for n, _ in lidas] == [t("ui.dgc.causa." + a.causa.chave) for a in r.causas]
    # as que explicam os dois sintomas com certeza antes da que explica um só como possível
    assert lidas[0][1] == t("ui.dgc.res.conta", n=2, total=2)
    furos = dict(lidas)[t("ui.dgc.causa.erosao_furos")]
    assert furos == t("ui.dgc.res.conta_possivel", n=2, total=2, possiveis=1)
    assert _secao(j, qapp, t("ui.dgc.sec.causas")) == lidas
    sede = _secao(j, qapp, t("ui.dgc.causa.erosao_sede"))
    assert sede[:3] == [(t("ui.dgc.res.explica"), t("ui.dgc.sintoma.vazao_fechado")),
                        (t("ui.dgc.res.explica"), t("ui.dgc.sintoma.vazao_maior")),
                        (t("ui.dgc.res.conferir"), t("ui.dgc.sintoma.vazamento"))]
    entradas = t("ui.prop.grupo.entradas")
    assert j.propriedades.valor(entradas, t("ui.dgc.prop.sintoma", n=2)) == t("ui.dgc.sintoma.vazao_maior")
    # sem gráfico próprio: só a validação, e o texto diz o tipo
    nome = t("ui.analise.tipo.choke_diagnostico")
    assert [j.graficos.tipo.itemData(i) for i in range(j.graficos.tipo.count())] == ["validacao"]
    assert j.graficos.situacao.text() == t("ui.graf.sem_grafico_tipo", tipo=nome)


@pytest.mark.parametrize("tipo, grafico, base, entradas", [
    (an.TIPO_ENSAIO, "ensaio_curva", None, ENSAIO), (an.TIPO_SONDA_INVERSA, "sonda_curva", SONDA, MEDIDA),
    (an.TIPO_GESTAO, "gestao_curva", CURVA, GESTAO)])
def test_charts_sem_conta_pede_o_calculo(janela_principal, qapp, tipo, grafico, base, entradas):
    """Só o OK guarda sem calcular: a aba Charts diz de que análise é e o que fazer; depois do Recalculate, desenha; e a
    lista tem o gráfico dela e a validação."""
    j, t = janela_principal, janela_principal.t
    if base is not None:
        _erosao(j, qapp, base)
    dialogo = _abrir(j, qapp, tipo)
    dialogo.preencher(entradas)
    dialogo.accept()
    qapp.processEvents()
    analise = j.analise(dialogo.id_analise)
    assert j.estado(analise) == an.NAO_CALCULADA and analise.entradas == entradas
    assert [j.graficos.tipo.itemData(i) for i in range(j.graficos.tipo.count())] == list(POR_SELECAO[tipo]) == \
        [grafico, "validacao"]
    texto = t("ui.graf.sem_conta", tipo=t(DEFINICOES[tipo].chave_tipo))
    assert j.graficos.situacao.text() == texto and not j.graficos.tela.figura.axes[0].get_lines()
    j.graficos.botao.click()   # o Draw sem conta: o mesmo texto, nenhum gráfico
    assert j.graficos.situacao.text() == texto
    j.recalcular_analise()
    qapp.processEvents()
    assert j.estado(analise) == an.CALCULADA and j.graficos.tela.figura.axes[0].get_lines()
    # a validação escolhida fica ao selecionar outra análise do mesmo tipo e volta ao gráfico dela vindo de outro tipo
    j.graficos.tipo.setCurrentIndex(j.graficos.tipo.findData("validacao"))
    j.duplicar_analise()
    qapp.processEvents()
    assert j.id_selecionado != analise.id and j.graficos.tipo.currentData() == "validacao"
    j.selecionar(None)
    j.selecionar(analise.id)
    qapp.processEvents()
    assert j.graficos.tipo.currentData() == grafico


def test_base_que_muda(janela_principal, qapp):
    """A base com outra entrada: a análise fica desatualizada e o Recalcular a refaz com a base nova. A base com outro
    componente: ela continua sendo a base (a janela a mostra), a conta diz o motivo, e nenhuma outra toma o lugar."""
    j, t = janela_principal, janela_principal.t
    outra = _erosao(j, qapp, dataclasses.replace(SONDA, d=0.3))
    base = _erosao(j, qapp, SONDA)
    dialogo = _abrir(j, qapp, an.TIPO_SONDA_INVERSA)
    dialogo.base.setCurrentIndex(dialogo.base.findData(base.id))
    dialogo.preencher(MEDIDA)
    dialogo.botao_calcular.click()
    dialogo.accept()
    analise = j.analise(dialogo.id_analise)
    base.entradas["v_gs"] = 20.0
    j._atualizar_arvore()
    qapp.processEvents()
    assert j.estado(analise) == an.DESATUALIZADA
    j.selecionar(analise.id)
    j.recalcular_analise()
    novo = sonda_inversa.calcular(sonda_inversa.validar(MEDIDA), dataclasses.replace(SONDA, v_gs=20.0))
    assert j.estado(analise) == an.CALCULADA and j.calculos[analise.id].resultado.m_p == novo.m_p
    base.entradas["componente"] = "curva"
    j._atualizar_arvore()
    j.editar_analise()
    qapp.processEvents()
    dialogo = j.dialogo_aberto
    assert dialogo.base_id() == base.id
    assert {dialogo.base.itemData(i) for i in range(dialogo.base.count())} == {outra.id, base.id}
    dialogo.botao_calcular.click()
    assert dialogo.situacao.text() == t("ui.ero.erro", erro=t(dialogo.erro.chave, **dialogo.erro.params))
    print(dialogo.situacao.text())
    dialogo.accept()
    assert analise.depende_de == [base.id]


def test_sem_base_no_projeto(janela_principal, qapp):
    j, t = janela_principal, janela_principal.t
    for tipo in (an.TIPO_SONDA_INVERSA, an.TIPO_GESTAO):
        dialogo = _abrir(j, qapp, tipo)
        assert dialogo.sem_base.isVisible() and dialogo.sem_base.text() == t(dialogo.SEM_BASE)
        dialogo.botao_calcular.click()
        qapp.processEvents()
        assert dialogo.situacao.text() == t("ui.ero.erro", erro=t("erro.base.sem_base"))
        dialogo.accept()
        qapp.processEvents()
        analise = j.analise(dialogo.id_analise)
        assert analise.depende_de == [] and j.estado(analise) == an.ERRO_CALCULO
        assert j.vista_modelo.titulo.text() == t("ui.des.erro", erro=t("erro.base.sem_base"))


def test_ida_e_volta_no_arquivo(janela_principal, qapp, tmp_path):
    """As quatro no arquivo do projeto e de volta: as mesmas entradas e a mesma base; e a janela reabre com elas."""
    j = janela_principal
    base_sonda, base_curva = _erosao(j, qapp, SONDA), _erosao(j, qapp, CURVA)
    casos = {an.TIPO_ENSAIO: ENSAIO, an.TIPO_SONDA_INVERSA: MEDIDA, an.TIPO_GESTAO: GESTAO, an.TIPO_DIAGNOSTICO: SINTOMAS}
    ids = {tipo: _calcular(j, qapp, tipo, entradas)[0].id for tipo, entradas in casos.items()}
    caminho = tmp_path / "p.erate"
    assert j._gravar(caminho)
    j.novo_projeto()
    assert j.projeto.analises == []
    j.abrir_arquivo(caminho)
    qapp.processEvents()
    for tipo, entradas in casos.items():
        analise = j.analise(ids[tipo])
        assert (analise.tipo, analise.entradas) == (tipo, entradas) and j.estado(analise) == an.NAO_CALCULADA
        j.selecionar(analise.id)
        j.editar_analise()
        qapp.processEvents()
        assert j.dialogo_aberto.TIPO == tipo and j.dialogo_aberto.ler() == entradas
        j.dialogo_aberto.reject()
    assert j.analise(ids[an.TIPO_SONDA_INVERSA]).depende_de == [base_sonda.id]
    assert j.analise(ids[an.TIPO_GESTAO]).depende_de == [base_curva.id]


def test_troca_de_lingua_e_de_casas(janela_principal, qapp):
    """Com cada análise selecionada, a troca de língua reescreve as três abas, a árvore e o Properties: nenhum texto da
    língua anterior (nem uma chave sem texto) fica na tela; e as casas da tela valem nas abas."""
    j = janela_principal
    base = _erosao(j, qapp, CURVA)
    gestao, _ = _calcular(j, qapp, an.TIPO_GESTAO, GESTAO)
    ensaio, _ = _calcular(j, qapp, an.TIPO_ENSAIO, ENSAIO)
    diagnostico, _ = _calcular(j, qapp, an.TIPO_DIAGNOSTICO, SINTOMAS)
    r = gestao_areia.calcular(gestao_areia.validar(GESTAO), CURVA)
    for lingua in LINGUAS:
        j.definir_idioma(lingua)
        t = Tradutor(lingua, j.t.casas)
        for analise in (gestao, ensaio, diagnostico):
            j.selecionar(analise.id)
            qapp.processEvents()
            tipo = t(DEFINICOES[analise.tipo].chave_tipo)
            assert tipo in j.itens[analise.id].text(0)
            textos = [j.vista_modelo.titulo.text(), j.vista_modelo.notas.text(), j.graficos.situacao.text(),
                      *(j.resultados.variavel.itemText(i) for i in range(j.resultados.variavel.count())),
                      *(x for linha in _telas(j.resultados.tabela) for x in linha)]
            assert not any("⟦" in x for x in textos), (lingua, analise.tipo, textos)
            if analise is not gestao:
                assert j.vista_modelo.titulo.text() == t("ui.des.sem_desenho_tipo", tipo=tipo)
        j.selecionar(gestao.id)
        assert j.vista_modelo.notas.text().splitlines()[-1] == t("ui.des.nota_base", nome=j.nome_analise(base))
        assert j.graficos.situacao.text().splitlines()[0] == \
            t("ui.ges.graf.ponto", v=r.v_m, atual=r.atual_ton_ano, aceitavel=r.aceitavel_ton_ano)
        assert j.graficos.tipo.currentText() == t("ui.graf.tipo.gestao_curva")
        assert j.resultados.variavel.itemText(0) == t("ui.ges.sec.areia")
    j.definir_casas(5)
    qapp.processEvents()
    t = Tradutor(j.t.lingua, 5)
    aceitavel = _telas(j.resultados.tabela)[0][1]
    assert aceitavel == t.numero(r.aceitavel_ton_ano) != Tradutor(j.t.lingua, 3).numero(r.aceitavel_ton_ano)
    assert j.graficos.situacao.text().splitlines()[0] == \
        t("ui.ges.graf.ponto", v=r.v_m, atual=r.atual_ton_ano, aceitavel=r.aceitavel_ton_ano)


def test_nota_da_base_na_troca_de_lingua_da_vista(qapp):
    """A própria aba Model, sem a janela principal (que mostra a seleção de novo e esconderia a falta): `traduzir`
    guarda a nota da base na língua nova, e um caso mostrado depois sem nota não a herda."""
    vista = VistaModelo(Tradutor("en", 3))
    vista.mostrar(CURVA, chave("ui.des.nota_base", nome="X-1"))
    for lingua in LINGUAS:
        t = Tradutor(lingua, 3)
        vista.traduzir(t)
        assert vista.notas.text().splitlines()[-1] == t("ui.des.nota_base", nome="X-1"), lingua
    sem_nota = len(vista.notas.text().splitlines()) - 1
    vista.mostrar(CURVA)
    assert len(vista.notas.text().splitlines()) == sem_nota and "X-1" not in vista.notas.text()


def test_grafico_da_analise_na_troca_de_lingua_do_painel(qapp):
    """A própria aba Charts, sem a janela principal: `traduzir` redesenha o gráfico da análise na língua e nas casas
    novas."""
    painel = PainelGraficos(Tradutor("en", 3))
    r = gestao_areia.calcular(gestao_areia.validar(GESTAO), CURVA)
    painel.definir_analise(an.TIPO_GESTAO, "tipo", r)
    for lingua, casas in (("en", 3), ("pt", 3), ("es", 3), ("es", 5)):
        t = Tradutor(lingua, casas)
        painel.traduzir(t)
        esperado = t("ui.ges.graf.ponto", v=r.v_m, atual=r.atual_ton_ano, aceitavel=r.aceitavel_ton_ano)
        assert painel.situacao.text().splitlines()[0] == esperado, (lingua, casas)


@pytest.mark.parametrize("lingua", LINGUAS)
def test_campos_a_mais_sem_barra_horizontal(janela_principal, qapp, lingua):
    """A capacidade informada mostra até cinco linhas a mais: a janela, já aberta, não ganha a barra horizontal (antes, a
    barra vertical que aparecia tomava a largura da página e trazia a horizontal junto: BUGS.md §29)."""
    j = janela_principal
    j.definir_idioma(lingua)
    _erosao(j, qapp, CURVA)
    dialogo = _abrir(j, qapp, an.TIPO_GESTAO)
    for modo in gestao_areia.CAPACIDADES:
        dialogo.escolher(dialogo.capacidade, modo)
        qapp.processEvents()
        for aba in range(dialogo.abas.count()):
            dialogo.abas.setCurrentIndex(aba)
            qapp.processEvents()
            assert dialogo.pagina_atual().horizontalScrollBar().maximum() == 0, (lingua, modo, aba)
