"""Os gráficos da abertura mínima de choke (a aba Charts da análise «choke_abertura»; os pontos vêm de
core/dnv/choke_graficos.py):

  a abertura recomendada contra V_c — para a linha da carga de areia do caso, a abertura mínima de cada faixa de V_c
  (a linha grossa) e a faixa de operação recomendada, da mínima a 100 % do Cv máximo (a área clara); em cada degrau o
  círculo CHEIO marca a ponta que pertence à faixa e o VAZADO a que não pertence (a leitura 8 da D-2026-12-17-2); o
  ponto de operação (V_c, a abertura) do caso. Acima de 400 m/s não há degrau: a linha vertical marca a V_c do caso.

  V_c contra a queda de pressão — a curva da equação com as massas específicas do caso, as velocidades das fronteiras
  da tabela (linhas finas) e o ponto de operação.

Os números exatos ficam no texto abaixo do gráfico (com as casas da tela e o exato na dica) e na aba Results."""
from __future__ import annotations

from core.dnv.choke_graficos import Degrau

COR_LINHA = "#2c7bb6"
COR_FAIXA = "#abd9e9"
COR_PONTO = "#d7191c"
COR_FRONTEIRA = "#7b8794"
MARGEM = 1.05            # a folga dos eixos acima do maior valor desenhado
TOPO_ABERTURA = 100.0    # [%] a faixa recomendada vai da abertura mínima a 100 % do Cv máximo


def plotar_abertura(eixos, degraus: tuple[Degrau, ...], v_c: float, abertura: float | None, rotulo_x: str,
                    rotulo_y: str, rotulo_faixa: str, rotulo_minima: str, rotulo_ponto: str, rotulo_fora: str) -> None:
    for i, d in enumerate(degraus):
        eixos.fill_between([d.v_inicio, d.v_fim], [d.abertura, d.abertura], [TOPO_ABERTURA, TOPO_ABERTURA],
                           color=COR_FAIXA, alpha=0.5, linewidth=0.0, label=rotulo_faixa if i == 0 else None)
        eixos.plot([d.v_inicio, d.v_fim], [d.abertura, d.abertura], color=COR_LINHA, linewidth=2.0,
                   label=rotulo_minima if i == 0 else None)
        eixos.plot([d.v_inicio], [d.abertura], marker="o", color=COR_LINHA, markersize=6)
        eixos.plot([d.v_fim], [d.abertura], marker="o", markersize=6, color=COR_LINHA,
                   markerfacecolor=COR_LINHA if d.fecha_em_cima else "white")
    if abertura is not None:
        eixos.plot([v_c], [abertura], marker="D", color=COR_PONTO, markersize=8, linestyle="none", label=rotulo_ponto)
    else:
        eixos.axvline(v_c, color=COR_PONTO, linestyle="--", linewidth=1.2, label=rotulo_fora)
    eixos.set_xlim(0.0, MARGEM * max(degraus[-1].v_fim, v_c))
    eixos.set_ylim(0.0, MARGEM * TOPO_ABERTURA)
    eixos.set_xlabel(rotulo_x, loc="right")
    eixos.set_ylabel(rotulo_y)
    eixos.grid(True, alpha=0.3)
    _legenda_embaixo(eixos)


def _legenda_embaixo(eixos) -> None:
    """A legenda FORA dos eixos, embaixo da figura (como na validação): dentro, ela cobria os degraus e a faixa. Numa
    coluna só: os textos do choke são longos, e em duas colunas a legenda (medida a 100 dpi, o padrão do matplotlib)
    ocupava 494 a 510 px — no limite da figura de 505 a 517 px da janela de 1280 × 800 (BUGS.md §24)."""
    eixos.figure.legend(*eixos.get_legend_handles_labels(), loc="outside lower center", ncol=1)


def plotar_vc(eixos, curva: list[tuple[float, float]], fronteiras: tuple[tuple[float, float], ...], dp: float,
              v_c: float, rotulo_x: str, rotulo_y: str, rotulo_curva: str, rotulo_fronteiras: str,
              rotulo_ponto: str) -> None:
    eixos.plot([p[0] for p in curva], [p[1] for p in curva], color=COR_LINHA, linewidth=1.5, label=rotulo_curva)
    topo = MARGEM * max(max(p[1] for p in curva), v_c)
    primeira = True
    for v, _queda in fronteiras:
        if v <= topo:
            eixos.axhline(v, color=COR_FRONTEIRA, linestyle=":", linewidth=1.0,
                          label=rotulo_fronteiras if primeira else None)
            primeira = False
    eixos.plot([dp], [v_c], marker="D", color=COR_PONTO, markersize=8, linestyle="none", label=rotulo_ponto)
    eixos.set_xlim(0.0, curva[-1][0])
    eixos.set_ylim(0.0, topo)
    eixos.set_xlabel(rotulo_x, loc="right")
    eixos.set_ylabel(rotulo_y)
    eixos.grid(True, alpha=0.3)
    _legenda_embaixo(eixos)
