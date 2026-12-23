"""A janela do AMBIENTE DO CFD (Tools → CFD environment…): a instalação do solver que o programa usa nesta máquina, o teste dela e a
pasta em que os casos ficam.

A escolha é do usuário e da máquina dele, e fica nas configurações do programa, fora do projeto: o mesmo projeto abre noutro
computador com o solver de lá. Sem escolha, vale a instalação mais nova que o programa acha, e os casos ficam ao lado do arquivo
do projeto. Esta é a única janela que diz o nome do solver (a decisão D2 do plano): o usuário precisa dele para saber o que
instalar.
"""
from __future__ import annotations

import shutil
import tempfile
from collections.abc import Callable
from pathlib import Path

from PyQt6.QtWidgets import QCheckBox, QFileDialog, QGroupBox, QHBoxLayout, QPushButton, QVBoxLayout, QWidget

from core.dnv.avisos import ErroEntrada
from execucao import ambiente, prova
from execucao.ambiente import Instalacao
from gui.widgets.accessible_window import JanelaAcessivel, campo_escolha, rotulo_longo
from gui.widgets.formatacao import texto_motivo
from idiomas import Tradutor

GB = 1.0e9


class JanelaAmbienteCFD(JanelaAcessivel):
    """`instalacao`: a pasta gravada ("" = a mais nova achada); `pasta`: a dos casos ("" = ao lado do projeto);
    `procurar_fn(de_novo)`: as instalações achadas na máquina; `projeto`: o arquivo do projeto aberto."""

    FRACAO_INICIAL = (0.4, 0.6)
    PROPORCAO_MAXIMA = (4, 3)

    def __init__(self, t: Tradutor, instalacao: str, pasta: str, procurar_fn: Callable[[bool], list[Instalacao]],
                 projeto: Path | None = None, parent: QWidget | None = None) -> None:
        super().__init__(t("ui.cfd.amb.titulo"), parent, fracao_inicial=self.FRACAO_INICIAL,
                         proporcao_maxima=self.PROPORCAO_MAXIMA)
        self.t = t
        self.procurar_fn = procurar_fn
        self.projeto = projeto
        self.testar_fn: Callable[[Instalacao], None] | None = None
        self.parar_fn: Callable[[], None] | None = None
        self._pasta = pasta
        self._ocupado = False
        conteudo = QWidget()
        coluna = QVBoxLayout(conteudo)
        coluna.addWidget(self._moldura_solver())
        coluna.addWidget(self._moldura_teste())
        coluna.addWidget(self._moldura_pasta())
        coluna.addWidget(rotulo_longo(t("ui.cfd.amb.marca")))
        coluna.addStretch(1)
        self.definir_conteudo(conteudo)
        self._listar(instalacao)
        self.outra_pasta.setChecked(bool(pasta))
        self._mostrar_pasta()

    # ---- as molduras -------------------------------------------------------------------------------------------
    def _botoes(self, *botoes: QPushButton) -> QHBoxLayout:
        linha = QHBoxLayout()
        for botao in botoes:
            linha.addWidget(botao)
        linha.addStretch(1)
        return linha

    def _moldura_solver(self) -> QGroupBox:
        t = self.t
        moldura = QGroupBox(t("ui.cfd.amb.grupo.solver"))
        coluna = QVBoxLayout(moldura)
        coluna.addWidget(rotulo_longo(t("ui.cfd.amb.nota_solver")))
        linha, self.lista = campo_escolha([])
        coluna.addWidget(linha)
        self.texto_instalacao = rotulo_longo("")
        coluna.addWidget(self.texto_instalacao)
        self.botao_escolher = QPushButton(t("ui.cfd.amb.escolher"))
        self.botao_procurar = QPushButton(t("ui.cfd.amb.procurar"))
        coluna.addLayout(self._botoes(self.botao_escolher, self.botao_procurar))
        self.lista.currentIndexChanged.connect(lambda _i: self._mostrar_instalacao())
        self.botao_escolher.clicked.connect(self._escolher_instalacao)
        self.botao_procurar.clicked.connect(lambda: self._listar(self.instalacao_escolhida(), de_novo=True))
        return moldura

    def _moldura_teste(self) -> QGroupBox:
        t = self.t
        moldura = QGroupBox(t("ui.cfd.amb.grupo.teste"))
        coluna = QVBoxLayout(moldura)
        coluna.addWidget(rotulo_longo(t("ui.cfd.amb.nota_teste", iteracoes=prova.ITERACOES)))
        self.botao_testar = QPushButton(t("ui.cfd.amb.testar"))
        self.botao_parar = QPushButton(t("ui.cfd.gerar.parar"))
        coluna.addLayout(self._botoes(self.botao_testar, self.botao_parar))
        self.texto_teste = rotulo_longo("")
        coluna.addWidget(self.texto_teste)
        self.botao_testar.clicked.connect(self._testar)
        self.botao_parar.clicked.connect(lambda: self.parar_fn() if self.parar_fn is not None else None)
        return moldura

    def _moldura_pasta(self) -> QGroupBox:
        t = self.t
        moldura = QGroupBox(t("ui.cfd.amb.grupo.pasta"))
        coluna = QVBoxLayout(moldura)
        coluna.addWidget(rotulo_longo(t("ui.cfd.amb.nota_pasta")))
        self.outra_pasta = QCheckBox(t("ui.cfd.amb.outra_pasta"))
        coluna.addWidget(self.outra_pasta)
        self.texto_pasta = rotulo_longo("")
        coluna.addWidget(self.texto_pasta)
        self.botao_pasta = QPushButton(t("ui.cfd.amb.escolher_pasta"))
        coluna.addLayout(self._botoes(self.botao_pasta))
        self.outra_pasta.toggled.connect(lambda _m: self._mostrar_pasta())
        self.botao_pasta.clicked.connect(self._escolher_pasta_dos_casos)
        return moldura

    def _perguntar_pasta(self, titulo: str, inicial: str) -> str:
        """O diálogo de escolher uma pasta (isolado para as réguas); "" = cancelou."""
        return QFileDialog.getExistingDirectory(self, titulo, inicial)

    # ---- a instalação ---------------------------------------------------------------------------------------------
    def _listar(self, escolhida: str, de_novo: bool = False) -> None:
        """As achadas na máquina e a escolhida, que pode ser uma que a procura não acha ou que não existe mais."""
        t = self.t
        achadas = self.procurar_fn(de_novo)
        self.instalacoes: dict[str, Instalacao | ErroEntrada] = {str(i.raiz): i for i in achadas}
        if escolhida and escolhida not in self.instalacoes:
            try:
                self.instalacoes[escolhida] = ambiente.em(Path(escolhida))
            except ErroEntrada as erro:
                self.instalacoes[escolhida] = erro
        automatica = (t("ui.cfd.amb.automatica", versao=achadas[0].nome) if achadas else t("ui.cfd.amb.nenhuma"))
        self.lista.blockSignals(True)
        self.lista.clear()
        self.lista.addItem(automatica, "")
        for pasta, achada in self.instalacoes.items():
            nome = achada.nome if isinstance(achada, Instalacao) else t("ui.cfd.amb.sumiu")
            self.lista.addItem(f"{nome} · {pasta}", pasta)
        self.lista.setCurrentIndex(max(0, self.lista.findData(escolhida)))
        self.lista.blockSignals(False)
        self.automatica = achadas[0] if achadas else None
        self._mostrar_instalacao()

    def instalacao_escolhida(self) -> str:
        """A pasta escolhida; "" = a mais nova achada."""
        dado = self.lista.currentData()
        return dado if isinstance(dado, str) else ""

    def instalacao(self) -> Instalacao | ErroEntrada | None:
        """A que vale com a escolha de agora: ela, por que a escolhida não serve, ou None quando a procura não achou uma."""
        escolhida = self.instalacao_escolhida()
        return self.instalacoes[escolhida] if escolhida else self.automatica

    def _mostrar_instalacao(self) -> None:
        t, atual = self.t, self.instalacao()
        if atual is None:
            linhas = [t("erro.cfd.sem_instalacao")]
        elif isinstance(atual, ErroEntrada):
            linhas = [texto_motivo(atual, t)]
        else:
            linhas = [t("ui.cfd.amb.usada", versao=atual.nome, pasta=str(atual.raiz)),
                      t("ui.cfd.amb.provada" if atual.versao == ambiente.VERSAO_PROVADA else "ui.cfd.amb.nao_provada",
                        versao=f"v{ambiente.VERSAO_PROVADA}"),
                      t("ui.cfd.amb.indices", n=atual.bits_indice)]
            if atual.nativa_windows:
                mpi = ambiente.pastas_do_mpi()
                linhas.append(t("ui.cfd.amb.mpi", pasta=str(mpi[0])) if mpi else t("ui.cfd.amb.sem_mpi"))
        self.texto_instalacao.setText("\n".join(linhas))
        self.texto_teste.setText("")
        self._ativar()

    def _escolher_instalacao(self) -> None:
        pasta = self._perguntar_pasta(self.t("ui.cfd.amb.escolher"), self.instalacao_escolhida())
        if not pasta:
            return
        try:
            self._listar(str(ambiente.em(Path(pasta)).raiz))
        except ErroEntrada as erro:      # a pasta não é uma instalação: a escolha de antes fica
            self.texto_instalacao.setText(texto_motivo(erro, self.t))

    # ---- o teste -------------------------------------------------------------------------------------------------------
    def _testar(self) -> None:
        atual = self.instalacao()
        if isinstance(atual, Instalacao) and self.testar_fn is not None:
            self.texto_teste.setText(self.t("ui.cfd.amb.testando"))
            self.testar_fn(atual)

    def mostrar_teste(self, texto: str) -> None:
        self.texto_teste.setText(texto)

    def mostrar_ocupado(self, ocupado: bool) -> None:
        """Há um trabalho em andamento (o teste ou uma malha): só um roda de cada vez."""
        self._ocupado = ocupado
        self._ativar()

    def _ativar(self) -> None:
        self.botao_testar.setEnabled(not self._ocupado and isinstance(self.instalacao(), Instalacao))
        self.botao_parar.setEnabled(self._ocupado)

    # ---- a pasta dos casos ------------------------------------------------------------------------------------------------
    def pasta_escolhida(self) -> str:
        """A pasta dos casos; "" = ao lado do arquivo do projeto."""
        return self._pasta if self.outra_pasta.isChecked() else ""

    def _escolher_pasta_dos_casos(self) -> None:
        pasta = self._perguntar_pasta(self.t("ui.cfd.amb.escolher_pasta"), self._pasta)
        if pasta:
            self._pasta = str(Path(pasta))
            self._mostrar_pasta()

    def _mostrar_pasta(self) -> None:
        t, outra = self.t, self.outra_pasta.isChecked()
        self.botao_pasta.setEnabled(outra)
        if outra:
            pasta = Path(self._pasta) if self._pasta else None
        else:
            pasta = self.projeto.parent if self.projeto is not None else None
        if pasta is None:
            texto = t("ui.cfd.amb.sem_pasta" if outra else "ui.cfd.amb.ao_lado")
        else:
            try:
                texto = t("ui.cfd.amb.livre", pasta=str(pasta), livre=shutil.disk_usage(pasta).free / GB)
            except OSError as erro:
                texto = t("ui.cfd.amb.pasta_ruim", pasta=str(pasta), motivo=str(erro))
        self.texto_pasta.setText(texto)

    def recusa(self) -> str:
        """O OK com uma pasta em que não se escreve, ou sem a pasta que a marca pede."""
        if not self.outra_pasta.isChecked():
            return ""
        if not self._pasta:
            return self.t("ui.cfd.amb.sem_pasta")
        try:
            with tempfile.TemporaryDirectory(dir=self._pasta):
                return ""
        except OSError as erro:
            return self.t("ui.cfd.amb.pasta_ruim", pasta=self._pasta, motivo=str(erro))
