"""A PREPARAÇÃO DO CFD PELA TELA (regra 3): a janela principal real abre a análise pelo menu Tools, com base numa rota, num
riser ou num componente, escolhe o ponto quente, Calcula, e a régua LÊ o que a tela mostra (o resumo, a aba Results, o
Properties, a aba Model, o Messages) contra o domínio (core/cfd/, refeito à mão em test_cfd_*.py). Também com o MOUSE de
verdade: o clique no número de um ponto quente, que faz dele o alvo, e o arraste de uma cota do corte. E a base que muda, a
ida e volta no arquivo e a troca de língua."""
from __future__ import annotations

import copy
import dataclasses
import math

import pytest
from PyQt6.QtCore import QPoint, Qt
from PyQt6.QtTest import QTest

from core import analises as an
from core.cfd import desenho, dominio
from core.cfd.caso_cfd import CasoCFD, Identidade
from core.dnv import riser as riser_dnv
from core.dnv import rota as rota_dnv
from core.dnv.caso import Caso
from core.geometria import riser as rg
from core.geometria import rota as rotag
from core.geometria.primitivas import Cota
from gui.tipos import linhas_cfd
from gui.widgets.formatacao import textos_avisos
from idiomas import LINGUAS, Tradutor
from tests.unit.test_janela_analises import _abrir, _avisos, _calcular, _erosao, _exatos, _secao, _telas
from tests.unit.test_janela_riser import BASE as FLEXIVEL
from tests.unit.test_janela_riser import _abrir_riser, _digitar_catenaria
from tests.unit.test_janela_rota import NOS, _abrir_rota
from tests.unit.test_janela_rota_arranjo import _arrastar, _centro_do_texto, _cotas, _textos

CURVA = Caso(componente="curva", d=0.15, v_ls=3.0, v_gs=8.0, carga_areia=2.0, h_solda=0.003, alfa_sonda=30.0)
INICIAIS = CasoCFD().para_dict()
TE = Identidade("no", 3, "te_cego")
DA_MALHA = ["malha_corte", "malha_secao", "malha_3d"]     # os desenhos da malha: test_janela_cfd_malha.py


def _rota(j, qapp, calcular=True):
    """A rota de test_janela_rota.py (sonda, curva, tê cego), pelo menu, sobre uma análise de erosão."""
    base = _erosao(j, qapp, CURVA)
    dialogo = _abrir_rota(j, qapp)
    dialogo.nos.definir(NOS)
    if calcular:
        dialogo.botao_calcular.click()
        assert dialogo.erro is None
    dialogo.accept()
    qapp.processEvents()
    return base, j.analise(dialogo.id_analise)


def _riser(j, qapp, r_do_perfil=False):
    base = _erosao(j, qapp, FLEXIVEL)
    dialogo = _abrir_riser(j, qapp)
    _digitar_catenaria(dialogo)
    dialogo.r_do_perfil.setChecked(r_do_perfil)
    dialogo.botao_calcular.click()
    dialogo.accept()
    qapp.processEvents()
    return base, j.analise(dialogo.id_analise)


def _esperado_da_rota(cfd=None, nos=NOS):
    """A mesma conta, pelo domínio, sem a tela."""
    rota = rotag.validar({"linha": "producao", "nos": copy.deepcopy(nos)})
    return dominio.calcular(cfd or CasoCFD(), rota, rota_dnv.calcular(rota, CURVA))


def _nova_cfd(j, qapp, base, entradas=None):
    """A janela com a base escolhida: (a análise guardada, a janela), depois do Calcular e do OK."""
    dialogo = _abrir(j, qapp, an.TIPO_CFD)
    dialogo.base.setCurrentIndex(dialogo.base.findData(base.id))
    dialogo.preencher({**INICIAIS, **(entradas or {})})
    dialogo.botao_calcular.click()
    qapp.processEvents()
    assert dialogo.erro is None, dialogo.situacao.text()
    dialogo.accept()
    qapp.processEvents()
    return j.analise(dialogo.id_analise), dialogo


def _mostrar(j, qapp, desenho_: str) -> None:
    j.abas_centrais.setCurrentIndex(0)
    caixa = j.vista_modelo.escolha_desenho
    assert caixa.isVisibleTo(j) and caixa.findData(desenho_) >= 0
    caixa.setCurrentIndex(caixa.findData(desenho_))
    qapp.processEvents()


def _desenhos(j) -> list[str]:
    caixa = j.vista_modelo.escolha_desenho
    return [caixa.itemData(i) for i in range(caixa.count())]


def _nomes_da_lista(dialogo) -> list[str]:
    return [dialogo.lista.itemText(i) for i in range(dialogo.lista.count())]


def _clicar(qapp, vista, item, tremor=QPoint(0, 0)) -> None:
    viewport, de = vista.vista.viewport(), _centro_do_texto(vista, item)
    QTest.mousePress(viewport, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, de)
    if not tremor.isNull():
        QTest.mouseMove(viewport, de + tremor)
    QTest.mouseRelease(viewport, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, de + tremor)
    qapp.processEvents()
    qapp.processEvents()   # o alvo novo espera o Qt sair do evento do mouse


# ---- a rota --------------------------------------------------------------------------------------------------------
def test_sobre_uma_rota(janela_principal, qapp):
    j, t = janela_principal, janela_principal.t
    _base, rota = _rota(j, qapp)
    r = _esperado_da_rota(CasoCFD(alvo=TE))
    dialogo = _abrir(j, qapp, an.TIPO_CFD)
    # a rota e a análise de erosão servem de base; a lista já tem os pontos da rota calculada, na ordem do domínio
    dialogo.base.setCurrentIndex(dialogo.base.findData(rota.id))
    assert _nomes_da_lista(dialogo) == [t("ui.cfd.alvo_automatico"), *(linhas_cfd.nome_do_ponto(p, t) for p in r.registro)]
    assert dialogo.situacao_lista.text() == t("ui.cfd.lista.ordem", n=len(r.registro))
    dialogo.lista.setCurrentIndex(dialogo.opcoes.index(TE))
    dialogo.botao_calcular.click()
    qapp.processEvents()
    assert dialogo.erro is None and dialogo.alvo_escolhido() == TE
    dom = r.dominio
    resumo = [(t("ui.cfd.res.alvo"), f"#{r.alvo.posicao} · {t('ui.rota.item.no', n=3, componente='te_cego')}"),
              (t("ui.cfd.res.motivo"), t("ui.cfd.motivo." + r.alvo.motivo)),
              (t("ui.cfd.res.parede"), t("ui.cfd.parede.fundo_cego")), (t("ui.cfd.res.montante"), repr(dom.l_montante)),
              (t("ui.cfd.res.l_alvo"), repr(dom.l_alvo)), (t("ui.cfd.res.jusante"), repr(dom.l_jusante)),
              (t("ui.cfd.res.total"), repr(dom.linha.comprimento))]
    print(resumo)
    assert _exatos(dialogo.tabela) == resumo
    dialogo.accept()
    qapp.processEvents()
    analise = j.analise(dialogo.id_analise)
    assert analise.depende_de == [rota.id] and analise.entradas == {**INICIAIS, "alvo": TE.para_dict()}
    assert j.estado(analise) == an.CALCULADA and j.mensagens.mensagens
    assert _avisos(j, analise) == textos_avisos(r.avisos, t) and r.avisos
    # a aba Results: o resumo, o registro inteiro com a perda de cada ponto, os comprimentos
    assert _secao(j, qapp, t("ui.cfd.sec.alvo")) == resumo
    registro = _secao(j, qapp, t("ui.cfd.sec.registro"))
    assert [v for _n, v in registro] == [repr(p.e_ly_mm_ano) for p in r.registro]
    comprimentos = dict(_secao(j, qapp, t("ui.cfd.sec.comprimentos")))
    assert comprimentos[t("ui.cfd.comp.particula")] == repr(r.comprimentos.l_particula)
    pecas = _secao(j, qapp, t("ui.cfd.sec.pecas"))
    assert [v for _n, v in pecas] == [repr(p.s1 - p.s0) for p in dom.pecas()]
    # o Properties: as entradas que a rota não usa (a deflexão, o sentido) não aparecem
    entradas = t("ui.prop.grupo.entradas")
    assert j.propriedades.valor(entradas, t("ui.cfd.base")) == j.nome_analise(rota)
    assert j.propriedades.valor(entradas, t("ui.cfd.alvo")) == t("ui.rota.item.no", n=3, componente="te_cego")
    assert j.propriedades.valor(entradas, t("ui.cfd.deflexao")) is None is j.propriedades.valor(entradas, t("ui.cfd.sentido"))
    assert j.propriedades.valor_exato(t("ui.prop.grupo.resultados"), t("ui.cfd.res.total")) == repr(dom.linha.comprimento)
    # a árvore e as abas: a análise debaixo da rota; sem gráfico próprio
    assert j.itens[analise.id].parent() is j.itens[rota.id]
    assert j.graficos.situacao.text() == t("ui.graf.sem_grafico_tipo", tipo=t("ui.analise.tipo.cfd"))


def test_os_desenhos_do_dominio(janela_principal, qapp):
    j, t = janela_principal, janela_principal.t
    _base, rota = _rota(j, qapp)
    _nova_cfd(j, qapp, rota, {"alvo": TE.para_dict()})
    r = _esperado_da_rota(CasoCFD(alvo=TE))
    vista = j.vista_modelo
    alvo = linhas_cfd.nome_do_ponto(r.alvo, t)
    assert _desenhos(j) == ["registro", "corte", "vista3d", *DA_MALHA]
    _mostrar(j, qapp, "registro")
    assert vista.titulo.text() == t("ui.des.titulo_cfd_registro", alvo=alvo)
    numeros = {i: x.text() for i, x in _textos(vista).items() if i.startswith("quente:")}
    assert numeros[desenho.ident_ponto(r.alvo)] == t("des.cfd.alvo", n=r.alvo.posicao)
    assert set(numeros) == {i for i in (getattr(p, "ident", "") for p in desenho.desenhar_registro(r).pecas)
                            if i.startswith("quente:")}
    assert vista.legenda.rowCount() == 1 + len(r.registro) and t("des.nota.cfd_cores") in vista.notas.text()
    _mostrar(j, qapp, "corte")
    assert vista.titulo.text() == t("ui.des.titulo_cfd_corte", alvo=alvo)
    textos = _textos(vista)
    cota = textos[desenho.ident_corte("cota:jusante", r.alvo)].text()
    assert cota == f"{t('des.cota.cfd.jusante')} = {t.numero(r.dominio.l_jusante)} m"
    assert textos[desenho.ident_corte("alvo", r.alvo)].text() == t("des.cfd.alvo_componente_no", n=r.alvo.posicao,
                                                                   componente="te_cego", no=3)
    assert not vista.em_3d() and vista.botao_exportar.isEnabled()
    _mostrar(j, qapp, "vista3d")
    assert vista.titulo.text() == t("ui.des.titulo_cfd_3d", alvo=alvo) and vista.em_3d()
    assert vista.botao_restaurar.isHidden()


def test_a_base_nao_calculada_entra_na_conta(janela_principal, qapp):
    """Com a rota só guardada, a lista tem uma linha e diz por quê; o Calcular calcula a rota antes e enche a lista."""
    j, t = janela_principal, janela_principal.t
    base, rota = _rota(j, qapp, calcular=False)
    assert j.estado(rota) == an.NAO_CALCULADA
    dialogo = _abrir(j, qapp, an.TIPO_CFD)
    dialogo.base.setCurrentIndex(dialogo.base.findData(rota.id))
    assert _nomes_da_lista(dialogo) == [t("ui.cfd.alvo_automatico")]
    assert dialogo.situacao_lista.text() == t("ui.cfd.lista.sem_conta")
    dialogo.botao_calcular.click()
    qapp.processEvents()
    assert dialogo.erro is None and j.estado(rota) == j.estado(base) == an.CALCULADA
    r = _esperado_da_rota()
    assert len(_nomes_da_lista(dialogo)) == 1 + len(r.registro) and dialogo.alvo_escolhido() is None
    assert _telas(dialogo.tabela)[0][1] == linhas_cfd.nome_do_ponto(r.registro[0], t)   # o automático: o primeiro
    dialogo.accept()


def test_so_o_ok_convida_a_calcular(janela_principal, qapp):
    j, t = janela_principal, janela_principal.t
    _base, rota = _rota(j, qapp)
    dialogo = _abrir(j, qapp, an.TIPO_CFD)
    dialogo.base.setCurrentIndex(dialogo.base.findData(rota.id))
    dialogo.accept()
    qapp.processEvents()
    analise = j.analise(dialogo.id_analise)
    vista = j.vista_modelo
    assert j.estado(analise) == an.NAO_CALCULADA and vista.titulo.text() == t("ui.des.cfd.sem_conta")
    assert vista.escolha_desenho.isHidden() and not vista.botao_exportar.isEnabled() and vista.desenho is None
    j.recalcular_analise()
    qapp.processEvents()
    assert vista.desenho is not None and vista.titulo.text() != t("ui.des.cfd.sem_conta")


# ---- o mouse ---------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("tremor", [QPoint(0, 0), QPoint(2, 1)], ids=["parado", "com_a_mao_tremendo"])
def test_o_clique_num_numero_escolhe_o_alvo(janela_principal, qapp, tremor):
    j, t = janela_principal, janela_principal.t
    _base, rota = _rota(j, qapp)
    analise, _ = _nova_cfd(j, qapp, rota)
    r = _esperado_da_rota()
    outro = next(p for p in r.registro if p.identidade != r.alvo.identidade)
    vista = j.vista_modelo
    _mostrar(j, qapp, "registro")
    _clicar(qapp, vista, _textos(vista)[desenho.ident_ponto(outro)], tremor)
    assert analise.entradas["alvo"] == outro.identidade.para_dict() and j.estado(analise) == an.CALCULADA
    assert j.calculos[analise.id].resultado.alvo.identidade == outro.identidade
    assert vista.titulo.text() == t("ui.des.titulo_cfd_registro", alvo=linhas_cfd.nome_do_ponto(outro, t))
    assert analise.desenho == {}   # um clique não é um arraste: nada saiu do lugar
    # um clique no alvo não calcula de novo, e o número fica onde estava
    versao, numero = j.calculos[analise.id].versao, _textos(vista)[desenho.ident_ponto(outro)]
    lugar = numero.deslocamento()
    _clicar(qapp, vista, numero, tremor)
    assert j.calculos[analise.id].versao == versao
    assert _textos(vista)[desenho.ident_ponto(outro)].deslocamento() == lugar


def test_arrastar_um_numero_nao_muda_o_alvo(janela_principal, qapp):
    j = janela_principal
    _base, rota = _rota(j, qapp)
    analise, _ = _nova_cfd(j, qapp, rota)
    r = _esperado_da_rota()
    outro = next(p for p in r.registro if p.identidade != r.alvo.identidade)
    vista, ident = j.vista_modelo, desenho.ident_ponto(outro)
    _mostrar(j, qapp, "registro")
    texto = _textos(vista)[ident]
    de = _centro_do_texto(vista, texto)
    _arrastar(qapp, vista.vista.viewport(), de, de + QPoint(-40, 30))
    qapp.processEvents()
    assert analise.entradas == INICIAIS and list(analise.desenho["rotulos"]) == [ident]


def test_cada_corte_tem_o_seu_arranjo(janela_principal, qapp):
    """A linha da cota de jusante arrastada no corte do tê: fica no arranjo dele, e o corte da curva não a herda; Reset
    layout a devolve."""
    j = janela_principal
    _base, rota = _rota(j, qapp)
    analise, _ = _nova_cfd(j, qapp, rota, {"alvo": TE.para_dict()})
    vista = j.vista_modelo
    _mostrar(j, qapp, "corte")
    te = j.calculos[analise.id].resultado.alvo
    ident = desenho.ident_corte("cota:jusante", te)
    cota = _cotas(vista)[ident]
    automatico = cota.deslocamento()
    meio = vista.vista.mapFromScene(cota.meio())
    _arrastar(qapp, vista.vista.viewport(), meio, meio + QPoint(25, 25))
    assert list(analise.desenho["cotas"]) == [ident] and _cotas(vista)[ident].deslocamento() != automatico
    curva = next(p for p in j.calculos[analise.id].resultado.registro if p.identidade.componente == "curva")
    j.escolher_alvo_cfd(analise.id, curva.identidade)
    qapp.processEvents()
    assert vista.escolha_desenho.currentData() == "corte"
    esperado = {c.ident: c.deslocamento for c in vista.desenho.pecas if isinstance(c, Cota)}
    assert {i: c.deslocamento() for i, c in _cotas(vista).items()} == pytest.approx(esperado)
    j.escolher_alvo_cfd(analise.id, TE)
    qapp.processEvents()
    assert _cotas(vista)[ident].deslocamento() == pytest.approx(analise.desenho["cotas"][ident])
    assert _cotas(vista)[ident].deslocamento() != pytest.approx(automatico)
    vista.botao_restaurar.click()
    qapp.processEvents()
    assert analise.desenho == {} and _cotas(vista)[ident].deslocamento() == pytest.approx(automatico)


# ---- as outras bases ---------------------------------------------------------------------------------------------------
def _visiveis(dialogo) -> tuple[bool, ...]:
    """(a deflexão, o sentido, a perna cega, as duas medidas do cordão com a nota delas)."""
    cordao = {campo.isVisibleTo(dialogo) for campo in (dialogo.caixas["h_cordao"], dialogo.caixas["alfa_cordao"],
                                                       dialogo.marcas["h_cordao"], dialogo.nota_cordao)}
    assert len(cordao) == 1
    return dialogo.deflexao.isVisibleTo(dialogo), dialogo.sentido.isVisibleTo(dialogo), dialogo.perna.isVisibleTo(dialogo), *cordao


def test_cada_base_mostra_os_campos_que_usa(janela_principal, qapp):
    j, t = janela_principal, janela_principal.t
    curva, rota = _rota(j, qapp)
    flexivel, riser = _riser(j, qapp)
    te = _erosao(j, qapp, dataclasses.replace(CURVA, componente="te_cego"))
    solda = _erosao(j, qapp, dataclasses.replace(CURVA, componente="solda_face"))
    choke = _erosao(j, qapp, dataclasses.replace(CURVA, componente="choke_galeria"))
    dialogo = _abrir(j, qapp, an.TIPO_CFD)
    bases = [dialogo.base.itemData(i) for i in range(dialogo.base.count())]
    assert bases == [curva.id, rota.id, flexivel.id, riser.id, te.id, solda.id] and choke.id not in bases
    tamanho = dialogo.size()
    # a rota de test_janela_rota.py tem uma sonda, uma curva e um tê cego
    for base, campos in ((curva, (True, False, False, False)), (rota, (False, False, True, False)),
                         (flexivel, (True, False, False, False)), (riser, (False, True, False, False)),
                         (te, (False, False, True, False)), (solda, (False, False, False, True))):
        dialogo.base.setCurrentIndex(dialogo.base.findData(base.id))
        qapp.processEvents()
        assert _visiveis(dialogo) == campos, base.tipo
        assert dialogo.size() == tamanho   # trocar a base não muda o tamanho da janela
    dialogo.reject()
    # o mesmo no Properties
    entradas = t("ui.prop.grupo.entradas")
    for base, campos in ((curva, (True, False)), (riser, (False, True))):
        _nova_cfd(j, qapp, base)
        lidos = [j.propriedades.valor(entradas, t(c)) is not None for c in ("ui.cfd.deflexao", "ui.cfd.sentido")]
        assert tuple(lidos) == campos


def test_as_medidas_do_cordao_vem_da_base(janela_principal, qapp):
    """Sem a marca «informado», as caixas mostram as da análise de erosão de baixo, e a conta as usa; o valor informado fica."""
    j = janela_principal
    primeira = _erosao(j, qapp, dataclasses.replace(CURVA, componente="solda_face", h_solda=0.003, alfa_solda=45.0))
    outra = _erosao(j, qapp, dataclasses.replace(CURVA, componente="solda_jusante", h_solda=0.004, alfa_solda=None))
    dialogo = _abrir(j, qapp, an.TIPO_CFD)

    def medidas(base=None) -> tuple[float, float]:
        if base is not None:
            dialogo.base.setCurrentIndex(dialogo.base.findData(base.id))
        return dialogo.caixas["h_cordao"].value(), dialogo.caixas["alfa_cordao"].value()

    assert medidas(primeira) == (0.003, 45.0) and medidas(outra) == (0.004, 60.0) and medidas(primeira) == (0.003, 45.0)
    assert not dialogo.caixas["h_cordao"].isEnabled() and dialogo.ler()["h_cordao"] is None is dialogo.ler()["alfa_cordao"]
    dialogo.botao_calcular.click()
    cordao = dialogo.calculo.resultado.dominio.componentes[0].cordao
    assert (cordao.altura, cordao.angulo) == (0.003, math.radians(45.0))
    dialogo.marcas["h_cordao"].setChecked(True)
    dialogo.caixas["h_cordao"].setValue(0.005)
    assert medidas(outra) == (0.005, 60.0) and dialogo.ler()["h_cordao"] == 0.005
    dialogo.marcas["h_cordao"].setChecked(False)
    assert medidas() == (0.004, 60.0) and dialogo.ler()["h_cordao"] is None
    dialogo.reject()


def test_trocar_a_base_solta_o_alvo_que_ela_nao_tem(janela_principal, qapp):
    """O tê escolhido numa rota: noutra rota que também o tem no nó 3, ele fica; num componente sozinho, volta ao automático."""
    j = janela_principal
    curva, rota = _rota(j, qapp)
    j.selecionar(rota.id)
    j.duplicar_analise()
    qapp.processEvents()
    copia = j.analise(j.id_selecionado)
    j.recalcular_analise()
    dialogo = _abrir(j, qapp, an.TIPO_CFD)
    dialogo.base.setCurrentIndex(dialogo.base.findData(rota.id))
    dialogo.lista.setCurrentIndex(dialogo.opcoes.index(TE))
    dialogo.base.setCurrentIndex(dialogo.base.findData(copia.id))
    assert dialogo.alvo_escolhido() == TE
    dialogo.base.setCurrentIndex(dialogo.base.findData(curva.id))
    assert dialogo.alvo_escolhido() is None and dialogo.lista.currentIndex() == 0


@pytest.mark.parametrize("r_do_perfil", [False, True], ids=["mbr_de_projeto", "raio_do_perfil"])
def test_sobre_um_riser(janela_principal, qapp, r_do_perfil):
    """Com o MBR de projeto a perda é uma só: a ordem é a do raio do perfil, sem cor. Com o raio do perfil, a da perda."""
    j, t = janela_principal, janela_principal.t
    _base, riser = _riser(j, qapp, r_do_perfil)
    analise, dialogo = _nova_cfd(j, qapp, riser, {"sentido": "descendo"})
    e = rg.validar(riser.entradas)
    r = dominio.calcular(CasoCFD(sentido="descendo"), e, riser_dnv.calcular(e, FLEXIVEL))
    assert analise.entradas["sentido"] == "descendo"
    assert dict(_exatos(dialogo.tabela))[t("ui.cfd.res.total")] == repr(r.dominio.linha.comprimento)
    assert linhas_cfd.pelo_raio(r) is not r_do_perfil
    chave = "ui.cfd.lista.ordem" if r_do_perfil else "ui.cfd.lista.ordem_raio"
    assert dialogo.situacao_lista.text() == t(chave, n=len(r.registro))
    assert _desenhos(j) == ["registro", "corte", "vista3d", *DA_MALHA]
    assert [v for _n, v in _secao(j, qapp, t("ui.cfd.sec.registro"))] == \
        [repr(p.e_ly_mm_ano if r_do_perfil else p.raio) for p in r.registro]
    _mostrar(j, qapp, "registro")
    nota = "des.nota.cfd_cores" if r_do_perfil else "des.nota.cfd_sem_cor_mbr"
    assert bool(j.vista_modelo.cores) is r_do_perfil and t(nota) in j.vista_modelo.notas.text()


def test_sobre_uma_curva_sozinha(janela_principal, qapp):
    """Sem rota, não há registro a desenhar: a caixa tem o corte e a vista 3D, e a escolha lembrada volta com a rota."""
    j, t = janela_principal, janela_principal.t
    curva, rota = _rota(j, qapp)
    da_rota, _ = _nova_cfd(j, qapp, rota)
    _mostrar(j, qapp, "registro")
    analise, dialogo = _nova_cfd(j, qapp, curva, {"deflexao": 45.0})
    assert _desenhos(j) == ["corte", "vista3d", *DA_MALHA]
    r = j.calculos[analise.id].resultado
    assert _telas(dialogo.tabela)[1][1] == t("ui.cfd.motivo.isolado") and t("aviso.cfd.isolado") in _avisos(j, analise)
    assert r.dominio.l_alvo == pytest.approx(r.alvo.raio * 0.7853981633974483, rel=1e-14)
    j.selecionar(da_rota.id)
    qapp.processEvents()
    assert j.vista_modelo.escolha_desenho.currentData() == "registro"


def test_sem_base_no_projeto(janela_principal, qapp):
    j, t = janela_principal, janela_principal.t
    dialogo = _abrir(j, qapp, an.TIPO_CFD)
    assert dialogo.sem_base.isVisible() and dialogo.sem_base.text() == t("ui.cfd.sem_base")
    dialogo.botao_calcular.click()
    qapp.processEvents()
    assert dialogo.situacao.text() == t("ui.ero.erro", erro=t("erro.base.sem_base"))
    dialogo.accept()
    qapp.processEvents()
    assert j.vista_modelo.titulo.text() == t("ui.des.erro", erro=t("erro.base.sem_base"))


# ---- a base que muda -----------------------------------------------------------------------------------------------------
def test_o_alvo_que_sumiu_da_base(janela_principal, qapp):
    """O tê vira uma curva na rota: a análise fica desatualizada; o Recalcular diz que o ponto não está mais lá, sem escolher
    outro em silêncio; a janela o mostra marcado, e outro ponto resolve."""
    j, t = janela_principal, janela_principal.t
    _base, rota = _rota(j, qapp)
    analise, _ = _nova_cfd(j, qapp, rota, {"alvo": TE.para_dict()})
    nos = copy.deepcopy(NOS)
    nos[2]["componente"], nos[2]["r"] = "curva", 3.0
    rota.entradas["nos"] = nos
    j._atualizar_arvore()
    qapp.processEvents()
    assert j.estado(analise) == an.DESATUALIZADA and j.vista_modelo.titulo.text() == t("ui.des.cfd.sem_conta")
    j.recalcular_analise()
    qapp.processEvents()
    motivo = t("erro.cfd.alvo_sumiu", n=3, componente="te_cego")
    assert j.estado(analise) == an.ERRO_CALCULO and j.vista_modelo.titulo.text() == t("ui.des.erro", erro=motivo)
    assert any(motivo in m.texto and m.id_origem == analise.id for m in j.mensagens.mensagens)
    j.editar_analise()
    qapp.processEvents()
    dialogo = j.dialogo_aberto
    marcado = t("ui.cfd.alvo_ausente", nome=t("ui.rota.item.no", n=3, componente="te_cego"))
    assert dialogo.lista.currentText() == marcado and dialogo.alvo_escolhido() == TE
    curva = Identidade("no", 3, "curva")
    dialogo.lista.setCurrentIndex(dialogo.opcoes.index(curva))
    dialogo.botao_calcular.click()
    dialogo.accept()
    qapp.processEvents()
    assert j.estado(analise) == an.CALCULADA
    r = _esperado_da_rota(CasoCFD(alvo=curva), nos)
    assert j.calculos[analise.id].resultado.dominio.linha.comprimento == r.dominio.linha.comprimento
    assert j.vista_modelo.titulo.text().endswith(linhas_cfd.nome_do_ponto(r.alvo, t))


# ---- o arquivo e as línguas ------------------------------------------------------------------------------------------------
def test_ida_e_volta_no_arquivo(janela_principal, qapp, tmp_path):
    j = janela_principal
    _base, rota = _rota(j, qapp)
    entradas = {"alvo": TE.para_dict(), "l_jusante_d": 12.5, "l_alvo_d": None, "n_tempos": 6.0}
    analise, _ = _nova_cfd(j, qapp, rota, entradas)
    caminho = tmp_path / "p.erate"
    assert j._gravar(caminho)
    j.novo_projeto()
    j.abrir_arquivo(caminho)
    qapp.processEvents()
    lida = j.analise(analise.id)
    assert (lida.tipo, lida.entradas, lida.depende_de) == (an.TIPO_CFD, {**INICIAIS, **entradas}, [rota.id])
    j.selecionar(lida.id)
    j.editar_analise()
    qapp.processEvents()
    dialogo = j.dialogo_aberto
    assert dialogo.ler() == lida.entradas and dialogo.base_id() == rota.id
    # sem a conta da base, a lista tem o automático e o ponto guardado
    assert _nomes_da_lista(dialogo) == [j.t("ui.cfd.alvo_automatico"), j.t("ui.rota.item.no", n=3, componente="te_cego")]
    assert [nome for nome, m in dialogo.marcas.items() if m.isChecked()] == ["l_jusante_d"]
    dialogo.reject()


def test_a_troca_de_lingua(janela_principal, qapp):
    j = janela_principal
    _base, rota = _rota(j, qapp)
    analise, _ = _nova_cfd(j, qapp, rota, {"alvo": TE.para_dict()})
    r = _esperado_da_rota(CasoCFD(alvo=TE))
    for lingua in LINGUAS:
        j.definir_idioma(lingua)
        qapp.processEvents()
        t = Tradutor(lingua, j.t.casas)
        assert t("ui.analise.tipo.cfd") in j.itens[analise.id].text(0)
        alvo = linhas_cfd.nome_do_ponto(r.alvo, t)
        for nome, chave in (("registro", "registro"), ("corte", "corte"), ("vista3d", "3d")):
            _mostrar(j, qapp, nome)
            vista = j.vista_modelo
            assert vista.titulo.text() == t("ui.des.titulo_cfd_" + chave, alvo=alvo)
            textos = [vista.notas.text(), *(x for linha in _telas(vista.legenda) for x in linha),
                      *(x.text() for x in _textos(vista).values())]
            assert not any("⟦" in x for x in textos), (lingua, nome)
        assert _avisos(j, analise) == textos_avisos(r.avisos, t)
        dialogo = _abrir(j, qapp, an.TIPO_CFD)
        assert dialogo.windowTitle() == t("ui.cfd.titulo")
        dialogo.reject()


def test_na_lista_das_analises_novas(janela_principal, qapp):
    """O item do menu está no Tools com as outras, e a análise de CFD se calcula na cadeia inteira a partir da erosão."""
    j = janela_principal
    base, rota = _rota(j, qapp, calcular=False)
    analise, _ = _calcular(j, qapp, an.TIPO_CFD, INICIAIS)
    assert analise.depende_de == [base.id]   # a primeira que serve
    base.entradas["v_gs"] = 9.0
    j._atualizar_arvore()
    assert j.estado(analise) == an.DESATUALIZADA
    analise.depende_de = [rota.id]
    j.selecionar(analise.id)
    j.recalcular_analise()
    assert [j.estado(a) for a in (base, rota, analise)] == [an.CALCULADA] * 3
