"""A AREIA E A EROSÃO DO CFD PELA TELA (regra 3): a janela principal real, com as páginas da areia e da erosão, o andamento na barra de estado, o
mapa e os caminhos na aba Model, os três gráficos na Charts, a aba Results, o Properties, o Messages e o estudo de malha. O solver e os grãos são
os imitados (tests/solver_imitado.py, tests/areia_imitada.py): os choques vão para uma pasta de verdade, e a régua lê o que a tela mostra."""
from __future__ import annotations

import time
from dataclasses import replace
from pathlib import Path

import pytest
from matplotlib.figure import Figure

from core import analises as an
from core.cfd import cena_erosao, conferencia_erosao, erosao_disco, estudo_malha, monitores, superficie, trajetorias
from core.cfd import resultado_areia
from core.cfd.areia_no_fundo import NoFundo
from core.cfd.caso_areia import CasoAreia
from core.cfd.caso_cfd import CasoCFD
from core.cfd.caso_disco import PAROU
from core.cfd.erosao_disco import ASSENTOU, ESGOTOU, ErosaoGravada
from core.cfd.gravidade import DEITADO, ENTRA_SUBINDO
from core.cfd.ricochete import CONSTANTE, FORDER, GRANT_TABAKOFF
from core.dnv.componentes import saidas
from execucao import corrida_solver, estudar_malha, simular, simular_areia
from gui import servico_cfd
from gui.graficos import erosao_cfd as graficos
from gui.graficos.erosao_cfd import DadosDaErosao
from gui.main import MainWindow
from gui.tipos import erosao_cfd as tela
from gui.tipos import linhas_areia as linhas
from gui.tipos import linhas_malha
from gui.tipos.registro import DEFINICOES
from gui.widgets.celulas import TradutorDuplo, exato_de
from gui.widgets.formatacao import texto_motivo, textos_avisos
from idiomas import LINGUAS, Tradutor
from tests.areia_imitada import LEVAR, Areia
from tests.solver_imitado import Andar, imitar
from tests.unit.test_janela_analises import _exatos, _secao
from tests.unit.test_janela_cfd_escoamento import SIMULAR, _desenhar, _desenhos, _exibidos, _graficar, _gravado, _pasta, _pronta, _simulada
from tests.unit.test_janela_cfd_escoamento import principal as _principal
from tests.unit.test_janela_cfd_malha import ENTRADAS, _ate, _cfd, _editar, _esperado, _esperar, _mensagens

AREIA, EROSAO = 7, 8                               # as páginas da janela
N = 50_000
FOLGADO = replace(ENTRADAS, areia=CasoAreia(erro_pct=20.0))         # o pico assenta na primeira rodada
APERTADO = replace(ENTRADAS, areia=CasoAreia(erro_pct=0.1, rodadas=2))
principal = _principal


@pytest.fixture
def j(principal, monkeypatch):
    monkeypatch.setattr(corrida_solver, "LEITURA", 0.0)
    monkeypatch.setattr(tela, "INTERVALO", 0.0)
    principal.respostas = []                       # as da pergunta antes de apagar uma erosão; sem nenhuma, sim
    monkeypatch.setattr(MainWindow, "_perguntar_apagar_erosao",
                        lambda self, *o_que: self.perguntas.append(o_que) or (self.respostas.pop(0) if self.respostas else True))
    return principal


def _erodida(j, qapp, tmp_path, cfd: CasoCFD = FOLGADO):
    analise = _simulada(j, qapp, tmp_path, cfd)
    assert j.calcular_erosao(analise.id)
    _esperar(j, qapp)
    j.selecionar(analise.id)
    qapp.processEvents()
    return analise


def _registro(j, analise) -> ErosaoGravada:
    g = erosao_disco.ler(_pasta(j, analise))
    assert g is not None, f"nenhuma erosão no disco; o Messages diz: {_mensagens(j, analise)}"
    return g


def _dados(j, analise, cfd: CasoCFD) -> DadosDaErosao:
    """O que está no disco, lido à parte da janela."""
    conta, g, pasta = _esperado(cfd), _registro(j, analise), _pasta(j, analise) / erosao_disco.PASTA
    parede = superficie.da_malha(conta.malha)
    return DadosDaErosao(conta, g, conferencia_erosao.estudo_atual(conta, g),
                         lambda: (parede, resultado_areia.ler(pasta / erosao_disco.MAPA, len(parede))),
                         lambda: trajetorias.ler(pasta / erosao_disco.TRAJETORIAS))


def _linhas(tabela) -> list[list[str]]:
    return [[exato_de(tabela.item(i, k).text()) if tabela.item(i, k).toolTip() == "" else tabela.item(i, k).toolTip()
             for k in range(tabela.columnCount())] for i in range(tabela.rowCount())]


def _em_texto(esperadas) -> list[list[str]]:
    return [[v if isinstance(v, str) else repr(v) for v in linha] for linha in esperadas]


# ---- as entradas ---------------------------------------------------------------------------------------------------------------------------------
def test_a_pagina_da_areia(j, qapp):
    t = j.t
    analise = _cfd(j, qapp)
    dialogo = _editar(j, qapp, analise, AREIA)
    assert dialogo.abas.tabText(AREIA) == t("ui.cfd.aba.areia") and dialogo.abas.tabText(EROSAO) == t("ui.cfd.aba.erosao")
    assert dialogo.ricochete.currentData() == GRANT_TABAKOFF and dialogo.inteiros_areia["particulas"].value() == N
    assert dialogo.inteiros_areia["particulas"].minimum() == N, "o mínimo da referência de cálculo"
    novos = CasoAreia(120_000, 7, 2.5, 0.05, CONSTANTE, 0.6, 0.9, 3.5, False, 0.2, 0.15, 1.4, 1.3, ENTRA_SUBINDO)
    for nome, caixa in {**dialogo.numeros_areia, **dialogo.inteiros_areia}.items():
        caixa.setValue(getattr(novos, nome))
    dialogo.turbulencia.setChecked(False)
    dialogo.escolher(dialogo.posicao, ENTRA_SUBINDO)
    dialogo.escolher(dialogo.ricochete, CONSTANTE)
    dialogo.accept()
    qapp.processEvents()
    assert analise.entradas["areia"] == novos.para_dict()
    j.selecionar(analise.id)
    qapp.processEvents()
    grupo = t("ui.prop.grupo.entradas")
    esperadas = linhas.entradas(novos, t)
    assert [(nome, j.propriedades.valor(grupo, nome)) for nome, _valor in esperadas] == esperadas and len(esperadas) == 13
    assert j.propriedades.valor(grupo, t("ui.cfd.areia.posicao")) == t(linhas.CHAVES_POSICAO[ENTRA_SUBINDO])
    dialogo = _editar(j, qapp, analise, AREIA)
    assert dialogo.ler() == analise.entradas and not dialogo.turbulencia.isChecked()
    dialogo.reject()


def test_as_restituicoes_so_aparecem_no_modelo_que_as_usa(j, qapp):
    """Nos modelos medidos elas somem da página, do Properties e do relatório, e o que ficou nelas não atrapalha a conta."""
    t, analise = j.t, _cfd(j, qapp)
    dialogo = _editar(j, qapp, analise, AREIA)
    caixas = [dialogo.numeros_areia[nome] for nome in ("e_normal", "e_paralela")]
    for modelo in (CONSTANTE, FORDER, GRANT_TABAKOFF):
        dialogo.escolher(dialogo.ricochete, modelo)
        qapp.processEvents()
        assert [caixa.isVisible() for caixa in caixas] == [modelo == CONSTANTE] * 2 and dialogo.numeros_areia["aspereza"].isVisible()
        nomes = [nome for nome, _valor in linhas.entradas(replace(CasoAreia(), ricochete=modelo), t)]
        assert (t("ui.cfd.areia.e_normal") in nomes) == (t("ui.cfd.areia.e_paralela") in nomes) == (modelo == CONSTANTE)
        assert t(linhas.CHAVES_RICOCHETE[modelo]) == dialogo.ricochete.currentText()
    caixas[0].lineEdit().setText("x")
    assert dialogo.ler()["areia"]["e_normal"] == CasoAreia().e_normal
    dialogo.reject()


@pytest.mark.parametrize("lingua", LINGUAS)
def test_cada_entrada_tem_um_nome_so_dela(lingua):
    """No Properties e no relatório as entradas de todas as páginas estão numa lista só: dois nomes iguais não se distinguem."""
    t, definicao = Tradutor(lingua), DEFINICOES[an.TIPO_CFD]
    base = an.Analise(id="a", tipo=an.TIPO_EROSAO, nome="x", entradas={}, depende_de=[])
    nomes = [nome for nome, _valor in (*definicao.entradas(CasoCFD(), t), *definicao.entradas_da_base(CasoCFD(), base, t))]
    assert len(nomes) == len(set(nomes)) > 30


def test_a_posicao_so_de_um_componente_sozinho(j, qapp):
    """Uma rota já diz como o componente está em relação à gravidade: a pergunta some."""
    from tests.unit.test_janela_cfd import _rota
    analise = _cfd(j, qapp)
    dialogo = _editar(j, qapp, analise, AREIA)
    assert dialogo.form_posicao.isRowVisible(dialogo.posicao.parentWidget()) and dialogo.posicao.currentData() == DEITADO
    _base, rota = _rota(j, qapp)
    dialogo.reject()
    dialogo = _editar(j, qapp, analise, AREIA)
    dialogo.base.setCurrentIndex(dialogo.base.findData(rota.id))
    qapp.processEvents()
    assert not dialogo.form_posicao.isRowVisible(dialogo.posicao.parentWidget())
    dialogo.reject()


def test_as_duas_razoes_do_estudo_iguais_a_um_recusam_se(j, qapp):
    dialogo = _editar(j, qapp, _cfd(j, qapp), AREIA)
    for nome in ("razao_malha", "razao_primeira"):
        dialogo.numeros_areia[nome].setValue(1.0)
    dialogo.botao_calcular.click()
    assert j.t("erro.cfd.razoes_um") in dialogo.situacao.text() and dialogo.erro is not None
    dialogo.reject()


# ---- do escoamento ao mapa ---------------------------------------------------------------------------------------------------------------------------
def test_da_janela_ao_resultado(j, qapp, monkeypatch, tmp_path):
    t = j.t
    solver = imitar(monkeypatch)
    analise = _pronta(j, qapp, tmp_path, FOLGADO)
    dialogo = _editar(j, qapp, analise, EROSAO)
    # sem o escoamento, a página diz o que falta
    assert dialogo.texto_erosao.text() == t("ui.cfd.areia.nao_calculada")
    assert dialogo.texto_recado_erosao.text() == t("ui.cfd.areia.sem_escoamento") and not dialogo.botao_erodir.isEnabled()
    dialogo.abas.setCurrentIndex(SIMULAR)
    dialogo.botao_simular.click()
    _esperar(j, qapp)
    dialogo.abas.setCurrentIndex(EROSAO)
    qapp.processEvents()
    ligados = (dialogo.botao_erodir_do_zero, dialogo.botao_parar_erosao, dialogo.botao_relatorio, dialogo.botao_estudar)
    assert dialogo.botao_erodir.isEnabled() and dialogo.botao_erodir.text() == t("ui.cfd.areia.erodir") and not any(b.isEnabled() for b in ligados)
    dialogo.botao_erodir.click()
    assert dialogo.texto_erosao.text() == t("ui.cfd.areia.calculando") and dialogo.botao_parar_erosao.isEnabled()
    assert not dialogo.botao_erodir.isEnabled()
    _esperar(j, qapp)
    pasta, g = _pasta(j, analise), _registro(j, analise)
    assert (g.fim, g.rodadas, g.lancadas) == (ASSENTOU, 1, N) and (LEVAR,) in solver.chamadas and j.perguntas == []
    # a página: como acabou, os pontos contra o modelo empírico e os avisos
    d, duplo, r = _dados(j, analise, FOLGADO), TradutorDuplo(t), _esperado(FOLGADO)
    pronta = t("ui.cfd.areia.fim.assentou", n=N, quando=linhas.quando(g), solver="v2606")
    avisos = conferencia_erosao.avisos(r, _gravado(j, analise), g)
    assert dialogo.texto_erosao.text() == pronta and dialogo.texto_passo_erosao.text() == "" == dialogo.texto_andamento_erosao.text()
    assert dialogo.texto_recado_erosao.text() == "\n".join(textos_avisos(avisos, t)) and "aviso.cfd.sem_estudo_malha" in {a.chave for a in avisos}
    assert _linhas(dialogo.tabela_pontos) == _em_texto(linhas.pontos(d, duplo)) and len(g.numeros.pontos) == dialogo.tabela_pontos.rowCount()
    primeira = _linhas(dialogo.tabela_pontos)[0]
    pico = saidas.mm_por_ton(g.numeros.pico.e_lm)
    assert primeira[1] == repr(pico) and primeira[4] == repr(pico / r.alvo.e_lm_mm_ton)
    assert dialogo.texto_empirico.text() == t("ui.cfd.areia.empirico", valor=r.alvo.e_lm_mm_ton)
    assert not dialogo.botao_erodir.isEnabled() and all(b.isEnabled() for b in (dialogo.botao_erodir_do_zero, *ligados[2:]))
    assert dialogo.texto_estudo.text() == t("ui.cfd.areia.estudo.nenhum") and dialogo.tabela_estudo.rowCount() == 0
    dialogo.accept()
    qapp.processEvents()
    # a aba Results, com a erosão na frente, e o Properties
    j.selecionar(analise.id)
    qapp.processEvents()
    esperadas = linhas.secoes(d, _gravado(j, analise), duplo)
    assert j.resultados.variavel.itemText(0) == t("ui.cfd.sec.erosao") == next(iter(esperadas))
    # quanto da areia chega pelo fundo do tubo, em porcento, e o aviso que isso dá
    no_fundo = replace(d, gravada=replace(g, numeros=replace(g.numeros, fundo=NoFundo(0.998, 8.7, 29.0))))
    resumo = linhas.secoes(no_fundo, _gravado(j, analise), duplo)[t("ui.cfd.sec.erosao")]
    assert (t("ui.cfd.areia.num.no_fundo"), 100.0 * 0.998) in resumo
    assert sum(t("aviso.cfd.areia_no_fundo", parte=100.0 * 0.998, v=8.7, u=29.0) == texto for _rotulo, texto in resumo) == 1
    for nome, conteudo in esperadas.items():
        assert _secao(j, qapp, nome) == _exibidos(conteudo), nome
    grupo = t("ui.prop.grupo.resultados")
    assert j.propriedades.valor(grupo, t("ui.cfd.disco.situacao_erosao")) == pronta
    assert j.propriedades.valor(grupo, f"{t('ui.cfd.areia.num.pico')} [mm/ton]") == t.numero(pico)
    # o Messages: o começo, o fim com o pico, e os avisos
    nome, mensagens = j.nome_analise(analise), _mensagens(j, analise)
    comeco = mensagens.index(("info", t("ui.log.cfd.erodindo", nome=nome, n=N, rodadas=4, processos=j.processos_cfd(r), pasta=str(pasta))))
    assert mensagens[comeco + 1:] == [
        ("info", t("ui.log.cfd.erodido", nome=nome, fim=pronta, pico=pico, erro=100.0 * g.numeros.pico.erro, s=g.numeros.pico.s)),
        *(("aviso", texto) for texto in textos_avisos(avisos, t))]
    # salvo, movido com a pasta dos casos e aberto de novo, o resultado continua lá
    secao = _secao(j, qapp, t("ui.cfd.sec.erosao"))
    assert j.alterado() and j.salvar_projeto()
    (tmp_path / "obra").rename(tmp_path / "mudada")
    j.abrir_arquivo(tmp_path / "mudada" / "poço.erate")
    qapp.processEvents()
    j.selecionar(analise.id)
    j.recalcular_analise()
    qapp.processEvents()
    assert _secao(j, qapp, t("ui.cfd.sec.erosao")) == secao and {"mapa_erosao", "caminhos"} <= set(_desenhos(j))


def test_o_andamento_na_tela(j, qapp, monkeypatch, tmp_path):
    """Enquanto as partículas correm: a rodada, quantas saíram, o pico das rodadas de antes, na janela e na barra de estado. Parar guarda as
    rodadas inteiras, e continuar parte delas."""
    t = j.t
    solver = imitar(monkeypatch, espera=j.espera, areia=Areia(por_olhada=1, para_em=(2, 4)))
    analise = _simulada(j, qapp, tmp_path, APERTADO)
    dialogo = _editar(j, qapp, analise, EROSAO)
    dialogo.botao_erodir.click()
    _ate(qapp, lambda: j.andamento_areia is not None and j.andamento_areia.rodada == 2 and j.andamento_areia.lancadas > 0, "a segunda rodada não andou")
    _ate(qapp, lambda: not j.espera.is_set(), "o solver não ficou onde está")
    for _ in range(5):
        qapp.processEvents()
        time.sleep(0.01)
    a = j.andamento_areia
    j._mostrar_trabalho()
    dialogo.atualizar_erosao()
    primeira = t("ui.cfd.areia.andamento", rodada=2, ultima=2, lancadas=a.lancadas, total=N, fora=a.fora, tempo=linhas.duracao(a.segundos, t))
    agora = t("ui.cfd.areia.ate_agora", n=N, pico=saidas.mm_por_ton(a.numeros.pico.e_lm), erro=100.0 * a.numeros.pico.erro)
    assert dialogo.texto_andamento_erosao.text() == f"{primeira}\n{agora}"
    assert dialogo.texto_passo_erosao.text() == t("ui.cfd.sim.passo", i=2, n=4, passo=t("ui.cfd.passo.lancar"))
    barra = t("ui.cfd.areia.barra", rodada=2, ultima=2, fora=a.fora, total=N)
    assert j.texto_trabalho.text() == t("ui.cfd.sim.barra", nome=j.nome_analise(analise), andamento=barra)
    # as abas dizem que ela está em conta, e o mapa ainda não há
    dialogo.accept()
    j.selecionar(analise.id)
    qapp.processEvents()
    assert _secao(j, qapp, t("ui.cfd.sec.erosao")) == [(t("ui.cfd.disco.situacao_erosao"), t("ui.cfd.areia.calculando"))]
    assert not {"mapa_erosao", "caminhos"} & set(_desenhos(j)) and "campo_tensao" in _desenhos(j)
    j.botao_parar_trabalho.click()
    j.espera.set()
    _esperar(j, qapp)
    g = _registro(j, analise)
    assert (g.fim, g.rodadas) == (PAROU, 1)
    dialogo = _editar(j, qapp, analise, EROSAO)
    assert dialogo.texto_erosao.text() == t("ui.cfd.areia.fim.parou", n=N, quando=linhas.quando(g), solver="v2606")
    assert dialogo.botao_erodir.text() == t("ui.cfd.sim.continuar") and dialogo.botao_erodir.isEnabled() and dialogo.botao_erodir_do_zero.isEnabled()
    solver.areia.por_olhada = 10
    dialogo.botao_erodir.click()
    _esperar(j, qapp)
    g = _registro(j, analise)
    assert (g.fim, g.rodadas, g.lancadas) == (ESGOTOU, 3, 3 * N) and j.perguntas == [], "duas rodadas a mais que a que já havia"
    dita, = [m for m in j.mensagens.mensagens if t("ui.cfd.areia.fim.esgotou", n=3 * N, quando=linhas.quando(g), solver="v2606") in m.texto]
    assert dita.gravidade == "aviso"
    dialogo.reject()


def test_parar_antes_da_primeira_rodada(j, qapp, monkeypatch, tmp_path):
    t = j.t
    imitar(monkeypatch, areia=Areia(demora=10**9))
    analise = _simulada(j, qapp, tmp_path, FOLGADO)
    assert j.calcular_erosao(analise.id)
    _ate(qapp, lambda: j.andamento_areia is not None, "os grãos não andaram")
    j.botao_parar_trabalho.click()
    _esperar(j, qapp)
    assert erosao_disco.ler(_pasta(j, analise)) is None and _mensagens(j, analise)[-1] == (
        "info", t("ui.log.cfd.erosao_parada", nome=j.nome_analise(analise)))


def test_uma_falha_diz_o_motivo_e_nao_mexe_no_escoamento(j, qapp, monkeypatch, tmp_path):
    t = j.t
    solver = imitar(monkeypatch, areia=Areia(cai=True))
    analise = _simulada(j, qapp, tmp_path, FOLGADO)
    antes = _gravado(j, analise)
    dialogo = _editar(j, qapp, analise, EROSAO)
    dialogo.botao_erodir.click()
    _esperar(j, qapp)
    motivo = texto_motivo(j.falhas_erosao[analise.id], t)
    assert j.falhas_erosao[analise.id].chave == "erro.cfd.graos" and dialogo.texto_recado_erosao.text() == motivo
    assert _mensagens(j, analise)[-1] == ("erro", t("ui.log.cfd.erosao_falhou", nome=j.nome_analise(analise), motivo=motivo))
    assert dialogo.botao_erodir.isEnabled() and _gravado(j, analise) == antes
    solver.areia.cai = False
    dialogo.botao_erodir.click()
    _esperar(j, qapp)
    assert analise.id not in j.falhas_erosao and _registro(j, analise).fim == ASSENTOU
    dialogo.reject()


def test_sem_o_que_ela_precisa_a_conta_nao_comeca(j, qapp, monkeypatch, tmp_path):
    """Sem o escoamento não há erosão, e sem a erosão não há estudo de malha: a página diz o que falta, e nada roda nem pergunta."""
    t = j.t
    solver = imitar(monkeypatch)
    analise = _pronta(j, qapp, tmp_path, FOLGADO)
    dialogo = _editar(j, qapp, analise, EROSAO)
    solver.chamadas.clear()
    for comecar, chave in ((j.calcular_erosao, "erro.cfd.sem_escoamento"), (j.estudar_malha, "erro.cfd.sem_erosao")):
        assert not comecar(analise.id) and j.servico_cfd.trabalho is None
        assert j.falhas_erosao[analise.id].chave == chave and dialogo.texto_recado_erosao.text() == t(chave)
    assert solver.chamadas == [] and j.perguntas == [] and not dialogo.botao_erodir.isEnabled() and not dialogo.botao_estudar.isEnabled()
    dialogo.reject()


# ---- o que apaga e o que se aproveita -------------------------------------------------------------------------------------------------------------------
def test_o_que_apaga_uma_erosao_pergunta(j, qapp, monkeypatch, tmp_path):
    """Recomeçá-la, lançar com outras entradas e continuar o escoamento: cada um pergunta, com o nome e o que vai embora; não, e nada muda."""
    t = j.t
    solver = imitar(monkeypatch)
    analise = _erodida(j, qapp, tmp_path)
    antes, chamadas = _registro(j, analise), len(solver.chamadas)
    o_que = (j.nome_analise(analise), t("ui.cfd.areia.fim.assentou", n=N, quando=linhas.quando(antes), solver="v2606"))
    j.respostas = [False]
    assert not j.calcular_erosao(analise.id, do_zero=True) and j.perguntas == [o_que]
    # outro ricochete: a erosão que está no disco é de outras entradas
    analise.entradas = {**analise.entradas, "areia": {**analise.entradas["areia"], "ricochete": FORDER}}
    j.recalcular_analise()
    qapp.processEvents()
    de_outras = t("ui.cfd.areia.de_outras", quando=linhas.quando(antes), solver="v2606")
    assert _secao(j, qapp, t("ui.cfd.sec.erosao")) == [(t("ui.cfd.disco.situacao_erosao"), de_outras)] and "mapa_erosao" not in _desenhos(j)
    j.respostas = [False]
    assert not j.calcular_erosao(analise.id) and j.perguntas[-1] == (o_que[0], de_outras)
    # o escoamento com outro critério continua, e as partículas andaram no de antes
    analise.entradas = {**analise.entradas, "areia": FOLGADO.areia.para_dict(), "escoamento": {**analise.entradas["escoamento"], "residuo": 1.0e-7}}
    j.recalcular_analise()
    qapp.processEvents()
    j.respostas = [False]
    assert not j.simular_escoamento(analise.id) and j.perguntas[-1] == o_que
    assert len(solver.chamadas) == chamadas and _registro(j, analise) == antes
    assert j.simular_escoamento(analise.id)
    _esperar(j, qapp)
    assert erosao_disco.ler(_pasta(j, analise)) is None and len(j.perguntas) == 4


def test_outra_medida_nao_lanca_graos(j, qapp, monkeypatch, tmp_path):
    """Um disco maior muda a erosão, e não os choques: a página diz que falta medir, e Continue mede em segundos, sem pergunta."""
    t = j.t
    solver = imitar(monkeypatch)
    analise = _erodida(j, qapp, tmp_path)
    antes = _registro(j, analise)
    analise.entradas = {**analise.entradas, "areia": {**analise.entradas["areia"], "disco_d": 0.3}}
    j.recalcular_analise()
    qapp.processEvents()
    dialogo = _editar(j, qapp, analise, EROSAO)
    assert dialogo.texto_erosao.text() == t("ui.cfd.areia.outra_medida", quando=linhas.quando(antes)) and dialogo.tabela_pontos.rowCount() == 0
    assert dialogo.botao_erodir.text() == t("ui.cfd.sim.continuar") and dialogo.botao_erodir.isEnabled() and not dialogo.botao_estudar.isEnabled()
    solver.chamadas.clear()
    dialogo.botao_erodir.click()
    _esperar(j, qapp)
    g = _registro(j, analise)
    assert solver.chamadas == [] and j.perguntas == [] and g.lancadas == antes.lancadas
    assert g.numeros.pico.choques > 5 * antes.numeros.pico.choques > 0 and g.numeros.pico.e_lm != antes.numeros.pico.e_lm
    dialogo.reject()


def test_a_barra_de_estado_no_comeco_de_cada_passo(j, qapp, monkeypatch, tmp_path):
    """Quando um passo começa, a barra diz o passo: nem o andamento da rodada ou da malha de antes, nem um andamento vazio. O solver demora a
    dar a primeira iteração, e avisa antes dela."""
    t, vistos = j.t, []
    imitar(monkeypatch)

    def ao_andar(trabalho):
        if trabalho.passo == simular.RESOLVER:
            nenhuma = monitores.Leitura(_pasta(j, j.analise(trabalho.ident))).ler().ate(-1)
            j._trabalho_avisou(trabalho, simular.Andamento(3000, nenhuma, None, None))
        passos = linhas_malha.passos_do_trabalho(trabalho.passo)
        vistos.append((trabalho.tipo, trabalho.passo, j.texto_trabalho.text(),
                       t("ui.cfd.gerar.barra", nome=j.nome_analise(j.analise(trabalho.ident)), i=passos.index(trabalho.passo) + 1, n=len(passos),
                         passo=t("ui.cfd.passo." + trabalho.passo))))

    j.servico_cfd.andou.connect(ao_andar)
    analise = _erodida(j, qapp, tmp_path, APERTADO)
    assert j.estudar_malha(analise.id)
    _esperar(j, qapp)
    assert [x[1:3] for x in vistos] == [(x[1], x[3]) for x in vistos]
    contados = {(tipo, passo): len([1 for x in vistos if x[:2] == (tipo, passo)]) for tipo, passo, _barra, _esperada in vistos}
    assert contados[servico_cfd.ESCOAMENTO, simular.RESOLVER] == 1 and contados[servico_cfd.ESTUDO, simular.RESOLVER] == 2
    assert contados[servico_cfd.AREIA, simular_areia.LANCAR] == 2 and contados[servico_cfd.ESTUDO, simular_areia.LANCAR] >= 2


# ---- o estudo de malha -------------------------------------------------------------------------------------------------------------------------------------
def test_o_estudo_de_malha(j, qapp, monkeypatch, tmp_path):
    t = j.t
    imitar(monkeypatch)
    analise = _erodida(j, qapp, tmp_path)
    dialogo, vistos = _editar(j, qapp, analise, EROSAO), []
    j.servico_cfd.avisou.connect(lambda _trabalho, _aviso: vistos.append((dialogo.texto_estudo.text(), dialogo.texto_andamento_erosao.text(),
                                                                          j.texto_trabalho.text())))
    dialogo.botao_estudar.click()
    _esperar(j, qapp)
    d, duplo = _dados(j, analise, FOLGADO), TradutorDuplo(t)
    niveis = d.gravada.estudo.niveis
    assert d.estudo_atual and len(niveis) == estudo_malha.MALHAS and {p.name for p in _pasta(j, analise).parent.iterdir()} == {
        _pasta(j, analise).name + fim for fim in ("", ".mesh2", ".mesh3")}
    assert _linhas(dialogo.tabela_estudo) == _em_texto(linhas.niveis(d, duplo)) and dialogo.texto_estudo.text() == "\n".join(graficos.do_estudo(d, duplo))
    # pelo caminho: a malha em que ele está e a conta dela
    malhas = [t("ui.cfd.areia.estudo.malha", i=k + 1, n=3, celulas=n.celulas) for k, n in enumerate(niveis)][1:]
    assert t("ui.cfd.areia.estudo.fazendo") in {x[0] for x in vistos} and all(any(m in x[1] for x in vistos) for m in malhas)
    assert any(t("ui.cfd.areia.barra_malha", i=3, n=3) in x[2] for x in vistos)
    picos = ", ".join(t("ui.cfd.areia.estudo.pico", n=n.celulas, pico=saidas.mm_por_ton(n.pico)) for n in niveis)
    assert ("info", t("ui.log.cfd.estudado", nome=j.nome_analise(analise), picos=picos)) in _mensagens(j, analise)
    assert "aviso.cfd.sem_estudo_malha" not in {a.chave for a in conferencia_erosao.avisos(d.conta, _gravado(j, analise), d.gravada)}
    dialogo.accept()
    j.selecionar(analise.id)
    qapp.processEvents()
    esperadas = linhas.secoes(d, _gravado(j, analise), duplo)
    assert _secao(j, qapp, t("ui.cfd.sec.estudo_malha")) == _exibidos(esperadas[t("ui.cfd.sec.estudo_malha")])
    _graficar(j, qapp, graficos.MALHA)
    assert len(j.graficos.tela.figura.axes[0].containers[0][0].get_xdata()) == 3
    # apagar a análise não apaga pasta nenhuma, e o Messages diz as três
    pasta, nome = _pasta(j, analise), j.nome_analise(analise)
    j.apagar_analise()
    qapp.processEvents()
    ditas = [m.texto for m in j.mensagens.mensagens]
    for uma in (pasta, estudar_malha.pasta(pasta, 1), estudar_malha.pasta(pasta, 2)):
        assert uma.is_dir() and t("ui.log.cfd.pasta_fica", nome=nome, pasta=str(uma)) in ditas


def test_parar_o_estudo(j, qapp, monkeypatch, tmp_path):
    t = j.t
    solver = imitar(monkeypatch, andar=Andar())
    analise = _erodida(j, qapp, tmp_path)
    solver.andar = Andar(por_olhada=5)
    assert j.estudar_malha(analise.id)
    _ate(qapp, lambda: j.malha_do_estudo is not None and j.malha_do_estudo.nivel == 2, "o estudo não chegou à terceira malha")
    j.servico_cfd.parar()
    _esperar(j, qapp)
    assert _mensagens(j, analise)[-1] == ("info", t("ui.log.cfd.estudo_parado", nome=j.nome_analise(analise)))
    dialogo = _editar(j, qapp, analise, EROSAO)
    assert dialogo.texto_estudo.text() == t("ui.cfd.areia.estudo.parcial", n=2, total=3) and dialogo.tabela_estudo.rowCount() == 2
    assert dialogo.botao_estudar.isEnabled()
    dialogo.reject()


# ---- os desenhos e os gráficos -------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("lingua", LINGUAS)
def test_o_mapa_os_caminhos_e_os_graficos(j, qapp, monkeypatch, tmp_path, lingua):
    imitar(monkeypatch)
    analise = _erodida(j, qapp, tmp_path)
    j.definir_idioma(lingua)
    j.selecionar(analise.id)
    qapp.processEvents()
    t, vista, d = Tradutor(lingua, j.t.casas), j.vista_modelo, _dados(j, analise, FOLGADO)
    alvo = _secao(j, qapp, t("ui.cfd.sec.alvo"))[0][1]
    assert _desenhos(j)[-2:] == ["mapa_erosao", "caminhos"]
    cenas = {"mapa_erosao": cena_erosao.cena_mapa(d.conta, *d.mapa(), d.gravada.numeros.pontos),
             "caminhos": cena_erosao.cena_caminhos(d.conta, d.caminhos())}
    for nome, cena in cenas.items():
        _desenhar(j, qapp, nome)
        legenda = dict(_exatos(vista.legenda))
        assert vista.titulo.text() == t("ui.des.titulo_cfd." + nome, alvo=alvo) and vista.em_3d() and vista.cena3d.escala == cena.escala
        assert legenda[t(cena.escala.chave + "_maxima")] == repr(cena.escala.maximo) and legenda[t(cena.escala.chave + "_minima")] == repr(cena.escala.minimo)
        assert all(t(chave, **dict(campos)) in vista.notas.text() for chave, campos in cena.notas)
        assert "⟦" not in vista.titulo.text() + vista.notas.text() + "".join(legenda)
    for nome in graficos.GRAFICOS:
        texto = _graficar(j, qapp, nome)
        assert texto and "⟦" not in texto and j.graficos.tipo.currentText() == t("ui.graf.tipo." + nome)
    assert t("ui.graf.cfd.sem_estudo_malha") == texto
    assert repr(saidas.mm_por_ton(d.gravada.numeros.pico.e_lm)) in _graficar(j, qapp, graficos.AO_LONGO)


@pytest.mark.parametrize("vezes, na_escala", [(0.5, True), (2.9, True), (3.1, False), (17.0, False)])
def test_o_empirico_longe_nao_achata_as_curvas(j, qapp, monkeypatch, tmp_path, vezes, na_escala):
    """Com a perda do modelo empírico muito acima da do CFD, a escala fica com as curvas, e o valor dele vai na legenda."""
    imitar(monkeypatch)
    analise = _erodida(j, qapp, tmp_path)
    d = _dados(j, analise, FOLGADO)
    a = resultado_areia.ao_longo(*d.mapa())
    maior = saidas.mm_por_ton(max([float(a.maior.max()), *(p.e_lm for p in d.gravada.numeros.pontos)]))
    d = replace(d, conta=replace(d.conta, alvo=replace(d.conta.alvo, e_lm_mm_ton=vezes * maior)))
    eixos, t = Figure().add_subplot(), TradutorDuplo(j.t)
    texto = graficos.ao_longo(eixos, d, t)
    baixo, alto = eixos.get_ylim()
    nomes = eixos.get_legend_handles_labels()[1]
    assert baixo == 0.0 and maior < alto and (vezes * maior < alto) == na_escala and alto < 3.5 * maior
    assert (t("ui.graf.cfd.erosao_empirica") in nomes) is na_escala
    assert (t("ui.graf.cfd.erosao_empirica_longe", valor=vezes * maior) in nomes) is not na_escala
    assert repr(vezes * maior) in exato_de(texto)              # o texto de baixo diz sempre o número dele


def test_sem_a_erosao_os_graficos_dizem_o_que_falta(j, qapp, monkeypatch, tmp_path):
    imitar(monkeypatch)
    analise = _simulada(j, qapp, tmp_path, FOLGADO)
    j.selecionar(analise.id)
    qapp.processEvents()
    for nome in graficos.GRAFICOS:
        assert _graficar(j, qapp, nome) == j.t("ui.graf.cfd.sem_erosao")


@pytest.mark.parametrize("arquivo, desenho, grafico", [(erosao_disco.MAPA, "mapa_erosao", graficos.AO_LONGO), (erosao_disco.TRAJETORIAS, "caminhos", None)])
def test_um_arquivo_que_saiu_do_lugar(j, qapp, monkeypatch, tmp_path, arquivo, desenho, grafico):
    """O desenho e o gráfico que precisam dele dizem o motivo; o resto da tela continua."""
    t = j.t
    imitar(monkeypatch)
    analise = _erodida(j, qapp, tmp_path)
    secao = _secao(j, qapp, t("ui.cfd.sec.erosao"))
    dele = _pasta(j, analise) / erosao_disco.PASTA / arquivo
    dele.write_bytes(b"outra coisa")
    j._esquecer_disco()
    j._mapa = j._caminhos = None
    _desenhar(j, qapp, desenho)
    assert Path(arquivo).name in j.vista_modelo.notas.text() or Path(arquivo).name in j.vista_modelo.titulo.text(), "o motivo com o nome do arquivo"
    if grafico is not None:
        assert arquivo in _graficar(j, qapp, grafico)
    assert _secao(j, qapp, t("ui.cfd.sec.erosao")) == secao


def test_as_mensagens_e_a_janela_nas_tres_linguas(j, qapp, monkeypatch, tmp_path):
    imitar(monkeypatch)
    analise = _erodida(j, qapp, tmp_path)
    for lingua in LINGUAS:
        j.definir_idioma(lingua)
        qapp.processEvents()
        assert not [m.texto for m in j.mensagens.mensagens if "⟦" in m.texto]
        dialogo = _editar(j, qapp, analise, EROSAO)
        t = Tradutor(lingua, j.t.casas)
        assert dialogo.texto_erosao.text() == linhas.do_fim(_registro(j, analise), t)
        assert [dialogo.tabela_pontos.horizontalHeaderItem(k).text() for k in range(10)] == [t(chave) for chave in linhas.COLUNAS_PONTOS]
        dialogo.reject()
