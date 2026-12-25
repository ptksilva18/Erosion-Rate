"""UMA SONDA NO CFD PELA TELA (regra 3): a janela principal real, com a análise de CFD sobre uma sonda. As três entradas da haste, que só aparecem com ela, o
corte sem o diâmetro e com ele, a malha que o programa grava inteira, os desenhos dela, e a erosão com a média na face da ponta contra o modelo empírico. O
solver e os grãos são os imitados (tests/solver_imitado.py, tests/areia_imitada.py)."""
from __future__ import annotations

import math
from dataclasses import replace

import pytest
from PyQt6.QtTest import QTest

from core import analises as an
from core.cfd import caso_disco, dominio, erosao_disco, resultado_areia, superficie
from core.cfd.caso_areia import CasoAreia
from core.cfd.caso_cfd import CasoCFD
from core.cfd.caso_malha import CasoMalha
from core.dnv import executor
from core.dnv.caso import Caso
from core.dnv.componentes import saidas
from execucao import corrida_solver
from gui.graficos import erosao_cfd as graficos
from gui.tipos import erosao_cfd, linhas_haste, linhas_malha
from gui.widgets.formatacao import texto_motivo
from idiomas import LINGUAS, Tradutor
from tests.malha_casos import GAS, HASTE
from tests.solver_imitado import imitar
from tests.unit.test_janela_analises import _exatos, _secao
from tests.unit.test_janela_cfd_escoamento import _desenhar, _desenhos, _graficar
from tests.unit.test_janela_cfd_escoamento import principal as _principal
from tests.unit.test_janela_cfd_malha import CURVA, _cfd, _editar, _esperar, _mensagens

PONTO, MALHA = 0, 4                                # as páginas da janela
SONDA = replace(GAS, componente="sonda", alfa_sonda=45.0)
SEM = CasoCFD(malha=CasoMalha(h1_um=1500.0, tamanho_alvo_d=0.15, tamanho_componentes_d=0.2, tamanho_tubo_d=0.4, margem_d=0.0), l_reciclo_d=0.5,
              l_montante_d=2.5, l_jusante_d=2.5, areia=CasoAreia(erro_pct=20.0))
COM = replace(SEM, d_haste=HASTE, insercao_d=0.4, giro_haste=90.0)
principal = _principal


@pytest.fixture
def j(principal, monkeypatch):
    monkeypatch.setattr(corrida_solver, "LEITURA", 0.0)
    monkeypatch.setattr(erosao_cfd, "INTERVALO", 0.0)
    imitar(monkeypatch)
    return principal


def _conta(cfd: CasoCFD = COM, caso: Caso = SONDA) -> dominio.ResultadoCFD:
    return dominio.calcular(cfd, caso, executor.calcular(caso))


def _erodida(j, qapp, tmp_path):
    analise = _cfd(j, qapp, SONDA, COM)
    j.destino = tmp_path / "obra" / "poço.erate"
    j.destino.parent.mkdir(exist_ok=True)
    for passo in (j.simular_escoamento, j.calcular_erosao):
        assert passo(analise.id)
        _esperar(j, qapp)
    g = erosao_disco.ler(j.caminho.parent / analise.pasta)
    assert g is not None and g.numeros is not None, "\n".join(map(str, _mensagens(j, analise)))
    j.selecionar(analise.id)
    qapp.processEvents()
    return analise


# ---- as entradas ---------------------------------------------------------------------------------------------------------------------------------
def test_os_campos_da_haste_so_aparecem_com_uma_sonda(j, qapp):
    for caso, aparecem in ((CURVA, False), (SONDA, True)):
        dialogo = _editar(j, qapp, _cfd(j, qapp, caso, SEM), PONTO)
        campos = [dialogo.caixas["d_haste"], dialogo.marcas["d_haste"], dialogo.insercao, dialogo.giro_haste, dialogo.nota_haste]
        assert [campo.isVisible() for campo in campos] == [aparecem] * 5
        dialogo.reject()


def test_as_entradas_da_haste(j, qapp):
    """Sem a marca, o corte fica sem malha e diz o que falta; com ela, a haste entra na conta, na tabela, no Properties e no que se guarda."""
    t = j.t
    analise = _cfd(j, qapp, SONDA, SEM)
    assert analise.entradas["d_haste"] is None and (analise.entradas["insercao_d"], analise.entradas["giro_haste"]) == (0.5, 0.0)
    motivo = texto_motivo(_conta(SEM).sem_malha, t)
    assert _conta(SEM).sem_malha.chave == "erro.cfd.sem_haste"
    assert _secao(j, qapp, t("ui.cfd.sec.malha")) == [(t("ui.cfd.malha.sem_malha"), motivo)]
    grupo = t("ui.prop.grupo.entradas")
    j.selecionar(analise.id)
    assert j.propriedades.valor(grupo, t("ui.cfd.d_haste")) == t("ui.cfd.haste.sem_diametro")

    dialogo = _editar(j, qapp, analise, PONTO)
    assert not dialogo.caixas["d_haste"].isEnabled() and dialogo.insercao.isEnabled()
    dialogo.marcas["d_haste"].click()
    # o programa não sugere um diâmetro: a marca sozinha não vale
    assert dialogo.caixas["d_haste"].isEnabled() and dialogo.caixas["d_haste"].text() == "—"
    dialogo.botao_calcular.click()
    qapp.processEvents()
    assert dialogo.erro is not None and t("ui.cfd.d_haste") in dialogo.situacao.text() and analise.entradas["d_haste"] is None
    for caixa, valor in ((dialogo.caixas["d_haste"], HASTE), (dialogo.insercao, 0.4), (dialogo.giro_haste, 90.0)):
        caixa.selectAll()
        QTest.keyClicks(caixa.lineEdit(), repr(valor))
    dialogo.botao_calcular.click()
    qapp.processEvents()
    assert dialogo.erro is None and dialogo.ler() == COM.para_dict()
    dialogo.abas.setCurrentIndex(MALHA)
    r = _conta()
    assert r.sem_malha is None
    dialogo.botao_prever.click()
    qapp.processEvents()
    assert _exatos(dialogo.tabela_malha) == [(n, v if isinstance(v, str) else repr(v)) for n, v in linhas_malha.prevista(r, t)]
    dialogo.accept()
    qapp.processEvents()
    assert analise.entradas == COM.para_dict() and j.estado(analise) == an.CALCULADA
    j.selecionar(analise.id)
    qapp.processEvents()
    assert [(nome, j.propriedades.valor(grupo, nome)) for nome, _v in linhas_haste.entradas(COM, t)] == linhas_haste.entradas(COM, t)
    assert [v for _n, v in linhas_haste.entradas(COM, Tradutor("en"))] == [f"{HASTE!r} m", "0.4 D", "90.0 °"]
    # a conferência do corte: a haste que se simula, e não só o que se digitou
    conferencia = dict(_secao(j, qapp, t("ui.cfd.sec.conferencia")))
    area = math.pi / 4.0 * HASTE ** 2 / math.sin(math.radians(45.0))
    for chave, valor in (("d_haste", HASTE), ("insercao", 0.4 * SONDA.d), ("alfa_haste", 45.0), ("giro_haste", 90.0), ("area_ponta", area)):
        assert float(conferencia[t("ui.cfd.conf." + chave)]) == pytest.approx(valor, rel=1.0e-12), chave


def test_uma_haste_que_nao_cabe_diz_por_que(j, qapp):
    analise = _cfd(j, qapp, SONDA, replace(COM, insercao_d=0.1))
    motivo = _conta(replace(COM, insercao_d=0.1)).sem_malha
    assert motivo.chave == "erro.cfd.haste_insercao" and motivo.params["minimo"] < 0.4 < motivo.params["maximo"] == pytest.approx(1.0 - motivo.params["minimo"])
    assert _secao(j, qapp, j.t("ui.cfd.sec.malha")) == [(j.t("ui.cfd.malha.sem_malha"), texto_motivo(motivo, Tradutor(j.t.lingua)))]
    assert not j.gerar_malha(analise.id)


# ---- da malha à erosão ---------------------------------------------------------------------------------------------------------------------------
def test_da_malha_a_erosao_na_ponta(j, qapp, tmp_path):
    analise, t = _erodida(j, qapp, tmp_path), j.t
    conta, pasta = _conta(), j.caminho.parent / analise.pasta
    gravada = caso_disco.ler_registro(pasta)
    assert gravada.impressao == conta.malha.impressao() and gravada.qualidade.celulas == conta.malha.n_celulas
    assert not (pasta / caso_disco.REFERENCIA).exists()                          # o gerador de blocos não teve parte nela
    g = erosao_disco.ler(pasta)
    ponta = g.numeros.ponta
    assert ponta.choques > 0 and ponta.e_lm > 0.0
    # a aba Results, o Properties e o Messages dizem a média, e o ponto não se compara com o modelo empírico
    empirico = conta.alvo.e_lm_mm_ton
    media = saidas.mm_por_ton(ponta.e_lm)
    linhas = _secao(j, qapp, t("ui.cfd.sec.ponta"))
    valores = [v for _n, v in linhas]
    assert repr(media) in valores and repr(media / empirico) in valores and repr(empirico) in valores and str(ponta.choques) in valores
    assert repr(ponta.captura) in valores and repr(ponta.angulo) in valores
    j.selecionar(analise.id)
    qapp.processEvents()
    textos = [texto for _g, texto in _mensagens(j, analise)]
    assert any(t("ui.log.cfd.erodido_ponta", nome=analise.nome, fim="@", ponta=media, erro=100.0 * ponta.erro,
                 pico=saidas.mm_por_ton(g.numeros.pico.e_lm)).split("@")[1] in texto for texto in textos), textos
    # os desenhos, com a haste em cada um, e o gráfico
    for nome in _desenhos(j):
        _desenhar(j, qapp, nome)
        assert j.vista_modelo.escolha_desenho.currentData() == nome
    texto = _graficar(j, qapp, graficos.AO_LONGO)
    assert Tradutor(t.lingua)("ui.graf.cfd.erosao_ponta_texto", ponta=media, empirico=empirico, vezes=media / empirico) in texto
    # o losango fica no lugar da haste no corte, dentro do alvo, e não no que ela tem na linha da análise de base
    losango, = (tuple(l.get_xydata()[0]) for l in j.graficos.tela.figura.axes[0].lines if l.get_marker() == "D")
    d = conta.dominio
    assert losango == ((d.s0_alvo + d.s1_alvo) / 2.0, media) and losango[0] != conta.alvo.s
    # as outras duas línguas, com a análise à vista
    for lingua in LINGUAS:
        j.definir_idioma(lingua)
        qapp.processEvents()
        assert _secao(j, qapp, Tradutor(lingua)("ui.cfd.sec.ponta"))


def test_a_media_da_ponta_que_a_tela_mostra_e_a_dos_choques_no_disco(j, qapp, tmp_path):
    """Refeita dos arquivos: a soma do que cada choque na ponta tira, pela área exata da face."""
    analise = _erodida(j, qapp, tmp_path)
    pasta, conta = j.caminho.parent / analise.pasta, _conta()
    g = erosao_disco.ler(pasta)
    parede = superficie.da_malha(conta.malha)
    mapa = resultado_areia.ler(pasta / erosao_disco.PASTA / erosao_disco.MAPA, len(parede))
    nas_faces = (mapa.na_face * parede.areas)[parede.ponta.faces].sum()
    area = math.pi / 4.0 * HASTE ** 2 / math.sin(math.radians(45.0))
    assert g.numeros.ponta.e_lm == pytest.approx(nas_faces / area, rel=1.0e-6)
