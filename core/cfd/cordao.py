"""O CORDÃO de uma solda, por dentro do tubo: em volta dele todo, com o perfil de um arco de círculo (a decisão D-2026-12-22-4).

A análise de erosão tem a altura do cordão, h (o lado de jusante), e o ângulo dele com o escoamento, α (o lado de face), e nenhum
dos dois diz a forma. O arco é a que tem só essas duas medidas: ele sobe da parede com o ângulo α nos dois pés, e a altura no meio
é h. Com ρ o raio do arco e b a largura do cordão ao longo do tubo,

    h = ρ·(1 − cos α),      b = 2·ρ·sen α = 2·h/tan(α/2)
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from core.dnv.componentes.solda import ALFA_PADRAO_GRAUS

SOLDAS = ("solda_face", "solda_jusante")


@dataclass(frozen=True)
class Cordao:
    altura: float            # h [m], maior que zero
    angulo_graus: float      # α [°], entre a parede do tubo e a do cordão no pé

    @property
    def angulo(self) -> float:
        """α [rad]."""
        return math.radians(self.angulo_graus)

    @property
    def raio(self) -> float:
        """ρ [m]; 1 − cos α na forma sem cancelamento."""
        return self.altura / (2.0 * math.sin(self.angulo / 2.0) ** 2)

    @property
    def largura(self) -> float:
        """b [m]."""
        return 2.0 * self.altura / math.tan(self.angulo / 2.0)

    @property
    def comprimento(self) -> float:
        """O do arco [m]."""
        return 2.0 * self.raio * self.angulo

    def perfil(self, passo_graus: float) -> list[tuple[float, float]]:
        """Os pontos (x ao longo do tubo a partir do meio do cordão, altura sobre a parede) [m], do pé de montante ao de jusante,
        em cordas de no máximo `passo_graus`."""
        n = max(2, math.ceil(2.0 * self.angulo_graus / passo_graus))
        lados = [self.angulo * (2.0 * j / n - 1.0) for j in range(n + 1)]
        # ρ·(cos θ − cos α), sem cancelamento: 2·ρ·sen((α + θ)/2)·sen((α − θ)/2)
        return [(self.raio * math.sin(q), 2.0 * self.raio * math.sin((self.angulo + q) / 2.0) * math.sin((self.angulo - q) / 2.0))
                for q in lados]


def do_caso(caso: Caso, altura: float | None, angulo_graus: float | None) -> Cordao | None:
    """O cordão da análise de erosão `caso`, com a altura [m] e o ângulo [°] dela onde não se dá outro; o ângulo que a análise
    não tem é o padrão dela. None com altura zero: a parede ali é a do tubo."""
    h = caso.h_solda if altura is None else altura
    if h == 0.0:
        return None
    if not 2.0 * h < caso.d:
        raise ErroEntrada("erro.cfd.cordao_alto", h=h * 1.0e3, d=caso.d)
    padrao = ALFA_PADRAO_GRAUS if caso.alfa_solda is None else caso.alfa_solda
    return Cordao(h, padrao if angulo_graus is None else angulo_graus)
