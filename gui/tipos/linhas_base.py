"""Que componentes a análise BASE de uma de CFD tem, só pelas entradas dela: a janela e o Properties mostram os campos que valem com cada um."""
from __future__ import annotations

from core.analises import TIPO_EROSAO, TIPO_ROTA, Analise


def isolado(base: Analise | None) -> str | None:
    """O componente de uma análise de erosão; None com outra base."""
    if base is None or base.tipo != TIPO_EROSAO or not isinstance(base.entradas, dict):
        return None
    return base.entradas.get("componente")


def componentes(base: Analise | None) -> set[str]:
    """O da análise de erosão ou os dos nós da rota."""
    if base is not None and base.tipo == TIPO_ROTA and isinstance(base.entradas, dict):
        nos = base.entradas.get("nos")
        return {no.get("componente") for no in nos if isinstance(no, dict)} if isinstance(nos, list) else set()
    sozinho = isolado(base)
    return set() if sozinho is None else {sozinho}
