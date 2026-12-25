"""AS CORES DOS CAMPOS DO CFD na aba Model: pôr um campo à vista, e o que o usuário escolhe para ele (gui/desenhos/comandos_cores.py). Mudar uma cor refaz o
desenho com o mesmo zoom e, no 3D, a mesma câmera."""
from __future__ import annotations

import copy
from collections.abc import Callable
from dataclasses import replace
from typing import Any

from core import parametros_campos
from core.cfd.dominio import ResultadoCFD
from core.geometria.cena3d import Cena3D
from core.geometria.exibicao import Exibicao
from core.geometria.faixa import FaixaPedida
from core.geometria.primitivas import Desenho, EscalaCores
from gui.desenhos import cena as cena_qt
from gui.desenhos import cores_campo
from gui.desenhos.comandos_cores import ComandosDeCores
from gui.dialogs.faixa_cores import JanelaFaixa
from gui.tipos import linhas_cfd
from idiomas import Tradutor

Linha = tuple[str, float | int | str | None, str, str | None]    # (a grandeza, o valor, a unidade, a cor) da legenda


class CoresNaVista:
    """Classe de mistura de VistaModelo (gui/desenhos/vista_modelo.py)."""

    def _criar_cores(self, t: Tradutor) -> None:
        self.cores_campo = ComandosDeCores(t, self)
        self.cores_campo.mudou_preferencia.connect(self._refazer_cores)
        self.cores_campo.pediu_escala.connect(self._por_escala)
        self.cores_campo.pediu_faixa.connect(self.abrir_faixa)
        self.cores_campo.pediu_faixa_automatica.connect(lambda: self._por_faixa(FaixaPedida(logaritmica=self._faixa().logaritmica)))
        # o que se escolheu nos desenhos da análise mostrada (core/parametros_campos.py), e quem guarda uma mudança
        self.campos: dict[str, Any] = {}
        self.ao_mudar_campos: Callable[[dict[str, Any]], None] | None = None
        self._com_cores: str | None = None                       # o desenho à vista, quando ele tem as cores de um campo
        self._no_lugar = False                                   # refaz-se o mesmo desenho com outras cores ou noutro instante: a vista fica onde está

    def _mostrar_campo(self, res: ResultadoCFD, titulo: str, exibicao: Exibicao, campo: Desenho | Cena3D, mais: tuple[Linha, ...] = ()) -> None:
        """Um campo do escoamento, da erosão, da parede gasta ou de uma equação, com a faixa de cores no próprio desenho: ela vai também no arquivo exportado.
        `mais`: linhas da legenda a seguir às dele."""
        t = self.t
        linhas = [(t("ui.cfd.res.alvo"), linhas_cfd.nome_do_ponto(res.alvo, t), "", None)]
        if isinstance(campo, Cena3D):
            e = campo.escala
            linhas += [(t(e.chave + final), valor, e.unidade, cores_campo.de(exibicao).cor_de(valor, e.faixa))
                       for final, valor in zip(("_minima", "_maxima"), e.extremos)]
            self.desenho, self.cores, notas = Desenho("cfd_campo"), {}, self._notas_3d(campo)
        else:
            linhas += [(t(i.chave), i.valor, i.unidade, None) for i in campo.legenda]
            self.desenho, notas = campo, [t(chave) for chave in campo.notas]
            self.textos_cotas = cena_qt.desenhar(self.cena, campo, t, {}, self.arranjo, self._ao_mover, exibicao=exibicao)
        self.titulo.setText(titulo)
        self._preencher_legenda([*linhas, *mais])
        self.notas.setText("\n".join(notas))
        self.botao_exportar.setEnabled(True)
        self.botao_restaurar.setVisible(not isinstance(campo, Cena3D))
        self.botao_restaurar.setEnabled(bool(self.arranjo))
        self._mostrar_3d(campo if isinstance(campo, Cena3D) else None, exibicao)
        self.ajustar()

    def _faixa(self) -> FaixaPedida:
        return FaixaPedida() if self._com_cores is None else parametros_campos.faixa_de(self.campos, self._com_cores)

    def _exibicao_de(self, desenho: str) -> Exibicao:
        """A do `desenho` que se vai mostrar; o botão das cores aparece com ele."""
        self._com_cores = desenho
        faixa = self._faixa()
        self.cores_campo.mostrar(faixa)
        return self.cores_campo.exibicao(faixa)

    def exibicao_guardada(self, campos: dict[str, Any], desenho: str) -> Exibicao:
        """A de um desenho de uma análise qualquer, à vista ou não (o relatório)."""
        return self.cores_campo.exibicao(parametros_campos.faixa_de(parametros_campos.validar(campos), desenho))

    def _largar_cores(self) -> None:
        """Vai desenhar-se outra coisa."""
        self._com_cores = None
        self.cores_campo.mostrar(None)

    def _refazer_cores(self) -> None:
        if self._com_cores is not None:
            self._refazer_no_lugar(self._desenhar_cfd)

    def _refazer_no_lugar(self, desenhar: Callable[[], None]) -> None:
        self._no_lugar = True
        try:
            desenhar()
        finally:
            self._no_lugar = False

    def _por_escala(self, logaritmica: bool) -> None:
        self._por_faixa(replace(self._faixa(), logaritmica=logaritmica))

    def _por_faixa(self, faixa: FaixaPedida) -> None:
        if self._com_cores is None:
            return
        if parametros_campos.recusar(faixa) is not None:         # a faixa escolhida na escala linear não serve à logarítmica: a janela diz por quê
            self.abrir_faixa(faixa)
            return
        self.campos = parametros_campos.com_faixa(self.campos, self._com_cores, faixa)
        if self.ao_mudar_campos is not None:
            self.ao_mudar_campos(copy.deepcopy(self.campos))
        self._refazer_cores()

    def _campo_a_vista(self) -> tuple[str, str, tuple[float, float]] | None:
        """(o nome dele, a unidade, o menor e o maior valor desenhados)"""
        if self.cena3d is not None:
            e = self.cena3d.escala
            return None if e is None else (e.nome or self.t(e.chave), e.unidade, e.extremos)
        if self.desenho is None:
            return None
        escala = next((p for p in self.desenho.pecas if isinstance(p, EscalaCores)), None)
        # os da legenda: num desenho com instantes, eles são os de todos, e não só os do que se vê
        extremos = [i.valor for i in self.desenho.legenda if i.chave.endswith(("_minima", "_maxima"))]
        return None if escala is None else (escala.nome or self.t(escala.chave), escala.unidade, (extremos[0], extremos[1]))

    def abrir_faixa(self, faixa: FaixaPedida | None = None) -> None:
        campo = self._campo_a_vista() if self._com_cores is not None else None
        if campo is None:
            return
        nome, unidade, extremos = campo
        janela = JanelaFaixa(self.t, nome, unidade, extremos, self._faixa() if faixa is None else faixa, self)
        self.janela_faixa = janela
        janela.accepted.connect(lambda: self._por_faixa(janela.pedida()))
        janela.rejected.connect(lambda: self.cores_campo.mostrar(self._faixa()))         # a marca da escala volta à que vale
        janela.open()
