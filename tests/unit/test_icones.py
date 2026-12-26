"""OS ÍCONES (gui/icones/) pela janela principal real: cada ação, cada tipo de análise e cada gravidade tem o seu, nenhum igual a outro, os mesmos no
menu, na barra e na árvore; a linha deles troca com o tema claro ou escuro do sistema; e o arquivo do instalador é o ícone do programa."""
from __future__ import annotations

import struct

import pytest
from PyQt6.QtGui import QColor, QImage, QPalette
from PyQt6.QtWidgets import QToolBar

from core import analises as an
from core.dnv.caso import Caso
from gui.icones import acoes, analises, traco
from gui.vista3d import icones_vista
from gui.widgets import icones
from gui.widgets.mensagens import AVISO, COLUNA_GRAVIDADE, ERRO, INFO
from scripts import gerar_icone


def _imagem(icone, lado: int = 32) -> QImage:
    return icone.pixmap(lado, lado).toImage().convertToFormat(QImage.Format.Format_ARGB32)


def _pintados(imagem: QImage) -> int:
    return sum(imagem.pixelColor(x, y).alpha() > 0 for x in range(imagem.width()) for y in range(imagem.height()))


@pytest.mark.parametrize("lado", traco.LADOS)
def test_cada_um_tem_o_seu(qapp, lado):
    # o «Sobre» e a informação são o mesmo desenho, e a raiz do projeto é a pasta do Open
    nomes = [n for n in acoes.NOMES if n not in (acoes.INFO, acoes.PROJETO)]
    imagens = [_imagem(acoes.icone(n), lado) for n in nomes] + [_imagem(analises.icone(t), lado) for t in analises.TIPOS]
    assert all(i.width() == lado and _pintados(i) > 0.12 * lado * lado for i in imagens)
    assert all(a != b for k, a in enumerate(imagens) for b in imagens[k + 1:])


def test_todo_tipo_de_analise_tem_icone(qapp):
    assert set(analises.TIPOS) == set(an.TIPOS)
    assert analises.icone("um tipo de outra versão").isNull()


def test_a_janela_principal(janela_principal):
    """Toda ação dos menus File, Edit, Tools e Help tem ícone, e a barra tem os três grupos, com as mesmas ações."""
    j = janela_principal
    for menu in (j.menu_arquivo, j.menu_editar, j.menu_ferramentas, j.menu_ajuda):
        assert all(not a.icon().isNull() for a in menu.actions() if not a.isSeparator()), menu.title()
    barra = j.findChild(QToolBar, "toolbar_main")
    grupos: list[list] = [[]]
    for acao in barra.actions():
        if acao.isSeparator():
            grupos.append([])
        else:
            grupos[-1].append(acao)
    novas = [a for a in j.menu_ferramentas.actions()][:len(an.TIPOS)]
    assert grupos == [[j.acao_novo, j.acao_abrir, j.acao_salvar, j.acao_salvar_como],
                      [j.acao_editar, j.acao_recalcular, j.acao_duplicar, j.acao_apagar], novas]
    assert j.menu_ferramentas.actions()[len(an.TIPOS)].isSeparator()
    assert all(a.toolTip() and "&" not in a.toolTip() for a in barra.actions() if not a.isSeparator())


def test_a_arvore_e_o_messages(janela_principal):
    j = janela_principal
    j.projeto.analises = [an.Analise(id="a", tipo=an.TIPO_EROSAO, entradas=Caso().para_dict()),
                          an.Analise(id="b", tipo="tipo_do_futuro", entradas={})]
    j._atualizar_arvore()
    assert _imagem(j.itens["a"].icon(0)) == _imagem(analises.icone(an.TIPO_EROSAO))
    assert j.itens["b"].icon(0).isNull() and not j.item_raiz.icon(0).isNull()
    j.mensagens.limpar()
    for gravidade in (INFO, AVISO, ERRO):
        j.mensagens.registrar("texto", gravidade)
    postos = [_imagem(j.mensagens.tabela.item(i, COLUNA_GRAVIDADE).icon()) for i in range(3)]
    assert postos == [_imagem(acoes.icone(n)) for n in (acoes.INFO, acoes.AVISO, acoes.ERRO)]


def test_o_tema_escuro(janela_principal, qapp):
    """Trocado o tema com o programa aberto, a linha dos ícones clareia em todo lugar, e volta com ele."""
    j = janela_principal

    def fotografia() -> list[QImage]:
        comandos = j.vista_modelo.vista3d.comandos
        return [_imagem(i) for i in (j.acao_renomear.icon(), j.acoes_tipos[an.TIPO_ENSAIO].icon(), comandos.ortografica.icon(), comandos.acoes["inicial"].icon())]

    antes, original = fotografia(), qapp.palette()
    escura = QPalette(original)
    escura.setColor(QPalette.ColorRole.Window, QColor("#202020"))
    try:
        qapp.setPalette(escura)
        qapp.processEvents()
        assert traco.tema_escuro() and traco.cor_da_linha() == traco.COR_LINHA_ESCURO
        assert all(a != b for a, b in zip(antes, fotografia()))
    finally:
        qapp.setPalette(original)
        qapp.processEvents()
    assert fotografia() == antes and _imagem(icones_vista.icone("inicial")) == antes[-1]


def test_o_icone_do_programa_e_o_do_instalador(qapp):
    """O arquivo que o instalador usa é o ícone que a janela mostra, nos mesmos tamanhos, a menos do último bit da suavização das bordas. Se cair depois de
    mudar o desenho: `python scripts/gerar_icone.py`."""
    assert [s.width() for s in icones.icone_programa().availableSizes()] == list(icones.TAMANHOS_PROGRAMA)
    dados = gerar_icone.ARQUIVO.read_bytes()
    zero, tipo, quantas = struct.unpack_from("<HHH", dados)
    assert (zero, tipo, quantas) == (0, 1, len(icones.TAMANHOS_PROGRAMA))
    for k, lado in enumerate(icones.TAMANHOS_PROGRAMA):
        largura, altura, _cores, _zero, planos, bits, tamanho, lugar = struct.unpack_from("<BBBBHHII", dados, 6 + 16 * k)
        assert (largura or 256, altura or 256, planos, bits) == (lado, lado, 1, 32)
        parte = dados[lugar:lugar + tamanho]
        esperada = icones.imagem_programa(lado).toImage().convertToFormat(QImage.Format.Format_ARGB32)
        if lado == gerar_icone.LADO_PNG:
            lida = QImage.fromData(parte, "PNG").convertToFormat(QImage.Format.Format_ARGB32)
            pontos = lida.constBits().asstring(lida.sizeInBytes())
        else:
            assert struct.unpack_from("<IiiHH", parte) == (40, lado, 2 * lado, 1, 32)
            linhas = [parte[40 + i * 4 * lado:40 + (i + 1) * 4 * lado] for i in range(lado)]
            pontos = b"".join(reversed(linhas))
        certos = esperada.constBits().asstring(esperada.sizeInBytes())
        assert len(pontos) == len(certos) and max(abs(a - b) for a, b in zip(pontos, certos)) <= 4, lado
