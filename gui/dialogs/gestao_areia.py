"""A janela da GESTÃO DE AREIA (Tools → New sand management analysis…): a análise de erosão que dá o componente e a areia de
hoje (a base), a erosão aceitável, a capacidade de tratar a areia, o nível de risco e as salvaguardas
(core/dnv/gestao_areia.py). Duas abas: a areia aceitável, com o Calcular e o resumo; o risco e as salvaguardas. As regras
em gui/dialogs/analise.py."""
from __future__ import annotations

from typing import Any

from PyQt6.QtWidgets import QCheckBox, QGroupBox, QVBoxLayout, QWidget

from core import analises as an
from core.dnv import gestao_areia as ga
from core.dnv import salvaguardas as sg
from gui.dialogs.analise import NUMERO_MAIS_LARGO, JanelaAnalise
from gui.tipos import linhas_gestao
from gui.widgets.accessible_window import alinhar_formularios, rotulo_longo
from gui.widgets.caixa_numerica import CaixaNumerica
from idiomas import Tradutor

VIDA_INICIAL_ANOS = 25.0
# (o campo, o rótulo, a unidade ou a chave dela, as casas mostradas, o mínimo, o máximo)
CAMPOS_EROSAO = (("e_adm_mm", "ui.ges.e_adm", "mm", 3, 1.0e-4, 1.0e4),
                 ("vida_anos", "ui.ges.vida", "unidade.ano", 2, 1.0e-2, 1.0e4))
CAMPOS_CAPACIDADE = (("volume_ano_m3", "ui.ges.volume_ano", "unidade.m3_ano", 3, 1.0e-6, 1.0e9),
                     ("volume_acumulo_m3", "ui.ges.volume_acumulo", "m³", 3, 1.0e-6, 1.0e9),
                     ("intervalo_anos", "ui.ges.intervalo", "unidade.ano", 4, 1.0e-4, 1.0e4),
                     ("rho_saturada", "ui.ges.rho_saturada", "kg/m³", 3, 1.0, 1.0e5),
                     ("rho_agua", "ui.ges.rho_agua", "kg/m³", 3, 1.0, 1.0e5))


class JanelaGestao(JanelaAnalise):
    TIPO = an.TIPO_GESTAO
    TITULO = "ui.ges.titulo"
    NOTA_BASE = "ui.ges.nota_base"
    SEM_BASE = "ui.ges.sem_base"
    FRACAO_INICIAL = (0.4, 0.85)    # com a capacidade informada, a página ganha até cinco linhas
    PROPORCAO_MAXIMA = (4, 5)

    def _montar(self) -> None:
        self.caixas: dict[str, CaixaNumerica] = {}
        self.adicionar_aba(self._pagina_areia(), self.t("ui.ges.aba.areia"))
        self.adicionar_aba(self._pagina_risco(), self.t("ui.ges.aba.risco"))

    def _pagina_areia(self) -> QWidget:
        t = self.t
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        self.montar_base(coluna)
        form = self.nova_moldura("ui.ges.grupo.erosao", coluna)
        self._campos(form, CAMPOS_EROSAO)
        form.addRow(rotulo_longo(t("ui.ges.nota_erosao")))
        self.form_capacidade = self.nova_moldura("ui.ges.grupo.capacidade", coluna)
        self.capacidade = self.nova_escolha(self.form_capacidade, "ui.ges.capacidade",
                                            [(c, "ui.ges.capacidade." + c) for c in ga.CAPACIDADES])
        self._campos(self.form_capacidade, CAMPOS_CAPACIDADE)
        self.nota_capacidade = rotulo_longo(t("ui.ges.nota_capacidade"))
        self.form_capacidade.addRow(self.nota_capacidade)
        alinhar_formularios(*self.formularios)
        self.capacidade.currentIndexChanged.connect(lambda _i: self._visibilidade())
        self.montar_conta(coluna)
        coluna.addWidget(rotulo_longo(t("ui.ero.nota_precisao")))
        return pagina

    def _pagina_risco(self) -> QWidget:
        t = self.t
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        form = self.nova_moldura("ui.ges.grupo.risco", coluna)
        opcoes = [(r, "ui.ges.risco." + r) for r in sg.OPCOES_RISCO]
        self.risco_sem = self.nova_escolha(form, "ui.ges.risco_sem", opcoes)
        self.risco_com = self.nova_escolha(form, "ui.ges.risco_com", opcoes)
        coluna.addWidget(rotulo_longo(t("ui.ges.nota_risco")))
        moldura = QGroupBox(t("ui.ges.grupo.salvaguardas"))
        lista = QVBoxLayout(moldura)
        self.marcas: dict[str, QCheckBox] = {}
        for chave in sg.SALVAGUARDAS:
            self.marcas[chave] = QCheckBox(t("ui.ges.salvaguarda." + chave))
            lista.addWidget(self.marcas[chave])
        coluna.addWidget(moldura)
        coluna.addStretch(1)
        return pagina

    def _campos(self, form, campos) -> None:
        for nome, rotulo, u, casas, minimo, maximo in campos:
            unidade = self.t(u) if u.startswith("unidade.") else u
            self.caixas[nome] = self.novo_numero(form, rotulo, unidade, casas, minimo, maximo)

    def _visibilidade(self) -> None:
        """Só os campos que o modo da capacidade usa; os outros guardam o valor, sem entrar na conta."""
        usados = {campo for campo, _rotulo, _u in linhas_gestao.campos_da_capacidade(self.capacidade.currentData())}
        for nome, *_resto in CAMPOS_CAPACIDADE:
            self.form_capacidade.setRowVisible(self.caixas[nome].parentWidget(), nome in usados)
        self.form_capacidade.setRowVisible(self.nota_capacidade, bool(usados))

    def iniciais(self) -> dict[str, Any]:
        return {"e_adm_mm": ga.E_ADM_MINIMA_MM, "vida_anos": VIDA_INICIAL_ANOS, "capacidade": ga.SEM_CAPACIDADE,
                "volume_ano_m3": 1.0, "volume_acumulo_m3": 1.0, "intervalo_anos": 1.0,
                "rho_saturada": ga.RHO_SATURADA_PADRAO, "rho_agua": ga.RHO_AGUA_PADRAO,
                "risco_sem": sg.SEM_NIVEL, "risco_com": sg.SEM_NIVEL, "salvaguardas": []}

    def preencher(self, entradas: dict[str, Any]) -> None:
        for nome, caixa in self.caixas.items():
            caixa.setValue(entradas[nome])
        self.escolher(self.capacidade, entradas["capacidade"])
        self.escolher(self.risco_sem, entradas["risco_sem"])
        self.escolher(self.risco_com, entradas["risco_com"])
        for chave, marca in self.marcas.items():
            marca.setChecked(chave in entradas["salvaguardas"])
        self._visibilidade()

    def ler(self) -> dict[str, Any]:
        entradas: dict[str, Any] = {nome: self.valor(caixa) for nome, caixa in self.caixas.items()}
        entradas.update(capacidade=self.capacidade.currentData(), risco_sem=self.risco_sem.currentData(),
                        risco_com=self.risco_com.currentData(),
                        salvaguardas=[chave for chave, marca in self.marcas.items() if marca.isChecked()])
        return entradas

    def linhas_resumo(self, resultado: ga.ResultadoGestao, t: Tradutor) -> list[tuple[str, float | str]]:
        return linhas_gestao.resumo(resultado, t)

    def medidas_do_resumo(self) -> tuple[list[str], list[str]]:
        t = self.t
        nomes = [f"{t(chave)} [{t('unidade.ton_ano')}]" for chave in ("ui.ges.res.aceitavel", "ui.ges.res.atual")]
        nomes += [t("ui.ges.res.limite"), t("ui.ges.res.utilizacao")]
        return nomes, [NUMERO_MAIS_LARGO, *(t("ui.ges.limite." + k) for k in (ga.EROSAO, ga.CAPACIDADE, "nenhum"))]
