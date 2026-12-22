"""Os agentes erosivos: a areia de quartzo (a base dos modelos) e os outros da secção 5 (Tabelas 5-1 e 5-2).

Tabela 5-1: a densidade de cada agente. Tabela 5-2: a constante K para AÇO como alvo — a norma só dá orientação
para aço («Erosion of steel by …»). Por isso, com um agente que não é quartzo e um alvo que não é aço, a conta
é recusada: a norma não tem dado para isso, e inventar um fator seria simplificação. O cavaco metálico está na mesma
Tabela 5-2 e também só tem orientação para aço («conservatively … as for quartz sand»): sobre outro material da biblioteca
é recusado como os outros (D-2026-12-17-2, leitura 11; D-2026-12-22-1). O material do usuário pode ser um aço, e o programa
não o sabe: com o cavaco a conta sai, com o K do material, e um aviso pede a conferência (core/dnv/material_alvo.py).

Os sólidos não erosivos da secção 3.1.4 (sal, argila/silte: Mohs < 3) não entram: a norma os considera não
erosivos ao aço abaixo de 100 m/s de velocidade de escoamento.
"""
from __future__ import annotations

from dataclasses import dataclass

from core.dnv.avisos import ErroEntrada
from core.dnv.materiais import Grupo, Material, e_aco


@dataclass(frozen=True)
class Agente:
    chave: str
    rho_p: float | None   # Tabela 5-1 [kg/m³]; None = a norma não dá (cascalho metálico: entrada do usuário)
    k_aco: float | None   # Tabela 5-2 [(m/s)^-n] para alvo de aço; None = o K do material (como quartzo)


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
    """O K a usar: com quartzo, o do material (Tabela 3-2); com cavaco metálico, também, mas só num aço ou no material do
    usuário; com os outros, o da Tabela 5-2, só com alvo de aço. O expoente n e a densidade ρt continuam os do material."""
    if ag.chave == PADRAO:
        return alvo.k
    if not e_aco(alvo) and not (ag.k_aco is None and alvo.grupo is Grupo.USUARIO):
        raise ErroEntrada("erro.agente_sem_dado_para_material", agente=ag.chave, material=alvo.chave)
    return alvo.k if ag.k_aco is None else ag.k_aco
