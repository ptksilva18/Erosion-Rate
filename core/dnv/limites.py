"""Os limites de aplicação dos modelos — DNV-RP-O501, secção 4.2, Tabela 4-1.

A norma diz que a aplicação «should be limited» a estas faixas: fora delas a conta segue, com um AVISO por
parâmetro (nunca em silêncio). Propriedades de uma fase ausente (líquido com V_ls = 0, gás com V_gs = 0) não
entram na conta da mistura (Eq. 4.9/4.10) e por isso não são conferidas.

A secção 4.2 também diz que acima de ~500 ppmV os modelos podem ser conservadores (interação partícula-
partícula); isso é o limite «Particle concentration» abaixo.

`fora_de_faixa` diz se os avisos de uma conta trazem um valor fora de uma faixa: os gráficos que varrem uma entrada contam
com ela os pontos que a curva mostra e o modelo não cobre (D-2026-12-22-1 e D-2026-12-22-2).
"""
from __future__ import annotations

from collections.abc import Iterable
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


# os avisos de um valor fora de uma faixa: a Tabela 4-1, a de um componente (4.9, 4.10 e 4.11) ou a do ensaio do material
FORA_DE_FAIXA = frozenset(("aviso.fora_tabela_4_1", "aviso.reducao_angulo", "aviso.sonda_angulo", "aviso.flexivel_r_maximo",
                           "aviso.material.fora_do_ensaio"))


def fora_de_faixa(avisos: Iterable[Aviso]) -> bool:
    """Se algum dos avisos é o de um valor fora de uma faixa."""
    return any(a.chave in FORA_DE_FAIXA for a in avisos)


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
