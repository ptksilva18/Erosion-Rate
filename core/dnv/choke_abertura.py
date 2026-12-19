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

A janela (gui/dialogs/choke.py) usa `calcular`: as pressões em bara (× 10^5 → Pa, o mesmo fator da Eq. 4.17) e a
carga de areia em g/s, kg/s ou ton/ano, convertida para g/s — a unidade em que a tabela é LIDA. A coluna em
ton/ano que a figura imprime ao lado da de g/s é um equivalente arredondado e não é usada: a fronteira 0.1 g/s
vale 0.1 · 10^-3 · 3600 · 24 · 365 / 10^3 = 3.1536 ton/ano, a 0.01 g/s vale 0.31536 ton/ano.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from core.dnv.avisos import Aviso, ErroEntrada, exigir_nao_negativo, exigir_positivo
from core.dnv.constantes import KG_POR_TON, PA_POR_BAR, SEGUNDOS_POR_ANO

FAIXAS_VC = (50.0, 100.0, 200.0, 400.0)
FAIXAS_CARGA = (0.01, 0.1)  # g/s: as fronteiras entre as linhas da tabela
TABELA_4_8 = (            # linhas: carga < 0.01, 0.01–0.1, ≥ 0.1 g/s
    (5.0, 5.0, 10.0, 10.0),
    (5.0, 10.0, 20.0, 20.0),
    (10.0, 20.0, 20.0, 20.0),
)
G_POR_KG: float = 1000.0
UNIDADES_CARGA = ("g_s", "kg_s", "ton_ano")  # as chaves de unidade.* em idiomas/ (as mesmas de core/dnv/areia.py)


@dataclass(frozen=True)
class Abertura:
    """O resultado da janela: V_c [m/s], a carga em g/s, a célula da tabela (linha da carga, coluna da V_c; a
    coluna é None quando V_c > 400 m/s) e a abertura mínima [% do Cv máximo da gaiola] ou None fora da tabela."""

    v_c: float
    carga_g_s: float
    linha: int
    coluna: int | None
    abertura: float | None
    avisos: list[Aviso] = field(default_factory=list)


def velocidade_estrangulamento(p1_pa: float, p2_pa: float, rho1_m: float, rho2_m: float) -> float:
    """Figura 4-8 — V_c [m/s]."""
    return velocidade_por_queda(exigir_finito_dp(p1_pa, p2_pa), rho1_m, rho2_m)


def velocidade_por_queda(dp_pa: float, rho1_m: float, rho2_m: float) -> float:
    """Figura 4-8 — V_c [m/s] pela queda de pressão P1 − P2 = `dp_pa` [Pa] (≥ 0): a mesma expressão, que só depende
    de P1 e P2 pela diferença (o gráfico de V_c contra a queda, core/dnv/choke_graficos.py)."""
    dp = exigir_nao_negativo("P1-P2", dp_pa)
    return math.sqrt(4.0 * dp / (exigir_positivo("rho_1,m", rho1_m) + exigir_positivo("rho_2,m", rho2_m)))


def queda_por_velocidade(v_c: float, rho1_m: float, rho2_m: float) -> float:
    """A inversa da Figura 4-8: a queda P1 − P2 [Pa] que dá a V_c [m/s] com ρ_1,m e ρ_2,m [kg/m³]:
        P1 − P2 = V_c² · (ρ_1,m + ρ_2,m) / 4."""
    v = exigir_nao_negativo("V_c", v_c)
    return v * v * (exigir_positivo("rho_1,m", rho1_m) + exigir_positivo("rho_2,m", rho2_m)) / 4.0


def exigir_finito_dp(p1_pa: float, p2_pa: float) -> float:
    p1, p2 = exigir_positivo("P1", p1_pa), exigir_positivo("P2", p2_pa)
    return exigir_nao_negativo("P1-P2", p1 - p2)


def celula(v_c: float, carga_g_s: float) -> tuple[int, int | None]:
    """A célula da tabela da Figura 4-8: (a linha da carga, a coluna da V_c), com as fronteiras da D-2026-12-17-2
    (cada faixa fecha embaixo e abre em cima; a última coluna fecha em 400 m/s). A coluna é None se V_c > 400."""
    v_c, carga = exigir_nao_negativo("V_c", v_c), exigir_nao_negativo("carga", carga_g_s)
    linha = 0 if carga < FAIXAS_CARGA[0] else 1 if carga < FAIXAS_CARGA[1] else 2
    if v_c > FAIXAS_VC[-1]:
        return linha, None
    coluna = next(i for i, teto in enumerate(FAIXAS_VC) if v_c < teto or i == len(FAIXAS_VC) - 1)
    return linha, coluna


def abertura_minima(v_c: float, carga_g_s: float) -> tuple[float | None, list[Aviso]]:
    """A abertura mínima [% do Cv máximo] da Figura 4-8, ou None fora da tabela (com o aviso)."""
    linha, coluna = celula(v_c, carga_g_s)
    if coluna is None:
        return None, [Aviso("aviso.choke_vc_fora", {"valor": float(v_c), "maximo": FAIXAS_VC[-1]})]
    return TABELA_4_8[linha][coluna], [Aviso("aviso.choke_exemplo", {})]


def carga_em_g_s(valor: float, unidade: str) -> float:
    """A carga de areia em g/s, a unidade em que a tabela da Figura 4-8 é lida.
    g/s: o próprio valor · kg/s: × 1000 · ton/ano: × 1000 kg/ton × 1000 g/kg ÷ (3600 · 24 · 365) s/ano."""
    v = exigir_nao_negativo("carga", valor)
    if unidade == "g_s":
        return v
    if unidade == "kg_s":
        return v * G_POR_KG
    if unidade == "ton_ano":
        return v * KG_POR_TON * G_POR_KG / SEGUNDOS_POR_ANO
    raise ErroEntrada("erro.choke_unidade_desconhecida", chave=unidade)


def calcular(p1_bara: float, p2_bara: float, rho1_m: float, rho2_m: float, carga: float,
             unidade: str) -> Abertura:
    """A janela da abertura de choke (Figura 4-8): P1 e P2 [bara] a montante e a jusante, ρ_1,m e ρ_2,m [kg/m³] as
    massas específicas da mistura a montante e a jusante, a carga de areia na `unidade` (UNIDADES_CARGA).
    P1 < P2 é recusado (ErroEntrada); V_c > 400 m/s dá a abertura None com o aviso."""
    p1, p2 = exigir_positivo("P1", p1_bara), exigir_positivo("P2", p2_bara)
    exigir_nao_negativo("P1-P2", p1 - p2)
    carga_g_s = carga_em_g_s(carga, unidade)
    v_c = velocidade_estrangulamento(p1 * PA_POR_BAR, p2 * PA_POR_BAR, rho1_m, rho2_m)
    linha, coluna = celula(v_c, carga_g_s)
    abertura, avisos = abertura_minima(v_c, carga_g_s)
    return Abertura(v_c=v_c, carga_g_s=carga_g_s, linha=linha, coluna=coluna, abertura=abertura, avisos=avisos)
