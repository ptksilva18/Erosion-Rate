"""OS DESENHOS DO ESCOAMENTO NO TEMPO na aba Model: a velocidade num instante da janela, com a barra que passa por eles, a média deles e quanto ela
oscila (core/cfd/instantes_corte.py). A barra serve também às equações que mudam com o instante (gui/desenhos/vista_equacoes.py). Passar de um instante a
outro só troca as cores: o zoom e os textos ficam onde estão."""
from __future__ import annotations

from collections.abc import Callable

from core.cfd import instantes_corte
from core.cfd.dominio import ResultadoCFD
from core.cfd.instantes_corte import Instantes
from core.dnv.avisos import ErroEntrada
from core.geometria.exibicao import Exibicao
from core.geometria.primitivas import Desenho, Mapa
from gui.desenhos import mapa_cores
from gui.desenhos.barra_instantes import BarraDosInstantes
from gui.leitor import Leitura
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
        self._mapa_do_instante: Callable[[int, Exibicao], Mapa] | None = None       # o que a barra troca nele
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
        if leitura.resultado is None:
            self._sem_desenho(t("ui.des.cfd.lendo", k=leitura.lidos, n=leitura.total))
            return
        instantes, campo = leitura.resultado, DO_TEMPO[escolha]
        self.instantes = instantes
        titulo = t("ui.des.titulo_cfd." + escolha, alvo=linhas_cfd.nome_do_ponto(res.alvo, t))
        self._mostrar_no_tempo(res, escolha, titulo, instantes.tempos if campo == instantes_corte.INSTANTE else (),
                               lambda k, exibicao: instantes_corte.desenhar(instantes, campo, k, exibicao),
                               lambda k, exibicao: instantes.mapa(campo, k, exibicao))

    def _mostrar_no_tempo(self, res: ResultadoCFD, escolha: str, titulo: str, tempos: tuple[float, ...], desenhar: Callable[[int, Exibicao], Desenho],
                          mapa: Callable[[int, Exibicao], Mapa]) -> None:
        """O desenho no instante em que a barra está, e ela embaixo dele; sem `tempos`, um desenho que é da janela inteira."""
        k = self.barra.definir(tempos, res.fluido.d / res.fluido.u) if tempos else 0
        exibicao = self._exibicao_de(escolha)
        self._mapa_do_instante = mapa
        self.barra.setVisible(bool(tempos))
        self._mostrar_campo(res, titulo, exibicao, desenhar(k, exibicao))

    def _ao_mudar_instante(self, k: int) -> None:
        if self._mapa_do_instante is None:
            self._ao_mudar_etapa()
        else:
            exibicao = self.cores_campo.exibicao(self._faixa())
            mapa_cores.repintar(self.cena, self._mapa_do_instante(k, exibicao), exibicao)

    def instantes_andaram(self) -> None:
        """A leitura deles avançou, acabou ou falhou."""
        if self.instantes_fn is not None and self.instantes is None and self.escolha_desenho.currentData() in DO_TEMPO:
            self._desenhar_cfd()

    def _largar_instantes(self) -> None:
        """Vai desenhar-se outra coisa."""
        self.instantes = self._mapa_do_instante = None
        self.barra.setVisible(False)
