"""As linhas da análise de vazão de areia pela sonda (core/dnv/sonda_inversa.py): as entradas, o resumo e as seções da
aba Results, com a carga de areia nas unidades do programa e a conferência (a base refeita com a areia deduzida)."""
from __future__ import annotations

from core.dnv.sonda_inversa import EntradasSondaInversa, ResultadoSondaInversa
from core.dnv import areia
from gui.widgets.formatacao import linhas_intermediarios, linhas_saidas, unidade
from idiomas import Tradutor

Linhas = list[tuple[str, float | str]]


def entradas(e: EntradasSondaInversa, t: Tradutor) -> list[tuple[str, str]]:
    return [(t("ui.sin.e_medida"), f"{t.numero(e.e_medida_mm_ano)} {unidade('mm/ano', t)}")]


def resumo(r: ResultadoSondaInversa, t: Tradutor) -> Linhas:
    """A areia deduzida em cada unidade; o ppmV só quando há vazão em volume."""
    nome = t("ui.sin.res.areia")
    linhas: Linhas = [(f"{nome} [{t('unidade.kg_s')}]", r.m_p), (f"{nome} [{t('unidade.g_s')}]", r.g_s),
                      (f"{nome} [{t('unidade.ton_ano')}]", r.ton_ano)]
    if r.ppmv is not None:
        linhas.append((f"{nome} [{t('unidade.ppmv')}]", r.ppmv))
    return linhas


def secoes(r: ResultadoSondaInversa, t: Tradutor) -> dict[str, Linhas]:
    comparacao: Linhas = [(f"{t('ui.sin.res.base')} [{t('unidade.ton_ano')}]", areia.para_ton_ano(r.m_p_base))]
    if r.razao_base is not None:
        comparacao.append((t("ui.sin.res.razao"), r.razao_base))
    return {t("ui.sin.sec.areia"): resumo(r, t) + comparacao,
            t("ui.sin.sec.conferencia"): linhas_saidas(r.fechado, t) + linhas_intermediarios(r.fechado, t)}
