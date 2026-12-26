"""A janela About: as versões, a independência do programa, a licença e os avisos das partes de terceiros.

Os textos da licença e dos terceiros são os arquivos que vêm com o programa, na raiz dele, lidos quando a janela se abre e mostrados
como estão, sem tradução. Um arquivo que falta não é um erro da janela: a página diz qual é e onde se procurou.
"""
from __future__ import annotations

import platform
from pathlib import Path

from PyQt6.QtCore import PYQT_VERSION_STR, QT_VERSION_STR, Qt
from PyQt6.QtGui import QFontDatabase
from PyQt6.QtWidgets import QDialogButtonBox, QHBoxLayout, QLabel, QPlainTextEdit, QVBoxLayout, QWidget

from core.versao_modelo import MODEL_VERSION
from gui.versao import VERSAO
from gui.widgets.accessible_window import JanelaAcessivel, rotulo_longo
from gui.widgets.icones import icone_programa
from idiomas import Tradutor

RAIZ = Path(__file__).resolve().parents[2]
LICENCA, TERCEIROS = "LICENSE", "THIRD_PARTY_NOTICES.txt"
ENDERECO = "https://github.com/ptksilva18/Erosion-Rate"
LADO_ICONE = 64
COLUNAS_DO_TEXTO, LINHAS_DO_TEXTO = 82, 20          # os textos de licença vêm quebrados em 80 colunas


class JanelaSobre(JanelaAcessivel):
    FRACAO_INICIAL = (0.4, 0.6)
    PROPORCAO_MAXIMA = (5, 4)

    def __init__(self, t: Tradutor, nome: str, parent: QWidget | None = None, pasta: Path = RAIZ) -> None:
        super().__init__(t("ui.sobre.titulo"), parent, botoes=QDialogButtonBox.StandardButton.Close, fracao_inicial=self.FRACAO_INICIAL,
                         proporcao_maxima=self.PROPORCAO_MAXIMA)
        self.t = t
        self.barra.button(QDialogButtonBox.StandardButton.Close).setText(t("ui.sobre.fechar"))
        self.adicionar_aba(self._programa(nome), t("ui.sobre.aba.programa"))
        self.textos: dict[str, QPlainTextEdit] = {}
        for arquivo, chave in ((LICENCA, "ui.sobre.aba.licenca"), (TERCEIROS, "ui.sobre.aba.terceiros")):
            self.adicionar_aba(self._arquivo(pasta / arquivo), t(chave))

    def _programa(self, nome: str) -> QWidget:
        t = self.t
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        topo = QHBoxLayout()
        icone = QLabel()
        icone.setPixmap(icone_programa().pixmap(LADO_ICONE, LADO_ICONE))
        topo.addWidget(icone, 0, Qt.AlignmentFlag.AlignTop)
        nomes = QVBoxLayout()
        titulo = QLabel(nome)
        fonte = titulo.font()
        fonte.setPointSizeF(1.8 * fonte.pointSizeF())
        fonte.setBold(True)
        titulo.setFont(fonte)
        nomes.addWidget(titulo)
        self.versoes = rotulo_longo("\n".join((t("ui.sobre.versao", versao=VERSAO), t("ui.sobre.modelo", versao=MODEL_VERSION),
                                               t("ui.sobre.partes", python=platform.python_version(), qt=QT_VERSION_STR, pyqt=PYQT_VERSION_STR))))
        nomes.addWidget(self.versoes)
        topo.addLayout(nomes, 1)
        coluna.addLayout(topo)
        for chave in ("ui.sobre.resumo", "ui.sobre.independencia", "ui.sobre.responsabilidade"):
            coluna.addWidget(rotulo_longo(t(chave)))
        self.endereco = QLabel(t("ui.sobre.codigo", endereco=f'<a href="{ENDERECO}">{ENDERECO}</a>'))
        self.endereco.setTextFormat(Qt.TextFormat.RichText)
        self.endereco.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        self.endereco.setOpenExternalLinks(True)
        self.endereco.setWordWrap(True)
        coluna.addWidget(self.endereco)
        coluna.addStretch(1)
        return pagina

    def _arquivo(self, caminho: Path) -> QWidget:
        texto = QPlainTextEdit()
        texto.setReadOnly(True)
        texto.setFont(QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont))
        try:
            texto.setPlainText(caminho.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError):
            texto.setPlainText(self.t("ui.sobre.ausente", caminho=caminho))
        medidas = texto.fontMetrics()
        texto.setMinimumSize(COLUNAS_DO_TEXTO * medidas.averageCharWidth(), LINHAS_DO_TEXTO * medidas.lineSpacing())
        self.textos[caminho.name] = texto
        return texto
