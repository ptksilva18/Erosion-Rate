"""A FAIXA DE CORES de um campo do CFD: o mínimo e o máximo que o usuário quer em vez dos do desenho, e a escala. Uma caixa que não está marcada fica com o do
desenho, que a janela diz ao lado dela."""
from __future__ import annotations

from PyQt6.QtWidgets import QCheckBox, QGridLayout, QGroupBox, QVBoxLayout, QWidget

from core import parametros_campos
from core.geometria.faixa import FaixaPedida
from gui.widgets.accessible_window import JanelaAcessivel, campo_numerico, rotulo_longo
from idiomas import Tradutor


class JanelaFaixa(JanelaAcessivel):
    def __init__(self, t: Tradutor, nome: str, unidade: str, extremos: tuple[float, float], pedida: FaixaPedida, parent: QWidget | None = None) -> None:
        """`nome`: o do campo, já na língua da tela; `extremos`: o menor e o maior valor do desenho."""
        super().__init__(t("ui.cores.janela.titulo"), parent)
        self.t = t
        moldura = QGroupBox(f"{nome} [{unidade}]" if unidade else nome)
        grade = QGridLayout(moldura)
        self.marcas, self.caixas = {}, {}
        for linha, (chave, valor, do_desenho) in enumerate((("minimo", pedida.minimo, extremos[0]), ("maximo", pedida.maximo, extremos[1]))):
            marca = QCheckBox(t(f"ui.cores.janela.{chave}"))
            campo, caixa = campo_numerico(do_desenho if valor is None else valor, unidade, decimais=6, minimo=-1.0e30, maximo=1.0e30,
                                          rotulo=f"ui.cores.janela.{chave}", t=t)
            marca.toggled.connect(caixa.setEnabled)
            marca.setChecked(valor is not None)
            caixa.setEnabled(valor is not None)
            grade.addWidget(marca, linha, 0)
            grade.addWidget(campo, linha, 1)
            grade.addWidget(rotulo_longo(t(f"ui.cores.janela.{chave}_do_desenho", valor=do_desenho)), linha, 2)
            self.marcas[chave], self.caixas[chave] = marca, caixa
        grade.setColumnStretch(2, 1)
        self.logaritmica = QCheckBox(t("ui.cores.logaritmica"))
        self.logaritmica.setChecked(pedida.logaritmica)
        grade.addWidget(self.logaritmica, 2, 0, 1, 3)
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        coluna.addWidget(moldura)
        coluna.addWidget(rotulo_longo(t("ui.cores.janela.nota")))
        coluna.addStretch(1)
        self.definir_conteudo(pagina)

    def pedida(self) -> FaixaPedida:
        extremos = {chave: self.valor(self.caixas[chave]) if marca.isChecked() else None for chave, marca in self.marcas.items()}
        return FaixaPedida(**extremos, logaritmica=self.logaritmica.isChecked())

    def recusa(self) -> str:
        pedida = self.pedida()
        if parametros_campos.recusar(pedida) is None:
            return ""
        return self.t("ui.cores.janela.logaritmica_positiva" if pedida.logaritmica and min(
            v for v in (pedida.minimo, pedida.maximo) if v is not None) <= 0.0 else "ui.cores.janela.ordem")
