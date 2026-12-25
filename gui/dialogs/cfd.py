"""A janela da PREPARAÇÃO DO CFD (Tools → New CFD setup analysis…): a análise base (uma rota, um riser ou um componente), o
ponto quente que se vai simular, com as medidas que só a análise de CFD usa (as da haste de uma sonda em
gui/dialogs/cfd_sonda.py; as de um choke e as da carcaça de um duto flexível, cada uma na sua página, em
gui/dialogs/cfd_choke.py e cfd_carcaca.py), os comprimentos do corte
(core/cfd/dominio.py), a malha (gui/dialogs/cfd_malha.py), o escoamento (gui/dialogs/cfd_escoamento.py e, no tempo,
cfd_tempo.py), a areia (gui/dialogs/cfd_areia.py) e a parede que recua com a erosão dela (gui/dialogs/cfd_recuo.py). As regras
em gui/dialogs/analise.py.

A lista dos pontos quentes sai da conta da base: com a base não calculada, ela só tem «o de maior perda» e o ponto já
guardado, e o Calcular (que calcula a base antes) a preenche. Um ponto guardado que a base não tem mais continua na lista,
marcado: a conta diz o motivo, e outro ponto não toma o lugar dele em silêncio."""
from __future__ import annotations

from typing import Any

from PyQt6.QtWidgets import QCheckBox, QVBoxLayout, QWidget

from core import analises as an
from core.cfd import caso_areia, caso_carcaca, caso_cfd, caso_choke, caso_escoamento, caso_malha, caso_recuo, caso_tempo, dominio
from core.cfd.alvo import L_ALVO_RETO_D, MENOR_RAIO, PAREDES, PontoQuente
from core.cfd.caso_cfd import CasoCFD, Identidade
from core.cfd.comprimentos import L_JUSANTE_D
from core.cfd.tracado import SENTIDOS
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from core.dnv.componentes.solda import ALFA_PADRAO_GRAUS
from core.geometria.rota import NO
from gui.dialogs.analise import NUMERO_MAIS_LARGO, JanelaAnalise
from gui.dialogs.cfd_areia import PaginasDaAreia
from gui.dialogs.cfd_carcaca import PaginaDaCarcaca
from gui.dialogs.cfd_choke import PaginaDoChoke
from gui.dialogs.cfd_escoamento import PaginasDoEscoamento
from gui.dialogs.cfd_malha import PaginasDaMalha
from gui.dialogs.cfd_recuo import PaginaDoRecuo
from gui.dialogs.cfd_sonda import CamposDaSonda
from gui.dialogs.cfd_tempo import PaginaNoTempo
from gui.tipos import linhas_cfd
from gui.tipos.linhas_cfd import MAXIMO_NA_LISTA
from gui.widgets.accessible_window import alinhar_formularios, rotulo_longo
from gui.widgets.caixa_numerica import CaixaNumerica
from gui.widgets.campos_erosao import CAMPOS
from gui.widgets.formatacao import texto_motivo
from idiomas import Tradutor

MAXIMO_D = 1.0e4
CASAS = 3
# (o campo, o rótulo, o valor mostrado enquanto não é informado)
OPCIONAIS = (("l_montante_d", "ui.cfd.l_montante", caso_cfd.L_RECICLO_D), ("l_jusante_d", "ui.cfd.l_jusante", L_JUSANTE_D),
             ("l_alvo_d", "ui.cfd.l_alvo", L_ALVO_RETO_D))


class JanelaCFD(CamposDaSonda, PaginaDoChoke, PaginaDaCarcaca, PaginasDaMalha, PaginasDoEscoamento, PaginaNoTempo, PaginasDaAreia, PaginaDoRecuo,
                JanelaAnalise):
    TIPO = an.TIPO_CFD
    TITULO = "ui.cfd.titulo"
    NOTA_BASE = "ui.cfd.nota_base"
    SEM_BASE = "ui.cfd.sem_base"
    GRUPO_BASE, ROTULO_BASE = "ui.cfd.grupo.base", "ui.cfd.base"
    LINHAS_RESUMO = 7
    FRACAO_INICIAL = (0.4, 0.85)    # os campos do que a base não diz aparecem conforme ela
    PROPORCAO_MAXIMA = (4, 5)

    def _montar(self) -> None:
        self.opcoes: list[Identidade | None] = [None]    # o que cada linha da lista de alvos escolhe
        self.registro: list[PontoQuente] = []
        self.marcas: dict[str, QCheckBox] = {}           # os campos que só valem com a marca «informado»
        self.caixas: dict[str, CaixaNumerica] = {}
        self.adicionar_aba(self._pagina_alvo(), self.t("ui.cfd.aba.alvo"))
        self.pagina_choke = self.adicionar_aba(self._pagina_choke(), self.t("ui.cfd.aba.choke"))
        self.pagina_carcaca = self.adicionar_aba(self._pagina_carcaca(), self.t("ui.cfd.aba.carcaca"))
        self.adicionar_aba(self._pagina_comprimentos(), self.t("ui.cfd.aba.comprimentos"))
        self.adicionar_aba(self._pagina_malha(), self.t("ui.cfd.aba.malha"))
        self.adicionar_aba(self._pagina_geracao(), self.t("ui.cfd.aba.gerar"))
        self.adicionar_aba(self._pagina_escoamento(), self.t("ui.cfd.aba.escoamento"))
        self.adicionar_aba(self._pagina_simulacao(), self.t("ui.cfd.aba.simular"))
        self.adicionar_aba(self._pagina_tempo(), self.t("ui.cfd.aba.tempo"))
        self.adicionar_aba(self._pagina_areia(), self.t("ui.cfd.aba.areia"))
        self.adicionar_aba(self._pagina_erosao(), self.t("ui.cfd.aba.erosao"))
        self.adicionar_aba(self._pagina_recuo(), self.t("ui.cfd.aba.recuo"))
        self.abas.currentChanged.connect(lambda _i: self.atualizar_paginas())

    def atualizar_paginas(self) -> None:
        """A página da geração, a da simulação, a do tempo, a da erosão ou a da parede que recua, a que estiver à vista, com o que há agora no disco e no
        trabalho de fundo."""
        self.atualizar_geracao()
        self.atualizar_simulacao()
        self.atualizar_no_tempo()
        self.atualizar_erosao()
        self.atualizar_recuo()

    def _pagina_alvo(self) -> QWidget:
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        self.montar_base(coluna)
        self.form_alvo = self.nova_moldura("ui.cfd.grupo.alvo", coluna)
        self.lista = self.nova_escolha(self.form_alvo, "ui.cfd.alvo", [])
        self.lista.addItems(self._nomes_mais_largos())   # o lugar da lista não muda quando ela se enche (a regra D)
        self.lista.parentWidget().setMinimumWidth(self.lista.sizeHint().width())
        self.lista.clear()
        self.situacao_lista = rotulo_longo(self.t("ui.cfd.lista.sem_conta"))
        self.form_alvo.addRow(self.situacao_lista)
        self.deflexao = self.novo_numero(self.form_alvo, "ui.cfd.deflexao", "°", CASAS, 0.001, 180.0)
        self.sentido = self.nova_escolha(self.form_alvo, "ui.cfd.sentido", [(s, "ui.cfd.sentido." + s) for s in SENTIDOS])
        self.perna = self.novo_numero(self.form_alvo, "ui.cfd.perna_cega", "D", CASAS, caso_cfd.PERNA_CEGA_MINIMA,
                                      caso_cfd.PERNA_CEGA_MAXIMA)
        campo = CAMPOS["h_solda"]
        h = self.novo_numero(self.form_alvo, "ui.cfd.h_cordao", campo.unidade, campo.decimais, campo.minimo, campo.maximo)
        alfa = self.novo_numero(self.form_alvo, "ui.cfd.alfa_cordao", "°", CASAS, 0.001, 90.0)
        for nome, caixa in (("h_cordao", h), ("alfa_cordao", alfa)):
            self.marcas[nome], self.caixas[nome] = self._com_marca(caixa), caixa
            self.marcas[nome].toggled.connect(lambda _ligada: self._cordao_da_base())
        self.nota_cordao = rotulo_longo(self.t("ui.cfd.nota_cordao"))
        self.form_alvo.addRow(self.nota_cordao)
        self._campos_da_sonda(self.form_alvo)
        alinhar_formularios(*self.formularios)
        self.montar_conta(coluna)
        return pagina

    def _nomes_mais_largos(self) -> list[str]:
        nomes = [self.t("ui.cfd.alvo_automatico")]
        for componente in PAREDES:
            lugar = linhas_cfd.nome_do_lugar(Identidade(NO, 999, componente), self.t)
            nomes += [f"#999 · {lugar}", self.t("ui.cfd.alvo_ausente", nome=lugar)]
        return nomes

    def _pagina_comprimentos(self) -> QWidget:
        t = self.t
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        antes = len(self.formularios)
        form = self.nova_moldura("ui.cfd.grupo.montante", coluna)
        self.l_reciclo = self.novo_numero(form, "ui.cfd.l_reciclo", "D", CASAS, 0.001, MAXIMO_D)
        self.n_tempos = self.novo_numero(form, "ui.cfd.n_tempos", "", CASAS, 0.001, 100.0)
        self._opcional(form, *OPCIONAIS[0])
        form.addRow(rotulo_longo(t("ui.cfd.nota_montante")))
        form = self.nova_moldura("ui.cfd.grupo.jusante", coluna)
        self._opcional(form, *OPCIONAIS[1])
        form.addRow(rotulo_longo(t("ui.cfd.nota_jusante")))
        form = self.nova_moldura("ui.cfd.grupo.regiao", coluna)
        self._opcional(form, *OPCIONAIS[2])
        form.addRow(rotulo_longo(t("ui.cfd.nota_regiao")))
        alinhar_formularios(*self.formularios[antes:])
        coluna.addWidget(rotulo_longo(t("ui.ero.nota_precisao")))
        coluna.addStretch(1)
        return pagina

    def _opcional(self, form, nome: str, rotulo: str, inicial: float) -> None:
        """Um comprimento que só vale com a marca «informado»; sem ela, o programa o calcula."""
        caixa = self.novo_numero(form, rotulo, "D", CASAS, 0.001, MAXIMO_D)
        caixa.setValue(inicial)
        self.marcas[nome], self.caixas[nome] = self._com_marca(caixa), caixa

    # ---- a base ----------------------------------------------------------------------------------------------
    def ao_ligar(self) -> None:
        self._mostrar_base(self.alvo_escolhido())
        self.base.currentIndexChanged.connect(lambda _i: self._outra_base())

    def _outra_base(self) -> None:
        """O usuário trocou a base: o ponto escolhido fica se a nova também o tem; senão, volta ao de maior perda."""
        escolhido = self.alvo_escolhido()
        pontos, _texto = self._pontos_da_base()
        self._mostrar_base(escolhido if any(p.identidade == escolhido for p in pontos) else None)

    def _mostrar_base(self, escolhido: Identidade | None) -> None:
        """Os campos que a base usa e a lista dos pontos quentes dela."""
        base = self.analise_da_base(self.base_id()) if self.analise_da_base is not None else None
        self.form_alvo.setRowVisible(self.deflexao.parentWidget(), linhas_cfd.usa_deflexao(base))
        self.form_alvo.setRowVisible(self.sentido.parentWidget(), linhas_cfd.usa_sentido(base))
        self.form_alvo.setRowVisible(self.perna.parentWidget(), linhas_cfd.usa_perna(base))
        for campo in (self.caixas["h_cordao"].parentWidget(), self.caixas["alfa_cordao"].parentWidget(), self.nota_cordao):
            self.form_alvo.setRowVisible(campo, linhas_cfd.usa_cordao(base))
        self._mostrar_sonda(base)
        self._mostrar_choke(base)
        self._mostrar_carcaca(base)
        self.form_posicao.setRowVisible(self.posicao.parentWidget(), linhas_cfd.usa_posicao(base))
        self._cordao_da_base()
        self._listar(escolhido)

    def _caso_da_base(self) -> Caso | None:
        """O da análise de erosão de baixo; None sem ela, ou com entradas que ela não lê."""
        base = self.analise_da_base(self.base_id()) if self.analise_da_base is not None else None
        while base is not None and base.tipo != an.TIPO_EROSAO:
            base = self.analise_da_base(base.depende_de[0]) if len(base.depende_de) == 1 else None
        return None if base is None or an.erro_das_entradas(base) is not None else Caso.de_dict(base.entradas)

    def _cordao_da_base(self) -> None:
        """As medidas do cordão sem a marca «informado»: as da análise de erosão de baixo, à vista na caixa desligada."""
        caso = self._caso_da_base()
        if caso is None:
            return
        for nome, valor in (("h_cordao", caso.h_solda),
                            ("alfa_cordao", ALFA_PADRAO_GRAUS if caso.alfa_solda is None else caso.alfa_solda)):
            if not self.marcas[nome].isChecked():
                self.caixas[nome].setValue(valor)

    def _pontos_da_base(self) -> tuple[list[PontoQuente], str]:
        """O registro da base calculada e o que dizer embaixo da lista."""
        calculo = self.calculo_da_base(self.base_id()) if self.calculo_da_base is not None else None
        if calculo is None:
            return [], self.t("ui.cfd.lista.sem_conta")
        try:
            pontos = dominio.pontos_quentes(CasoCFD(choke=caso_choke.validar(self._ler_choke())), calculo.objeto, calculo.resultado)
        except ErroEntrada as erro:
            return [], texto_motivo(erro, self.t)
        texto = self.t("ui.cfd.lista.ordem_raio" if pontos[0].motivo == MENOR_RAIO else "ui.cfd.lista.ordem",
                       n=len(pontos))
        if len(pontos) > MAXIMO_NA_LISTA:
            texto += " " + self.t("ui.cfd.lista.cortada", n=MAXIMO_NA_LISTA, total=len(pontos))
        return pontos, texto

    def _listar(self, escolhido: Identidade | None) -> None:
        t = self.t
        self.registro, texto = self._pontos_da_base()
        mostrados = self.registro[:MAXIMO_NA_LISTA]
        mostrados += [p for p in self.registro[MAXIMO_NA_LISTA:] if p.identidade == escolhido]
        self.opcoes = [None, *(p.identidade for p in mostrados)]
        nomes = [t("ui.cfd.alvo_automatico"), *(linhas_cfd.nome_do_ponto(p, t) for p in mostrados)]
        if escolhido not in self.opcoes:
            self.opcoes.append(escolhido)
            nome = linhas_cfd.nome_do_lugar(escolhido, t)
            nomes.append(t("ui.cfd.alvo_ausente", nome=nome) if self.registro else nome)
        self.lista.blockSignals(True)
        self.lista.clear()
        self.lista.addItems(nomes)
        self.lista.setCurrentIndex(self.opcoes.index(escolhido))
        self.lista.blockSignals(False)
        self.situacao_lista.setText(texto)

    def alvo_escolhido(self) -> Identidade | None:
        indice = self.lista.currentIndex()
        return self.opcoes[indice] if 0 <= indice < len(self.opcoes) else None

    # ---- a tela ↔ a análise ------------------------------------------------------------------------------------
    def iniciais(self) -> dict[str, Any]:
        return CasoCFD().para_dict()

    def preencher(self, entradas: dict[str, Any]) -> None:
        entradas = caso_cfd.validar(entradas).para_dict()   # um projeto de uma etapa anterior não tem todas: as iniciais
        self._preencher_malha(caso_malha.validar(entradas["malha"]))
        self._preencher_escoamento(caso_escoamento.validar(entradas["escoamento"]))
        self._preencher_tempo(caso_tempo.validar(entradas["tempo"]))
        self._preencher_areia(caso_areia.validar(entradas["areia"]))
        self._preencher_recuo(caso_recuo.validar(entradas["recuo"]))
        self._preencher_sonda(entradas)
        self._preencher_choke(caso_choke.validar(entradas["choke"]))
        self._preencher_carcaca(caso_carcaca.validar(entradas["carcaca"]))
        self.perna.setValue(entradas["perna_cega_d"])
        self.n_tempos.setValue(entradas["n_tempos"])
        self.l_reciclo.setValue(entradas["l_reciclo_d"])
        self.deflexao.setValue(entradas["deflexao"])
        self.escolher(self.sentido, entradas["sentido"])
        for nome, marca in self.marcas.items():
            marca.setChecked(entradas[nome] is not None)
            if entradas[nome] is not None:
                self.caixas[nome].setValue(entradas[nome])
        alvo = entradas["alvo"]
        self._listar(None if alvo is None else Identidade(alvo["tipo"], alvo["inicio"], alvo["componente"]))

    def ler(self) -> dict[str, Any]:
        alvo = self.alvo_escolhido()
        entradas = {"alvo": None if alvo is None else alvo.para_dict(), "n_tempos": self.valor(self.n_tempos),
                    "l_reciclo_d": self.valor(self.l_reciclo), "deflexao": self.valor(self.deflexao),
                    "sentido": self.sentido.currentData(), "perna_cega_d": self.valor(self.perna), "malha": self._ler_malha(),
                    "escoamento": self._ler_escoamento(), "tempo": self._ler_tempo(), "areia": self._ler_areia(), "recuo": self._ler_recuo(),
                    "choke": self._ler_choke(), "carcaca": self._ler_carcaca(),
                    **self._ler_sonda()}
        for nome, marca in self.marcas.items():
            entradas[nome] = self.valor(self.caixas[nome]) if marca.isChecked() else None
        return entradas

    def calcular(self) -> None:
        super().calcular()
        self._listar(self.alvo_escolhido())   # a base pode ter sido calculada agora
        self._mostrar_prevista()
        self._mostrar_fluido()
        self.atualizar_paginas()

    def linhas_resumo(self, resultado: dominio.ResultadoCFD, t: Tradutor) -> list[tuple[str, float | str]]:
        return linhas_cfd.resumo(resultado, t)

    def medidas_do_resumo(self) -> tuple[list[str], list[str]]:
        t = self.t
        nomes = [t("ui.cfd.res." + c) for c in ("alvo", "motivo", "parede", "montante", "l_alvo", "jusante", "total")]
        return nomes, [NUMERO_MAIS_LARGO, *(t("ui.cfd.parede." + p) for p in sorted(set(PAREDES.values())))]
