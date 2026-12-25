"""A página da CARCAÇA EXATA na janela da análise de CFD (gui/dialogs/cfd.py), que só aparece com uma base que é um duto flexível: se ela entra na malha, as
medidas da tira (core/cfd/caso_carcaca.py), que se digitam na mesma janela da camada de um riser (gui/dialogs/camada.py), o passo ao longo do duto, o tamanho
das faces nas tiras e o disco da erosão. Nenhuma medida da tira tem valor sugerido.

Com um riser que já tem a camada da carcaça, é a de lá que vale: as medidas somem daqui, com uma nota no lugar. As que se deram continuam guardadas.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from PyQt6.QtWidgets import QCheckBox, QFileDialog, QHBoxLayout, QPushButton, QVBoxLayout, QWidget

from core.analises import Analise
from core.cfd import caso_carcaca
from core.cfd.caso_carcaca import CasoCarcaca
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from core.geometria import riser
from core.geometria.camadas.dados import MAIOR_MM
from core.geometria.pontos_csv import ler_csv
from core.geometria.riser import CARCACA, DADOS
from gui.dialogs.camada import JanelaCamada
from gui.tipos import linhas_carcaca
from gui.widgets.accessible_window import alinhar_formularios, rotulo_longo
from gui.widgets.formatacao import texto_motivo
from gui.widgets.tabela_passos import NO_CSV, TabelaPassos

CASAS = 3
MENOR_MM = 0.001


class PaginaDaCarcaca:
    """Classe de mistura de JanelaCFD."""

    def _pagina_carcaca(self) -> QWidget:
        t = self.t
        self.dados_da_tira: dict[str, Any] | None = None         # os da camada, como o projeto os guarda
        self.carcaca_guardada = CasoCarcaca().para_dict()        # a de quando a janela se encheu
        self.janela_camada: JanelaCamada | None = None
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        antes = len(self.formularios)
        form = self.form_carcaca = self.nova_moldura("ui.cfd.carcaca.grupo.malha", coluna)
        self.carcaca_exata = QCheckBox(t("ui.cfd.carcaca.exata"))
        form.addRow(self.carcaca_exata)
        self.espessura_carcaca = self.novo_numero(form, "ui.cfd.carcaca.espessura", "mm", CASAS, MENOR_MM, MAIOR_MM)
        self.marca_espessura_carcaca = self._com_marca(self.espessura_carcaca)
        self.linha_da_tira = QWidget()
        lado_a_lado = QHBoxLayout(self.linha_da_tira)
        lado_a_lado.setContentsMargins(0, 0, 0, 0)
        self.estado_da_tira = rotulo_longo("")
        self.botao_tira = QPushButton(t("ui.camada.botao"))
        lado_a_lado.addWidget(self.botao_tira)
        lado_a_lado.addWidget(self.estado_da_tira, 1)
        form.addRow(t("ui.cfd.carcaca.dados"), self.linha_da_tira)
        self.nota_do_riser = rotulo_longo(t("ui.cfd.carcaca.nota.do_riser"))
        form.addRow(self.nota_do_riser)
        self.tamanho_carcaca = self.novo_numero(form, "ui.cfd.carcaca.tamanho", "°", CASAS, caso_carcaca.TAMANHO_MINIMO, caso_carcaca.TAMANHO_MAXIMO)
        self.disco_carcaca = self.novo_numero(form, "ui.cfd.carcaca.disco", "mm", CASAS, MENOR_MM, MAIOR_MM)
        self.marca_disco_carcaca = self._com_marca(self.disco_carcaca)
        form.addRow(rotulo_longo(t("ui.cfd.carcaca.nota.malha")))
        form = self.nova_moldura("ui.cfd.carcaca.grupo.passos", coluna)
        self.passos_carcaca = TabelaPassos(t)
        self.passos_carcaca.ao_importar = self._importar_passos
        form.addRow(self.passos_carcaca)
        self.recado_passos = rotulo_longo("")
        form.addRow(self.recado_passos)
        form.addRow(rotulo_longo(t("ui.cfd.carcaca.nota.passos")))
        alinhar_formularios(*self.formularios[antes:])
        coluna.addStretch(1)
        self.botao_tira.clicked.connect(self.abrir_tira)
        return pagina

    # ---- a base ------------------------------------------------------------------------------------------------------------------------------------
    def _mostrar_carcaca(self, base: Analise | None) -> None:
        self.abas.setTabVisible(self.abas.indexOf(self.pagina_carcaca), linhas_carcaca.usa_carcaca(base))
        dela = linhas_carcaca.do_riser(base) is not None
        for campo, vale in ((self.espessura_carcaca.parentWidget(), not dela), (self.linha_da_tira, not dela), (self.nota_do_riser, dela)):
            self.form_carcaca.setRowVisible(campo, vale)

    # ---- a tira -------------------------------------------------------------------------------------------------------------------------------------
    def abrir_tira(self) -> None:
        """A janela dos dados da camada, por cima desta; o OK dela os põe aqui. O diâmetro é o da análise de erosão de base."""
        caso: Caso | None = self._caso_da_base()
        espessura = self.espessura_carcaca.value() if self.marca_espessura_carcaca.isChecked() else None
        janela = JanelaCamada(self.t, CARCACA, 1, None if caso is None else 1.0e3 * caso.d, espessura, self.dados_da_tira, self)
        janela.accepted.connect(lambda: self._por_tira(janela.ler()))
        self.janela_camada = janela
        janela.open()

    def _por_tira(self, dados: dict[str, Any] | None) -> None:
        self.dados_da_tira = dados
        camada = None if dados is None else riser.camada({"tipo": CARCACA, "espessura_mm": 1.0, DADOS: dados}, 1)       # a espessura não entra no que falta
        self.estado_da_tira.setText(linhas_carcaca.estado(camada, self.t))

    # ---- o passo ------------------------------------------------------------------------------------------------------------------------------------
    def _escolher_csv_dos_passos(self) -> Path | None:
        """A pergunta do arquivo (isolada para as réguas). None = cancelou."""
        caminho, _ = QFileDialog.getOpenFileName(self, self.t("ui.cfd.carcaca.importar"), "", self.t("ui.rota.filtro_csv"))
        return Path(caminho) if caminho else None

    def _importar_passos(self) -> None:
        caminho = self._escolher_csv_dos_passos()
        if caminho is not None:
            self.importar_passos(caminho)

    def importar_passos(self, caminho: Path) -> bool:
        """Os lugares do arquivo entram no lugar dos da tabela; um arquivo recusado não a muda."""
        try:
            linhas = ler_csv(caminho.read_text(encoding="utf-8"), NO_CSV)
        except (OSError, UnicodeDecodeError) as erro:
            self.recado_passos.setText(self.t("ui.rota.csv_ilegivel", caminho=str(caminho), erro=str(erro)))
            return False
        except ErroEntrada as erro:
            self.recado_passos.setText(texto_motivo(erro, self.t))
            return False
        self.passos_carcaca.do_csv(linhas)
        self.recado_passos.setText(self.t("ui.cfd.carcaca.csv_lido", n=len(linhas), caminho=str(caminho)))
        return True

    # ---- a tela ↔ a análise ------------------------------------------------------------------------------------------------------------------------------
    def _preencher_carcaca(self, e: CasoCarcaca) -> None:
        bruto = self.carcaca_guardada = e.para_dict()
        self.carcaca_exata.setChecked(e.exata)
        for marca, caixa, valor in ((self.marca_espessura_carcaca, self.espessura_carcaca, None if e.camada is None else e.camada.espessura_mm),
                                    (self.marca_disco_carcaca, self.disco_carcaca, e.disco_mm)):
            marca.setChecked(valor is not None)
            if valor is not None:
                caixa.setValue(valor)
        self._por_tira(None if e.camada is None else bruto["camada"].get(DADOS))
        self.tamanho_carcaca.setValue(e.tamanho)
        self.passos_carcaca.definir(bruto["passos"])
        self.recado_passos.setText("")

    def _ler_carcaca(self) -> dict[str, Any]:
        """ErroEntrada com os dados da tira sem a espessura, ou com um lugar do passo que não é um número. Com a página fora da vista, a janela não pede a
        correção: vale a carcaça de quando ela se encheu."""
        try:
            return self._carcaca_da_pagina()
        except ErroEntrada:
            if self.abas.isTabVisible(self.abas.indexOf(self.pagina_carcaca)):
                raise
            return self.carcaca_guardada

    def _carcaca_da_pagina(self) -> dict[str, Any]:
        camada = None
        if self.marca_espessura_carcaca.isChecked():
            camada = {"tipo": CARCACA, "espessura_mm": self.valor(self.espessura_carcaca)}
            if self.dados_da_tira is not None:
                camada[DADOS] = self.dados_da_tira
        elif self.dados_da_tira is not None:
            raise ErroEntrada("erro.cfd.carcaca_sem_espessura")
        return {"exata": self.carcaca_exata.isChecked(), "camada": camada, "passos": self.passos_carcaca.ler(),
                "tamanho": self.valor(self.tamanho_carcaca), "disco_mm": self.valor(self.disco_carcaca) if self.marca_disco_carcaca.isChecked() else None}
