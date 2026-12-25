"""O gráfico de UMA EQUAÇÃO DO USUÁRIO que muda com as iterações do escoamento permanente ou com o tempo (core/cfd/variaveis/nas_curvas.py), ao lado dos
do programa na aba Charts. Enquanto o solver roda, refaz-se com o que ele já gravou.

No tempo, a faixa clara é a janela em que a areia anda, e a linha tracejada a média da equação, de onde as do programa contam (gui/graficos/tempo_cfd.py):
o mesmo número que time_average dela dá.
"""
from __future__ import annotations

from collections.abc import Iterable

import numpy as np

from core.cfd import numero_equacao
from core.cfd.numero_equacao import curvas_de
from core.cfd.variaveis import catalogo_cfd, nas_curvas
from core.cfd.variaveis.nas_curvas import NasCurvas
from core.equacoes import equacao
from core.equacoes.catalogo import Lugar
from core.equacoes.equacao import Conferida, Equacao
from gui.graficos import tempo_cfd
from gui.graficos.escoamento_cfd import COR_FAIXA, DadosDoEscoamento
from gui.graficos.tempo_cfd import COR_MEDIA, DadosNoTempo
from gui.widgets.celulas import TradutorDuplo, juntar

ITERACOES, TEMPO = GRAFICOS = "cfd_equacao_iteracoes", "cfd_equacao_tempo"
LUGARES = {ITERACOES: Lugar.ITERACOES, TEMPO: Lugar.TEMPO}
COR = "#0072B2"


def chave(grafico: str, nome: str) -> str:
    """A do gráfico de uma, na caixa de escolha."""
    return f"{grafico}:{nome}"


def graficos_de(conferidas: Iterable[Conferida]) -> dict[str, tuple[str, Equacao]]:
    """A chave de cada um → (um de GRAFICOS, a equação dele)."""
    return {chave(grafico, c.equacao.nome): (grafico, c.equacao) for c in conferidas for grafico in GRAFICOS if LUGARES[grafico] in curvas_de(c)}


def das_iteracoes(eixo, e: Equacao, d: DadosDoEscoamento, t: TradutorDuplo) -> str:
    """ErroEquacao quando ela não serve ao escoamento que se simula, que pode já não ser o das entradas de agora."""
    h = d.historico()
    if not len(h):
        return t("ui.graf.cfd.sem_iteracoes")
    c, valores = _valores(e, d.conta, NasCurvas(h, catalogo_cfd.constantes(d.conta), d.rho), Lugar.ITERACOES)
    linhas = [t("ui.graf.cfd.equacao_iteracoes", iteracao=int(h.iteracao[-1])), *_tracar(eixo, c, h.iteracao, valores, t)]
    eixo.set_xlabel(t("ui.graf.cfd.iteracao"), loc="right")
    return juntar(linhas)


def do_tempo(eixo, e: Equacao, d: DadosNoTempo, t: TradutorDuplo) -> str:
    h = d.historico()
    if not len(h):
        return t("ui.graf.cfd.sem_passos")
    tempo = h.iteracao / d.du
    agora = float(tempo[-1])
    ate = None if d.janela is None else d.janela[1] * d.du
    dados, conta = nas_curvas.no_tempo(h, catalogo_cfd.constantes(d.conta), d.por_pressao, d.caso, d.du, ate)
    c, valores = _valores(e, d.conta, dados, Lugar.TEMPO)
    linhas = [t("ui.graf.cfd.tempo_texto", agora=agora, segundos=float(h.iteracao[-1])),
              t("ui.graf.cfd.tempo_sem_media") if conta is None else t("ui.graf.cfd.tempo_comeco", comeco=conta.comeco / d.du)]
    eixo.axvspan(*(d.janela or (max(agora - d.caso.janela, 0.0), agora)), color=COR_FAIXA, alpha=0.4, linewidth=0.0)
    linhas += _tracar(eixo, c, tempo, valores, t)
    tem, media = np.isfinite(valores), numero_equacao.media(valores, dados.pesos(Lugar.TEMPO))
    if np.isfinite(media):
        eixo.plot((conta.comeco / d.du, conta.ate / d.du), (media, media), color=COR_MEDIA, linestyle="--", linewidth=1.2,
                  label=t("ui.graf.cfd.equacao_linha_media"))
        eixo.legend(loc="best")
        linhas.append(t("ui.graf.cfd.equacao_media", media=media))
    limites = tempo_cfd.escala(tempo[tem], valores[tem]) if tem.any() else None
    if limites is not None:
        eixo.set_ylim(*limites)
        depois = valores[tem & (tempo > tempo_cfd.ARRANQUE)]
        linhas.append(t("ui.graf.cfd.equacao_arranque", minimo=float(depois.min()), maximo=float(depois.max())))
    eixo.set_xlabel(t("ui.graf.cfd.tempo"), loc="right")
    return juntar(linhas)


def _valores(e: Equacao, conta, dados: NasCurvas, lugar: Lugar) -> tuple[Conferida, np.ndarray]:
    catalogo = catalogo_cfd.do_caso(conta)
    c = equacao.conferir(e, catalogo)
    return c, equacao.valores(c, dados, lugar, catalogo)


def _com_unidade(c: Conferida) -> str:
    return f"{c.equacao.nome} [{c.nome_da_unidade}]" if c.nome_da_unidade else c.equacao.nome


def _tracar(eixo, c: Conferida, x: np.ndarray, valores: np.ndarray, t: TradutorDuplo) -> list[str]:
    """A linha dela, que se interrompe onde ela não tem valor, e o que o texto diz dos números."""
    nome, tem = _com_unidade(c), np.isfinite(valores)
    eixo.set_title(nome, loc="left", parse_math=False)           # o nome é do usuário: um cifrão nele não é uma fórmula
    eixo.grid(True, alpha=0.3)
    if not tem.any():
        return [t("ui.graf.cfd.equacao_sem_valor", nome=nome)]
    eixo.plot(x, valores, color=COR, linewidth=1.2, marker="." if len(x) == 1 else None)
    linhas = [t("ui.graf.cfd.equacao_valores", nome=nome, ultimo=float(valores[tem][-1]), minimo=float(valores[tem].min()), maximo=float(valores[tem].max()))]
    if not tem.all():
        linhas.append(t("ui.graf.cfd.equacao_faltam", n=int((~tem).sum()), total=len(valores)))
    return linhas
