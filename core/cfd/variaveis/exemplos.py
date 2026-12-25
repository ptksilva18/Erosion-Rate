"""AS EQUAÇÕES DE EXEMPLO, que a janela oferece como começo de uma nova: as contas que um engenheiro mais pede de um escoamento. O nome de cada uma é o da
língua da tela, pela chave «ui.eq.exemplo.…»; a expressão é a mesma nas três."""
from __future__ import annotations

from core.equacoes import equacao
from core.equacoes.catalogo import Catalogo
from core.equacoes.equacao import Equacao
from core.equacoes.erros import ErroEquacao

EXEMPLOS: dict[str, tuple[str, str]] = {                         # o fim da chave do nome → (a expressão, a unidade em que se mostra)
    "pressao_dinamica": ("0.5*rho*u.mag^2", ""),
    "coeficiente_de_pressao": ("p/(0.5*rho_m*U_m^2)", ""),
    "velocidade_relativa": ("u.mag/U_m", ""),
    "vorticidade": ("curl(u).mag", ""),
    "intensidade_da_turbulencia": ("sqrt(2/3*k)/U_m", ""),
    "razao_de_viscosidades": ("nut/nu_m", ""),
    "densidade_relativa": ("rho/rho_m", ""),
    "coeficiente_de_atrito": ("tau_w.mag/(0.5*rho_m*U_m^2)", ""),
    "tensao_media_no_alvo": ("average(tau_w.mag, target)", ""),
    "erosao_por_ano": ("E_rate", "mm/year"),
    "flutuacao_da_velocidade": ("u.mag - time_average(u.mag)", ""),
    "desvio_da_velocidade": ("time_std(u.mag)/U_m", ""),
    "queda_de_pressao": ("dp", "kPa"),
    "balanco_de_vazao": ("(flow_in - flow_out)/flow_in", ""),
    "stokes": ("rho_p*d_p^2*U_m/(18*mu_m*D)", ""),
}
SO_COMPRESSIVEL = frozenset(("densidade_relativa",))             # com a densidade constante, a conta existe e dá 1 em todo lado


def do_catalogo(catalogo: Catalogo) -> list[str]:
    """Os que servem a uma análise, na ordem de EXEMPLOS."""
    return [chave for chave in EXEMPLOS if _serve(chave, catalogo)]


def _serve(chave: str, catalogo: Catalogo) -> bool:
    if chave in SO_COMPRESSIVEL and catalogo["rho"].fixa:
        return False
    try:
        equacao.conferir(Equacao(chave, *EXEMPLOS[chave]), catalogo)
    except ErroEquacao:
        return False
    return True
