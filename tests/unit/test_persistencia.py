"""A persistência PELA TELA: New, Open, Save e Save As da janela principal real — o * das alterações não salvas no
título, a pergunta antes de trocar ou fechar o projeto (salvar, descartar, cancelar), o erro de gravação que não
perde nada, o arquivo ilegível que não troca o projeto, os ícones das ações; o tamanho em que nasce a janela de
erosão (a regra C′); e nenhum texto de tela com o nome da norma (D-2026-12-18-2).

Os diálogos modais (QFileDialog, QMessageBox) não se abrem aqui: as réguas respondem pelos métodos isolados para
isso (`_escolher_destino`, `_escolher_origem`, `_perguntar_descartar`) e capturam o QMessageBox.critical.
"""
from __future__ import annotations

import json

import pytest
from PyQt6.QtWidgets import QMessageBox, QToolBar

import idiomas
from core.analises import Analise
from core.dnv.caso import Caso
from core.projeto import FORMATO, Projeto, carregar, salvar
from gui.dialogs.erosao import FRACAO_INICIAL, PROPORCAO_MAXIMA
from gui.widgets import icones

BOTAO = QMessageBox.StandardButton


@pytest.fixture
def criticos(monkeypatch):
    """Cada QMessageBox.critical vira uma linha da lista (título, texto), sem abrir o diálogo."""
    vistos: list[tuple[str, str]] = []
    monkeypatch.setattr(QMessageBox, "critical", lambda _pai, titulo, texto, *a, **k: vistos.append((titulo, texto)))
    return vistos


def _alterar(janela, d: float = 0.2) -> None:
    """Uma mudança do usuário no projeto, pelo gesto: sem análise selecionada, Tools → New erosion analysis…; com
    ela, Edit inputs…; o caso com o diâmetro `d` e OK."""
    (janela.acao_erosao if janela.selecionada() is None else janela.acao_editar).trigger()
    dialogo = janela.dialogo_aberto
    dialogo.preencher(Caso(d=d))
    dialogo.accept()


def _caso_gravado(caminho) -> dict:
    analises = carregar(caminho).analises
    assert len(analises) == 1 and analises[0].tipo == "erosao"
    return analises[0].entradas


def test_titulo_marca_alteracao_e_gravacao_limpa(janela_principal, tmp_path):
    j = janela_principal
    assert not j.alterado() and not j.isWindowModified()
    assert j.windowTitle() == "Untitled[*] — Erosion Rate"
    _alterar(j)
    assert j.alterado() and j.isWindowModified()
    destino = tmp_path / "caso.json"
    j._escolher_destino = lambda: destino
    assert j.salvar_projeto() is True
    assert j.caminho == destino and not j.isWindowModified()
    assert j.windowTitle() == "caso.json[*] — Erosion Rate"
    assert _caso_gravado(destino) == Caso(d=0.2).para_dict()
    _alterar(j, 0.3)
    assert j.isWindowModified()
    _alterar(j, 0.2)  # desfeita à mão, a mudança deixa de contar
    assert not j.isWindowModified()


def test_salvar_como_cancelado_nada_muda(janela_principal):
    j = janela_principal
    _alterar(j)
    j._escolher_destino = lambda: None
    assert j.salvar_projeto_como() is False
    assert j.caminho is None and j.isWindowModified()


def test_erro_de_gravacao_avisa_e_nao_perde(janela_principal, tmp_path, criticos):
    j = janela_principal
    _alterar(j)
    j._escolher_destino = lambda: tmp_path / "nao_existe" / "caso.json"
    assert j.salvar_projeto() is False
    assert len(criticos) == 1 and "caso.json" in criticos[0][1]
    assert j.caminho is None and j.isWindowModified()


@pytest.mark.parametrize("resposta,segue", [(BOTAO.Cancel, False), (BOTAO.Discard, True)])
def test_novo_pergunta_antes_de_descartar(janela_principal, resposta, segue):
    j = janela_principal
    perguntas: list[int] = []
    j._perguntar_descartar = lambda: perguntas.append(1) or resposta
    j.novo_projeto()  # sem alteração: não pergunta
    assert perguntas == []
    _alterar(j)
    j.novo_projeto()
    assert perguntas == [1]
    assert (j.projeto.analises == []) is segue
    assert j.isWindowModified() is not segue


def test_salvar_na_pergunta_grava_e_segue(janela_principal, tmp_path):
    j = janela_principal
    _alterar(j)
    destino = tmp_path / "guardado.json"
    j._perguntar_descartar = lambda: BOTAO.Save
    j._escolher_destino = lambda: destino
    j.novo_projeto()
    assert _caso_gravado(destino) == Caso(d=0.2).para_dict()
    assert j.caminho is None and j.projeto.analises == []


def test_salvar_na_pergunta_e_desistir_do_destino_nao_segue(janela_principal):
    j = janela_principal
    _alterar(j)
    j._perguntar_descartar = lambda: BOTAO.Save
    j._escolher_destino = lambda: None
    j.novo_projeto()
    assert len(j.projeto.analises) == 1 and j.isWindowModified()


def test_fechar_com_alteracao_e_cancelar_mantem_a_janela(janela_principal, qapp):
    j = janela_principal
    _alterar(j)
    j._perguntar_descartar = lambda: BOTAO.Cancel
    j.close()
    qapp.processEvents()
    assert j.isVisible()
    j._perguntar_descartar = lambda: BOTAO.Discard  # o fixture fecha no fim


def test_abrir_arquivo_ilegivel_mantem_o_projeto(janela_principal, tmp_path, criticos):
    j = janela_principal
    _alterar(j)
    ruim = tmp_path / "ruim.json"
    ruim.write_text('{"formato": 1, "nome": "a", "nome": "b"}', encoding="utf-8")
    j.abrir_arquivo(ruim)
    assert len(criticos) == 1
    titulo, texto = criticos[0]
    print(texto)
    assert "ruim.json" in texto and "⟦" not in texto and "erro.projeto" not in texto
    assert len(j.projeto.analises) == 1 and j.caminho is None
    # o mesmo erro fica no painel Messages, como erro
    ultima = j.mensagens.mensagens[-1]
    assert (ultima.gravidade, ultima.texto) == ("erro", texto)


def test_abrir_analise_ilegivel_avisa_e_preserva(janela_principal, tmp_path):
    """Uma análise que esta versão não lê (o caso inválido, o tipo desconhecido) aparece na árvore com o estado e o
    motivo, o painel Messages avisa, e o Salvar devolve o arquivo igual, elas incluídas."""
    j = janela_principal
    caminho = tmp_path / "p.json"
    ilegivel = Analise(id="a1", tipo="erosao", entradas={"componente": "nao_existe"})
    futura = Analise(id="a2", tipo="cfd_malha_deformavel", nome="malha", entradas={"celulas": 10})
    salvar(Projeto(analises=[ilegivel, futura], dados={"outro": 1}), caminho)
    original = caminho.read_bytes()
    j.abrir_arquivo(caminho)
    avisos = [(m.texto, m.id_origem) for m in j.mensagens.mensagens if m.gravidade == "aviso"]
    print(avisos)
    erro = idiomas.traduzir("erro.componente_desconhecido", "en", chave="nao_existe")
    assert avisos == [
        (idiomas.traduzir("ui.log.entradas_ilegiveis", "en", nome="Erosion 1", erro=erro), "a1"),
        (idiomas.traduzir("ui.log.tipo_desconhecido", "en", nome="malha", tipo="cfd_malha_deformavel"), "a2"),
    ]
    linhas = [(j.item_raiz.child(i).text(0), j.item_raiz.child(i).text(1)) for i in range(j.item_raiz.childCount())]
    assert linhas == [("Erosion 1", "Input error"), ("malha", "Unknown type")]
    assert j.item_raiz.child(0).toolTip(1) == erro
    # a desconhecida não se edita nem se recalcula; a ilegível abre com as entradas padrão e avisa
    j.selecionar("a2")
    assert not j.acao_editar.isEnabled() and not j.acao_recalcular.isEnabled() and j.acao_apagar.isEnabled()
    j.selecionar("a1")
    assert j.acao_editar.isEnabled() and not j.acao_recalcular.isEnabled()
    j.acao_editar.trigger()
    assert j.dialogo_aberto.ler_caso() == Caso()
    assert j.mensagens.mensagens[-1].texto == idiomas.traduzir("ui.log.entradas_padrao", "en", nome="Erosion 1")
    j.dialogo_aberto.reject()
    assert not j.isWindowModified()
    j.salvar_projeto()  # gravar sem mexer devolve o arquivo igual, as análises ilegíveis incluídas
    assert caminho.read_bytes() == original


def test_abrir_formato_1_migra_e_avisa(janela_principal, tmp_path):
    """O projeto do formato 1 abre com o caso como a 1.ª análise; o painel diz que migrou; o arquivo no disco só
    muda no Salvar (e então em formato 2)."""
    j = janela_principal
    caminho = tmp_path / "velho.json"
    caso = Caso(d=0.2).para_dict()
    caminho.write_text(json.dumps({"formato": 1, "nome": "Velho", "unidades": "SI", "dados": {"caso_erosao": caso}}),
                       encoding="utf-8")
    original = caminho.read_bytes()
    j.abrir_arquivo(caminho)
    assert [(a.tipo, a.entradas) for a in j.projeto.analises] == [("erosao", caso)]
    assert j.mensagens.mensagens[-1].texto == idiomas.traduzir("ui.log.migrado", "en", antigo=1, novo=FORMATO)
    assert not j.isWindowModified() and caminho.read_bytes() == original
    j.salvar_projeto()
    assert json.loads(caminho.read_text(encoding="utf-8"))["formato"] == FORMATO
    assert _caso_gravado(caminho) == caso


def test_abrir_lembra_a_pasta(janela_principal, tmp_path):
    j = janela_principal
    caminho = tmp_path / "sub" / "p.json"
    caminho.parent.mkdir()
    salvar(Projeto(), caminho)
    j.abrir_arquivo(caminho)
    assert j.configuracoes.value("pasta_projetos") == str(caminho.parent)
    j.caminho = None
    assert j._pasta_inicial() == str(caminho.parent)


def test_icones_das_acoes_e_do_programa(janela_principal):
    j = janela_principal
    acoes = (j.acao_novo, j.acao_abrir, j.acao_salvar, j.acao_salvar_como)
    assert all(not a.icon().isNull() for a in acoes)
    imagens = [a.icon().pixmap(32, 32).toImage() for a in acoes]
    assert all(imagens[i] != imagens[k] for i in range(4) for k in range(i + 1, 4)), "dois ícones iguais"
    barra = j.findChild(QToolBar, "toolbar_main")
    assert [a for a in barra.actions()] == list(acoes)
    programa = icones.icone_programa()
    assert [s.width() for s in programa.availableSizes()] == list(icones.TAMANHOS_PROGRAMA)


def test_janela_de_erosao_nasce_no_tamanho_do_print(janela_principal, qapp):
    j = janela_principal
    j.acao_erosao.trigger()
    qapp.processEvents()
    dialogo = j.dialogo_aberto
    util = j.screen().availableGeometry()
    moldura = dialogo.frameGeometry()
    altura = int(util.height() * FRACAO_INICIAL[1])
    # a regra C″ (D-2026-12-18-4): a largura da fração presa à proporção do print, 1459 : 1091
    esperado = (min(int(util.width() * FRACAO_INICIAL[0]), altura * PROPORCAO_MAXIMA[0] // PROPORCAO_MAXIMA[1]),
                altura)
    print(f"área útil {util.width()}x{util.height()} · janela {moldura.width()}x{moldura.height()} · "
          f"esperado {esperado}")
    assert (moldura.width(), moldura.height()) == esperado
    assert util.contains(moldura)
    dialogo.close()


@pytest.mark.parametrize("area, esperado", [
    ((2560, 1392), (1459, 1091)),   # a área útil do print do dono: a proporção não muda a D-2026-12-18-1
    ((5120, 1392), (1459, 1091)),   # dois monitores de 2560 entregues como uma tela só: sem a C″, 2918 de largura
    ((1366, 728), None),            # a tela pequena: a fração dá menos que o natural e vale o natural (regra C)
])
def test_janela_de_erosao_nao_nasce_esticada_numa_area_larga(janela_principal, qapp, monkeypatch, area, esperado):
    """D-2026-12-18-4: o dono viu a janela de erosão nascer com ~2910 px de largura e pediu «proporção da janela
    na largura, diminuir». A régua declara a área útil (a função que a janela consulta) e mede a moldura."""
    from PyQt6.QtCore import QRect

    from gui.widgets.accessible_window import JanelaAcessivel

    monkeypatch.setattr(JanelaAcessivel, "_area_util", lambda self: QRect(0, 0, *area))
    j = janela_principal
    j.acao_erosao.trigger()
    qapp.processEvents()
    dialogo = j.dialogo_aberto
    moldura = dialogo.frameGeometry()
    print(f"área útil {area} · janela {moldura.width()}x{moldura.height()} · esperado {esperado}")
    if esperado is not None:
        assert (moldura.width(), moldura.height()) == esperado
    assert QRect(0, 0, *area).contains(moldura)  # e, na tela pequena, inteira dentro da área útil
    dialogo.close()


def test_nenhum_texto_de_tela_com_o_nome_da_norma():
    """D-2026-12-18-2: o nome da norma e do seu dono não aparece na tela; a referência mora no README."""
    achados = [(lingua, chave) for lingua, tabela in idiomas.TEXTOS.items() for chave, texto in tabela.items()
               if "dnv" in texto.lower() or "o501" in texto.lower()]
    assert achados == []


def test_titulos_de_tela_sem_o_nome_da_norma(janela_principal, qapp):
    j = janela_principal
    for lingua in idiomas.LINGUAS:
        j.definir_idioma(lingua)
        j.acao_erosao.trigger()
        qapp.processEvents()
        titulos = [j.windowTitle(), j.dialogo_aberto.windowTitle()]
        j.dialogo_aberto.close()
        assert all("dnv" not in t.lower() for t in titulos), titulos


def test_projeto_salvo_e_json_legivel_por_outra_ferramenta(janela_principal, tmp_path):
    j = janela_principal
    _alterar(j)
    destino = tmp_path / "x.json"
    j._escolher_destino = lambda: destino
    j.salvar_projeto()
    assert json.loads(destino.read_text(encoding="utf-8"))["analises"][0]["entradas"]["d"] == 0.2
