"""A abertura mínima recomendada de chokes de gaiola — DNV-RP-O501, secção 4.12.3, Figura 4-8 (um EXEMPLO de
orientação; a norma diz que deve ser ajustado às recomendações do fabricante do choke).

    V_c = ( 4 · (P1 − P2) / (ρ_1,m + ρ_2,m) )^(1/2)     [m/s]   P em Pa, ρ em kg/m³

A tabela da Figura 4-8: a abertura mínima (% do Cv máximo da gaiola) por carga de areia e por V_c.
    carga [g/s]       V_c 0–50    50–100    100–200    200–400
    0.1 – 1+           10 %        20 %       20 %       20 %
    0.01 – 0.1          5 %        10 %       20 %       20 %
    < 0.01              5 %         5 %       10 %       10 %
(as colunas 0–100 m/s vêm sob «Oil field», as 100–400 sob «Gas field»; a busca é pela V_c.)
Leitura das fronteiras (D-2026-12-17-2): cada faixa fecha embaixo e abre em cima — [0, 50), [50, 100), [100, 200),
[200, 400] m/s e [0, 0.01), [0.01, 0.1), [0.1, ∞) g/s —, o que, na fronteira, dá a abertura MAIOR (conservador).
V_c > 400 m/s está fora da tabela: recusado com aviso (sem extrapolar).
"""
from __future__ import annotations

import math

from core.dnv.avisos import Aviso, exigir_nao_negativo, exigir_positivo

FAIXAS_VC = (50.0, 100.0, 200.0, 400.0)
TABELA_4_8 = (            # linhas: carga < 0.01, 0.01–0.1, ≥ 0.1 g/s
    (5.0, 5.0, 10.0, 10.0),
    (5.0, 10.0, 20.0, 20.0),
    (10.0, 20.0, 20.0, 20.0),
)


def velocidade_estrangulamento(p1_pa: float, p2_pa: float, rho1_m: float, rho2_m: float) -> float:
    """Figura 4-8 — V_c [m/s]."""
    dp = exigir_finito_dp(p1_pa, p2_pa)
    return math.sqrt(4.0 * dp / (exigir_positivo("rho_1,m", rho1_m) + exigir_positivo("rho_2,m", rho2_m)))


def exigir_finito_dp(p1_pa: float, p2_pa: float) -> float:
    p1, p2 = exigir_positivo("P1", p1_pa), exigir_positivo("P2", p2_pa)
    return exigir_nao_negativo("P1-P2", p1 - p2)


def abertura_minima(v_c: float, carga_g_s: float) -> tuple[float | None, list[Aviso]]:
    """A abertura mínima [% do Cv máximo] da Figura 4-8, ou None fora da tabela (com o aviso)."""
    v_c, carga = exigir_nao_negativo("V_c", v_c), exigir_nao_negativo("carga", carga_g_s)
    if v_c > FAIXAS_VC[-1]:
        return None, [Aviso("aviso.choke_vc_fora", {"valor": v_c, "maximo": FAIXAS_VC[-1]})]
    coluna = next(i for i, teto in enumerate(FAIXAS_VC) if v_c < teto or i == len(FAIXAS_VC) - 1)
    linha = 0 if carga < 0.01 else 1 if carga < 0.1 else 2
    return TABELA_4_8[linha][coluna], [Aviso("aviso.choke_exemplo", {})]
