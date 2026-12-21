"""A análise «diagnóstico de falha de choke»: dos sintomas observados às causas que os explicam — DNV-RP-O501, secção
4.12.4, Tabela 4-4.

A tabela da norma é uma matriz: cada modo de falha (a causa) e os sintomas que ele dá, com as origens típicas. Aqui só as
CHAVES e as marcas da matriz (os textos, com palavras do programa, em idiomas/). `CERTA` é a marca «x» da tabela e
`POSSIVEL`, a marca entre parênteses «(x)».

O usuário marca os sintomas que viu. O programa lista as causas que explicam pelo menos um deles, na ordem: mais
sintomas observados explicados; no empate, mais marcas CERTA; no empate, a ordem da tabela. Para cada causa ele diz
também o que ela NÃO explica e os sintomas dela que o usuário não marcou (o que ainda se pode conferir no campo). É uma
leitura da matriz, não uma probabilidade: a norma não dá frequências, e nenhuma é inventada aqui.

A limpeza malfeita do poço, origem do objeto preso, está na tabela no título da causa, não na linha das origens.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from core.dnv.avisos import Aviso, ErroEntrada
from core.dnv.entradas import exatas, lista_de_opcoes

CHAVES = ("sintomas",)
SINTOMAS = ("nao_abre", "nao_fecha", "vazao_fechado", "vazao_menor", "vazao_maior", "vazamento")
CERTA, POSSIVEL = "certa", "possivel"
OPOSTOS = ("vazao_menor", "vazao_maior")   # menos e mais vazão que a calculada para a mesma queda de pressão


@dataclass(frozen=True)
class Causa:
    """Uma linha da Tabela 4-4: o modo de falha, os sintomas que ele dá e as origens típicas (vazio: a norma não dá)."""

    chave: str
    sintomas: dict[str, str]          # o sintoma → CERTA ou POSSIVEL
    origens: tuple[str, ...] = ()


CAUSAS = (
    Causa("acionamento", {"nao_abre": CERTA, "nao_fecha": CERTA}),
    Causa("colapso_gaiola", {"nao_abre": CERTA, "nao_fecha": CERTA, "vazao_fechado": CERTA, "vazao_maior": CERTA},
          ("material_fragil", "carga_acionamento", "impacto")),
    Causa("erosao_corpo", {"vazamento": CERTA}, ("corpo_pequeno", "vazao_alta", "p_montante_baixa", "areia_alta")),
    Causa("objeto_preso", {"nao_fecha": CERTA}, ("furos_pequenos", "limpeza_poco")),
    Causa("erosao_furos", {"vazao_fechado": POSSIVEL, "vazao_maior": CERTA},
          ("abertura_baixa", "queda_alta", "fluido_leve", "carboneto_ruim", "areia_alta")),
    Causa("erosao_sede", {"vazao_fechado": CERTA, "vazao_maior": CERTA, "vazamento": CERTA},
          ("abertura_baixa", "queda_alta", "fluido_leve", "carboneto_ruim", "areia_alta")),
    Causa("entupimento_gaiola", {"vazao_menor": CERTA}, ("furos_pequenos",)),
    Causa("entupimento_equilibrio", {"nao_abre": CERTA}, ("areia_alta", "areia_no_equilibrio")),
    Causa("fratura_fragil", {"nao_abre": CERTA, "nao_fecha": CERTA, "vazao_fechado": CERTA, "vazao_maior": CERTA},
          ("vibracao", "choque_termico", "material_fragil")),
    Causa("areia_vedacoes", {"nao_abre": CERTA, "vazao_fechado": CERTA}),
)


@dataclass(frozen=True)
class CausaApontada:
    """Uma causa que explica pelo menos um sintoma observado. As três listas na ordem de SINTOMAS."""

    causa: Causa
    explicados: tuple[str, ...]        # observados que a causa dá (CERTA ou POSSIVEL)
    nao_explicados: tuple[str, ...]    # observados que ela não dá
    a_conferir: tuple[str, ...]        # os sintomas dela que o usuário não marcou

    @property
    def certos(self) -> int:
        """Quantos dos explicados têm a marca CERTA."""
        return sum(1 for s in self.explicados if self.causa.sintomas[s] == CERTA)

    @property
    def explica_tudo(self) -> bool:
        return not self.nao_explicados


@dataclass
class ResultadoDiagnostico:
    sintomas: tuple[str, ...]          # os observados, na ordem de SINTOMAS
    causas: list[CausaApontada]        # a que explica mais sintomas primeiro
    avisos: list[Aviso] = field(default_factory=list)


def validar(bruto: Any) -> tuple[str, ...]:
    return lista_de_opcoes(exatas(bruto, CHAVES), "sintomas", SINTOMAS)


def calcular(sintomas: tuple[str, ...]) -> ResultadoDiagnostico:
    if not sintomas:
        raise ErroEntrada("erro.diagnostico.sem_sintoma")
    apontadas = []
    for causa in CAUSAS:
        explicados = tuple(s for s in sintomas if s in causa.sintomas)
        if explicados:
            apontadas.append(CausaApontada(causa, explicados, tuple(s for s in sintomas if s not in causa.sintomas),
                                           tuple(s for s in SINTOMAS if s in causa.sintomas and s not in sintomas)))
    apontadas.sort(key=lambda a: (-len(a.explicados), -a.certos))   # estável: no empate, a ordem da tabela
    avisos: list[Aviso] = []
    if all(s in sintomas for s in OPOSTOS):
        avisos.append(Aviso("aviso.diagnostico.vazoes_opostas", {}))
    if not any(a.explica_tudo for a in apontadas):
        avisos.append(Aviso("aviso.diagnostico.nenhuma_explica_todos", {}))
    return ResultadoDiagnostico(tuple(sintomas), apontadas, avisos)
