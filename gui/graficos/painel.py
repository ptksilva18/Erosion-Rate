"""A aba Charts: os gráficos do caso do projeto, cada um com os seus controles numa moldura.

  Sensitivity — uma saída (E_L,m, E_L,y, E) contra uma entrada variada numa faixa (core.dnv.sensibilidade)
  Life        — E(t) = E_L,y·t e a vida até a espessura admissível (core.dnv.vida)
  F(α)        — a função de ângulo do material com o ângulo de impacto do caso (Eq. 3.3 / 3.4)
  Validation  — o programa contra os ensaios medidos do Apêndice E (core.dnv.validacao); NÃO usa o caso do projeto
  Route       — a E_L,y de cada componente da rota selecionada (core.dnv.rota, gui/graficos/barras_rota.py); NÃO
                usa o caso do projeto: recebe o resultado da rota pela janela principal (definir_rota)
  Riser       — o raio R(s) e a perda E_L,y(s) ao longo do riser flexível selecionado (core.dnv.riser,
                gui/graficos/riser.py); recebe o resultado pela janela principal (definir_riser). Com o riser
                selecionado, Sensitivity, Life e F(α) usam o caso que governa (ResultadoRiser.caso_governante: o do
                ponto de maior perda com o raio do perfil, ou o da base com o MBR de projeto), dito na 1.ª linha
  Choke       — a abertura mínima contra V_c (os degraus da Figura 4-8 para a carga do caso, a faixa recomendada e o
                ponto de operação) e V_c contra a queda P1 − P2 (core.dnv.choke_graficos, gui/graficos/choke.py);
                recebem as entradas e o resultado da análise de abertura de choke pela janela principal
                (definir_choke). Um tipo de análise sem gráfico próprio fica só com a validação e o texto diz qual é
                (definir_sem_grafico; BUGS.md §24)
  Test, Probe, Sand management — o ensaio de material, a areia pela sonda e a gestão de areia (GRAFICOS_ANALISE: um
                módulo por gráfico, com a mesma função `desenhar`); recebem o resultado da análise pela janela
                principal (definir_analise)
  CFD residuals, monitors, wall — o andamento e o resultado do escoamento da análise de CFD (gui/graficos/escoamento_cfd.py), e os
                monitores do escoamento dela no tempo (gui/graficos/tempo_cfd.py);
                recebem os dados pela janela principal (definir_cfd), que os refaz enquanto o solver roda (atualizar_cfd)
  CFD erosion   — a erosão por impacto ao longo do tubo, com o número de partículas e com a malha (gui/graficos/erosao_cfd.py)
  CFD receding wall — a profundidade no tempo e ao longo do tubo, com a parede a recuar (gui/graficos/recuo_cfd.py)
  CFD equations — cada equação do usuário que muda com as iterações ou com o tempo (gui/graficos/equacao_cfd.py)

A caixa Chart lista só os gráficos que funcionam com o que a árvore selecionou (POR_SELECAO, D-2026-12-19-3): com
uma análise de erosão, os quatro de caso; com uma rota, as barras e a validação; com um riser, os seus dois, os três
de caso e a validação; com uma abertura de choke, os seus dois e a validação; com uma análise de GRAFICOS_ANALISE, o
gráfico dela e a validação; com uma análise de CFD, os três do escoamento, o dele no tempo, os três da erosão, os dois da
parede que recua e a validação.

Toda conta é do domínio; aqui se lê a tela, pede-se o domínio e desenha-se. O texto abaixo do gráfico traz os
números exatos (repr): o ponto de operação, a vida, quantos pontos a conta recusou. O gráfico se refaz depois de
cada cálculo (Tools → Erosion calculation…) e no botão Draw; ao abrir um projeto o caso entra nos controles, mas o
gráfico espera o Draw (abrir não calcula).

Os controles da sensibilidade e da vida que o USUÁRIO muda (a entrada variada, a saída, a faixa, os pontos, a
espessura admissível, o horizonte) vão à análise selecionada (`ao_mudar_parametros` → Analise.graficos,
core/parametros_graficos.py; D-2026-12-19-7) e voltam quando ela é selecionada de novo, depois de um cálculo e ao
abrir o projeto; a análise sem nada guardado mostra os valores iniciais (não os da análise vista antes). O tipo de
gráfico não se guarda: ele segue a seleção (D-2026-12-19-3).
"""
from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from typing import Any

import matplotlib
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QPushButton,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from core import analises as an
from core.dnv import choke_graficos, executor, material_alvo, sensibilidade, validacao, vida
from core.dnv.choke_abertura import Abertura
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from core.dnv.resultado import Resultado
from core.dnv.riser import ResultadoRiser
from core.dnv.rota import ResultadoRota
from core.equacoes.equacao import Conferida, Equacao
from gui.desenhos import escala
from gui.graficos import barras_rota as grafico_barras_rota
from gui.graficos import f_alfa as grafico_f_alfa
from gui.graficos import choke as grafico_choke
from gui.graficos import ensaio_material as grafico_ensaio
from gui.graficos import equacao_cfd as grafico_equacao
from gui.graficos import erosao_cfd as grafico_erosao
from gui.graficos import escoamento_cfd as grafico_cfd
from gui.graficos import gestao_areia as grafico_gestao
from gui.graficos import partes_cfd as grafico_partes
from gui.graficos import recuo_cfd as grafico_recuo
from gui.graficos import riser as grafico_riser
from gui.graficos import sensibilidade as grafico_sensibilidade
from gui.graficos import sonda_inversa as grafico_sonda
from gui.graficos import tempo_cfd as grafico_tempo
from gui.graficos import validacao as grafico_validacao
from gui.graficos import vida as grafico_vida
from gui.graficos.erosao_cfd import DadosDaErosao
from gui.graficos.escoamento_cfd import DadosDoEscoamento
from gui.graficos.recuo_cfd import DadosDoRecuo
from gui.graficos.tela import ESTILO, TelaGrafico
from gui.graficos.tempo_cfd import DadosNoTempo
from gui.widgets import campos_erosao as ce
from gui.widgets.accessible_window import (
    LARGURA_NUMERICA,
    RolagemVertical,
    alinhar_formularios,
    campo_escolha,
    campo_numerico,
    formulario,
    rotulo_longo,
)
from gui.widgets.caixa_numerica import CaixaNumerica
from gui.widgets.celulas import TradutorDuplo, dica_exata, juntar
from gui.widgets.formatacao import SAIDAS, motivo_guardado, nome_item_rota, unidade
from gui.widgets.roda import CaixaInteira
from idiomas import Tradutor

# as análises com um gráfico só, tirado do resultado delas: o tipo da análise → (o gráfico, a função que o desenha e
# devolve o texto de baixo). Uma análise nova desta família entra aqui.
GRAFICOS_ANALISE: dict[str, tuple[str, Callable[..., str]]] = {
    an.TIPO_ENSAIO: ("ensaio_curva", grafico_ensaio.desenhar),
    an.TIPO_SONDA_INVERSA: ("sonda_curva", grafico_sonda.desenhar),
    an.TIPO_GESTAO: ("gestao_curva", grafico_gestao.desenhar),
}
TIPOS = ("sensibilidade", "vida", "f_alfa", "validacao", "rota", "riser_raio", "riser_perda", "choke_abertura",
         "choke_vc", *(grafico for grafico, _ in GRAFICOS_ANALISE.values()), *grafico_cfd.GRAFICOS, grafico_tempo.NO_TEMPO,
         *grafico_erosao.GRAFICOS, *grafico_recuo.GRAFICOS, grafico_partes.PARTES)
# os que não dependem do caso de erosão selecionado
SEM_CASO = {"validacao", "rota", "riser_raio", "riser_perda", "choke_abertura", "choke_vc",
            *(grafico for grafico, _ in GRAFICOS_ANALISE.values()), *grafico_cfd.GRAFICOS, grafico_tempo.NO_TEMPO, *grafico_erosao.GRAFICOS,
            *grafico_recuo.GRAFICOS, grafico_partes.PARTES}
CFD, CFD_CHOKE = "cfd", "cfd_choke"      # a análise de CFD, e a de um corte com um choke, que tem mais um gráfico
DO_CFD = (*grafico_cfd.GRAFICOS, grafico_tempo.NO_TEMPO, *grafico_erosao.GRAFICOS, *grafico_recuo.GRAFICOS)
# a caixa Chart lista só os gráficos que funcionam com o que a árvore selecionou (D-2026-12-19-3): uma análise de
# erosão (ou nada), uma rota, um riser; a validação não depende do caso e vale sempre
POR_SELECAO: dict[str, tuple[str, ...]] = {
    "caso": ("sensibilidade", "vida", "f_alfa", "validacao"),
    "rota": ("rota", "validacao"),
    "riser": ("riser_raio", "riser_perda", "sensibilidade", "vida", "f_alfa", "validacao"),
    "choke": ("choke_abertura", "choke_vc", "validacao"),
    CFD: (*DO_CFD, "validacao"),
    CFD_CHOKE: (*DO_CFD, grafico_partes.PARTES, "validacao"),
    "sem_grafico": ("validacao",),   # um tipo de análise sem gráfico próprio
    **{tipo: (grafico, "validacao") for tipo, (grafico, _) in GRAFICOS_ANALISE.items()},
}
PONTOS_PADRAO = 101
FAIXA_PADRAO = (0.25, 2.0)          # a faixa inicial da sensibilidade: 0.25× e 2× o valor do caso
ESPESSURA_ADMISSIVEL_PADRAO = 3.0   # [mm] o valor inicial do campo (dado do projeto; o usuário escolhe)
HORIZONTE_PADRAO = 25.0             # [ano]
SEM_F_ALFA = {"te_cego", "tubo_reto", "solda_jusante"}


class PainelGraficos(QWidget):
    def __init__(self, t: Tradutor, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.t = t
        self.caso: Caso | None = None
        self.erro_entrada: ErroEntrada | None = None    # a análise de erosão selecionada que o programa não lê
        self.resultado: Resultado | None = None
        self.pontos: list[sensibilidade.Ponto] = []
        self.validacao: list[validacao.PontoValidacao] = []
        self.rota: ResultadoRota | None = None          # a rota calculada selecionada (o gráfico de barras)
        self.barras: list[tuple[str, float]] = []        # (o componente, E_L,y) do último gráfico de barras
        self.riser: ResultadoRiser | None = None        # o riser calculado selecionado (o raio e a perda ao longo)
        # a abertura de choke selecionada: (as entradas guardadas, ou None se a análise as recusa; o resultado)
        self.choke: tuple[dict | None, Abertura | None] | None = None
        self.analise: Any = None                         # o resultado da análise de GRAFICOS_ANALISE selecionada
        self.cfd: DadosDoEscoamento | None = None        # o escoamento da análise de CFD selecionada, ou
        self.sem_cfd = ""                                # a chave do texto que diz por que não há um
        self.no_tempo: DadosNoTempo | None = None        # o escoamento dela no tempo
        self.erosao: DadosDaErosao | None = None         # a erosão calculada no escoamento dela
        self.equacoes: dict[str, tuple[str, Equacao]] = {}    # os gráficos das equações que o usuário escreveu para ela
        self.nome_tipo = ""                              # o nome, na tela, do tipo sem gráfico próprio ou sem conta
        self.selecao = "caso"                            # o que a árvore selecionou: uma chave de POR_SELECAO
        # os parâmetros que o USUÁRIO muda vão à análise selecionada (core/parametros_graficos.py); o que o programa
        # põe nos controles (o caso novo, a tradução, os guardados) não avisa: _enchendo > 0
        self.ao_mudar_parametros: Callable[[dict[str, Any]], None] | None = None
        self._enchendo = 0
        self._rotulos: list[tuple[QLabel, str]] = []
        self._molduras: list[tuple[QGroupBox, str]] = []
        controles = QWidget()
        coluna = QVBoxLayout(controles)
        form_tipo = self._moldura(coluna, "ui.graf.grupo.grafico")
        self.tipo = self._escolha(form_tipo, "ui.graf.tipo")
        form_sens = self._moldura(coluna, "ui.graf.grupo.sensibilidade")
        self.moldura_sensibilidade = form_sens.parentWidget()
        self.campo = self._escolha(form_sens, "ui.graf.campo")
        self.saida = self._escolha(form_sens, "ui.graf.saida")
        self.inicio = self._numero(form_sens, "ui.graf.inicio")
        self.fim = self._numero(form_sens, "ui.graf.fim")
        self.n = CaixaInteira()
        self.n.setRange(sensibilidade.N_MINIMO, sensibilidade.N_MAXIMO)
        self.n.setValue(PONTOS_PADRAO)
        self.n.setFixedWidth(LARGURA_NUMERICA)
        self._linha(form_sens, "ui.graf.n", self.n)
        form_vida = self._moldura(coluna, "ui.graf.grupo.vida")
        self.moldura_vida = form_vida.parentWidget()
        self.espessura = self._numero(form_vida, "ui.graf.espessura", "mm", 4, 1.0e-4, 1.0e4)
        self.espessura.setValue(ESPESSURA_ADMISSIVEL_PADRAO)
        self.horizonte = self._numero(form_vida, "ui.graf.horizonte", "", 2, 0.01, 1.0e4)
        self.horizonte.setValue(HORIZONTE_PADRAO)
        self._unidade_horizonte = self.horizonte.parentWidget().findChild(QLabel)
        self._formularios = (form_tipo, form_sens, form_vida)
        self.botao = QPushButton()
        coluna.addWidget(self.botao, 0, Qt.AlignmentFlag.AlignLeft)
        self.situacao = rotulo_longo("")
        self.situacao.setTextFormat(Qt.TextFormat.PlainText)     # o nome que o usuário dá a uma equação sai como ele o escreveu
        coluna.addWidget(self.situacao)
        coluna.addStretch(1)
        self.tela = TelaGrafico(t)
        divisor = QSplitter(Qt.Orientation.Horizontal)
        self.controles = controles
        self.rolagem = RolagemVertical(controles)
        divisor.addWidget(self.rolagem)
        divisor.addWidget(self.tela)
        divisor.setStretchFactor(0, 1)
        divisor.setStretchFactor(1, 3)
        divisor.setChildrenCollapsible(False)
        externo = QVBoxLayout(self)
        externo.setContentsMargins(0, 0, 0, 0)
        externo.addWidget(divisor)
        self.botao.clicked.connect(self.desenhar)
        self.tipo.currentIndexChanged.connect(self._visibilidade)
        self.campo.currentIndexChanged.connect(self._faixa_padrao)
        self.traduzir(t)
        for caixa in (self.campo, self.saida):   # depois do _faixa_padrao: a faixa nova já está nas caixas
            caixa.currentIndexChanged.connect(self._parametros_mudaram)
        for numero in (self.inicio, self.fim, self.n, self.espessura, self.horizonte):
            numero.valueChanged.connect(self._parametros_mudaram)

    # ---- montagem -------------------------------------------------------------------------------
    def _moldura(self, coluna: QVBoxLayout, chave: str) -> QFormLayout:
        moldura = QGroupBox()
        form = formulario()
        moldura.setLayout(form)
        coluna.addWidget(moldura)
        self._molduras.append((moldura, chave))
        return form

    def _linha(self, form: QFormLayout, chave: str, campo: QWidget) -> None:
        rotulo = QLabel()
        form.addRow(rotulo, campo)
        self._rotulos.append((rotulo, chave))

    def _escolha(self, form: QFormLayout, chave: str) -> QComboBox:
        linha, caixa = campo_escolha([])
        self._linha(form, chave, linha)
        return caixa

    def _numero(self, form: QFormLayout, chave: str, unid: str = " ", decimais: int = 4, minimo: float = -1.0e12,
                maximo: float = 1.0e12) -> CaixaNumerica:
        linha, caixa = campo_numerico(0.0, unid or " ", decimais=decimais, minimo=minimo, maximo=maximo, rotulo=chave,
                                      t=self.t)
        self._linha(form, chave, linha)
        return caixa

    # ---- os parâmetros guardados na análise (GRAF-PARAMETROS-PROJETO, D-2026-12-19-7) --------------------------
    @contextmanager
    def _programa(self) -> Iterator[None]:
        """O programa mexe nos controles: nada vai à análise."""
        self._enchendo += 1
        try:
            yield
        finally:
            self._enchendo -= 1

    def parametros(self) -> dict[str, Any]:
        """Os controles da sensibilidade e da vida como a análise os guarda (core/parametros_graficos.py). Sem caso
        (uma rota, um riser sem conta, nada), nenhum: esses controles não valem."""
        if self.caso is None:
            return {}
        p: dict[str, Any] = {}
        if self.campo.currentData() is not None:
            p.update(campo=self.campo.currentData(), inicio=self.inicio.value(), fim=self.fim.value())
        p.update(saida=self.saida.currentData(), n=self.n.value(), espessura_mm=self.espessura.value(),
                 horizonte_anos=self.horizonte.value())
        return p

    def _parametros_mudaram(self, *_args: Any) -> None:
        if self._enchendo or self.ao_mudar_parametros is None or self.caso is None:
            return
        self.ao_mudar_parametros(self.parametros())

    @staticmethod
    def _valor_exato(caixa: CaixaNumerica | CaixaInteira, valor: float | int) -> bool:
        """Põe o valor guardado na caixa só se ele está dentro da faixa dela (a caixa guarda o número inteiro,
        gui/widgets/caixa_numerica.py); senão a caixa fica como estava e devolve False."""
        if not caixa.minimum() <= valor <= caixa.maximum():
            return False
        caixa.setValue(valor)
        return True

    def _valores_iniciais(self) -> None:
        """Os controles nos valores iniciais (a primeira entrada variada com a faixa padrão dela, a primeira saída,
        PONTOS_PADRAO, ESPESSURA_ADMISSIVEL_PADRAO, HORIZONTE_PADRAO): cada análise mostra os SEUS parâmetros, e uma
        sem nada guardado mostra estes — nunca os que ficaram da análise vista antes, que o arquivo dela não tem."""
        with self._programa():
            if self.campo.count():
                self.campo.setCurrentIndex(0)
            self._faixa_padrao()
            if self.saida.count():
                self.saida.setCurrentIndex(0)
            self.n.setValue(PONTOS_PADRAO)
            self.espessura.setValue(ESPESSURA_ADMISSIVEL_PADRAO)
            self.horizonte.setValue(HORIZONTE_PADRAO)

    def _aplicar(self, parametros: dict[str, Any]) -> None:
        """Os parâmetros guardados da análise nos controles, cada um só se VALE para o caso de agora (o campo existe
        para o componente; a faixa e os números estão dentro da faixa das caixas); o que não vale fica no valor
        inicial. A faixa só com o campo guardado, e os dois extremos juntos, com o início abaixo do fim."""
        with self._programa():
            campo = parametros.get("campo")
            if campo is not None and self.campo.findData(campo) >= 0:
                self.campo.setCurrentIndex(self.campo.findData(campo))   # a faixa inicial dele, pelo sinal
                inicio, fim = parametros.get("inicio"), parametros.get("fim")
                if inicio is not None and fim is not None and inicio < fim:
                    faixa_antes = (self.inicio.value(), self.fim.value())
                    if not (self._valor_exato(self.inicio, inicio) and self._valor_exato(self.fim, fim)):
                        self.inicio.setValue(faixa_antes[0])
                        self.fim.setValue(faixa_antes[1])
            saida = parametros.get("saida")
            if saida is not None and self.saida.findData(saida) >= 0:
                self.saida.setCurrentIndex(self.saida.findData(saida))
            for chave, caixa in (("n", self.n), ("espessura_mm", self.espessura), ("horizonte_anos", self.horizonte)):
                if chave in parametros:
                    self._valor_exato(caixa, parametros[chave])

    # ---- os textos ------------------------------------------------------------------------------
    def traduzir(self, t: Tradutor) -> None:
        with self._programa():
            self._traduzir(t)

    def _traduzir(self, t: Tradutor) -> None:
        self.t = t
        for caixa in (self.inicio, self.fim, self.espessura, self.horizonte):
            caixa.traduzir(t)
        for moldura, chave in self._molduras:
            moldura.setTitle(t(chave))
        for rotulo, chave in self._rotulos:
            rotulo.setText(t(chave))
        self._preencher_tipos()
        self._preencher_escolha(self.saida, [(s, f"{t('res.' + s)} [{unidade(u, t)}]") for s, u in SAIDAS])
        self._preencher_campos()
        if self._unidade_horizonte is not None:
            self._unidade_horizonte.setText(t("unidade.ano"))
        self.botao.setText(t("ui.graf.desenhar"))
        self.tela.barra.traduzir(t)
        # os rótulos mudaram de largura: realinhar as molduras (a coluna acompanha sozinha a largura que os
        # controles pedem — RolagemVertical; o gráfico fica com a sobra)
        for form in self._formularios:
            for linha in range(form.rowCount()):
                item = form.itemAt(linha, QFormLayout.ItemRole.LabelRole)
                if item is not None and item.widget() is not None:
                    item.widget().setMinimumWidth(0)
        alinhar_formularios(*self._formularios)
        self._visibilidade()
        if self.resultado is not None or self.pontos or self.validacao or self.barras or self.riser is not None \
                or self._choke_calculado() or self.analise is not None or self.cfd is not None:
            self.desenhar()
        elif self.caso is None:
            dica_exata(self.situacao, self._texto_sem_caso())

    def _preencher_tipos(self) -> None:
        """A caixa Chart só com os gráficos que valem para o que a árvore selecionou (POR_SELECAO; o dono, no
        roteiro dos gráficos do riser: «único que não fez» — a rota com o riser selecionado). O gráfico escolhido
        fica quando está na lista nova; senão, o primeiro dela."""
        itens = [(tipo, self.t("ui.graf.tipo." + tipo)) for tipo in POR_SELECAO[self.selecao]]
        if self.selecao in (CFD, CFD_CHOKE):                     # os das equações, antes da validação, que fica no fim
            itens[-1:-1] = [(chave, self.t("ui.graf.tipo." + tipo, nome=e.nome)) for chave, (tipo, e) in self.equacoes.items()]
        self._preencher_escolha(self.tipo, itens)
        self._visibilidade()

    def _selecionar(self, selecao: str) -> None:
        self.selecao = selecao
        self._preencher_tipos()

    def _sem_caso(self) -> str:
        """A chave do texto quando não há caso: com um riser selecionado e ainda não calculado, o do riser; com uma
        abertura de choke sem conta, o do choke; com um tipo sem gráfico ou com uma análise de GRAFICOS_ANALISE sem
        conta, o que diz o tipo (o campo «tipo»). Nunca «nenhuma análise de erosão selecionada» com outra análise
        selecionada (BUGS.md §24)."""
        if self.selecao in GRAFICOS_ANALISE:
            return "ui.graf.sem_conta"
        return {"riser": "ui.graf.sem_riser", "choke": "ui.graf.sem_choke", CFD: self.sem_cfd, CFD_CHOKE: self.sem_cfd,
                "sem_grafico": "ui.graf.sem_grafico_tipo"}.get(self.selecao, "ui.graf.sem_caso")

    def _texto_sem_caso(self) -> str:
        """O texto quando não há caso: o motivo, se a análise de erosão selecionada tem entradas que o programa não lê
        (BUGS.md §30); senão, o de `_sem_caso`."""
        t = TradutorDuplo(self.t)
        if self.erro_entrada is not None:
            return t("ui.graf.erro", erro=motivo_guardado(self.erro_entrada).em(t))
        return t(self._sem_caso(), tipo=self.nome_tipo)

    def _choke_calculado(self) -> bool:
        return self.choke is not None and self.choke[0] is not None and self.choke[1] is not None

    @staticmethod
    def _preencher_escolha(caixa: QComboBox, itens: list[tuple[str, str]]) -> None:
        atual = caixa.currentData()
        caixa.blockSignals(True)
        caixa.clear()
        for dado, texto in itens:
            caixa.addItem(texto, dado)
        indice = caixa.findData(atual)
        caixa.setCurrentIndex(indice if indice >= 0 else 0)
        caixa.blockSignals(False)

    def _rotulo_campo(self, campo: str) -> str:
        spec = ce.CAMPOS[campo]
        texto = self.t(ce.ROTULO_D.get(self.caso.componente, spec.rotulo) if campo == "d" and self.caso
                       else spec.rotulo).rstrip(":")
        u = self.t("unidade." + self.caso.unidade_areia) if campo == "carga_areia" and self.caso else spec.unidade
        return f"{texto} [{u}]" if u else texto

    def _preencher_campos(self) -> None:
        campos = sensibilidade.campos_variaveis(self.caso) if self.caso is not None else ()
        atual = self.campo.currentData()
        self._preencher_escolha(self.campo, [(c, self._rotulo_campo(c)) for c in campos])
        if self.campo.currentData() != atual:
            self._faixa_padrao()

    def _visibilidade(self) -> None:
        tipo = self.tipo.currentData()
        self.moldura_sensibilidade.setVisible(tipo == "sensibilidade")
        self.moldura_vida.setVisible(tipo == "vida")

    def _faixa_padrao(self) -> None:
        """A faixa inicial: 0.25× a 2× o valor do caso, presa na faixa da caixa do campo (campos_erosao)."""
        campo = self.campo.currentData()
        if self.caso is None or campo is None:
            return
        spec = ce.CAMPOS[campo]
        for caixa in (self.inicio, self.fim):
            caixa.setDecimals(spec.decimais)
            caixa.setRange(spec.minimo, spec.maximo)
        atual = sensibilidade.valor_atual(self.caso, campo)
        if atual > 0.0:
            inicio, fim = FAIXA_PADRAO[0] * atual, FAIXA_PADRAO[1] * atual
        else:
            inicio, fim = 0.0, 1.0
        self.inicio.setValue(max(inicio, spec.minimo))
        self.fim.setValue(min(fim, spec.maximo))

    # ---- o caso ---------------------------------------------------------------------------------
    def definir_caso(self, caso: Caso | ErroEntrada | None, desenhar: bool,
                     parametros: dict[str, Any] | None = None) -> None:
        """O caso do projeto entra nos controles, com os parâmetros guardados na análise por cima dos iniciais
        (`_aplicar`); `desenhar` refaz o gráfico (depois de um cálculo). `caso` pode ser o erro das entradas guardadas
        (a análise de erosão que o programa não lê): sem caso, e o texto diz o motivo."""
        with self._programa():
            self.erro_entrada = caso if isinstance(caso, ErroEntrada) else None
            caso = None if isinstance(caso, ErroEntrada) else caso
            self.caso = caso
            self.resultado = None
            self.pontos = []
            self.validacao = []
            self.rota = None
            self.barras = []
            self.riser = None
            self.choke = None
            self.analise = None
            self.cfd = None
            self.no_tempo = None
            self.erosao = None
            self.recuo = None
            self.equacoes = {}
            self._selecionar("caso")
            self._preencher_campos()
            self._valores_iniciais()
            if caso is not None and parametros:
                self._aplicar(parametros)
        self.tela.eixos_novos()
        self.tela.redesenhar()
        if caso is None:
            dica_exata(self.situacao, self._texto_sem_caso())
        elif desenhar:
            self.desenhar()
        else:
            dica_exata(self.situacao, self.t("ui.graf.aperte_desenhar"))

    # ---- o desenho ------------------------------------------------------------------------------
    def desenhar(self) -> None:
        t = TradutorDuplo(self.t)   # os textos com as casas da tela e, junto, o exato (a dica)
        tipo = self.tipo.currentData()
        eixos = self.tela.eixos_novos(2 if tipo in (grafico_cfd.MONITORES, grafico_cfd.AO_LONGO, grafico_tempo.NO_TEMPO) else 1)
        self.pontos = []
        self.validacao = []
        self.barras = []
        if self.caso is None and tipo not in SEM_CASO and tipo not in self.equacoes:
            dica_exata(self.situacao, self._texto_sem_caso())
            self.tela.redesenhar()
            return
        try:
            self.resultado = executor.calcular(self.caso) if tipo not in SEM_CASO and tipo not in self.equacoes else None
            with matplotlib.rc_context(ESTILO):  # o estilo vale na criação de cada texto da figura
                if tipo == "rota":
                    texto = self._rota(eixos)
                elif tipo == "riser_raio":
                    texto = self._riser_raio(eixos)
                elif tipo == "riser_perda":
                    texto = self._riser_perda(eixos)
                elif tipo == "choke_abertura":
                    texto = self._choke_abertura(eixos)
                elif tipo == "choke_vc":
                    texto = self._choke_vc(eixos)
                elif tipo in grafico_cfd.GRAFICOS:
                    texto = self._cfd(eixos, tipo)
                elif tipo == grafico_tempo.NO_TEMPO:
                    texto = self._no_tempo(eixos)
                elif tipo in (*grafico_erosao.GRAFICOS, grafico_partes.PARTES):
                    texto = self._erosao(eixos, tipo)
                elif tipo in grafico_recuo.GRAFICOS:
                    texto = self._recuo(eixos, tipo)
                elif tipo in self.equacoes:
                    texto = self._equacao(eixos, tipo)
                elif tipo == "validacao":
                    texto = self._validacao(eixos)
                elif tipo == "sensibilidade":
                    texto = self._sensibilidade(eixos)
                elif tipo == "vida":
                    texto = self._vida(eixos)
                elif tipo == "f_alfa":
                    texto = self._f_alfa(eixos)
                else:
                    texto = self._analise(eixos)
        except ErroEntrada as erro:
            self.resultado = None
            texto = t("ui.graf.erro", erro=motivo_guardado(erro).em(t))
        if self.riser is not None and tipo not in SEM_CASO and tipo not in self.equacoes:
            texto = juntar([self._caso_do_riser(), texto])
        dica_exata(self.situacao, texto)
        self.tela.redesenhar()

    def _sensibilidade(self, eixos) -> str:
        t = TradutorDuplo(self.t)   # os textos com as casas da tela e, junto, o exato (a dica)
        campo, saida = self.campo.currentData(), self.saida.currentData()
        grade = sensibilidade.grade(self.inicio.ler(), self.fim.ler(), self.n.value())
        self.pontos = sensibilidade.variar(self.caso, campo, grade)
        x_atual = sensibilidade.valor_atual(self.caso, campo)
        y_atual = getattr(self.resultado, saida)
        u = dict(SAIDAS)[saida]
        rotulo_y = f"{t('res.' + saida)} [{unidade(u, t)}]"
        grafico_sensibilidade.plotar(eixos, self.pontos, saida, x_atual, y_atual, self._rotulo_campo(campo),
                                     rotulo_y, t("ui.graf.curva_modelo"), t("ui.graf.ponto_operacao"))
        recusados = [p for p in self.pontos if p.resultado is None]
        sem_saida = [p for p in self.pontos if p.resultado is not None and p.saida(saida) is None]
        linhas = [t("ui.graf.ponto_texto", x=x_atual, y=y_atual)]
        if recusados:
            primeiro = recusados[0].erro
            linhas.append(t("ui.graf.recusados", n=len(recusados), total=len(self.pontos),
                            erro=t(primeiro.chave, **primeiro.params)))
        if sem_saida:
            linhas.append(t("ui.graf.sem_saida", n=len(sem_saida)))
        fora = [p for p in self.pontos if p.fora_de_faixa]
        if fora:
            linhas.append(t("ui.graf.fora_de_faixa", n=len(fora), total=len(self.pontos)))
        return juntar(linhas)

    def _vida(self, eixos) -> str:
        t = TradutorDuplo(self.t)   # os textos com as casas da tela e, junto, o exato (a dica)
        taxa = self.resultado.e_ly_mm_ano
        if taxa is None:
            return t("ui.graf.sem_taxa")
        e_adm = self.espessura.ler()
        anos = vida.vida_anos(e_adm, taxa)
        curva = vida.curva_perda(taxa, self.horizonte.ler())
        grafico_vida.plotar(eixos, curva, e_adm, anos, f"{t('ui.graf.tempo')} [{t('unidade.ano')}]",
                            f"{t('res.e_mm')} [mm]", t("ui.graf.perda"), t("ui.graf.limite"),
                            None if anos is None else t("ui.graf.vida"))
        linhas = [t("ui.graf.taxa_texto", taxa=taxa)]
        linhas.append(t("ui.graf.vida_infinita") if anos is None else t("ui.graf.vida_texto", anos=anos, e_adm=e_adm))
        if anos is not None and anos > curva[-1][0]:
            linhas.append(t("ui.graf.vida_alem", horizonte=curva[-1][0]))
        return juntar(linhas)

    def _f_alfa(self, eixos) -> str:
        t = TradutorDuplo(self.t)   # os textos com as casas da tela e, junto, o exato (a dica)
        c = self.caso.componente
        if c in SEM_F_ALFA:
            return t("ui.graf.f_nao_usa", componente=t("componente." + c))
        material = material_alvo.do_caso(self.caso)
        curva = sensibilidade.curva_f_alfa(material.ductilidade)
        alfa = sensibilidade.alfa_do_caso_graus(self.caso, self.resultado)
        f = self.resultado.intermediarios["F_alpha"].valor
        grafico_f_alfa.plotar(eixos, curva, alfa, f if alfa is not None else None,
                              f"{t('inter.alpha_graus')} [°]", t("inter.F_alpha"),
                              t("ui.graf.f_material", material=material.chave),
                              t("ui.graf.ponto_operacao"))
        if alfa is None:
            return t("ui.graf.f_conservador", f=f)
        return t("ui.graf.f_texto", alfa=alfa, f=f)

    # ---- a rota ---------------------------------------------------------------------------------
    def definir_rota(self, rota: ResultadoRota | None) -> None:
        """A rota calculada selecionada (None = nenhuma): o gráfico passa às barras por componente e desenha."""
        self.definir_caso(None, False)
        self.rota = rota
        self._selecionar("rota")
        if rota is not None:
            self.tipo.setCurrentIndex(self.tipo.findData("rota"))
            self.desenhar()
        else:
            dica_exata(self.situacao, self.t("ui.graf.sem_rota"))

    def _rota(self, eixos) -> str:
        t = TradutorDuplo(self.t)   # os textos com as casas da tela e, junto, o exato (a dica)
        if self.rota is None:
            return t("ui.graf.sem_rota")
        com_taxa = [c for c in self.rota.itens if c.resultado.e_ly_mm_ano is not None]
        self.barras = [(nome_item_rota(c.item, t), c.resultado.e_ly_mm_ano) for c in com_taxa]
        if not self.barras:
            return t("ui.graf.sem_taxa")
        valores = [v for _, v in self.barras]
        cores = escala.cores(dict(enumerate(valores)))
        pior = self.rota.pior
        indice = (next(i for i, c in enumerate(com_taxa) if c is pior)
                  if pior is not None and pior.resultado.e_ly_mm_ano > 0.0 else None)
        grafico_barras_rota.plotar(eixos, [n for n, _ in self.barras], valores, [cores[i] for i in range(len(valores))],
                                   indice, f"{t('res.e_ly_mm_ano')} [{unidade('mm/ano', t)}]")
        linhas = [t("ui.graf.rota_linha", item=nome, valor=valor) for nome, valor in self.barras]
        if indice is not None:
            linhas.insert(0, t("ui.rota.pior", item=self.barras[indice][0], valor=self.barras[indice][1]))
        else:
            linhas.insert(0, t("ui.rota.zero"))
        return juntar(linhas)

    # ---- o riser --------------------------------------------------------------------------------
    def definir_riser(self, riser: ResultadoRiser | None, parametros: dict[str, Any] | None = None) -> None:
        """O riser calculado selecionado (None = nenhum): o gráfico passa ao raio ao longo do riser (ou fica na
        perda, se ela já estava escolhida) e desenha. O MBR de projeto vem do caso da base (riser.caso_base.mbr).
        A sensibilidade, a vida e o F(α) usam o caso que governa (riser.caso_governante: o do ponto de maior perda
        com o raio do perfil, ou o da base com o MBR de projeto — a escolha do dono de 2026-12-19, BUGS.md §15); o
        texto abaixo do gráfico diz qual, na primeira linha."""
        # vindo de um riser CALCULADO (outro riser, ou o mesmo recalculado), o gráfico escolhido fica; vindo de outra
        # análise ou de um riser ainda sem conta, o riser abre no raio ao longo do riser (a perda, se já escolhida)
        vinha_de_riser = self.selecao == "riser" and self.riser is not None
        tipo_antes = self.tipo.currentData()   # antes de definir_caso trocar a lista da caixa
        self.definir_caso(riser.caso_governante if riser is not None else None, False, parametros)
        self.riser = riser
        self._selecionar("riser")
        if tipo_antes in POR_SELECAO["riser"]:
            self.tipo.setCurrentIndex(self.tipo.findData(tipo_antes))
        if riser is not None:
            if not (vinha_de_riser and tipo_antes in POR_SELECAO["riser"]) and \
                    tipo_antes not in ("riser_raio", "riser_perda"):
                self.tipo.setCurrentIndex(self.tipo.findData("riser_raio"))
            self.desenhar()
        else:
            dica_exata(self.situacao, self.t("ui.graf.sem_riser"))

    def _caso_do_riser(self) -> str:
        """A primeira linha da sensibilidade, da vida e do F(α) com o riser selecionado: de que caso é o gráfico."""
        g = self.riser.governante
        t = TradutorDuplo(self.t)
        if g is None:
            return t("ui.graf.riser.caso_mbr", mbr=self.riser.caso_base.mbr)
        return t("ui.graf.riser.caso_ponto", ponto=g.ponto.numero, s=g.ponto.s, r=g.ponto.r)

    def _riser_raio(self, eixos) -> str:
        t = TradutorDuplo(self.t)   # os textos com as casas da tela e, junto, o exato (a dica)
        if self.riser is None:
            return t("ui.graf.sem_riser")
        mbr = self.riser.caso_base.mbr
        pontos = self.riser.perfil.pontos
        menor = self.riser.perfil.menor_raio
        grafico_riser.plotar_raio(eixos, [p.s for p in pontos], [p.r for p in pontos], mbr,
                                  menor.s if menor else None, menor.r if menor else None,
                                  t("ui.graf.riser.s"), t("ui.graf.riser.r"), t("ui.graf.riser.mbr"))
        linhas = [t("ui.graf.riser.mbr_texto", mbr=mbr)]
        linhas.append(t("ui.graf.riser.r_min_texto", r=menor.r, s=menor.s, ponto=menor.numero) if menor
                      else t("ui.graf.riser.sem_raio"))
        return juntar(linhas)

    def _riser_perda(self, eixos) -> str:
        t = TradutorDuplo(self.t)   # os textos com as casas da tela e, junto, o exato (a dica)
        if self.riser is None:
            return t("ui.graf.sem_riser")
        rotulo_y = f"{t('res.e_ly_mm_ano')} [{unidade('mm/ano', t)}]"
        if not self.riser.pontos:  # o MBR de projeto: uma conta só, a mesma em todo o riser
            taxa = self.riser.base.e_ly_mm_ano
            if taxa is None:
                return t("ui.graf.sem_taxa")
            pontos = self.riser.perfil.pontos
            grafico_riser.plotar_perda(eixos, [pontos[0].s, pontos[-1].s], [taxa, taxa], None, None,
                                       t("ui.graf.riser.s"), rotulo_y)
            return t("ui.graf.riser.perda_mbr", taxa=taxa)
        com_taxa = [c for c in self.riser.pontos if c.resultado.e_ly_mm_ano is not None]
        if not com_taxa:
            return t("ui.graf.sem_taxa")
        gov = self.riser.governante
        grafico_riser.plotar_perda(eixos, [c.ponto.s for c in com_taxa], [c.resultado.e_ly_mm_ano for c in com_taxa],
                                   gov.ponto.s, gov.resultado.e_ly_mm_ano, t("ui.graf.riser.s"), rotulo_y)
        return t("ui.graf.riser.perda_texto", taxa=gov.resultado.e_ly_mm_ano, ponto=gov.ponto.numero, s=gov.ponto.s,
                 r=gov.ponto.r)

    # ---- a abertura mínima de choke -------------------------------------------------------------
    def definir_choke(self, entradas: dict | None, resultado: Abertura | None) -> None:
        """A abertura de choke selecionada: `entradas` as guardadas na análise (None quando ela as recusa) e o
        resultado do cálculo (None sem conta). A lista passa aos dois gráficos do choke e à validação (POR_SELECAO);
        vindo de outro choke, o gráfico escolhido fica; vindo de outra análise, abre na abertura contra V_c. Com a
        conta, desenha; sem ela, o texto pede o cálculo."""
        vinha_de_choke = self.selecao == "choke"
        tipo_antes = self.tipo.currentData()   # antes de definir_caso trocar a lista da caixa
        self.definir_caso(None, False)
        self.choke = (entradas, resultado)
        self._selecionar("choke")
        escolhido = tipo_antes if vinha_de_choke and tipo_antes in POR_SELECAO["choke"] else "choke_abertura"
        self.tipo.setCurrentIndex(self.tipo.findData(escolhido))
        if self._choke_calculado():
            self.desenhar()
        else:
            dica_exata(self.situacao, self.t("ui.graf.sem_choke"))

    def definir_sem_grafico(self, tipo: str) -> None:
        """Uma análise de um tipo sem gráfico próprio (`tipo`: o nome dela na tela): a lista fica só com a validação,
        que não depende da análise, e o texto diz que este tipo não tem gráfico."""
        self.definir_caso(None, False)
        self.nome_tipo = tipo
        self._selecionar("sem_grafico")
        dica_exata(self.situacao, self.t("ui.graf.sem_grafico_tipo", tipo=tipo))

    # ---- as análises de um gráfico só (GRAFICOS_ANALISE) ----------------------------------------
    def definir_analise(self, tipo: str, nome_tipo: str, resultado: Any) -> None:
        """Uma análise de GRAFICOS_ANALISE selecionada: `tipo` o dela, `nome_tipo` o nome dele na tela, `resultado` o
        do cálculo (None sem conta). A lista passa ao gráfico dela e à validação; vindo de outra do mesmo tipo, o
        gráfico escolhido fica; senão, abre no dela. Com a conta, desenha; sem ela, o texto pede o cálculo."""
        vinha_do_tipo = self.selecao == tipo
        tipo_antes = self.tipo.currentData()   # antes de definir_caso trocar a lista da caixa
        self.definir_caso(None, False)
        self.analise = resultado
        self.nome_tipo = nome_tipo
        self._selecionar(tipo)
        escolhido = tipo_antes if vinha_do_tipo and tipo_antes in POR_SELECAO[tipo] else GRAFICOS_ANALISE[tipo][0]
        self.tipo.setCurrentIndex(self.tipo.findData(escolhido))
        if resultado is not None:
            self.desenhar()
        else:
            dica_exata(self.situacao, self._texto_sem_caso())

    def _analise(self, eixos) -> str:
        if self.analise is None:
            return self._texto_sem_caso()
        return GRAFICOS_ANALISE[self.selecao][1](eixos, self.analise, TradutorDuplo(self.t))

    def _choke_abertura(self, eixos) -> str:
        t = TradutorDuplo(self.t)   # os textos com as casas da tela e, junto, o exato (a dica)
        if not self._choke_calculado():
            return t("ui.graf.sem_choke")
        res = self.choke[1]
        degraus = choke_graficos.degraus(res.carga_g_s)
        grafico_choke.plotar_abertura(eixos, degraus, res.v_c, res.abertura, f"{t('ui.graf.choke.v_c')} [m/s]",
                                      t("ui.graf.choke.abertura"), t("ui.graf.choke.faixa"),
                                      t("ui.graf.choke.minima"), t("ui.graf.ponto_operacao"),
                                      t("ui.graf.choke.fora_legenda"))
        linhas = [t("ui.graf.choke.ponto", v_c=res.v_c, carga=res.carga_g_s)]
        linhas.append(t("ui.chk.faixa", abertura=res.abertura) if res.abertura is not None else t("ui.chk.fora"))
        linhas += [t("ui.graf.choke.degraus_nota", maximo=degraus[-1].v_fim), t("ui.graf.choke.exemplo")]
        return juntar(linhas)

    def _choke_vc(self, eixos) -> str:
        t = TradutorDuplo(self.t)   # os textos com as casas da tela e, junto, o exato (a dica)
        if not self._choke_calculado():
            return t("ui.graf.sem_choke")
        entradas, res = self.choke
        p1, rho1, rho2 = entradas["p1_bara"], entradas["rho1_m"], entradas["rho2_m"]
        dp = choke_graficos.queda_bar(p1, entradas["p2_bara"])
        curva = choke_graficos.curva_vc(p1, rho1, rho2)
        fronteiras = choke_graficos.quedas_nas_fronteiras(rho1, rho2)
        grafico_choke.plotar_vc(eixos, curva, fronteiras, dp, res.v_c, f"{t('ui.graf.choke.queda')} [bar]",
                                f"{t('ui.graf.choke.v_c')} [m/s]", t("ui.graf.choke.curva"),
                                t("ui.graf.choke.fronteiras"), t("ui.graf.ponto_operacao"))
        linhas = [t("ui.graf.choke.ponto_queda", dp=dp, v_c=res.v_c)]
        for v, queda in fronteiras:
            chave = "ui.graf.choke.cruza" if queda <= p1 else "ui.graf.choke.nao_cruza"
            linhas.append(t(chave, v=v, dp=queda, p1=p1))
        linhas.append(t("ui.graf.choke.curva_nota", rho1=rho1, rho2=rho2, p1=p1))
        return juntar(linhas)

    # ---- o escoamento do CFD ---------------------------------------------------------------------
    def definir_cfd(self, dados: DadosDoEscoamento | None, sem: str = "ui.graf.cfd.sem_escoamento",
                    erosao: DadosDaErosao | None = None, no_tempo: DadosNoTempo | None = None, choke: bool = False,
                    equacoes: tuple[Conferida, ...] = (), recuo: DadosDoRecuo | None = None) -> None:
        """A análise de CFD selecionada: `dados` do escoamento dela, o que está no disco ou o que o solver está fazendo; sem eles, `sem` é
        a chave do texto que diz por quê; `erosao`: a calculada nele; `no_tempo`: o escoamento dela no tempo; `choke`: se o corte
        tem um; `equacoes`: as que o usuário escreveu para ela; `recuo`: a conta da parede que recua. Vindo de outra de CFD, o gráfico
        escolhido fica, quando a lista dela o tem; senão, abre nos resíduos."""
        vinha_de_cfd = self.selecao in (CFD, CFD_CHOKE)
        tipo_antes = self.tipo.currentData()   # antes de definir_caso trocar a lista da caixa
        self.definir_caso(None, False)
        self.cfd, self.sem_cfd, self.erosao, self.no_tempo, self.recuo = dados, sem, erosao, no_tempo, recuo
        self.equacoes = grafico_equacao.graficos_de(equacoes)
        self._selecionar(CFD_CHOKE if choke else CFD)
        escolhido = tipo_antes if vinha_de_cfd and self.tipo.findData(tipo_antes) >= 0 else grafico_cfd.RESIDUOS
        self.tipo.setCurrentIndex(self.tipo.findData(escolhido))
        if dados is None:
            dica_exata(self.situacao, self._texto_sem_caso())
        else:
            self.desenhar()

    def atualizar_cfd(self, dados: DadosDoEscoamento) -> None:
        """O solver andou: o gráfico à vista se refaz, menos com o zoom ou o mover ligado."""
        if self.selecao not in (CFD, CFD_CHOKE):
            return
        self.cfd = dados
        if self._a_vista(grafico_cfd.RESIDUOS, grafico_cfd.MONITORES, grafico_equacao.ITERACOES):
            self.desenhar()

    def atualizar_cfd_no_tempo(self, dados: DadosNoTempo | None) -> None:
        """O mesmo, com o solver a andar no tempo."""
        if self.selecao not in (CFD, CFD_CHOKE) or dados is None:
            return
        self.no_tempo = dados
        if self._a_vista(grafico_tempo.NO_TEMPO, grafico_equacao.TEMPO):
            self.desenhar()

    def _a_vista(self, *graficos: str) -> bool:
        """Se um deles é o que se vê, e o usuário não o está a mexer."""
        tipo = self.tipo.currentData()
        return self.equacoes.get(tipo, (tipo,))[0] in graficos and self.isVisible() and not self.tela.mexendo()

    def escolher(self, chave: str) -> bool:
        """Desenha o gráfico `chave` da lista à vista; False quando ela não o tem."""
        i = self.tipo.findData(chave)
        if i >= 0:
            self.tipo.setCurrentIndex(i)
            self.desenhar()
        return i >= 0

    def _equacao(self, eixo, chave: str) -> str:
        t = TradutorDuplo(self.t)
        tipo, e = self.equacoes[chave]
        dados = self.cfd if tipo == grafico_equacao.ITERACOES else self.no_tempo
        if dados is None:
            eixo.set_axis_off()
            return self._texto_sem_caso() if tipo == grafico_equacao.ITERACOES else t("ui.graf.cfd.sem_tempo")
        return (grafico_equacao.das_iteracoes if tipo == grafico_equacao.ITERACOES else grafico_equacao.do_tempo)(eixo, e, dados, t)

    def _no_tempo(self, eixos) -> str:
        t = TradutorDuplo(self.t)
        if self.no_tempo is not None:
            return grafico_tempo.monitores(eixos, self.no_tempo, t)
        for eixo in eixos:
            eixo.set_axis_off()
        return t("ui.graf.cfd.sem_tempo")

    def _cfd(self, eixos, tipo: str) -> str:
        t = TradutorDuplo(self.t)   # os textos com as casas da tela e, junto, o exato (a dica)
        if self.cfd is None:
            return self._texto_sem_caso()
        if tipo == grafico_cfd.RESIDUOS:
            return grafico_cfd.residuos(eixos, self.cfd.caso, self.cfd.historico(), t)
        if tipo == grafico_cfd.MONITORES:
            return grafico_cfd.monitores(eixos, self.cfd.caso, self.cfd.rho, self.cfd.historico(), t)
        if self.cfd.ao_longo is None:
            return t("ui.graf.cfd.sem_resultado")
        return grafico_cfd.ao_longo(eixos, self.cfd.ao_longo(), self.cfd.alvo, t)

    def _erosao(self, eixos, tipo: str) -> str:
        t = TradutorDuplo(self.t)
        if self.erosao is None:
            eixos.set_axis_off()
            return t("ui.graf.cfd.sem_erosao")
        return {grafico_erosao.AO_LONGO: grafico_erosao.ao_longo, grafico_erosao.PARTICULAS: grafico_erosao.particulas,
                grafico_erosao.MALHA: grafico_erosao.malha, grafico_partes.PARTES: grafico_partes.por_parte}[tipo](eixos, self.erosao, t)

    def _recuo(self, eixos, tipo: str) -> str:
        t = TradutorDuplo(self.t)
        if self.recuo is None:
            eixos.set_axis_off()
            return t("ui.graf.cfd.sem_recuo")
        return (grafico_recuo.no_tempo if tipo == grafico_recuo.NO_TEMPO else grafico_recuo.ao_longo)(eixos, self.recuo, t)

    def ensaio(self, ponto: validacao.PontoValidacao) -> str:
        """O nome do ensaio na tela (sem o número da tabela da referência: regra 8)."""
        if ponto.grupo == "E-4":
            return self.t("ui.val.ensaio.E_4", caso=int(ponto.nome.split("_")[1]))
        return self.t("ui.val.ensaio." + ponto.nome.replace("-", "_"))

    def _validacao(self, eixos) -> str:
        t = TradutorDuplo(self.t)   # os textos com as casas da tela e, junto, o exato (a dica)
        self.validacao = validacao.pontos()
        u = "[mm/ton]"
        grafico_validacao.plotar(eixos, self.validacao, f"{t('ui.graf.val.eixo_x')} {u}",
                                 f"{t('ui.graf.val.eixo_y')} {u}", t("ui.graf.val.programa"),
                                 t("ui.graf.val.impresso"), t("ui.graf.val.igual"), t("ui.graf.val.fator"))
        razoes = [p.razao for p in self.validacao]
        dentro = sum(p.dentro for p in self.validacao)
        linhas = [t("ui.graf.val.resumo", dentro=dentro, total=len(self.validacao), minimo=min(razoes),
                    maximo=max(razoes))]
        for p in self.validacao:
            linha = t("ui.graf.val.linha", ensaio=self.ensaio(p), programa=p.programa, medido=p.medido,
                      razao=p.razao, impresso=p.impresso)
            linhas.append(linha if p.dentro else juntar([linha, t("ui.graf.val.fora")], " "))
        linhas.append(t("ui.graf.val.nota"))
        return juntar(linhas)
