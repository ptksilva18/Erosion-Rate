"""O estado do escoamento que os modelos de componente usam, montado por um de três caminhos da secção 4.4.2:

    por_velocidades  — V_ls e V_gs dadas, com as propriedades de cada fase (Eq. 4.6, 4.9–4.11)
    por_vazoes       — m_l e m_g dadas [kg/s] (Eq. 4.7, 4.8 → 4.6, 4.9–4.11)
    por_black_oil    — Tabela 4-3 e Eq. 4.12–4.18

Em todos: U_p = V_m (Eq. 4.6) e a vazão real Q_m = V_m · A_pipe (Eq. 4.16 invertida) — a de que a Eq. 4.20 e a
galeria de choke (Tabela 4-5) precisam. A conferência da Tabela 4-1 (fluido) sai junto, como avisos.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from core.dnv.avisos import Aviso, ErroEntrada, exigir_nao_negativo, exigir_positivo
from core.dnv.escoamento import black_oil, mistura, superficial
from core.dnv.limites import conferir_fluido


@dataclass(frozen=True)
class EstadoEscoamento:
    d: float            # diâmetro interno [m]
    v_ls: float         # [m/s]
    v_gs: float         # [m/s]
    v_m: float          # Eq. 4.6 / 4.16 [m/s] (= U_p)
    rho_m: float        # Eq. 4.9 / 4.17 [kg/m³]
    mu_m: float         # Eq. 4.10 / 4.18 [kg/(m·s)]
    nu_m: float         # Eq. 4.11 [m²/s]
    q_m: float          # vazão real [m³/s]
    origem: str         # "velocidades" | "vazoes" | "black_oil"
    rho_l: float | None = None     # a densidade do líquido e a do gás de que ρ_m saiu [kg/m³]; None na fase que não se deu
    rho_g: float | None = None
    avisos: tuple[Aviso, ...] = field(default_factory=tuple)

    @property
    def u_p(self) -> float:
        """Eq. 4.6 — a velocidade característica de impacto."""
        return self.v_m


def _montar(d: float, v_ls: float, v_gs: float, rho_l: float | None, rho_g: float | None,
            mu_l: float | None, mu_g: float | None, origem: str) -> EstadoEscoamento:
    v_m = superficial.velocidade_mistura(v_ls, v_gs)
    rho_m = mistura.densidade_mistura(rho_l, v_ls, rho_g, v_gs)
    mu_m = mistura.viscosidade_mistura(mu_l, v_ls, mu_g, v_gs)
    nu_m = mistura.viscosidade_cinematica(mu_m, rho_m)
    q_m = v_m * black_oil.area_tubo(d)
    avisos = tuple(conferir_fluido(v_ls, v_gs, rho_l, rho_g, mu_l, mu_g))
    return EstadoEscoamento(d, v_ls, v_gs, v_m, rho_m, mu_m, nu_m, q_m, origem, rho_l, rho_g, avisos)


def por_velocidades(d: float, v_ls: float, v_gs: float, rho_l: float | None, rho_g: float | None,
                    mu_l: float | None, mu_g: float | None) -> EstadoEscoamento:
    exigir_positivo("D", d)
    return _montar(d, v_ls, v_gs, rho_l, rho_g, mu_l, mu_g, "velocidades")


def por_vazoes(d: float, m_l: float, m_g: float, rho_l: float | None, rho_g: float | None,
               mu_l: float | None, mu_g: float | None) -> EstadoEscoamento:
    exigir_positivo("D", d)
    m_l, m_g = exigir_nao_negativo("m_l", m_l), exigir_nao_negativo("m_g", m_g)
    v_ls = v_gs = 0.0
    if m_l > 0.0:
        if rho_l is None:
            raise ErroEntrada("erro.falta_propriedade", nome="rho_l")
        v_ls = superficial.v_ls_de_vazao_massica(m_l, rho_l, d)
    if m_g > 0.0:
        if rho_g is None:
            raise ErroEntrada("erro.falta_propriedade", nome="rho_g")
        v_gs = superficial.v_gs_de_vazao_massica(m_g, rho_g, d)
    return _montar(d, v_ls, v_gs, rho_l, rho_g, mu_l, mu_g, "vazoes")


def por_black_oil(entrada: black_oil.EntradaBlackOil) -> EstadoEscoamento:
    s = black_oil.calcular(entrada)
    nu_m = mistura.viscosidade_cinematica(s.mu_m, s.rho_m)
    avisos = tuple(conferir_fluido(s.v_ls, s.v_gs, s.rho_l, s.rho_g, s.mu_l, entrada.mu_g))
    return EstadoEscoamento(entrada.d, s.v_ls, s.v_gs, s.v_m, s.rho_m, s.mu_m, nu_m, s.q_m, "black_oil", s.rho_l, s.rho_g, avisos)
