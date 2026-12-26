"""As peças repetidas dos desenhos: o trecho reto horizontal (as duas paredes e a linha de centro), a seta do
escoamento e a cota do diâmetro. Os comprimentos de trecho reto que o modelo não usa são esquemáticos (múltiplos
de D) e não levam cota.
"""
from __future__ import annotations

from core.geometria.lado_livre import ACIMA_E_A_DIREITA
from core.geometria.primitivas import Cota, Desenho, Linha, Ponto, Seta

COMPRIMENTO_ESQUEMATICO_D = 2.0   # o trecho reto antes e depois do componente, em diâmetros (sem cota)
SETA_FRACAO_D = 0.8               # o comprimento da seta do escoamento, em diâmetros


def trecho_horizontal(desenho: Desenho, x0: float, x1: float, y_centro: float, d: float,
                      estilo: str = "parede") -> None:
    """As duas paredes (y_centro ± d/2) e a linha de centro de x0 a x1."""
    meio = d / 2.0
    desenho.add(Linha((x0, y_centro - meio), (x1, y_centro - meio), estilo),
                Linha((x0, y_centro + meio), (x1, y_centro + meio), estilo),
                Linha((x0, y_centro), (x1, y_centro), "eixo"))


def seta_horizontal(desenho: Desenho, x_inicio: float, y: float, d: float) -> None:
    desenho.add(Seta((x_inicio, y), (x_inicio + SETA_FRACAO_D * d, y)))


def cota_diametro_vertical(desenho: Desenho, x: float, y_centro: float, d: float, chave: str, valor: float,
                           por_fora: Ponto | None = None) -> None:
    """A cota do diâmetro atravessando o furo na abscissa x (de baixo para cima, sem deslocamento). O texto fica por
    cima da linha de centro, que passa pelo meio da cota; com `por_fora` (o encaixe dele), por baixo da parede de
    baixo, quando dentro do tubo há pouco lugar: o tubo de uma curva de raio grande sai fino demais para ele."""
    baixo = (x, y_centro - d / 2.0)
    desenho.add(Cota(baixo, (x, y_centro + d / 2.0), 0.0, chave, valor, "m", encaixe=ACIMA_E_A_DIREITA if por_fora is None else por_fora,
                     texto=None if por_fora is None else baixo))
