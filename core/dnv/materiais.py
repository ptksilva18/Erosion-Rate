"""Os materiais-alvo da Tabela 3-2 da DNV-RP-O501 (agente erosivo: areia de quartzo semi-redonda/angular).

Cada linha: a densidade ρt [kg/m³], a constante de erosão K [(m/s)^-n], o expoente de velocidade n [-] e a
dependência de ângulo (dúctil → Eq. 3.3, frágil → Eq. 3.4). Valores lidos na página renderizada da norma
(p. 27–28). A secção 3.2 lembra que, abaixo de 100 m/s, a resistência à erosão dos aços usuais (e das ligas de
níquel) varia ±25 % em torno destes valores.

As chaves (`aco_carbono`, …) são estáveis: o arquivo do projeto grava a chave, não o rótulo. O rótulo de cada
material é traduzido em idiomas/ (chave `material.<chave>`). Na linha das ligas de níquel a norma usa uma marca
registrada como nome; a tela diz «liga de níquel» (remember.md, regra 8), com a mesma densidade 8440 kg/m³.

Um material FORA da tabela é o do usuário (a chave USUARIO, D-2026-12-21-7): os números dele vão no Caso, e quem o
monta é core/dnv/material_alvo.py. A tabela daqui não muda, e `material(chave)` continua só a biblioteca.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from core.dnv.avisos import ErroEntrada


class Ductilidade(str, Enum):
    DUCTIL = "ductil"
    FRAGIL = "fragil"


class Grupo(str, Enum):
    ACO = "aco"                    # «Steel grades»
    ALTERNATIVO = "alternativo"    # «Alternative materials»
    FRAGIL = "fragil"              # «Brittle materials»
    USUARIO = "usuario"            # fora da Tabela 3-2: os números são do usuário (core/dnv/material_alvo.py)


@dataclass(frozen=True)
class Material:
    chave: str
    grupo: Grupo
    rho_t: float      # [kg/m³]
    k: float          # [(m/s)^-n]
    n: float          # [-]
    ductilidade: Ductilidade


_D, _F = Ductilidade.DUCTIL, Ductilidade.FRAGIL

TABELA_3_2: tuple[Material, ...] = (
    # Steel grades — K e n partilhados pelas quatro linhas
    Material("aco_carbono", Grupo.ACO, 7800.0, 2.0e-09, 2.6, _D),
    Material("duplex", Grupo.ACO, 7850.0, 2.0e-09, 2.6, _D),
    Material("ss316", Grupo.ACO, 8000.0, 2.0e-09, 2.6, _D),
    Material("liga_niquel", Grupo.ACO, 8440.0, 2.0e-09, 2.6, _D),
    # Alternative materials
    Material("grp_epoxi", Grupo.ALTERNATIVO, 1800.0, 3.0e-10, 3.6, _D),
    Material("grp_vinil_ester", Grupo.ALTERNATIVO, 1800.0, 6.0e-10, 3.6, _D),
    Material("pead", Grupo.ALTERNATIVO, 1150.0, 3.5e-09, 2.9, _D),
    Material("aluminio", Grupo.ALTERNATIVO, 2700.0, 5.8e-09, 2.3, _D),
    # Brittle materials
    Material("wc_dc05", Grupo.FRAGIL, 15250.0, 1.1e-10, 2.3, _F),
    Material("wc_cs10", Grupo.FRAGIL, 14800.0, 3.2e-10, 2.2, _F),
    Material("wc_cr37", Grupo.FRAGIL, 14600.0, 8.8e-11, 2.5, _F),
    Material("al2o3_95", Grupo.FRAGIL, 3700.0, 6.8e-08, 2.0, _F),
    Material("al2o3_995", Grupo.FRAGIL, 3700.0, 9.5e-07, 1.2, _F),
    Material("zirconia_psz", Grupo.FRAGIL, 5700.0, 4.1e-09, 2.5, _F),
    Material("zirconia_zro2_y3", Grupo.FRAGIL, 6070.0, 4.0e-11, 2.7, _F),
    Material("sic", Grupo.FRAGIL, 3100.0, 6.5e-09, 1.9, _F),
    Material("si3n4", Grupo.FRAGIL, 3200.0, 2.0e-10, 2.0, _F),
    Material("tib2", Grupo.FRAGIL, 4520.0, 9.3e-09, 1.9, _F),
    Material("b4c", Grupo.FRAGIL, 2500.0, 3.0e-08, 0.9, _F),
    Material("sisic", Grupo.FRAGIL, 3100.0, 7.4e-11, 2.7, _F),
)

_POR_CHAVE = {m.chave: m for m in TABELA_3_2}
CHAVES: tuple[str, ...] = tuple(m.chave for m in TABELA_3_2)
PADRAO = "aco_carbono"
USUARIO = "usuario"   # a chave do material do usuário num Caso: não é da biblioteca, e por isso não está em CHAVES


def material(chave: str) -> Material:
    try:
        return _POR_CHAVE[chave]
    except KeyError:
        raise ErroEntrada("erro.material_desconhecido", chave=chave) from None


def e_aco(m: Material) -> bool:
    """Os quatro aços da Tabela 3-2 (K = 2.0E-09, n = 2.6) — os modelos empíricos da secção 4 foram
    estabelecidos para tubulação de aço."""
    return m.grupo is Grupo.ACO
