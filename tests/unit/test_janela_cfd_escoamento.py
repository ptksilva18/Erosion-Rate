"""O ESCOAMENTO DO CFD PELA TELA (regra 3): a janela principal real, com as páginas do escoamento e da simulação, o andamento na barra de
estado e na aba Charts, os campos na aba Model, a aba Results e o Properties. O solver é o imitado (tests/solver_imitado.py): anda umas
iterações a cada olhada do programa e grava os arquivos numa pasta de verdade, e a régua lê o que a tela mostra."""
from __future__ import annotations

import time
from dataclasses import replace
from pathlib import Path
from threading import Event

import numpy as np
import pytest
from matplotlib.figure import Figure

from core import analises as an
from core.cfd import caso_disco, cena_campos, convergencia, decomposicao, desenho_campos, monitores, resultado_escoamento
from core.cfd.caso_cfd import CasoCFD
from core.cfd.caso_disco import CONVERGIU, ESGOTOU, PAROU
from core.cfd.caso_escoamento import LAMINAR, CasoEscoamento
from execucao import ambiente, corrida_solver, medir_processos, simular
from gui.graficos import escoamento_cfd as graficos
from gui.main import MainWindow
from gui.tipos import escoamento_cfd as tela
from gui.tipos import linhas_escoamento as linhas
from gui.tipos import linhas_malha
from gui.tipos.escoamento_cfd import CONF_PROCESSOS
from gui.tipos.malha_cfd import CONF_PASTA
from gui.widgets.celulas import TradutorDuplo, exato, exato_de
from gui.widgets.formatacao import texto_motivo, textos_avisos
from gui.widgets.mensagens import AVISO
from idiomas import LINGUAS, Tradutor
from tests import solver_imitado
from tests.malha_casos import GROSSA
from tests.solver_imitado import IMITADA, Andar, imitar
from tests.unit.test_janela_analises import _exatos, _secao
from tests.unit.test_janela_cfd_malha import ENTRADAS, _ate, _cfd, _editar, _esperado, _esperar, _mensagens

ESCOAMENTO, SIMULAR = 6, 7                         # as páginas da janela
CONVERGE = 250                                     # onde a conta de Andar converge (test_execucao_simular.py)
VELOCIDADE = solver_imitado.velocidade
EQUACOES = {nome: como for nome, como in graficos.EQUACOES.items() if nome != "h"}         # a da energia é só de um fluido que se comprime
N_CRITERIOS = len(EQUACOES) + 3
CAMPOS = ("campo_velocidade", "campo_pressao", "campo_secao", "campo_tensao", "campo_pressao_3d", "campo_y_mais")


@pytest.fixture
def principal(janela_principal, monkeypatch):
    """A janela principal com o solver imitado «instalado», que olha o solver sem esperar, e que aceita as perguntas."""
    j = janela_principal
    monkeypatch.setattr(ambiente, "procurar", lambda: [IMITADA])
    monkeypatch.setattr(corrida_solver, "LEITURA", 0.0)
    monkeypatch.setattr(tela, "INTERVALO", 0.05)
    monkeypatch.setattr(MainWindow, "_escolher_destino", lambda self: getattr(self, "destino", None))
    monkeypatch.setattr(MainWindow, "_perguntar_parar", lambda self: True)
    monkeypatch.setattr(MainWindow, "_confirmar_apagar", lambda self, nome: True)
    j.perguntas, j.espera = [], Event()               # com `espera` desligada, o solver imitado fica parado onde está
    j.espera.set()
    monkeypatch.setattr(MainWindow, "_perguntar_apagar_escoamento", lambda self, *o_que: self.perguntas.append(o_que) or True)
    yield j
    j.espera.set()


def _com(**escoamento) -> CasoCFD:
    return replace(ENTRADAS, escoamento=CasoEscoamento(**escoamento))


def _pronta(j, qapp, tmp_path, cfd: CasoCFD = ENTRADAS):
    """Uma análise calculada num projeto que já se sabe onde salvar."""
    analise = _cfd(j, qapp, cfd=cfd)
    j.destino = tmp_path / "obra" / "poço.erate"
    j.destino.parent.mkdir(exist_ok=True)
    return analise


def _simulada(j, qapp, tmp_path, cfd: CasoCFD = ENTRADAS):
    analise = _pronta(j, qapp, tmp_path, cfd)
    assert j.simular_escoamento(analise.id)
    _esperar(j, qapp)
    return analise


def _pasta(j, analise) -> Path:
    return j.caminho.parent / analise.pasta


def _gravado(j, analise) -> caso_disco.EscoamentoGravado:
    gravado = caso_disco.ler_escoamento(_pasta(j, analise))
    assert gravado is not None, f"nenhum escoamento no disco; o Messages diz: {_mensagens(j, analise)}"
    return gravado


def _exibidos(conteudo) -> list[tuple[str, str]]:
    """As linhas de uma tabela pelo valor exato."""
    return [(nome, exato_de(valor) if isinstance(valor, str) else repr(valor)) for nome, valor in conteudo]


def _desenhos(j) -> list[str]:
    caixa = j.vista_modelo.escolha_desenho
    return [caixa.itemData(i) for i in range(caixa.count())]


def _desenhar(j, qapp, nome: str) -> None:
    j.abas_centrais.setCurrentIndex(0)
    caixa = j.vista_modelo.escolha_desenho
    caixa.setCurrentIndex(caixa.findData(nome))
    qapp.processEvents()


def _graficar(j, qapp, nome: str) -> str:
    """O gráfico `nome` da aba Charts, e o texto exato embaixo dele."""
    j.abas_centrais.setCurrentIndex(2)
    caixa = j.graficos.tipo
    assert caixa.findData(nome) >= 0
    caixa.setCurrentIndex(caixa.findData(nome))
    j.graficos.botao.click()
    qapp.processEvents()
    situacao = j.graficos.situacao
    return situacao.toolTip() or situacao.text()


# ---- as entradas ------------------------------------------------------------------------------------------------------------------------
def test_a_pagina_do_escoamento(principal, qapp):
    """O fluido e o modelo na tabela, com as entradas da página; a pressão só entra com a marca dela; e o que se guardou volta."""
    j, t = principal, principal.t
    analise = _cfd(j, qapp)
    dialogo = _editar(j, qapp, analise, ESCOAMENTO)
    dialogo.botao_fluido.click()
    r = _esperado()
    assert _exatos(dialogo.tabela_fluido) == _exibidos(linhas.fluido(r, t)) and dialogo.situacao_fluido.text() == dialogo.situacao.text()
    assert dict(_exatos(dialogo.tabela_fluido))[t("ui.cfd.esc.res.mach")] == t("ui.cfd.esc.res.sem_pressao")
    assert not dialogo.pressao.isEnabled()
    dialogo.marca_pressao.click()
    dialogo.pressao.setValue(12.5)
    dialogo.escolher(dialogo.modelo, "k_omega_sst")
    for nome, valor in (("rugosidade_um", 45.0), ("residuo", 1e-4), ("variacao_pct", 0.2), ("relaxacao_u", 0.8), ("relaxacao_p", 0.5),
                        ("relaxacao_k", 0.6), ("saida_passo_d", 4.0)):
        dialogo.numeros_escoamento[nome].setValue(valor)
    for nome, valor in (("janela", 60), ("iteracoes", 900), ("saida_tentativas", 3)):
        dialogo.inteiros_escoamento[nome].setValue(valor)
    dialogo.botao_fluido.click()
    e = CasoEscoamento("k_omega_sst", 45.0, 12.5, 1e-4, 0.2, 0.8, 0.5, 0.6, 4.0, 60, 900, 3)
    r = _esperado(replace(ENTRADAS, escoamento=e))
    assert _exatos(dialogo.tabela_fluido) == _exibidos(linhas.fluido(r, t)) and r.fluido.mach is not None
    dialogo.accept()
    qapp.processEvents()
    assert analise.entradas["escoamento"] == e.para_dict()
    j.selecionar(analise.id)
    qapp.processEvents()
    assert _secao(j, qapp, t("ui.cfd.sec.fluido")) == _exibidos(linhas.fluido(r, t))
    for nome, valor in linhas.entradas(e, t):
        assert j.propriedades.valor(t("ui.prop.grupo.entradas"), nome) == valor
    dialogo = _editar(j, qapp, analise, ESCOAMENTO)
    assert dialogo.ler() == analise.entradas and dialogo.marca_pressao.isChecked() and dialogo.pressao.isEnabled()
    dialogo.reject()


def test_uma_entrada_recusada_diz_qual(principal, qapp):
    j = principal
    dialogo = _editar(j, qapp, _cfd(j, qapp), ESCOAMENTO)
    dialogo.escolher(dialogo.modelo, LAMINAR)
    dialogo.botao_fluido.click()
    # laminar com Re alto: calcula, com o aviso, e a tabela diz o modelo que vai valer
    r = _esperado(_com(modelo=LAMINAR))
    assert _exatos(dialogo.tabela_fluido) == _exibidos(linhas.fluido(r, j.t)) and r.fluido.avisos
    assert set(textos_avisos(r.fluido.avisos, j.t)) <= set(textos_avisos(r.avisos, j.t))
    dialogo.reject()


# ---- simular ----------------------------------------------------------------------------------------------------------------------------
def test_da_janela_ao_resultado(principal, qapp, monkeypatch, tmp_path):
    j, t = principal, principal.t
    solver = imitar(monkeypatch)
    analise = _pronta(j, qapp, tmp_path)
    dialogo = _editar(j, qapp, analise, SIMULAR)
    assert dialogo.texto_escoamento.text() == t("ui.cfd.sim.nao_simulado") and dialogo.texto_pasta_escoamento.text() == ""
    assert dialogo.texto_recado_simulacao.text() == t("ui.cfd.sim.sem_projeto")
    assert dialogo.botao_simular.text() == t("ui.cfd.sim.simular") and dialogo.botao_simular.isEnabled()
    assert not (dialogo.botao_recomecar.isEnabled() or dialogo.botao_parar_simulacao.isEnabled() or dialogo.botao_pasta_escoamento.isEnabled())
    # Simulate: calcula, pergunta onde salvar, gera a malha e resolve o escoamento, tudo em segundo plano
    dialogo.botao_simular.click()
    assert j.caminho == j.destino and dialogo.botao_parar_simulacao.isEnabled() and not dialogo.botao_simular.isEnabled()
    assert dialogo.texto_escoamento.text() == t("ui.cfd.sim.simulando") and j.texto_trabalho.isVisibleTo(j)
    _esperar(j, qapp)
    pasta, n = _pasta(j, analise), j.processos_cfd(_esperado())
    assert [c[0] for c in solver.chamadas if c[0] in ("blockMesh", "potentialFoam", "simpleFoam")] == ["blockMesh", "potentialFoam", "simpleFoam"]
    assert solver.processos[-2 if n > 1 else -1] == n and j.perguntas == []
    g = _gravado(j, analise)
    assert (g.fim, g.iteracao) == (CONVERGIU, CONVERGE)
    pronta = t("ui.cfd.sim.fim.convergiu", n=CONVERGE, quando=linhas.quando(g), solver="v2606")
    # a página: o resultado, sem mais o que fazer além de recomeçar, com os critérios todos atingidos e o gráfico dos resíduos
    assert dialogo.texto_escoamento.text() == pronta and dialogo.texto_andamento.text() == "" == dialogo.texto_passo.text()
    assert dialogo.texto_recado_simulacao.text() == "\n".join(textos_avisos(resultado_escoamento.avisos(g.numeros), t))
    assert dialogo.texto_pasta_escoamento.text() == t("ui.cfd.gerar.pasta", pasta=str(pasta))
    assert not dialogo.botao_simular.isEnabled() and dialogo.botao_recomecar.isEnabled() and dialogo.botao_pasta_escoamento.isEnabled()
    h = monitores.Leitura(pasta).ler().ate(CONVERGE)
    criterios = linhas.criterios(convergencia.avaliar(h, ENTRADAS.escoamento), ENTRADAS.escoamento, t)
    tabela = dialogo.tabela_criterios
    assert [tuple(exato(tabela.item(i, c)) for c in range(3)) for i in range(tabela.rowCount())] == [
        (f"✓ {nome}", repr(agora), repr(alvo)) for nome, agora, alvo, _ok in criterios] and len(criterios) == N_CRITERIOS
    assert len(dialogo.tela_residuos.figura.axes[0].get_lines()) == len(EQUACOES) + 1
    abertas = []
    dialogo.abrir_url = lambda url: abertas.append(Path(url.toLocalFile())) or False
    dialogo.botao_pasta_escoamento.click()
    assert abertas == [pasta] and dialogo.texto_recado_simulacao.text() == t("ui.cfd.gerar.pasta_nao_abriu", pasta=str(pasta))
    dialogo.accept()
    qapp.processEvents()
    # a aba Results e o Properties
    j.selecionar(analise.id)
    qapp.processEvents()
    secao = _secao(j, qapp, t("ui.cfd.sec.escoamento"))
    assert secao == _exibidos([(t("ui.cfd.disco.situacao_escoamento"), pronta), *linhas.numeros(g.numeros, t),
                               *linhas.convergencia(g.numeros, t),
                               *((t("ui.cfd.num.aviso", n=i), texto) for i, texto in
                                 enumerate(textos_avisos(resultado_escoamento.avisos(g.numeros), TradutorDuplo(t)), start=1))])
    assert dict(secao)[t("ui.cfd.num.queda")] == repr(g.numeros.queda) == repr(100.0 * (1.0 + float(np.exp(-CONVERGE / 15.0))) * _esperado().fluido.rho)
    assert j.propriedades.valor(t("ui.prop.grupo.resultados"), t("ui.cfd.disco.situacao_escoamento")) == pronta
    # o Messages: o começo, a malha, o fim com a pasta, e os avisos do resultado
    nome, malha = j.nome_analise(analise), _esperado().malha
    mensagens = _mensagens(j, analise)
    comeco = mensagens.index(("info", t("ui.log.cfd.simulando", nome=nome, n=malha.n_celulas, processos=n, pasta=str(pasta))))
    assert mensagens[comeco + 1:] == [
        ("info", t("ui.log.cfd.gerada", nome=nome, n=malha.n_celulas, pasta=str(pasta))),
        ("info", t("ui.log.cfd.simulado", nome=nome, fim=pronta, pasta=str(pasta))),
        *(("aviso", texto) for texto in textos_avisos(resultado_escoamento.avisos(g.numeros), t))]
    # salvo, movido com a pasta dos casos e aberto de novo, o resultado continua lá
    assert j.alterado() and j.salvar_projeto()
    (tmp_path / "obra").rename(tmp_path / "mudada")
    j.abrir_arquivo(tmp_path / "mudada" / "poço.erate")
    qapp.processEvents()
    j.selecionar(analise.id)
    j.recalcular_analise()
    qapp.processEvents()
    assert _secao(j, qapp, t("ui.cfd.sec.escoamento")) == secao and "campo_velocidade" in _desenhos(j)


def test_um_monitor_parado_so_vale_com_a_janela_cheia():
    """Nas primeiras iterações os monitores mal andaram, e a tabela não diz que eles já pararam."""
    t, caso = Tradutor("en"), CasoEscoamento()
    variacoes = {monitores.P_ENTRADA: 0.0, monitores.TENSAO: caso.variacao, monitores.VAZAO: 2.0 * caso.variacao}
    for cheia, atingidos in ((False, [True, False, False, False]), (True, [True, True, True, False])):
        conta = convergencia.Convergencia(5, {"p": caso.residuo}, variacoes, cheia, True, False)
        assert [atingido for _nome, _valor, _alvo, atingido in linhas.criterios(conta, caso, t)] == atingidos
    assert linhas.criterios(None, caso, t) == []


def test_o_andamento_na_tela(principal, qapp, monkeypatch, tmp_path):
    """Enquanto o solver roda: os passos, a iteração com o tempo e o que falta, a tabela, a barra de estado e os gráficos da aba Charts."""
    j, t = principal, principal.t
    solver = imitar(monkeypatch, espera=j.espera, andar=Andar(por_olhada=30, residuo=lambda i: 0.02))
    analise = _pronta(j, qapp, tmp_path)
    dialogo = _editar(j, qapp, analise, SIMULAR)
    vistos, da_barra = [], []
    j.servico_cfd.andou.connect(lambda trabalho: (vistos.append(dialogo.texto_passo.text()), da_barra.append(j.texto_trabalho.text())))
    dialogo.botao_simular.click()
    _ate(qapp, lambda: j.andamento is not None and len(j.andamento.historico) >= 120, "o solver não andou")
    j.espera.clear()
    _ate(qapp, lambda: j.andamento is not None and not solver.espera.is_set(), "")
    for _ in range(5):
        qapp.processEvents()
        time.sleep(0.01)
    a = j.andamento
    feita = int(a.historico.iteracao[-1])
    texto = t("ui.cfd.sim.andamento_tempo", i=feita, n=3000, segundos=a.segundos,
              falta=linhas.duracao((3000 - feita) * a.segundos, t))
    dialogo.atualizar_simulacao()
    j._mostrar_trabalho()
    assert dialogo.texto_andamento.text() == texto and dialogo.texto_escoamento.text() == t("ui.cfd.sim.simulando")
    assert j.texto_trabalho.text() == t("ui.cfd.sim.barra", nome=j.nome_analise(analise), andamento=texto)
    passos = [t("ui.cfd.passo." + p) for p in simular.PASSOS]
    assert t("ui.cfd.sim.passo", i=simular.PASSOS.index(simular.RESOLVER) + 1, n=len(passos), passo=t("ui.cfd.passo.resolver")) == dialogo.texto_passo.text()
    assert any(passos[0] in x for x in vistos) and any(passos[0] in x for x in da_barra)
    # nenhum critério de resíduo atingido, e a tabela diz quanto está cada um
    tabela = dialogo.tabela_criterios
    assert tabela.rowCount() == N_CRITERIOS and tabela.item(0, 0).text().startswith("○ ")
    assert float(exato(tabela.item(3, 1))) == 0.02
    dialogo.accept()
    qapp.processEvents()
    # as abas: Results diz que está simulando; Model ainda não tem os campos; Charts acompanha, sem o gráfico do fim
    j.selecionar(analise.id)
    qapp.processEvents()
    assert _secao(j, qapp, t("ui.cfd.sec.escoamento")) == [(t("ui.cfd.disco.situacao_escoamento"), t("ui.cfd.sim.simulando"))]
    assert not set(CAMPOS) & set(_desenhos(j))
    j._andamento_no_grafico(j.servico_cfd.trabalho)
    texto = _graficar(j, qapp, graficos.RESIDUOS)
    assert t("ui.graf.cfd.residuo_linha", nome=t("ui.graf.cfd.eq.p"), valor="0.02").split("0.02")[0] in texto and "0.02" in texto
    antes = len(j.graficos.tela.figura.axes[0].get_lines()[0].get_xdata())
    j.espera.set()
    _ate(qapp, lambda: len(j.graficos.tela.figura.axes[0].get_lines()[0].get_xdata()) > antes, "o gráfico não acompanhou")
    j.botao_parar_trabalho.click()
    assert j.texto_trabalho.text() == t("ui.cfd.sim.barra_parando", nome=j.nome_analise(analise))
    _esperar(j, qapp)
    assert _gravado(j, analise).fim == PAROU and set(CAMPOS) <= set(_desenhos(j))


def test_parar_e_continuar(principal, qapp, monkeypatch, tmp_path):
    j, t = principal, principal.t
    solver = imitar(monkeypatch, andar=Andar(por_olhada=20, residuo=lambda i: 0.02))
    analise = _pronta(j, qapp, tmp_path)
    dialogo = _editar(j, qapp, analise, SIMULAR)
    dialogo.botao_simular.click()
    _ate(qapp, lambda: j.andamento is not None and len(j.andamento.historico) >= 60, "o solver não andou")
    dialogo.botao_parar_simulacao.click()
    assert dialogo.texto_passo.text() == t("ui.cfd.sim.parando")
    _esperar(j, qapp)
    parada = _gravado(j, analise)
    assert parada.fim == PAROU and parada.iteracao >= 60
    assert dialogo.texto_escoamento.text() == t("ui.cfd.sim.fim.parou", n=parada.iteracao, quando=linhas.quando(parada), solver="v2606")
    assert dialogo.botao_simular.text() == t("ui.cfd.sim.continuar") and dialogo.botao_simular.isEnabled() and dialogo.botao_recomecar.isEnabled()
    # Continue: dali, sem malha nova nem pergunta, também com outro número de processos
    solver.andar = Andar()
    dialogo.marca_processos.setChecked(True)
    dialogo.processos.setValue(3)
    antes = len(solver.chamadas)
    dialogo.botao_simular.click()
    _esperar(j, qapp)
    assert [c[0] for c in solver.chamadas[antes:]] == ["decomposePar", "simpleFoam", "reconstructPar"] and solver.processos[-2] == 3
    g = _gravado(j, analise)
    assert g.fim == CONVERGIU and g.iteracao > parada.iteracao and j.perguntas == []
    dialogo.reject()


def test_recomecar_e_gerar_outra_malha_perguntam(principal, qapp, monkeypatch, tmp_path):
    """O que apaga um resultado pergunta antes, com o nome da análise e o que vai embora; não, e nada muda."""
    j, t = principal, principal.t
    solver = imitar(monkeypatch)
    analise = _simulada(j, qapp, tmp_path)
    antes, chamadas = _gravado(j, analise), len(solver.chamadas)
    resposta = [False]
    monkeypatch.setattr(MainWindow, "_perguntar_apagar_escoamento", lambda self, *o_que: self.perguntas.append(o_que) or resposta[0])
    o_que = (j.nome_analise(analise), t("ui.cfd.sim.fim.convergiu", n=CONVERGE, quando=linhas.quando(antes), solver="v2606"))
    dialogo = _editar(j, qapp, analise, SIMULAR)
    dialogo.botao_recomecar.click()
    assert not j.gerar_malha(analise.id)
    assert j.perguntas == [o_que, o_que] and len(solver.chamadas) == chamadas and _gravado(j, analise) == antes
    resposta[0] = True
    dialogo.botao_recomecar.click()
    _esperar(j, qapp)
    assert [c[0] for c in solver.chamadas[chamadas:] if c[0] != "decomposePar"][0] == "potentialFoam", "a malha que já serve fica"
    assert _gravado(j, analise).fim == CONVERGIU
    dialogo.reject()
    assert j.gerar_malha(analise.id)
    _esperar(j, qapp)
    j.selecionar(analise.id)
    j._mostrar_selecao()
    assert _secao(j, qapp, t("ui.cfd.sec.escoamento")) == [(t("ui.cfd.disco.situacao_escoamento"), t("ui.cfd.sim.nao_simulado"))]


def test_outras_entradas_e_outros_criterios(principal, qapp, monkeypatch, tmp_path):
    """Com outra malha ou outro fluido, o resultado do disco é de outras entradas, e os desenhos dele somem; de volta às de antes, vale de
    novo. Com outro critério ele vale, e há o que continuar."""
    j, t = principal, principal.t
    imitar(monkeypatch)
    analise = _simulada(j, qapp, tmp_path)
    g = _gravado(j, analise)

    def mudar(**escoamento):
        analise.entradas = {**analise.entradas, "escoamento": {**CasoEscoamento().para_dict(), **escoamento}}
        j.selecionar(analise.id)
        j.recalcular_analise()
        qapp.processEvents()
        return _secao(j, qapp, t("ui.cfd.sec.escoamento"))
    de_outras = mudar(rugosidade_um=80.0)
    assert de_outras == [(t("ui.cfd.disco.situacao_escoamento"), t("ui.cfd.sim.de_outras", quando=linhas.quando(g), solver="v2606"))]
    assert not set(CAMPOS) & set(_desenhos(j))
    _graficar(j, qapp, graficos.MONITORES)
    assert j.graficos.situacao.text() == t("ui.graf.cfd.sem_escoamento")
    pronta = t("ui.cfd.sim.fim.convergiu", n=CONVERGE, quando=linhas.quando(g), solver="v2606")
    assert mudar()[0][1] == pronta and set(CAMPOS) <= set(_desenhos(j))
    # o gráfico diz o alvo com que ele foi julgado, e não o de agora
    assert mudar(residuo=1.0e-7, relaxacao_u=0.5)[0][1] == pronta
    dialogo = _editar(j, qapp, analise, SIMULAR)
    assert dialogo.botao_simular.text() == t("ui.cfd.sim.continuar") and dialogo.botao_simular.isEnabled()
    assert exato(dialogo.tabela_criterios.item(0, 2)) == repr(1.0e-3)
    dialogo.botao_simular.click()
    _esperar(j, qapp)
    assert _gravado(j, analise).iteracao > CONVERGE and j.perguntas == []
    assert exato(dialogo.tabela_criterios.item(0, 2)) == repr(1.0e-7)
    dialogo.reject()


def test_a_pressao_informada_depois_de_simular(principal, qapp, monkeypatch, tmp_path):
    """A pressão absoluta não muda a simulação de um fluido que não se comprime: o resultado continua a valer. Mas a mudança de densidade que ela diz, e o
    aviso dela, são sempre os da pressão de agora: informada depois, mudada ou tirada."""
    j, t = principal, principal.t
    imitar(monkeypatch)
    analise = _simulada(j, qapp, tmp_path)
    g = _gravado(j, analise)
    assert g.numeros.densidade is None
    menor, maior = g.numeros.pressao
    alfa = j.calculos[analise.id].resultado.fluido.alfa_gas
    assert maior > menor and alfa > 0.0
    rotulo = t("ui.cfd.num.densidade")
    for por_cento in (None, 2.0, 40.0, None):                                      # 40 % passa do que um fluido que não se comprime aguenta
        p_bara = None if por_cento is None else alfa * (maior - menor) / (por_cento / 100.0) / 1.0e5
        analise.entradas = {**analise.entradas, "escoamento": {**CasoEscoamento().para_dict(), "p_bara": p_bara}}
        j.selecionar(analise.id)
        j.recalcular_analise()
        qapp.processEvents()
        ditas = dict(_exibidos(_secao(j, qapp, t("ui.cfd.sec.escoamento"))))
        assert ditas[t("ui.cfd.disco.situacao_escoamento")] == t("ui.cfd.sim.fim.convergiu", n=CONVERGE, quando=linhas.quando(g), solver="v2606")
        assert (rotulo in ditas) == (por_cento is not None) and (por_cento is None or float(ditas[rotulo]) == pytest.approx(por_cento, rel=1e-12))
        avisos = {a.chave for a in j.estado_do_escoamento(analise, j.calculos[analise.id].resultado).gravado.avisos()}
        assert ("aviso.cfd.densidade" in avisos) == (por_cento == 40.0)
    assert _gravado(j, analise) == g                                                # o que está no disco não se mexe


def test_a_malha_que_ja_serve_fica_onde_esta(principal, qapp, monkeypatch, tmp_path):
    """A pasta dos casos escolhida depois só vale para a próxima malha: a simulação que continua fica na da malha que ela usa."""
    j = principal
    solver = imitar(monkeypatch)
    analise = _simulada(j, qapp, tmp_path, _com(iteracoes=100))
    pasta, casos = _pasta(j, analise), tmp_path / "outra pasta"
    casos.mkdir()
    j.configuracoes.setValue(CONF_PASTA, str(casos))
    solver.chamadas.clear()
    assert j.simular_escoamento(analise.id)
    _esperar(j, qapp)
    assert _pasta(j, analise) == pasta and _gravado(j, analise).iteracao == 200
    assert list(casos.iterdir()) == [] and "blockMesh" not in {c[0] for c in solver.chamadas}


def test_o_maximo_de_iteracoes(principal, qapp, monkeypatch, tmp_path):
    j, t = principal, principal.t
    imitar(monkeypatch, andar=Andar(residuo=lambda i: 0.02))
    analise = _simulada(j, qapp, tmp_path, _com(iteracoes=100))
    g = _gravado(j, analise)
    assert (g.fim, g.iteracao) == (ESGOTOU, 100)
    dita, = [m for m in j.mensagens.mensagens if t("ui.cfd.sim.fim.esgotou", n=100, quando=linhas.quando(g), solver="v2606") in m.texto]
    assert dita.gravidade == AVISO
    dialogo = _editar(j, qapp, analise, SIMULAR)
    assert dialogo.texto_escoamento.text() == t("ui.cfd.sim.fim.esgotou", n=100, quando=linhas.quando(g), solver="v2606")
    assert dialogo.botao_simular.text() == t("ui.cfd.sim.continuar")
    dialogo.reject()


# ---- a saída que se alonga ----------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("aberta", [True, False])
def test_a_saida_alongada_vai_a_analise(principal, qapp, monkeypatch, tmp_path, aberta):
    """O comprimento novo entra na análise, com o aviso no Messages; a janela aberta mostra-o."""
    j, t = principal, principal.t
    solver = imitar(monkeypatch, andar=Andar(refluxo=lambda _i: 0.03 if [c[0] for c in solver.chamadas].count("blockMesh") < 2 else 0.0))
    analise = _pronta(j, qapp, tmp_path, replace(ENTRADAS, l_jusante_d=4.0))
    dialogo = _editar(j, qapp, analise, SIMULAR) if aberta else None
    assert j.simular_escoamento(analise.id)
    _esperar(j, qapp)
    assert analise.entradas["l_jusante_d"] == 9.0 and _gravado(j, analise).tentativas[0][0] == pytest.approx(4.0)
    nome = j.nome_analise(analise)
    textos = _mensagens(j, analise)
    assert ("aviso", t("ui.log.cfd.alongada", nome=nome, l=9.0, refluxo=100.0 * _gravado(j, analise).tentativas[0][1])) in textos
    if aberta:
        assert dialogo.caixas["l_jusante_d"].value() == 9.0 and dialogo.marcas["l_jusante_d"].isChecked()
        assert dialogo.texto_escoamento.text().startswith(t("ui.cfd.sim.fim.convergiu", n=_gravado(j, analise).iteracao, quando="|", solver="").split("|")[0])
        dialogo.accept()
        qapp.processEvents()
        assert analise.entradas["l_jusante_d"] == 9.0
    j.selecionar(analise.id)
    qapp.processEvents()
    (antes, refluxo), = _gravado(j, analise).tentativas
    assert _secao(j, qapp, t("ui.cfd.sec.escoamento"))[1] == (exato_de(TradutorDuplo(t)("ui.cfd.num.alongada", l=antes)), repr(100.0 * refluxo))
    assert j.estado(analise) == an.CALCULADA


def test_alongar_o_que_o_usuario_mudou_no_meio(principal, qapp, monkeypatch, tmp_path):
    """Com as entradas mudadas enquanto o solver roda, a análise fica como o usuário a deixou, e o Messages diz com que comprimento a
    simulação acabou."""
    j, t = principal, principal.t
    solver = imitar(monkeypatch, espera=j.espera, andar=Andar(
        por_olhada=10, refluxo=lambda _i: 0.03 if [c[0] for c in solver.chamadas].count("blockMesh") < 2 else 0.0))
    analise = _pronta(j, qapp, tmp_path, replace(ENTRADAS, l_jusante_d=4.0))
    assert j.simular_escoamento(analise.id)
    _ate(qapp, lambda: j.andamento is not None and len(j.andamento.historico) >= 20, "o solver não andou")
    j.espera.clear()
    analise.entradas = {**analise.entradas, "l_jusante_d": 6.0}
    j.selecionar(analise.id)
    j.recalcular_analise()
    j.espera.set()
    _esperar(j, qapp)
    assert analise.entradas["l_jusante_d"] == 6.0
    nome = j.nome_analise(analise)
    assert ("aviso", t("ui.log.cfd.alongada_fora", nome=nome, l=9.0)) in _mensagens(j, analise)
    assert _secao(j, qapp, t("ui.cfd.sec.escoamento"))[0][1] == t("ui.cfd.sim.de_outras", quando=linhas.quando(_gravado(j, analise)), solver="v2606")


# ---- os processos ---------------------------------------------------------------------------------------------------------------------------
def test_o_numero_de_processos(principal, qapp, monkeypatch, tmp_path):
    """Sem escolha, um por núcleo da máquina até onde a malha deixa; escolhido, fica nas configurações do programa, e não no projeto."""
    j, t = principal, principal.t
    solver = imitar(monkeypatch)
    j._nucleos = 6
    analise = _pronta(j, qapp, tmp_path)
    maximo = decomposicao.maximo(_esperado().malha)
    dialogo = _editar(j, qapp, analise, SIMULAR)
    assert dialogo.processos.value() == 6 and not dialogo.processos.isEnabled() and not dialogo.marca_processos.isChecked()
    assert dialogo.texto_maquina.text() == t("ui.cfd.sim.maquina", nucleos=6, maximo=maximo, automatico=6)
    dialogo.marca_processos.click()
    dialogo.processos.setValue(2)
    assert j.configuracoes.value(CONF_PROCESSOS) == "2"
    dialogo.botao_simular.click()
    _esperar(j, qapp)
    assert [n for c, n in zip(solver.chamadas, solver.processos) if c[0] == "simpleFoam"] == [2]
    dialogo.marca_processos.click()
    assert j.configuracoes.value(CONF_PROCESSOS) == "" and dialogo.processos.value() == 6
    dialogo.accept()
    j.salvar_projeto()
    assert "processos" not in j.caminho.read_text("utf-8")
    # abrir a janela mostra o escolhido, e não o troca
    j._escolher_processos(3)
    dialogo = _editar(j, qapp, analise, SIMULAR)
    assert (dialogo.processos.value(), dialogo.marca_processos.isChecked(), j.configuracoes.value(CONF_PROCESSOS)) == (3, True, "3")
    escolhas = []
    dialogo.processos_fn = escolhas.append
    dialogo.mostrar_simulacao(replace(j._situacao_da_simulacao(analise.id), processos=5))
    dialogo.mostrar_simulacao(replace(j._situacao_da_simulacao(analise.id), processos=4, informados=False))
    assert escolhas == [] and dialogo.processos.value() == 4
    dialogo.processos.setValue(2)
    assert escolhas == [None]
    dialogo.reject()
    # mais do que a malha deixa: a falha diz quantos ela deixa
    j._escolher_processos(maximo + 1)
    assert j.simular_escoamento(analise.id, True)
    _esperar(j, qapp)
    assert _mensagens(j, analise)[-1] == ("erro", t("ui.log.cfd.simulacao_falhou", nome=j.nome_analise(analise),
                                                    motivo=t("erro.cfd.processos_demais", n=maximo + 1, maximo=maximo)))


def test_medir_os_processos(principal, qapp, monkeypatch, tmp_path):
    """Sem a malha no disco, o recado diz que ela falta; com ela, a página diz o que mede, o que deu, e o melhor fica escolhido."""
    j, t = principal, principal.t
    imitar(monkeypatch, andar=Andar(por_olhada=1))
    monkeypatch.setattr(medir_processos, "LEITURA", 0.0)
    monkeypatch.setattr(medir_processos, "DURACAO", 0.05)
    j._nucleos = 4
    analise = _pronta(j, qapp, tmp_path)
    dialogo = _editar(j, qapp, analise, SIMULAR)
    dialogo.botao_medir.click()
    assert dialogo.texto_recado_simulacao.text() == t("erro.cfd.medir_sem_malha") and j.servico_cfd.trabalho is None
    assert j.gerar_malha(analise.id)
    _esperar(j, qapp)
    vistos = []
    j.servico_cfd.avisou.connect(lambda _trabalho, _aviso: vistos.append(dialogo.texto_medidas.text()))
    dialogo.botao_medir.click()
    assert dialogo.botao_parar_simulacao.isEnabled() and not dialogo.botao_medir.isEnabled()
    _esperar(j, qapp)
    medidas = j.medidas[analise.id]
    assert [m.processos for m in medidas] == [4, 3, 2, 1] and vistos == [t("ui.cfd.sim.medindo", n=n) for n in (4, 3, 2, 1)]
    melhor = medir_processos.melhor(medidas)
    assert dialogo.texto_medidas.text() == "\n".join([*(t("ui.cfd.sim.medida", n=m.processos, segundos=m.segundos) for m in medidas),
                                                      t("ui.cfd.sim.melhor", n=melhor)])
    assert j.configuracoes.value(CONF_PROCESSOS) == str(melhor) and dialogo.processos.value() == melhor and dialogo.marca_processos.isChecked()
    assert dialogo.botao_simular.isEnabled() and dialogo.texto_escoamento.text() == t("ui.cfd.sim.nao_simulado")
    # parar no meio não escolhe nada
    j._escolher_processos(None)
    monkeypatch.setattr(medir_processos, "DURACAO", 60.0)
    dialogo.botao_medir.click()
    _ate(qapp, lambda: j._medindo == 4, "a medida não começou")
    dialogo.botao_parar_simulacao.click()
    _esperar(j, qapp)
    assert j.configuracoes.value(CONF_PROCESSOS) == "" and "ui.log" not in j.mensagens.mensagens[-1].texto
    dialogo.reject()


# ---- o que dá errado --------------------------------------------------------------------------------------------------------------------------
def test_uma_falha_deixa_o_resultado_de_antes(principal, qapp, monkeypatch, tmp_path):
    j, t = principal, principal.t
    solver = imitar(monkeypatch)
    analise = _simulada(j, qapp, tmp_path)
    antes = _gravado(j, analise)
    solver.andar = Andar(cai_em=CONVERGE + 20)
    analise.entradas = {**analise.entradas, "escoamento": replace(CasoEscoamento(), residuo=1e-8).para_dict()}
    j.selecionar(analise.id)
    j.recalcular_analise()
    dialogo = _editar(j, qapp, analise, SIMULAR)
    dialogo.botao_simular.click()
    _esperar(j, qapp)
    motivo = dialogo.texto_recado_simulacao.text()
    assert "simpleFoam" in motivo and _gravado(j, analise) == antes and dialogo.botao_simular.isEnabled()
    assert _mensagens(j, analise)[-1] == ("erro", t("ui.log.cfd.simulacao_falhou", nome=j.nome_analise(analise), motivo=motivo))
    solver.andar = Andar()
    dialogo.botao_simular.click()
    assert dialogo.texto_recado_simulacao.text() == "", "o motivo de antes não fica na tela com outra simulação"
    _esperar(j, qapp)
    assert _gravado(j, analise).iteracao > antes.iteracao
    ditos = "\n".join(textos_avisos(_gravado(j, analise).avisos(), t))
    assert dialogo.texto_recado_simulacao.text() == ditos != motivo, "nem depois de ela acabar bem"
    dialogo.reject()


def test_os_arquivos_que_sairam_do_lugar(principal, qapp, monkeypatch, tmp_path):
    """Um resultado cujos campos o usuário apagou: o desenho e o gráfico dizem o arquivo, e o programa continua."""
    j = principal
    imitar(monkeypatch)
    analise = _simulada(j, qapp, tmp_path)
    j.selecionar(analise.id)
    qapp.processEvents()
    onde = _pasta(j, analise) / str(CONVERGE)
    (onde / "U").unlink()
    _desenhar(j, qapp, "campo_velocidade")
    assert str(onde) in j.vista_modelo.titulo.text() + j.vista_modelo.notas.text()
    assert str(onde) in _graficar(j, qapp, graficos.AO_LONGO)
    assert "✓" not in _graficar(j, qapp, graficos.RESIDUOS)


@pytest.mark.parametrize("deixa", [True, False])
def test_fechar_o_programa_no_meio(principal, qapp, monkeypatch, tmp_path, deixa):
    """Quem deixa fechar vê a simulação parar com a iteração gravada, e o projeto, com a pasta dela, vai à pergunta de salvar."""
    j = principal
    monkeypatch.setattr(MainWindow, "_perguntar_parar", lambda self: deixa)
    imitar(monkeypatch, andar=Andar(por_olhada=10, residuo=lambda i: 0.02))
    analise = _pronta(j, qapp, tmp_path)
    assert j.simular_escoamento(analise.id)
    _ate(qapp, lambda: j.andamento is not None and len(j.andamento.historico) >= 60, "o solver não andou")
    assert j.close() is deixa and j.isVisible() is not deixa
    if not deixa:
        j.servico_cfd.parar()
    _esperar(j, qapp)
    pasta, = (tmp_path / "obra/poço_cfd").iterdir()
    assert caso_disco.ler_escoamento(pasta).fim == PAROU


def test_trocar_de_projeto_no_meio(principal, qapp, monkeypatch, tmp_path):
    """A simulação acaba no projeto dela: o novo não ganha pasta, mensagem de falha nem andamento."""
    j = principal
    imitar(monkeypatch, espera=j.espera, andar=Andar(por_olhada=20))
    analise = _pronta(j, qapp, tmp_path)
    assert j.simular_escoamento(analise.id)
    _ate(qapp, lambda: j.andamento is not None and len(j.andamento.historico) >= 20, "o solver não andou")
    j.espera.clear()
    j.novo_projeto()
    qapp.processEvents()
    outra = _cfd(j, qapp)
    j.espera.set()
    _esperar(j, qapp)
    assert outra.pasta == "" and j.analise(analise.id) is None
    pasta, = (tmp_path / "obra/poço_cfd").iterdir()
    assert caso_disco.ler_escoamento(pasta).fim == CONVERGIU


# ---- os desenhos e os gráficos ----------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("lingua", LINGUAS)
def test_os_desenhos_dos_campos(principal, qapp, monkeypatch, tmp_path, lingua):
    j = principal
    imitar(monkeypatch)
    analise = _simulada(j, qapp, tmp_path)
    j.definir_idioma(lingua)
    j.selecionar(analise.id)
    qapp.processEvents()
    t, r, vista = Tradutor(lingua, j.t.casas), _esperado(), j.vista_modelo
    campos = resultado_escoamento.ler(_pasta(j, analise), r.malha, CONVERGE, r.fluido.rho)
    assert _desenhos(j)[-len(CAMPOS):] == list(CAMPOS)
    dos_2d = {"campo_velocidade": desenho_campos.desenhar_corte(r, campos, desenho_campos.VELOCIDADE),
              "campo_pressao": desenho_campos.desenhar_corte(r, campos, desenho_campos.PRESSAO),
              "campo_secao": desenho_campos.desenhar_secao(r, campos)}
    dos_3d = {"campo_tensao": cena_campos.TENSAO, "campo_pressao_3d": cena_campos.PRESSAO, "campo_y_mais": cena_campos.Y_MAIS}
    alvo = _secao(j, qapp, t("ui.cfd.sec.alvo"))[0][1]
    for nome in CAMPOS:
        _desenhar(j, qapp, nome)
        legenda = dict(_exatos(vista.legenda))
        assert vista.titulo.text() == t("ui.des.titulo_cfd." + nome, alvo=alvo)
        if nome in dos_2d:
            desenho = dos_2d[nome]
            esperada = {t(x.chave): repr(x.valor) for x in desenho.legenda}
            assert not vista.em_3d() and all(t(chave) in vista.notas.text() for chave in desenho.notas)
            assert vista.botao_exportar.isEnabled()                       # em 3D, só com uma placa que desenhe
        else:
            escala = cena_campos.cena_campo(r, campos, dos_3d[nome]).escala
            esperada = {t(escala.chave + "_minima"): repr(escala.extremos[0]), t(escala.chave + "_maxima"): repr(escala.extremos[1])}
            assert vista.em_3d() and vista.cena3d.escala == escala
        assert esperada.items() <= legenda.items(), nome
        assert "⟦" not in vista.titulo.text() + vista.notas.text() + "".join(legenda)


@pytest.mark.parametrize("lingua", LINGUAS)
def test_os_graficos_do_escoamento(principal, qapp, monkeypatch, tmp_path, lingua):
    j = principal
    imitar(monkeypatch)
    analise = _simulada(j, qapp, tmp_path)
    j.definir_idioma(lingua)
    j.selecionar(analise.id)
    qapp.processEvents()
    t, r = Tradutor(lingua, j.t.casas), _esperado()
    h, rho = monitores.Leitura(_pasta(j, analise)).ler().ate(CONVERGE), r.fluido.rho
    figura = j.graficos.tela.figura
    texto = _graficar(j, qapp, graficos.RESIDUOS)
    linhas_ = {x.get_label(): x for x in figura.axes[0].get_lines()}
    pesados = convergencia.pesados(h)
    assert {t(chave) for chave, _c, _t in EQUACOES.values()} | {t("ui.graf.cfd.alvo_residuo")} == set(linhas_)
    for nome, (chave, _cor, _traco) in EQUACOES.items():
        x, y = linhas_[t(chave)].get_data()
        assert np.array_equal(x, h.iteracao) and np.array_equal(y, pesados[nome])
        assert repr(float(pesados[nome][-convergencia.ULTIMAS:].max())) in texto
    texto = _graficar(j, qapp, graficos.MONITORES)
    assert [np.array_equal(e.get_lines()[0].get_ydata(), v * rho) for e, v in zip(figura.axes, (h.p_entrada, h.tensao))] == [True, True]
    assert repr(float(h.p_entrada[-1] * rho)) in texto and repr(float(h.tensao[-1] * rho)) in texto
    texto = _graficar(j, qapp, graficos.AO_LONGO)
    a = resultado_escoamento.ao_longo(resultado_escoamento.ler(_pasta(j, analise), r.malha, CONVERGE, rho))
    for eixo, valores in zip(figura.axes, (a.pressao, a.tensao)):
        x, y = eixo.get_lines()[0].get_data()
        assert np.array_equal(x, a.s) and np.array_equal(y, valores)
    maior = int(np.argmax(a.tensao))
    assert repr(float(a.tensao[maior])) in texto and repr(float(a.s[maior])) in texto and "⟦" not in texto


def test_o_grafico_escolhido_fica_e_o_que_se_mexe_espera(principal, qapp, monkeypatch, tmp_path):
    """De uma análise de CFD para outra, o gráfico escolhido fica. Com o zoom ligado, o andamento do solver não refaz o gráfico."""
    j, painel = principal, principal.graficos
    imitar(monkeypatch)
    primeira = _simulada(j, qapp, tmp_path)
    outra = _cfd(j, qapp)
    j.selecionar(primeira.id)
    qapp.processEvents()
    _graficar(j, qapp, graficos.MONITORES)
    for analise in (outra, primeira):
        j.selecionar(analise.id)
        qapp.processEvents()
        assert painel.tipo.currentData() == graficos.MONITORES
    desenhos = []
    monkeypatch.setattr(painel, "desenhar", lambda: desenhos.append(1))
    painel.atualizar_cfd(painel.cfd)
    assert len(desenhos) == 1
    painel.tela.barra.zoom()
    painel.atualizar_cfd(painel.cfd)
    assert len(desenhos) == 1
    painel.tela.barra.zoom()
    painel.atualizar_cfd(painel.cfd)
    assert len(desenhos) == 2


def test_um_residuo_zero_deixa_um_vazio_na_linha():
    """Zero não cabe numa escala logarítmica: a linha se interrompe ali, e a escala é a dos outros."""
    n, caso = 6, CasoEscoamento()
    residuo = np.array([1.0, 0.1, 0.0, 1e-3, 0.0, 1e-5])
    h = monitores.Historico(np.arange(1, n + 1), {"p": residuo, "Ux": np.zeros(n)}, np.ones((n, 3)), *(np.ones(n) for _ in range(5)))
    eixos = Figure().add_subplot()
    graficos.residuos(eixos, caso, h, TradutorDuplo(Tradutor("en")))
    p, ux = (linha.get_ydata() for linha in eixos.get_lines()[:2])
    assert np.array_equal(p, np.where(residuo > 0.0, residuo, np.nan), equal_nan=True) and np.isnan(ux).all()
    assert 0.0 < eixos.get_ylim()[0] < 1e-5


def test_outra_simulacao_troca_os_desenhos_e_os_graficos(principal, qapp, monkeypatch, tmp_path):
    """O que a tela leu do disco fica na memória dela, e uma simulação nova na mesma pasta não aparece com os números da anterior."""
    j, t, r = principal, principal.t, _esperado()
    analise, vistos = None, []
    for andar, fator in ((Andar(), 1.0), (Andar(residuo=lambda i: 10.0 ** (-i / 100.0)), 1.5)):
        monkeypatch.setattr(solver_imitado, "velocidade", lambda centros, k=fator, conta=VELOCIDADE: k * conta(centros))
        imitar(monkeypatch, andar=andar)
        analise = analise or _pronta(j, qapp, tmp_path)
        assert j.simular_escoamento(analise.id, do_zero=True)
        _esperar(j, qapp)
        j.selecionar(analise.id)
        qapp.processEvents()
        g = _gravado(j, analise)
        campos = resultado_escoamento.ler(_pasta(j, analise), r.malha, g.iteracao, r.fluido.rho)
        _desenhar(j, qapp, "campo_velocidade")
        desenho = desenho_campos.desenhar_corte(r, campos, desenho_campos.VELOCIDADE)
        assert {t(x.chave): repr(x.valor) for x in desenho.legenda}.items() <= dict(_exatos(j.vista_modelo.legenda)).items()
        _graficar(j, qapp, graficos.MONITORES)
        iteracoes = j.graficos.tela.figura.axes[0].get_lines()[0].get_xdata()
        assert iteracoes[-1] == g.iteracao
        vistos.append((g.iteracao, max(float(u.max()) for u in campos.velocidade)))
    assert vistos[1][0] > vistos[0][0] and vistos[1][1] == pytest.approx(1.5 * vistos[0][1])


def test_sem_y_mais_no_laminar(principal, qapp, monkeypatch, tmp_path):
    j, t = principal, principal.t
    imitar(monkeypatch)
    cfd = replace(_com(modelo=LAMINAR), malha=GROSSA)
    analise = _simulada(j, qapp, tmp_path, cfd)
    j.selecionar(analise.id)
    qapp.processEvents()
    assert "campo_tensao" in _desenhos(j) and "campo_y_mais" not in _desenhos(j)
    nomes = [n for n, _v in _secao(j, qapp, t("ui.cfd.sec.escoamento"))]
    assert t("ui.cfd.num.y_mais", qual=t("ui.cfd.num.media")) not in nomes and t("ui.cfd.num.atrito_tubo") in nomes
    _graficar(j, qapp, graficos.RESIDUOS)
    assert len(j.graficos.tela.figura.axes[0].get_lines()) == 5, "Ux, Uy, Uz, p e o alvo"


@pytest.mark.parametrize("volta", [0.0, 1.0e-12, 0.02])
def test_o_refluxo_nos_resultados(principal, qapp, monkeypatch, tmp_path, volta):
    """A soma das faces da saída nunca dá zero redondo: abaixo do arredondamento dela, a linha diz que não há refluxo."""
    j, t = principal, principal.t
    imitar(monkeypatch, andar=Andar(refluxo=lambda _i: volta))
    analise = _simulada(j, qapp, tmp_path, _com(saida_tentativas=0))
    j.selecionar(analise.id)
    qapp.processEvents()
    lido = _gravado(j, analise).numeros.refluxo
    assert lido == pytest.approx(volta, abs=1e-15)
    esperado = repr(100.0 * lido) if volta == 0.02 else t("ui.cfd.num.sem_refluxo")
    assert dict(_secao(j, qapp, t("ui.cfd.sec.escoamento")))[t("ui.cfd.num.refluxo")] == esperado


def test_sem_o_solver_nesta_maquina(principal, qapp, monkeypatch, tmp_path):
    j, t = principal, principal.t
    imitar(monkeypatch)
    monkeypatch.setattr(ambiente, "procurar", lambda: [])
    analise = _pronta(j, qapp, tmp_path)
    dialogo = _editar(j, qapp, analise, SIMULAR)
    assert dialogo.texto_recado_simulacao.text() == t("erro.cfd.sem_instalacao") and not dialogo.botao_simular.isEnabled()
    assert not dialogo.botao_medir.isEnabled()
    dialogo.reject()
    assert not j.simular_escoamento(analise.id) and texto_motivo(j.falhas_escoamento[analise.id], t) == t("erro.cfd.sem_instalacao")
    assert linhas_malha.FEITO
