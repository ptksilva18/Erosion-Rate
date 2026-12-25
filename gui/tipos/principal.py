"""O que a janela principal faz igual para todas as análises de gui/tipos/registro.py: as ações do menu Tools, abrir a
janela com a base, o Calcular, o OK, o Properties e as três abas. Uma classe de mistura de gui/main.py (MainWindow): usa
os métodos dela (guardar as entradas, calcular a cadeia, escrever no Messages)."""
from __future__ import annotations

import copy
from typing import Any

from PyQt6.QtGui import QAction

from core import analises as an
from core.analises import Analise, Calculo
from core.cfd.caso_cfd import Identidade
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from gui.dialogs.analise import JanelaAnalise
from gui.tipos.registro import DEFINICOES, Definicao
from gui.widgets import textos as tx
from gui.widgets.celulas import TradutorDuplo
from idiomas import Tradutor


class AnalisesPorDefinicao:
    # ---- o menu ------------------------------------------------------------------------------------
    def _criar_acoes_tipos(self) -> None:
        self.acoes_tipos: dict[str, QAction] = {
            tipo: self._acao(lambda _marcada=False, x=tipo: self.abrir_tipo(x)) for tipo in DEFINICOES}
        for acao in self.acoes_tipos.values():
            self.menu_ferramentas.addAction(acao)

    def _traduzir_acoes_tipos(self) -> None:
        for tipo, acao in self.acoes_tipos.items():
            acao.setText(self.t(DEFINICOES[tipo].chave_acao))

    # ---- a janela da análise -------------------------------------------------------------------------
    def bases_do_tipo(self, definicao: Definicao, atual: str | None = None) -> list[tuple[str, str]]:
        """As análises do projeto que servem de base ao tipo, das que se leem: (o id, o nome na tela). A base `atual` da
        análise entra sempre: se o componente dela mudou e ela deixou de servir, a janela a mostra e a conta diz o
        motivo; fora da lista, outra base tomaria o lugar dela em silêncio."""
        if definicao.aceita_base is None:
            return []

        def serve(a: Analise) -> bool:
            if a.tipo not in (an.TIPO_EROSAO, *definicao.tipos_base) or an.erro_das_entradas(a) is not None:
                return False
            return a.tipo != an.TIPO_EROSAO or definicao.aceita_base(Caso.de_dict(a.entradas))

        return [(a.id, self.nome_analise(a)) for a in self.projeto.analises if a.id == atual or serve(a)]

    def abrir_tipo(self, tipo: str, analise: Analise | None = None) -> None:
        """A janela de uma análise do tipo: de uma existente (Edit) ou de uma nova (Tools → New…)."""
        definicao = DEFINICOES[tipo]
        entradas = copy.deepcopy(analise.entradas) if self._avisar_padrao(analise) and analise is not None else None
        base_id = analise.depende_de[0] if analise is not None and len(analise.depende_de) == 1 else None
        janela = definicao.janela(self.t, entradas, base_id, self.bases_do_tipo(definicao, base_id), None, self)
        janela.calcular_fn = lambda lidas, base: self._calcular_tipo(janela, lidas, base)
        janela.ao_erro = lambda: self._erro_da_janela(janela)
        janela.accepted.connect(lambda: self._aceitar_tipo(janela))
        janela.analise_da_base = self.analise
        janela.calculo_da_base = lambda ident: self.calculo_valido(self.analise(ident))
        if tipo == an.TIPO_CFD:
            self._ligar_malha(janela)
        janela.ao_ligar()
        self._abrir_janela(janela, analise)

    @staticmethod
    def _dependencias(janela: JanelaAnalise, base_id: str | None) -> list[str]:
        return [base_id] if janela.base is not None and base_id else []

    def _calcular_tipo(self, janela: JanelaAnalise, entradas: dict[str, Any], base_id: str | None) -> Calculo:
        """O Calcular: as entradas e a base vão à análise (nova, se preciso) e a cadeia é calculada (a base antes, se
        não estiver calculada). O erro vai também ao Messages."""
        analise = self._guardar_entradas(janela, janela.TIPO, entradas, self._dependencias(janela, base_id))
        calculo = self._calcular_cadeia(analise)
        self._atualizar_arvore()
        return calculo

    def _aceitar_tipo(self, janela: JanelaAnalise) -> None:
        self._guardar_entradas(janela, janela.TIPO, janela.ler(), self._dependencias(janela, janela.base_id()))
        self._atualizar_arvore()

    # ---- o Properties ----------------------------------------------------------------------------------
    def _entradas_do_tipo(self, analise: Analise, t: Tradutor) -> list[tuple[str, str]]:
        definicao = DEFINICOES[analise.tipo]
        lidas = an.TIPOS[analise.tipo].validar(copy.deepcopy(analise.entradas))
        linhas = definicao.entradas(lidas, t)
        if definicao.aceita_base is None:
            return linhas
        base = self.analise(analise.depende_de[0]) if len(analise.depende_de) == 1 else None
        if definicao.entradas_da_base is not None:
            linhas = [*linhas, *definicao.entradas_da_base(lidas, base, t)]
        nome = self.nome_guardado(base).em(t) if base is not None else t("ui.prop.nenhuma")
        return [(t(definicao.janela.ROTULO_BASE), nome), *linhas]

    def _resultado_do_tipo(self, analise: Analise, resultado: Any, t: Tradutor) -> list[tuple[str, str]]:
        linhas = DEFINICOES[analise.tipo].resultado(resultado, t)
        if analise.tipo == an.TIPO_CFD:
            linhas = [*linhas, *self.linhas_da_malha(analise, resultado, t), *self.linhas_do_escoamento(analise, resultado, t),
                      *self.linhas_do_tempo(analise, resultado, t), *self.linhas_da_erosao(analise, resultado, t), *self.linhas_do_recuo(analise, resultado, t)]
        return [(nome, t.numero(valor) if isinstance(valor, float) else valor) for nome, valor in linhas]

    # ---- as três abas ------------------------------------------------------------------------------------
    def _base_para_desenho(self, analise: Analise) -> Caso | ErroEntrada:
        """O caso da base como está guardado (o desenho não precisa da conta), ou por que ele falta."""
        base = self.analise(analise.depende_de[0]) if len(analise.depende_de) == 1 else None
        if base is None:
            return ErroEntrada("erro.base.sem_base")
        if base.tipo != an.TIPO_EROSAO:
            return ErroEntrada("erro.base.tipo")
        erro = an.erro_das_entradas(base)
        return erro if erro is not None else Caso.de_dict(base.entradas)

    def _vistas_do_tipo(self, analise: Analise, calculo: Calculo | None) -> None:
        """O Model (o componente da base, com a nota de que é o dela; ou «não tem desenho») e o Charts."""
        definicao = DEFINICOES[analise.tipo]
        nome_tipo = self.t(definicao.chave_tipo)
        if definicao.desenho_proprio:
            self._vista_do_cfd(analise, calculo)
            return
        if definicao.aceita_base is None:
            self.vista_modelo.mostrar_sem_desenho(nome_tipo)
        else:
            caso = self._base_para_desenho(analise)
            nota = None
            if isinstance(caso, Caso):
                nota = tx.chave("ui.des.nota_base", nome=self.nome_guardado(self.analise(analise.depende_de[0])))
            self.vista_modelo.mostrar(caso, nota)
        if definicao.tem_grafico:
            self.graficos.definir_analise(analise.tipo, nome_tipo, calculo.resultado if calculo is not None else None)
        else:
            self.graficos.definir_sem_grafico(nome_tipo)

    def _vista_do_cfd(self, analise: Analise, calculo: Calculo | None) -> None:
        """O corte sai da conta: sem ela, o Model diz o motivo (as entradas que não valem, o erro da conta) ou o convite
        para calcular. O escoamento, nas duas abas, sai do disco ou do solver que está rodando (gui/tipos/escoamento_cfd.py); a erosão e a
        parede que recua, do disco (gui/tipos/erosao_cfd.py e recuo_cfd.py)."""
        ident = analise.id
        erro = an.erro_das_entradas(analise)
        if erro is None and self.estado(analise) == an.ERRO_CALCULO:
            erro = self.calculos[ident].erro
        conta = calculo.resultado if calculo is not None else None
        erosao, recuo = self.dados_da_erosao(analise, conta), self.dados_do_recuo(analise, conta)
        self.vista_modelo.mostrar_cfd(conta, erro, analise.desenho, lambda arranjo: self._mudar_arranjo(ident, arranjo),
                                      lambda alvo: self.escolher_alvo_cfd(ident, alvo), self.campos_do_cfd(analise, conta), erosao,
                                      self.instantes_do_cfd(analise, conta), analise.campos, lambda campos: self._mudar_campos(ident, campos),
                                      self.equacoes_no_modelo(analise, conta), recuo)
        dados = None if conta is None else self.dados_do_grafico(analise, conta)
        self.graficos.definir_cfd(dados, "ui.graf.cfd.sem_conta" if conta is None else "ui.graf.cfd.simulando"
                                  if self._sendo_simulada(ident) else "ui.graf.cfd.sem_escoamento", erosao, self.dados_no_tempo(analise, conta),
                                  conta is not None and any(c.choke is not None for c in conta.dominio.componentes),
                                  self.equacoes_nos_graficos(analise, conta), recuo)

    def escolher_alvo_cfd(self, ident: str, alvo: Identidade) -> None:
        """Um clique no número de um ponto quente, no desenho: ele vira o alvo da análise, que se calcula de novo."""
        analise = self.analise(ident)
        if analise is None or an.erro_das_entradas(analise) is not None or analise.entradas["alvo"] == alvo.para_dict():
            return
        analise.entradas = {**copy.deepcopy(analise.entradas), "alvo": alvo.para_dict()}
        self._calcular_cadeia(analise)
        self._atualizar_arvore()

    def _mostrar_resultado_do_tipo(self, analise: Analise, resultado: Any) -> None:
        definicao, t = DEFINICOES[analise.tipo], TradutorDuplo(self.t)
        secoes = definicao.secoes(resultado, t)
        if analise.tipo == an.TIPO_CFD:
            # a erosão na frente: é a resposta que a análise dá
            secoes = {**self.secoes_da_erosao(analise, resultado, t), **self.secoes_do_recuo(analise, resultado, t), **secoes,
                      **self.secoes_da_malha(analise, resultado, t),
                      **self.secoes_do_escoamento(analise, resultado, t), **self.secoes_do_tempo(analise, resultado, t),
                      **self.secoes_das_equacoes(analise, resultado, t)}
        self.resultados.definir(secoes, tuple(self.t(chave) for chave in definicao.cabecalhos))
