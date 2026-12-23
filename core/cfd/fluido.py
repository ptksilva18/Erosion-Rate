"""O FLUIDO da simulação: o da análise de erosão de baixo, um só (a mistura; a referência de cálculo, Apêndice C, C.3 e C.7), com a
densidade e a viscosidade dela, e duas escolhas que dependem dele: o modelo de turbulência e se o fluido incompressível serve.

O MODELO. A equação do escoamento é a de Navier-Stokes em média de Reynolds (C.1), com o modelo k-ω SST (Menter, 1994; Menter, Kuntz
e Langtry, 2003). «Automático» usa o Reynolds do tubo mais estreito e do mais largo do domínio: laminar quando nenhum passa de
RE_LAMINAR = 2300, turbulento nos outros casos. Entre 2300 e 4000 nenhum dos dois descreve o escoamento, e sai um aviso.

O MACH. O solver trata o fluido como incompressível. Numa mistura homogênea de gás e líquido, com o mesmo α = V_gs/(V_ls + V_gs) da
densidade da mistura, o som anda a (Wood, 1930)
    1/(ρ_m·c²) = α/K_g + (1 − α)/K_l
em que K é o módulo de compressão de cada fase. Aqui K_g = P, o de um gás ideal a temperatura constante, e o termo do líquido fica de
fora (K_l é da ordem de 10⁹ Pa: a 100 bara e com metade de gás, ele é um centésimo do outro; a análise não o tem):
    Ma = U/c = U·√(α·ρ_m/P)
As gotas trocam calor com o gás e seguram a temperatura dele; sem elas, a compressão do gás é adiabática e K_g = γ·P: o Mach de verdade
é então √γ vezes menor. A conta fica do lado de quem avisa cedo. Num gás de fator Z que varia com a pressão, K_g = P/(1 − (P/Z)·∂Z/∂P), que
a análise não tem.
U é a velocidade média no diâmetro mais estreito. Acima de MACH_MAXIMO = 0.3 a densidade muda mais de Ma²/2 = 4.5 % entre o fluido
que corre e o que para na parede, e sai um aviso. Depois da simulação, a mudança de densidade no domínio sai da pressão calculada
(core/cfd/resultado_escoamento.py).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from core.cfd.caso_escoamento import AUTOMATICO, K_OMEGA_SST, LAMINAR, CasoEscoamento
from core.dnv.avisos import Aviso
from core.dnv.escoamento.estado import EstadoEscoamento

RE_LAMINAR = 2300.0
RE_TURBULENTO = 4000.0
MACH_MAXIMO = 0.3
PA_POR_BAR = 1.0e5


@dataclass(frozen=True)
class Fluido:
    rho: float                 # [kg/m³]
    mu: float                  # [kg/(m·s)]
    d: float                   # o diâmetro da entrada [m]
    u: float                   # a velocidade média nela [m/s]
    d_minimo: float            # o mais estreito do domínio [m]
    modelo: str                # K_OMEGA_SST ou LAMINAR: o que vai ser resolvido
    alfa_gas: float            # a fração de gás da mistura homogênea [-]
    p: float | None            # a pressão absoluta [Pa]
    avisos: tuple[Aviso, ...] = ()

    @property
    def nu(self) -> float:
        return self.mu / self.rho

    @property
    def re(self) -> float:
        """O Reynolds da entrada."""
        return self.u * self.d / self.nu

    @property
    def u_maxima(self) -> float:
        """A velocidade média no diâmetro mais estreito: a vazão é a mesma."""
        return self.u * (self.d / self.d_minimo) ** 2

    @property
    def re_maximo(self) -> float:
        return self.u_maxima * self.d_minimo / self.nu

    @property
    def mach(self) -> float | None:
        """None sem a pressão."""
        return None if self.p is None else mach(self.u_maxima, self.rho, self.alfa_gas, self.p)


def mach(u: float, rho: float, alfa_gas: float, p: float) -> float:
    """O Mach da mistura homogênea (o docstring do módulo); zero sem gás."""
    return u * math.sqrt(alfa_gas * rho / p)


def do_caso(caso: CasoEscoamento, estado: EstadoEscoamento, d_minimo: float, d_maximo: float,
            p_da_base: float | None) -> Fluido:
    """`estado`: o da análise de erosão, no diâmetro da entrada; `p_da_base`: a pressão dela [Pa], quando tem uma."""
    nu = estado.mu_m / estado.rho_m
    vazao = estado.v_m * estado.d ** 2                        # Re = U·D/ν é maior no diâmetro menor
    re_maior, re_menor = vazao / (d_minimo * nu), vazao / (d_maximo * nu)
    modelo = caso.modelo
    if modelo == AUTOMATICO:
        modelo = LAMINAR if re_maior <= RE_LAMINAR else K_OMEGA_SST
    avisos = []
    if modelo == LAMINAR and re_maior > RE_LAMINAR:
        avisos.append(Aviso("aviso.cfd.laminar_re_alto", {"re": re_maior, "maximo": RE_LAMINAR}))
    if modelo == K_OMEGA_SST and re_menor < RE_TURBULENTO:
        avisos.append(Aviso("aviso.cfd.turbulento_re_baixo", {"re": re_menor, "minimo": RE_TURBULENTO}))
    p = p_da_base if caso.p_bara is None else caso.p_bara * PA_POR_BAR
    alfa = estado.v_gs / (estado.v_ls + estado.v_gs)
    fluido = Fluido(estado.rho_m, estado.mu_m, estado.d, estado.v_m, d_minimo, modelo, alfa, p)
    if alfa > 0.0:
        if p is None:
            avisos.append(Aviso("aviso.cfd.sem_mach"))
        elif fluido.mach > MACH_MAXIMO:
            avisos.append(Aviso("aviso.cfd.mach", {"mach": fluido.mach, "maximo": MACH_MAXIMO}))
    return Fluido(fluido.rho, fluido.mu, fluido.d, fluido.u, d_minimo, modelo, alfa, p, tuple(avisos))
