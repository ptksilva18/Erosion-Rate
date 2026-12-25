"""O FLUIDO da simulação: o da análise de erosão de baixo, um só (a mistura; a referência de cálculo, Apêndice C, C.3 e C.7), com a
densidade e a viscosidade dela, e duas escolhas que dependem dele: o modelo de turbulência e se o fluido incompressível serve.

O MODELO. A equação do escoamento é a de Navier-Stokes em média de Reynolds (C.1), com o modelo k-ω SST (Menter, 1994; Menter, Kuntz
e Langtry, 2003). «Automático» usa o Reynolds do tubo mais estreito, o das janelas de um choke e o do tubo mais largo do domínio: laminar quando nenhum passa de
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
U é a velocidade média no lugar mais estreito: o tubo mais fino ou, num choke, as janelas abertas. Acima de MACH_MAXIMO = 0.3 a densidade muda mais de Ma²/2 = 4.5 % entre o fluido
que corre e o que para na parede, e sai um aviso. Depois da simulação, a mudança de densidade no domínio sai da pressão calculada
(core/cfd/resultado_escoamento.py).

O FLUIDO QUE SE COMPRIME, quando pedido, tem a equação de estado e a energia de core/cfd/mistura_compressivel.py, com a pressão e a temperatura na entrada.
O Mach é então o dela: o do lugar mais estreito, sem atrito. Um escoamento que não cabe nele, ou que já entra à velocidade do som, não se simula: é
ErroEntrada, com o quanto falta. Sem gás a densidade não muda, e o fluido fica o incompressível, com um aviso.
A densidade do gás é a da análise de base, e a pressão e a temperatura são dadas à parte: as três têm de ser do mesmo gás. A conta que as liga,
    M/Z = ρ_g·R·T₀/P₀,
a massa molar sobre o fator de compressibilidade, vai para a tela. Num gás natural ela fica entre a do metano comprimido a 1000 bar, com Z perto de 1.5
(16/1.5 = 11), e a do etano perto do ponto crítico (30/0.28 = 107): fora de M_SOBRE_Z, 10 a 100 kg/kmol, sai um aviso.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

from core.cfd import mistura_compressivel
from core.cfd.caso_escoamento import AUTOMATICO, COMPRESSIVEL, K_OMEGA_SST, LAMINAR, CasoEscoamento
from core.cfd.mistura_compressivel import Mistura
from core.dnv.avisos import Aviso, ErroEntrada
from core.dnv.caso import KELVIN_0C
from core.dnv.escoamento.estado import EstadoEscoamento

RE_LAMINAR = 2300.0
RE_TURBULENTO = 4000.0
MACH_MAXIMO = 0.3
GASES = 8314.46261815324            # a constante universal [J/(kmol·K)], a de CODATA 2018
M_SOBRE_Z = (10.0, 100.0)          # [kg/kmol]
PA_POR_BAR = 1.0e5


@dataclass(frozen=True)
class Janelas:
    area: float                # a de todas juntas [m²]
    d: float                   # o diâmetro de uma [m]


@dataclass(frozen=True)
class Fluido:
    rho: float                 # [kg/m³]; num fluido que se comprime, a da entrada
    mu: float                  # [kg/(m·s)]
    d: float                   # o diâmetro da entrada [m]
    u: float                   # a velocidade média nela [m/s]
    d_minimo: float            # o mais estreito do domínio [m]
    modelo: str                # K_OMEGA_SST ou LAMINAR: o que vai ser resolvido
    alfa_gas: float            # a fração de gás da mistura homogênea [-]
    p: float | None            # a pressão absoluta [Pa]
    avisos: tuple[Aviso, ...] = ()
    mistura: Mistura | None = None     # a do fluido que se comprime; None no incompressível
    m_sobre_z: float | None = None     # a massa molar do gás dela sobre o fator de compressibilidade [kg/kmol]
    estreita: float = 1.0              # a área da entrada sobre a do lugar mais estreito por onde a vazão passa inteira

    @property
    def nu(self) -> float:
        return self.mu / self.rho

    @property
    def por_pressao(self) -> float:
        """O que passa a Pa uma pressão ou uma tensão do solver: ele divide as do fluido incompressível pela densidade."""
        return self.rho if self.mistura is None else 1.0

    @property
    def re(self) -> float:
        """O Reynolds da entrada."""
        return self.u * self.d / self.nu

    @property
    def u_maxima(self) -> float:
        """A velocidade média no lugar mais estreito: a vazão é a mesma."""
        return self.u * self.estreita

    @property
    def re_maximo(self) -> float:
        """O do tubo mais estreito."""
        return self.u * (self.d / self.d_minimo) ** 2 * self.d_minimo / self.nu

    @property
    def mach(self) -> float | None:
        """None sem a pressão."""
        if self.mistura is not None:
            return self.mistura.na_area(self.u, self.estreita)[1]
        return None if self.p is None else mach(self.u_maxima, self.rho, self.alfa_gas, self.p)


def mach(u: float, rho: float, alfa_gas: float, p: float) -> float:
    """O Mach da mistura homogênea (o docstring do módulo); zero sem gás."""
    return u * math.sqrt(alfa_gas * rho / p)


def _mistura(caso: CasoEscoamento, estado: EstadoEscoamento, estreita: float, p: float | None, t_da_base: float | None) -> Mistura:
    """`estreita`: a área da entrada sobre a do lugar mais estreito. ErroEntrada quando falta um dado ou o escoamento não cabe."""
    t = t_da_base if caso.t_c is None else caso.t_c + KELVIN_0C
    if p is None:
        raise ErroEntrada("erro.cfd.compressivel_sem_pressao")
    if t is None:
        raise ErroEntrada("erro.cfd.compressivel_sem_temperatura")
    x = estado.rho_g * estado.v_gs / (estado.rho_m * estado.v_m)
    mistura = mistura_compressivel.da_entrada(p, t, estado.rho_g, estado.rho_l if estado.v_ls > 0.0 else None, x, caso.cp_gas, caso.c_liquido)
    if mistura.cp <= mistura.r:                                # um calor específico menor que o de qualquer gás com esta densidade
        raise ErroEntrada("erro.cfd.compressivel_calor", cp=mistura.cp, r=mistura.r)
    entra = estado.v_m / mistura.som(p, t)
    if entra >= 1.0:
        raise ErroEntrada("erro.cfd.entrada_sonica", mach=entra)
    cabe = mistura.vazao_maxima(estado.v_m)
    if cabe < estreita:
        raise ErroEntrada("erro.cfd.garganta_sonica", pedida=estreita, cabe=cabe)
    return mistura


def do_caso(caso: CasoEscoamento, estado: EstadoEscoamento, d_minimo: float, d_maximo: float,
            p_da_base: float | None, t_da_base: float | None = None, janelas: Janelas | None = None) -> Fluido:
    """`estado`: o da análise de erosão, no diâmetro da entrada; `p_da_base` e `t_da_base`: a pressão [Pa] e a temperatura [K] dela, quando as tem;
    `janelas`: as abertas de um choke."""
    nu = estado.mu_m / estado.rho_m
    vazao = estado.v_m * estado.d ** 2                        # Re = U·D/ν é maior no diâmetro menor
    re_maior, re_menor, estreita = vazao / (d_minimo * nu), vazao / (d_maximo * nu), (estado.d / d_minimo) ** 2
    if janelas is not None:
        nas_janelas = math.pi / 4.0 * estado.d ** 2 / janelas.area
        re_maior, estreita = max(re_maior, estado.v_m * nas_janelas * janelas.d / nu), max(estreita, nas_janelas)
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
    comprime, mistura, m_sobre_z = caso.fluido == COMPRESSIVEL, None, None
    if comprime and alfa > 0.0:
        mistura = _mistura(caso, estado, estreita, p, t_da_base)
        m_sobre_z = estado.rho_g * GASES * mistura.t0 / mistura.p0
        if not M_SOBRE_Z[0] <= m_sobre_z <= M_SOBRE_Z[1]:
            avisos.append(Aviso("aviso.cfd.massa_molar", {"valor": m_sobre_z, "minimo": M_SOBRE_Z[0], "maximo": M_SOBRE_Z[1]}))
    elif comprime:
        avisos.append(Aviso("aviso.cfd.compressivel_sem_gas"))
    fluido = Fluido(estado.rho_m, estado.mu_m, estado.d, estado.v_m, d_minimo, modelo, alfa, p, mistura=mistura, m_sobre_z=m_sobre_z,
                    estreita=estreita)
    if alfa > 0.0 and mistura is None:
        if p is None:
            avisos.append(Aviso("aviso.cfd.sem_mach"))
        elif fluido.mach > MACH_MAXIMO:
            avisos.append(Aviso("aviso.cfd.mach", {"mach": fluido.mach, "maximo": MACH_MAXIMO}))
    return replace(fluido, avisos=tuple(avisos))
