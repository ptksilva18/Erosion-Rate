"""O programa contra os ensaios MEDIDOS da validação do modelo — DNV-RP-O501, Apêndice E (Tabelas E-1 a E-5).

Para cada caso do acervo (tests/baselines/fixture/casos_dnv.json, a fonte ÚNICA dos números: nada é copiado
para cá) devolve o E_L,m que o programa calcula, o medido e o cálculo que a norma imprime, com as razões.
O medido é a decisão D-2026-12-18-3: E'/M_p exato nas Tabelas E-1, E-2, E-3 e E-5 (E' [mm] e M_p [ton]
impressos; o E'' impresso ao lado é arredondado e só se guarda para conferência) e a coluna medida impressa da
Tabela E-4. O critério da norma, «dentro de ±2 do resultado do ensaio», lê-se como o fator 2 (D-2026-12-18-3):
1/2 ≤ programa / medido ≤ 2. É um RESULTADO, não um portão: um caso fora da faixa aparece como está.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from core.dnv.caso import Caso
from core.dnv.executor import calcular

ACERVO = Path(__file__).resolve().parents[2] / "tests" / "baselines" / "fixture" / "casos_dnv.json"
FATOR = 2.0


@dataclass(frozen=True)
class PontoValidacao:
    """Um caso de ensaio: `nome` (a chave do acervo; na Tabela E-4, «E-4_<caso>»), o grupo (a tabela: «E-1» …
    «E-5»), o E_L,m do programa, o medido e o cálculo impresso da norma [mm/ton]."""

    nome: str
    grupo: str
    programa: float
    medido: float
    impresso: float

    @property
    def razao(self) -> float:
        return self.programa / self.medido

    @property
    def razao_impresso(self) -> float:
        return self.impresso / self.medido

    @property
    def dentro(self) -> bool:
        """Dentro do fator 2 (fronteiras incluídas)."""
        return 1.0 / FATOR <= self.razao <= FATOR


def carregar_acervo(caminho: Path = ACERVO) -> dict[str, Any]:
    return json.loads(caminho.read_text(encoding="utf-8"))


def pontos(dados: dict[str, Any] | None = None) -> list[PontoValidacao]:
    """Os casos medidos do Apêndice E, na ordem do acervo (as Tabelas E-1, E-2, E-3, E-5 e depois a E-4)."""
    dados = carregar_acervo() if dados is None else dados
    saida: list[PontoValidacao] = []
    for item in dados["validacao"]:
        medido = item.get("medido")
        if medido is None:
            continue
        res = calcular(Caso.de_dict(item["caso"]))
        saida.append(PontoValidacao(nome=item["nome"], grupo=item["nome"].split("_")[0], programa=res.e_lm_mm_ton,
                                    medido=medido["e_mm"] / medido["m_p_ton"],
                                    impresso=item["esperado"]["e_lm_mm_ton"]["impresso"]))
    e4 = dados["tabela_e4"]
    for linha, medido in zip(e4["linhas"], e4["medido_mm_ton"], strict=True):
        v = dict(zip(e4["colunas"], linha, strict=True))
        caso = Caso.de_dict(dict(e4["comum"], v_ls=v["v_ls"], v_gs=v["v_gs"], rho_l=v["rho_m"], rho_g=v["rho_m"],
                                 mu_l=v["mu_m"], mu_g=v["mu_m"]))
        saida.append(PontoValidacao(nome=f"E-4_{v['caso']}", grupo="E-4", programa=calcular(caso).e_lm_mm_ton,
                                    medido=float(medido), impresso=v["impresso_mm_ton"]))
    return saida
