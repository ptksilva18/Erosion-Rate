"""COMO SE MOSTRA um campo do CFD, na aba Model e no relatório: o que é gosto de quem olha e não muda número nenhum.

`suave`: a cor passa de uma célula à outra sem degrau (core/geometria/suave.py); sem isso, cada célula tem a cor dela inteira. `n_cores`: quantas cores a
paleta tem; CONTINUA são tantas que o olho não vê onde uma acaba. `linhas`: as da malha por cima das cores. `faixa`: a que o usuário escolheu para este campo.
"""
from __future__ import annotations

from dataclasses import dataclass

from core.geometria.faixa import Faixa, FaixaPedida

AZUL_VERMELHO, VIRIDIS, AZUL_BRANCO_VERMELHO, CINZA = "azul_vermelho", "viridis", "azul_branco_vermelho", "cinza"
PALETAS = (AZUL_VERMELHO, VIRIDIS, AZUL_BRANCO_VERMELHO, CINZA)
CONTINUA = 256
N_CORES = (CONTINUA, 50, 20, 10)


@dataclass(frozen=True)
class Exibicao:
    suave: bool = True
    paleta: str = AZUL_VERMELHO
    n_cores: int = CONTINUA
    linhas: bool = False
    faixa: FaixaPedida = FaixaPedida()

    def notas(self, faixa: Faixa, zero_na_parede: bool = False, valor_na_parede: bool = False, cortadas: bool = False) -> list[str]:
        """As chaves do que as cores dizem. `faixa`: a que saiu da pedida; `zero_na_parede` e `valor_na_parede`: o do nó da parede não é a média das células,
        é zero ou o que o campo tem nela; `cortadas`: o plano corta células, em vez de passar entre elas (core/cfd/no_corte.py)."""
        suave = "des.nota.cfd_suave_parede" if zero_na_parede else "des.nota.cfd_suave_valor_parede" if valor_na_parede else "des.nota.cfd_suave"
        chaves = [suave, *(["des.nota.cfd_suave_cortadas"] if cortadas else [])] if self.suave else ["des.nota.cfd_por_celula"]
        if self.faixa.minimo is not None or self.faixa.maximo is not None:
            chaves.append("des.nota.cfd_faixa_pedida")
        if self.faixa.logaritmica:
            chaves.append("des.nota.cfd_log" if faixa.logaritmica else "des.nota.cfd_sem_log")
        return chaves
