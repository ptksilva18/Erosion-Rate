"""O resultado de um modelo de componente: as três grandezas da norma, os intermediários e os avisos.

As três grandezas de saída da secção 4 (ex.: Eq. 4.34 / 4.35 / 4.36 na curva):
    e_lm_mm_ton  — perda de espessura relativa [mm/ton de areia]
    e_ly_mm_ano  — perda de espessura anual [mm/ano] (só com a vazão de areia m_p)
    e_mm         — perda de espessura acumulada [mm] (só com a massa total de areia M_p)
Os intermediários (ângulo, áreas, fatores) vão num dicionário ORDENADO por inserção, cada um com a equação
que o produziu — a tela os mostra; a régua os compara.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from core.dnv.avisos import Aviso


@dataclass(frozen=True)
class Intermediario:
    valor: float
    unidade: str
    equacao: str   # ex.: "4.28"


@dataclass
class Resultado:
    componente: str
    e_lm_mm_ton: float
    e_ly_mm_ano: float | None = None
    e_mm: float | None = None
    intermediarios: dict[str, Intermediario] = field(default_factory=dict)
    avisos: list[Aviso] = field(default_factory=list)

    def anotar(self, nome: str, valor: float, unidade: str, equacao: str) -> None:
        self.intermediarios[nome] = Intermediario(valor, unidade, equacao)

    def como_dict(self) -> dict[str, float | None]:
        """As grandezas em números puros (para a catraca e o arquivo do projeto)."""
        saida: dict[str, float | None] = {
            "e_lm_mm_ton": self.e_lm_mm_ton, "e_ly_mm_ano": self.e_ly_mm_ano, "e_mm": self.e_mm,
        }
        for nome, inter in self.intermediarios.items():
            saida[nome] = inter.valor
        return saida
