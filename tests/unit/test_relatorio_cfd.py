"""O RELATÓRIO DA EROSÃO (gui/relatorio_cfd.py): o que a página HTML diz contra o que a tela mostra, as figuras dentro dela, o PDF com os títulos
junto do que vem depois, e o que acontece quando não se consegue gravar."""
from __future__ import annotations

import base64
import html
import re
from dataclasses import replace

import numpy as np
import pytest
from PyQt6.QtCore import QBuffer, QIODevice, QSizeF
from PyQt6.QtGui import QImage, QTextDocument, QTextFormat

from core.cfd import conferencia_erosao
from core.cfd.carcaca import linha
from core.cfd.trajetorias import Trajetorias
from core.dnv.componentes import saidas
from execucao import pastas
from execucao.erros import ErroExecucao
from gui import relatorio_cfd
from gui.graficos import erosao_cfd as graficos
from gui.main import MainWindow
from gui.relatorio_cfd import Conteudo
from gui.tipos import linhas_areia
from gui.vista3d import vista3d
from gui.widgets.celulas import TradutorDuplo
from gui.widgets.formatacao import textos_avisos
from idiomas import LINGUAS, Tradutor
from tests.solver_imitado import imitar
from tests.unit.test_cfd_desenho_erosao import _dados, _niveis
from tests.unit.test_janela_cfd_areia import FOLGADO, _erodida, j, principal
from tests.unit.test_janela_cfd_areia import _dados as _do_disco
from tests.unit.test_janela_cfd_escoamento import _gravado
from tests.unit.test_janela_cfd_malha import _mensagens

assert j and principal                                   # as fixtures da janela
CAMINHOS = Trajetorias(np.array([[0.0, 0, 0], [0.1, 0, 0], [0.2, 0.05, 0]]), np.array([20.0, 21.0, 18.0]), np.array([0, 3]))


def _conteudo(t: Tradutor, **mudancas) -> Conteudo:
    d = replace(_dados(niveis=_niveis()), caminhos=lambda: CAMINHOS)
    base = {"projeto": "Poço 7 <teste>", "analise": "Curva & areia", "base": "Erosão 1", "dados": d,
            "entradas_base": [("Erosão 1", [("Diâmetro", "97.8 mm")])], "entradas": [("Partículas", "50000")], "avisos": ["um aviso\nem duas linhas"],
            "erosao": {"Erosão": [("Pico", 1.23456789), ("Situação", "assentou")]}, "malha": {"Malha": [("Células", "1000")]},
            "escoamento": {"Escoamento": [("Atrito", 0.0123456789)]}}
    return Conteudo(**{**base, **mudancas})


def _texto(pagina: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "\n", pagina.replace("<br>", "\n")))


def _imagens(pagina: str) -> list[QImage]:
    return [QImage.fromData(base64.b64decode(x)) for x in re.findall(r"data:image/png;base64,([^\"]+)", pagina)]


@pytest.mark.parametrize("lingua", LINGUAS)
def test_a_pagina_diz_tudo(qapp, lingua):
    t = Tradutor(lingua, 3)
    pagina = relatorio_cfd.pagina(_conteudo(t), t)
    texto = _texto(pagina)
    assert pagina.startswith("<!DOCTYPE html>") and f'<html lang="{lingua}">' in pagina and "⟦" not in pagina
    assert "Poço 7 &lt;teste&gt;" in pagina and "<title>Curva &amp; areia</title>" in pagina, "o que o usuário escreveu não é marcação"
    for esperado in ("Poço 7 <teste>", "Erosão 1", "97.8 mm", "50000", "assentou", "1000", "um aviso\nem duas linhas", "1.235", "0.012", "o solver",
                     t("ui.rel.casas", n=3), *(t(chave) for chave in (*relatorio_cfd.LIMITES, "ui.rel.limite.permanente")),
                     *(t("ui.graf.tipo." + nome) for nome in graficos.GRAFICOS)):
        assert esperado in texto, esperado
    # as seções, na ordem de quem lê: o resultado, os avisos, os desenhos, os limites e o que entrou na conta
    titulos = re.findall(r"<h2>(.*?)</h2>", pagina)
    assert [html.unescape(x) for x in titulos] == [t("ui.rel." + nome) for nome in ("erosao", "avisos", "figuras", "limites", "entradas", "malha", "escoamento")]
    # os três gráficos em alta resolução, com o texto deles embaixo; os dois desenhos 3D, ou o aviso de que esta tela não os faz
    imagens, em_3d = _imagens(pagina), vista3d.Vista3D(t).gl is not None
    assert len(imagens) == (5 if em_3d else 3) and all(i.width() >= 1200 for i in imagens)
    assert texto.count(t("ui.rel.sem_3d")) == (0 if em_3d else 2)
    assert t("ui.graf.tipo.cfd_no_tempo") not in texto and t("ui.rel.limite.no_tempo") not in texto


def test_com_todos_os_digitos_e_sem_avisos(qapp):
    t = Tradutor("pt")
    pagina = relatorio_cfd.pagina(_conteudo(t, avisos=[]), t)
    assert "1.23456789" in pagina and "0.0123456789" in pagina and t("ui.rel.casas_todas") in pagina and t("ui.rel.avisos") not in _texto(pagina)


def test_sem_estudo_de_malha_sem_erosao_e_sem_caminhos(qapp):
    """O gráfico que não existe não entra; e sem o arquivo dos caminhos o relatório diz por quê e segue."""
    t = Tradutor("pt", 3)

    def sumiu():
        raise ErroExecucao("erro.cfd.arquivo_do_solver", arquivo="trajetorias.npz", motivo="não está lá")
    pagina = relatorio_cfd.pagina(_conteudo(t, dados=replace(_dados(atual=False, pontos=(), estudo=()), caminhos=sumiu)), t)
    assert t("ui.graf.tipo.cfd_erosao_malha") not in pagina and t("ui.graf.tipo.cfd_erosao_particulas") not in pagina
    assert t("ui.graf.tipo.cfd_erosao_ao_longo") in pagina and t("ui.rel.fig.mapa") not in pagina
    assert t("erro.cfd.arquivo_do_solver", arquivo="trajetorias.npz", motivo="não está lá") in _texto(pagina)


def test_o_pico_de_uma_carcaca_visto_de_perto(qapp, monkeypatch):
    """Com o pico numa tira, o mapa entra duas vezes: inteiro, com as notas dele, e em volta do pico, sem elas. Com o pico noutra parede, só inteiro."""
    t, pedidas = Tradutor("pt", 3), []
    monkeypatch.setattr(relatorio_cfd, "_da_cena", lambda cena, cores, legenda, t, de_perto=None: pedidas.append((legenda, de_perto)) or [legenda])
    d = _conteudo(t).dados
    pico = d.gravada.numeros.pico
    for parte, esperadas in ((None, 1), (linha.GANCHO, 2), (linha.FUNDO, 2)):
        pedidas.clear()
        numeros = replace(d.gravada.numeros, pontos=(replace(pico, parte=parte), *d.gravada.numeros.pontos[1:]))
        relatorio_cfd._figuras(_conteudo(t, dados=replace(d, gravada=replace(d.gravada, numeros=numeros))), t)
        do_mapa = [x for x in pedidas if x[0] != t("ui.rel.fig.caminhos")]
        assert len(do_mapa) == esperadas and do_mapa[0] == (t("ui.rel.fig.mapa"), None)
        if parte is not None:
            assert do_mapa[1] == (t("ui.rel.fig.mapa_de_perto", largura=3), (pico.lugar, 3.0 * d.conta.caso.d)) and "3 diâmetros" in do_mapa[1][0]


def test_o_pdf_e_o_html(qapp, tmp_path):
    t = Tradutor("en", 3)
    c = _conteudo(t)
    for nome in ("laudo.pdf", "laudo.HTML", "laudo.htm"):
        relatorio_cfd.gravar(c, tmp_path / nome, t)
    pdf = (tmp_path / "laudo.pdf").read_bytes()
    assert pdf.startswith(b"%PDF-") and pdf.rstrip().endswith(b"%%EOF") and len(re.findall(rb"/Type\s*/Page\b", pdf)) >= 3
    assert all((tmp_path / n).read_text("utf-8").rstrip().endswith("</html>") for n in ("laudo.HTML", "laudo.htm"))
    for ruim in ("laudo.docx", "laudo"):
        with pytest.raises(ValueError):
            relatorio_cfd.gravar(c, tmp_path / ruim, t)
        assert not (tmp_path / ruim).exists()
    with pytest.raises(OSError):
        relatorio_cfd.gravar(c, tmp_path / "não há" / "laudo.pdf", t)


def test_um_titulo_nao_fica_sozinho_no_fim_da_folha(qapp):
    """Folhas de várias alturas: em alguma, o título cairia no fim; e em nenhuma ele fica longe da primeira linha do que vem depois."""
    corpo = "".join(f"<h2>Parte {k}</h2><h3>Dentro {k}</h3><table>" + "".join(f"<tr><td>linha {i}</td></tr>" for i in range(7)) + "</table>"
                    for k in range(12))
    passaram = 0
    for altura in range(300, 420, 7):
        documento = QTextDocument()
        documento.setPageSize(QSizeF(500.0, altura))
        documento.setHtml(corpo)
        relatorio_cfd._titulos_com_o_que_vem_depois(documento)
        onde = documento.documentLayout().blockBoundingRect
        bloco, titulos = documento.begin(), []
        while bloco.isValid():
            if bloco.blockFormat().headingLevel():
                titulos.append(bloco)
            elif titulos:
                assert len({int(onde(b).top() // altura) for b in (*titulos, bloco)}) == 1, (altura, titulos[0].text())
                passaram += bool(titulos[0].blockFormat().pageBreakPolicy() & QTextFormat.PageBreakFlag.PageBreak_AlwaysBefore)
                titulos = []
            bloco = bloco.next()
    assert passaram > 10


def test_o_titulo_de_uma_figura_vai_com_ela(qapp):
    """Uma figura que não cabe no resto da folha passa para a seguinte, e o título dela também. O Qt só compõe um bloco quando lhe perguntam onde ele
    está: lida antes disso, a linha da figura não existia, e o título ficava sozinho no fim da folha (BUGS.md §51)."""
    dados = QBuffer()
    dados.open(QIODevice.OpenModeFlag.WriteOnly)
    figura = QImage(300, 200, QImage.Format.Format_RGB32)
    figura.fill(0xFF3366)
    figura.save(dados, "PNG")
    png = base64.b64encode(bytes(dados.data())).decode("ascii")
    passaram = 0
    for linhas in range(70, 110):                       # a partir de umas 75 linhas o Qt ainda não compôs a figura quando se chega nela
        documento = QTextDocument()
        documento.setPageSize(QSizeF(500.0, 380.0))
        documento.setHtml("<p>linha de texto</p>" * linhas + f'<h3>Figura</h3><p><img width="300" src="data:image/png;base64,{png}"></p>')
        relatorio_cfd._titulos_com_o_que_vem_depois(documento)
        onde, titulo = documento.documentLayout().blockBoundingRect, documento.findBlockByNumber(linhas)
        do_titulo, da_figura = onde(titulo).top(), onde(titulo.next()).top()
        imagem = titulo.next().layout().lineAt(0)
        assert titulo.text() == "Figura" and imagem.height() >= 200.0
        assert int(do_titulo // 380.0) == int((da_figura + imagem.y() + imagem.height() - 1.0) // 380.0), linhas
        passaram += bool(titulo.blockFormat().pageBreakPolicy() & QTextFormat.PageBreakFlag.PageBreak_AlwaysBefore)
    assert passaram > 10


def test_o_relatorio_pela_tela(j, qapp, monkeypatch, tmp_path):
    """O que ele diz são as linhas da aba Results e as entradas do Properties, das duas análises da cadeia; e uma falha vai ao Messages."""
    t = j.t
    imitar(monkeypatch)
    analise = _erodida(j, qapp, tmp_path)
    nome, pedidos, destino = j.nome_analise(analise), [], [tmp_path / "laudo.html"]
    monkeypatch.setattr(MainWindow, "_pedir_arquivo", lambda self, sugerido, _pai: pedidos.append(sugerido) or destino[0])
    assert j.gravar_relatorio(analise.id)
    assert pedidos[0].parent == j.caminho.parent and pedidos[0].suffix == ".pdf" and pedidos[0].stem.isascii()
    texto, d, escoado = _texto(destino[0].read_text("utf-8")), _do_disco(j, analise, FOLGADO), _gravado(j, analise)
    duplo = TradutorDuplo(t)
    for secao, linhas in linhas_areia.secoes(d, escoado, duplo).items():
        assert secao in texto
        for rotulo, valor in linhas:
            assert f"{rotulo}\n\n{valor if isinstance(valor, str) else t.numero(valor)}\n" in texto, rotulo
    base = j.analise(analise.depende_de[0])
    for uma in (analise, base):
        for rotulo, valor in j._linhas_entradas(uma, t):
            assert f"{rotulo}\n\n{valor}\n" in texto, rotulo
    avisos = textos_avisos([*d.conta.avisos, *escoado.avisos(), *conferencia_erosao.avisos(d.conta, escoado, d.gravada)], t)
    assert avisos and all(a in texto for a in avisos) and saidas.mm_por_ton(d.gravada.numeros.pico.e_lm) > 0.0
    assert _mensagens(j, analise)[-1] == ("info", t("ui.log.cfd.relatorio", nome=nome, arquivo=str(destino[0])))
    # desistir não grava nem diz nada; uma pasta que não existe, sim
    destino[0], antes = None, len(_mensagens(j, analise))
    assert not j.gravar_relatorio(analise.id) and len(_mensagens(j, analise)) == antes
    destino[0] = tmp_path / "não há" / "laudo.pdf"
    assert not j.gravar_relatorio(analise.id)
    gravidade, dita = _mensagens(j, analise)[-1]
    assert gravidade == "erro" and str(destino[0]) in dita
    # sem a erosão não há relatório
    pastas.apagar_erosao(j.caminho.parent / analise.pasta)
    j._esquecer_disco()
    assert not j.gravar_relatorio(analise.id)
