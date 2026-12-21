"""As linhas da análise de gestão de areia (core/dnv/gestao_areia.py): as entradas, o resumo (a areia aceitável e o que a
limita) e as seções da aba Results (a areia, a capacidade, o risco e as salvaguardas)."""
from __future__ import annotations

from core.dnv import gestao_areia as ga
from gui.widgets.formatacao import unidade
from idiomas import Tradutor

Linhas = list[tuple[str, float | str]]
# o número de cada campo no Properties: (o campo, o rótulo, a chave da unidade ou a unidade)
CAMPOS_ANO = (("volume_ano_m3", "ui.ges.volume_ano", "unidade.m3_ano"),)
CAMPOS_ACUMULO = (("volume_acumulo_m3", "ui.ges.volume_acumulo", "m³"),
                  ("intervalo_anos", "ui.ges.intervalo", "unidade.ano"))
CAMPOS_DENSIDADE = (("rho_saturada", "ui.ges.rho_saturada", "kg/m³"), ("rho_agua", "ui.ges.rho_agua", "kg/m³"))


def _unidade(u: str, t: Tradutor) -> str:
    return t(u) if u.startswith("unidade.") else u


def campos_da_capacidade(modo: str) -> tuple[tuple[str, str, str], ...]:
    """Os campos numéricos que o modo da capacidade usa (os que a conta lê)."""
    return {ga.SEM_CAPACIDADE: (), ga.POR_ANO: CAMPOS_ANO + CAMPOS_DENSIDADE,
            ga.POR_ACUMULO: CAMPOS_ACUMULO + CAMPOS_DENSIDADE}[modo]


def entradas(e: ga.EntradasGestao, t: Tradutor) -> list[tuple[str, str]]:
    linhas = [(t("ui.ges.e_adm"), f"{t.numero(e.e_adm_mm)} mm"),
              (t("ui.ges.vida"), f"{t.numero(e.vida_anos)} {t('unidade.ano')}"),
              (t("ui.ges.capacidade"), t("ui.ges.capacidade." + e.capacidade))]
    linhas += [(t(rotulo), f"{t.numero(getattr(e, campo))} {_unidade(u, t)}")
               for campo, rotulo, u in campos_da_capacidade(e.capacidade)]
    linhas += [(t("ui.ges.risco_sem"), t("ui.ges.risco." + e.risco_sem)),
               (t("ui.ges.risco_com"), t("ui.ges.risco." + e.risco_com))]
    linhas.append((t("ui.ges.res.salvaguardas"),
                   "; ".join(t("ui.ges.salvaguarda." + s) for s in e.salvaguardas) or t("ui.ges.nenhuma")))
    return linhas


def resumo(r: ga.ResultadoGestao, t: Tradutor) -> Linhas:
    """A areia aceitável, o que a limita e a areia da base contra ela."""
    u = f"[{t('unidade.ton_ano')}]"
    linhas: Linhas = []
    if r.aceitavel_ton_ano is not None:
        linhas.append((f"{t('ui.ges.res.aceitavel')} {u}", r.aceitavel_ton_ano))
    linhas.append((t("ui.ges.res.limite"), t("ui.ges.limite." + (r.limite or "nenhum"))))
    linhas.append((f"{t('ui.ges.res.atual')} {u}", r.atual_ton_ano))
    if r.utilizacao is not None:
        linhas.append((t("ui.ges.res.utilizacao"), r.utilizacao))
    return linhas


def texto_classe(r: ga.ResultadoGestao, t: Tradutor) -> str:
    if r.classe is None:
        return t("ui.ges.classe_acima", fim=ga.TABELA_2_1[-1].fim)
    return t("ui.ges.classe", n=r.classe.numero, inicio=r.classe.inicio, fim=r.classe.fim)


def _areia(r: ga.ResultadoGestao, t: Tradutor) -> Linhas:
    u = f"[{t('unidade.ton_ano')}]"
    linhas = resumo(r, t)
    if r.erosao_ton_ano is not None:
        linhas.append((f"{t('ui.ges.res.erosao')} {u}", r.erosao_ton_ano))
    if r.capacidade_ton_ano is not None:
        linhas.append((f"{t('ui.ges.res.capacidade')} {u}", r.capacidade_ton_ano))
    linhas.append((f"{t('ui.ges.res.taxa')} [{unidade('mm/ano', t)}]", r.taxa_admissivel_mm_ano))
    if r.vida_atual_anos is None:
        linhas.append((t("ui.ges.res.vida"), t("ui.ges.res.vida_infinita")))
    else:
        linhas.append((f"{t('ui.ges.res.vida')} [{t('unidade.ano')}]", r.vida_atual_anos))
    linhas += [(f"{t('ui.ges.res.v')} [m/s]", r.v_m), (t("ui.ges.res.classe"), texto_classe(r, t))]
    if r.classe is not None:
        linhas.append((t("ui.ges.res.potencial"), r.classe.potencial))
    return linhas


def secoes(r: ga.ResultadoGestao, t: Tradutor) -> dict[str, Linhas]:
    saida = {t("ui.ges.sec.areia"): _areia(r, t)}
    if r.capacidade_ton_ano is not None:
        saida[t("ui.ges.sec.capacidade")] = [
            (f"{t('ui.ges.res.volume')} [{t('unidade.m3_ano')}]", r.volume_ano_m3),
            (t("ui.ges.res.rho_seca"), r.rho_seca),
            (f"{t('ui.ges.res.capacidade')} [{t('unidade.ton_ano')}]", r.capacidade_ton_ano)]
    e = r.entradas
    marcadas: list[str] = [t("ui.ges.salvaguarda." + s) for s in e.salvaguardas] or [t("ui.ges.nenhuma")]
    saida[t("ui.ges.sec.risco")] = [
        (t("ui.ges.risco_sem").rstrip(":"), t("ui.ges.risco." + e.risco_sem)),
        (t("ui.ges.risco_com").rstrip(":"), t("ui.ges.risco." + e.risco_com)),
        *((t("ui.ges.res.salvaguardas"), nome) for nome in marcadas)]
    return saida
