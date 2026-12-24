"""A TURBULÊNCIA QUE UM GRÃO ENCONTRA PELO CAMINHO: a parte sorteada da velocidade do fluido, u' = σ·s, com σ = √(2k/3).

A EQUAÇÃO de s, por direção, é a de Langevin normalizada (Bocksell e Loth, 2006; Dehbi, 2008):
    ds = −s/T·dt + √(2/T)·dW + ∇σ/(1 + m·τ/T)·dt
s tem média 0 e variância 1, e esquece-se do que era num tempo T. A última parte é a que falta aos redemoinhos sorteados um a um (Gosman e Ioannides,
1983): quem anda com o fluido vai em média para onde a turbulência é mais forte, na medida certa para não se juntar onde ela é mais fraca. Sem ela um
grão fino, que devia ficar espalhado por igual, junta-se perto da parede: um erro da conta, e não da areia (MacInnes e Bracco, 1992; Mofakham e
Ahmadi, 2020, que comparam as duas contas com simulação direta e com ensaios). Com ela a solução espalhada por igual, com s normal, cumpre a equação
de Fokker e Planck ao certo quando m·τ = 0 (a condição de Thomson, 1987). Um grão com inércia acompanha só a parte 1/(1 + m·τ/T) do fluido, e junta-se
de verdade onde o fluido muda depressa: com σ igual e o caminho de parada curto, a concentração dele é proporcional a 1 + m·τ/T.

O TEMPO. O de quem anda com o fluido é T_L = t_e/2, com t_e = l_e/σ e l_e = C_µ^½·k^(3/2)/ε. Ele espalha-se com o coeficiente σ²·T_L, e a
viscosidade turbulenta dividida por ele, o número de Schmidt, é 3·C_µ^½/√1.5 = 0.73, perto do 0.84 da região logarítmica de um tubo (Pirozzoli, 2023).
Com o C_µ^¾ de outros trabalhos no lugar do C_µ^½ ele seria 1.34, e a areia se espalharia de menos. Um grão muito pesado só sente o produto σ²·T, o
que este número fixa.
Um grão que o fluido não leva atravessa os redemoinhos, e o fluido em volta dele muda mais depressa (Csanady, 1963; Minier e Peirano, 2001). Com w a
velocidade média do fluido menos a do grão, sem o que a turbulência lhe deu, e ζ = |w|/σ:
    na direção de w     T = T_L/√(1 + ζ²)
    de lado             T = T_L/√(1 + 4·ζ²)
o 4 é o da continuidade: de lado, um redemoinho tem metade do comprimento.

O PASSO. Com T, σ e ∇σ constantes a equação tem solução exata, seja qual for Δt/T (Gillespie, 1996): o valor de s no fim do passo e a média dele no
passo são duas normais com a covariância conhecida. O grão sente a média, e o espalhamento sai certo também quando o passo é mais longo que T.
"""
from __future__ import annotations

import math

import numpy as np

from core.cfd.contorno import C_MU

DO_TEMPO = 0.5 * math.sqrt(1.5 * C_MU)          # T_L/(k/ε)
DE_LADO = 4.0
CURTO = 1.0e-3                                  # abaixo deste Δt/T a variância da média sai da série: a conta direta perderia os algarismos
SEM_MEMORIA = 1.0e12                            # o maior Δt/T: na parede T é zero


def tempos(sigma: np.ndarray, t_l: np.ndarray, w: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """T na direção da velocidade relativa e de lado; `w`: o módulo dela."""
    return tuple(np.divide(sigma * t_l, np.hypot(sigma, vezes * w), out=np.zeros(len(sigma)), where=sigma > 0.0)
                 for vezes in (1.0, math.sqrt(DE_LADO)))


def passo(s: np.ndarray, para: np.ndarray, r: np.ndarray, z: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """O fim do passo e a média nele, a partir de `s`. `para`: o valor para que s tende, T·(a deriva); `r`: Δt/T; `z`: (2, …) normais."""
    r = np.clip(r, 0.0, SEM_MEMORIA)
    q = -np.expm1(-r)                                                            # 1 − e^(−r)
    longo = np.maximum(r, CURTO)
    do_fim = np.sqrt(q * (2.0 - q))                                              # o desvio padrão de s no fim do passo
    da_media = np.where(r < CURTO, r * (2.0 / 3.0 - r / 2.0 + 7.0 * r ** 2 / 30.0 - r ** 3 / 12.0), (2.0 * longo - 2.0 * q - q * q) / longo ** 2)
    # a parte da média que vai com o fim do passo: a covariância q²/r dividida pelo desvio dele
    juntas = np.sqrt(q / (2.0 - q)) * np.divide(q, r, out=np.ones_like(q), where=r > 0.0)
    so_dela = np.sqrt(np.maximum(da_media - juntas ** 2, 0.0))
    lembra = np.divide(q, r, out=np.ones_like(q), where=r > 0.0)
    return para + (s - para) * (1.0 - q) + do_fim * z[0], para + (s - para) * lembra + juntas * z[0] + so_dela * z[1]
