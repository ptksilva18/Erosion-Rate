"""AS MEDIDAS DE UM CHOKE na janela da análise de CFD (gui/dialogs/cfd.py): a página da guarnição, do furo e da saída (core/cfd/caso_choke.py), que só aparece
com uma base que é a galeria de um. Nenhuma tem valor sugerido: a caixa de uma que falta mostra um traço, que não é um número, e marcá-la sem digitar nada é recusado
à vista. Uma medida que o programa sabe tirar das outras aparece na caixa desligada dela.

Num choke o escoamento é sempre no tempo (core/cfd/dominio.py): a marca da página do tempo fica ligada e presa. Trocada a base por uma que não é um, ela volta
ao que era: quem só passou por um choke na lista das bases não sai com uma simulação longa que não pediu.
"""
from __future__ import annotations

import dataclasses
from typing import Any

from PyQt6.QtWidgets import QCheckBox, QVBoxLayout, QWidget

from core import analises as an
from core.analises import Analise
from core.cfd import caso_choke
from core.cfd.caso_choke import CasoChoke
from core.dnv.caso import Caso
from gui.tipos import linhas_choke
from gui.widgets.accessible_window import alinhar_formularios, rotulo_longo
from gui.widgets.caixa_numerica import CaixaNumerica
from gui.widgets.roda import CaixaInteira

CASAS_DO_COMPRIMENTO, CASAS = 6, 3
NADA = "—"
GRUPOS = (("corpo", ("altura", "l_furo", "d_saida", "alfa_saida")), ("gaiola", ("d_furo", "n_janelas", "n_fileiras", "d_janela", "passo", "base", "giro")),
          ("obturador", ("abertura",)))
SEMPRE = ("n_fileiras", "giro")  # os que valem sem a marca «informado»
QUE_SAEM = ("altura", "base", "d_saida")       # os que, sem a marca, saem dos outros


class PaginaDoChoke:
    """Classe de mistura de JanelaCFD."""

    def _pagina_choke(self) -> QWidget:
        t = self.t
        self.caixas_choke: dict[str, CaixaNumerica | CaixaInteira] = {}
        self.marcas_choke: dict[str, QCheckBox] = {}
        self.altura_da_erosao = 0.0       # a da galeria da base [m]; 0 enquanto não se sabe
        self.tempo_antes: bool | None = None           # a marca do escoamento no tempo antes de o choke a prender; None com ela livre
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        antes = len(self.formularios)
        for grupo, campos in GRUPOS:
            form = self.nova_moldura("ui.cfd.choke.grupo." + grupo, coluna)
            for campo in campos:
                self.caixas_choke[campo] = self._caixa_do_choke(form, campo)
                if campo not in SEMPRE:
                    self.marcas_choke[campo] = self._com_marca(self.caixas_choke[campo])
            form.addRow(rotulo_longo(t("ui.cfd.choke.nota." + grupo)))
        for caixa in self.caixas_choke.values():
            caixa.valueChanged.connect(lambda _valor: self._mostrar_os_que_saem())
        for marca in self.marcas_choke.values():
            marca.toggled.connect(lambda _ligada: self._mostrar_os_que_saem())
        alinhar_formularios(*self.formularios[antes:])
        coluna.addStretch(1)
        return pagina

    def _caixa_do_choke(self, form: Any, campo: str) -> CaixaNumerica | CaixaInteira:
        rotulo = "ui.cfd.choke." + campo
        # o menor número da caixa é o que não vale, e aparece como um traço
        inteiras = {"n_janelas": (caso_choke.JANELAS_MINIMO - 1, caso_choke.JANELAS_MAXIMO), "n_fileiras": (1, caso_choke.FILEIRAS_MAXIMO)}
        if campo in inteiras:
            linha, caixa = self._linha_inteira(*inteiras[campo], None)
            form.addRow(self.t(rotulo), linha)
        elif campo in caso_choke.COMPRIMENTOS:
            caixa = self.novo_numero(form, rotulo, "m", CASAS_DO_COMPRIMENTO, 0.0, caso_choke.MAIOR)
        else:
            caixa = self.novo_numero(form, rotulo, "°", CASAS, 0.0, 360.0 if campo == "giro" else caso_choke.ALFA_MAXIMO)
        if campo not in SEMPRE:
            caixa.setSpecialValueText(NADA)
        return caixa

    def _mostrar_choke(self, base: Analise | None) -> None:
        e_choke = linhas_choke.usa_choke(base)
        self.abas.setTabVisible(self.abas.indexOf(self.pagina_choke), e_choke)
        self.tempo_ligado.setEnabled(not e_choke)
        if e_choke and self.tempo_antes is None:
            self.tempo_antes = self.tempo_ligado.isChecked()
            self.tempo_ligado.setChecked(True)
        elif not e_choke and self.tempo_antes is not None:
            self.tempo_ligado.setChecked(self.tempo_antes)
            self.tempo_antes = None
        if e_choke:
            self.altura_da_erosao = Caso.de_dict(base.entradas).h_galeria if an.erro_das_entradas(base) is None else 0.0
            self._mostrar_os_que_saem()

    def _mostrar_os_que_saem(self) -> None:
        """Os de QUE_SAEM sem a marca «informado», nas caixas desligadas: a altura da galeria na análise de erosão, a das fileiras no meio dela e o diâmetro
        do furo. Um traço quando falta um dos de que eles saem."""
        valor = {campo: caixa.value() for campo, caixa in self.caixas_choke.items()}
        livre = {campo: not marca.isChecked() for campo, marca in self.marcas_choke.items()}
        altura = self.altura_da_erosao if livre["altura"] else valor["altura"]
        n, passo = valor["n_fileiras"] - 1, 0.0 if livre["passo"] else valor["passo"]
        sai = {"altura": altura, "base": max(altura - n * passo, 0.0) / 2.0 if n == 0 or passo > 0.0 else 0.0,
               "d_saida": 0.0 if livre["d_furo"] else valor["d_furo"]}
        for campo in QUE_SAEM:
            if livre[campo]:
                self.caixas_choke[campo].setValue(sai[campo])

    def _preencher_choke(self, e: CasoChoke) -> None:
        for campo, caixa in self.caixas_choke.items():
            valor = getattr(e, campo)
            if campo in self.marcas_choke:
                self.marcas_choke[campo].setChecked(valor is not None)
            caixa.setValue(caixa.minimum() if valor is None else valor)
        self._mostrar_os_que_saem()

    def _ler_choke(self) -> dict[str, Any]:
        lidos = {}
        for campo, caixa in self.caixas_choke.items():
            vale = campo not in self.marcas_choke or self.marcas_choke[campo].isChecked()
            lidos[campo] = None if not vale else caixa.value() if isinstance(caixa, CaixaInteira) else self.valor(caixa)
        return dataclasses.replace(CasoChoke(), **lidos).para_dict()
