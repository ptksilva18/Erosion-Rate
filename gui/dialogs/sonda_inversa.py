"""A janela da VAZÃO DE AREIA PELA SONDA (Tools → New sand rate from probe analysis…): a análise de erosão de sonda que dá
o caso (a base), a perda de espessura que a sonda mediu e a areia deduzida (core/dnv/sonda_inversa.py). Uma página só; as
regras em gui/dialogs/analise.py."""
from __future__ import annotations

from typing import Any

from PyQt6.QtWidgets import QVBoxLayout, QWidget

from core import analises as an
from core.dnv.sonda_inversa import ResultadoSondaInversa
from gui.dialogs.analise import NUMERO_MAIS_LARGO, JanelaAnalise
from gui.tipos import linhas_sonda
from gui.widgets.accessible_window import alinhar_formularios, rotulo_longo
from idiomas import Tradutor

CASAS = 4                       # as casas mostradas da perda medida [mm/ano]
MAXIMO_MM_ANO = 1.0e6
INICIAL_MM_ANO = 0.1


class JanelaSondaInversa(JanelaAnalise):
    TIPO = an.TIPO_SONDA_INVERSA
    TITULO = "ui.sin.titulo"
    NOTA_BASE = "ui.sin.nota_base"
    SEM_BASE = "ui.sin.sem_base"

    def _montar(self) -> None:
        t = self.t
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        self.montar_base(coluna)
        form = self.nova_moldura("ui.sin.grupo.medida", coluna)
        self.e_medida = self.novo_numero(form, "ui.sin.e_medida", t("unidade.mm_ano"), CASAS, 0.0, MAXIMO_MM_ANO)
        alinhar_formularios(*self.formularios)
        self.montar_conta(coluna)
        coluna.addWidget(rotulo_longo(t("ui.sin.nota")))
        coluna.addWidget(rotulo_longo(t("ui.ero.nota_precisao")))
        self.definir_conteudo(pagina)

    def iniciais(self) -> dict[str, Any]:
        return {"e_medida_mm_ano": INICIAL_MM_ANO}

    def preencher(self, entradas: dict[str, Any]) -> None:
        self.e_medida.setValue(entradas["e_medida_mm_ano"])

    def ler(self) -> dict[str, Any]:
        return {"e_medida_mm_ano": self.valor(self.e_medida)}

    def linhas_resumo(self, resultado: ResultadoSondaInversa, t: Tradutor) -> list[tuple[str, float | str]]:
        return linhas_sonda.resumo(resultado, t)

    def medidas_do_resumo(self) -> tuple[list[str], list[str]]:
        t = self.t
        nomes = [f"{t('ui.sin.res.areia')} [{t('unidade.' + u)}]" for u in ("kg_s", "g_s", "ton_ano", "ppmv")]
        return nomes, [NUMERO_MAIS_LARGO]
