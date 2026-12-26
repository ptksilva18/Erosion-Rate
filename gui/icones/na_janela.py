"""OS ÍCONES E A BARRA DE FERRAMENTAS da janela principal, numa classe de mistura de gui/main.py (MainWindow).

A mesma ação tem o mesmo ícone no menu, na barra e no menu de contexto da árvore, porque é a mesma QAction. Os ícones desenham-se de novo
quando o sistema troca o tema claro pelo escuro (gui/icones/traco.py).
"""
from __future__ import annotations

from PyQt6.QtCore import QEvent
from PyQt6.QtGui import QAction, QIcon

from core import analises as an
from gui.icones import acoes, analises


class IconesDaJanela:
    def _acoes_de_analise_nova(self) -> dict[str, QAction]:
        """Tools → New …: o tipo de cada uma, na ordem do menu."""
        return {an.TIPO_EROSAO: self.acao_erosao, an.TIPO_CHOKE: self.acao_choke, an.TIPO_ROTA: self.acao_rota, an.TIPO_RISER: self.acao_riser,
                **self.acoes_tipos}

    def _criar_barra(self) -> None:
        """O arquivo, a análise selecionada e as análises novas."""
        self.barra_principal = self.addToolBar("Main")
        self.barra_principal.setObjectName("toolbar_main")
        grupos = ((self.acao_novo, self.acao_abrir, self.acao_salvar, self.acao_salvar_como),
                  (self.acao_editar, self.acao_recalcular, self.acao_duplicar, self.acao_apagar),
                  tuple(self._acoes_de_analise_nova().values()))
        for i, grupo in enumerate(grupos):
            if i:
                self.barra_principal.addSeparator()
            self.barra_principal.addActions(grupo)

    def _desenhar_icones(self) -> None:
        self._icones_dos_tipos: dict[str, QIcon] = {tipo: analises.icone(tipo) for tipo in analises.TIPOS}
        for nome, acao in ((acoes.NOVO, self.acao_novo), (acoes.ABRIR, self.acao_abrir), (acoes.EXEMPLO, self.acao_exemplo),
                           (acoes.SALVAR, self.acao_salvar), (acoes.SALVAR_COMO, self.acao_salvar_como), (acoes.SAIR, self.acao_sair),
                           (acoes.EDITAR, self.acao_editar), (acoes.RECALCULAR, self.acao_recalcular), (acoes.DUPLICAR, self.acao_duplicar),
                           (acoes.RENOMEAR, self.acao_renomear), (acoes.APAGAR, self.acao_apagar), (acoes.AMBIENTE, self.acao_ambiente_cfd),
                           (acoes.EQUACOES, self.acao_equacoes), (acoes.MANUAL_USUARIO, self.acao_manual_usuario),
                           (acoes.MANUAL_TECNICO, self.acao_manual_tecnico), (acoes.SOBRE, self.acao_sobre)):
            acao.setIcon(acoes.icone(nome))
        for tipo, acao in self._acoes_de_analise_nova().items():
            acao.setIcon(self._icones_dos_tipos[tipo])
        self.item_raiz.setIcon(0, acoes.icone(acoes.PROJETO))
        for ident, item in self.itens.items():
            analise = self.analise(ident)
            if analise is not None:
                item.setIcon(0, self.icone_do_tipo(analise.tipo))
        self.mensagens.desenhar_icones()
        self.vista_modelo.vista3d.comandos.desenhar_icones()

    def icone_do_tipo(self, tipo: str) -> QIcon:
        return self._icones_dos_tipos.get(tipo, QIcon())

    def changeEvent(self, evento: QEvent) -> None:  # noqa: N802 (nome do Qt)
        super().changeEvent(evento)
        if evento.type() == QEvent.Type.PaletteChange and hasattr(self, "_icones_dos_tipos"):
            self._desenhar_icones()
