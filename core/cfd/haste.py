"""A HASTE DE UMA SONDA dentro do tubo: um cilindro reto que entra pela parede na direção do eixo do tubo, com a ponta cortada por um plano. A face da
ponta é o elemento que a sonda expõe à areia: ela olha para montante e faz com o escoamento o ângulo α da análise de erosão. O diâmetro da haste, até onde
ela entra e por que lado são entradas da análise de CFD (core/cfd/caso_cfd.py), porque a de erosão não os tem.

O LADO por onde ela entra conta-se em volta do tubo a partir de cima, no sentido horário de quem olha para jusante; num tubo vertical, a partir do leste
(+x). Num componente calculado sozinho, «cima» é o +z do desenho dele (core/cfd/gravidade.py).

O REFERENCIAL da haste, com a origem no eixo do tubo, na estação dela:
    x    no sentido do escoamento
    y    do eixo do tubo para a parede por onde a haste entra; o eixo dela é o de y
    z    de lado, a direção que falta
Nele, com r o raio da haste e y_t a altura do meio da ponta,
    o plano da ponta       y = y_t − x·tan α
    a haste, um sólido     x² + z² ≤ r²  e  y ≥ y_t − x·tan α
    a normal da ponta, para o fluido     m = (−sen α, −cos α, 0)
O sólido é convexo: de um ponto de fora sai uma só distância, e a menor de três: a do lado do cilindro, onde o ponto dele à mesma altura está na haste; a
do plano, onde o pé da perpendicular cai na ponta; e, no resto, a da borda dela, uma elipse de semieixos r/cos α e r.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from core.dnv.avisos import ErroEntrada
from core.dnv.caso import Caso
from core.geometria.malha3d import Ponto3, diferenca, escalar, norma, soma, unitario, vetorial, vezes

SONDA = "sonda"
CIMA: Ponto3 = (0.0, 0.0, 1.0)
LESTE: Ponto3 = (1.0, 0.0, 0.0)
QUASE_VERTICAL = math.radians(1.0)   # a menos disto da vertical, «cima» não dá uma direção na seção
PASSOS_DA_ELIPSE = 60                # a bisseção: a folga do começo dividida por 2^60 é menor que o arredondamento


@dataclass(frozen=True)
class Haste:
    raio: float                      # [m]
    ponta: float                     # y_t [m]
    angulo_graus: float              # α [°], entre a face da ponta e o escoamento
    giro_graus: float = 0.0          # o lado por onde ela entra [°] (o docstring do módulo)

    @property
    def angulo(self) -> float:
        """[rad]"""
        return math.radians(self.angulo_graus)

    @property
    def inclinacao(self) -> float:
        """tan α."""
        return math.tan(self.angulo)

    @property
    def normal(self) -> np.ndarray:
        """A da ponta, para o fluido."""
        return np.array([-math.sin(self.angulo), -math.cos(self.angulo), 0.0])

    @property
    def area_da_ponta(self) -> float:
        """[m²]"""
        return math.pi * self.raio ** 2 / math.cos(self.angulo)

    @property
    def sobe(self) -> float:
        """Quanto a ponta mais baixa e a mais alta da face passam do meio dela [m]."""
        return self.raio * self.inclinacao

    def direcao(self, t: Ponto3) -> Ponto3:
        """A de +y num tubo de tangente t, unitária."""
        referencia = LESTE if norma(vetorial(t, CIMA)) < math.sin(QUASE_VERTICAL) else CIMA
        de_cima = unitario(diferenca(referencia, vezes(escalar(referencia, t), t)))
        giro = math.radians(self.giro_graus)
        return soma(vezes(math.cos(giro), de_cima), vezes(math.sin(giro), vetorial(t, de_cima)))

    def plano(self, x: np.ndarray) -> np.ndarray:
        """A altura do plano da ponta em x [m]."""
        return self.ponta - self.inclinacao * x

    def area_na_secao(self, x: np.ndarray, raio: np.ndarray) -> np.ndarray:
        """A que ela tapa na seção em x de um tubo de raio `raio` [m²]: a do segmento entre a altura da ponta ali e a parede, na largura 2·w da haste,
            ∫ de −w a w de (√(R² − z²) − y(x)) dz = w·√(R² − w²) + R²·asen(w/R) − 2·w·y(x),   w = √(r² − x²)"""
        w = np.sqrt(np.maximum(self.raio ** 2 - x ** 2, 0.0))
        return w * np.sqrt(raio ** 2 - w ** 2) + raio ** 2 * np.arcsin(w / raio) - 2.0 * w * self.plano(x)

    # ---- a distância --------------------------------------------------------------------------------------------------------------
    def distancia(self, p: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """De cada ponto (n, 3), no referencial da haste: (a distância à superfície dela, negativa dentro; a unitária que aponta da superfície para
        ele)."""
        p = np.asarray(p, dtype=float)
        x, y, z = p.T
        rho, m = np.hypot(x, z), self.normal
        no_plano = m[0] * x + m[1] * (y - self.ponta)                       # a distância ao plano, positiva para fora da haste
        do_lado = rho - self.raio
        radial = np.zeros_like(p)
        fora_do_eixo = rho > 0.0
        radial[fora_do_eixo, 0], radial[fora_do_eixo, 2] = x[fora_do_eixo] / rho[fora_do_eixo], z[fora_do_eixo] / rho[fora_do_eixo]
        radial[~fora_do_eixo, 0] = 1.0
        distancia, normal = do_lado.copy(), radial
        # dentro da haste vale a maior das duas, que ali são negativas
        dentro = (do_lado <= 0.0) & (no_plano <= 0.0)
        pela_ponta = dentro & (no_plano > do_lado)
        # o ponto do lado à mesma altura está na haste
        pe = self.raio * radial[:, 0]
        lado = (do_lado > 0.0) & (y >= self.plano(pe))
        # o pé da perpendicular ao plano está na ponta
        na_ponta = (no_plano > 0.0) & (np.hypot(x - no_plano * m[0], z) <= self.raio)
        pela_ponta |= na_ponta & ~lado
        distancia[pela_ponta], normal[pela_ponta] = no_plano[pela_ponta], m
        borda = ~(dentro | lado | pela_ponta)
        if borda.any():
            d = p[borda] - self.na_borda(p[borda])
            distancia[borda] = np.linalg.norm(d, axis=1)
            perto = distancia[borda] > 0.0
            normal[np.flatnonzero(borda)[perto]] = d[perto] / distancia[borda][perto, None]
        return distancia, normal

    def na_borda(self, p: np.ndarray) -> np.ndarray:
        """O ponto da borda da ponta mais perto de cada um dos `p` (n, 3). No plano dela, com (u, v) as coordenadas do pé da perpendicular nos eixos da
        elipse, ele é (a²·u/(t + a²), b²·v/(t + b²)), com t a maior raiz de (a·u/(t + a²))² + (b·v/(t + b²))² = 1 (Eberly, 2013)."""
        a, b, c, s = self.raio / math.cos(self.angulo), self.raio, math.cos(self.angulo), math.sin(self.angulo)
        u = c * p[:, 0] - s * (p[:, 1] - self.ponta)                        # ao longo da maior descida do plano
        v = p[:, 2]
        # em partes de b, no primeiro quadrante
        k, um, vm = a / b, np.abs(u) / b, np.abs(v) / b
        de, ate = -1.0 + vm, -1.0 + np.hypot(k * um, vm)
        for _ in range(PASSOS_DA_ELIPSE):
            t = (de + ate) / 2.0
            cedo = (k * um / (t + k * k)) ** 2 + _parte(vm, t + 1.0) ** 2 > 1.0
            de, ate = np.where(cedo, t, de), np.where(cedo, ate, t)
        t = (de + ate) / 2.0
        ue, ve = k * k * um / (t + k * k), _parte(vm, t + 1.0)
        # com v = 0 e u perto do centro, a raiz é t = −1, e v sai da elipse
        no_eixo = vm == 0.0
        ue = np.where(no_eixo, np.where(k * um < k * k - 1.0, k * k * um / np.maximum(k * k - 1.0, np.finfo(float).tiny), k), ue)
        ue = np.minimum(ue, k)
        ve = np.where(no_eixo, np.sqrt(np.maximum(1.0 - (ue / k) ** 2, 0.0)), ve)
        ue, ve = np.copysign(ue * b, u), np.copysign(ve * b, v)
        return np.stack([c * ue, self.ponta - s * ue, ve], axis=1)


def _parte(v: np.ndarray, por: np.ndarray) -> np.ndarray:
    return np.divide(v, por, out=np.zeros_like(v), where=por > 0.0)


def do_caso(caso: Caso, diametro: float | None, insercao_d: float, giro_graus: float) -> Haste | None:
    """A de uma análise de erosão de sonda, `caso`, com o diâmetro [m], a distância da parede ao meio da ponta [D] e o lado [°]; None sem o diâmetro."""
    if diametro is None:
        return None
    if not diametro < caso.d:
        raise ErroEntrada("erro.cfd.haste_larga", valor=diametro * 1.0e3, d=caso.d * 1.0e3)
    if not caso.alfa_sonda < 90.0:
        raise ErroEntrada("erro.cfd.haste_sem_corte", valor=caso.alfa_sonda)
    haste = Haste(diametro / 2.0, (0.5 - insercao_d) * caso.d, caso.alfa_sonda, giro_graus)
    # a face da ponta tem de estar toda dentro do tubo: nos dois pontos do plano de simetria a borda dela chega mais perto da parede
    if abs(haste.ponta) + haste.sobe >= caso.d / 2.0:
        raise ErroEntrada("erro.cfd.haste_fora", valor=insercao_d, sobe=haste.sobe * 1.0e3)
    return haste
