"""A janela do ENSAIO DE MATERIAL (Tools → New material test analysis…): a perda medida em cada velocidade de impacto, o
material da biblioteca para comparar, e o K e o n ajustados (core/dnv/ensaio_ajuste.py). Uma página só; as regras em
gui/dialogs/analise.py."""
from __future__ import annotations

from typing import Any

from PyQt6.QtWidgets import QGroupBox, QVBoxLayout, QWidget

from core import analises as an
from core.dnv import materiais
from core.dnv.ensaio_ajuste import VELOCIDADES_RECOMENDADAS, ResultadoEnsaio
from gui.dialogs.analise import NUMERO_MAIS_LARGO, JanelaAnalise
from gui.tipos import linhas_ensaio
from gui.widgets.accessible_window import rotulo_longo
from gui.widgets.tabela_ensaio import TabelaEnsaio
from idiomas import Tradutor


class JanelaEnsaio(JanelaAnalise):
    TIPO = an.TIPO_ENSAIO
    TITULO = "ui.ens.titulo"

    def _montar(self) -> None:
        t = self.t
        pagina = QWidget()
        coluna = QVBoxLayout(pagina)
        moldura = QGroupBox(t("ui.ens.grupo.pontos"))
        caixa = QVBoxLayout(moldura)
        self.pontos = TabelaEnsaio(t)
        caixa.addWidget(self.pontos)
        caixa.addWidget(rotulo_longo(t("ui.ens.nota_pontos")))
        coluna.addWidget(moldura)
        form = self.nova_moldura("ui.ens.grupo.comparacao", coluna)
        self.material = self.nova_escolha(form, "ui.ens.material", [(m, "material." + m) for m in materiais.CHAVES])
        self.montar_conta(coluna)
        coluna.addWidget(rotulo_longo(t("ui.ens.nota")))
        coluna.addWidget(rotulo_longo(t("ui.ero.nota_precisao")))
        self.definir_conteudo(pagina)

    def iniciais(self) -> dict[str, Any]:
        """As velocidades recomendadas, com a perda em branco para o usuário digitar."""
        return {"pontos": [{"u_p": u, "e": None} for u in VELOCIDADES_RECOMENDADAS], "material": materiais.CHAVES[0]}

    def preencher(self, entradas: dict[str, Any]) -> None:
        self.pontos.definir(entradas["pontos"])
        self.escolher(self.material, entradas["material"])

    def ler(self) -> dict[str, Any]:
        return {"pontos": self.pontos.ler(), "material": self.material.currentData()}

    def linhas_resumo(self, resultado: ResultadoEnsaio, t: Tradutor) -> list[tuple[str, float | str]]:
        return linhas_ensaio.ajuste(resultado, t)

    def medidas_do_resumo(self) -> tuple[list[str], list[str]]:
        t = self.t
        nomes = [t("ui.ens.res.n"), t("ui.ens.res.k")]
        nomes += [t(chave, material=m) for m in materiais.CHAVES for chave in ("ui.ens.res.n_ref", "ui.ens.res.k_ref")]
        return nomes, [NUMERO_MAIS_LARGO]
