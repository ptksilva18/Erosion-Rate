"""As linhas da análise de ensaio de material (core/dnv/ensaio_ajuste.py): as entradas, o resumo e as seções da aba
Results. Os números voltam como float (a tela os escreve com as casas dela e guarda o exato) ou dentro de um texto de
idiomas/, escrito por `t`."""
from __future__ import annotations

from core.dnv.ensaio_ajuste import EntradasEnsaio, ResultadoEnsaio
from idiomas import Tradutor

Linhas = list[tuple[str, float | str]]


def entradas(e: EntradasEnsaio, t: Tradutor) -> list[tuple[str, str]]:
    """Duas linhas por ponto (a velocidade e a perda): numa só, o valor quebrava em cinco no painel estreito."""
    linhas = []
    for i, (u, perda) in enumerate(zip(e.velocidades, e.perdas), start=1):
        linhas += [(t("ui.ens.prop.u_p", n=i), f"{t.numero(u)} m/s"),
                   (t("ui.ens.prop.e", n=i), f"{t.numero(perda)} kg/kg")]
    linhas.append((t("ui.ens.material"), t("material." + e.material)))
    return linhas


def resumo(r: ResultadoEnsaio, t: Tradutor) -> Linhas:
    return [(t("ui.ens.res.n"), r.n), (t("ui.ens.res.k"), r.k)]


def ajuste(r: ResultadoEnsaio, t: Tradutor) -> Linhas:
    """O n e o K ajustados e, para comparar, os da biblioteca."""
    chave = r.material.chave
    return resumo(r, t) + [(t("ui.ens.res.n_ref", material=chave), r.material.n),
                           (t("ui.ens.res.k_ref", material=chave), r.material.k)]


def secoes(r: ResultadoEnsaio, t: Tradutor) -> dict[str, Linhas]:
    pares = list(zip(r.pontos, r.pontos[1:]))
    return {
        t("ui.ens.sec.ajuste"): ajuste(r, t),
        t("ui.ens.sec.ajustada"): [(t("ui.ens.res.ponto", u=p.u_p), p.ajustada) for p in r.pontos],
        t("ui.ens.sec.razao"): [(t("ui.ens.res.ponto", u=p.u_p), p.razao) for p in r.pontos],
        t("ui.ens.sec.razao_ref"): [(t("ui.ens.res.ponto", u=p.u_p), p.razao_referencia) for p in r.pontos],
        t("ui.ens.sec.local"): [(t("ui.ens.res.par", de=a.u_p, ate=b.u_p), a.n_local) for a, b in pares],
    }
