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

Um ponto da curva fora de uma faixa (a de aplicação do modelo, ou a das velocidades do ensaio do material) fica na curva, e
o gráfico diz quantos são (D-2026-12-22-2, como na sensibilidade). A faixa confere-se com a areia que o PONTO mostra, em
ton/ano, e não com a da base: a concentração conferida é a dela.
"""
from __future__ import annotations

import dataclasses
from typing import NamedTuple

from core.dnv import executor, limites
from core.dnv.areia import UnidadeAreia
from core.dnv.avisos import exigir_positivo
from core.dnv.caso import Caso

CAMPOS_VAZAO: dict[str, tuple[str, ...]] = {
    "velocidades": ("v_ls", "v_gs"),
    "vazoes": ("m_l", "m_g"),
    "black_oil": ("q_o",),
}


class PontoVelocidade(NamedTuple):
    """Um ponto de uma curva contra a velocidade."""

    v: float                  # [m/s]
    ton_ano: float | None     # a areia do ponto (None: nada a limita)
    fora_de_faixa: bool


def escalar(caso: Caso, fator: float) -> Caso:
    f = exigir_positivo("fator", fator)
    return dataclasses.replace(caso, **{campo: getattr(caso, campo) * f for campo in CAMPOS_VAZAO[caso.modo_fluido]})


def ponto(caso: Caso, v: float, ton_ano: float | None) -> PontoVelocidade:
    """O ponto do caso já escalado, com a faixa conferida pela conta da areia que ele mostra (sem areia, a do caso)."""
    if ton_ano is not None:
        caso = dataclasses.replace(caso, unidade_areia=UnidadeAreia.TON_ANO.value, carga_areia=ton_ano)
    return PontoVelocidade(v, ton_ano, limites.fora_de_faixa(executor.calcular(caso).avisos))
