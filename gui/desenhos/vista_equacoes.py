"""AS EQUAÇÕES DO USUÁRIO na aba Model (core/cfd/desenho_equacao.py): cada uma tem um lugar na caixa de escolha por desenho que a mostra, depois dos campos do
programa. A conta corre em segundo plano (gui/leitor.py), e o título diz em que pé está. Uma que muda com o instante usa a barra deles."""
from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field

from PyQt6.QtWidgets import QPushButton

from core import parametros_campos
from core.cfd import desenho_equacao
from core.cfd.desenho_equacao import EquacaoNaParede
from core.cfd.dominio import ResultadoCFD
from core.dnv.avisos import ErroEntrada
from core.equacoes.equacao import Conferida
from gui.leitor import Leitura
from gui.tipos import linhas_cfd
from gui.widgets.formatacao import texto_motivo
from idiomas import Tradutor


@dataclass(frozen=True)
class EquacoesDoModelo:
    """O que a aba recebe da janela principal. `desenhos`: a chave de cada um → (a equação, um de core/cfd/desenho_equacao.DESENHOS); `pedir`: em que pé está
    a conta do que tem a chave."""

    desenhos: Mapping[str, tuple[Conferida, str]] = field(default_factory=dict)
    pedir: Callable[[str], Leitura] | None = None


def e_de_equacao(escolha: str | None) -> bool:
    return escolha is not None and escolha.startswith(parametros_campos.DA_EQUACAO)


class EquacoesNaVista:
    """Classe de mistura de VistaModelo (gui/desenhos/vista_modelo.py)."""

    def _criar_equacoes(self) -> None:
        self.equacoes = EquacoesDoModelo()
        self.botao_equacoes = QPushButton()                      # abre a janela delas (gui/dialogs/equacoes.py), quando a análise as pode ter
        self.botao_equacoes.setVisible(False)

    def _traduzir_equacoes(self, t: Tradutor) -> None:
        self.botao_equacoes.setText(t("ui.eq.botao"))
        self.botao_equacoes.setToolTip(t("ui.eq.dica"))

    def _nome_do_desenho(self, tipo: str, chave: str) -> str:
        """O que a caixa de escolha diz dele."""
        if not e_de_equacao(chave):
            return self.t(f"ui.des.{tipo}.{chave}")
        c, onde = self.equacoes.desenhos[chave]
        return self.t("ui.des.cfd.equacao." + onde, nome=c.equacao.nome)

    def _desenhar_equacao(self, res: ResultadoCFD, escolha: str) -> None:
        t = self.t
        c, onde = self.equacoes.desenhos[escolha]
        titulo = t("ui.des.titulo_cfd.equacao." + onde, nome=c.equacao.nome, alvo=linhas_cfd.nome_do_ponto(res.alvo, t))
        try:
            leitura = self.equacoes.pedir(escolha)
            if leitura.erro is not None:
                raise leitura.erro
            feita = leitura.resultado
            if feita is None:
                self._sem_desenho(t("ui.des.cfd.calculando", nome=c.equacao.nome, k=leitura.lidos, n=leitura.total))
            elif isinstance(feita, EquacaoNaParede):
                exibicao = self._exibicao_de(escolha)
                self._mostrar_campo(res, titulo, exibicao, feita.cena(exibicao))
            else:
                self._mostrar_no_tempo(res, escolha, titulo, feita.tempos, lambda k, exibicao: feita.desenhar(exibicao, k),
                                       lambda k, exibicao: feita.mapa(exibicao, k))
        except ErroEntrada as erro:
            self._largar_cores()
            self._sem_desenho(t("ui.des.erro_equacao", nome=c.equacao.nome, erro=texto_motivo(erro, t)))

    def equacao_andou(self) -> None:
        """A conta da equação à vista avançou, acabou ou falhou."""
        if self.cfd is not None and self._com_cores is None and self.escolha_desenho.currentData() in self.equacoes.desenhos:
            self._desenhar_cfd()
