"""A BARRA DOS INSTANTES, embaixo de um desenho que muda com o tempo: os do escoamento (gui/desenhos/vista_instantes.py), em D/U e segundos, ou o projeto e
o fim de cada etapa da parede que recua (gui/desenhos/vista_recuo.py), em anos. Diz qual se vê, e um botão passa-os um a um."""
from __future__ import annotations

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QSlider, QWidget

from gui.widgets.celulas import TradutorDuplo, dica_exata
from idiomas import Tradutor

INTERVALO = 100                  # [ms] entre um e o seguinte, andando sozinho
INTERVALO_ETAPAS = 700           # o mesmo, das etapas: são poucas, e cada uma é outra geometria


class BarraDosInstantes(QWidget):
    mudou = pyqtSignal(int)      # o que se vê agora

    def __init__(self, t: Tradutor, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.t = t
        self.tempos: tuple[float, ...] = ()        # [s], ou [anos] os das etapas
        self.du: float | None = 1.0                # D/U [s]; None = são as etapas
        self.botao = QPushButton()
        self.cursor = QSlider(Qt.Orientation.Horizontal)
        self.rotulo = QLabel()
        self.relogio = QTimer(self)
        linha = QHBoxLayout(self)
        linha.setContentsMargins(0, 0, 0, 0)
        linha.addWidget(self.botao)
        linha.addWidget(self.cursor, 1)
        linha.addWidget(self.rotulo)
        self.botao.clicked.connect(self._ao_clicar)
        self.cursor.valueChanged.connect(self._ao_mudar)
        self.relogio.timeout.connect(self._seguinte)
        self.traduzir(t)

    def definir(self, tempos: tuple[float, ...], du: float | None) -> int:
        """Os instantes que há; devolve o que fica à vista: o mesmo de antes, quando são os mesmos, ou o primeiro; das etapas, a última."""
        if (tempos, du) != (self.tempos, self.du):
            self._parar()
            self.tempos, self.du = tempos, du
            self.relogio.setInterval(INTERVALO_ETAPAS if du is None else INTERVALO)
            self.cursor.blockSignals(True)
            self.cursor.setRange(0, len(tempos) - 1)
            self.cursor.setValue(len(tempos) - 1 if du is None else 0)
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
            dica_exata(self.rotulo, self._texto(self.cursor.value(), TradutorDuplo(self.t)))

    def _texto(self, k: int, t: TradutorDuplo) -> str:
        if self.du is not None:
            return t("ui.des.cfd.instante", k=k + 1, n=len(self.tempos), tempo=self.tempos[k] / self.du, segundos=self.tempos[k])
        return t("ui.des.cfd.etapa", k=k, n=len(self.tempos) - 1, tempo=self.tempos[k]) if k else t("ui.des.cfd.etapa_zero")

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
