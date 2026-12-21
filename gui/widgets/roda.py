"""A roda do mouse nas caixas de entrada: só muda a caixa que está com o foco (BUGS.md §29).

O padrão do Qt muda o valor de uma caixa numérica, ou a escolha de uma lista, quando a roda gira por cima dela,
mesmo sem o foco. Numa página que rola, rolar para ler as entradas trocava em silêncio um diâmetro ou o componente
(medido em arquivos/261221_mede_caixas_numericas.py: D 0.1 → 1e-05 m e «curva» → «te_cego» com um passo da roda).
Aqui, sem o foco, o evento passa adiante e a página rola; a roda também não dá o foco à caixa.
"""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QWheelEvent
from PyQt6.QtWidgets import QSpinBox


class RodaSoComFoco:
    """Entra ANTES da classe do Qt nas bases da caixa (class Caixa(RodaSoComFoco, QDoubleSpinBox)); a caixa chama
    `sem_foco_pela_roda()` ao nascer."""

    def sem_foco_pela_roda(self) -> None:
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def wheelEvent(self, evento: QWheelEvent) -> None:  # noqa: N802 (nome do Qt)
        if self.hasFocus():
            super().wheelEvent(evento)
        else:
            evento.ignore()


class CaixaInteira(RodaSoComFoco, QSpinBox):
    """Uma contagem (o número de pontos de um gráfico): a caixa de inteiros do Qt, com a roda só com o foco."""

    def __init__(self) -> None:
        super().__init__()
        self.sem_foco_pela_roda()
