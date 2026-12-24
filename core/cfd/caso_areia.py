"""As entradas da AREIA (dentro das da análise de CFD, a chave «areia») e os valores iniciais delas.

  particulas      quantas partículas cada rodada lança pela entrada; o mínimo é o da referência de cálculo (C.8)
  rodadas         quantas rodadas o programa faz, no máximo, até o pico assentar (core/cfd/estudo_particulas.py); continuar uma conta
                  que chegou ao máximo faz outras tantas
  erro_pct        o erro estatístico do pico com que ele está assentado, um desvio padrão em partes do valor dele [%]
  espalhamento    o desvio padrão dos diâmetros em volta do d50 da análise de erosão, em partes dele; zero = todos iguais (C.8)
  ricochete       o modelo do ricochete (core/cfd/ricochete.py)
  e_normal        a restituição na direção perpendicular à parede: a parte da velocidade contra a parede com que a partícula volta
  e_paralela      a restituição ao longo da parede: a parte da velocidade paralela a ela que fica. As duas são do modelo constante
  aspereza        o desvio padrão Δγ da inclinação das facetas da parede em que o grão bate [°]; zero = lisa
  turbulencia     se as flutuações da turbulência espalham as partículas
  courant         quanto da célula em que está uma partícula anda, no máximo, em cada passo dela
  disco_d         o diâmetro do disco em que a erosão se mede [D]; a referência de cálculo pede pelo menos 0.1 (C.10)
  razao_malha     quanto cada malha mais grossa do estudo de malha é mais grossa que a anterior (core/cfd/estudo_malha.py)
  razao_primeira  o mesmo para a altura da primeira célula na parede
  posicao         a posição do componente em relação à gravidade, só quando a base é uma análise de erosão isolada: uma rota e um riser já
                  a dizem (core/cfd/gravidade.py)

O RICOCHETE pesa muito num componente em que a areia bate mais de uma vez: na curva do ensaio E-1 só um quarto do pico é do primeiro choque
(BUGS.md §43). As duas restituições constantes partem dos valores da referência de cálculo (C.8): 1.0 ao longo da parede e o meio da faixa de
0.8 a 0.9 contra ela. São medidas do par areia e parede, e quem as tem deve pô-las; mudá-las, ou a aspereza, para a conta dar o valor de um
ensaio de erosão não é medir. O material (o K, o n e a F(α)) não está aqui: é o da análise de erosão que está por baixo.
Uma análise gravada antes de haver os modelos tem o constante, que era o único, e a parede lisa.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from core.cfd.gravidade import DEITADO, POSICOES
from core.cfd.ricochete import CONSTANTE, GRANT_TABAKOFF, MODELOS
from core.dnv import entradas as en
from core.dnv.avisos import ErroEntrada

PARTICULAS = 50_000           # o mínimo da referência de cálculo (C.8), e o valor inicial
# a chave: (o mínimo, o máximo). com o maior espalhamento, o menor diâmetro ainda é um décimo do d50 (core/cfd/injecao_areia.MAXIMO_SIGMA)
FAIXAS = {"erro_pct": (0.1, 50.0), "espalhamento": (0.0, 0.15), "e_normal": (0.0, 1.0), "e_paralela": (0.0, 1.0),
          "aspereza": (0.0, 10.0), "courant": (0.01, 1.0), "disco_d": (0.1, 1.0), "razao_malha": (1.0, 3.0), "razao_primeira": (1.0, 10.0)}
INTEIROS = {"particulas": (PARTICULAS, 10_000_000), "rodadas": (1, 100)}
CHAVES = (*FAIXAS, *INTEIROS, "ricochete", "turbulencia", "posicao")
E_NORMAL_REFERENCIA, E_PARALELA_REFERENCIA = (0.8, 0.9), 1.0        # C.8


@dataclass(frozen=True)
class CasoAreia:
    particulas: int = PARTICULAS
    rodadas: int = 4
    erro_pct: float = 5.0
    espalhamento: float = 0.1
    ricochete: str = GRANT_TABAKOFF
    e_normal: float = 0.85
    e_paralela: float = E_PARALELA_REFERENCIA
    aspereza: float = 0.0
    turbulencia: bool = True
    courant: float = 0.3
    disco_d: float = 0.1
    razao_malha: float = 1.5
    razao_primeira: float = 1.5
    posicao: str = DEITADO

    def para_dict(self) -> dict[str, Any]:
        return asdict(self)

    @property
    def dos_choques(self) -> tuple[Any, ...]:
        """O que muda os choques de cada grão."""
        constantes = (self.e_normal, self.e_paralela) if self.ricochete == CONSTANTE else ()
        return self.espalhamento, self.ricochete, constantes, self.aspereza, self.turbulencia, self.courant


def validar(bruto: Any) -> CasoAreia:
    """As entradas guardadas (JSON) → CasoAreia, ou ErroEntrada com o campo e o motivo."""
    if not isinstance(bruto, dict):
        raise ErroEntrada("erro.analise.opcao", campo="areia", valor=type(bruto).__name__)
    bruto = en.exatas({"ricochete": CONSTANTE, "aspereza": 0.0, **bruto}, CHAVES)
    lidos: dict[str, Any] = {"posicao": en.opcao(bruto, "posicao", POSICOES), "ricochete": en.opcao(bruto, "ricochete", MODELOS)}
    for chave, (minimo, maximo) in FAIXAS.items():
        lidos[chave] = _na_faixa(chave, en.numero(bruto, chave), minimo, maximo)
    for chave, (minimo, maximo) in INTEIROS.items():
        valor = bruto[chave]
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise ErroEntrada("erro.analise.opcao", campo=chave, valor=str(valor))
        lidos[chave] = _na_faixa(chave, valor, minimo, maximo)
    if lidos["razao_malha"] == lidos["razao_primeira"] == 1.0:           # as três malhas seriam a mesma
        raise ErroEntrada("erro.cfd.razoes_um")
    if not isinstance(bruto["turbulencia"], bool):
        raise ErroEntrada("erro.analise.opcao", campo="turbulencia", valor=str(bruto["turbulencia"]))
    return CasoAreia(turbulencia=bruto["turbulencia"], **lidos)


def _na_faixa(chave: str, valor: Any, minimo: float, maximo: float) -> Any:
    if not minimo <= valor <= maximo:
        raise ErroEntrada("erro.fora_do_dominio", nome=chave, valor=valor, minimo=minimo, maximo=maximo)
    return valor
