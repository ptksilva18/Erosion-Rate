"""Os limites de aplicação dos modelos — DNV-RP-O501, secção 4.2, Tabela 4-1.

A norma diz que a aplicação «should be limited» a estas faixas: fora delas a conta segue, com um AVISO por
parâmetro (nunca em silêncio). Propriedades de uma fase ausente (líquido com V_ls = 0, gás com V_gs = 0) não
entram na conta da mistura (Eq. 4.9/4.10) e por isso não são conferidas.

A secção 4.2 também diz que acima de ~500 ppmV os modelos podem ser conservadores (interação partícula-
partícula); isso é o limite «Particle concentration» abaixo.
"""
from __future__ import annotations

from dataclasses import dataclass

from core.dnv.avisos import Aviso


@dataclass(frozen=True)
class Faixa:
    chave: str      # o nome do parâmetro (idiomas/: «param.<chave>»)
    unidade: str    # a unidade em que o valor é comparado
    minimo: float
    maximo: float


TABELA_4_1: dict[str, Faixa] = {f.chave: f for f in (
    Faixa("d_p_mm", "mm", 0.02, 5.0),
    Faixa("rho_p", "kg/m³", 2000.0, 3000.0),
    Faixa("d", "m", 0.01, 1.0),
    Faixa("r_curvatura", "-", 0.5, 50.0),
    Faixa("rho_t", "kg/m³", 1000.0, 16000.0),
    Faixa("v_ls", "m/s", 0.0, 50.0),
    Faixa("v_gs", "m/s", 0.0, 200.0),
    Faixa("rho_l", "kg/m³", 200.0, 1500.0),
    Faixa("rho_g", "kg/m³", 1.0, 600.0),
    Faixa("mu_l", "kg/ms", 1.0e-05, 1.0e-02),
    Faixa("mu_g", "kg/ms", 1.0e-06, 1.0e-04),
    Faixa("ppmv", "ppmV", 0.0, 500.0),
)}


def conferir(chave: str, valor: float | None) -> list[Aviso]:
    """Um aviso se `valor` sai da faixa da Tabela 4-1; nenhum se está dentro ou se `valor` é None."""
    if valor is None:
        return []
    f = TABELA_4_1[chave]
    if f.minimo <= valor <= f.maximo:
        return []
    return [Aviso("aviso.fora_tabela_4_1", {"param": chave, "valor": valor, "minimo": f.minimo,
                                            "maximo": f.maximo, "unidade": f.unidade})]


def conferir_varios(valores: dict[str, float | None]) -> list[Aviso]:
    avisos: list[Aviso] = []
    for chave in sorted(valores):
        avisos += conferir(chave, valores[chave])
    return avisos


def conferir_fluido(v_ls: float, v_gs: float, rho_l: float | None, rho_g: float | None,
                    mu_l: float | None, mu_g: float | None) -> list[Aviso]:
    """As linhas de fluido da Tabela 4-1; a fase ausente não é conferida."""
    valores: dict[str, float | None] = {"v_ls": v_ls, "v_gs": v_gs}
    if v_ls > 0.0:
        valores |= {"rho_l": rho_l, "mu_l": mu_l}
    if v_gs > 0.0:
        valores |= {"rho_g": rho_g, "mu_g": mu_g}
    return conferir_varios(valores)
