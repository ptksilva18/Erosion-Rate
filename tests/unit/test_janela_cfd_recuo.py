"""A PAREDE QUE RECUA PELA TELA (regra 3): a janela principal real, com a página dela, o andamento na barra de estado, a parede gasta e os cortes na aba
Model, com a barra das etapas, os dois gráficos na Charts, a aba Results, o Properties, o Messages, o relatório e as perguntas antes de a perder. O solver
e os grãos são os imitados: as etapas vão para pastas de verdade, e a régua lê o que a tela mostra contra o que está no disco."""
from __future__ import annotations

import html
from dataclasses import replace

import numpy as np
import pytest
from matplotlib.figure import Figure

from core.cfd import caso_cfd, conferencia_recuo, meio_gasto, recuo, recuo_disco, resultado_areia, superficie
from core.cfd.caso_areia import CasoAreia
from core.cfd.caso_cfd import CasoCFD
from core.cfd.caso_disco import PAROU
from core.cfd.caso_malha import CasoMalha
from core.cfd.caso_recuo import NUMERO, PASSO, CasoRecuo
from core.cfd.parede_no_tempo import ParedeNoTempo
from core.cfd.recuo import HORIZONTE, LIMITE, MALHA, MM, PERFUROU, ParedeDeProjeto
from core.cfd.recuo_disco import RecuoGravado
from core.dnv.avisos import ErroEntrada
from execucao import recuar
from gui import relatorio_cfd
from gui.desenhos.vista_recuo import DO_RECUO
from gui.graficos import recuo_cfd as graficos
from gui.graficos.recuo_cfd import DadosDoRecuo
from gui.main import MainWindow
from gui.tipos import linhas_recuo as linhas
from gui.widgets.celulas import TradutorDuplo, exato_de
from gui.widgets.formatacao import texto_motivo, textos_avisos
from idiomas import LINGUAS, Tradutor
from tests.areia_imitada import Areia
from tests.solver_imitado import imitar
from tests.unit.test_janela_analises import _secao
from tests.unit.test_janela_cfd_areia import EROSAO, _em_texto, _erodida, _linhas, _registro
from tests.unit.test_janela_cfd_areia import j as _j
from tests.unit.test_janela_cfd_escoamento import _desenhar, _desenhos, _exibidos, _graficar, _pasta, _simulada
from tests.unit.test_janela_cfd_escoamento import principal as _principal
from tests.unit.test_janela_cfd_malha import ENTRADAS, _ate, _cfd, _editar, _esperado, _esperar, _mensagens

RECUO = 10                                         # a página da janela
AREIA = CasoAreia(erro_pct=20.0)
ANO = 1.0                                          # um horizonte qualquer: quem conta os anos em que a parede recua 1 mm é `_horizonte`
# o corte curto e a malha grossa: umas 15 mil células
CASO = replace(ENTRADAS, malha=CasoMalha(h1_um=1500.0, tamanho_alvo_d=0.15, tamanho_componentes_d=0.2, tamanho_tubo_d=0.4, margem_d=0.0), l_reciclo_d=0.5,
               l_montante_d=2.5, l_jusante_d=2.5, areia=AREIA, recuo=CasoRecuo(ligado=True, horizonte=ANO, etapas=2))
principal, j = _principal, _j


@pytest.fixture(autouse=True)
def _pergunta(monkeypatch):
    """O que se responde antes de apagar uma conta; sem nenhuma, sim. As perguntas ficam em `j.perguntas`, e as respostas, em `j.respostas`."""
    monkeypatch.setattr(MainWindow, "_perguntar_apagar_recuo",
                        lambda self, *o_que: self.perguntas.append(o_que) or (self.respostas.pop(0) if self.respostas else True))


def _anos_por_mm(j, analise) -> float:
    """Em que a parede recua 1 mm, à maior taxa da erosão que está no disco."""
    conta = _esperado(CASO)
    parede = superficie.da_malha(conta.malha)
    mapa = resultado_areia.ler(_pasta(j, analise) / "erosao" / "mapa.npz", len(parede))
    return MM / float(ParedeDeProjeto(conta, parede).taxa(mapa.no_disco).max())


def _com(j, qapp, analise, **mudancas) -> CasoCFD:
    """Troca as entradas do recuo na janela da análise, e devolve as que ficaram; `mm`: o horizonte em que a parede recua tanto, à taxa da análise."""
    mm = mudancas.pop("mm", 2.0)
    dialogo = _editar(j, qapp, analise, RECUO)
    dialogo._preencher_recuo(replace(CASO.recuo, **{"horizonte": round(mm * _anos_por_mm(j, analise), 3), **mudancas}))
    dialogo.botao_calcular.click()
    dialogo.accept()
    qapp.processEvents()
    return caso_cfd.validar(analise.entradas)


def _recuada(j, qapp, tmp_path, **mudancas) -> tuple[object, CasoCFD]:
    analise = _erodida(j, qapp, tmp_path, CASO)
    cfd = _com(j, qapp, analise, **mudancas)
    assert j.calcular_recuo(analise.id)
    _esperar(j, qapp)
    j.selecionar(analise.id)
    qapp.processEvents()
    return analise, cfd


def _gravada(j, analise) -> RecuoGravado:
    g = recuo_disco.ler(_pasta(j, analise))
    assert g is not None, f"nenhuma conta no disco; o Messages diz: {_mensagens(j, analise)}"
    return g


def _dados(j, analise, cfd: CasoCFD) -> DadosDoRecuo:
    """O que está no disco, lido à parte da janela."""
    conta, g, pasta = _esperado(cfd), _gravada(j, analise), _pasta(j, analise)
    projeto = ParedeDeProjeto(conta, superficie.da_malha(conta.malha))
    return DadosDoRecuo(conta, g, lambda: ParedeNoTempo(projeto, g, lambda k: recuo_disco.ler_campos(pasta, k, len(projeto.parede))))


def _tabela(d: DadosDoRecuo, t: Tradutor) -> list[list[str]]:
    """As linhas da tabela das etapas pelo valor exato."""
    return [[exato_de(v) for v in linha] for linha in _em_texto(linhas.etapas(d, TradutorDuplo(t)))]


# ---- as entradas -------------------------------------------------------------------------------------------------------------------------------------
def test_a_pagina_do_recuo(j, qapp):
    """Desligada, os campos ficam apagados e o Properties diz só isso; cada maneira de fixar as etapas tem os seus; e o que se guardou volta."""
    t, grupo = j.t, j.t("ui.prop.grupo.entradas")
    analise = _cfd(j, qapp)
    j.selecionar(analise.id)
    qapp.processEvents()
    assert j.propriedades.valor(grupo, t("ui.cfd.recuo.ligado")) == t("ui.cfd.recuo.desligado")
    dialogo = _editar(j, qapp, analise, RECUO)
    assert dialogo.abas.tabText(RECUO) == t("ui.cfd.aba.recuo") and not dialogo.recuo_ligado.isChecked()
    campos = (dialogo.horizonte, dialogo.por_etapas, dialogo.etapas, dialogo.passo_recuo, dialogo.maximo_etapas, dialogo.marca_espessura)
    assert not any(c.isEnabled() for c in (*campos, dialogo.espessura, dialogo.botao_recuar, dialogo.botao_recuar_do_zero, dialogo.botao_parar_recuo))
    dialogo.recuo_ligado.click()
    assert all(c.isEnabled() for c in campos) and not dialogo.espessura.isEnabled()
    for por, das_etapas in ((NUMERO, True), (PASSO, False)):
        dialogo.escolher(dialogo.por_etapas, por)
        qapp.processEvents()
        assert (dialogo.etapas.isVisible(), dialogo.passo_recuo.isVisible(), dialogo.maximo_etapas.isVisible()) == (das_etapas, not das_etapas, not das_etapas)
    dialogo.marca_espessura.click()
    assert dialogo.espessura.isEnabled()
    certo = CasoRecuo(ligado=True, horizonte=12.5, por=PASSO, etapas=7, passo=0.75, maximo=33, espessura=9.525)
    dialogo.horizonte.setValue(certo.horizonte)
    dialogo.etapas.setValue(certo.etapas)
    dialogo.passo_recuo.setValue(certo.passo)
    dialogo.maximo_etapas.setValue(certo.maximo)
    dialogo.espessura.setValue(certo.espessura)
    dialogo.accept()
    qapp.processEvents()
    assert analise.entradas["recuo"] == certo.para_dict()
    j.selecionar(analise.id)
    qapp.processEvents()
    esperadas = linhas.entradas(certo, t)
    assert [(nome, j.propriedades.valor(grupo, nome)) for nome, _valor in esperadas] == esperadas and len(esperadas) == 6
    dialogo = _editar(j, qapp, analise, RECUO)
    assert dialogo.ler() == analise.entradas and dialogo.recuo_ligado.isChecked() and dialogo.marca_espessura.isChecked()
    # sem a marca, a espessura não vai, e a conta não tem uma
    dialogo.marca_espessura.click()
    assert dialogo.ler()["recuo"]["espessura"] is None and (t("ui.cfd.recuo.espessura"), t("ui.cfd.recuo.sem_espessura")) in linhas.entradas(
        caso_cfd.validar(dialogo.ler()).recuo, t)
    dialogo.reject()


# ---- da janela ao resultado -------------------------------------------------------------------------------------------------------------------------------
def test_da_janela_ao_resultado(j, qapp, monkeypatch, tmp_path):
    t = j.t
    imitar(monkeypatch)
    analise = _simulada(j, qapp, tmp_path, CASO)
    dialogo = _editar(j, qapp, analise, RECUO)
    # sem a erosão, a página diz o que falta
    assert dialogo.texto_recuo.text() == t("ui.cfd.recuo.nao_calculada") and dialogo.texto_recado_recuo.text() == t("ui.cfd.recuo.sem_erosao")
    assert not dialogo.botao_recuar.isEnabled() and not j.calcular_recuo(analise.id) and j.falhas_recuo[analise.id].chave == "erro.cfd.recuo_sem_erosao"
    dialogo.reject()
    assert j.calcular_erosao(analise.id)
    _esperar(j, qapp)
    cfd = _com(j, qapp, analise)
    dialogo = _editar(j, qapp, analise, RECUO)
    assert dialogo.botao_recuar.isEnabled() and dialogo.botao_recuar.text() == t("ui.cfd.recuo.recuar") and not dialogo.botao_recuar_do_zero.isEnabled()
    dialogo.recuo_ligado.click()                         # desligada, não há o que calcular
    dialogo.atualizar_recuo()
    assert not dialogo.botao_recuar.isEnabled()
    dialogo.recuo_ligado.click()
    dialogo.atualizar_recuo()
    assert dialogo.botao_recuar.isEnabled()
    da_barra: list[str] = []
    j.servico_cfd.avisou.connect(lambda _trabalho, _aviso: da_barra.append(j.texto_trabalho.text()))
    erosao = _registro(j, analise)
    dialogo.botao_recuar.click()
    assert dialogo.texto_recuo.text() == t("ui.cfd.recuo.calculando") and dialogo.botao_parar_recuo.isEnabled() and not dialogo.botao_recuar.isEnabled()
    assert analise.id not in j.falhas_recuo
    _esperar(j, qapp)
    pasta, g, d, duplo = _pasta(j, analise), _gravada(j, analise), _dados(j, analise, cfd), TradutorDuplo(t)
    assert (g.fim, len(g.etapas)) == (HORIZONTE, 2) and j.perguntas == [] and _registro(j, analise) == erosao
    assert any(t("ui.cfd.recuo.barra_etapa", k=2) in texto for texto in da_barra), "a barra não disse a etapa"
    # a página: como acabou, a tabela das etapas e os avisos
    pronta = linhas.do_fim(g).em(t)
    assert pronta == t("ui.cfd.recuo.fim.horizonte", tempo=g.tempo, n=2, quando=linhas.quando(g)) and dialogo.texto_recuo.text() == pronta
    assert _linhas(dialogo.tabela_etapas) == _tabela(d, t) and dialogo.tabela_etapas.rowCount() == 2
    primeira, segunda = _linhas(dialogo.tabela_etapas)
    assert primeira[1:4] == [repr(0.0), repr(g.etapas[0].fim), repr(g.etapas[0].mais_rapido.valor / MM)]
    assert segunda[5] == repr(g.etapas[1].mais_fundo.valor / MM)
    avisos = conferencia_recuo.avisos(g)
    assert dialogo.texto_recado_recuo.text() == "\n".join(textos_avisos(avisos, t))
    assert not dialogo.botao_recuar.isEnabled() and dialogo.botao_recuar_do_zero.isEnabled() and not dialogo.botao_parar_recuo.isEnabled()
    dialogo.accept()
    # a aba Results e o Properties
    j.selecionar(analise.id)
    qapp.processEvents()
    esperadas = linhas.secoes(d, duplo)
    assert list(esperadas) == [t("ui.cfd.sec.recuo"), t("ui.cfd.sec.recuo_etapas")]
    for nome, conteudo in esperadas.items():
        assert _secao(j, qapp, nome) == [(exato_de(rotulo), valor) for rotulo, valor in _exibidos(conteudo)], nome
    secao = dict(_secao(j, qapp, t("ui.cfd.sec.recuo")))
    assert secao[t("ui.cfd.recuo.num.fundo")] == repr(g.etapas[1].mais_fundo.valor / MM)
    assert secao[t("ui.cfd.recuo.num.perda_sem")] == repr(g.etapas[0].mais_rapido.valor / MM * g.tempo)
    assert secao[t("ui.cfd.recuo.num.na_malha")] == repr(100.0 * g.etapas[1].mostrado)
    grupo = t("ui.prop.grupo.resultados")
    assert j.propriedades.valor(grupo, t("ui.cfd.disco.situacao_recuo")) == pronta
    assert j.propriedades.valor(grupo, t("ui.cfd.recuo.num.fundo")) == t.numero(g.etapas[1].mais_fundo.valor / MM)
    # o Messages: o começo, a etapa, o fim e os avisos
    nome, mensagens = j.nome_analise(analise), _mensagens(j, analise)
    comeco = mensagens.index(("info", t("ui.log.cfd.recuando", nome=nome, horizonte=cfd.recuo.horizonte, processos=j.processos_cfd(d.conta),
                                        pasta=str(pasta))))
    assert mensagens[comeco + 1:] == [("info", t("ui.log.cfd.recuo_etapa", nome=nome, k=2, inicio=g.etapas[1].inicio)),
                                      ("info", t("ui.log.cfd.recuado", nome=nome, fim=pronta, fundo=g.etapas[1].mais_fundo.valor / MM)),
                                      *(("aviso", texto) for texto in textos_avisos(avisos, t))]
    # salvo, movido com a pasta dos casos e aberto de novo, o resultado continua lá
    assert j.salvar_projeto()
    (tmp_path / "obra").rename(tmp_path / "mudada")
    j.abrir_arquivo(tmp_path / "mudada" / "poço.erate")
    qapp.processEvents()
    j.selecionar(analise.id)
    j.recalcular_analise()
    qapp.processEvents()
    assert _secao(j, qapp, t("ui.cfd.sec.recuo")) == list(secao.items()) and set(DO_RECUO) <= set(_desenhos(j))


def test_o_andamento_na_tela(j, qapp, monkeypatch, tmp_path):
    """Enquanto a segunda etapa corre: ela na janela, com a tabela da primeira, na barra e nas abas. Parar guarda a primeira, e continuar parte dela."""
    t = j.t
    solver = imitar(monkeypatch)
    analise = _erodida(j, qapp, tmp_path, CASO)
    cfd = _com(j, qapp, analise)
    solver.espera, solver.areia = j.espera, Areia(por_olhada=1, para_em=(len([c for c in solver.chamadas if c[0] == "levar"]) + 1, 4))
    dialogo = _editar(j, qapp, analise, RECUO)
    dialogo.botao_recuar.click()
    _ate(qapp, lambda: j.etapa_do_recuo is not None and j.andamento_areia is not None and not j.espera.is_set(), "a areia da segunda etapa não andou")
    j._mostrar_trabalho()
    dialogo.atualizar_recuo()
    e, g = j.etapa_do_recuo, _gravada(j, analise)
    assert (e.numero, e.inicio, len(g.etapas)) == (2, g.etapas[0].fim, 1)
    assert dialogo.texto_andamento_recuo.text().startswith(t("ui.cfd.recuo.na_etapa", k=2, inicio=e.inicio, horizonte=cfd.recuo.horizonte))
    d = _dados(j, analise, cfd)
    assert _linhas(dialogo.tabela_etapas) == _tabela(d, t)
    assert t("ui.cfd.recuo.barra_etapa", k=2) in j.texto_trabalho.text()
    dialogo.accept()
    j.selecionar(analise.id)
    qapp.processEvents()
    assert _secao(j, qapp, t("ui.cfd.sec.recuo")) == [(t("ui.cfd.disco.situacao_recuo"), t("ui.cfd.recuo.calculando"))]
    assert not set(DO_RECUO) & set(_desenhos(j)) and "mapa_erosao" in _desenhos(j), "o resto da análise continua à vista"
    j.botao_parar_trabalho.click()
    j.espera.set()
    _esperar(j, qapp)
    parada = _gravada(j, analise)
    assert (parada.fim, len(parada.etapas)) == (PAROU, 1) and j.etapa_do_recuo is None
    dialogo = _editar(j, qapp, analise, RECUO)
    assert dialogo.texto_recuo.text() == t("ui.cfd.recuo.fim.parou", tempo=parada.tempo, n=1, quando=linhas.quando(parada))
    assert dialogo.botao_recuar.text() == t("ui.cfd.sim.continuar") and dialogo.botao_recuar.isEnabled() and dialogo.botao_recuar_do_zero.isEnabled()
    solver.areia = Areia()
    dialogo.botao_recuar.click()
    _esperar(j, qapp)
    assert (_gravada(j, analise).fim, len(_gravada(j, analise).etapas)) == (HORIZONTE, 2) and j.perguntas == []
    dialogo.reject()


def test_parar_antes_da_primeira_etapa(j, qapp, monkeypatch, tmp_path):
    t = j.t
    imitar(monkeypatch)
    analise = _erodida(j, qapp, tmp_path, CASO)
    _com(j, qapp, analise)
    monkeypatch.setattr(recuar, "_continuar", lambda c: c.parar.wait(60.0) and None)
    assert j.calcular_recuo(analise.id)
    j.botao_parar_trabalho.click()
    _esperar(j, qapp)
    assert recuo_disco.ler(_pasta(j, analise)) is None and _mensagens(j, analise)[-1] == (
        "info", t("ui.log.cfd.recuo_parado", nome=j.nome_analise(analise)))


# ---- como ela acaba -----------------------------------------------------------------------------------------------------------------------------------------
def test_a_parede_fura(j, qapp, monkeypatch, tmp_path):
    """Com 1.5 mm de parede: a vida com o recuo no Properties e nos Results, ao lado da sem ele, e no gráfico."""
    t = j.t
    imitar(monkeypatch)
    analise, cfd = _recuada(j, qapp, tmp_path, espessura=1.5)
    g, d, duplo = _gravada(j, analise), _dados(j, analise, cfd), TradutorDuplo(t)
    assert g.fim == PERFUROU and g.furo is not None and g.vida_sem_recuo == pytest.approx(1.5 * _anos_por_mm(j, analise), rel=1.0e-12)
    grupo, secao = t("ui.prop.grupo.resultados"), dict(_secao(j, qapp, t("ui.cfd.sec.recuo")))
    assert j.propriedades.valor(grupo, t("ui.cfd.recuo.num.vida_com")) == t.numero(g.tempo)
    assert secao[t("ui.cfd.recuo.num.vida_sem")] == repr(g.vida_sem_recuo) and secao[t("ui.cfd.recuo.num.espessura")] == repr(1.5)
    assert secao[t("ui.cfd.disco.situacao_recuo")] == exato_de(linhas.do_fim(g).em(duplo))
    texto = _graficar(j, qapp, graficos.NO_TEMPO)
    assert texto == exato_de(graficos.no_tempo(Figure().add_subplot(), d, duplo)) and Tradutor("en")(
        "ui.graf.cfd.recuo_vidas", com=g.tempo, sem=g.vida_sem_recuo) in texto
    # o furo noutra face que a mais funda diz-se à parte
    outra = replace(g, furo=replace(g.furo, face=g.furo.face + 1, valor=1.4 * MM))
    com_furo = dict(linhas.secoes(replace(d, gravado=outra), duplo)[t("ui.cfd.sec.recuo")])
    assert com_furo[t("ui.cfd.recuo.num.fundo_no_furo")] == 1.4 * MM / MM and t("ui.cfd.recuo.num.furo") in com_furo
    assert t("ui.cfd.recuo.num.furo") not in dict(linhas.secoes(d, duplo)[t("ui.cfd.sec.recuo")])


def test_os_fins_que_sao_avisos(j, qapp, monkeypatch, tmp_path):
    """No máximo de etapas e com a malha recusada, o Messages diz-se em aviso, e o motivo aparece por extenso."""
    t = j.t
    imitar(monkeypatch)
    analise, _cfd_ = _recuada(j, qapp, tmp_path, horizonte=1.0e4, por=PASSO, passo=5.0, maximo=1)
    g, nome = _gravada(j, analise), j.nome_analise(analise)
    assert g.fim == LIMITE
    esperada = "aviso", t("ui.log.cfd.recuado", nome=nome, fim=linhas.do_fim(g).em(t), fundo=g.etapas[0].mais_fundo.valor / MM)
    assert esperada in _mensagens(j, analise) and ("aviso", t("aviso.cfd.recuo_uma_etapa")) in _mensagens(j, analise)
    recusa = ErroEntrada("erro.cfd.malha_nao_ortogonal", valor=88.5, maximo=70.0)
    monkeypatch.setattr(meio_gasto, "medir", lambda *_a: (_ for _ in ()).throw(recusa))
    _com(j, qapp, analise)
    assert j.calcular_recuo(analise.id)
    _esperar(j, qapp)
    g = _gravada(j, analise)
    assert g.fim == MALHA and texto_motivo(recusa, t) in linhas.do_fim(g).em(t) and ("aviso", t(
        "ui.log.cfd.recuado", nome=nome, fim=linhas.do_fim(g).em(t), fundo=g.etapas[0].mais_fundo.valor / MM)) in _mensagens(j, analise)
    dialogo = _editar(j, qapp, analise, RECUO)
    assert not dialogo.botao_recuar.isEnabled() and dialogo.botao_recuar_do_zero.isEnabled()
    dialogo.reject()


def test_uma_falha_diz_o_motivo(j, qapp, monkeypatch, tmp_path):
    t = j.t
    solver = imitar(monkeypatch)
    analise = _erodida(j, qapp, tmp_path, CASO)
    _com(j, qapp, analise)
    solver.areia = Areia(cai=True)
    assert j.calcular_recuo(analise.id)
    _esperar(j, qapp)
    motivo = texto_motivo(j.falhas_recuo[analise.id], t)
    assert j.falhas_recuo[analise.id].chave == "erro.cfd.graos" and _mensagens(j, analise)[-1] == (
        "erro", t("ui.log.cfd.recuo_falhou", nome=j.nome_analise(analise), motivo=motivo))
    dialogo = _editar(j, qapp, analise, RECUO)
    assert dialogo.texto_recado_recuo.text() == motivo and dialogo.botao_recuar.isEnabled()
    solver.areia = Areia()
    dialogo.botao_recuar.click()
    _esperar(j, qapp)
    assert _gravada(j, analise).fim == HORIZONTE and analise.id not in j.falhas_recuo
    dialogo.reject()


# ---- o que a perde -------------------------------------------------------------------------------------------------------------------------------------------
def test_o_que_a_perde_pergunta_antes(j, qapp, monkeypatch, tmp_path):
    """Calcular de novo com outras entradas, do zero, ou refazer a erosão: um não deixa tudo como está."""
    t = j.t
    imitar(monkeypatch)
    analise, _cfd_ = _recuada(j, qapp, tmp_path)
    g, nome = _gravada(j, analise), j.nome_analise(analise)
    resumo = linhas.do_fim(g).em(t)
    dialogo = _editar(j, qapp, analise, RECUO)
    j.respostas = [False]
    dialogo.botao_recuar_do_zero.click()
    assert j.perguntas == [(nome, resumo)] and j.servico_cfd.trabalho is None and _gravada(j, analise) == g
    # continuar a erosão deixa a conta sem a primeira etapa dela
    j.perguntas.clear()
    dialogo.numeros_areia["erro_pct"].setValue(0.1)
    dialogo.botao_calcular.click()
    qapp.processEvents()
    dialogo.abas.setCurrentIndex(EROSAO)
    qapp.processEvents()
    j.respostas = [False]
    dialogo.botao_erodir.click()
    assert j.perguntas == [(nome, resumo)] and j.servico_cfd.trabalho is None
    dialogo.botao_erodir.click()
    _esperar(j, qapp)
    dialogo.abas.setCurrentIndex(RECUO)
    qapp.processEvents()
    assert dialogo.texto_recuo.text() == t("ui.cfd.recuo.de_outras", quando=linhas.quando(g)) and dialogo.botao_recuar.isEnabled()
    # essa já não vale nada: fazer outra não pergunta
    j.perguntas.clear()
    dialogo.botao_recuar.click()
    _esperar(j, qapp)
    assert j.perguntas == [] and _gravada(j, analise).erosao != g.erosao
    # desligada, ela sai das abas e volta inteira
    dialogo.recuo_ligado.click()
    dialogo.accept()
    j.selecionar(analise.id)
    qapp.processEvents()
    assert not set(DO_RECUO) & set(_desenhos(j)) and t("ui.cfd.sec.recuo") not in [
        j.resultados.variavel.itemText(i) for i in range(j.resultados.variavel.count())]
    assert _graficar(j, qapp, graficos.NO_TEMPO) == t("ui.graf.cfd.sem_recuo")


def test_os_arquivos_que_sairam_do_lugar(j, qapp, monkeypatch, tmp_path):
    """O registro ainda diz os números; os desenhos e o gráfico ao longo do tubo dizem que arquivo falta, e o relatório segue sem eles."""
    t = j.t
    imitar(monkeypatch)
    analise, cfd = _recuada(j, qapp, tmp_path)
    for k in (1, 2):
        recuo_disco.arquivo(_pasta(j, analise), k).unlink()
    j._no_tempo = None
    for escolha in DO_RECUO:
        _desenhar(j, qapp, escolha)
        assert "etapa2.npz" in j.vista_modelo.titulo.text() and not j.vista_modelo.barra.isVisibleTo(j), escolha
    assert "etapa" in _graficar(j, qapp, graficos.AO_LONGO)
    assert repr(_gravada(j, analise).etapas[1].mais_fundo.valor / MM) in _graficar(j, qapp, graficos.NO_TEMPO)
    pagina = html.unescape(relatorio_cfd.pagina(j._conteudo_do_relatorio(analise, j.dados_da_erosao(analise, _esperado(cfd))), t))
    assert t("ui.rel.fig.sem_parede_gasta") in pagina and f"<h3>{t('ui.graf.tipo.' + graficos.NO_TEMPO)}</h3>" in pagina


# ---- os desenhos, os gráficos e o relatório ------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("lingua", LINGUAS)
def test_os_desenhos_e_os_graficos(j, qapp, monkeypatch, tmp_path, lingua):
    imitar(monkeypatch)
    analise, cfd = _recuada(j, qapp, tmp_path, espessura=6.0)
    j.definir_idioma(lingua)
    j.selecionar(analise.id)
    qapp.processEvents()
    t, d, g, vista = j.t, _dados(j, analise, cfd), _gravada(j, analise), j.vista_modelo
    assert set(DO_RECUO) <= set(_desenhos(j))
    for escolha in DO_RECUO:
        _desenhar(j, qapp, escolha)
        assert vista.barra.isVisibleTo(j) and vista.barra.cursor.value() == 2, "abre na última etapa"
        titulo = vista.titulo.text()
        assert titulo.startswith(t("ui.des.titulo_cfd." + escolha, alvo="").rstrip()[:20]) and "⟦" not in vista.notas.text() + titulo
        legenda = _legenda(vista)
        assert legenda[t("des.leg.cfd.recuo_tempo")] == repr(g.tempo) and legenda[t("des.leg.cfd.recuo_maior")] == repr(g.etapas[1].mais_fundo.valor / MM)
        # a barra volta ao projeto, sem refazer a escolha
        vista.barra.cursor.setValue(0)
        qapp.processEvents()
        assert vista.escolha_desenho.currentData() == escolha and _legenda(vista)[t("des.leg.cfd.recuo_maior")] == repr(0.0)
        vista.barra.cursor.setValue(2)
        qapp.processEvents()
    duplo = TradutorDuplo(t)
    for nome, desenhar in ((graficos.NO_TEMPO, graficos.no_tempo), (graficos.AO_LONGO, graficos.ao_longo)):
        esperado = Figure().add_subplot()
        assert _graficar(j, qapp, nome) == exato_de(desenhar(esperado, d, duplo)), nome
        eixos = j.graficos.tela.figura.axes[0]
        assert len(eixos.get_lines()) == len(esperado.get_lines())
        for da_tela, certa in zip(eixos.get_lines(), esperado.get_lines()):
            assert np.array_equal(np.asarray(da_tela.get_xydata()), np.asarray(certa.get_xydata()), equal_nan=True)
    # o relatório: as seções, a parede gasta, os dois gráficos e o limite que deixa de ser o da parede de projeto
    pagina = html.unescape(relatorio_cfd.pagina(j._conteudo_do_relatorio(analise, j.dados_da_erosao(analise, _esperado(cfd))), t))
    for esperado in (t("ui.cfd.sec.recuo"), t("ui.cfd.sec.recuo_etapas"), t("ui.rel.fig.parede_gasta", tempo=g.tempo), t("ui.rel.limite.geometria_recua"),
                     *(f"<h3>{t('ui.graf.tipo.' + nome)}</h3>" for nome in graficos.GRAFICOS)):
        assert esperado in pagina, esperado
    assert t("ui.rel.limite.geometria") not in pagina


def _legenda(vista) -> dict[str, str]:
    """{a grandeza: o valor exato} da tabela ao lado do desenho."""
    tabela = vista.legenda
    linhas_ = [(tabela.item(i, 0), tabela.item(i, 1)) for i in range(tabela.rowCount())]
    return {nome.text(): valor.toolTip() or valor.text() for nome, valor in linhas_ if valor is not None}
