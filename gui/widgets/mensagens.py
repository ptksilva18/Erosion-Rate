"""O painel de mensagens: UMA lista com tudo o que o programa diz — o registro, os avisos de cada cálculo e os
erros (de entrada, de cálculo, de arquivo) —, cada linha com a hora, a gravidade, a análise de origem e o texto.

Por quê (D-2026-12-18-5): o dono pediu «log e msg, erros etc… aqui». Um erro que aparece só dentro de uma janela
some quando ela fecha; aqui fica até o usuário limpar. Um aviso repetido ensina o usuário a não ler avisos: dentro
de um mesmo cálculo, só a repetição IDÊNTICA sai — nenhuma linha diferente some.

A língua (BUGS.md §11): o painel guarda cada linha como texto guardado (a chave e os campos, gui/widgets/textos.py),
e a linha inteira — a gravidade, a origem e o texto — se escreve de novo quando a língua da tela muda. Só o que vem
de fora do programa (a mensagem de erro do sistema operacional) fica como veio.

As colunas (BUGS.md §11): a hora, a gravidade e a origem ficam numa linha só e nascem na largura do texto mais largo,
medida pelo programa (gui/widgets/colunas.py); o usuário pode arrastar a divisa de cada uma, e a largura que ele
deu fica até ele dar duplo clique na divisa, que volta à largura do texto. O texto da mensagem ocupa o resto.

Clicar numa linha que tem análise de origem avisa a janela principal (`origem_escolhida`), que seleciona a análise.
"""
from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QGuiApplication, QIcon
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from gui.icones import acoes
from gui.widgets.accessible_window import campo_escolha
from gui.widgets.colunas import largura_coluna, sem_quebra
from gui.widgets.textos import chave, em

INFO, AVISO, ERRO = "info", "aviso", "erro"
GRAVIDADES = (INFO, AVISO, ERRO)
TODAS = "todas"
FILTROS = (TODAS, INFO, AVISO, ERRO)
CHAVES_GRAVIDADE = {INFO: "ui.msg.gravidade.info", AVISO: "ui.msg.gravidade.aviso", ERRO: "ui.msg.gravidade.erro"}
CHAVES_FILTRO = {TODAS: "ui.msg.filtro.todas", INFO: "ui.msg.filtro.info", AVISO: "ui.msg.filtro.aviso",
                 ERRO: "ui.msg.filtro.erro"}
CHAVES_COLUNAS = ("ui.msg.col.hora", "ui.msg.col.gravidade", "ui.msg.col.origem", "ui.msg.col.texto")
COLUNA_GRAVIDADE, COLUNA_TEXTO = 1, 3
COLUNAS_CURTAS = range(COLUNA_TEXTO)  # a hora, a gravidade e a origem


def linhas_unicas(linhas: Iterable[str]) -> list[str]:
    """As linhas na ordem da 1.ª aparição, sem a repetição idêntica (as vazias saem)."""
    vistas: set[str] = set()
    saida: list[str] = []
    for linha in linhas:
        texto = linha.rstrip()
        if texto and texto not in vistas:
            vistas.add(texto)
            saida.append(texto)
    return saida


@dataclass(frozen=True)
class Mensagem:
    """Uma linha do painel como ela se lê AGORA, na língua da tela."""
    hora: str          # HH:MM:SS, hora local
    gravidade: str     # INFO, AVISO ou ERRO
    origem: str        # o nome da análise na hora da mensagem ("" = o programa)
    id_origem: str     # o identificador da análise ("" = nenhuma)
    texto: str         # com as casas decimais da tela
    texto_exato: str = ""  # o mesmo texto com todos os dígitos: a dica, o Copy e o Export (D-2026-12-19-4)


@dataclass(frozen=True)
class _Registro:
    """Uma linha do painel como foi guardada: o texto e a origem como textos guardados (ou texto pronto)."""
    hora: str
    gravidade: str
    origem: Any
    id_origem: str
    texto: Any


class PainelMensagens(QWidget):
    origem_escolhida = pyqtSignal(str)  # o identificador da análise da linha clicada

    def __init__(self, parent: QWidget | None = None, relogio: Callable[[], datetime] = datetime.now) -> None:
        super().__init__(parent)
        self._relogio = relogio
        self._t: Callable[..., str] = lambda chave, **_: chave
        self._registros: list[_Registro] = []
        self.mensagens: list[Mensagem] = []
        self.ajustadas_pelo_usuario: set[int] = set()  # as colunas curtas cuja divisa o usuário arrastou
        self._ajustando = False
        self._icones: dict[str, QIcon] = {gravidade: acoes.icone(gravidade) for gravidade in GRAVIDADES}
        linha_filtro, self.filtro = campo_escolha([])
        self.rotulo_filtro = QLabel()
        self.botao_copiar = QPushButton()
        self.botao_exportar = QPushButton()
        self.botao_limpar = QPushButton()
        topo = QHBoxLayout()
        topo.setContentsMargins(0, 0, 0, 0)
        topo.addWidget(self.rotulo_filtro)
        topo.addWidget(linha_filtro)
        topo.addStretch(1)
        for botao in (self.botao_copiar, self.botao_exportar, self.botao_limpar):
            topo.addWidget(botao)
        self.tabela = QTableWidget(0, len(CHAVES_COLUNAS))
        self.tabela.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabela.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabela.setWordWrap(True)  # só o texto da mensagem quebra: as colunas curtas usam o DelegadoSemQuebra
        self.tabela.verticalHeader().setVisible(False)
        sem_quebra(self.tabela, COLUNAS_CURTAS)
        cabecalho = self.tabela.horizontalHeader()
        for coluna in COLUNAS_CURTAS:
            cabecalho.setSectionResizeMode(coluna, QHeaderView.ResizeMode.Interactive)
        cabecalho.setSectionResizeMode(COLUNA_TEXTO, QHeaderView.ResizeMode.Stretch)
        cabecalho.sectionResized.connect(self._coluna_redimensionada)
        cabecalho.sectionHandleDoubleClicked.connect(self.reajustar_coluna)
        coluna = QVBoxLayout(self)
        coluna.setContentsMargins(0, 0, 0, 0)
        coluna.addLayout(topo)
        coluna.addWidget(self.tabela, 1)
        self.filtro.currentIndexChanged.connect(self._redesenhar)
        self.botao_copiar.clicked.connect(self.copiar)
        self.botao_limpar.clicked.connect(self.limpar)
        self.botao_exportar.clicked.connect(self._exportar_pela_tela)
        self.tabela.cellClicked.connect(self._clicou)
        self.traduzir(self._t)

    def desenhar_icones(self) -> None:
        """Os da gravidade, de novo nas cores do tema do sistema."""
        self._icones = {gravidade: acoes.icone(gravidade) for gravidade in GRAVIDADES}
        self._redesenhar()

    # ---- a língua -------------------------------------------------------------------------------
    def traduzir(self, t: Callable[..., str]) -> None:
        """A língua nova vale para os títulos E para as linhas já escritas (cada uma se escreve de novo)."""
        self._t = t
        self.rotulo_filtro.setText(t("ui.msg.filtro"))
        atual = self.filtro.currentData() or TODAS
        self.filtro.blockSignals(True)
        self.filtro.clear()
        for filtro in FILTROS:
            self.filtro.addItem(t(CHAVES_FILTRO[filtro]), filtro)
        self.filtro.setCurrentIndex(FILTROS.index(atual))
        self.filtro.blockSignals(False)
        self.botao_copiar.setText(t("ui.msg.copiar"))
        self.botao_exportar.setText(t("ui.msg.exportar"))
        self.botao_limpar.setText(t("ui.msg.limpar"))
        self.tabela.setHorizontalHeaderLabels([t(c) for c in CHAVES_COLUNAS])
        self.mensagens = [self._escrever(r) for r in self._registros]
        self._redesenhar()

    def _exato(self) -> Callable[..., str]:
        """O tradutor de todos os dígitos (o da tela, se ele não sabe escrever de outro jeito)."""
        exato = getattr(self._t, "exato", None)
        return exato() if callable(exato) else self._t

    def _escrever(self, r: _Registro) -> Mensagem:
        return Mensagem(r.hora, r.gravidade, str(em(r.origem, self._t)), r.id_origem, str(em(r.texto, self._t)),
                        str(em(r.texto, self._exato())))

    # ---- escrever -------------------------------------------------------------------------------
    def registrar(self, texto: Any, gravidade: str = INFO, origem: Any = "", id_origem: str = "") -> Mensagem:
        """Uma linha nova. `texto` e `origem`: um texto guardado (gui/widgets/textos.py), que acompanha a língua
        da tela, ou um texto pronto, que fica como veio."""
        if gravidade not in GRAVIDADES:
            raise ValueError(f"gravidade desconhecida: {gravidade!r}")
        registro = _Registro(self._relogio().strftime("%H:%M:%S"), gravidade, origem, id_origem, texto)
        self._registros.append(registro)
        mensagem = self._escrever(registro)
        self.mensagens.append(mensagem)
        if self._passa(mensagem):
            self._acrescentar(mensagem)
        return mensagem

    def mostrar_avisos(self, avisos: Iterable[Any], origem: Any = "", id_origem: str = "") -> list[str]:
        """Os avisos de UM cálculo, cada um uma vez (a repetição idêntica na língua de agora sai, como em
        `linhas_unicas`); devolve as linhas registradas, escritas (para as réguas)."""
        vistas: set[str] = set()
        registradas: list[str] = []
        exato = self._exato()
        for aviso in avisos:
            texto = str(em(aviso, self._t)).rstrip()
            chave_exata = str(em(aviso, exato)).rstrip()   # a repetição medida em todos os dígitos
            if not chave_exata or chave_exata in vistas:
                continue
            vistas.add(chave_exata)
            guardado = callable(getattr(aviso, "em", None))  # o texto pronto entra sem o espaço do fim, como antes
            self.registrar(aviso if guardado else texto, AVISO, origem, id_origem)
            registradas.append(texto)
        return registradas

    def erro(self, texto: Any, origem: Any = "", id_origem: str = "") -> Mensagem:
        return self.registrar(texto, ERRO, origem, id_origem)

    def limpar(self) -> None:
        self._registros.clear()
        self.mensagens.clear()
        self._redesenhar()

    # ---- ler, copiar, exportar ----------------------------------------------------------------------
    def visiveis(self) -> list[Mensagem]:
        return [m for m in self.mensagens if self._passa(m)]

    def texto_tabulado(self, mensagens: Iterable[Mensagem] | None = None) -> str:
        """As mensagens (as visíveis, por padrão) em texto separado por tabulação, com o cabeçalho, uma por linha.
        Uma quebra de linha dentro do texto vira espaço, para cada mensagem caber em UMA linha. O texto vai com
        TODOS os dígitos (o Copy e o Export levam o valor exato, D-2026-12-19-4)."""
        t = self._t
        linhas = ["\t".join(t(c) for c in CHAVES_COLUNAS)]
        for m in self.visiveis() if mensagens is None else mensagens:
            campos = (m.hora, t(CHAVES_GRAVIDADE[m.gravidade]), m.origem, m.texto_exato or m.texto)
            linhas.append("\t".join(" ".join(c.split()) if "\n" in c or "\t" in c else c for c in campos))
        return "\n".join(linhas) + "\n"

    def copiar(self) -> str:
        texto = self.texto_tabulado()
        QGuiApplication.clipboard().setText(texto)
        return texto

    def exportar(self, caminho: Path) -> None:
        """Grava as mensagens visíveis em UTF-8 com quebra LF (o OSError sobe para quem chamou)."""
        Path(caminho).write_bytes(self.texto_tabulado().encode("utf-8"))

    def _escolher_destino(self) -> Path | None:
        """O diálogo do Export (isolado para as réguas)."""
        from PyQt6.QtWidgets import QFileDialog

        caminho, _ = QFileDialog.getSaveFileName(self, self._t("ui.msg.exportar_titulo"), "messages.txt",
                                                 self._t("ui.msg.exportar_filtro"))
        return Path(caminho) if caminho else None

    def _exportar_pela_tela(self) -> None:
        caminho = self._escolher_destino()
        if caminho is None:
            return
        try:
            self.exportar(caminho)
        except OSError as erro:  # a mensagem do sistema operacional fica como veio
            self.erro(chave("ui.msg.erro_exportar", nome=caminho.name, erro=str(erro)))
            return
        self.registrar(chave("ui.msg.exportado", caminho=caminho))

    # ---- a tabela -------------------------------------------------------------------------------
    def _passa(self, mensagem: Mensagem) -> bool:
        filtro = self.filtro.currentData() or TODAS
        return filtro == TODAS or mensagem.gravidade == filtro

    def _redesenhar(self) -> None:
        self.tabela.setRowCount(0)
        for mensagem in self.visiveis():
            self._acrescentar(mensagem, ajustar=False)
        self.ajustar_colunas()

    def _acrescentar(self, m: Mensagem, ajustar: bool = True) -> None:
        linha = self.tabela.rowCount()
        self.tabela.insertRow(linha)
        for coluna, texto in enumerate((m.hora, self._t(CHAVES_GRAVIDADE[m.gravidade]), m.origem, m.texto)):
            item = QTableWidgetItem(texto)
            item.setData(Qt.ItemDataRole.UserRole, m.id_origem)
            if coluna == COLUNA_GRAVIDADE:
                item.setIcon(self._icones[m.gravidade])
            elif coluna == 2:  # a origem: inteira na dica, mesmo numa coluna estreitada
                item.setToolTip(texto)
            elif coluna == COLUNA_TEXTO:  # o texto: inteiro e com todos os dígitos na dica (D-2026-12-19-4)
                item.setToolTip(m.texto_exato or texto)
            self.tabela.setItem(linha, coluna, item)
        if ajustar:
            self.ajustar_colunas(range(linha, linha + 1))
        self.tabela.resizeRowToContents(linha)
        self.tabela.scrollToBottom()

    # ---- as larguras das colunas curtas -------------------------------------------------------------
    def ajustar_colunas(self, linhas: range | None = None) -> None:
        """Cada coluna curta que o usuário não arrastou fica na largura do seu texto mais largo. Com `linhas` (a
        linha nova), a coluna só cresce; sem elas, mede todas as linhas mostradas (e pode encolher)."""
        self._ajustando = True
        try:
            for coluna in COLUNAS_CURTAS:
                if coluna in self.ajustadas_pelo_usuario:
                    continue
                largura = largura_coluna(self.tabela, coluna, linhas)
                if linhas is not None:
                    largura = max(largura, self.tabela.columnWidth(coluna))
                if largura != self.tabela.columnWidth(coluna):
                    self.tabela.setColumnWidth(coluna, largura)
        finally:
            self._ajustando = False

    def _coluna_redimensionada(self, coluna: int, _antes: int, _depois: int) -> None:
        if not self._ajustando and coluna in COLUNAS_CURTAS:
            self.ajustadas_pelo_usuario.add(coluna)

    def reajustar_coluna(self, coluna: int) -> None:
        """O duplo clique na divisa: a coluna volta à largura do texto e segue o texto daí em diante."""
        if coluna not in COLUNAS_CURTAS:
            return
        self.ajustadas_pelo_usuario.discard(coluna)
        self.ajustar_colunas()

    def _clicou(self, linha: int, _coluna: int) -> None:
        item = self.tabela.item(linha, 0)
        ident = item.data(Qt.ItemDataRole.UserRole) if item is not None else ""
        if ident:
            self.origem_escolhida.emit(ident)
