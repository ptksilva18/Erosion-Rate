"""O mesmo caso com TODAS as vazões multiplicadas por um fator: a mesma linha produzindo mais ou menos, com a mesma
mistura. V_m é proporcional ao fator e ρ_m e μ_m não mudam:
  - `velocidades` (DNV-RP-O501, Eq. 4.6): V_l^s e V_g^s × fator;
  - `vazoes` (Eq. 4.7 e 4.8, depois a 4.6): as vazões mássicas m_l e m_g × fator;
  - `black_oil` (Eq. 4.14 e 4.16): a vazão de óleo Q_o × fator, com o mesmo corte de água, RGO, P e T — as vazões de
    água e de gás são proporcionais à de óleo.
Nas Eq. 4.9, 4.10, 4.17 e 4.18 (ρ_m e μ_m) o fator aparece em cima e embaixo e cancela.
Serve aos gráficos «contra a velocidade» das análises que partem de um caso (core/dnv/sonda_inversa.py,
core/dnv/gestao_areia.py): cada ponto é a conta inteira do executor no caso escalado, não uma lei simplificada.
A carga de areia do caso fica como está (o ppm dela, se for a unidade escolhida, muda a massa com a vazão).
"""
from __future__ import annotations

import dataclasses

from core.dnv.avisos import exigir_positivo
from core.dnv.caso import Caso

CAMPOS_VAZAO: dict[str, tuple[str, ...]] = {
    "velocidades": ("v_ls", "v_gs"),
    "vazoes": ("m_l", "m_g"),
    "black_oil": ("q_o",),
}


def escalar(caso: Caso, fator: float) -> Caso:
    f = exigir_positivo("fator", fator)
    return dataclasses.replace(caso, **{campo: getattr(caso, campo) * f for campo in CAMPOS_VAZAO[caso.modo_fluido]})
