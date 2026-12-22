"""As entradas da MALHA (dentro das da análise de CFD, a chave «malha») e os valores iniciais delas.

  y_mais          o y⁺ do centro da primeira célula na parede (core/cfd/camada_limite.py)
  h1_um           a altura da primeira célula [µm], no lugar da que sai do y⁺; None = pelo y⁺
  crescimento     a maior razão entre duas células vizinhas, para dentro do tubo e ao longo dele [-]
  camadas         quantas camadas concêntricas com a parede; None = até a célula chegar ao tamanho do núcleo
  tamanho_alvo_d  o lado das faces na parede-alvo, em volta e ao longo do tubo [D]
  tamanho_componentes_d   o comprimento das células nos outros componentes (curvas, cones) [D]
  tamanho_tubo_d  o comprimento das células no tubo reto e no riser, longe do alvo [D]
  margem_d        quanto a malha fina do alvo passa dele, dos dois lados [D]

OS VALORES INICIAIS (a decisão D-2026-12-22-4):
  y_mais = 50                 na região logarítmica, com folga para as partes da parede em que o atrito cai;
  crescimento = 1.2           o usual nas malhas de camada-limite;
  tamanho_alvo_d = 0.033      três faces no disco de 0.1·D em que se tira a média do ponto quente (o Apêndice C, C.10; a F0
                              mostrou que uma face só dá o pico, e não a média);
  tamanho_componentes_d = 0.066 e tamanho_tubo_d = 0.2   os das malhas da F0 (a do meio e a pequena);
  margem_d = 1                numa curva o impacto passa do fim dela.
Nenhum deles é um valor da referência de cálculo, que pede o estudo com malhas diferentes (C.6): todos se editam.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from core.dnv import entradas as en
from core.dnv.avisos import ErroEntrada

CHAVES = ("y_mais", "h1_um", "crescimento", "camadas", "tamanho_alvo_d", "tamanho_componentes_d", "tamanho_tubo_d",
          "margem_d")
# (a chave, o mínimo, o máximo): os limites do que a malha em «O» comporta, e não uma recomendação
FAIXAS = {"y_mais": (0.1, 1.0e5), "h1_um": (0.01, 1.0e5), "crescimento": (1.01, 2.0), "tamanho_alvo_d": (0.002, 0.35),
          "tamanho_componentes_d": (0.002, 2.0), "tamanho_tubo_d": (0.002, 5.0), "margem_d": (0.0, 100.0)}
CAMADAS_MAXIMO = 200


@dataclass(frozen=True)
class CasoMalha:
    y_mais: float = 50.0
    h1_um: float | None = None
    crescimento: float = 1.2
    camadas: int | None = None
    tamanho_alvo_d: float = 0.033
    tamanho_componentes_d: float = 0.066
    tamanho_tubo_d: float = 0.2
    margem_d: float = 1.0

    def para_dict(self) -> dict[str, Any]:
        return asdict(self)


def validar(bruto: Any) -> CasoMalha:
    """As entradas guardadas (JSON) → CasoMalha, ou ErroEntrada com o campo e o motivo."""
    if not isinstance(bruto, dict):
        raise ErroEntrada("erro.analise.opcao", campo="malha", valor=type(bruto).__name__)
    en.exatas(bruto, CHAVES)
    lidos: dict[str, Any] = {}
    for chave, (minimo, maximo) in FAIXAS.items():
        if chave == "h1_um" and bruto[chave] is None:
            lidos[chave] = None
            continue
        valor = en.numero(bruto, chave)
        if not minimo <= valor <= maximo:
            raise ErroEntrada("erro.fora_do_dominio", nome=chave, valor=valor, minimo=minimo, maximo=maximo)
        lidos[chave] = valor
    camadas = bruto["camadas"]
    if camadas is not None and (isinstance(camadas, bool) or not isinstance(camadas, int)
                                or not 1 <= camadas <= CAMADAS_MAXIMO):
        raise ErroEntrada("erro.fora_do_dominio", nome="camadas", valor=camadas, minimo=1, maximo=CAMADAS_MAXIMO)
    return CasoMalha(camadas=camadas, **lidos)
