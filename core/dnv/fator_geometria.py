"""O fator de geometria GF — DNV-RP-O501, secção 4.3, Tabela 4-2 (e o texto das secções 4.7, 4.8 e 4.9).

Os modelos supõem um trecho reto a montante > 10 D. Com menos de 10 D entre componentes, multiplica-se a
previsão pelo GF da Tabela 4-2 (a norma diz: «guidance only»):

    componente isolado (> 10 D a montante)          GF = 1
    componentes no mesmo plano (< 10 D)             GF = 2
    componentes fora do plano (< 10 D)              GF = 3–4

Sem informação sobre a complexidade do isométrico, as secções 4.7, 4.8 e 4.9 mandam GF = 2.
Para «fora do plano» a tabela dá uma faixa; o usuário escolhe o valor dentro de [3, 4] (padrão 4, o extremo
conservador — decisão D-2026-12-17-2). Um GF informado à mão («personalizado») tem de ser ≥ 1.
"""
from __future__ import annotations

from enum import Enum

from core.dnv.avisos import ErroEntrada, exigir_intervalo, exigir_finito


class Arranjo(str, Enum):
    ISOLADO = "isolado"
    MESMO_PLANO = "mesmo_plano"
    FORA_DO_PLANO = "fora_do_plano"
    DESCONHECIDO = "desconhecido"
    PERSONALIZADO = "personalizado"


CHAVES = tuple(a.value for a in Arranjo)
FORA_DO_PLANO_MIN, FORA_DO_PLANO_MAX, FORA_DO_PLANO_PADRAO = 3.0, 4.0, 4.0


def fator_geometria(arranjo: Arranjo | str, valor: float | None = None) -> float:
    """O GF da Tabela 4-2. `valor` só para FORA_DO_PLANO (∈ [3, 4]) e PERSONALIZADO (≥ 1)."""
    a = Arranjo(arranjo)
    if a is Arranjo.ISOLADO:
        return 1.0
    if a in (Arranjo.MESMO_PLANO, Arranjo.DESCONHECIDO):
        return 2.0
    if a is Arranjo.FORA_DO_PLANO:
        v = FORA_DO_PLANO_PADRAO if valor is None else valor
        return exigir_intervalo("GF", v, FORA_DO_PLANO_MIN, FORA_DO_PLANO_MAX)
    if valor is None:
        raise ErroEntrada("erro.gf_sem_valor")
    v = exigir_finito("GF", valor)
    if v < 1.0:
        raise ErroEntrada("erro.gf_menor_que_um", valor=v)
    return v
