"""A MALHA DO CFD PELA TELA (regra 3): a janela principal real, com a análise de CFD aberta pelo menu, as páginas da malha e da geração,
a barra de estado, a aba Results, o Properties, os três desenhos da malha e a janela do ambiente. O solver é o imitado
(tests/solver_imitado.py): a geração grava os arquivos numa pasta de verdade, em segundo plano, e a régua lê o que a tela mostra."""
from __future__ import annotations

import time
from dataclasses import replace
from pathlib import Path
from threading import Event

import pytest
from PyQt6.QtCore import QUrl
from PyQt6.QtWidgets import QFormLayout, QGroupBox

from core import analises as an
from core.cfd import caso_disco, dominio
from core.cfd.caso_cfd import CasoCFD
from core.cfd.caso_malha import CasoMalha
from core.cfd.cena_malha import cena_malha
from core.cfd.desenho_malha import desenhar_secao
from core.cfd.desenho_malha_corte import desenhar_corte
from core.dnv import executor
from core.dnv.caso import Caso
from execucao import ambiente, gerar_malha, processadores, prova
from execucao.ambiente import Instalacao
from execucao.erros import ErroExecucao
from gui.main import MainWindow
from gui.tipos import linhas_malha
from gui.tipos.malha_cfd import CONF_INSTALACAO, CONF_PASTA
from gui.widgets.formatacao import texto_motivo
from gui.widgets.propriedades import LETRAS_NOME
from idiomas import LINGUAS, Tradutor
from tests.malha_casos import GROSSA, caso
from tests.solver_imitado import IMITADA, imitar
from tests.unit.test_janela_analises import _abrir, _erosao, _exatos, _secao

CURVA = Caso(componente="curva", d=0.15, v_ls=2.0, v_gs=12.0, rho_g=100.0, unidade_areia="ton_ano", carga_areia=5.0)
ENTRADAS = CasoCFD(malha=GROSSA, l_montante_d=8.0)
MALHA, GERAR = 2, 3                                # as páginas da janela


@pytest.fixture
def solver(monkeypatch):
    """O solver imitado, o único «instalado» na máquina."""
    monkeypatch.setattr(ambiente, "procurar", lambda: [IMITADA])
    return imitar(monkeypatch)


@pytest.fixture
def principal(janela_principal, monkeypatch):
    """A janela que pergunta onde salvar, com a resposta pronta em `destino`, e que aceita as perguntas."""
    j = janela_principal
    monkeypatch.setattr(MainWindow, "_escolher_destino", lambda self: getattr(self, "destino", None))
    monkeypatch.setattr(MainWindow, "_perguntar_parar", lambda self: True)
    monkeypatch.setattr(MainWindow, "_confirmar_apagar", lambda self, nome: True)
    return j


def _esperado(cfd: CasoCFD = ENTRADAS, caso: Caso = CURVA) -> dominio.ResultadoCFD:
    return dominio.calcular(cfd, caso, executor.calcular(caso))


def _cfd(j, qapp, caso: Caso = CURVA, cfd: CasoCFD = ENTRADAS):
    """A análise guardada, já calculada, sobre uma de erosão."""
    base = _erosao(j, qapp, caso)
    dialogo = _abrir(j, qapp, an.TIPO_CFD)
    dialogo.base.setCurrentIndex(dialogo.base.findData(base.id))
    dialogo.preencher(cfd.para_dict())
    dialogo.botao_calcular.click()
    dialogo.accept()
    qapp.processEvents()
    return j.analise(dialogo.id_analise)


def _editar(j, qapp, analise, pagina: int = GERAR):
    j.selecionar(analise.id)
    j.editar_analise()
    qapp.processEvents()
    dialogo = j.dialogo_aberto
    dialogo.abas.setCurrentIndex(pagina)
    qapp.processEvents()
    return dialogo


def _ate(qapp, condicao, o_que: str) -> None:
    limite = time.monotonic() + 60.0
    while not condicao():
        assert time.monotonic() < limite, o_que
        qapp.processEvents()
        time.sleep(0.002)
    qapp.processEvents()


def _esperar(j, qapp) -> None:
    _ate(qapp, lambda: j.servico_cfd.trabalho is None, "a geração não acabou")


def _mensagens(j, analise) -> list[tuple[str, str]]:
    return [(m.gravidade, m.texto) for m in j.mensagens.mensagens if m.id_origem == analise.id]


def _gerada(j, qapp, tmp_path):
    """Uma análise com a malha no disco, num projeto salvo."""
    analise = _cfd(j, qapp)
    j.destino = tmp_path / "obra" / "poço.erate"
    j.destino.parent.mkdir(exist_ok=True)
    assert j.salvar_projeto_como() and j.gerar_malha(analise.id)
    _esperar(j, qapp)
    return analise


# ---- as entradas --------------------------------------------------------------------------------------------------------------------
def test_o_y_mais_dos_dois_lados_de_uma_reducao():
    """A tabela dá o y⁺ pedido, o do tubo mais largo, e o do lugar mais estreito; num tubo de um diâmetro só, um."""
    t = Tradutor("en")
    linhas = dict(linhas_malha.prevista(caso("reducao"), t))
    assert linhas[t("ui.cfd.malha.res.y_mais")] == 200.0
    assert linhas[t("ui.cfd.malha.res.y_mais_estreito")] == caso("reducao").malha.celula.y_mais_no_estreito > 300.0
    assert t("ui.cfd.malha.res.y_mais_estreito") not in dict(linhas_malha.prevista(caso("curva"), t))


def test_a_pagina_da_malha(principal, qapp, solver):
    """O que a malha vai ter, na tabela, com as entradas da página; e cada marca «informado» troca uma escolha do programa."""
    j, t = principal, principal.t
    analise = _cfd(j, qapp)
    dialogo = _editar(j, qapp, analise, MALHA)
    dialogo.botao_prever.click()
    qapp.processEvents()
    assert _exatos(dialogo.tabela_malha) == [(n, v if isinstance(v, str) else repr(v))
                                             for n, v in linhas_malha.prevista(_esperado(), t)]
    assert dialogo.situacao_malha.text() == dialogo.situacao.text()
    assert not dialogo.h1.isEnabled() and dialogo.y_mais.isEnabled() and not dialogo.camadas.isEnabled()
    dialogo.marca_h1.click()
    dialogo.h1.setValue(500.0)
    dialogo.marca_camadas.click()
    dialogo.camadas.setValue(9)
    dialogo.crescimento.setValue(1.25)
    for (nome, caixa), valor in zip(dialogo.tamanhos.items(), (0.09, 0.8, 0.14, 0.3)):
        caixa.setValue(valor)
    assert dialogo.h1.isEnabled() and not dialogo.y_mais.isEnabled()
    dialogo.botao_prever.click()
    malha = CasoMalha(y_mais=GROSSA.y_mais, h1_um=500.0, crescimento=1.25, camadas=9, tamanho_alvo_d=0.09, margem_d=0.8,
                      tamanho_componentes_d=0.14, tamanho_tubo_d=0.3)
    r = _esperado(CasoCFD(malha=malha, l_montante_d=8.0))
    assert r.malha.secao.n_camadas == 9 and r.malha.celula.h1 == pytest.approx(5e-4)
    assert _exatos(dialogo.tabela_malha) == [(n, v if isinstance(v, str) else repr(v)) for n, v in linhas_malha.prevista(r, t)]
    dialogo.accept()
    qapp.processEvents()
    assert analise.entradas["malha"] == malha.para_dict()
    # aberta de novo, as páginas mostram o que foi guardado
    dialogo = _editar(j, qapp, analise, MALHA)
    assert dialogo.ler() == analise.entradas and dialogo.marca_h1.isChecked() and dialogo.camadas.value() == 9
    dialogo.reject()


def test_um_dominio_sem_malha_diz_o_motivo(principal, qapp, solver):
    """A sonda: a análise calcula, a página da malha diz por que não há malha, e a geração não começa."""
    j, t = principal, principal.t
    sonda = Caso(componente="sonda", d=0.15, v_ls=2.0, v_gs=12.0, rho_g=100.0, alfa_sonda=45.0)
    analise = _cfd(j, qapp, sonda)
    motivo = texto_motivo(_esperado(caso=sonda).sem_malha, t)
    assert j.estado(analise) == an.CALCULADA and motivo
    assert _secao(j, qapp, t("ui.cfd.sec.malha")) == [(t("ui.cfd.malha.sem_malha"), motivo)]
    dialogo = _editar(j, qapp, analise)
    assert dialogo.texto_malha.text() == motivo
    dialogo.botao_gerar.click()
    qapp.processEvents()
    assert motivo in dialogo.texto_recado.text() and j.servico_cfd.trabalho is None and solver.chamadas == []
    assert not j.gerar_malha(analise.id)
    dialogo.reject()


# ---- gerar ---------------------------------------------------------------------------------------------------------------------------
def test_da_janela_ao_disco(principal, qapp, solver, tmp_path):
    j, t = principal, principal.t
    analise = _cfd(j, qapp)
    j.destino = tmp_path / "obra" / "poço.erate"
    j.destino.parent.mkdir()
    dialogo = _editar(j, qapp, analise)
    assert dialogo.texto_solver.text() == t("ui.cfd.amb.usada", versao="v2606", pasta=str(IMITADA.raiz))
    assert dialogo.texto_malha.text() == t("ui.cfd.disco.nao_gerada") and dialogo.texto_pasta.text() == ""
    assert dialogo.texto_recado.text() == t("ui.cfd.gerar.sem_projeto")
    assert dialogo.botao_gerar.isEnabled() and not dialogo.botao_parar.isEnabled() and not dialogo.botao_pasta.isEnabled()
    # Generate: calcula, pergunta onde salvar o projeto, e a malha sai em segundo plano
    dialogo.botao_gerar.click()
    assert j.caminho == j.destino and j.servico_cfd.trabalho is not None and dialogo.botao_parar.isEnabled()
    assert not dialogo.botao_gerar.isEnabled() and j.texto_trabalho.isVisibleTo(j) and j.botao_parar_trabalho.isVisibleTo(j)
    _esperar(j, qapp)
    assert not j.texto_trabalho.isVisibleTo(j) and not j.botao_parar_trabalho.isVisibleTo(j)
    casos = tmp_path / "obra" / "poço_cfd"
    pasta, = casos.iterdir()
    assert pasta.name.endswith("_" + analise.id[:8]) and analise.pasta == f"poço_cfd/{pasta.name}"
    malha = _esperado().malha
    gravada = caso_disco.ler_registro(pasta)
    assert gravada.impressao == malha.impressao()
    # a página: pronta, com os passos todos feitos e a pasta que se abre
    pronta = t("ui.cfd.disco.atual", quando=linhas_malha.quando(gravada), solver="v2606")
    assert dialogo.texto_malha.text() == pronta and dialogo.texto_recado.text() == ""
    assert dialogo.texto_pasta.text() == t("ui.cfd.gerar.pasta", pasta=str(pasta))
    assert dialogo.texto_passos.text().count(linhas_malha.FEITO) == len(gerar_malha.PASSOS)
    abertas: list[QUrl] = []
    dialogo.abrir_url = lambda url: abertas.append(url) or True
    dialogo.botao_pasta.click()
    assert [Path(u.toLocalFile()) for u in abertas] == [pasta]
    dialogo.accept()
    qapp.processEvents()
    # a aba Results e o Properties: a prevista e a do disco, com o que o verificador mediu
    j.selecionar(analise.id)
    qapp.processEvents()
    no_disco = _secao(j, qapp, t("ui.cfd.sec.malha_disco"))
    assert no_disco[:2] == [(t("ui.cfd.disco.situacao"), pronta), (t("ui.cfd.disco.pasta"), str(pasta))]
    assert no_disco[2:] == [(n, v if isinstance(v, str) else repr(v)) for n, v in linhas_malha.medidas(gravada, t)]
    resultados = t("ui.prop.grupo.resultados")
    assert j.propriedades.valor(resultados, t("ui.cfd.disco.situacao")) == pronta
    assert j.propriedades.valor(resultados, t("ui.cfd.malha.res.celulas")) == str(malha.n_celulas)
    nome = j.nome_analise(analise)
    assert _mensagens(j, analise)[-2:] == [
        ("info", t("ui.log.cfd.gerando", nome=nome, n=malha.n_celulas, pasta=str(pasta))),
        ("info", t("ui.log.cfd.gerada", nome=nome, n=malha.n_celulas, pasta=str(pasta)))]
    # salvo, fechado e aberto de novo, o projeto acha a malha, também noutro lugar com a pasta dos casos junto
    assert j.alterado() and j.salvar_projeto() and not j.alterado()
    mudada = tmp_path / "mudada"
    (tmp_path / "obra").rename(mudada)
    j.abrir_arquivo(mudada / "poço.erate")
    qapp.processEvents()
    lida = j.analise(analise.id)
    j.selecionar(lida.id)
    j.recalcular_analise()
    qapp.processEvents()
    assert _secao(j, qapp, t("ui.cfd.sec.malha_disco"))[:2] == [
        (t("ui.cfd.disco.situacao"), pronta), (t("ui.cfd.disco.pasta"), str(mudada / "poço_cfd" / pasta.name))]


def test_desistir_de_salvar_desiste_da_malha(principal, qapp, solver):
    j = principal
    analise = _cfd(j, qapp)
    assert not j.gerar_malha(analise.id) and j.servico_cfd.trabalho is None and solver.chamadas == [] and analise.pasta == ""


def test_outras_entradas_e_gerar_de_novo(principal, qapp, solver, tmp_path):
    """A malha do disco continua lá, e a tela diz que ela é de outras entradas; gerada de novo, toma o lugar."""
    j, t = principal, principal.t
    analise = _gerada(j, qapp, tmp_path)
    pasta = tmp_path / "obra" / analise.pasta
    antes = caso_disco.ler_registro(pasta)
    analise.entradas["malha"]["y_mais"] = 150.0
    j.selecionar(analise.id)
    j.recalcular_analise()
    qapp.processEvents()
    situacao = _secao(j, qapp, t("ui.cfd.sec.malha_disco"))[0][1]
    assert situacao == t("ui.cfd.disco.de_outras", quando=linhas_malha.quando(antes), solver="v2606")
    assert j.gerar_malha(analise.id)
    _esperar(j, qapp)
    depois = caso_disco.ler_registro(pasta)
    assert depois.impressao != antes.impressao and [p.name for p in pasta.parent.iterdir()] == [pasta.name]
    assert _secao(j, qapp, t("ui.cfd.sec.malha_disco"))[0][1] == t("ui.cfd.disco.atual", quando=linhas_malha.quando(depois),
                                                                   solver="v2606")
    # a pasta apagada por fora
    for arquivo in sorted(pasta.rglob("*"), reverse=True):
        arquivo.rmdir() if arquivo.is_dir() else arquivo.unlink()
    pasta.rmdir()
    j.selecionar(analise.id)
    j._mostrar_selecao()
    assert _secao(j, qapp, t("ui.cfd.sec.malha_disco"))[0][1] == t("ui.cfd.disco.sumiu")


def test_parar_e_o_ocupado(principal, qapp, monkeypatch, tmp_path):
    """Com uma malha no meio, a barra diz o passo, outra não começa, e Stop deixa tudo como estava."""
    j, t = principal, principal.t
    monkeypatch.setattr(ambiente, "procurar", lambda: [IMITADA])
    espera = Event()
    imitar(monkeypatch, espera=espera)
    analise, outra = _cfd(j, qapp), _cfd(j, qapp)
    j.destino = tmp_path / "p.erate"
    dialogo = _editar(j, qapp, analise)
    dialogo.botao_gerar.click()
    _ate(qapp, lambda: j.servico_cfd.trabalho.passo == gerar_malha.BLOCOS, "o gerador não começou")
    passo = t("ui.cfd.passo.blocos")
    assert j.texto_trabalho.text() == t("ui.cfd.gerar.barra", nome=j.nome_analise(analise), i=2, n=5, passo=passo)
    assert dialogo.texto_passos.text().splitlines()[:3] == [
        f"✓ 1. {t('ui.cfd.passo.escrever')}", f"▶ 2. {passo}", f"○ 3. {t('ui.cfd.passo.pontos')}"]
    dialogo.accept()                                                    # fechar a janela não para a geração
    qapp.processEvents()
    assert j.servico_cfd.trabalho is not None and not j.gerar_malha(outra.id)
    dialogo = _editar(j, qapp, outra)
    assert dialogo.texto_recado.text() == t("ui.cfd.gerar.ocupado", nome=j.nome_analise(analise))
    assert not dialogo.botao_gerar.isEnabled() and not dialogo.botao_parar.isEnabled()
    dialogo.reject()
    dialogo = _editar(j, qapp, analise)
    assert dialogo.botao_parar.isEnabled() and dialogo.geracao.passo == gerar_malha.BLOCOS
    dialogo.botao_parar.click()
    _esperar(j, qapp)
    assert dialogo.botao_gerar.isEnabled() and not dialogo.botao_parar.isEnabled()
    assert dialogo.texto_malha.text() == t("ui.cfd.disco.nao_gerada") and analise.pasta == ""
    assert _mensagens(j, analise)[-1] == ("info", t("ui.log.cfd.parada", nome=j.nome_analise(analise)))
    assert not list((tmp_path / "p_cfd").iterdir())
    dialogo.reject()


def test_a_falha_na_tela(principal, qapp, monkeypatch, tmp_path):
    """O motivo vai ao Messages e à página, e sai dela quando a geração seguinte dá certo."""
    j = principal
    monkeypatch.setattr(ambiente, "procurar", lambda: [IMITADA])
    imitar(monkeypatch, falha="blockMesh")
    analise = _cfd(j, qapp)
    j.destino = tmp_path / "p.erate"
    dialogo = _editar(j, qapp, analise)
    dialogo.botao_gerar.click()
    _esperar(j, qapp)
    gravidade, texto = _mensagens(j, analise)[-1]
    assert gravidade == "erro" and "blockMesh" in texto and "o fim do log" in texto
    assert dialogo.texto_recado.text() in texto and dialogo.botao_gerar.isEnabled() and analise.pasta == ""
    imitar(monkeypatch)
    dialogo.botao_gerar.click()
    _esperar(j, qapp)
    assert dialogo.texto_recado.text() == "" and analise.pasta
    dialogo.reject()


def test_sem_o_solver_nesta_maquina(principal, qapp, monkeypatch, tmp_path):
    j, t = principal, principal.t
    monkeypatch.setattr(ambiente, "procurar", lambda: [])
    analise = _cfd(j, qapp)
    j.destino = tmp_path / "p.erate"
    dialogo = _editar(j, qapp, analise)
    assert dialogo.texto_solver.text() == t("erro.cfd.sem_instalacao") and not dialogo.botao_gerar.isEnabled()
    dialogo.reject()
    assert not j.gerar_malha(analise.id) and _mensagens(j, analise)[-1][0] == "erro"
    # os desenhos e a malha prevista não precisam dele
    assert _secao(j, qapp, t("ui.cfd.sec.malha"))[0] == (t("ui.cfd.malha.res.celulas"), str(_esperado().malha.n_celulas))


def test_outra_versao_do_solver_avisa(principal, qapp, monkeypatch, tmp_path):
    j, t = principal, principal.t
    monkeypatch.setattr(ambiente, "procurar", lambda: [replace(IMITADA, versao=2512)])
    imitar(monkeypatch)
    analise = _gerada(j, qapp, tmp_path)
    assert ("aviso", t("ui.log.cfd.outra_versao", versao="v2512", provada="v2606")) in _mensagens(j, analise)
    assert caso_disco.ler_registro(tmp_path / "obra" / analise.pasta).solver == "v2512"


# ---- o projeto que muda por cima -----------------------------------------------------------------------------------------------------
def test_salvar_noutro_lugar_leva_o_caminho(principal, qapp, solver, tmp_path, monkeypatch):
    j = principal
    analise = _gerada(j, qapp, tmp_path)
    pasta, relativa = tmp_path / "obra" / analise.pasta, analise.pasta
    j.destino = tmp_path / "outra" / "copia.erate"
    monkeypatch.setattr(MainWindow, "_gravar", lambda self, caminho: False)
    assert not j.salvar_projeto_como() and analise.pasta == relativa             # não gravou: nada muda
    monkeypatch.undo()
    monkeypatch.setattr(MainWindow, "_escolher_destino", lambda self: self.destino)
    j.destino.parent.mkdir()
    assert j.salvar_projeto_como() and analise.pasta == str(pasta)
    j.destino = tmp_path / "obra" / "de volta.erate"
    assert j.salvar_projeto_como() and analise.pasta == relativa


def test_trocar_de_projeto_no_meio(principal, qapp, monkeypatch, tmp_path):
    """A malha acaba e se diz no Messages, mas o projeto aberto agora não é o dela: é uma cópia, com as mesmas análises, noutro
    arquivo."""
    j = principal
    monkeypatch.setattr(ambiente, "procurar", lambda: [IMITADA])
    espera = Event()
    imitar(monkeypatch, espera=espera)
    analise = _cfd(j, qapp)
    j.destino = tmp_path / "p.erate"
    assert j.gerar_malha(analise.id)
    copia = tmp_path / "copia.erate"
    copia.write_bytes(j.caminho.read_bytes())
    j.abrir_arquivo(copia)
    espera.set()
    _esperar(j, qapp)
    assert analise.pasta == "" == j.analise(analise.id).pasta and not j.alterado()
    assert [p.name for p in tmp_path.glob("p_cfd/*")]
    # aberto de novo, o projeto acha a malha no lugar em que ela ficaria
    j.abrir_arquivo(tmp_path / "p.erate")
    j.selecionar(analise.id)
    j.recalcular_analise()
    qapp.processEvents()
    assert _secao(j, qapp, j.t("ui.cfd.sec.malha_disco"))[1][0] == j.t("ui.cfd.disco.pasta")


def test_a_falha_e_do_projeto_dela(principal, qapp, monkeypatch, tmp_path):
    """Uma cópia do projeto tem as mesmas análises: a falha de um não aparece na janela do outro, nem a que veio antes da troca
    nem a que chega depois dela. O Messages diz as duas."""
    j = principal
    monkeypatch.setattr(ambiente, "procurar", lambda: [IMITADA])
    analise = _cfd(j, qapp)
    j.destino = tmp_path / "p.erate"
    imitar(monkeypatch, falha="blockMesh")
    assert j.gerar_malha(analise.id)
    _esperar(j, qapp)
    copia = tmp_path / "copia.erate"
    copia.write_bytes(j.caminho.read_bytes())

    def recado() -> str:
        dialogo = _editar(j, qapp, j.analise(analise.id))
        dito = dialogo.texto_recado.text()
        dialogo.reject()
        return dito

    assert "blockMesh" in recado()
    j.abrir_arquivo(copia)
    assert recado() == ""
    espera = Event()
    imitar(monkeypatch, falha="blockMesh", espera=espera)
    j.selecionar(analise.id)
    j.recalcular_analise()
    assert j.gerar_malha(analise.id)
    j.abrir_arquivo(tmp_path / "p.erate")
    espera.set()
    _esperar(j, qapp)
    assert recado() == ""
    assert [g for g, _texto in _mensagens(j, analise)].count("erro") == 2


def test_apagar_e_duplicar_a_analise(principal, qapp, solver, tmp_path):
    j, t = principal, principal.t
    analise = _gerada(j, qapp, tmp_path)
    pasta, nome = tmp_path / "obra" / analise.pasta, j.nome_analise(analise)
    j.selecionar(analise.id)
    j.duplicar_analise()
    copia = next(a for a in j.projeto.analises if a.tipo == an.TIPO_CFD and a.id != analise.id)
    assert copia.pasta == "" and copia.entradas == analise.entradas
    j.selecionar(analise.id)
    j.apagar_analise()
    assert j.analise(analise.id) is None and pasta.is_dir()
    assert ("info", t("ui.log.cfd.pasta_fica", nome=nome, pasta=str(pasta))) in [(m.gravidade, m.texto) for m in j.mensagens.mensagens]


@pytest.mark.parametrize("deixa", [False, True])
def test_fechar_o_programa_no_meio(principal, qapp, monkeypatch, tmp_path, deixa):
    j = principal
    monkeypatch.setattr(ambiente, "procurar", lambda: [IMITADA])
    monkeypatch.setattr(MainWindow, "_perguntar_parar", lambda self: deixa)
    imitar(monkeypatch, espera=Event())
    analise = _cfd(j, qapp)
    j.destino = tmp_path / "p.erate"
    assert j.gerar_malha(analise.id)
    assert j.close() is deixa and j.isVisible() is not deixa
    if deixa:
        assert not j.servico_cfd._linha.is_alive() and not list((tmp_path / "p_cfd").iterdir())
    else:
        j.servico_cfd.parar()
    _esperar(j, qapp)


# ---- os desenhos -----------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("lingua", LINGUAS)
def test_os_tres_desenhos_da_malha(principal, qapp, solver, lingua):
    j = principal
    _cfd(j, qapp)
    j.definir_idioma(lingua)
    qapp.processEvents()
    t, r, vista = Tradutor(lingua, j.t.casas), _esperado(), j.vista_modelo
    j.abas_centrais.setCurrentIndex(0)
    for nome, desenho in (("malha_corte", desenhar_corte(r)), ("malha_secao", desenhar_secao(r)), ("malha_3d", desenhar_secao(r))):
        vista.escolha_desenho.setCurrentIndex(vista.escolha_desenho.findData(nome))
        qapp.processEvents()
        linhas = dict(_exatos(vista.legenda))
        for item in desenho.legenda:
            valor = item.valor if isinstance(item.valor, str) else repr(item.valor)
            assert linhas[t(item.chave)] == valor, (nome, item.chave)
        assert "⟦" not in vista.titulo.text() + vista.notas.text() + "".join(linhas)
        if nome == "malha_3d":
            esperada = cena_malha(r)
            assert vista.em_3d() and [len(g.faces) for g in vista.cena3d.grades] == [len(g.faces) for g in esperada.grades]
            assert vista.cena3d.foco == esperada.foco
        else:
            assert all(t(chave) in vista.notas.text() for chave in desenho.notas) and not vista.em_3d()


def test_os_nomes_compridos_do_properties_quebram(principal, qapp, solver):
    """Nas três línguas, nenhum nome passa da coluna, e os valores ficam dentro do painel na largura em que ele nasce."""
    j = principal
    analise = _cfd(j, qapp)
    for lingua in LINGUAS:
        j.definir_idioma(lingua)
        j.selecionar(analise.id)
        qapp.processEvents()
        painel = j.propriedades
        largura = LETRAS_NOME * painel.fontMetrics().averageCharWidth()
        for moldura in painel.findChildren(QGroupBox):
            form = moldura.layout()
            for i in range(form.rowCount()):
                nome = form.itemAt(i, QFormLayout.ItemRole.LabelRole)
                if nome is not None and nome.widget() is not None:
                    assert nome.widget().width() <= largura, (lingua, nome.widget().text())


# ---- o ambiente ------------------------------------------------------------------------------------------------------------------------
def _ambiente(j, qapp):
    j.acao_ambiente_cfd.trigger()
    qapp.processEvents()
    return j.janela_ambiente


def test_a_janela_do_ambiente(principal, qapp, solver, tmp_path, monkeypatch):
    """A lista, a pasta apontada que não serve, a pasta dos casos, e o que fica gravado nas configurações."""
    j, t = principal, principal.t
    janela = _ambiente(j, qapp)
    assert [janela.lista.itemText(i) for i in range(janela.lista.count())] == [
        t("ui.cfd.amb.automatica", versao="v2606"), f"v2606 · {IMITADA.raiz}"]
    assert janela.instalacao() is IMITADA and janela.instalacao_escolhida() == ""
    assert t("ui.cfd.amb.provada", versao="v2606") in janela.texto_instalacao.text()
    assert janela.texto_pasta.text() == t("ui.cfd.amb.ao_lado") and not janela.botao_pasta.isEnabled()
    # uma pasta que não é uma instalação: o motivo, e a escolha de antes fica
    monkeypatch.setattr(janela, "_perguntar_pasta", lambda titulo, inicial: str(tmp_path))
    janela.botao_escolher.click()
    assert janela.texto_instalacao.text() == texto_motivo(ErroExecucao("erro.cfd.sem_instalacao_em", pasta=str(tmp_path)), t)
    assert janela.instalacao_escolhida() == ""
    # a pasta dos casos: a marca sem pasta não passa pelo OK; com uma, o espaço livre à vista
    janela.outra_pasta.setChecked(True)
    assert janela.recusa() == t("ui.cfd.amb.sem_pasta") == janela.texto_pasta.text()
    janela.botao_pasta.click()
    assert str(tmp_path) in janela.texto_pasta.text() and "GB" in janela.texto_pasta.text() and janela.recusa() == ""
    janela.lista.setCurrentIndex(1)
    janela.accept()
    qapp.processEvents()
    assert j.configuracoes.value(CONF_INSTALACAO) == str(IMITADA.raiz) and j.configuracoes.value(CONF_PASTA) == str(tmp_path)
    # a que foi escolhida não existe nesta máquina: a janela e a página da geração dizem isso
    janela = _ambiente(j, qapp)
    assert janela.instalacao_escolhida() == str(IMITADA.raiz) and janela.outra_pasta.isChecked()
    janela.reject()
    with pytest.raises(ErroExecucao):
        j.instalacao_cfd()
    j.configuracoes.setValue(CONF_INSTALACAO, "")
    # os casos vão para a pasta escolhida, e o projeto guarda o caminho inteiro
    casos = tmp_path / "simulações"
    casos.mkdir()
    j.configuracoes.setValue(CONF_PASTA, str(casos))
    analise = _gerada(j, qapp, tmp_path)
    assert Path(analise.pasta).parent == casos / "poço_cfd" and caso_disco.ler_registro(Path(analise.pasta)) is not None


def test_a_escolhida_que_sumiu(principal, qapp, solver, tmp_path):
    j, t = principal, principal.t
    j.configuracoes.setValue(CONF_PASTA, str(tmp_path / "sumiu"))
    j.configuracoes.setValue(CONF_INSTALACAO, str(tmp_path / "tambem"))
    janela = _ambiente(j, qapp)
    assert str(tmp_path / "sumiu") in janela.recusa() and t("ui.cfd.amb.sumiu") in janela.lista.currentText()
    assert not janela.botao_testar.isEnabled()
    janela.accept()                                       # o OK recusa, e a janela fica
    assert janela.isVisible()
    janela.reject()


def test_testar_o_solver(principal, qapp, monkeypatch):
    j, t = principal, principal.t
    monkeypatch.setattr(ambiente, "procurar", lambda: [IMITADA])
    espera = Event()
    imitar(monkeypatch, espera=espera)
    janela = _ambiente(j, qapp)
    janela.botao_testar.click()
    assert janela.texto_teste.text() == t("ui.cfd.amb.testando") and not janela.botao_testar.isEnabled()
    janela.botao_parar.click()
    _esperar(j, qapp)
    assert janela.texto_teste.text() == t("ui.cfd.amb.parou") and janela.botao_testar.isEnabled()
    espera.set()
    janela.botao_testar.click()
    _esperar(j, qapp)
    conta = prova.conta_da_prova()
    n, processos = conta.malha.n_celulas, min(processadores.nucleos(), prova.PROCESSOS)
    assert janela.texto_teste.text() == t("ui.cfd.amb.passou", versao="v2606", n=n, processos=processos) and not janela.botao_parar.isEnabled()
    imitar(monkeypatch, falha="checkMesh")
    janela.botao_testar.click()
    _esperar(j, qapp)
    assert "checkMesh" in janela.texto_teste.text() and j.mensagens.mensagens[-1].gravidade == "erro"
    janela.reject()


@pytest.mark.parametrize("versao, bits, mpi", [(2606, 32, True), (2512, 64, False)])
def test_o_que_a_janela_diz_da_instalacao_do_windows(principal, qapp, monkeypatch, tmp_path, versao, bits, mpi):
    """A versão provada ou não, o tamanho dos índices, e o MS-MPI, sem o qual os executáveis do Windows não abrem."""
    j, t = principal, principal.t
    do_windows = Instalacao(tmp_path / "solver", tmp_path / "solver/bin", versao, bits, True)
    monkeypatch.setattr(ambiente, "procurar", lambda: [do_windows])
    monkeypatch.setattr(ambiente, "pastas_do_mpi", lambda: [tmp_path / "mpi"] if mpi else [])
    janela = _ambiente(j, qapp)
    provada = "ui.cfd.amb.provada" if versao == ambiente.VERSAO_PROVADA else "ui.cfd.amb.nao_provada"
    assert janela.texto_instalacao.text().splitlines() == [
        t("ui.cfd.amb.usada", versao=f"v{versao}", pasta=str(tmp_path / "solver")),
        t(provada, versao=f"v{ambiente.VERSAO_PROVADA}"), t("ui.cfd.amb.indices", n=bits),
        t("ui.cfd.amb.mpi", pasta=str(tmp_path / "mpi")) if mpi else t("ui.cfd.amb.sem_mpi")]
    janela.reject()
