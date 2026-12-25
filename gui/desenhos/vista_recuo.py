"""OS DESENHOS DA PAREDE QUE RECUA na aba Model: a parede gasta em 3D, com a cor da profundidade (core/cfd/cena_recuo.py), e a cova em dois cortes por cima da
parede de projeto (core/cfd/desenho_recuo.py). A barra passa do projeto ao fim de cada etapa, e abre na última; de uma para a outra, a câmera e o zoom
ficam onde estão."""
from __future__ import annotations

from core.cfd import cena_recuo, desenho_recuo
from core.cfd.dominio import ResultadoCFD
from core.cfd.recuo import MM
from core.dnv.avisos import ErroEntrada
from core.geometria.primitivas import Desenho
from gui.desenhos import cena as cena_qt
from gui.graficos.recuo_cfd import DadosDoRecuo
from gui.tipos import linhas_cfd
from gui.widgets.formatacao import texto_motivo, unidade

PAREDE_GASTA = "parede_gasta"
CORTES = {"cova_ao_longo": desenho_recuo.AO_LONGO, "cova_atraves": desenho_recuo.ATRAVES}
DO_RECUO = (PAREDE_GASTA, *CORTES)


class RecuoNaVista:
    """Classe de mistura de VistaModelo (gui/desenhos/vista_modelo.py)."""

    recuo: DadosDoRecuo | None

    def _desenhar_recuo(self, res: ResultadoCFD, escolha: str) -> None:
        t = self.t
        titulo = t("ui.des.titulo_cfd." + escolha, alvo=linhas_cfd.nome_do_ponto(res.alvo, t))
        try:
            parede = self.recuo.parede()
            k = self.barra.definir(parede.tempos, None)
            if escolha == PAREDE_GASTA:
                exibicao = self._exibicao_de(escolha)
                self._mostrar_campo(res, titulo, exibicao, cena_recuo.cena_profundidade(parede, k, exibicao),
                                    ((t("des.leg.cfd.recuo_tempo"), parede.tempos[k], unidade("ano", t), None),
                                     (t("des.leg.cfd.recuo_maior"), float(parede.fundo(k).max()) / MM, "mm", None)))
            else:
                self._mostrar_corte(res, titulo, desenho_recuo.desenhar(parede, k, CORTES[escolha]))
        except ErroEntrada as erro:
            self._largar_instantes()
            self._largar_cores()
            self._sem_desenho(t("ui.des.erro", erro=texto_motivo(erro, t)))
            return
        self.barra.setVisible(True)

    def _mostrar_corte(self, res: ResultadoCFD, titulo: str, desenho: Desenho) -> None:
        t = self.t
        self.desenho = desenho
        self.textos_cotas = cena_qt.desenhar(self.cena, desenho, t, {}, self.arranjo, self._ao_mover)
        self.titulo.setText(titulo)
        self._preencher_legenda([(t("ui.cfd.res.alvo"), linhas_cfd.nome_do_ponto(res.alvo, t), "", None),
                                 *((t(i.chave), i.valor, unidade(i.unidade, t), None) for i in desenho.legenda)])
        notas = [t(chave) for chave in desenho.notas]
        if any(getattr(peca, "ident", "") for peca in desenho.pecas):
            notas.append(t("ui.des.nota_arrastar_riser"))
        self.notas.setText("\n".join(notas))
        self.botao_exportar.setEnabled(True)
        self.botao_restaurar.setVisible(True)
        self.botao_restaurar.setEnabled(bool(self.arranjo))
        self._mostrar_3d(None)
        self.ajustar()

    def _ao_mudar_etapa(self) -> None:
        """A barra passou a outra etapa. Só o desenho se refaz, e não a caixa de escolha: a barra continua a andar."""
        escolha = self.escolha_desenho.currentData()
        if self.recuo is None or escolha not in DO_RECUO:
            return
        self.cena.clear()
        self.legenda.setRowCount(0)
        self._refazer_no_lugar(lambda: self._desenhar_recuo(self.cfd[0], escolha))
