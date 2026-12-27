"""As entradas do ESCOAMENTO NO TEMPO (dentro das da análise de CFD, a chave «tempo») e os valores iniciais delas.

  ligado          se a areia anda num escoamento que muda no tempo; desligado, no permanente (core/cfd/caso_escoamento.py)
  courant         o maior número de Courant que alguma célula pode ter: é ele que fixa o passo (core/cfd/numerica_no_tempo.py)
  voltas          quantas vezes cada passo refaz a velocidade e a pressão; 1 é o PISO puro, que pede um Courant perto de 1
  quadro          de quanto em quanto tempo se grava o escoamento para a areia [D/U]
  janela          a duração do pedaço dele em que a areia anda [D/U]
  erro_pct        o erro da média da queda de pressão e da tensão no alvo com que a corrida acaba, um desvio padrão em partes dela [%]
  descarte        o começo que nunca conta: as médias e a janela só se procuram depois dele [D/U]
  duracao         o máximo que cada corrida avança [D/U]; continuar uma que chegou a ele avança outro tanto

O TEMPO MEDE-SE EM D/U, o que o fluido leva para andar um diâmetro do tubo da análise de base: um redemoinho do tamanho do tubo passa em poucos
deles, em qualquer fluido e tamanho.

O DESCARTE existe porque uma oscilação que nasce sozinha pode demorar a nascer: ela cresce de um desvio pequeno, e até lá os monitores ficam quase parados, o
que nenhuma conta sobre eles distingue de um escoamento assentado (core/cfd/assentou_no_tempo.py). No tê de perna cega curta em que isso se mediu ela
tardou perto de 45 D/U. Ele também não deve ser menor do que o fluido leva para atravessar a geometria (core/cfd/passagem.py): até lá, perto da saída ainda há do
escoamento de partida, e um aviso o diz.

A JANELA é também o menor pedaço de que as médias saem, e por isso não é curta: no mesmo tê o balanço vem e vai, em trechos de 20 a 30 D/U, e uma corrida que
acabasse assim que o erro parecesse pequeno acabaria num trecho quieto. Com 20 D/U ela parava com a queda de pressão 8 % abaixo da de uma corrida longa; com
100, dentro do erro das médias (BUGS.md §46).
Num CHOKE sai um aviso com uma janela menor que JANELA_DO_CHOKE. As médias assentam na mesma, e o pico da erosão não: no do projeto de exemplo, o de quatro
janelas de 100 D/U foi de 0.129 a 0.188 mm/ton, um desvio padrão de 18 % da média, e o erro medido entre os pedaços de uma janela (core/cfd/erro_da_janela.py)
dizia de 5 % a 8.4 %. Na média de três janelas seguidas, 300 D/U, sobram uns 10 % (BUGS.md §55).

O COURANT tem um aviso acima de COURANT_MAXIMO. As voltas de um passo não chegam a acertar a pressão nas células finas quando ele é grande demais para elas: num
choke com a densidade constante, com 40 ela caiu a −13 MPa em duas células, com um jato de 300 m/s que nenhum fluido faz (core/cfd/energia.py; BUGS.md §52); com um
fluido que se comprime e o jato a Mach 0.5, com 40 ela saiu da faixa da conta várias vezes, e a simulação divergiu (BUGS.md §49). Nas mesmas malhas, com 20 e com 10,
nenhuma das duas coisas.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any

from core.dnv import entradas as en
from core.dnv.avisos import ErroEntrada

# a chave: (o mínimo, o máximo)
FAIXAS = {"courant": (0.1, 100.0), "quadro": (0.001, 10.0), "janela": (0.01, 10_000.0), "erro_pct": (0.01, 50.0),
          "descarte": (0.0, 1.0e6), "duracao": (0.01, 1.0e6)}
VOLTAS = (1, 50)
COURANT_MAXIMO = 20.0
JANELA_DO_CHOKE = 300.0          # [D/U]
CHAVES = ("ligado", "voltas", *FAIXAS)


@dataclass(frozen=True)
class CasoTempo:
    ligado: bool = False
    courant: float = 10.0
    voltas: int = 3
    quadro: float = 0.2
    janela: float = 100.0
    erro_pct: float = 3.0
    descarte: float = 50.0
    duracao: float = 300.0

    @property
    def intervalos(self) -> int:
        """Quantos intervalos entre quadros há na janela: os inteiros que a cobrem."""
        return self._quadros(self.janela)

    @property
    def criterios(self) -> tuple[float, float, float]:
        """O que decide quando a corrida acaba, e não muda o escoamento."""
        return self.descarte, self.janela, self.erro_pct

    @property
    def descartados(self) -> int:
        """Quantos quadros do começo nunca contam."""
        return self._quadros(self.descarte) if self.descarte > 0.0 else 0

    def _quadros(self, duracao: float) -> int:
        return max(math.ceil(duracao / self.quadro * (1.0 - 1.0e-12)), 1)

    def para_dict(self) -> dict[str, Any]:
        return asdict(self)


def validar(bruto: Any) -> CasoTempo:
    """As entradas guardadas (JSON) → CasoTempo, ou ErroEntrada com o campo e o motivo."""
    if not isinstance(bruto, dict):
        raise ErroEntrada("erro.analise.opcao", campo="tempo", valor=type(bruto).__name__)
    en.exatas(bruto, CHAVES)
    lidos: dict[str, Any] = {}
    for chave, (minimo, maximo) in FAIXAS.items():
        lidos[chave] = _na_faixa(chave, en.numero(bruto, chave), minimo, maximo)
    voltas = bruto["voltas"]
    if isinstance(voltas, bool) or not isinstance(voltas, int):
        raise ErroEntrada("erro.analise.opcao", campo="voltas", valor=str(voltas))
    if not isinstance(bruto["ligado"], bool):
        raise ErroEntrada("erro.analise.opcao", campo="ligado", valor=str(bruto["ligado"]))
    caso = CasoTempo(ligado=bruto["ligado"], voltas=_na_faixa("voltas", voltas, *VOLTAS), **lidos)
    if not 2.0 * caso.quadro <= caso.janela <= caso.duracao:
        raise ErroEntrada("erro.cfd.tempo_janela", janela=caso.janela, minimo=2.0 * caso.quadro, maximo=caso.duracao)
    if caso.descarte > caso.duracao - caso.janela:                              # nenhuma corrida acabaria na primeira vez
        raise ErroEntrada("erro.cfd.tempo_nao_cabe", descarte=caso.descarte, janela=caso.janela, duracao=caso.duracao)
    return caso


def _na_faixa(chave: str, valor: Any, minimo: float, maximo: float) -> Any:
    if not minimo <= valor <= maximo:
        raise ErroEntrada("erro.fora_do_dominio", nome=chave, valor=valor, minimo=minimo, maximo=maximo)
    return valor
