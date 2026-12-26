"""O arnês das réguas pela tela: abre a JANELA PRINCIPAL real numa tela declarada, faz os gestos do
usuário e mede. Roda num processo FILHO por tela — a janela morre com o processo (nenhum expurgo de
wrappers do Qt dentro do processo da suíte).

Uso: python tests/harness_janelas.py --largura 1366 --altura 728 --escala 1.25 --saida medidas.json
(largura × altura = a área ÚTIL física; a escala do sistema divide-a em px lógicos, como no Windows)
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
TELAS = RAIZ / "arquivos" / "telas"
TELA_PADRAO = (1920, 1040, 1.0)   # a das réguas que rodam no próprio processo: 1920 × 1040 a 100 %
VARIAVEL_PLATAFORMA = "QT_QPA_PLATFORM"
VARIAVEL_FONTES = "QT_QPA_FONTDIR"
# a marca de que a plataforma do ambiente é a tela declarada por `configurar_tela` (o valor é o da própria plataforma)
VARIAVEL_TELA = "EROSION_RATE_TELA_DAS_REGUAS"
FONTE_WINDOWS = ("Segoe UI", 9)   # a fonte das janelas do Windows, a que o programa usa lá [pt]


def configurar_fontes() -> None:
    """No Windows, diz ao offscreen onde estão as fontes do sistema, ANTES de criar a QApplication.

    O offscreen do Windows não lê as fontes instaladas: procura arquivos em `Qt6/lib/fonts`, pasta que o Qt não traz
    mais, e sem ela todo texto sai em caixas de uma largura só (BUGS.md §26 e §32). A variável `QT_QPA_FONTDIR` troca
    a pasta. No Linux e no macOS o offscreen já lê as fontes do sistema. Quem já definiu a variável fica com a sua."""
    if sys.platform == "win32":
        os.environ.setdefault(VARIAVEL_FONTES, str(Path(os.environ["SystemRoot"]) / "Fonts"))


def aplicar_fonte(app) -> None:
    """No Windows, a fonte da aplicação é a das janelas do sistema (o offscreen pede «Sans Serif», que lá não existe)."""
    if sys.platform == "win32":
        from PyQt6.QtGui import QFont

        app.setFont(QFont(*FONTE_WINDOWS))


def medir_fonte(app) -> dict:
    """A fonte com que as réguas medem: a família pedida, a REAL e a largura de textos de 4 letras. Sem fonte, a
    família real sai vazia e «iiii» mede o mesmo que «WWWW»."""
    from PyQt6.QtGui import QFontInfo, QFontMetricsF

    metrica = QFontMetricsF(app.font())
    return {"pedida": app.font().family(), "real": QFontInfo(app.font()).family(), "pt": app.font().pointSizeF(),
            "iiii": metrica.horizontalAdvance("iiii"), "WWWW": metrica.horizontalAdvance("WWWW")}


def problema_da_fonte(fonte: dict, sistema: str = sys.platform) -> str:
    """O que está errado com a fonte medida por `medir_fonte`; vazio quando as réguas de texto provam alguma coisa."""
    if not fonte["real"]:
        return f"o processo das réguas não tem fonte: {fonte}"
    # numa fonte proporcional o «W» é muito mais largo que o «i»; na caixa que substitui a fonte, os dois são iguais
    if not fonte["WWWW"] > 2.0 * fonte["iiii"] > 0.0:
        return f"a fonte das réguas não tem as letras: {fonte}"
    if sistema == "win32" and (fonte["real"], fonte["pt"]) != FONTE_WINDOWS:
        return f"a fonte das réguas não é a do programa no Windows, {FONTE_WINDOWS}: {fonte}"
    return ""


def configurar_tela(largura: int, altura: int, escala: float) -> Path:
    """Declara a tela do offscreen ANTES de criar a QApplication: a área útil física ÷ a escala = px lógicos. As fontes
    do offscreen vão junto (`configurar_fontes`).

    O caminho do arquivo vai RELATIVO à pasta corrente: o Qt separa os argumentos da plataforma por «:», e o
    «C:» de um caminho absoluto do Windows partiria o argumento — a tela declarada seria ignorada EM SILÊNCIO
    (e a régua mediria a tela padrão de 800 × 600). `conferir_tela` prova, depois, que ela foi aplicada.
    """
    config = {
        "synchronousWindowSystemEvents": True,
        "windowFrameMargins": False,
        "screens": [{
            "name": "tela", "x": 0, "y": 0,
            "width": round(largura / escala), "height": round(altura / escala),
            "logicalDpi": 96, "logicalBaseDpi": 96, "dpr": escala,
        }],
    }
    TELAS.mkdir(parents=True, exist_ok=True)
    arquivo = TELAS / f"tela_{largura}x{altura}_{round(escala * 100)}_{os.getpid()}.json"
    arquivo.write_text(json.dumps(config), encoding="utf-8")
    try:
        relativo = os.path.relpath(arquivo, Path.cwd()).replace(os.sep, "/")
    except ValueError as erro:  # o Windows: outra unidade de disco
        raise RuntimeError(f"rode da raiz do repositório ({RAIZ}): {erro}") from erro
    if ":" in relativo:
        raise RuntimeError(f"o caminho da tela declarada tem «:» ({relativo}); rode da raiz do repositório ({RAIZ})")
    os.environ[VARIAVEL_PLATAFORMA] = os.environ[VARIAVEL_TELA] = f"offscreen:configfile={relativo}"
    configurar_fontes()
    return arquivo


def tela_e_das_reguas() -> bool:
    """A plataforma do ambiente é a tela declarada aqui, e não uma que alguém exportou. Vale também no processo filho que
    a herdou: na corrida paralela quem a declara é o processo principal, e quem mede são os «workers» (BUGS.md §32)."""
    return VARIAVEL_TELA in os.environ and os.environ.get(VARIAVEL_PLATAFORMA) == os.environ[VARIAVEL_TELA]


def conferir_tela(app, largura: int, altura: int, escala: float) -> None:
    """O controle positivo da tela: o Qt aplicou MESMO a tela declarada (senão, a régua não prova nada)."""
    tela = app.primaryScreen()
    esperado = (round(largura / escala), round(altura / escala))
    if tela is None:
        raise RuntimeError(f"a tela declarada NÃO foi aplicada: o Qt não tem tela nenhuma "
                           f"(QT_QPA_PLATFORM={os.environ.get('QT_QPA_PLATFORM')})")
    obtido = (tela.geometry().width(), tela.geometry().height())
    if obtido != esperado or abs(tela.devicePixelRatio() - escala) > 1e-9:
        raise RuntimeError(f"a tela declarada NÃO foi aplicada: esperado {esperado} a {escala}, o Qt deu {obtido} "
                           f"a {tela.devicePixelRatio()} (QT_QPA_PLATFORM={os.environ.get('QT_QPA_PLATFORM')})")


def _ret(r) -> list[int]:
    return [r.x(), r.y(), r.width(), r.height()]


def medir(largura: int, altura: int, escala: float) -> dict:
    arquivo_tela = configurar_tela(largura, altura, escala)
    sys.path.insert(0, str(RAIZ))
    from PyQt6.QtCore import QPoint, QRect, QSettings
    from PyQt6.QtWidgets import QAbstractButton, QApplication

    app = QApplication([])
    conferir_tela(app, largura, altura, escala)
    arquivo_tela.unlink(missing_ok=True)
    aplicar_fonte(app)
    ini = tempfile.NamedTemporaryFile(suffix=".ini", delete=False)
    ini.close()
    from PyQt6.QtGui import QAction

    from core.cfd import dominio
    from core.cfd.caso_cfd import CasoCFD
    from core.cfd.variaveis import catalogo_cfd
    from core.dnv import executor
    from core.dnv.caso import Caso
    from core.equacoes.equacao import Equacao
    from core.geometria.faixa import FaixaPedida
    from gui.dialogs.camada import JanelaCamada
    from gui.dialogs.equacoes import JanelaEquacoes
    from gui.dialogs.faixa_cores import JanelaFaixa
    from gui.main import MainWindow
    from tests import camadas_casos
    from tests.janela_exemplo import JanelaExemplo

    principal = MainWindow(QSettings(ini.name, QSettings.Format.IniFormat))
    # o cálculo põe um caso no projeto; ao fechar, a pergunta «salvar as alterações?» é modal e ninguém a
    # responderia no offscreen: o arnês responde «Descartar» (o arnês mede as janelas, não grava projeto)
    from PyQt6.QtWidgets import QMessageBox

    principal._perguntar_descartar = lambda: QMessageBox.StandardButton.Discard
    principal.show()
    app.processEvents()
    util = principal.screen().availableGeometry()
    medidas: list[dict] = []
    falhas: list[str] = []
    fonte = medir_fonte(app)
    if problema_da_fonte(fonte):
        falhas.append(problema_da_fonte(fonte))

    def dentro(r: QRect, de: QRect) -> bool:
        return de.contains(r.topLeft()) and de.contains(r.bottomRight())

    # a janela principal
    if not dentro(principal.frameGeometry(), util):
        falhas.append(f"principal fora da área útil: {_ret(principal.frameGeometry())} em {_ret(util)}")
    minimo = principal.minimumSize()
    if minimo.width() > util.width() or minimo.height() > util.height():
        falhas.append(f"o mínimo da principal {minimo.width()}x{minimo.height()} não cabe em {util.width()}x{util.height()}")
    # (viii) a área de trabalho é a MAIOR: pelo menos metade da altura e metade da largura da principal
    centro = principal.abas_centrais
    if centro.height() < 0.5 * principal.height() or centro.width() < 0.5 * principal.width():
        falhas.append(f"(viii) a área de trabalho não é a maior: o centro {centro.width()}x{centro.height()} na "
                      f"principal {principal.width()}x{principal.height()}")

    from gui.widgets.accessible_window import MINIMO_JANELA

    # as que não são a de uma análise: rótulo → a janela aberta
    abertas = {}
    soltas = {"ambiente_cfd": lambda: principal.janela_ambiente, "sobre": lambda: principal.janela_sobre,
              **{nome: (lambda nome=nome: abertas[nome]) for nome in ("exemplo", "faixa_cores", "equacoes", "camada_tira", "camada_fitas")}}

    def abrir_exemplo() -> None:
        """A janela-modelo das réguas (tests/janela_exemplo.py), que não é do programa."""
        janela = abertas["exemplo"] = JanelaExemplo(principal)
        janela.open()

    def abrir_faixa() -> None:
        """A dos campos do CFD abre-se com um campo à vista, que aqui não há: abre-se com os números de um."""
        janela = abertas["faixa_cores"] = JanelaFaixa(principal.t, principal.t("des.leg.cfd.pressao"), "Pa", (-16801.7384912, 13108.2741234),
                                                      FaixaPedida(maximo=1.0e4), principal)
        janela.open()

    def abrir_equacoes() -> None:
        """A dos cálculos do usuário só se abre com uma análise de CFD escolhida, que aqui não há: abre-se com o catálogo de uma curva."""
        curva = Caso(componente="curva")
        conta = dominio.calcular(CasoCFD(), curva, executor.calcular(curva))
        janela = abertas["equacoes"] = JanelaEquacoes(principal.t, (Equacao("Pressão dinâmica", "0.5*rho*u.mag^2", "kPa"),), catalogo_cfd.do_caso(conta),
                                                      parent=principal)
        janela.open()

    def abrir_camada(rotulo: str, tipo: str, dentro: float, espessura: float, dados: dict) -> None:
        """A dos dados de uma camada abre-se de uma linha da tabela do riser, que aqui está vazia: abre-se com os de uma."""
        janela = abertas[rotulo] = JanelaCamada(principal.t, tipo, 1, dentro, espessura, dados, principal)
        janela.open()

    acoes_camada = {"camada_tira": ("carcaca", 152.4, 5.5, camadas_casos.TIRA),
                    "camada_fitas": ("fita_antidesgaste", 200.0, 2.0, camadas_casos.fitas(("direita", "esquerda"), "PA"))}
    for rotulo, dela in tuple(acoes_camada.items()):
        acoes_camada[rotulo] = QAction(principal)
        acoes_camada[rotulo].triggered.connect(lambda _marcada=False, rotulo=rotulo, dela=dela: abrir_camada(rotulo, *dela))
    acao_exemplo, acao_faixa, acao_equacoes = QAction(principal), QAction(principal), QAction(principal)
    acao_exemplo.triggered.connect(abrir_exemplo)
    acao_faixa.triggered.connect(abrir_faixa)
    acao_equacoes.triggered.connect(abrir_equacoes)

    def medir_dialogo(rotulo: str, acao) -> None:
        """Uma janela de diálogo, aberta como o usuário abre (pelo menu), com todos os gestos e invariantes.
        Toda janela nova do programa entra na lista `dialogos` abaixo (docs/ARQUITETURA.md)."""
        acao.trigger()
        app.processEvents()
        janela = soltas[rotulo]() if rotulo in soltas else principal.dialogo_aberto
        # o gesto que troca os textos dela
        calcular = {"sobre": lambda: janela.textos["LICENSE"].setPlainText("uma linha\n" * 700), "ambiente_cfd":lambda: janela.botao_procurar.click(), "faixa_cores": lambda: janela.logaritmica.click(),
                    "equacoes": lambda: janela.escrever_nova("As unidades não combinam", "p + tau_w.x + " * 20 + "u"),
                    **{nome: lambda: janela.pagina.campos["espessura"].setText("9") for nome in acoes_camada}}.get(rotulo) or janela.calcular
        abas = janela.abas
        inicio = len(medidas)

        def gesto(nome: str) -> dict:
            app.processEvents()
            pagina = janela.pagina_atual()
            botoes = []
            for botao in janela.barra.findChildren(QAbstractButton):
                global_ = QRect(botao.mapToGlobal(QPoint(0, 0)), botao.size())
                botoes.append({"texto": botao.text(), "visivel": botao.isVisible(), "global": _ret(global_),
                               "na_janela": dentro(global_, janela.frameGeometry()),
                               "na_area_util": dentro(global_, util)})
            m = {
                "gesto": f"{rotulo}: {nome}",
                "moldura": _ret(janela.frameGeometry()),
                "tamanho": [janela.width(), janela.height()],
                "minimo": [janela.minimumWidth(), janela.minimumHeight()],
                "aba": abas.currentIndex() if abas else None,
                "rolagem_vertical_max": pagina.verticalScrollBar().maximum() if pagina else None,
                "botoes": botoes,
            }
            medidas.append(m)
            return m

        def falha(texto: str) -> None:
            falhas.append(f"[{rotulo}] {texto}")

        aberta = gesto("abrir")
        # (i) nasce inteira dentro da área útil
        if not dentro(janela.frameGeometry(), util):
            falha(f"(i) nasce fora da área útil: {aberta['moldura']} em {_ret(util)}")
        # (vi) o mínimo cabe na área útil
        if janela.minimumWidth() > util.width() or janela.minimumHeight() > util.height():
            falha(f"(vi) o mínimo {aberta['minimo']} não cabe em {util.width()}x{util.height()}")
        # (vii) numa tela em que caiba, a página que abre aparece inteira (sem rolagem)
        if janela.width() < util.width() and janela.height() < util.height() and aberta["rolagem_vertical_max"]:
            falha(f"(vii) a página que abre rola ({aberta['rolagem_vertical_max']} px) havendo espaço na tela")
        tamanho_nascido = aberta["tamanho"]
        # (iii) nenhum gesto do programa muda o tamanho: trocar de aba, calcular
        for i in range(abas.count() if abas else 0):
            abas.setCurrentIndex(i)
            m = gesto(f"aba {i}")
            if m["tamanho"] != tamanho_nascido:
                falha(f"(iii) a aba {i} mudou o tamanho: {tamanho_nascido} → {m['tamanho']}")
        calcular()
        m = gesto("calcular")
        if m["tamanho"] != tamanho_nascido:
            falha(f"(iii) o cálculo mudou o tamanho: {tamanho_nascido} → {m['tamanho']}")
        m = gesto("depois do calcular")
        if m["tamanho"] != tamanho_nascido:
            falha(f"(iii) o gesto seguinte ao cálculo mudou o tamanho: {tamanho_nascido} → {m['tamanho']}")
        # (iv) diminuída ao mínimo: a janela DIMINUI de fato (nada de tamanho fixo), a página rola, os botões ficam
        janela.resize(janela.minimumSize())
        m = gesto("diminuir")
        for eixo, nome_eixo, piso in ((0, "largura", MINIMO_JANELA.width()), (1, "altura", MINIMO_JANELA.height())):
            if tamanho_nascido[eixo] > piso and m["tamanho"][eixo] >= tamanho_nascido[eixo]:
                falha(f"(iv) a {nome_eixo} não diminui: {tamanho_nascido} → {m['tamanho']} (tamanho fixo?)")
        if not m["rolagem_vertical_max"]:
            falha("(iv) diminuída ao mínimo, a página não rola")
        antes_de_maximizar = m["tamanho"]
        # (v) o usuário maximiza (a janela cresce em todo eixo em que havia espaço) e restaura (volta ao de antes)
        janela.showMaximized()
        m = gesto("maximizar")
        for eixo, nome_eixo, espaco in ((0, "largura", util.width()), (1, "altura", util.height())):
            if antes_de_maximizar[eixo] < espaco and m["tamanho"][eixo] <= antes_de_maximizar[eixo]:
                falha(f"(v) maximizar não aumentou a {nome_eixo}: {antes_de_maximizar} → {m['tamanho']}")
        janela.showNormal()
        m = gesto("restaurar")
        if m["tamanho"] != antes_de_maximizar:
            falha(f"(v) restaurar não voltou ao tamanho de antes: {antes_de_maximizar} → {m['tamanho']}")
        # (ii) os botões de diálogo: visíveis, dentro da janela e da área útil, em TODO gesto
        for medida in medidas[inicio:]:
            for b in medida["botoes"]:
                if not (b["visivel"] and b["na_janela"] and b["na_area_util"]):
                    falha(f"(ii) botão «{b['texto']}» fora do alcance no gesto «{medida['gesto']}»: {b}")
        janela.close()
        app.processEvents()

    dialogos = (("exemplo", acao_exemplo), ("sobre", principal.acao_sobre), ("erosao", principal.acao_erosao),
                ("choke", principal.acao_choke), ("rota", principal.acao_rota), ("riser", principal.acao_riser),
                *principal.acoes_tipos.items(),   # as análises de gui/tipos/registro.py: uma nova entra sozinha
                ("ambiente_cfd", principal.acao_ambiente_cfd), ("faixa_cores", acao_faixa), ("equacoes", acao_equacoes), *acoes_camada.items())
    for rotulo, acao in dialogos:
        medir_dialogo(rotulo, acao)
    principal.close()
    app.processEvents()
    try:
        os.unlink(ini.name)
    except OSError:
        pass
    return {"tela": {"largura": largura, "altura": altura, "escala": escala, "area_util_logica": _ret(util)},
            "fonte": fonte,
            "principal": {"moldura": _ret(principal.frameGeometry()), "minimo": [minimo.width(), minimo.height()],
                          "centro": [centro.width(), centro.height()]},
            "medidas": medidas, "falhas": falhas}


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--largura", type=int, required=True)
    p.add_argument("--altura", type=int, required=True)
    p.add_argument("--escala", type=float, required=True)
    p.add_argument("--saida", required=True)
    a = p.parse_args()
    resultado = medir(a.largura, a.altura, a.escala)
    Path(a.saida).write_text(json.dumps(resultado, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
