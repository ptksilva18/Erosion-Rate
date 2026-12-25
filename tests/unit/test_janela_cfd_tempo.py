"""O ESCOAMENTO NO TEMPO DO CFD PELA TELA (regra 3): a janela principal real, com a página dele, o andamento na barra de estado e na aba Charts, a
aba Results, o Properties, o Messages, e a areia que anda nele. O solver é o imitado (tests/solver_no_tempo.py): grava os quadros numa pasta de
verdade, e a régua lê o que a tela mostra contra o que está no disco."""
from __future__ import annotations

import html
import shutil
import time
from dataclasses import replace
from pathlib import Path
from threading import Event

import numpy as np
import pytest
from matplotlib.figure import Figure

from core.cfd import assentou_no_tempo, campos, caso_disco, conferencia_erosao, escrita_tempo, instantes_corte, meio_disco, passagem, tempo_disco
from core.cfd.caso_areia import CasoAreia
from core.cfd.caso_cfd import CasoCFD
from core.cfd.caso_disco import INTERROMPIDO, PAROU
from core.cfd.caso_tempo import CasoTempo
from core.cfd.contorno import VELOCIDADE
from core.cfd.erosao_disco import ASSENTOU as EROSAO_ASSENTOU
from core.cfd.monitores import P_ENTRADA, TENSAO, Historico, Leitura
from core.cfd.tempo_disco import ASSENTOU, ESGOTOU, TempoGravado
from core.geometria.exibicao import Exibicao
from core.geometria.faixa import Faixa
from execucao import corrida_solver, estudar_malha
from execucao.erros import ErroExecucao
from execucao.simular_tempo import PASSOS, RESOLVER
from gui import leitor_instantes, relatorio_cfd
from gui.desenhos import cores_campo
from gui.desenhos.comandos_cores import POR_CELULA
from gui.desenhos.mapa_cores import CorDoMapa
from gui.desenhos.vista_instantes import DO_TEMPO
from gui.graficos import tempo_cfd as grafico
from gui.main import MainWindow
from gui.tipos import erosao_cfd as tela_erosao
from gui.tipos import linhas_tempo as linhas
from gui.tipos import tempo_cfd as tela
from gui.widgets.celulas import TradutorDuplo, exato_de
from gui.widgets.formatacao import texto_motivo, textos_avisos
from idiomas import LINGUAS, Tradutor
from tests.solver_imitado import imitar
from tests.solver_no_tempo import AndarNoTempo
from tests.unit.test_janela_analises import _exatos, _secao
from tests.unit.test_janela_cfd_areia import EROSAO, _dados, _registro
from tests.unit.test_janela_cfd_areia import j as _j
from tests.unit.test_janela_cfd_escoamento import SIMULAR, _desenhar, _desenhos, _exibidos, _graficar, _pasta, _pronta, _simulada
from tests.unit.test_janela_cfd_escoamento import principal as _principal
from tests.unit.test_janela_cfd_malha import ENTRADAS, _ate, _cfd, _editar, _esperado, _esperar, _mensagens

NO_TEMPO = 7                                        # a página da janela
TEMPO = CasoTempo(ligado=True, descarte=0.0, janela=2.0, quadro=0.1, erro_pct=5.0, duracao=12.0)
CASO = replace(ENTRADAS, tempo=TEMPO, areia=CasoAreia(erro_pct=20.0, rodadas=2))
APERTADO = replace(CASO, tempo=replace(TEMPO, erro_pct=0.01))                 # as médias não assentam em 12 D/U
principal, j = _principal, _j


@pytest.fixture(autouse=True)
def _sem_esperar(monkeypatch):
    monkeypatch.setattr(corrida_solver, "LEITURA", 0.0)
    monkeypatch.setattr(tela, "INTERVALO", 0.05)


@pytest.fixture
def respostas(j, monkeypatch) -> list[bool]:
    """O que se responde à pergunta antes de apagar um escoamento no tempo; sem nenhuma, sim. As perguntas ficam em `j.perguntas`."""
    dadas: list[bool] = []
    monkeypatch.setattr(MainWindow, "_perguntar_apagar_tempo",
                        lambda self, *o_que: self.perguntas.append(o_que) or (dadas.pop(0) if dadas else True))
    return dadas


def _no_tempo(j, qapp, tmp_path, cfd: CasoCFD = CASO):
    """Uma análise com o permanente e o escoamento no tempo no disco."""
    analise = _simulada(j, qapp, tmp_path, cfd)
    assert j.simular_no_tempo(analise.id)
    _esperar(j, qapp)
    j.selecionar(analise.id)
    qapp.processEvents()
    return analise


def _tempo(j, analise) -> TempoGravado:
    g = tempo_disco.ler(_pasta(j, analise))
    assert g is not None, f"nenhum escoamento no tempo no disco; o Messages diz: {_mensagens(j, analise)}"
    return g


def _du(cfd: CasoCFD = CASO) -> float:
    fluido = _esperado(cfd).fluido
    return fluido.d / fluido.u


def _fim(g: TempoGravado, t: Tradutor, chave: str) -> str:
    return t(chave, tempo=g.ultimo * g.quadro / _du(), quando=linhas.quando(g), solver="v2606")


# ---- as entradas ---------------------------------------------------------------------------------------------------------------------------------
def test_a_pagina_no_tempo(j, qapp):
    """Sem a marca, as entradas ficam apagadas e o Properties só diz que a areia anda no permanente; o que se guardou volta."""
    t = j.t
    analise = _cfd(j, qapp)
    grupo = t("ui.prop.grupo.entradas")
    j.selecionar(analise.id)
    qapp.processEvents()
    assert j.propriedades.valor(grupo, t("ui.cfd.tempo.ligado")) == t("ui.cfd.tempo.desligado")
    dialogo = _editar(j, qapp, analise, NO_TEMPO)
    assert dialogo.abas.tabText(NO_TEMPO) == t("ui.cfd.aba.tempo") and not dialogo.tempo_ligado.isChecked()
    caixas = (*dialogo.numeros_tempo.values(), dialogo.voltas)
    assert not any(c.isEnabled() for c in caixas) and not dialogo.botao_simular_tempo.isEnabled()
    dialogo.tempo_ligado.click()
    assert all(c.isEnabled() for c in caixas)
    certo = CasoTempo(ligado=True, courant=4.5, voltas=2, quadro=0.25, janela=33.5, erro_pct=1.5, descarte=62.5, duracao=350.0)
    for nome in ("courant", "quadro", "janela", "erro_pct", "descarte", "duracao"):
        dialogo.numeros_tempo[nome].setValue(getattr(certo, nome))
    dialogo.voltas.setValue(certo.voltas)
    dialogo.botao_calcular.click()
    qapp.processEvents()
    # quanto dura D/U e quanto disco a simulação ocupa, das contas do domínio
    conta = _esperado(replace(ENTRADAS, tempo=certo))
    du = conta.fluido.d / conta.fluido.u
    dialogo.atualizar_no_tempo()
    tamanho = t("ui.cfd.tempo.tamanho", du=du, passagem=passagem.em_du(conta.dominio, conta.caso.d), n=135,
                gb=escrita_tempo.espaco(conta) / 1.0e9, areia=meio_disco.espaco(conta.malha, True, 135) / 1.0e9)
    assert dialogo.texto_tamanho.text() == tamanho and dialogo.texto_tempo.text() == t("ui.cfd.tempo.nao_simulado")
    assert repr(du) in dialogo.texto_tamanho.toolTip()
    dialogo.accept()
    qapp.processEvents()
    assert analise.entradas["tempo"] == certo.para_dict()
    j.selecionar(analise.id)
    qapp.processEvents()
    for nome, valor in linhas.entradas(certo, t):
        assert j.propriedades.valor(grupo, nome) == valor
    assert j.propriedades.valor(grupo, t("ui.cfd.tempo.courant")) == "4.500"
    dialogo = _editar(j, qapp, analise, NO_TEMPO)
    assert dialogo.ler() == analise.entradas and dialogo.tempo_ligado.isChecked() and dialogo.voltas.value() == 2
    dialogo.reject()


def test_uma_janela_maior_que_a_corrida_recusa_se(j, qapp):
    dialogo = _editar(j, qapp, _cfd(j, qapp), NO_TEMPO)
    dialogo.tempo_ligado.click()
    for janela, descarte, motivo in ((301.0, 50.0, ErroExecucao("erro.cfd.tempo_janela", janela=301.0, minimo=0.4, maximo=300.0)),
                                     (100.0, 200.5, ErroExecucao("erro.cfd.tempo_nao_cabe", descarte=200.5, janela=100.0, duracao=300.0))):
        dialogo.numeros_tempo["janela"].setValue(janela)
        dialogo.numeros_tempo["descarte"].setValue(descarte)
        dialogo.botao_calcular.click()
        assert dialogo.situacao.text() == j.t("ui.ero.erro", erro=texto_motivo(motivo, j.t))
    dialogo.reject()


# ---- simular ----------------------------------------------------------------------------------------------------------------------------------------
def test_da_janela_ao_resultado(j, qapp, monkeypatch, tmp_path, respostas):
    t = j.t
    solver = imitar(monkeypatch)
    analise = _pronta(j, qapp, tmp_path, CASO)
    dialogo = _editar(j, qapp, analise, NO_TEMPO)
    assert dialogo.texto_tempo.text() == t("ui.cfd.tempo.nao_simulado") and not dialogo.botao_simular_tempo.isEnabled()
    dialogo.abas.setCurrentIndex(SIMULAR)
    dialogo.botao_simular.click()
    _esperar(j, qapp)
    # com o permanente, e só então, ele se simula; e a areia espera por ele
    dialogo.abas.setCurrentIndex(EROSAO)
    qapp.processEvents()
    assert dialogo.texto_recado_erosao.text() == texto_motivo(ErroExecucao("erro.cfd.sem_escoamento_no_tempo"), t) and not dialogo.botao_erodir.isEnabled()
    dialogo.abas.setCurrentIndex(NO_TEMPO)
    qapp.processEvents()
    assert dialogo.botao_simular_tempo.isEnabled() and dialogo.botao_simular_tempo.text() == t("ui.cfd.sim.simular")
    assert not dialogo.botao_recomecar_tempo.isEnabled() and not dialogo.botao_parar_tempo.isEnabled()
    dialogo.botao_simular_tempo.click()
    assert dialogo.texto_tempo.text() == t("ui.cfd.tempo.simulando") and dialogo.botao_parar_tempo.isEnabled() and not dialogo.botao_simular_tempo.isEnabled()
    _esperar(j, qapp)
    assert "pimpleFoam" in [c[0] for c in solver.chamadas] and j.perguntas == []
    pasta, g, n = _pasta(j, analise), _tempo(j, analise), j.processos_cfd(_esperado(CASO))
    assert g.fim == ASSENTOU
    pronta = _fim(g, t, "ui.cfd.tempo.fim.assentou")
    assert dialogo.texto_tempo.text() == pronta and dialogo.texto_passo_tempo.text() == "" == dialogo.texto_andamento_tempo.text()
    assert dialogo.texto_recado_tempo.text() == "" and not dialogo.botao_simular_tempo.isEnabled() and dialogo.botao_recomecar_tempo.isEnabled()
    assert [len(e.get_lines()) for e in dialogo.tela_tempo.figura.axes] == [2, 2], "o monitor e a média dele"
    dialogo.abas.setCurrentIndex(EROSAO)
    qapp.processEvents()
    assert dialogo.botao_erodir.isEnabled()
    dialogo.accept()
    # a aba Results, com o que está no disco, e o Properties
    j.selecionar(analise.id)
    qapp.processEvents()
    du, rho, duplo = _du(), _esperado(CASO).fluido.rho, TradutorDuplo(t)
    secao = dict(_secao(j, qapp, t("ui.cfd.sec.tempo")))
    assert secao[t("ui.cfd.disco.situacao_tempo")] == exato_de(_fim(g, duplo, "ui.cfd.tempo.fim.assentou"))
    for chave, valor in (("ate", g.ultimo * g.quadro / du), ("comeco", g.numeros.comeco / du), ("janela", (g.ultimo - g.primeiro) * g.quadro / du),
                         ("queda", g.numeros.queda.media * rho), ("tensao", g.numeros.tensao.media * rho)):
        assert float(secao[t(f"ui.cfd.tempo.num.{chave}")]) == pytest.approx(valor, rel=1e-12), chave
    assert secao[t("ui.cfd.tempo.num.instantes")] == str(TEMPO.intervalos + 1) == "21"
    assert g.numeros.queda.media == pytest.approx(100.0, rel=0.05), "a média é a do que o solver escreveu"
    assert secao[t("ui.cfd.tempo.num.refluxo")] == t("ui.cfd.num.sem_refluxo")
    assert j.propriedades.valor(t("ui.prop.grupo.resultados"), t("ui.cfd.disco.situacao_tempo")) == pronta
    # o Messages: o começo e o fim
    nome, mensagens = j.nome_analise(analise), _mensagens(j, analise)
    comeco = mensagens.index(("info", t("ui.log.cfd.tempo_simulando", nome=nome, n=_esperado(CASO).malha.n_celulas, processos=n, pasta=str(pasta))))
    assert mensagens[comeco + 1:] == [("info", t("ui.log.cfd.tempo_simulado", nome=nome, fim=pronta, pasta=str(pasta / tempo_disco.PASTA)))]
    # salvo, movido com a pasta dos casos e aberto de novo, o resultado continua lá
    linhas_antes = linhas.no_disco(j.estado_do_tempo(analise, _esperado(CASO)), rho, du, duplo)
    assert _secao(j, qapp, t("ui.cfd.sec.tempo")) == _exibidos(linhas_antes)
    assert j.salvar_projeto()
    (tmp_path / "obra").rename(tmp_path / "mudada")
    j.abrir_arquivo(tmp_path / "mudada" / "poço.erate")
    qapp.processEvents()
    j.selecionar(analise.id)
    j.recalcular_analise()
    qapp.processEvents()
    assert _secao(j, qapp, t("ui.cfd.sec.tempo")) == _exibidos(linhas_antes)


def test_o_andamento_na_tela(j, qapp, monkeypatch, tmp_path, respostas):
    """Enquanto o solver anda: quanto já andou e o erro das médias, na janela, na barra de estado e no gráfico, que se refaz sozinho."""
    t = j.t
    solver = imitar(monkeypatch, espera=j.espera)
    analise = _simulada(j, qapp, tmp_path, APERTADO)
    solver.no_tempo = AndarNoTempo(por_olhada=4, para_em=40)            # um quadro a cada olhada, e fica no 40
    j.selecionar(analise.id)
    qapp.processEvents()
    assert _graficar(j, qapp, grafico.NO_TEMPO) == t("ui.graf.cfd.sem_tempo")
    assert j.simular_no_tempo(analise.id)
    _ate(qapp, lambda: j.andamento_tempo is not None and j.andamento_tempo.agora >= 4.0 * (1.0 - 1e-9), "o solver não chegou ao quadro 40")
    for _ in range(5):
        qapp.processEvents()
        time.sleep(0.01)
    a = j.andamento_tempo
    j._mostrar_trabalho()
    assert j.texto_trabalho.text() == t("ui.cfd.sim.barra", nome=j.nome_analise(analise), andamento=linhas.andamento(a, t))
    assert a.agora == pytest.approx(4.0) and a.conta is not None and a.ultimo == pytest.approx(12.0)
    eixos = j.graficos.tela.figura.axes
    assert len(eixos) == 2 and len(eixos[0].get_lines()[0].get_xdata()) > 0, "o gráfico não acompanhou o solver"
    assert j.graficos.situacao.text() != t("ui.graf.cfd.sem_tempo")
    dialogo = _editar(j, qapp, analise, NO_TEMPO)
    a, texto = j.andamento_tempo, dialogo.texto_andamento_tempo          # o tempo de relógio muda a cada olhada
    dialogo.atualizar_no_tempo()
    assert dialogo.texto_passo_tempo.text() == t("ui.cfd.sim.passo", i=PASSOS.index(RESOLVER) + 1, n=len(PASSOS), passo=t("ui.cfd.passo.resolver_tempo"))
    erro = 100.0 * a.conta.erro(P_ENTRADA)
    assert texto.text() == f"{linhas.andamento(a, t)}\n{linhas.medias(a, APERTADO.tempo, _du(), t)}" and repr(erro) in texto.toolTip()
    assert _secao(j, qapp, t("ui.cfd.sec.tempo")) == [(t("ui.cfd.disco.situacao_tempo"), t("ui.cfd.tempo.simulando"))]
    dialogo.botao_parar_tempo.click()
    j.espera.set()
    _esperar(j, qapp)
    assert _tempo(j, analise).fim == PAROU
    dialogo.reject()


def test_parar_e_continuar(j, qapp, monkeypatch, tmp_path, respostas):
    """Parado, ele guarda o que andou; continuar parte dali sem perguntar; ao máximo, diz que as médias não assentaram, num aviso."""
    t = j.t
    solver = imitar(monkeypatch)
    analise = _simulada(j, qapp, tmp_path, APERTADO)
    solver.no_tempo.por_olhada = 4
    assert j.simular_no_tempo(analise.id)
    _ate(qapp, lambda: j.andamento_tempo is not None and j.andamento_tempo.agora >= 3.0, "o solver não andou")
    j.botao_parar_trabalho.click()
    _esperar(j, qapp)
    parado = _tempo(j, analise)
    assert parado.fim == PAROU and parado.ultimo >= 30
    dialogo = _editar(j, qapp, analise, NO_TEMPO)
    assert dialogo.texto_tempo.text() == _fim(parado, t, "ui.cfd.tempo.fim.parou")
    assert dialogo.botao_simular_tempo.text() == t("ui.cfd.sim.continuar") and dialogo.botao_simular_tempo.isEnabled()
    assert dialogo.botao_recomecar_tempo.isEnabled()
    avisos = textos_avisos(parado.avisos(), t)
    assert avisos and dialogo.texto_recado_tempo.text() == "\n".join(avisos)
    solver.no_tempo.por_olhada = 40
    dialogo.botao_simular_tempo.click()
    _esperar(j, qapp)
    g = _tempo(j, analise)
    assert (g.fim, g.ultimo) == (ESGOTOU, parado.ultimo + 120) and j.perguntas == []
    fim = _fim(g, t, "ui.cfd.tempo.fim.esgotou")
    assert [m for m in _mensagens(j, analise) if fim in m[1]] == [("aviso", t("ui.log.cfd.tempo_simulado", nome=j.nome_analise(analise), fim=fim,
                                                                          pasta=str(_pasta(j, analise) / tempo_disco.PASTA)))]
    avisos = textos_avisos(g.avisos(), t)
    assert avisos and _mensagens(j, analise)[-len(avisos):] == [("aviso", aviso) for aviso in avisos]
    # recomeçar apaga: pergunta, e um não deixa tudo como está
    respostas.append(False)
    dialogo.botao_recomecar_tempo.click()
    assert j.servico_cfd.trabalho is None and _tempo(j, analise) == g and j.perguntas == [(j.nome_analise(analise), fim)]
    dialogo.botao_recomecar_tempo.click()
    _esperar(j, qapp)
    assert _tempo(j, analise).ultimo == 120
    dialogo.reject()


def test_uma_falha_diz_o_motivo(j, qapp, monkeypatch, tmp_path, respostas):
    t = j.t
    solver = imitar(monkeypatch, no_tempo=AndarNoTempo(cai_em=1.0))
    analise = _simulada(j, qapp, tmp_path, CASO)
    assert j.simular_no_tempo(analise.id)
    _esperar(j, qapp)
    motivo = j.falhas_tempo[analise.id]
    gravidade, texto = _mensagens(j, analise)[-1]
    assert gravidade == "erro" and texto.startswith(t("ui.log.cfd.tempo_falhou", nome=j.nome_analise(analise), motivo="").rstrip())
    dialogo = _editar(j, qapp, analise, NO_TEMPO)
    assert dialogo.texto_recado_tempo.text() == texto_motivo(motivo, t) and dialogo.botao_simular_tempo.isEnabled()
    # e simular de novo a esquece
    solver.no_tempo = AndarNoTempo()
    dialogo.botao_simular_tempo.click()
    _esperar(j, qapp)
    assert _tempo(j, analise).fim == ASSENTOU and analise.id not in j.falhas_tempo and dialogo.texto_recado_tempo.text() == ""
    dialogo.reject()


def test_outras_entradas_e_uma_corrida_interrompida(j, qapp, monkeypatch, tmp_path, respostas):
    t = j.t
    imitar(monkeypatch)
    analise = _no_tempo(j, qapp, tmp_path)
    g = _tempo(j, analise)
    # o que muda o solver deixa-o de outras entradas; o que só diz quando ele acaba deixa continuar
    dialogo = _editar(j, qapp, analise, NO_TEMPO)
    dialogo.numeros_tempo["courant"].setValue(2.0)
    dialogo.botao_calcular.click()
    qapp.processEvents()
    dialogo.atualizar_no_tempo()
    assert dialogo.texto_tempo.text() == t("ui.cfd.tempo.de_outras", quando=linhas.quando(g), solver="v2606")
    assert dialogo.botao_simular_tempo.text() == t("ui.cfd.sim.simular") and dialogo.botao_simular_tempo.isEnabled()
    respostas.append(False)
    dialogo.botao_simular_tempo.click()
    assert j.servico_cfd.trabalho is None and len(j.perguntas) == 1 and _tempo(j, analise) == g
    dialogo.numeros_tempo["courant"].setValue(TEMPO.courant)
    dialogo.numeros_tempo["erro_pct"].setValue(4.0)
    dialogo.botao_calcular.click()
    qapp.processEvents()
    dialogo.atualizar_no_tempo()
    assert dialogo.botao_simular_tempo.text() == t("ui.cfd.sim.continuar") and dialogo.botao_simular_tempo.isEnabled()
    # uma corrida que não chegou a acabar diz-se interrompida, sem médias
    tempo_disco.escrever(_pasta(j, analise) / tempo_disco.PASTA, replace(g, fim=INTERROMPIDO, numeros=None))
    dialogo.atualizar_no_tempo()
    assert dialogo.texto_tempo.text() == t("ui.cfd.tempo.fim.interrompido", quando=linhas.quando(g), solver="v2606")
    dialogo.reject()


# ---- a areia nele --------------------------------------------------------------------------------------------------------------------------------------
def test_a_areia_anda_nele(j, qapp, monkeypatch, tmp_path, respostas):
    """A erosão diz o erro do pedaço do escoamento; continuar o escoamento apaga-a, e pergunta antes; sem a marca, ela é de outra conta."""
    t = j.t
    imitar(monkeypatch)
    analise = _no_tempo(j, qapp, tmp_path)
    tempo, da_barra = _tempo(j, analise), []
    monkeypatch.setattr(tela_erosao, "INTERVALO", 0.0)
    j.servico_cfd.avisou.connect(lambda _trabalho, _aviso: da_barra.append(j.texto_trabalho.text()))
    assert j.calcular_erosao(analise.id)
    _esperar(j, qapp)
    assert any(t("ui.cfd.tempo.semeando", k=21, n=21) in texto for texto in da_barra), "a barra não disse quantos instantes já servem à areia"
    j.selecionar(analise.id)
    qapp.processEvents()
    g = _registro(j, analise)
    assert g.fim == EROSAO_ASSENTOU and g.escoamento == (tempo.criada, tempo.ultimo) and g.numeros.janela > 0.0
    secao = dict(_secao(j, qapp, t("ui.cfd.sec.erosao")))
    assert float(secao[t("ui.cfd.tempo.num.erro_janela")]) == pytest.approx(100.0 * g.numeros.janela, rel=1e-12)
    avisos = conferencia_erosao.avisos(_esperado(CASO), j._que_vale(analise, _esperado(CASO))[1], g, tempo)
    assert set(textos_avisos(avisos, TradutorDuplo(t))) <= {v for v in secao.values()} | set(textos_avisos(avisos, t)) and avisos
    # o relatório traz as médias e o gráfico dele, e o limite que é o de um escoamento que muda
    pagina = html.unescape(relatorio_cfd.pagina(j._conteudo_do_relatorio(analise, j.dados_da_erosao(analise, _esperado(CASO))), t))
    for esperado in (t("ui.cfd.sec.tempo"), f"<h3>{t('ui.graf.tipo.cfd_no_tempo')}</h3>", t("ui.graf.cfd.tempo_comeco", comeco=tempo.numeros.comeco / _du()),
                     t("ui.rel.limite.no_tempo")):
        assert esperado in pagina, esperado
    assert t("ui.rel.limite.permanente") not in pagina
    # o permanente de onde ele partiu pode não ter assentado: isso está na seção dele, e não entre os avisos da erosão
    pasta, permanente = j._que_vale(analise, _esperado(CASO))
    andando = replace(permanente, fim=caso_disco.ESGOTOU, numeros=replace(permanente.numeros, variacoes=dict.fromkeys(permanente.numeros.variacoes, 0.2)))
    dele, = textos_avisos([a for a in andando.avisos() if a.chave == "aviso.cfd.nao_assentou"], t)
    dados = j.dados_da_erosao(analise, _esperado(CASO))
    with monkeypatch.context() as m:
        m.setattr(j, "_que_vale", lambda *_a: (pasta, andando))
        assert dele not in j._conteudo_do_relatorio(analise, dados).avisos
        assert dele in j._conteudo_do_relatorio(analise, replace(dados, tempo=None)).avisos
    # outra janela continua o escoamento e deixa a erosão sem ele: pergunta
    dialogo = _editar(j, qapp, analise, NO_TEMPO)
    dialogo.numeros_tempo["janela"].setValue(3.0)
    dialogo.botao_calcular.click()
    qapp.processEvents()
    j.respostas.append(False)
    dialogo.atualizar_no_tempo()
    assert dialogo.botao_simular_tempo.isEnabled()
    dialogo.botao_simular_tempo.click()
    assert j.servico_cfd.trabalho is None and len(j.perguntas) == 1 and _tempo(j, analise) == tempo
    dialogo.botao_simular_tempo.click()
    _esperar(j, qapp)
    novo = _tempo(j, analise)
    assert novo.ultimo - novo.primeiro == 30 and novo.criada != tempo.criada
    dialogo.accept()
    j.selecionar(analise.id)
    qapp.processEvents()
    conta = _esperado(replace(CASO, tempo=replace(TEMPO, janela=3.0)))
    assert j.dados_da_erosao(analise, conta) is None, "a erosão de um escoamento que já não é o do disco"


def test_o_estudo_de_malha_no_tempo(j, qapp, monkeypatch, tmp_path, respostas):
    """Cada malha mais grossa tem o seu escoamento no tempo, e a areia dela anda nele."""
    t = j.t
    imitar(monkeypatch)
    analise = _no_tempo(j, qapp, tmp_path)
    assert j.calcular_erosao(analise.id)
    _esperar(j, qapp)
    vistos = []
    j.servico_cfd.avisou.connect(lambda _trabalho, _aviso: vistos.append(j.texto_trabalho.text()))
    assert j.estudar_malha(analise.id)
    _esperar(j, qapp)
    g = _registro(j, analise)
    assert g.estudo is not None and len(g.estudo.niveis) == 3, _mensagens(j, analise)[-3:]
    for k in (1, 2):
        dela = tempo_disco.ler(estudar_malha.pasta(_pasta(j, analise), k))
        assert dela.fim == ASSENTOU and dela.ultimo - dela.primeiro == TEMPO.intervalos
    esperado = t("ui.cfd.areia.barra_malha", i=3, n=3)
    assert any(esperado in v and " D/U" in v for v in vistos), "a barra não disse por onde o escoamento no tempo da terceira malha ia"
    assert _dados(j, analise, CASO).gravada == g


# ---- o gráfico -------------------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("lingua", LINGUAS)
def test_o_grafico_no_tempo(j, qapp, monkeypatch, tmp_path, respostas, lingua):
    imitar(monkeypatch)
    analise = _no_tempo(j, qapp, tmp_path)
    j.definir_idioma(lingua)
    j.selecionar(analise.id)
    qapp.processEvents()
    t, g, du, rho = Tradutor(lingua, j.t.casas), _tempo(j, analise), _du(), _esperado(CASO).fluido.rho
    texto = _graficar(j, qapp, grafico.NO_TEMPO)
    h = Leitura(_pasta(j, analise) / tempo_disco.PASTA, 0.0, float).ler()
    conta = assentou_no_tempo.avaliar(h, TEMPO, g.quadro, g.ultimo * g.quadro)
    eixos = j.graficos.tela.figura.axes
    for eixo, nome, valores, chave in zip(eixos, (P_ENTRADA, TENSAO), (h.p_entrada, h.tensao), ("pressao_entrada", "tensao_alvo")):
        monitor, media = eixo.get_lines()
        assert np.array_equal(monitor.get_xdata(), h.iteracao / du) and np.array_equal(monitor.get_ydata(), valores * rho)
        assert set(media.get_ydata()) == {conta.medias[nome].media * rho} and eixo.get_title(loc="left") == f"{t(f'ui.graf.cfd.{chave}')} [Pa]"
        assert f"{conta.medias[nome].media * rho!r}" in texto and repr(100.0 * conta.erro(nome)) in texto
    assert eixos[-1].get_xlabel() == t("ui.graf.cfd.tempo") and conta.medias[P_ENTRADA].media == g.numeros.queda.media
    j.graficos.tela.figura.canvas.draw()


@pytest.mark.parametrize("pico", [-2000.0, 1300.0])
def test_o_arranque_nao_achata_o_grafico(pico):
    """A resposta da pressão ao primeiro passo sai da escala, e o texto diz de quanto a quanto ela vai; um arranque que cabe fica como estava."""
    rho, du, tempo = 333.0, 0.01, np.linspace(0.02, 40.0, 2000)
    onda, zeros, t = 190.0 + 40.0 * np.sin(tempo), np.zeros(len(tempo)), Tradutor("pt", 3)

    def eixos(pressao):
        figura = Figure()
        dois = figura.subplots(2, 1, sharex=True)
        h = Historico(tempo * du, {}, np.zeros((len(tempo), 3)), pressao, 0.5 + 0.1 * np.sin(tempo), zeros, zeros, zeros)
        dados = grafico.DadosNoTempo(TEMPO, rho, du, lambda: h, (30.0, 40.0))
        return dois, grafico.monitores(dois, dados, TradutorDuplo(t))

    com_pico = np.where(np.arange(len(tempo)) == 0, pico, onda)
    dois, texto = eixos(com_pico)
    de, ate = dois[0].get_ylim()
    depois = onda[tempo > 1.0] * rho
    assert de < depois.min() < depois.max() < ate and ate - de == pytest.approx(1.1 * np.ptp(depois), rel=1.0e-9)
    inicio = com_pico[tempo <= 1.0] * rho
    assert t("ui.graf.cfd.tempo_arranque", nome=t("ui.graf.cfd.pressao_entrada"), minimo=float(inicio.min()), maximo=float(inicio.max())) in texto
    assert "arranque" not in eixos(onda)[1] and texto.count("arranque") == 1         # a tensão, que não tem pico, fica com a escala dela


# ---- a velocidade em cada instante, na aba Model --------------------------------------------------------------------------------------------------------
def _com_velocidades(j, analise) -> tuple[list[Path], np.ndarray]:
    """Uma velocidade ao acaso, outra em cada instante, no lugar da que o solver imitado gravou. Devolve as pastas e as do corte."""
    g, r, sorteio = _tempo(j, analise), _esperado(CASO), np.random.default_rng(3)
    gravados = tempo_disco.quadros(_pasta(j, analise) / tempo_disco.PASTA, g.quadro)
    pastas = [gravados[k] for k in range(g.primeiro, g.ultimo + 1)]
    for pasta in pastas:
        campos.escrever(pasta / VELOCIDADE, "volVectorField", {"dimensions": [0, 1, -1, 0, 0, 0, 0], "internalField": None, "boundaryField": {}},
                        sorteio.uniform(-20.0, 30.0, (r.malha.n_celulas, 3)))
    return pastas, list(instantes_corte.ler(r, pastas, [k * g.quadro for k in range(g.primeiro, g.ultimo + 1)]))[-1].velocidade


def _cores(vista) -> list[str]:
    return sorted(i.brush().color().name() for i in vista.cena.items() if isinstance(i, CorDoMapa))


def _cores_de(valores: np.ndarray, minimo: float, maximo: float) -> list[str]:
    cores = cores_campo.de(Exibicao())
    return sorted(cores.cor(n).name() for n in set(cores.niveis(valores, Faixa(minimo, maximo)).tolist()))


@pytest.mark.parametrize("lingua", LINGUAS)
def test_a_velocidade_em_cada_instante(j, qapp, monkeypatch, tmp_path, respostas, lingua):
    imitar(monkeypatch)
    analise = _no_tempo(j, qapp, tmp_path)
    _pastas, velocidade = _com_velocidades(j, analise)
    j.definir_idioma(lingua)
    j.selecionar(analise.id)
    qapp.processEvents()
    t, g, vista, du = Tradutor(lingua, j.t.casas), _tempo(j, analise), j.vista_modelo, _du()
    vista.cores_campo.modos[POR_CELULA].trigger()                    # uma cor por célula: cada uma confere-se contra o valor dela
    assert set(DO_TEMPO) <= set(_desenhos(j)) and vista.barra.isHidden()
    _desenhar(j, qapp, "tempo_instante")
    _ate(qapp, lambda: vista.instantes is not None, "os instantes não chegaram à aba Model")
    alvo = _secao(j, qapp, t("ui.cfd.sec.alvo"))[0][1]
    j.abas_centrais.setCurrentIndex(0)
    qapp.processEvents()
    menor, maior, n = float(velocidade.min()), float(velocidade.max()), len(velocidade)
    assert vista.titulo.text() == t("ui.des.titulo_cfd.tempo_instante", alvo=alvo) and n == TEMPO.intervalos + 1
    assert vista.notas.text().split("\n") == [t("des.nota.cfd_campo_corte"), t("des.nota.cfd_tempo_instante"), t("des.nota.cfd_por_celula")]
    da_escala = {t("des.leg.cfd.velocidade_janela_minima"): repr(menor), t("des.leg.cfd.velocidade_janela_maxima"): repr(maior)}
    assert da_escala.items() <= dict(_exatos(vista.legenda)).items() and not vista.barra.isHidden()

    def diz(k: int) -> None:
        segundos = (g.primeiro + k) * g.quadro
        assert vista.barra.rotulo.text() == t("ui.des.cfd.instante", k=k + 1, n=n, tempo=segundos / du, segundos=segundos)
        assert repr(segundos) in vista.barra.rotulo.toolTip() and _cores(vista) == _cores_de(velocidade[k], menor, maior)
    diz(0)
    # passar a outro só troca as cores: a escala, os textos e o zoom ficam
    vista.vista.scale(2.0, 2.0)
    zoom, outros = vista.vista.transform(), {i for i in vista.cena.items() if not isinstance(i, CorDoMapa)}
    vista.barra.cursor.setValue(7)
    diz(7)
    assert vista.vista.transform() == zoom and {i for i in vista.cena.items() if not isinstance(i, CorDoMapa)} == outros
    # sozinho, ele passa ao seguinte, e do último ao primeiro
    vista.barra.cursor.setValue(n - 1)
    assert vista.barra.botao.text() == t("ui.des.cfd.andar")
    vista.barra.botao.click()
    assert vista.barra.botao.text() == t("ui.des.cfd.parar")
    _ate(qapp, lambda: vista.barra.cursor.value() == 1, "os instantes não passam sozinhos")
    vista.barra.botao.click()
    k = vista.barra.cursor.value()
    diz(k)
    assert not vista.barra.relogio.isActive()
    # os outros dois saem de todos os instantes, e a barra não tem o que passar
    for nome, valores in (("tempo_media", velocidade.mean(axis=0)), ("tempo_oscilacao", velocidade.std(axis=0))):
        _desenhar(j, qapp, nome)
        assert vista.titulo.text() == t("ui.des.titulo_cfd." + nome, alvo=alvo) and vista.barra.isHidden()
        assert _cores(vista) == _cores_de(valores, valores.min(), valores.max())
        assert repr(float(valores.max())) in dict(_exatos(vista.legenda)).values()
    # de volta, o instante é o que se via
    _desenhar(j, qapp, "tempo_instante")
    diz(k)
    vista.exportar(tmp_path / "instante.svg")
    assert (tmp_path / "instante.svg").stat().st_size > 10_000


def test_os_instantes_que_nao_se_leem(j, qapp, monkeypatch, tmp_path, respostas):
    """Enquanto lê, o título diz quantos; um arquivo estragado e uma pasta que saiu do lugar dizem o motivo; simular de novo larga o que se leu."""
    t = j.t
    imitar(monkeypatch)
    analise = _no_tempo(j, qapp, tmp_path)
    pastas, _velocidade = _com_velocidades(j, analise)
    vista, solta, ler = j.vista_modelo, Event(), instantes_corte.ler

    def devagar(*args):
        for i, lido in enumerate(ler(*args)):
            if i == 4:
                solta.wait(10.0)
            yield lido
    monkeypatch.setattr(instantes_corte, "ler", devagar)
    monkeypatch.setattr(leitor_instantes, "INTERVALO", 0.0)
    inteiro = (pastas[9] / VELOCIDADE).read_bytes()
    (pastas[9] / VELOCIDADE).write_bytes(inteiro[:100])
    _desenhar(j, qapp, "tempo_media")
    _ate(qapp, lambda: vista.titulo.text() == t("ui.des.cfd.lendo", k=4, n=21), "o título não disse quantos já leu")
    assert not vista.botao_exportar.isEnabled() and vista.instantes is None
    solta.set()
    _ate(qapp, lambda: str(pastas[9]) in vista.titulo.text(), "o arquivo estragado não se disse")
    assert vista.titulo.text().startswith(t("ui.des.erro", erro="").rstrip())
    # uma simulação nova larga a leitura, e o que ela deixa lê-se de novo
    assert j.simular_no_tempo(analise.id, do_zero=True)
    assert j.leitor_instantes._linha is None and not set(DO_TEMPO) & set(_desenhos(j))
    _esperar(j, qapp)
    _desenhar(j, qapp, "tempo_media")
    _ate(qapp, lambda: vista.instantes is not None, "os instantes novos não se leram")
    # sem a pasta de um deles
    shutil.rmtree(tempo_disco.quadros(_pasta(j, analise) / tempo_disco.PASTA, _tempo(j, analise).quadro)[_tempo(j, analise).ultimo])
    _desenhar(j, qapp, "tempo_oscilacao")
    assert vista.titulo.text().startswith(t("ui.des.erro", erro="").rstrip()) and str(_pasta(j, analise) / tempo_disco.PASTA) in vista.titulo.text()
