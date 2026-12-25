"""OS VALORES das variáveis numa curva: o que o solver mede a cada iteração do permanente ou a cada passo do escoamento no tempo (core/cfd/monitores.py).

O PESO de cada linha numa média: 1 nas iterações. No tempo os passos não são iguais, e o de uma linha é a duração que ela representa na linha quebrada que liga
os valores, metade do passo antes dela e metade do de depois,
    w_i = (min(t_{i+1}, b) − max(t_{i−1}, a))/2,     entre a e b,
com a o instante de onde as médias do programa contam, depois de o começo passar (core/cfd/assentou_no_tempo.py), e b o fim do último quadro completo.
"""
from __future__ import annotations

from collections.abc import Mapping

import numpy as np

from core.cfd import assentou_no_tempo
from core.cfd.assentou_no_tempo import NoTempo
from core.cfd.caso_tempo import CasoTempo
from core.cfd.monitores import Historico
from core.cfd.variaveis.catalogo_cfd import RESIDUOS
from core.equacoes.catalogo import Lugar

# as medidas com um número por linha
MEDIDAS = ("dp", "tau_target", "ux_max", "uy_max", "uz_max", "flow_in", "flow_out", "backflow", "p_in")


def medida(h: Historico, nome: str, por_pressao: float) -> np.ndarray:
    """No SI. `por_pressao`: core/cfd/fluido.Fluido.por_pressao."""
    if nome in ("ux_max", "uy_max", "uz_max"):
        return h.velocidade[:, "xyz".index(nome[1])]
    return {"dp": lambda: por_pressao * h.p_entrada, "tau_target": lambda: por_pressao * h.tensao, "flow_in": lambda: h.vazao_entrada,
            "flow_out": lambda: h.vazao, "backflow": lambda: h.refluxo, "p_in": lambda: h.p_absoluta}[nome]()


class NasCurvas:
    """Os `Dados` (core/equacoes/avaliar.py) de um histórico. `contam`: os instantes entre os quais as médias contam, no tempo; None nas iterações."""

    def __init__(self, h: Historico, constantes: Mapping[str, float], por_pressao: float, contam: tuple[float, float] | None = None) -> None:
        self.h, self.constantes, self.por_pressao, self.contam = h, constantes, por_pressao, contam

    def pontos(self, _lugar: Lugar) -> int:
        return len(self.h)

    def pesos(self, _lugar: Lugar) -> np.ndarray:
        if self.contam is None:
            return np.ones(len(self.h))
        t, (a, b) = self.h.iteracao, self.contam
        dentro = (t >= a) & (t <= b)
        antes, depois = np.maximum(np.concatenate([t[:1], t[:-1]]), a), np.minimum(np.concatenate([t[1:], t[-1:]]), b)
        return np.where(dentro, (depois - antes) / 2.0, 0.0)

    def regiao(self, nome: str) -> tuple[slice, np.ndarray]:
        raise ValueError(nome)                              # um número do permanente não entra numa curva (core/equacoes/tipos.py)

    def gradiente(self, valores: Mapping[Lugar, np.ndarray], lugar: Lugar) -> np.ndarray:
        raise ValueError(lugar.value)

    def valor(self, nome: str, _lugar: Lugar) -> np.ndarray | float:
        if nome in self.constantes:
            return self.constantes[nome]
        if nome in ("iter", "t"):
            return self.h.iteracao.astype(float)
        if nome == "dt":                                    # o primeiro passo começa no zero
            return np.diff(self.h.iteracao, prepend=0.0)
        if nome in RESIDUOS:
            return self.h.residuos[RESIDUOS[nome]]
        return medida(self.h, nome, self.por_pressao)


def no_tempo(h: Historico, constantes: Mapping[str, float], por_pressao: float, caso: CasoTempo, du: float, ate: float | None = None
             ) -> tuple[NasCurvas, NoTempo | None]:
    """Os de um escoamento no tempo, com a conta que diz de onde as médias dele contam. `du`: D/U [s]; `ate`: o fim da janela gravada [s], None enquanto o
    solver roda. Quando ainda não há médias que contem, as de uma equação não têm valor."""
    conta = assentou_no_tempo.avaliar(h, caso, caso.quadro * du, ate)
    ultimo = float(h.iteracao[-1]) if len(h) else 0.0
    return NasCurvas(h, constantes, por_pressao, (ultimo, ultimo) if conta is None else (conta.comeco, conta.ate)), conta
