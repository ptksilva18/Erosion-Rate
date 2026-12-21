"""A caixa numérica do programa: guarda o número EXATO que o usuário digita e nunca o troca em silêncio.

A caixa do Qt (QDoubleSpinBox) tinha três defeitos, medidos em arquivos/261221_mede_caixas_numericas.py (BUGS.md §29):
  1. guarda o valor com as casas que mostra: 0.25451234 m entrava como 0.25451 (o débito GUI-CASAS-DECIMAIS);
  2. come a tecla que não entende e segue: «2.545e-1» virava 2.5451; «0,2545» virava 25 num sistema com ponto
     decimal; «0.2545» virava 25 e «1234.5678» virava 12345678 num sistema com vírgula decimal;
  3. a roda do mouse por cima da caixa muda o valor, mesmo quando o usuário só rola a página.

Aqui:
  - o texto digitado fica como foi digitado; um texto que não é um número, ou um número fora da faixa da caixa, é
    RECUSADO ao sair da caixa: o texto fica nela, em vermelho, com o motivo na dica, e quem lê a caixa (`ler`)
    recebe um ErroEntrada com o campo e o texto. O valor de antes nunca entra na conta no lugar do recusado;
  - o número é lido por core.geometria.rota_csv.ler_numero, o mesmo das tabelas da rota e do riser: o ponto é o
    separador decimal, com expoente opcional, sem separador de milhar. Só num sistema com VÍRGULA decimal, um texto
    com uma vírgula e nenhum ponto também é lido (0,2545): ali a vírgula não tem outro sentido;
  - a caixa mostra as casas do campo quando elas dizem o número inteiro (0.25450) e, quando não dizem, todos os
    dígitos (0.25451234, o repr): o texto da caixa, lido de volta, é sempre o valor guardado;
  - as setas somam o passo em decimal, sobre o número escrito (0.1 + 1 = 1.1);
  - a roda do mouse só muda o valor da caixa que está com o foco; sem ele, rola a página (gui/widgets/roda.py).
"""
from __future__ import annotations

from decimal import Decimal

from PyQt6.QtCore import QLocale
from PyQt6.QtGui import QColor, QPalette, QValidator
from PyQt6.QtWidgets import QAbstractSpinBox, QDoubleSpinBox, QWidget

from core.dnv.avisos import ErroEntrada
from core.geometria.rota_csv import ler_numero
from gui.widgets import textos as tx
from gui.widgets.formatacao import texto_motivo
from gui.widgets.roda import RodaSoComFoco
from idiomas import PADRAO, TEXTOS, Tradutor

# O máximo de casas do Qt (DBL_MAX_10_EXP + DBL_DIG = 308 + 15): com elas, o arredondamento interno da
# QDoubleSpinBox devolve o próprio número para todo |x| ≥ 1e-306, que ainda tem 17 algarismos significativos dentro
# das 323 casas (a régua tests/unit/test_caixa_numerica.py confere de 1e-300 a 1e+300).
CASAS_INTERNAS = 323
# o vermelho do texto recusado: num fundo claro e num fundo escuro (o tema do sistema)
COR_RECUSADO = QColor(176, 0, 32)
COR_RECUSADO_ESCURO = QColor(255, 140, 140)


def ler_texto(texto: str, virgula_decimal: bool) -> float | None:
    """O número do texto, ou None. `virgula_decimal`: o separador decimal do sistema é a vírgula."""
    limpo = texto.strip()
    if virgula_decimal and limpo.count(",") == 1 and "." not in limpo:
        limpo = limpo.replace(",", ".")
    return ler_numero(limpo)


def escrever(valor: float, casas: int) -> str:
    """O número com `casas` casas quando elas o dizem inteiro; senão, com todos os dígitos (o repr)."""
    fixo = f"{valor:.{casas}f}"
    return fixo if float(fixo) == valor else repr(valor)


class CaixaNumerica(RodaSoComFoco, QDoubleSpinBox):
    """`casas`: as casas mostradas; `rotulo`: a chave (idiomas/) do nome do campo, que o motivo da recusa cita (um
    texto que não é chave vai como está); `t`: o tradutor da tela, para a dica da recusa."""

    def __init__(self, casas: int, minimo: float, maximo: float, valor: float = 0.0, rotulo: str = "",
                 t: Tradutor | None = None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.rotulo = rotulo
        self.t = t if t is not None else Tradutor()
        self._casas = casas
        self._recusado: str | None = None
        self._aceito = 0.0   # o último valor aceito: o posto pelo programa, ou o digitado depois de interpretado
        self._virgula = QLocale().decimalPoint() == ","  # a do sistema (o programa não troca o QLocale padrão)
        super().setDecimals(CASAS_INTERNAS)
        self.setRange(minimo, maximo)
        self.sem_foco_pela_roda()
        self.lineEdit().textEdited.connect(self._ao_digitar)
        self.valueChanged.connect(lambda _valor: self._marcar())
        self.editingFinished.connect(self._ao_terminar)
        self.setValue(valor)

    def traduzir(self, t: Tradutor) -> None:
        """A língua e as casas da tela novas: a dica de uma recusa se escreve de novo."""
        self.t = t
        self._marcar()

    # ---- as casas mostradas (não as guardadas) ----------------------------------------------------
    def decimals(self) -> int:
        return self._casas

    def setDecimals(self, casas: int) -> None:  # noqa: N802 (nome do Qt)
        """Só o texto muda: o valor guardado é sempre o inteiro."""
        self._casas = casas
        self.setValue(self.value())

    # ---- o texto ↔ o número -----------------------------------------------------------------------
    def _lido(self, texto: str) -> float | None:
        """O número do texto, se ele é um número DENTRO da faixa."""
        valor = ler_texto(texto, self._virgula)
        return valor if valor is not None and self.minimum() <= valor <= self.maximum() else None

    def validate(self, texto: str, posicao: int) -> tuple[QValidator.State, str, int]:
        """Nunca Invalid (o Qt comeria a tecla): o que não é número fica no texto e é recusado ao sair da caixa."""
        estado = QValidator.State.Acceptable if self._lido(texto) is not None else QValidator.State.Intermediate
        return estado, texto, posicao

    def fixup(self, texto: str) -> str:
        """O Qt chama aqui quando interpreta um texto que não vale: ele é recusado, e fica como está. O valor volta ao
        último aceito: o Qt já tinha guardado o começo do texto («1» de «1,500») enquanto se digitava."""
        self._recusado = texto
        super().setValue(self._aceito)
        self._marcar()
        return texto

    def valueFromText(self, texto: str) -> float:  # noqa: N802 (nome do Qt)
        valor = self._lido(texto)
        return self.value() if valor is None else valor  # o Qt valida antes: None não chega aqui

    def textFromValue(self, valor: float) -> str:  # noqa: N802 (nome do Qt)
        return self._recusado if self._recusado is not None else escrever(valor, self._casas)

    def setValue(self, valor: float) -> None:  # noqa: N802 (nome do Qt)
        """O programa põe um valor: o texto recusado sai."""
        self._recusado = None
        super().setValue(valor)
        self._aceito = self.value()
        self._marcar()

    def _interpretar(self) -> None:
        """O texto que está na caixa vira o valor aceito, ou é recusado (`fixup`)."""
        self.interpretText()
        self._ao_terminar()

    def _ao_terminar(self) -> None:
        if self._recusado is None:
            self._aceito = self.value()

    def _ao_digitar(self, _texto: str) -> None:
        self._recusado = None
        self._marcar()

    # ---- a recusa ---------------------------------------------------------------------------------
    @property
    def recusado(self) -> str | None:
        """O texto recusado que está na caixa, ou None (o texto vale, e `value()` é o número dele)."""
        self._interpretar()
        return self._recusado

    def _motivo(self) -> ErroEntrada | None:
        """Por que o texto foi recusado: não é um número, ou está fora da faixa da caixa. None = não foi."""
        if self._recusado is None:
            return None
        campo = tx.chave(self.rotulo) if self.rotulo in TEXTOS[PADRAO] else self.rotulo
        if ler_texto(self._recusado, self._virgula) is None:
            return ErroEntrada("erro.caixa.numero", campo=campo, texto=self._recusado)
        return ErroEntrada("erro.caixa.faixa", campo=campo, texto=self._recusado, minimo=self.minimum(),
                           maximo=self.maximum())

    def erro(self) -> ErroEntrada | None:
        """O motivo da recusa do texto que está na caixa AGORA (o digitado e ainda não interpretado também)."""
        self._interpretar()
        return self._motivo()

    def ler(self) -> float:
        """O número da caixa; ErroEntrada se o texto foi recusado."""
        erro = self.erro()
        if erro is not None:
            raise erro
        return self.value()

    def _marcar(self) -> None:
        """O texto recusado em vermelho, com o motivo na dica; um valor com mais dígitos que as casas do campo também
        vai à dica, inteiro (ele pode não caber na largura da caixa)."""
        editor = self.lineEdit()
        motivo = self._motivo()
        if motivo is not None:
            paleta = QPalette(self.palette())
            escuro = paleta.color(QPalette.ColorRole.Base).lightness() < 128
            for grupo in (QPalette.ColorGroup.Active, QPalette.ColorGroup.Inactive):
                paleta.setColor(grupo, QPalette.ColorRole.Text, COR_RECUSADO_ESCURO if escuro else COR_RECUSADO)
            editor.setPalette(paleta)
            self.setToolTip(texto_motivo(motivo, self.t))
            return
        editor.setPalette(QPalette())  # a paleta herdada de volta
        valor = self.value()
        self.setToolTip("" if float(f"{valor:.{self._casas}f}") == valor else repr(valor))

    # ---- as setas e a roda ------------------------------------------------------------------------
    def stepBy(self, passos: int) -> None:  # noqa: N802 (nome do Qt)
        if self.recusado is not None:
            return  # um texto recusado não vira outro número por uma seta
        novo = float(Decimal(repr(self.value())) + passos * Decimal(repr(self.singleStep())))
        self.setValue(min(max(novo, self.minimum()), self.maximum()))
        self.selectAll()

    def stepEnabled(self) -> QAbstractSpinBox.StepEnabledFlag:  # noqa: N802 (nome do Qt)
        if self._recusado is not None:
            return QAbstractSpinBox.StepEnabledFlag.StepNone
        return super().stepEnabled()
