"""O registro das análises de gui/tipos/: uma `Definicao` por tipo, na ordem do menu Tools. Uma análise nova desta família
entra aqui (e em core/analises.py), sem mexer na janela principal."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from core import analises as an
from core.cfd import dominio as cfd_dominio
from core.dnv import gestao_areia, sonda_inversa
from core.dnv.caso import Caso
from gui.dialogs.analise import JanelaAnalise
from gui.dialogs.cfd import JanelaCFD
from gui.dialogs.choke_diagnostico import JanelaDiagnostico
from gui.dialogs.ensaio_material import JanelaEnsaio
from gui.dialogs.gestao_areia import JanelaGestao
from gui.dialogs.sonda_inversa import JanelaSondaInversa
from gui.tipos import linhas_cfd, linhas_diagnostico, linhas_ensaio, linhas_gestao, linhas_sonda
from idiomas import Tradutor

Linhas = list[tuple[str, float | str]]


@dataclass(frozen=True)
class Definicao:
    """`chave_tipo` e `chave_acao`: os textos da árvore e do menu; `entradas(objeto, t)`: as entradas já validadas, no
    Properties; `resultado(resultado, t)`: o resultado no Properties; `secoes(resultado, t)`: a aba Results;
    `aceita_base(caso)`: se uma análise de erosão serve de base (None: o tipo não tem base); `tipos_base`: os outros tipos
    de análise que também servem; `desenho_proprio`: o Model mostra o desenho desta análise, e não o do componente da
    base; `entradas_da_base(objeto, base, t)`: as entradas que só valem com certas bases; `tem_grafico`: o tipo tem gráfico
    próprio na aba Charts (gui/graficos/painel.py); `cabecalhos`: os da tabela da aba Results."""

    tipo: str
    chave_tipo: str
    chave_acao: str
    janela: type[JanelaAnalise]
    entradas: Callable[[Any, Tradutor], list[tuple[str, str]]]
    resultado: Callable[[Any, Tradutor], Linhas]
    secoes: Callable[[Any, Tradutor], dict[str, Linhas]]
    aceita_base: Callable[[Caso], bool] | None = None
    tipos_base: tuple[str, ...] = ()
    desenho_proprio: bool = False
    entradas_da_base: Callable[[Any, an.Analise | None, Tradutor], list[tuple[str, str]]] | None = None
    tem_grafico: bool = True
    cabecalhos: tuple[str, str] = ("ui.resultados.grandeza", "ui.resultados.valor")


DEFINICOES: dict[str, Definicao] = {d.tipo: d for d in (
    Definicao(an.TIPO_ENSAIO, "ui.analise.tipo.ensaio_material", "ui.acao.ensaio_material", JanelaEnsaio,
              linhas_ensaio.entradas, linhas_ensaio.resumo, linhas_ensaio.secoes),
    Definicao(an.TIPO_SONDA_INVERSA, "ui.analise.tipo.sonda_inversa", "ui.acao.sonda_inversa", JanelaSondaInversa,
              linhas_sonda.entradas, linhas_sonda.resumo, linhas_sonda.secoes,
              aceita_base=lambda caso: caso.componente == sonda_inversa.COMPONENTE_BASE),
    Definicao(an.TIPO_GESTAO, "ui.analise.tipo.gestao_areia", "ui.acao.gestao_areia", JanelaGestao,
              linhas_gestao.entradas, linhas_gestao.resumo, linhas_gestao.secoes,
              aceita_base=lambda caso: caso.componente not in gestao_areia.SEM_BASE),
    Definicao(an.TIPO_DIAGNOSTICO, "ui.analise.tipo.choke_diagnostico", "ui.acao.choke_diagnostico", JanelaDiagnostico,
              linhas_diagnostico.entradas, linhas_diagnostico.propriedades, linhas_diagnostico.secoes,
              tem_grafico=False, cabecalhos=JanelaDiagnostico.CABECALHOS),
    Definicao(an.TIPO_CFD, "ui.analise.tipo.cfd", "ui.acao.cfd", JanelaCFD,
              linhas_cfd.entradas, linhas_cfd.resumo, linhas_cfd.secoes,
              aceita_base=lambda caso: caso.componente not in cfd_dominio.SEM_BASE,
              tipos_base=(an.TIPO_ROTA, an.TIPO_RISER), desenho_proprio=True,
              entradas_da_base=linhas_cfd.entradas_da_base, tem_grafico=False),
)}
