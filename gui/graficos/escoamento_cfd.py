"""Os gráficos do escoamento da análise de CFD (a aba Charts, e o dos resíduos também na janela da análise):

  resíduos    o de cada equação contra a iteração, em escala logarítmica, com o alvo: os mesmos que decidem a convergência, os da
              velocidade com o peso de cada componente (core/cfd/convergencia.py)
  monitores   a pressão média na entrada, contada da saída, e a tensão média na parede do alvo contra a iteração; a faixa clara é a
              janela em que elas têm de estar paradas
  ao longo    a pressão e a tensão na parede, a média em volta do tubo, da entrada à saída; a faixa clara é o alvo

Enquanto o solver roda, os dois primeiros se refazem com o que ele já gravou. Cada função devolve o texto de baixo do gráfico, com as
casas da tela e o exato (gui/widgets/celulas.TradutorDuplo).
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from core.cfd import convergencia
from core.cfd.caso_escoamento import CasoEscoamento
from core.cfd.dominio import ResultadoCFD
from core.cfd.monitores import Historico
from core.cfd.resultado_escoamento import AoLongo
from gui.graficos import legenda
from gui.widgets.celulas import TradutorDuplo, juntar

RESIDUOS, MONITORES, AO_LONGO = "cfd_residuos", "cfd_monitores", "cfd_ao_longo"
GRAFICOS = (RESIDUOS, MONITORES, AO_LONGO)
# a equação → (a chave do nome, a cor, o traço): as cores de Okabe e Ito, que se distinguem também sem o verde ou o vermelho
EQUACOES = {
    "Ux": ("ui.graf.cfd.eq.ux", "#0072B2", "-"), "Uy": ("ui.graf.cfd.eq.uy", "#56B4E9", "--"),
    "Uz": ("ui.graf.cfd.eq.uz", "#009E73", "-."), "p": ("ui.graf.cfd.eq.p", "#D55E00", "-"),
    "h": ("ui.graf.cfd.eq.h", "#000000", "-."),                    # só num fluido que se comprime
    "k": ("ui.graf.cfd.eq.k", "#CC79A7", "-"), "omega": ("ui.graf.cfd.eq.omega", "#E69F00", "--"),
}
COR_ALVO, COR_FAIXA, COR_PRESSAO, COR_TENSAO = "#d7191c", "#abd9e9", "#D55E00", "#0072B2"
MARGEM_ABAIXO = 0.3        # o eixo dos resíduos desce até esta fração do menor deles, ou do alvo


@dataclass(frozen=True)
class DadosDoEscoamento:
    """O que a aba Charts recebe da janela principal; as duas funções leem o disco só quando um gráfico as pede."""

    caso: CasoEscoamento
    rho: float
    historico: Callable[[], Historico]
    ao_longo: Callable[[], AoLongo] | None        # None enquanto não há um resultado que valha
    alvo: tuple[float, float]                     # onde o alvo começa e acaba na linha de centro, contado da entrada [m]
    conta: ResultadoCFD                           # a do escoamento desenhado: as equações do usuário tiram dela as variáveis


def residuos(eixos, caso: CasoEscoamento, h: Historico, t: TradutorDuplo) -> str:
    conta = convergencia.avaliar(h, caso)
    if conta is None:
        return t("ui.graf.cfd.sem_iteracoes")
    menor = caso.residuo
    for nome, valores in convergencia.pesados(h).items():
        chave, cor, traco = EQUACOES[nome]
        positivos = np.where(valores > 0.0, valores, np.nan)       # um resíduo zero não cabe na escala
        eixos.plot(h.iteracao, positivos, color=cor, linestyle=traco, linewidth=1.2, label=t(chave))
        if (valores > 0.0).any():
            menor = min(menor, float(np.nanmin(positivos)))
    eixos.axhline(caso.residuo, color=COR_ALVO, linestyle=":", linewidth=1.5, label=t("ui.graf.cfd.alvo_residuo"))
    eixos.set_yscale("log")
    eixos.set_ylim(menor * MARGEM_ABAIXO, None)
    eixos.set_xlabel(t("ui.graf.cfd.iteracao"), loc="right")
    eixos.set_ylabel(t("ui.graf.cfd.residuo"))
    eixos.grid(True, which="major", alpha=0.3)
    legenda.ao_lado(eixos)
    linhas = [t("ui.graf.cfd.residuos_texto", iteracao=conta.iteracao, alvo=caso.residuo, ultimas=convergencia.ULTIMAS)]
    linhas += [t("ui.graf.cfd.residuo_linha", nome=t(EQUACOES[nome][0]), valor=valor) for nome, valor in conta.residuos.items()]
    return juntar(linhas)


def monitores(eixos, caso: CasoEscoamento, rho: float, h: Historico, t: TradutorDuplo) -> str:
    """`eixos`: dois, um embaixo do outro."""
    if not len(h):
        return t("ui.graf.cfd.sem_iteracoes")
    series = ((h.p_entrada * rho, COR_PRESSAO, "ui.graf.cfd.pressao_entrada"), (h.tensao * rho, COR_TENSAO, "ui.graf.cfd.tensao_alvo"))
    janela = h.iteracao[max(0, len(h) - caso.janela)], h.iteracao[-1]
    linhas = [t("ui.graf.cfd.monitores_texto", iteracao=int(h.iteracao[-1]), janela=caso.janela, variacao=caso.variacao_pct)]
    for eixo, (valores, cor, chave) in zip(eixos, series):
        eixo.axvspan(*janela, color=COR_FAIXA, alpha=0.4, linewidth=0.0)
        eixo.plot(h.iteracao, valores, color=cor, linewidth=1.2)
        titulo(eixo, t(chave))
        eixo.grid(True, alpha=0.3)
        linhas.append(t("ui.graf.cfd.monitor_linha", nome=t(chave), valor=float(valores[-1])))
    eixos[-1].set_xlabel(t("ui.graf.cfd.iteracao"), loc="right")
    return juntar(linhas)


def titulo(eixo, nome: str) -> None:
    """O que o eixo vertical mede, em cima dele: em pé, ao lado, o nome não cabe na altura de meia figura."""
    eixo.set_title(f"{nome} [Pa]", loc="left")


def ao_longo(eixos, a: AoLongo, alvo: tuple[float, float], t: TradutorDuplo) -> str:
    """`eixos`: dois, um embaixo do outro."""
    for eixo, valores, cor, chave in zip(eixos, (a.pressao, a.tensao), (COR_PRESSAO, COR_TENSAO),
                                         ("ui.graf.cfd.pressao_parede", "ui.graf.cfd.tensao_parede")):
        if alvo[1] > alvo[0]:
            eixo.axvspan(*alvo, color=COR_FAIXA, alpha=0.4, linewidth=0.0)
        else:
            eixo.axvline(alvo[0], color=COR_FAIXA, linewidth=2.0)
        eixo.plot(a.s, valores, color=cor, linewidth=1.2, marker=".", markersize=3)
        titulo(eixo, t(chave))
        eixo.grid(True, alpha=0.3)
    eixos[-1].set_xlabel(t("ui.graf.cfd.s"), loc="right")
    maior = int(np.nanargmax(a.tensao))
    no_choke = [t("ui.graf.cfd.ao_longo_choke")] if np.isnan(a.tensao).any() else []          # o corpo de um não é um tubo
    return juntar([t("ui.graf.cfd.ao_longo_texto"), *no_choke,
                   t("ui.graf.cfd.ao_longo_maior", tensao=float(a.tensao[maior]), s=float(a.s[maior]))])
