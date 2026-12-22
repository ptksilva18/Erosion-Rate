"""A janela da PREPARAÇÃO DO CFD (Tools → New CFD setup analysis…): a análise base (uma rota, um riser ou um componente), o
ponto quente que se vai simular e os comprimentos do corte (core/cfd/dominio.py). As regras em gui/dialogs/analise.py.

A lista dos pontos quentes sai da conta da base: com a base não calculada, ela só tem «o de maior perda» e o ponto já
guardado, e o Calcular (que calcula a base antes) a preenche. Um ponto guardado que a base não tem mais continua na lista,
marcado: a conta diz o motivo, e outro ponto não toma o lugar dele em silêncio."""
from __future__ import annotations

from typing import Any

from PyQt6.QtWidgets import QCheckBox, QVBoxLayout, QWidget

from core import analises as an
from core.cfd import caso_cfd, dominio
from core.cfd.alvo import L_ALVO_RETO_D, MENOR_RAIO, PAREDES, PontoQuente
from core.cfd.caso_cfd import CasoCFD, Identidade
from core.cfd.comprimentos import L_JUSANTE_D
from core.cfd.tracado import SENTIDOS
from core.dnv.avisos import ErroEntrada
from core.geometria.rota import NO
from gui.dialogs.analise import NUMERO_MAIS_LARGO, JanelaAnalise
from gui.tipos import linhas_cfd
from gui.tipos.linhas_cfd import MAXIMO_NA_LISTA
from gui.widgets.accessible_window import alinhar_formularios, rotulo_longo
from gui.widgets.caixa_numerica import CaixaNumerica
from gui.widgets.formatacao import texto_motivo
from idiomas import Tradutor

MAXIMO_D = 1.0e4
CASAS = 3
# (o campo, o rótulo, o valor mostrado enquanto não é informado)
OPCIONAIS = (("l_montante_d", "ui.cfd.l_montante", caso_cfd.L_RECICLO_D), ("l_jusante_d", "ui.cfd.l_jusante", L_JUSANTE_D),
             ("l_alvo_d", "ui.cfd.l_alvo", L_ALVO_RETO_D))


class JanelaCFD(JanelaAnalise):
    TIPO = an.TIPO_CFD
    TITULO = "ui.cfd.titulo"
    NOTA_BASE = "ui.cfd.nota_base"
    SEM_BASE = "ui.cfd.sem_base"
    GRUPO_BASE, ROTULO_BASE = "ui.cfd.grupo.base", "ui.cfd.base"
    LINHAS_RESUMO = 7
    FRACAO_INICIAL = (0.4, 0.85)    # os campos da deflexão e do sentido aparecem conforme a base
    PROPORCAO_MAXIMA = (4, 5)

    def _montar(self) -> None:
        self.opcoes: list[Identidade | None] = [None]    # o que cada linha da lista de alvos escolhe
        self.registro: list[PontoQuente] = []
        self.adicionar_aba(self._pagina_alvo(), self.t("ui.cfd.aba.alvo"))
        self.adicionar_aba(self._pagina_comprimentos(), self.t("ui.cfd.aba.comprimentos"))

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
        self.marcas: dict[str, QCheckBox] = {}
        self.caixas: dict[str, CaixaNumerica] = {}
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
        marca = QCheckBox(self.t("ui.ero.informado"))
        marca.toggled.connect(caixa.setEnabled)
        caixa.setEnabled(False)
        linha = caixa.parentWidget().layout()
        linha.insertWidget(linha.count() - 1, marca)   # antes da folga do fim
        self.marcas[nome], self.caixas[nome] = marca, caixa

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
        self._listar(escolhido)

    def _pontos_da_base(self) -> tuple[list[PontoQuente], str]:
        """O registro da base calculada e o que dizer embaixo da lista."""
        calculo = self.calculo_da_base(self.base_id()) if self.calculo_da_base is not None else None
        if calculo is None:
            return [], self.t("ui.cfd.lista.sem_conta")
        try:
            pontos = dominio.pontos_quentes(CasoCFD(), calculo.objeto, calculo.resultado)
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
                    "sentido": self.sentido.currentData()}
        for nome, marca in self.marcas.items():
            entradas[nome] = self.valor(self.caixas[nome]) if marca.isChecked() else None
        return entradas

    def calcular(self) -> None:
        super().calcular()
        self._listar(self.alvo_escolhido())   # a base pode ter sido calculada agora

    def linhas_resumo(self, resultado: dominio.ResultadoCFD, t: Tradutor) -> list[tuple[str, float | str]]:
        return linhas_cfd.resumo(resultado, t)

    def medidas_do_resumo(self) -> tuple[list[str], list[str]]:
        t = self.t
        nomes = [t("ui.cfd.res." + c) for c in ("alvo", "motivo", "parede", "montante", "l_alvo", "jusante", "total")]
        return nomes, [NUMERO_MAIS_LARGO, *(t("ui.cfd.parede." + p) for p in sorted(set(PAREDES.values())))]
