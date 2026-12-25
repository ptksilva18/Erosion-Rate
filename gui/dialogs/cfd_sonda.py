"""A HASTE DE UMA SONDA na janela da análise de CFD (gui/dialogs/cfd.py): o diâmetro, até onde ela entra e por que lado, no grupo do ponto quente. Os
campos só aparecem com uma base que tem uma sonda: a análise de erosão não tem as medidas da haste (core/cfd/haste.py). O diâmetro não tem valor sugerido: a caixa
mostra um traço, que não é um número, e marcá-la sem digitar nada é recusado à vista."""
from __future__ import annotations

from typing import Any

from PyQt6.QtWidgets import QFormLayout

from core.analises import Analise
from gui.dialogs.cfd_choke import NADA
from gui.tipos import linhas_haste
from gui.widgets.accessible_window import rotulo_longo

DIAMETRO_MAXIMO = 10.0           # [m]
CASAS_DO_DIAMETRO, CASAS = 6, 3


class CamposDaSonda:
    """Classe de mistura de JanelaCFD."""

    def _campos_da_sonda(self, form: QFormLayout) -> None:
        diametro = self.novo_numero(form, "ui.cfd.d_haste", "m", CASAS_DO_DIAMETRO, 0.0, DIAMETRO_MAXIMO)
        diametro.setSpecialValueText(NADA)
        self.marcas["d_haste"], self.caixas["d_haste"] = self._com_marca(diametro), diametro
        self.insercao = self.novo_numero(form, "ui.cfd.insercao", "D", CASAS, 0.0, 1.0)
        self.giro_haste = self.novo_numero(form, "ui.cfd.giro_haste", "°", CASAS, 0.0, 360.0)
        self.nota_haste = rotulo_longo(self.t("ui.cfd.nota_haste"))
        form.addRow(self.nota_haste)

    def _mostrar_sonda(self, base: Analise | None) -> None:
        for campo in (*(caixa.parentWidget() for caixa in (self.caixas["d_haste"], self.insercao, self.giro_haste)), self.nota_haste):
            self.form_alvo.setRowVisible(campo, linhas_haste.usa_haste(base))

    def _preencher_sonda(self, entradas: dict[str, Any]) -> None:
        """O diâmetro vai com os outros que têm marca."""
        self.insercao.setValue(entradas["insercao_d"])
        self.giro_haste.setValue(entradas["giro_haste"])

    def _ler_sonda(self) -> dict[str, float]:
        return {"insercao_d": self.valor(self.insercao), "giro_haste": self.valor(self.giro_haste)}
