"""AS EQUAÇÕES DO USUÁRIO PELA TELA (regra 3): escrevem-se na janela delas e aparecem nas três abas da janela principal real, com o solver imitado. Os valores
conferem-se contra as contas do domínio feitas à parte com os arquivos do disco."""
from __future__ import annotations

import json
from dataclasses import replace

import numpy as np
import pytest
from PyQt6.QtWidgets import QDialogButtonBox

from core import parametros_campos
from core.cfd import desenho_equacao, resultado_areia, resultado_escoamento, tempo_disco
from core.cfd.contorno import PRESSAO, VELOCIDADE
from core.cfd.variaveis import catalogo_cfd, exemplos
from core.cfd.variaveis.malha_lida import MalhaLida
from core.cfd.variaveis.no_permanente import NoPermanente
from core.dnv.componentes import saidas
from core.equacoes import equacao
from core.equacoes.catalogo import FUNCOES, REGIOES, Lugar
from core.equacoes.equacao import MUITAS, NOME_MAXIMO, Equacao
from core.equacoes.sintaxe import TAMANHO_MAXIMO
from core.geometria.exibicao import Exibicao
from core.geometria.faixa import FaixaPedida
from core.geometria.primitivas import Mapa
from gui import relatorio_cfd
from gui.desenhos.comandos_cores import POR_CELULA
from gui.dialogs.equacoes import COR_ERRO, JanelaEquacoes
from gui.graficos import equacao_cfd as grafico
from idiomas import LINGUAS, Tradutor
from tests.solver_imitado import imitar
from tests.unit.test_janela_analises import _secao
from tests.unit.test_janela_cfd_areia import FOLGADO, _dados, _erodida
from tests.unit.test_janela_cfd_areia import j as _j
from tests.unit.test_janela_cfd_escoamento import CONVERGE, _desenhar, _desenhos, _graficar, _pasta, _pronta, _simulada
from tests.unit.test_janela_cfd_escoamento import principal as _principal
from tests.unit.test_janela_cfd_malha import ENTRADAS, _ate, _esperado, _esperar
from tests.unit.test_janela_cfd_tempo import CASO, _com_velocidades, _cores, _cores_de, _no_tempo
from tests.unit.test_janela_cfd_tempo import _sem_esperar, respostas  # noqa: F401 (as duas são fixtures)

principal, j = _principal, _j
BOTOES = QDialogButtonBox.StandardButton
DINAMICA, MEDIA = Equacao("Pressão dinâmica", "0.5*rho*u.mag^2", "kPa"), Equacao("na boca", "average(p, inlet)")


# ---- a janela -------------------------------------------------------------------------------------------------------------------------------------
@pytest.fixture
def abrir(qapp):
    """A janela sozinha, com o catálogo de uma análise sem o escoamento no tempo."""
    abertas = []

    def uma(equacoes=(), escolhida=None, t=Tradutor("pt")) -> JanelaEquacoes:
        abertas.append(JanelaEquacoes(t, equacoes, catalogo_cfd.do_caso(_esperado()), escolhida))
        abertas[-1].show()
        qapp.processEvents()
        return abertas[-1]
    yield uma
    for janela in abertas:
        janela.close()


def _folhas(janela) -> dict[str, list]:
    """O assunto → os itens dele."""
    raizes = [janela.arvore.topLevelItem(i) for i in range(janela.arvore.topLevelItemCount())]
    return {raiz.text(0): [raiz.child(k) for k in range(raiz.childCount())] for raiz in raizes}


def _folha(janela, comeco: str):
    return next(f for folhas in _folhas(janela).values() for f in folhas if f.text(0) == comeco or f.text(0).startswith(comeco + "("))


def _marcado(janela) -> str:
    """O pedaço da equação que a janela marca."""
    marcas = janela.expressao.extraSelections()
    return marcas[0].cursor.selectedText() if marcas else ""


def test_uma_janela_vazia_so_deixa_comecar(abrir):
    janela = abrir()
    t = janela.t
    assert janela.estado.text() == t("ui.eq.nenhuma") and janela.equacoes() == () and janela.escolhida() is None
    assert not janela.moldura_escrita.isEnabled() and not janela.duplicar.isEnabled() and not janela.apagar.isEnabled() and janela.nova.isEnabled()
    janela.arvore.setCurrentItem(_folha(janela, "u"))
    assert not janela.inserir.isEnabled()
    janela.nova.menu().actions()[0].trigger()                    # vazia
    assert janela.equacoes() == (Equacao(t("ui.eq.nome_novo"), ""),) and janela.estado.text() == t("erro.equacao.vazia") and janela.inserir.isEnabled()
    assert janela.recusa() == "", "uma equação por acabar pode guardar-se"


@pytest.mark.parametrize("lingua", LINGUAS)
def test_a_lista_do_que_se_pode_nomear(abrir, lingua):
    """Todas as variáveis, funções e regiões, cada uma no seu assunto; o que a análise não tem diz porquê e não se insere."""
    janela = abrir((DINAMICA,), t=Tradutor(lingua))
    t, catalogo, folhas = janela.t, janela.catalogo, _folhas(janela)
    assert list(folhas) == [t("ui.eq.grupo." + g) for g in (*catalogo_cfd.GRUPOS, "funcoes", "regioes")]
    for grupo in catalogo_cfd.GRUPOS:
        delas = {f.text(0): (f.text(1), f.text(2)) for f in folhas[t("ui.eq.grupo." + grupo)]}
        assert list(delas) == [v.nome for v in catalogo.values() if v.grupo == grupo]
        for nome, (_unidade, texto) in delas.items():
            v = catalogo[nome]
            assert texto == (t("erro.equacao.ausente_" + v.falta, nome=nome) if v.falta else t(v.descricao)), nome
    assert [f.text(0).split("(")[0] for f in folhas[t("ui.eq.grupo.funcoes")]] == list(FUNCOES)
    assert [f.text(0) for f in folhas[t("ui.eq.grupo.regioes")]] == list(REGIOES)
    assert _folha(janela, "u").text(1) == "m/s" and _folha(janela, "tau_w").text(1) == "Pa" and _folha(janela, "Re").text(1) == ""
    assert _folha(janela, "average").text(0) == f"average(a, {t('ui.eq.regiao')})" and _folha(janela, "min").text(0) == "min(a, b, …)"
    assert _folha(janela, "if").text(0) == f"if({t('ui.eq.condicao')}, a, b)" and _folha(janela, "vector").text(0) == "vector(a, b, c)"
    janela.expressao.setPlainText("")
    for item, vai in ((_folha(janela, "p_abs"), False), (janela.arvore.topLevelItem(0), False), (_folha(janela, "p"), True)):
        janela.arvore.setCurrentItem(item)
        assert janela.inserir.isEnabled() is vai
        janela.arvore.itemActivated.emit(item, 0)
    assert janela.expressao.toPlainText() == "p"


def test_inserir_onde_esta_o_cursor(abrir):
    """Uma função abraça o que está selecionado, e o cursor fica dentro dela."""
    janela = abrir((Equacao("a", ""),))

    def por(nome: str) -> str:
        janela.arvore.setCurrentItem(_folha(janela, nome))
        janela.inserir.click()
        return janela.expressao.toPlainText()
    assert por("sqrt") == "sqrt()" and por("k") == "sqrt(k)"
    cursor = janela.expressao.textCursor()
    cursor.setPosition(0)
    cursor.setPosition(7, cursor.MoveMode.KeepAnchor)
    janela.expressao.setTextCursor(cursor)
    assert por("abs") == "abs(sqrt(k))"
    janela.expressao.insertPlainText(", ")
    assert por("wall") == "abs(sqrt(k), wall)"
    assert janela.equacoes()[0].expressao == "abs(sqrt(k), wall)"


def test_diz_logo_se_vale(abrir):
    """A unidade do resultado e onde ele aparece, ou o erro com o pedaço errado marcado."""
    janela = abrir((DINAMICA,))
    t = janela.t

    def escrever(texto: str, unidade: str = "") -> str:
        janela.expressao.setPlainText(texto)
        janela.unidade.setText(unidade)
        janela.unidade.textEdited.emit(unidade)
        return janela.estado.text()

    def onde(*chaves: str) -> str:
        abas = {"iteracoes": "ui.aba.graficos", "resultados": "ui.aba.resultados"}
        return "; ".join(t("ui.eq.onde." + c, aba=t(abas.get(c, "ui.aba.modelo"))) for c in chaves)
    assert janela.estado.text() == t("ui.eq.vale", unidade="kPa", onde=onde("corte", "secao", "parede")) and _marcado(janela) == ""
    assert escrever("tau_w.mag") == t("ui.eq.vale", unidade="Pa", onde=onde("parede"))
    assert escrever("dp", "bar") == t("ui.eq.vale", unidade="bar", onde=onde("iteracoes", "resultados"))
    assert escrever("p/(rho*U_m^2)") == t("ui.eq.vale_sem_unidade", onde=onde("corte", "secao", "parede"))
    assert escrever("average(p, inlet)") == t("ui.eq.vale", unidade="Pa", onde=onde("resultados"))
    assert janela.lista.item(0).toolTip() == ""
    for texto, unidade, chave, campos, pedaco in (
            ("p + 😀 u", "", "caractere", {"caractere": "😀"}, "😀"),
            ("p*(u.x + p)", "", "dimensoes", {"a": "m/s", "b": "Pa"}, "u.x + p"),
            ("p +", "", "incompleta", {}, "+"), ("p", "m/s", "outra_unidade", {"unidade": "m/s", "da_equacao": "Pa"}, ""),
            ("2*p_abs", "", "ausente_incompressivel", {"nome": "p_abs"}, "p_abs")):
        assert escrever(texto, unidade) == t("erro.equacao." + chave, **campos) and _marcado(janela) == pedaco, texto
        assert janela.lista.item(0).toolTip() == janela.estado.text() and janela.estado.palette().windowText().color() == COR_ERRO
    escrever("p")
    assert janela.lista.item(0).toolTip() == "" == _marcado(janela) and janela.estado.palette().windowText().color() != COR_ERRO


def test_os_nomes(abrir):
    """Dois iguais ou um vazio não se guardam; mudar de nome e apagar dizem que equação da análise era cada uma."""
    janela = abrir((DINAMICA, MEDIA), "na boca")
    t, guardadas = janela.t, []
    janela.aplicar_fn = lambda: guardadas.append((janela.equacoes(), janela.chamavam_se(), janela.escolhida()))
    aplicar = janela.barra.button(BOTOES.Apply)
    assert janela.escolhida() == "na boca" and janela.expressao.toPlainText() == MEDIA.expressao
    janela.nome.setText("pressão DINÂMICA")
    janela.nome.textEdited.emit(janela.nome.text())
    assert janela.estado.text().split("\n")[0] == t("erro.equacao.nome_repetido") and janela.lista.item(1).text() == "pressão DINÂMICA"
    aplicar.click()
    assert guardadas == [] and janela.motivo_recusa.text() == t("ui.eq.recusa", nome="pressão DINÂMICA", motivo=t("erro.equacao.nome_repetido"))
    janela.accept()
    assert guardadas == [] and janela.isVisible()
    janela.nome.setText("")
    janela.nome.textEdited.emit("")
    assert janela.estado.text().split("\n")[0] == t("erro.equacao.nome_vazio")
    janela.nome.setText("Entrada")
    janela.nome.textEdited.emit("Entrada")
    aplicar.click()
    nova = replace(MEDIA, nome="Entrada")
    assert guardadas == [((DINAMICA, nova), {DINAMICA.nome: DINAMICA.nome, "Entrada": "na boca"}, "Entrada")] and janela.motivo_recusa.isHidden()
    # depois do Apply, os nomes de antes são os que se guardaram
    janela.duplicar.click()
    assert janela.escolhida() == "Entrada 2" and janela.expressao.toPlainText() == MEDIA.expressao
    janela.lista.setCurrentRow(0)
    janela.apagar.click()
    assert janela.escolhida() == "Entrada"
    janela.accept()
    assert guardadas[1:] == [((nova, replace(nova, nome="Entrada 2")), {"Entrada": "Entrada"}, "Entrada")] and not janela.isVisible()


def test_uma_equacao_comprida_demais_nao_se_guarda(abrir):
    janela = abrir((Equacao("a", ""),))
    janela.expressao.setPlainText("1+" * (TAMANHO_MAXIMO // 2) + "1")
    motivo = janela.t("erro.equacao.comprida", maximo=TAMANHO_MAXIMO)
    assert janela.estado.text() == motivo and janela.recusa() == janela.t("ui.eq.recusa", nome="a", motivo=motivo)


@pytest.mark.parametrize("lingua", LINGUAS)
def test_o_nome_de_cada_exemplo_vale(lingua):
    nomes = [Tradutor(lingua)("ui.eq.exemplo." + chave) for chave in exemplos.EXEMPLOS]
    assert len({n.casefold() for n in nomes}) == len(nomes) and all(len(n) <= NOME_MAXIMO and equacao.recusar_nome(n, ()) is None for n in nomes)


def test_os_exemplos_e_o_limite(abrir):
    """O menu de Nova só tem os que servem à análise, e cada um entra já certo; nomes repetidos ganham um número que cabe."""
    janela = abrir()
    t, menu = janela.t, janela.nova.menu().actions()[2:]
    assert [a.text() for a in menu] == [t("ui.eq.exemplo." + c) for c in exemplos.do_catalogo(janela.catalogo)]
    for acao in menu:
        acao.trigger()
        assert janela.escolhida() == acao.text() and janela.lista.currentItem().toolTip() == ""
    menu[0].trigger()
    assert janela.escolhida() == menu[0].text() + " 2"
    comprido = "n" * NOME_MAXIMO
    janela.escrever_nova(comprido)
    janela.escrever_nova(comprido)
    assert janela.escolhida() == "n" * (NOME_MAXIMO - 2) + " 2"
    while janela.nova.isEnabled():
        janela.duplicar.click()
    assert len(janela.equacoes()) == MUITAS and not janela.duplicar.isEnabled() and janela.nova.toolTip() == t("ui.eq.muitas", maximo=MUITAS)
    assert equacao.de_lista(equacao.para_lista(janela.equacoes())) == janela.equacoes()
    janela.apagar.click()
    assert janela.nova.isEnabled() and janela.duplicar.isEnabled()


# ---- na janela principal ----------------------------------------------------------------------------------------------------------------------------
def _escrever(j, qapp, *equacoes: Equacao, escolhida: int = 0) -> None:
    """Pela janela delas, as que a análise à vista passa a ter."""
    j.acao_equacoes.trigger()
    janela = j.janela_equacoes
    while janela.apagar.isEnabled():
        janela.apagar.click()
    for e in equacoes:
        janela.escrever_nova(e.nome, e.expressao, e.unidade)
    janela.lista.setCurrentRow(escolhida)
    janela.barra.button(BOTOES.Ok).click()
    qapp.processEvents()


def _permanente(j, analise, cfd=ENTRADAS, mapa=None) -> NoPermanente:
    """Os dados do que está no disco, lidos à parte da janela."""
    r, pasta = _esperado(cfd), _pasta(j, analise)
    return NoPermanente(r, MalhaLida(r, pasta), pasta, CONVERGE, mapa, lambda: j._ler_historico(*j._que_vale(analise, j._pode_ter_equacoes(analise))))


def _valor(j, analise, e: Equacao, cfd=ENTRADAS) -> float:
    catalogo = catalogo_cfd.do_caso(_esperado(cfd))
    return float(equacao.valores(equacao.conferir(e, catalogo), _permanente(j, analise, cfd), Lugar.FLUIDO, catalogo)[0])


def _mapa(vista) -> Mapa:
    return next(p for p in vista.desenho.pecas if isinstance(p, Mapa))


def _pronto(j, qapp) -> None:
    """A conta da equação à vista e a dos números acabam."""
    for leitor in (j.leitor_equacao, j.leitor_numeros):
        _ate(qapp, lambda: leitor._leitura is None or leitor._leitura.resultado is not None or leitor._leitura.erro is not None, "a conta não acabou")


def _tabela(j, qapp) -> dict[str, str]:
    return dict(_secao(j, qapp, j.t("ui.cfd.sec.equacoes")))


def test_das_teclas_as_tres_abas(j, qapp, monkeypatch, tmp_path):
    imitar(monkeypatch)
    analise = _simulada(j, qapp, tmp_path)
    j.selecionar(analise.id)
    qapp.processEvents()
    t, vista = j.t, j.vista_modelo
    curva, constante = Equacao("queda", "dp", "kPa"), Equacao("Stokes", "rho_p*d_p^2*U_m/(18*mu_m*D)")
    j.abas_centrais.setCurrentIndex(1)
    _escrever(j, qapp, DINAMICA, MEDIA, curva, constante, Equacao("errada", "p + u"))
    # a que estava escolhida aparece: o corte dela na aba Model
    corte, secao, parede = (parametros_campos.do_desenho(onde, DINAMICA.nome) for onde in ("corte", "secao", "parede"))
    assert j.abas_centrais.currentIndex() == 0 and vista.escolha_desenho.currentData() == corte and _desenhos(j)[-3:] == [corte, secao, parede]
    assert vista.escolha_desenho.currentText() == t("ui.des.cfd.equacao.corte", nome=DINAMICA.nome)
    _pronto(j, qapp)
    dados, catalogo = _permanente(j, analise), catalogo_cfd.do_caso(_esperado())
    c = equacao.conferir(DINAMICA, catalogo)
    r = _esperado()
    for chave, onde in ((corte, "corte"), (secao, "secao")):
        _desenhar(j, qapp, chave)
        _pronto(j, qapp)
        certo = desenho_equacao.do_permanente(r, dados.malha, c, catalogo, dados, onde).mapa(Exibicao())
        assert np.array_equal(_mapa(vista).valores, certo.valores) and np.array_equal(_mapa(vista).quadrilateros, certo.quadrilateros)
        assert DINAMICA.nome in vista.titulo.text()
    campos = resultado_escoamento.ler(_pasta(j, analise), r.malha, CONVERGE, r.fluido.por_pressao)
    assert 0.0 < _mapa(vista).valores.max() <= 0.5 * r.fluido.rho * (np.linalg.norm(campos.velocidade, axis=1) ** 2).max() / 1000.0
    _desenhar(j, qapp, parede)
    _pronto(j, qapp)
    assert vista.cena3d is not None and vista.cena3d.escala.nome == DINAMICA.nome and vista.cena3d.escala.unidade == "kPa"
    # a tabela: o que se vê noutra aba, o número de cada uma, e o motivo da que não serve
    linhas = _tabela(j, qapp)
    assert list(linhas) == ["Pressão dinâmica [kPa]", "na boca [Pa]", "queda [kPa]", "Stokes", "errada"]
    assert linhas["Pressão dinâmica [kPa]"] == t("ui.cfd.eq.no_modelo")
    for e, nome in ((MEDIA, "na boca [Pa]"), (curva, "queda [kPa]"), (constante, "Stokes")):
        assert float(linhas[nome]) == _valor(j, analise, e), nome
    f, caso = r.fluido, r.caso
    assert float(linhas["Stokes"]) == pytest.approx(catalogo_cfd.constantes(r)["rho_p"] * (caso.d_p_um * 1.0e-6) ** 2 * f.u / (18.0 * f.mu * f.d), rel=1.0e-12)
    assert linhas["errada"] == t("erro.equacao.vetor_com_escalar")
    # o gráfico da que muda com as iterações
    chave = grafico.chave(grafico.ITERACOES, "queda")
    texto = _graficar(j, qapp, chave)
    linha, = j.graficos.tela.figura.axes[0].get_lines()
    h = j._ler_historico(*j._que_vale(analise, r))
    assert linha.get_ydata().tolist() == pytest.approx((h.p_entrada * r.fluido.por_pressao / 1000.0).tolist(), rel=1.0e-15)
    assert linha.get_xdata().tolist() == h.iteracao.tolist() and repr(float(linha.get_ydata()[-1])) in texto
    assert j.graficos.tipo.currentText() == t("ui.graf.tipo.cfd_equacao_iteracoes", nome="queda")


def test_a_escolhida_abre_na_aba_que_a_mostra(j, qapp, monkeypatch, tmp_path):
    imitar(monkeypatch)
    analise = _simulada(j, qapp, tmp_path)
    j.selecionar(analise.id)
    qapp.processEvents()
    todas = DINAMICA, MEDIA, Equacao("resíduo", "log10(res_p)"), Equacao("na parede", "tau_w.mag")
    for escolhida, aba, a_vista, qual in ((1, 1, lambda: j.resultados.variavel.currentText(), j.t("ui.cfd.sec.equacoes")),
                                          (2, 2, lambda: j.graficos.tipo.currentData(), grafico.chave(grafico.ITERACOES, "resíduo")),
                                          (3, 0, lambda: j.vista_modelo.escolha_desenho.currentData(), "equacao_parede:na parede")):
        _escrever(j, qapp, *todas, escolhida=escolhida)
        assert (j.abas_centrais.currentIndex(), a_vista()) == (aba, qual)
    # aberta pelo botão da aba Model, a janela começa na que se vê
    j.vista_modelo.botao_equacoes.click()
    assert j.janela_equacoes.escolhida() == "na parede"
    j.janela_equacoes.reject()
    assert parametros_campos.equacoes_de(analise.campos) == todas


def test_mudar_de_nome_leva_o_desenho_e_a_faixa(j, qapp, monkeypatch, tmp_path):
    imitar(monkeypatch)
    analise = _simulada(j, qapp, tmp_path)
    j.selecionar(analise.id)
    _escrever(j, qapp, DINAMICA)
    _desenhar(j, qapp, "equacao_secao:Pressão dinâmica")
    _pronto(j, qapp)
    j.vista_modelo._por_faixa(FaixaPedida(maximo=0.25))
    assert _mapa(j.vista_modelo).faixa.maximo == 0.25
    j.acao_equacoes.trigger()
    janela = j.janela_equacoes
    assert janela.escolhida() == DINAMICA.nome
    janela.nome.setText("q")
    janela.nome.textEdited.emit("q")
    janela.barra.button(BOTOES.Apply).click()
    qapp.processEvents()
    _pronto(j, qapp)
    assert j.vista_modelo.escolha_desenho.currentData() == "equacao_secao:q" and _mapa(j.vista_modelo).faixa.maximo == 0.25
    assert analise.campos["faixas"] == {"equacao_secao:q": {"maximo": 0.25}} and janela.isVisible()
    # apagá-la leva a faixa, e a aba volta a um desenho do programa
    janela.apagar.click()
    janela.barra.button(BOTOES.Ok).click()
    qapp.processEvents()
    assert analise.campos == {} and not any(d.startswith("equacao_") for d in _desenhos(j)) and j.vista_modelo.escolha_desenho.currentData() in _desenhos(j)
    assert j.resultados.variavel.findText(j.t("ui.cfd.sec.equacoes")) == -1


def test_vao_no_projeto_e_nao_desatualizam_a_conta(j, qapp, monkeypatch, tmp_path):
    imitar(monkeypatch)
    analise = _simulada(j, qapp, tmp_path)
    j.selecionar(analise.id)
    assert j.salvar_projeto()
    _escrever(j, qapp, DINAMICA, MEDIA, escolhida=1)
    _pronto(j, qapp)
    antes = _tabela(j, qapp)
    assert j.alterado() and j.calculo_valido(analise) is not None and j.salvar_projeto()
    gravado = json.loads(j.caminho.read_text("utf-8"))
    assert [a["campos"] for a in gravado["analises"] if a["id"] == analise.id] == [{"equacoes": equacao.para_lista((DINAMICA, MEDIA))}]
    j.abrir_arquivo(j.caminho)
    qapp.processEvents()
    j.selecionar(analise.id)
    j.recalcular_analise()
    qapp.processEvents()
    _pronto(j, qapp)
    assert _tabela(j, qapp) == antes and "equacao_corte:Pressão dinâmica" in _desenhos(j)
    # noutra língua, as três abas e a janela
    for lingua in LINGUAS:
        j.definir_idioma(lingua)
        qapp.processEvents()
        _pronto(j, qapp)
        assert _tabela(j, qapp)["Pressão dinâmica [kPa]"] == j.t("ui.cfd.eq.no_modelo") and j.acao_equacoes.text() == j.t("ui.acao.equacoes_cfd")
        assert j.vista_modelo.botao_equacoes.text() == j.t("ui.eq.botao")


def test_sem_malha_e_sem_escoamento(j, qapp, monkeypatch, tmp_path):
    """Sem malha não há variáveis; sem escoamento escrevem-se, e só as de constantes dão um número."""
    imitar(monkeypatch)
    analise = _pronta(j, qapp, tmp_path)
    t = j.t
    j.selecionar(analise.depende_de[0])
    qapp.processEvents()
    assert not j.acao_equacoes.isEnabled() and j.vista_modelo.botao_equacoes.isHidden()
    j.abrir_equacoes()
    assert j.janela_equacoes is None
    j.selecionar(analise.id)
    qapp.processEvents()
    assert j.acao_equacoes.isEnabled() and not j.vista_modelo.botao_equacoes.isHidden()
    _escrever(j, qapp, DINAMICA, MEDIA, Equacao("q", "0.5*rho*U_m^2", "kPa"), escolhida=1)
    _pronto(j, qapp)
    f, linhas = _esperado().fluido, _tabela(j, qapp)
    assert float(linhas["q [kPa]"]) == pytest.approx(0.5 * f.rho * f.u ** 2 / 1000.0, rel=1.0e-14) and linhas["na boca [Pa]"] == t("ui.cfd.eq.sem_escoamento")
    assert not any(d.startswith("equacao_") for d in _desenhos(j)) and j.abas_centrais.currentIndex() == 1


def test_um_arquivo_que_nao_se_le(j, qapp, monkeypatch, tmp_path):
    """Só a equação que o usa se queixa dele, na aba Model e na tabela."""
    imitar(monkeypatch)
    analise = _simulada(j, qapp, tmp_path)
    j.selecionar(analise.id)
    qapp.processEvents()
    arquivo = _pasta(j, analise) / str(CONVERGE) / PRESSAO
    arquivo.write_bytes(arquivo.read_bytes()[:200])
    _escrever(j, qapp, DINAMICA, Equacao("cp", "p/(rho*U_m^2)"), MEDIA, Equacao("média", "average(u.x)"))
    _pronto(j, qapp)
    assert j.vista_modelo._com_cores is not None
    _desenhar(j, qapp, "equacao_corte:cp")
    _pronto(j, qapp)
    titulo = j.vista_modelo.titulo.text()
    assert titulo.startswith(j.t("ui.des.erro_equacao", nome="cp", erro="").rstrip()) and str(arquivo.parent) in titulo
    assert not j.vista_modelo.botao_exportar.isEnabled()
    linhas = _tabela(j, qapp)
    assert str(arquivo.parent) in linhas["na boca [Pa]"] and float(linhas["média [m/s]"]) == _valor(j, analise, Equacao("média", "average(u.x)"))


def test_enquanto_a_malha_se_refaz_nada_se_le(j, qapp, monkeypatch, tmp_path):
    imitar(monkeypatch)
    analise = _simulada(j, qapp, tmp_path)
    j.selecionar(analise.id)
    _escrever(j, qapp, DINAMICA, MEDIA)
    _pronto(j, qapp)
    linhas, desenhos = _tabela(j, qapp), _desenhos(j)
    j.espera.clear()
    try:
        assert j.gerar_malha(analise.id)
        assert not j.leitor_equacao._linhas and not j.leitor_numeros._linhas and j._aberto is None
        j._mostrar_selecao()
        assert _tabela(j, qapp)["na boca [Pa]"] == j.t("ui.cfd.eq.sem_escoamento") and not any(d.startswith("equacao_") for d in _desenhos(j))
        assert not j.leitor_equacao._linhas and j._aberto is None
    finally:
        j.espera.set()
    _esperar(j, qapp)
    assert linhas != _tabela(j, qapp) and desenhos != _desenhos(j)


# ---- com a erosão, e no relatório --------------------------------------------------------------------------------------------------------------------
def test_a_erosao_numa_equacao_e_o_relatorio(j, qapp, monkeypatch, tmp_path):
    """E_disc é o mapa do programa, E_rate a taxa por ano, e o relatório leva cada equação com o texto dela e o número."""
    imitar(monkeypatch)
    analise = _erodida(j, qapp, tmp_path)
    d = _dados(j, analise, FOLGADO)
    pico, ano = Equacao("pico", "maximum(E_disc, target)", "mm/ton"), Equacao("por ano", "maximum(E_rate, wall)", "mm/year")
    _escrever(j, qapp, Equacao("mapa", "E_disc", "mm/ton"), pico, ano)
    _pronto(j, qapp)
    linhas = _tabela(j, qapp)
    assert float(linhas["pico [mm/ton]"]) == pytest.approx(saidas.mm_por_ton(d.gravada.numeros.pico.e_lm), rel=1.0e-12)
    maior = float(d.mapa()[1].no_disco.max())
    assert float(linhas["por ano [mm/year]"]) == pytest.approx(resultado_areia.perda(maior, d.conta.caso).mm_ano, rel=1.0e-12)
    # o relatório espera pelos números, também quando a janela ainda não os tem
    j._largar_leituras()
    conteudo = j._conteudo_do_relatorio(analise, j.dados_da_erosao(analise, j._pode_ter_equacoes(analise)))
    secao = dict(conteudo.escoamento[j.t("ui.cfd.sec.equacoes")])
    assert float(secao["pico: maximum(E_disc, target) [mm/ton]"]) == float(linhas["pico [mm/ton]"])
    assert secao["mapa: E_disc [mm/ton]"] == j.t("ui.cfd.eq.no_modelo")
    assert "pico: maximum(E_disc, target) [mm/ton]" in relatorio_cfd.pagina(conteudo, j.t)


# ---- no tempo ----------------------------------------------------------------------------------------------------------------------------------------
def test_no_tempo(j, qapp, monkeypatch, tmp_path, respostas):  # noqa: F811
    """Cada instante, com a barra deles; a média no tempo; o gráfico; e na tabela a média das iterações e a do tempo, cada uma com o seu nome."""
    imitar(monkeypatch)
    analise = _no_tempo(j, qapp, tmp_path)
    pastas, velocidade = _com_velocidades(j, analise)
    t, vista, r = j.t, j.vista_modelo, _esperado(CASO)
    modulo, media, queda = Equacao("módulo", "u.mag"), Equacao("média de u", "time_average(u.mag)"), Equacao("queda média", "time_average(dp)")
    _escrever(j, qapp, modulo, media, queda, Equacao("dp", "dp"))
    _pronto(j, qapp)
    vista.cores_campo.modos[POR_CELULA].trigger()                # uma cor por célula: cada uma confere-se contra o valor dela
    _desenhar(j, qapp, "equacao_instantes:módulo")
    _pronto(j, qapp)
    assert not vista.barra.isHidden()
    tempos = tuple(k * j.tempo_que_vale(analise, r).quadro for k in range(len(pastas)))
    catalogo = catalogo_cfd.do_caso(r)
    certo = list(desenho_equacao.dos_instantes(r, MalhaLida(r, _pasta(j, analise)), equacao.conferir(modulo, catalogo), catalogo, pastas, tempos))[-1]
    for k in (0, 7, len(pastas) - 1):
        vista.barra.cursor.setValue(k)
        assert _cores(vista) == _cores_de(certo.valores[k], float(certo.valores.min()), float(certo.valores.max())), k
        assert np.array_equal(certo.valores[k], velocidade[k])
    _desenhar(j, qapp, "equacao_instantes:média de u")
    _pronto(j, qapp)
    assert vista.barra.isHidden() and t("des.nota.cfd_equacao_janela") in vista.notas.text()
    # os outros desenhos dela são os do permanente, e dizem-no
    for onde, nota in (("corte", "des.nota.cfd_equacao_permanente"), ("parede", "des3d.nota.cfd_equacao_permanente")):
        _desenhar(j, qapp, f"equacao_{onde}:módulo")
        _pronto(j, qapp)
        assert t(nota) in vista.notas.text()
    linhas = _tabela(j, qapp)
    nome = "queda média [Pa]"
    g, h = j.tempo_que_vale(analise, r), j._ler_historico(*j._que_vale(analise, r))
    assert float(linhas[t("ui.cfd.eq.nas_iteracoes", nome=nome)]) == pytest.approx(float(np.mean(h.p_entrada)) * r.fluido.por_pressao, rel=1.0e-12)
    # um número que só muda ao longo do cálculo tem os dois: o do permanente, na última iteração, e a média no tempo, que é a que o gráfico diz
    assert float(linhas[t("ui.cfd.eq.no_permanente", nome="dp [Pa]")]) == pytest.approx(float(h.p_entrada[-1]) * r.fluido.por_pressao, rel=1.0e-12)
    assert linhas[t("ui.cfd.eq.media_no_tempo", nome="dp [Pa]")] == linhas[t("ui.cfd.eq.no_tempo", nome=nome)]
    # a do tempo é a média do programa, que conta dos mesmos instantes
    assert float(linhas[t("ui.cfd.eq.no_tempo", nome=nome)]) == pytest.approx(g.numeros.queda.media * r.fluido.por_pressao, rel=1.0e-3)
    texto = _graficar(j, qapp, grafico.chave(grafico.TEMPO, "dp"))
    figura = j.graficos.tela.figura
    traco, da_media = figura.axes[0].get_lines()
    assert set(da_media.get_ydata()) == {float(linhas[t("ui.cfd.eq.no_tempo", nome=nome)])} and repr(float(da_media.get_ydata()[0])) in texto
    assert len(traco.get_xdata()) == len(j._ler_historico_no_tempo(_pasta(j, analise), g))
    # sem a pasta de um instante, o desenho diz qual falta
    j._largar_leituras()
    (pastas[3] / VELOCIDADE).unlink()
    j._mostrar_selecao()
    _desenhar(j, qapp, "equacao_instantes:módulo")
    _pronto(j, qapp)
    assert str(pastas[3]) in vista.titulo.text() and tempo_disco.PASTA in vista.titulo.text()
