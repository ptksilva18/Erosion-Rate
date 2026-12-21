"""As linhas da análise de diagnóstico de falha de choke (core/dnv/choke_diagnostico.py): os sintomas marcados, as causas
na ordem do domínio com a conta do que cada uma explica, e uma seção da aba Results por causa (o que ela explica, o que
não explica, o que ainda se pode conferir e as origens típicas), um item por linha."""
from __future__ import annotations

from core.dnv.choke_diagnostico import POSSIVEL, CausaApontada, ResultadoDiagnostico
from idiomas import Tradutor

Linhas = list[tuple[str, float | str]]


def entradas(sintomas: tuple[str, ...], t: Tradutor) -> list[tuple[str, str]]:
    return [(t("ui.dgc.prop.sintoma", n=i), t("ui.dgc.sintoma." + s)) for i, s in enumerate(sintomas, start=1)]


def _sintoma(apontada: CausaApontada, sintoma: str, t: Tradutor) -> str:
    """O nome do sintoma; com «(possível)» quando a causa o dá só como possível."""
    nome = t("ui.dgc.sintoma." + sintoma)
    return t("ui.dgc.res.possivel", sintoma=nome) if apontada.causa.sintomas.get(sintoma) == POSSIVEL else nome


def resumo(r: ResultadoDiagnostico, t: Tradutor) -> Linhas:
    """Cada causa e quantos dos sintomas marcados ela explica (quantos só como possível, se houver)."""
    linhas: Linhas = []
    for a in r.causas:
        possiveis = len(a.explicados) - a.certos
        conta = (t("ui.dgc.res.conta_possivel", n=len(a.explicados), total=len(r.sintomas), possiveis=possiveis)
                 if possiveis else t("ui.dgc.res.conta", n=len(a.explicados), total=len(r.sintomas)))
        linhas.append((t("ui.dgc.causa." + a.causa.chave), conta))
    return linhas


def propriedades(r: ResultadoDiagnostico, t: Tradutor) -> Linhas:
    """As causas numeradas, para o Properties: com a causa no rótulo, a coluna dos valores saía do painel estreito."""
    return [(f"{i}.", f"{causa}: {conta}") for i, (causa, conta) in enumerate(resumo(r, t), start=1)]


def _causa(a: CausaApontada, t: Tradutor) -> Linhas:
    linhas: Linhas = [(t("ui.dgc.res.explica"), _sintoma(a, s, t)) for s in a.explicados]
    linhas += [(t("ui.dgc.res.nao_explica"), t("ui.dgc.sintoma." + s)) for s in a.nao_explicados]
    linhas += [(t("ui.dgc.res.conferir"), _sintoma(a, s, t)) for s in a.a_conferir]
    origens = [t("ui.dgc.origem." + o) for o in a.causa.origens] or [t("ui.dgc.res.sem_origem")]
    return linhas + [(t("ui.dgc.res.origens"), origem) for origem in origens]


def secoes(r: ResultadoDiagnostico, t: Tradutor) -> dict[str, Linhas]:
    saida = {t("ui.dgc.sec.causas"): resumo(r, t)}
    saida.update({t("ui.dgc.causa." + a.causa.chave): _causa(a, t) for a in r.causas})
    return saida
