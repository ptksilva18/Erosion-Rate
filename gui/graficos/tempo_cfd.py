"""O gráfico do ESCOAMENTO NO TEMPO da análise de CFD (a aba Charts e a janela da análise): a pressão média na entrada, contada da saída, e a tensão média
na parede do alvo contra o tempo, desde o começo. A linha é a média de cada uma, com a faixa do erro dela, a partir do instante de onde ela conta
(core/cfd/assentou_no_tempo.py); a faixa clara é a janela em que a areia anda.

No primeiro passo o permanente, que não é um instante do escoamento, passa a ter de o ser: a pressão responde com um pico de muitas vezes a queda dela, que
acaba em centésimos de D/U e achataria tudo o resto. A escala vertical é a do que vem depois do primeiro D/U; quando o arranque sai dela, o texto diz de quanto
a quanto ele vai.

Enquanto o solver roda, refaz-se com o que ele já gravou. Devolve o texto de baixo do gráfico, com as casas da tela e o exato.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from core.cfd import assentou_no_tempo
from core.cfd.caso_tempo import CasoTempo
from core.cfd.dominio import ResultadoCFD
from core.cfd.monitores import P_ENTRADA, TENSAO, Historico
from gui.graficos.escoamento_cfd import COR_FAIXA, COR_PRESSAO, COR_TENSAO, titulo
from gui.widgets.celulas import TradutorDuplo, juntar

NO_TEMPO = "cfd_no_tempo"
COR_MEDIA = "#222222"
ARRANQUE = 1.0                                    # [D/U]
FOLGA = 0.05                                      # da escala, em cima e embaixo do que se vê, como a que o gráfico já põe


@dataclass(frozen=True)
class DadosNoTempo:
    """O que a aba Charts recebe da janela principal; a função lê o disco só quando o gráfico a pede."""

    caso: CasoTempo
    por_pressao: float                            # core/cfd/fluido.Fluido.por_pressao
    du: float                                     # D/U [s]
    historico: Callable[[], Historico]
    janela: tuple[float, float] | None            # a que está gravada [D/U]; None enquanto o solver roda: é a das últimas
    conta: ResultadoCFD                           # a do escoamento desenhado: as equações do usuário tiram dela as variáveis


def escala(tempo: np.ndarray, valores: np.ndarray) -> tuple[float, float] | None:
    """De onde a onde vai o eixo vertical quando o arranque não cabe no que vem depois dele; None: cabe, ou ainda não há depois."""
    depois = valores[tempo > ARRANQUE]
    if len(depois) < 2 or np.ptp(depois) == 0.0:
        return None
    folga = FOLGA * float(np.ptp(depois))
    de, ate = float(depois.min()) - folga, float(depois.max()) + folga
    return None if de <= valores.min() and valores.max() <= ate else (de, ate)


def monitores(eixos, d: DadosNoTempo, t: TradutorDuplo) -> str:
    """`eixos`: dois, um embaixo do outro."""
    h = d.historico()
    if not len(h):
        return t("ui.graf.cfd.sem_passos")
    tempo = h.iteracao / d.du
    agora = float(tempo[-1])
    ate = agora if d.janela is None else d.janela[1]
    conta = assentou_no_tempo.avaliar(h, d.caso, d.caso.quadro * d.du, None if d.janela is None else ate * d.du)
    janela = d.janela or (max(agora - d.caso.janela, 0.0), agora)
    linhas = [t("ui.graf.cfd.tempo_texto", agora=agora, segundos=float(h.iteracao[-1]))]
    linhas.append(t("ui.graf.cfd.tempo_sem_media") if conta is None else t("ui.graf.cfd.tempo_comeco", comeco=conta.comeco / d.du))
    for eixo, (nome, valores, cor, chave) in zip(eixos, ((P_ENTRADA, h.p_entrada, COR_PRESSAO, "ui.graf.cfd.pressao_entrada"),
                                                         (TENSAO, h.tensao, COR_TENSAO, "ui.graf.cfd.tensao_alvo"))):
        eixo.axvspan(*janela, color=COR_FAIXA, alpha=0.4, linewidth=0.0)
        eixo.plot(tempo, valores * d.por_pressao, color=cor, linewidth=1.0)
        if conta is not None:
            media, erro = (x * d.por_pressao for x in (conta.medias[nome].media, conta.medias[nome].erro))
            trecho = (conta.comeco / d.du, conta.ate / d.du)
            eixo.plot(trecho, (media, media), color=COR_MEDIA, linestyle="--", linewidth=1.2, label=t("ui.graf.cfd.media_tempo"))
            eixo.fill_between(trecho, media - erro, media + erro, color=COR_MEDIA, alpha=0.2, linewidth=0.0)
            linhas.append(t("ui.graf.cfd.tempo_linha", nome=t(chave), media=media, erro=100.0 * conta.erro(nome)))
        limites = escala(tempo, valores * d.por_pressao)
        if limites is not None:
            eixo.set_ylim(*limites)
            no_comeco = valores[tempo <= ARRANQUE] * d.por_pressao
            linhas.append(t("ui.graf.cfd.tempo_arranque", nome=t(chave), minimo=float(no_comeco.min()), maximo=float(no_comeco.max())))
        titulo(eixo, t(chave))
        eixo.grid(True, alpha=0.3)
    if conta is not None:
        eixos[0].legend(loc="best")
    eixos[-1].set_xlabel(t("ui.graf.cfd.tempo"), loc="right")
    return juntar(linhas)
