"""A BARRA DOS INSTANTES, embaixo do desenho do escoamento no tempo (gui/desenhos/vista_instantes.py): qual se vê, e um botão que os passa um a um."""
from __future__ import annotations

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QSlider, QWidget

from gui.widgets.celulas import TradutorDuplo, dica_exata
from idiomas import Tradutor

INTERVALO = 100                  # [ms] entre um e o seguinte, andando sozinho


class BarraDosInstantes(QWidget):
    mudou = pyqtSignal(int)      # o que se vê agora

    def __init__(self, t: Tradutor, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.t = t
        self.tempos: tuple[float, ...] = ()        # [s]
        self.du = 1.0                              # D/U [s]
        self.botao = QPushButton()
        self.cursor = QSlider(Qt.Orientation.Horizontal)
        self.rotulo = QLabel()
        self.relogio = QTimer(self)
        self.relogio.setInterval(INTERVALO)
        linha = QHBoxLayout(self)
        linha.setContentsMargins(0, 0, 0, 0)
        linha.addWidget(self.botao)
        linha.addWidget(self.cursor, 1)
        linha.addWidget(self.rotulo)
        self.botao.clicked.connect(self._ao_clicar)
        self.cursor.valueChanged.connect(self._ao_mudar)
        self.relogio.timeout.connect(self._seguinte)
        self.traduzir(t)

    def definir(self, tempos: tuple[float, ...], du: float) -> int:
        """Os instantes que há; devolve o que fica à vista: o mesmo de antes, quando são os mesmos, ou o primeiro."""
        if (tempos, du) != (self.tempos, self.du):
            self._parar()
            self.tempos, self.du = tempos, du
            self.cursor.blockSignals(True)
            self.cursor.setRange(0, len(tempos) - 1)
            self.cursor.setValue(0)
            self.cursor.blockSignals(False)
        self._mostrar()
        return self.cursor.value()

    def traduzir(self, t: Tradutor) -> None:
        self.t = t
        self._mostrar()

    def setVisible(self, visivel: bool) -> None:  # noqa: N802 (nome do Qt)
        if not visivel:
            self._parar()
        super().setVisible(visivel)

    def _mostrar(self) -> None:
        self.botao.setText(self.t("ui.des.cfd.parar" if self.relogio.isActive() else "ui.des.cfd.andar"))
        if self.tempos:
            k = self.cursor.value()
            dica_exata(self.rotulo, TradutorDuplo(self.t)("ui.des.cfd.instante", k=k + 1, n=len(self.tempos), tempo=self.tempos[k] / self.du,
                                                          segundos=self.tempos[k]))

    def _ao_mudar(self, k: int) -> None:
        self._mostrar()
        self.mudou.emit(k)

    def _ao_clicar(self) -> None:
        if self.relogio.isActive():
            self._parar()
        else:
            self.relogio.start()
        self._mostrar()

    def _seguinte(self) -> None:
        self.cursor.setValue((self.cursor.value() + 1) % len(self.tempos))

    def _parar(self) -> None:
        self.relogio.stop()
        self._mostrar()
