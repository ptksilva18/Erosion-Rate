"""Os agentes erosivos: a areia de quartzo (a base dos modelos) e os outros da secção 5 (Tabelas 5-1 e 5-2).

Tabela 5-1: a densidade de cada agente. Tabela 5-2: a constante K para AÇO como alvo — a norma só dá orientação
para aço («Erosion of steel by …»). Por isso, com um agente que não é quartzo e um alvo que não é aço, a conta
é recusada: a norma não tem dado para isso, e inventar um fator seria simplificação.

Os sólidos não erosivos da secção 3.1.4 (sal, argila/silte: Mohs < 3) não entram: a norma os considera não
erosivos ao aço abaixo de 100 m/s de velocidade de escoamento.
"""
from __future__ import annotations

from dataclasses import dataclass

from core.dnv.avisos import ErroEntrada
from core.dnv.materiais import Material, e_aco


@dataclass(frozen=True)
class Agente:
    chave: str
    rho_p: float | None   # Tabela 5-1 [kg/m³]; None = a norma não dá (cascalho metálico: entrada do usuário)
    k_aco: float | None   # Tabela 5-2 [(m/s)^-n] para alvo de aço; None = o K da Tabela 3-2 (como quartzo)


TABELA_5 = (
    Agente("quartzo", 2650.0, None),
    Agente("calcita", 2710.0, 4.0e-11),
    Agente("barita", 4400.0, 4.0e-11),
    Agente("propante_inteiro", 2710.0, 2.0e-09),
    Agente("propante_triturado", 2710.0, 6.0e-09),
    Agente("cavaco_metalico", None, None),  # «may conservatively be assumed as for quartz sand»
)
_POR_CHAVE = {a.chave: a for a in TABELA_5}
CHAVES = tuple(a.chave for a in TABELA_5)
PADRAO = "quartzo"


def agente(chave: str) -> Agente:
    try:
        return _POR_CHAVE[chave]
    except KeyError:
        raise ErroEntrada("erro.agente_desconhecido", chave=chave) from None


def k_efetivo(ag: Agente, alvo: Material) -> float:
    """O K a usar: o da Tabela 3-2 para quartzo (e cavaco metálico); o da Tabela 5-2 para os outros, só com
    alvo de aço. O expoente n e a densidade ρt continuam os do material (Tabela 3-2)."""
    if ag.chave in ("quartzo", "cavaco_metalico"):
        return alvo.k
    if not e_aco(alvo):
        raise ErroEntrada("erro.agente_sem_dado_para_material", agente=ag.chave, material=alvo.chave)
    assert ag.k_aco is not None
    return ag.k_aco
