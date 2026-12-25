"""UM CHOKE NO CFD PELA TELA (regra 3): a janela principal real, com a análise de CFD sobre a galeria de um. A página das medidas dele, que só aparece com ela, o
que falta e o que não cabe dito por extenso, o escoamento sempre no tempo, os desenhos, e a erosão de cada parte na aba Results, no gráfico, no Properties e
no Messages. O solver e os grãos são os imitados (tests/solver_no_tempo.py, tests/areia_imitada.py)."""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pytest

from core import analises as an
from core.cfd import dominio, erosao_disco, resultado_areia, superficie
from core.cfd.caso_areia import CasoAreia
from core.cfd.caso_cfd import CasoCFD
from core.cfd.caso_choke import CasoChoke
from core.cfd.caso_malha import CasoMalha
from core.cfd.caso_tempo import CasoTempo
from core.cfd.choke import superficies
from core.dnv import executor
from core.dnv.caso import Caso
from core.dnv.componentes import saidas
from execucao import corrida_solver
from gui.graficos import partes_cfd
from gui.tipos import erosao_cfd, linhas_choke
from gui.tipos import tempo_cfd as tela_tempo
from gui.widgets.formatacao import texto_motivo
from gui.widgets.partes import onde
from idiomas import LINGUAS, Tradutor
from tests.malha_casos import GALERIA, GUARNICAO
from tests.solver_imitado import imitar
from tests.solver_no_tempo import AndarNoTempo
from tests.unit.test_janela_analises import _erosao, _secao
from tests.unit.test_janela_cfd_areia import j as _j
from tests.unit.test_janela_cfd_escoamento import _desenhar, _desenhos, _graficar
from tests.unit.test_janela_cfd_escoamento import principal as _principal
from tests.unit.test_janela_cfd_malha import CURVA, _cfd, _editar, _esperar, _mensagens

CHOKE, CARCACA, TEMPO = 1, 2, 8                            # as páginas da janela
COM = CasoCFD(choke=GUARNICAO, malha=CasoMalha(h1_um=1500.0, tamanho_alvo_d=0.14, tamanho_tubo_d=0.35, crescimento=1.4), l_montante_d=2.5, l_jusante_d=2.5,
              l_reciclo_d=0.5, areia=CasoAreia(erro_pct=20.0), tempo=CasoTempo(ligado=True, descarte=0.0, janela=2.0, quadro=0.5, erro_pct=5.0, duracao=12.0))
principal, j = _principal, _j


@pytest.fixture(autouse=True)
def _sem_esperar(monkeypatch):
    monkeypatch.setattr(corrida_solver, "LEITURA", 0.0)
    monkeypatch.setattr(tela_tempo, "INTERVALO", 0.05)
    monkeypatch.setattr(erosao_cfd, "INTERVALO", 0.0)


def _conta(cfd: CasoCFD = COM, caso: Caso = GALERIA) -> dominio.ResultadoCFD:
    return dominio.calcular(cfd, caso, executor.calcular(caso))


def _digitar(caixa, valor: float) -> None:
    caixa.lineEdit().setText(repr(valor))
    caixa.interpretText()


# ---- as entradas ---------------------------------------------------------------------------------------------------------------------------------
def test_a_pagina_so_aparece_com_um_choke(j, qapp):
    """E com ela o escoamento no tempo fica ligado e preso: num choke não há outro."""
    for caso, cfd, aparece in ((CURVA, CasoCFD(), False), (GALERIA, COM, True)):
        dialogo = _editar(j, qapp, _cfd(j, qapp, caso, cfd), CHOKE)
        assert dialogo.abas.isTabVisible(CHOKE) == aparece and dialogo.abas.tabText(CHOKE) == j.t("ui.cfd.aba.choke")
        assert dialogo.tempo_ligado.isEnabled() != aparece and dialogo.tempo_ligado.isChecked() == aparece
        assert dialogo.abas.tabText(TEMPO) == j.t("ui.cfd.aba.tempo")
        dialogo.reject()


@pytest.mark.parametrize("ligado", [False, True])
def test_passar_por_um_choke_nao_liga_o_tempo(j, qapp, ligado):
    """Trocada a base por uma galeria e de volta, a marca do escoamento no tempo é a que o usuário deixou."""
    galeria, analise = _erosao(j, qapp, GALERIA), _cfd(j, qapp, CURVA, replace(CasoCFD(), tempo=CasoTempo(ligado=ligado)))
    dialogo = _editar(j, qapp, analise, 0)
    curva = dialogo.base.currentIndex()
    for _volta in range(2):
        dialogo.base.setCurrentIndex(dialogo.base.findData(galeria.id))
        assert dialogo.tempo_ligado.isChecked() and not dialogo.tempo_ligado.isEnabled() and dialogo.abas.isTabVisible(CHOKE)
        dialogo.base.setCurrentIndex(curva)
        assert dialogo.tempo_ligado.isChecked() == ligado and dialogo.tempo_ligado.isEnabled() and not dialogo.abas.isTabVisible(CHOKE)
    assert dialogo.ler()["tempo"]["ligado"] == ligado
    dialogo.reject()


@pytest.mark.parametrize("lingua", LINGUAS)
def test_os_titulos_das_paginas_cabem(j, qapp, lingua):
    """Todos à vista na janela que nasce, sem as setas do Qt: com a página do choke ou a da carcaça (nunca as duas), e também se ela só aparece
    depois, quando a base muda."""
    j.definir_idioma(lingua)
    for caso, cfd, pagina in ((CURVA, CasoCFD(), CHOKE), (GALERIA, COM, CHOKE), (CURVA, CasoCFD(), CARCACA)):
        dialogo = _editar(j, qapp, _cfd(j, qapp, caso, cfd), 0)
        dialogo.abas.setTabVisible(pagina, True)
        qapp.processEvents()
        barra = dialogo.abas.tabBar()
        assert 0 < barra.sizeHint().width() <= barra.width()
        a_vista = [i for i in range(dialogo.abas.count()) if dialogo.abas.isTabVisible(i)]
        assert len(a_vista) == dialogo.abas.count() - 1 == 11 and pagina in a_vista
        assert all(barra.rect().contains(barra.tabRect(i)) for i in a_vista)
        dialogo.reject()


def test_as_medidas(j, qapp):
    """Sem elas a conta não sai e diz qual falta; digitadas, entram na conta, no Properties, na conferência e no que se guarda, e voltam."""
    t = j.t
    analise = _cfd(j, qapp, GALERIA, COM)
    dialogo = _editar(j, qapp, analise, CHOKE)
    dialogo.preencher(replace(COM, choke=CasoChoke()).para_dict())
    dialogo.botao_calcular.click()
    qapp.processEvents()
    assert t("param.choke_d_furo") in dialogo.situacao.text() and (dialogo.erro.chave, dialogo.erro.params["n"]) == ("erro.cfd.choke_falta", 5)
    caixas, marcas = dialogo.caixas_choke, dialogo.marcas_choke
    # o que sai das outras aparece na caixa desligada dela; o que falta, como um traço
    assert not caixas["altura"].isEnabled() and dialogo.valor(caixas["altura"]) == GALERIA.h_galeria and dialogo.valor(caixas["base"]) == GALERIA.h_galeria / 2.0
    assert caixas["d_furo"].text() == "—" and caixas["d_saida"].text() == "—" and not caixas["d_furo"].isEnabled()
    for campo in ("d_furo", "d_janela", "abertura", "l_furo"):
        marcas[campo].click()
        _digitar(caixas[campo], getattr(GUARNICAO, campo))
    marcas["n_janelas"].click()
    caixas["n_janelas"].setValue(4)
    assert dialogo.valor(caixas["d_saida"]) == GUARNICAO.d_furo
    dialogo.botao_calcular.click()
    qapp.processEvents()
    assert dialogo.erro is None and dialogo.ler() == COM.para_dict()
    # com duas fileiras, a primeira deixa de estar no meio da galeria
    caixas["n_fileiras"].setValue(2)
    marcas["passo"].click()
    _digitar(caixas["passo"], 0.05)
    assert dialogo.valor(caixas["base"]) == pytest.approx((GALERIA.h_galeria - 0.05) / 2.0)
    caixas["n_fileiras"].setValue(1)
    marcas["passo"].click()
    dialogo.accept()
    qapp.processEvents()
    assert analise.entradas == COM.para_dict() and j.estado(analise) == an.CALCULADA
    j.selecionar(analise.id)
    qapp.processEvents()
    grupo = t("ui.prop.grupo.entradas")
    esperadas = linhas_choke.entradas(GUARNICAO, t)
    assert [(nome, j.propriedades.valor(grupo, nome)) for nome, _v in esperadas] == esperadas and len(esperadas) == 10
    conferencia = dict(_secao(j, qapp, t("ui.cfd.sec.conferencia")))
    aberta = 4 * math.pi * 0.04 ** 2 / 4.0
    vazao = _conta().comprimentos.u * math.pi * 0.1 ** 2 / 4.0
    for chave, valor in (("d_corpo", 0.22), ("area_aberta", aberta), ("fileiras_abertas", 1.0), ("u_janelas", vazao / aberta), ("u_furo", vazao / (math.pi * 0.05 ** 2))):
        assert float(conferencia[t("ui.cfd.choke.conf." + chave)]) == pytest.approx(valor, rel=1.0e-12), chave


def test_um_obturador_rente_a_janela_diz_o_que_serve(j, qapp):
    cfd = replace(COM, choke=replace(GUARNICAO, abertura=0.04))
    motivo = _conta(cfd).sem_malha
    analise = _cfd(j, qapp, GALERIA, cfd)
    assert motivo.chave == "erro.cfd.choke_fresta"
    assert _secao(j, qapp, j.t("ui.cfd.sec.malha")) == [(j.t("ui.cfd.malha.sem_malha"), texto_motivo(motivo, Tradutor(j.t.lingua)))]
    assert not j.gerar_malha(analise.id)


# ---- da malha à erosão ---------------------------------------------------------------------------------------------------------------------------
def test_da_malha_a_erosao_de_cada_parte(j, qapp, tmp_path, monkeypatch):
    t = j.t
    imitar(monkeypatch, no_tempo=AndarNoTempo())
    analise = _cfd(j, qapp, GALERIA, COM)
    j.destino = tmp_path / "obra" / "poço.erate"
    j.destino.parent.mkdir(exist_ok=True)
    for passo in (j.simular_escoamento, j.simular_no_tempo, j.calcular_erosao):
        assert passo(analise.id), "\n".join(map(str, _mensagens(j, analise)[-3:]))
        _esperar(j, qapp)
    conta, pasta = _conta(), j.caminho.parent / analise.pasta
    g = erosao_disco.ler(pasta)
    assert g is not None and g.numeros is not None, "\n".join(map(str, _mensagens(j, analise)))
    partes = {p.parte: p for p in g.numeros.partes}
    assert tuple(partes) == superficies.PARTES and sum(p.choques for p in partes.values()) > 0
    # cada parte refeita do mapa gravado
    parede = superficie.da_malha(conta.malha)
    mapa = resultado_areia.ler(pasta / erosao_disco.PASTA / erosao_disco.MAPA, len(parede))
    for parte, faces in parede.por_parte.items():
        assert partes[parte].maior == pytest.approx(float(mapa.no_disco[faces].max()), rel=1.0e-6, abs=1.0e-30)
        media = (mapa.na_face * parede.areas)[faces].sum() / parede.areas[faces].sum()
        assert partes[parte].media == pytest.approx(media, rel=1.0e-6, abs=1.0e-30)
    pico = g.numeros.pico
    assert pico.parte == next(nome for nome, faces in parede.por_parte.items() if faces[np.argmin(np.linalg.norm(parede.centros - pico.lugar, axis=1))])
    # a aba Results, o gráfico, o Properties e o Messages
    j.selecionar(analise.id)
    qapp.processEvents()
    linhas = dict(_secao(j, qapp, t("ui.cfd.sec.partes")))
    assert len(linhas) == 5 * len(partes)
    for p in partes.values():
        nome = t("ui.cfd.choke.parte." + p.parte)
        assert linhas[f"{nome}: {t('ui.cfd.choke.choques')}"] == str(p.choques)
        assert linhas[f"{nome}: {t('ui.cfd.choke.maior')} [mm/ton]"] == repr(saidas.mm_por_ton(p.maior))
    texto = _graficar(j, qapp, partes_cfd.PARTES)
    exato = Tradutor(t.lingua)
    for p in partes.values():
        assert exato("ui.graf.cfd.parte_linha", parte=exato("ui.cfd.choke.parte." + p.parte), maior=saidas.mm_por_ton(p.maior), media=saidas.mm_por_ton(p.media),
                     choques=p.choques) in texto
    [linha] = j.graficos.tela.figura.axes[0].get_lines()                # a do modelo empírico, só ao lado das duas partes que ele cobre
    assert list(linha.get_xdata()) == [conta.alvo.e_lm_mm_ton] * 2
    altos = sorted(linha.get_ydata())
    assert [p.parte for k, p in enumerate(g.numeros.partes) if altos[0] < k < altos[1]] == ["corpo", "gaiola"]
    grupo = next(titulo for titulo, linhas in j.propriedades.grupos if any(nome == t("ui.cfd.choke.lugar") for nome, _v in linhas))
    assert j.propriedades.valor_exato(grupo, t("ui.cfd.choke.lugar")) == onde(conta, pico, exato)
    assert any(t("ui.cfd.choke.parte." + pico.parte) in m for _g, m in _mensagens(j, analise))
    for nome in _desenhos(j):
        _desenhar(j, qapp, nome)
        assert j.vista_modelo.escolha_desenho.currentData() == nome
    for lingua in LINGUAS:
        j.definir_idioma(lingua)
        qapp.processEvents()
        assert _secao(j, qapp, Tradutor(lingua)("ui.cfd.sec.partes"))


def test_o_grafico_das_partes_so_num_choke(j, qapp):
    for caso, cfd, tem in ((CURVA, CasoCFD(), False), (GALERIA, COM, True)):
        analise = _cfd(j, qapp, caso, cfd)
        j.selecionar(analise.id)
        qapp.processEvents()
        assert (j.graficos.tipo.findData(partes_cfd.PARTES) >= 0) == tem
