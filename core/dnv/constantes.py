"""As constantes numéricas da DNV-RP-O501, cada uma com a sua origem.

Decisão (docs/DECISOES.md, D-2026-12-17-2): o fator de conversão C_unit é DEFINIDO na norma como o produto
1000 · 3600 · 24 · 365 (Eq. 4.24, 4.33, 4.46, 4.54, 4.60); o «= 3.15·10^10» impresso ao lado é o produto
arredondado para exibição. Usa-se o produto exato (3.1536·10^10). O mesmo vale para o 3.15·10^4 da Eq. 4.63
(= 3600 · 24 · 365 / 1000).
"""
from __future__ import annotations

# ---- tempo e unidades ------------------------------------------------------------------------------
SEGUNDOS_POR_ANO: float = 3600.0 * 24.0 * 365.0
"""O ano da norma: 365 dias (o produto 3600 · 24 · 365 das Eq. 4.24 e 4.63)."""

MM_POR_M: float = 1000.0
KG_POR_TON: float = 1000.0

C_UNIT: float = MM_POR_M * SEGUNDOS_POR_ANO
"""Eq. 4.24 / 4.33 / 4.46 / 4.54 / 4.60 — converte m/s em mm/ano: 1000 · 3600 · 24 · 365."""

C_UNIT_SONDA: float = SEGUNDOS_POR_ANO / KG_POR_TON
"""Eq. 4.63 — converte (mm/ano) / (mm/ton) = ton/ano em kg/s: 3600 · 24 · 365 / 1000."""

FATOR_MM_POR_TON: float = MM_POR_M * KG_POR_TON
"""O 10^6 das Eq. 4.34, 4.47, 4.55, 4.61 — converte m/kg em mm/ton."""

FATOR_MM_POR_KG_M: float = MM_POR_M
"""O 10^3 das Eq. 4.36, 4.49, 4.57 — (m/kg) · kg = m, e m → mm."""

PPM: float = 1.0e-6
"""O 10^-6 das Eq. 4.19 e 4.20."""

# ---- o modelo black oil (Tabela 4-3) ----------------------------------------------------------------
P0_BARA: float = 1.0
"""Tabela 4-3 — pressão na condição padrão [bara]."""

T0_K: float = 288.9
"""Tabela 4-3 — temperatura na condição padrão [K]."""

R_UNIVERSAL: float = 8314.0
"""Tabela 4-3 — constante universal dos gases. A tabela imprime a unidade «J/kgK»; com a massa molar em
kg/kmol (Tabela 4-3, MW) a unidade coerente é J/(kmol·K), que é o valor 8314 da constante universal."""

PA_POR_BAR: float = 1.0e5
"""O 10^5 da Eq. 4.17 — converte bar em Pa."""

BLACK_OIL_PADRAO = {
    "rho_o": 800.0,   # Tabela 4-3 — densidade do óleo na condição padrão [kg/m³], padrão 800
    "rho_w": 1000.0,  # Tabela 4-3 — densidade da água na condição padrão [kg/m³], padrão 1000
    "mw": 20.0,       # Tabela 4-3 — massa molar do gás [kg/kmol], padrão 20
    "z": 0.9,         # Tabela 4-3 — fator de compressibilidade do gás [-], padrão 0.9
}

# ---- a função de ângulo dos materiais dúcteis (Eq. 3.3) ---------------------------------------------
DUCTIL_A: float = 0.6
DUCTIL_B: float = 7.2
DUCTIL_C: float = 20.0
DUCTIL_K: float = 0.6
