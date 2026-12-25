"""A CARCAÇA EXATA NO CFD PELA TELA (regra 3): a janela principal real, com a análise de CFD sobre um duto flexível. A página dela, que só aparece com ele; as
medidas da tira na janela da camada; o passo digitado e o do CSV; a camada do riser no lugar da daqui; o que falta e o que não cabe dito por extenso; e, da
malha à erosão, a conferência, a parte da tira em cada lugar em que se lê o pico, o fator de geometria, os desenhos e a parede que recua, que se recusa. O
solver e os grãos são os imitados (tests/solver_imitado.py, tests/areia_imitada.py)."""
from __future__ import annotations

import functools
from dataclasses import replace

import numpy as np
import pytest

from core import analises as an
from core.cfd import dominio, erosao_disco, resultado_areia, superficie
from core.cfd.carcaca import fator, linha
from core.cfd.caso_areia import CasoAreia
from core.cfd.caso_carcaca import TAMANHO, CasoCarcaca
from core.cfd.caso_cfd import CasoCFD
from core.dnv import executor
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from core.dnv.componentes import saidas
from gui.graficos import partes_cfd
from gui.tipos import linhas_carcaca
from gui.widgets.formatacao import texto_motivo
from gui.widgets.partes import onde
from idiomas import LINGUAS, Tradutor
from tests.malha_casos import DUTO, TIRA, carcaca
from tests.solver_imitado import imitar
from tests.unit.test_janela_analises import _abrir, _erosao, _exatos, _secao
from tests.unit.test_janela_cfd_areia import j as _j
from tests.unit.test_janela_cfd_escoamento import _desenhar, _desenhos, _graficar
from tests.unit.test_janela_cfd_escoamento import principal as _principal
from tests.unit.test_janela_cfd_malha import CURVA, _cfd, _editar, _esperar, _mensagens
from tests.unit.test_janela_riser import _abrir_riser, _digitar_catenaria

CARCACA, RECUO = 2, 11                                     # as páginas da janela
principal, j = _principal, _j


@functools.lru_cache(maxsize=None)
def _com() -> CasoCFD:
    """Uma curva de 8° com o corte curto, e as faces grandes: umas 90 mil células."""
    return replace(carcaca().entradas, areia=CasoAreia(erro_pct=20.0))


def _conta(cfd: CasoCFD, caso: Caso = DUTO) -> dominio.ResultadoCFD:
    return dominio.calcular(cfd, caso, executor.calcular(caso))


def _digitar(caixa, valor: float) -> None:
    caixa.lineEdit().setText(repr(valor))
    caixa.interpretText()


def _calcular(dialogo, qapp) -> None:
    dialogo.botao_calcular.click()
    qapp.processEvents()


# ---- as entradas -----------------------------------------------------------------------------------------------------------------------------------------
def test_a_pagina_so_aparece_com_um_duto_flexivel(j, qapp):
    """E a base trocada de volta não perde o que se deu nela."""
    curva, analise = _erosao(j, qapp, CURVA), _cfd(j, qapp, DUTO, _com())
    dialogo = _editar(j, qapp, analise, CARCACA)
    flexivel = dialogo.base.currentIndex()
    assert dialogo.abas.isTabVisible(CARCACA) and dialogo.abas.tabText(CARCACA) == j.t("ui.cfd.aba.carcaca") and dialogo.carcaca_exata.isChecked()
    dialogo.base.setCurrentIndex(dialogo.base.findData(curva.id))
    assert not dialogo.abas.isTabVisible(CARCACA)
    dialogo.base.setCurrentIndex(flexivel)
    assert dialogo.abas.isTabVisible(CARCACA) and dialogo.ler() == _com().para_dict()
    dialogo.reject()


def test_as_medidas_da_tira(j, qapp):
    """Sem elas não há malha, e a tela diz o que falta; dadas, entram na conta, no Properties, na conferência e no que se guarda, e voltam."""
    t, com = j.t, _com()
    analise = _cfd(j, qapp, DUTO, replace(com, carcaca=CasoCarcaca()))
    lisa = _conta(replace(com, carcaca=CasoCarcaca()))
    assert lisa.malha is not None and lisa.malha.rugosidade_equivalente is None
    dialogo = _editar(j, qapp, analise, CARCACA)
    assert not dialogo.carcaca_exata.isChecked() and dialogo.valor(dialogo.tamanho_carcaca) == TAMANHO
    assert dialogo.estado_da_tira.text() == t("ui.cfd.carcaca.ent.falta")
    dialogo.carcaca_exata.click()
    _calcular(dialogo, qapp)
    assert texto_motivo(_conta(replace(com, carcaca=CasoCarcaca(exata=True))).sem_malha, t) in dialogo.situacao_malha.text()
    # a janela da tira é a da camada do riser: preenchida e aceita, os dados dela ficam aqui
    dialogo.botao_tira.click()
    qapp.processEvents()
    camada = dialogo.janela_camada
    assert camada is not None and camada.isVisible()
    for nome, campo in camada.pagina.campos.items():
        valor = getattr(TIRA, nome)
        if hasattr(campo, "findData"):
            campo.setCurrentIndex(campo.findData(valor))
        elif valor is not None:
            campo.setText(valor if isinstance(valor, str) else repr(valor))
    camada.accept()
    qapp.processEvents()
    assert dialogo.dados_da_tira == com.para_dict()["carcaca"]["camada"]["dados"] and dialogo.estado_da_tira.text() == t("ui.camada.estado.completos")
    # os dados sem a espessura não se guardam: a janela diz o que falta e não fecha
    _calcular(dialogo, qapp)
    assert dialogo.erro.chave == "erro.cfd.carcaca_sem_espessura" and t("erro.cfd.carcaca_sem_espessura") in dialogo.situacao.text()
    dialogo.accept()
    assert dialogo.isVisible()
    dialogo.marca_espessura_carcaca.click()
    _digitar(dialogo.espessura_carcaca, com.carcaca.camada.espessura_mm)
    _digitar(dialogo.tamanho_carcaca, com.carcaca.tamanho)
    _calcular(dialogo, qapp)
    assert dialogo.erro is None and dialogo.ler() == com.para_dict()
    dialogo.accept()
    qapp.processEvents()
    assert analise.entradas == com.para_dict() and j.estado(analise) == an.CALCULADA
    j.selecionar(analise.id)
    qapp.processEvents()
    grupo, exato = t("ui.prop.grupo.entradas"), Tradutor(t.lingua)
    esperadas = linhas_carcaca.entradas(com.carcaca, None, exato)
    assert [(nome, j.propriedades.valor_exato(grupo, nome)) for nome, _v in esperadas] == esperadas and len(esperadas) == 5
    conferencia, conta = dict(_secao(j, qapp, t("ui.cfd.sec.conferencia"))), _conta(com)
    for chave, valor in zip(("folga_menor", "folga_maior"), conta.malha.folga):
        assert conferencia[t("ui.cfd.carcaca.conf." + chave)] == repr(valor)
    assert float(conferencia[t("ui.cfd.carcaca.conf.tiras")]) == pytest.approx((conta.dominio.s1_alvo - conta.dominio.s0_alvo) / 0.010, rel=1.0e-9)


def test_o_passo_ao_longo_do_duto(j, qapp, tmp_path):
    """Digitado ou de um CSV; um arquivo ou um texto recusado diz a linha, não muda a tabela e não deixa a janela fechar."""
    t = j.t
    analise = _cfd(j, qapp, DUTO, _com())
    dialogo = _editar(j, qapp, analise, CARCACA)
    tabela = dialogo.passos_carcaca
    bom, mau = tmp_path / "bom.csv", tmp_path / "mau.csv"
    bom.write_text("s,pitch\n-0.1,10.0\n0.05,10.1\n", encoding="utf-8")
    mau.write_text("s,pitch\n0.0,dez\n", encoding="utf-8")
    assert dialogo.importar_passos(bom) and dialogo.recado_passos.text() == t("ui.cfd.carcaca.csv_lido", n=2, caminho=str(bom))
    lidos = [{"distancia": -0.1, "passo": 10.0}, {"distancia": 0.05, "passo": 10.1}]
    assert tabela.ler() == lidos
    for caminho in (mau, tmp_path / "nenhum.csv"):
        assert not dialogo.importar_passos(caminho) and dialogo.recado_passos.text() not in ("", t("ui.cfd.carcaca.csv_lido", n=2, caminho=str(bom)))
        assert tabela.ler() == lidos
    _calcular(dialogo, qapp)
    assert dialogo.erro is None
    com_passo = replace(_com(), carcaca=replace(_com().carcaca, passos=((-0.1, 10.0), (0.05, 10.1))))
    assert dialogo.ler() == com_passo.para_dict()
    # um passo que abre a folga além do intertravamento: não há malha, e o lugar está dito
    tabela.tabela.item(1, 1).setText("11.5")
    _calcular(dialogo, qapp)
    motivo = _conta(replace(com_passo, carcaca=replace(com_passo.carcaca, passos=((-0.1, 10.0), (0.05, 11.5))))).sem_malha
    assert motivo.chave == "erro.cfd.carcaca_folga" and motivo.params["folga"] > TIRA.folga_max
    assert texto_motivo(motivo, t) in dialogo.situacao_malha.text()
    tabela.tabela.item(1, 1).setText("dez")
    dialogo.accept()
    qapp.processEvents()
    recusa = texto_motivo(ErroEntrada("erro.cfd.carcaca_texto", n=2, texto="dez"), t)
    assert dialogo.isVisible() and recusa in dialogo.motivo_recusa.text()
    dialogo.reject()
    assert [p["passo"] for p in analise.entradas["carcaca"]["passos"]] == [10.0, 11.5]           # as da última conta: o que se recusou não entrou


def test_a_camada_do_riser_no_lugar_da_daqui(j, qapp):
    """Com um riser que tem a carcaça as medidas somem da página, com uma nota, e a conta é com as de lá: sem os dados da tira, é lá que eles faltam."""
    t = j.t
    base = _erosao(j, qapp, replace(DUTO, d=0.15, mbr=3.0))
    dialogo = _abrir_riser(j, qapp)
    dialogo.base.setCurrentIndex(dialogo.base.findData(base.id))
    _digitar_catenaria(dialogo)
    dialogo.botao_calcular.click()
    dialogo.accept()
    qapp.processEvents()
    riser = j.analise(dialogo.id_analise)
    cfd = _abrir(j, qapp, an.TIPO_CFD)
    cfd.show()
    for quem, dela in ((base, False), (riser, True), (base, False)):
        cfd.base.setCurrentIndex(cfd.base.findData(quem.id))
        cfd.abas.setCurrentIndex(CARCACA)
        qapp.processEvents()
        assert cfd.abas.isTabVisible(CARCACA)
        assert (cfd.nota_do_riser.isVisible(), cfd.linha_da_tira.isVisible(), cfd.espessura_carcaca.isVisible()) == (dela, not dela, not dela)
    cfd.base.setCurrentIndex(cfd.base.findData(riser.id))
    cfd.carcaca_exata.setChecked(True)
    _calcular(cfd, qapp)
    assert t("erro.cfd.carcaca_sem_dados_no_riser") in cfd.situacao_malha.text()
    cfd.reject()


# ---- da malha à erosão --------------------------------------------------------------------------------------------------------------------------------------
def test_da_malha_a_erosao_na_tira(j, qapp, tmp_path, monkeypatch):
    t, com = j.t, _com()
    imitar(monkeypatch)
    analise = _cfd(j, qapp, DUTO, com)
    j.destino = tmp_path / "obra" / "poço.erate"
    j.destino.parent.mkdir(exist_ok=True)
    for passo in (j.simular_escoamento, j.calcular_erosao):
        assert passo(analise.id), "\n".join(map(str, _mensagens(j, analise)[-3:]))
        _esperar(j, qapp)
    conta, pasta = _conta(com), j.caminho.parent / analise.pasta
    g = erosao_disco.ler(pasta)
    assert g is not None and g.numeros is not None, "\n".join(map(str, _mensagens(j, analise)))
    partes = {p.parte: p for p in g.numeros.partes}
    assert tuple(partes) == linha.PARTES and sum(p.choques for p in partes.values()) > 0
    parede = superficie.da_malha(conta.malha)
    mapa = resultado_areia.ler(pasta / erosao_disco.PASTA / erosao_disco.MAPA, len(parede))
    for parte, faces in parede.por_parte.items():
        assert partes[parte].maior == pytest.approx(float(mapa.no_disco[faces].max()), rel=1.0e-6, abs=1.0e-30)
        media = (mapa.na_face * parede.areas)[faces].sum() / parede.areas[faces].sum()
        assert partes[parte].media == pytest.approx(media, rel=1.0e-6, abs=1.0e-30)
    pico = g.numeros.pico
    assert pico.parte == next(nome for nome, faces in parede.por_parte.items() if faces[np.argmin(np.linalg.norm(parede.centros - pico.lugar, axis=1))])
    # a aba Results, o gráfico, o Properties, o Messages e o fator de geometria
    j.selecionar(analise.id)
    qapp.processEvents()
    exato = Tradutor(t.lingua)
    linhas = dict(_secao(j, qapp, t("ui.cfd.sec.partes")))
    assert len(linhas) == 5 * len(partes)
    texto = _graficar(j, qapp, partes_cfd.PARTES)
    for p in partes.values():
        nome = t("ui.cfd.carcaca.parte." + p.parte)
        assert linhas[f"{nome}: {t('ui.cfd.choke.maior')} [mm/ton]"] == repr(saidas.mm_por_ton(p.maior)) and nome in texto
    grupo = next(titulo for titulo, linhas in j.propriedades.grupos if any(nome == t("ui.cfd.carcaca.onde") for nome, _v in linhas))
    assert j.propriedades.valor_exato(grupo, t("ui.cfd.carcaca.onde")) in onde(conta, pico, exato)
    assert any(t("ui.cfd.carcaca.parte." + pico.parte) in m for _g, m in _mensagens(j, analise))
    no_duto, sem_o_fator = g.numeros.no_duto, conta.alvo.e_lm_mm_ton / DUTO.gf_carcaca
    assert no_duto.disco == pytest.approx(0.1 * DUTO.d) and 0.0 < no_duto.e_lm < pico.e_lm
    no_alvo = max(p.maior for p in partes.values())
    no_da_tira, no_do_duto = (saidas.mm_por_ton(e) / sem_o_fator for e in (no_alvo, no_duto.e_lm))
    assert fator.do_cfd(DUTO, saidas.mm_por_ton(no_alvo), conta.alvo.e_lm_mm_ton) == no_da_tira
    caixa = j.resultados.variavel
    todas = {}
    for i in range(caixa.count()):
        caixa.setCurrentIndex(i)
        qapp.processEvents()
        todas.update(_exatos(j.resultados.tabela) if j.resultados.tabela.columnCount() == 2 else {})
    da_tira, do_duto = 2.0e3 * resultado_areia.raio_do_disco(conta), 1.0e3 * no_duto.disco
    for d, valor in ((da_tira, no_da_tira), (do_duto, no_do_duto)):
        assert float(todas[exato("ui.cfd.carcaca.fator", d=d)]) == pytest.approx(valor, rel=1.0e-12)
    assert todas[exato("ui.cfd.carcaca.no_disco", d=do_duto, u="mm/ton")] == repr(saidas.mm_por_ton(no_duto.e_lm))
    assert todas[exato("ui.cfd.carcaca.no_disco_erro", d=do_duto)] == repr(100.0 * no_duto.erro)
    assert todas[t("ui.cfd.carcaca.fator_base")] == repr(DUTO.gf_carcaca)
    # um pico numa tira logo depois do alvo diz a parte dela, e os fatores são os mesmos: contam só o alvo
    dados = j.dados_da_erosao(analise, conta)
    depois = replace(pico, no_alvo=False, e_lm=2.0 * pico.e_lm, s=conta.malha.dominio.s1_alvo + 1.0e-3)
    com_ele = replace(dados, gravada=replace(g, numeros=replace(g.numeros, pontos=(depois,))))
    assert linhas_carcaca.fatores(com_ele, t) == linhas_carcaca.fatores(dados, t) != []
    assert linhas_carcaca.contra_o_empirico(com_ele, t) == linhas_carcaca.contra_o_empirico(dados, t) != ""
    assert onde(conta, depois, t) == t("ui.cfd.carcaca.lugar", parte=t("ui.cfd.carcaca.parte." + pico.parte), s=depois.s)
    # a parede que recua se recusa, com o motivo
    dialogo = _editar(j, qapp, analise, RECUO)
    dialogo.recuo_ligado.setChecked(True)
    _calcular(dialogo, qapp)
    assert t("erro.cfd.recuo_com_carcaca") in dialogo.texto_recado_recuo.text() and not dialogo.botao_recuar.isEnabled()
    dialogo.reject()
    for nome in _desenhos(j):
        _desenhar(j, qapp, nome)
        assert j.vista_modelo.escolha_desenho.currentData() == nome
    for lingua in LINGUAS:
        j.definir_idioma(lingua)
        qapp.processEvents()
        assert _secao(j, qapp, Tradutor(lingua)("ui.cfd.sec.partes"))
