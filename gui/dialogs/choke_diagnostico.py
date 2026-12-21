"""A janela do DIAGNÓSTICO DE FALHA DE CHOKE (Tools → New choke failure diagnosis…): os sintomas observados e as causas que
os explicam (core/dnv/choke_diagnostico.py). Uma página só; as regras em gui/dialogs/analise.py. O que cada causa não
explica, o que ainda se pode conferir e as origens típicas ficam na aba Results."""
from __future__ import annotations

from typing import Any

from PyQt6.QtWidgets import QCheckBox, QGroupBox, QVBoxLayout, QWidget

from core import analises as an
from core.dnv.choke_diagnostico import CAUSAS, SINTOMAS, ResultadoDiagnostico
from gui.dialogs.analise import JanelaAnalise
from gui.tipos import linhas_diagnostico
from gui.widgets.accessible_window import rotulo_longo
from idiomas import Tradutor


class JanelaDiagnostico(JanelaAnalise):
    TIPO = an.TIPO_DIAGNOSTICO
    TITULO = "ui.dgc.titulo"
    LINHAS_RESUMO = 7
    CABECALHOS = ("ui.dgc.col.item", "ui.dgc.col.resultado")

    def _montar(self) -> None:
        t = self.t
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        moldura = QGroupBox(t("ui.dgc.grupo.sintomas"))
        lista = QVBoxLayout(moldura)
        self.marcas: dict[str, QCheckBox] = {}
        for chave in SINTOMAS:
            self.marcas[chave] = QCheckBox(t("ui.dgc.sintoma." + chave))
            lista.addWidget(self.marcas[chave])
        coluna.addWidget(moldura)
        self.montar_conta(coluna)
        coluna.addWidget(rotulo_longo(t("ui.dgc.nota")))
        coluna.addWidget(rotulo_longo(t("ui.dgc.nota_abertura")))
        self.definir_conteudo(pagina)

    def iniciais(self) -> dict[str, Any]:
        return {"sintomas": []}

    def preencher(self, entradas: dict[str, Any]) -> None:
        for chave, marca in self.marcas.items():
            marca.setChecked(chave in entradas["sintomas"])

    def ler(self) -> dict[str, Any]:
        return {"sintomas": [chave for chave, marca in self.marcas.items() if marca.isChecked()]}

    def linhas_resumo(self, resultado: ResultadoDiagnostico, t: Tradutor) -> list[tuple[str, float | str]]:
        return linhas_diagnostico.resumo(resultado, t)

    def medidas_do_resumo(self) -> tuple[list[str], list[str]]:
        t, n = self.t, len(SINTOMAS)
        return [t("ui.dgc.causa." + c.chave) for c in CAUSAS], [t("ui.dgc.res.conta_possivel", n=n, total=n, possiveis=n)]
