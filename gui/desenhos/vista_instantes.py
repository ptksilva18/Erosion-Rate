"""OS DESENHOS DO ESCOAMENTO NO TEMPO na aba Model: a velocidade num instante da janela, com a barra que passa por eles, a média deles e quanto ela
oscila (core/cfd/instantes_corte.py). Passar de um instante a outro só troca as cores: o zoom e os textos ficam onde estão."""
from __future__ import annotations

from collections.abc import Callable

from core.cfd import instantes_corte
from core.cfd.dominio import ResultadoCFD
from core.cfd.instantes_corte import Instantes
from core.dnv.avisos import ErroEntrada
from gui.desenhos import cena as cena_qt
from gui.desenhos import mapa_cores
from gui.desenhos.barra_instantes import BarraDosInstantes
from gui.leitor_instantes import Leitura
from gui.tipos import linhas_cfd
from gui.widgets.formatacao import texto_motivo
from idiomas import Tradutor

# o desenho → o campo dele
DO_TEMPO = {"tempo_instante": instantes_corte.INSTANTE, "tempo_media": instantes_corte.MEDIA, "tempo_oscilacao": instantes_corte.OSCILACAO}


class InstantesNaVista:
    """Classe de mistura de VistaModelo (gui/desenhos/vista_modelo.py)."""

    def _criar_instantes(self, t: Tradutor) -> None:
        # em que pé está a leitura deles; None = a análise mostrada não tem um escoamento no tempo que valha
        self.instantes_fn: Callable[[], Leitura] | None = None
        self.instantes: Instantes | None = None                  # os do desenho à vista
        self.barra = BarraDosInstantes(t)
        self.barra.setVisible(False)
        self.barra.mudou.connect(self._ao_mudar_instante)

    def _desenhar_instantes(self, res: ResultadoCFD, escolha: str) -> None:
        t = self.t
        try:
            leitura = self.instantes_fn()
            if leitura.erro is not None:
                raise leitura.erro
        except ErroEntrada as erro:
            self._sem_desenho(t("ui.des.erro", erro=texto_motivo(erro, t)))
            return
        if leitura.instantes is None:
            self._sem_desenho(t("ui.des.cfd.lendo", k=leitura.lidos, n=leitura.total))
            return
        self.instantes, campo = leitura.instantes, DO_TEMPO[escolha]
        k = self.barra.definir(self.instantes.tempos, res.fluido.d / res.fluido.u)
        exibicao = self._exibicao_de(escolha)
        desenho = instantes_corte.desenhar(self.instantes, campo, k, exibicao)
        self.desenho = desenho
        self.textos_cotas = cena_qt.desenhar(self.cena, desenho, t, {}, self.arranjo, self._ao_mover, exibicao=exibicao)
        alvo = linhas_cfd.nome_do_ponto(res.alvo, t)
        self.titulo.setText(t("ui.des.titulo_cfd." + escolha, alvo=alvo))
        self._preencher_legenda([(t("ui.cfd.res.alvo"), alvo, "", None), *((t(i.chave), i.valor, i.unidade, None) for i in desenho.legenda)])
        self.notas.setText("\n".join(t(chave) for chave in desenho.notas))
        self.barra.setVisible(campo == instantes_corte.INSTANTE)
        self.botao_exportar.setEnabled(True)
        self.botao_restaurar.setVisible(True)
        self.botao_restaurar.setEnabled(bool(self.arranjo))
        self._mostrar_3d(None)
        self.ajustar()

    def _ao_mudar_instante(self, k: int) -> None:
        if self.instantes is not None:
            exibicao = self.cores_campo.exibicao(self._faixa())
            mapa_cores.repintar(self.cena, self.instantes.mapa(instantes_corte.INSTANTE, k, exibicao), exibicao)

    def instantes_andaram(self) -> None:
        """A leitura deles avançou, acabou ou falhou."""
        if self.instantes_fn is not None and self.instantes is None and self.escolha_desenho.currentData() in DO_TEMPO:
            self._desenhar_cfd()

    def _largar_instantes(self) -> None:
        """Vai desenhar-se outra coisa."""
        self.instantes = None
        self.barra.setVisible(False)
