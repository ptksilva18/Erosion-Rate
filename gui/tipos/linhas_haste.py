"""As linhas de uma SONDA na análise de CFD: a haste dela nas entradas e na conferência do corte, e a erosão média na face da ponta, que é o que ela mede
(core/cfd/erosao_na_ponta.py), contra o modelo empírico, que dá a média dessa mesma face."""
from __future__ import annotations

from core.analises import Analise
from core.cfd import resultado_areia
from core.cfd.caso_cfd import CasoCFD
from core.cfd.dominio import ResultadoCFD
from core.cfd.haste import SONDA
from core.dnv.componentes import saidas
from gui.graficos.erosao_cfd import DadosDaErosao, vezes_da_ponta
from gui.tipos.linhas_base import componentes
from gui.widgets.formatacao import unidade
from idiomas import Tradutor

Linhas = list[tuple[str, float | str]]


def usa_haste(base: Analise | None) -> bool:
    """A base tem uma sonda: nenhuma análise tem as medidas da haste dela."""
    return SONDA in componentes(base)


def entradas(e: CasoCFD, t: Tradutor) -> list[tuple[str, str]]:
    return [(t("ui.cfd.d_haste"), t("ui.cfd.haste.sem_diametro") if e.d_haste is None else f"{t.numero(e.d_haste)} m"),
            (t("ui.cfd.insercao"), f"{t.numero(e.insercao_d)} D"), (t("ui.cfd.giro_haste"), f"{t.numero(e.giro_haste)} °")]


def conferencia(res: ResultadoCFD, t: Tradutor) -> Linhas:
    haste = next((c.haste for c in res.dominio.componentes if c.haste is not None), None)      # a mesma em todas as sondas
    if haste is None:
        return []
    return [(t("ui.cfd.conf.d_haste"), 2.0 * haste.raio), (t("ui.cfd.conf.insercao"), res.entradas.insercao_d * res.caso.d),
            (t("ui.cfd.conf.alfa_haste"), haste.angulo_graus), (t("ui.cfd.conf.giro_haste"), haste.giro_graus),
            (t("ui.cfd.conf.area_ponta"), haste.area_da_ponta)]


# ---- a erosão na face da ponta -----------------------------------------------------------------------------------------------------------------
def na_ponta(d: DadosDaErosao, t: Tradutor) -> Linhas:
    """Vazio sem uma sonda na malha."""
    ponta = d.gravada.numeros.ponta
    if ponta is None:
        return []
    perda, vezes = resultado_areia.perda(ponta.e_lm, d.conta.caso), vezes_da_ponta(d)
    linhas: Linhas = [(f"{t('ui.cfd.areia.num.ponta')} [{unidade(u, t)}]", valor)
                      for u, valor in (("mm/ton", perda.mm_ton), ("mm/ano", perda.mm_ano), ("mm", perda.mm)) if valor is not None]
    linhas += [(t("ui.cfd.areia.num.erro"), 100.0 * ponta.erro)]
    if vezes is not None:
        linhas += [(f"{t('ui.cfd.areia.num.empirico')} [mm/ton]", d.conta.alvo.e_lm_mm_ton), (t("ui.cfd.areia.num.vezes"), vezes)]
    return [*linhas, (t("ui.cfd.areia.num.choques_ponta"), str(ponta.choques)), (t("ui.cfd.areia.num.captura"), ponta.captura),
            (t("ui.cfd.areia.num.angulo"), ponta.angulo), (t("ui.cfd.areia.num.velocidade"), ponta.velocidade)]


def contra_o_empirico(d: DadosDaErosao, t: Tradutor) -> str:
    """O texto de baixo da tabela dos pontos, quando o alvo é a sonda."""
    ponta = d.gravada.numeros.ponta
    return t("ui.cfd.areia.empirico_ponta", ponta=saidas.mm_por_ton(ponta.e_lm), erro=100.0 * ponta.erro, valor=d.conta.alvo.e_lm_mm_ton)
