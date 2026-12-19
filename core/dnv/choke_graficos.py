"""Os pontos dos gráficos da abertura mínima de choke (a aba Charts da análise «choke_abertura») — DNV-RP-O501,
secção 4.12.3, Figura 4-8. Nenhuma tabela nova: os degraus saem de `choke_abertura.abertura_minima` e a curva de
`choke_abertura.velocidade_por_queda`, as mesmas funções da conta.

A abertura recomendada contra V_c (`degraus`): para a carga de areia do caso [g/s], a linha da tabela é fixa e a
abertura mínima é constante em cada faixa de V_c. Com a leitura 8 da D-2026-12-17-2 cada faixa fecha embaixo e abre
em cima — [0, 50), [50, 100), [100, 200) — e a última fecha nos dois lados, [200, 400]; o valor de cada degrau é o
que a função do domínio devolve no INÍCIO da faixa (o ponto fechado), e `fecha_em_cima` diz se o fim também é dela.
Acima de 400 m/s a tabela não dá abertura (nenhum degrau: sem extrapolar).

V_c contra a queda de pressão (`curva_vc`): V_c = (4·ΔP/(ρ_1,m + ρ_2,m))^(1/2) com ΔP = P1 − P2, as massas
específicas FIXAS nos valores do caso e P1 fixo no do caso, de ΔP = 0 (P2 = P1) a ΔP = P1 (P2 → 0: o fim do eixo,
um limite). Numa linha real ρ_2,m muda com P2 (o gás se expande): a curva é a da equação com os números do caso, não
um modelo do escoamento — o texto do gráfico diz isso. `queda_por_velocidade` dá, exata, a queda em que V_c cruza
cada fronteira das colunas (50, 100, 200, 400 m/s).
"""
from __future__ import annotations

from dataclasses import dataclass

from core.dnv import choke_abertura as ca
from core.dnv.avisos import exigir_nao_negativo, exigir_positivo
from core.dnv.constantes import PA_POR_BAR

N_CURVA = 201   # os pontos da curva V_c(ΔP), de ΔP = 0 a ΔP = P1 (a resolução do desenho: a curva é exata em cada um)


@dataclass(frozen=True)
class Degrau:
    """Uma faixa de V_c [m/s] da Figura 4-8 com a abertura mínima [% do Cv máximo] da linha da carga do caso."""

    v_inicio: float
    v_fim: float
    abertura: float
    fecha_em_cima: bool


def degraus(carga_g_s: float) -> tuple[Degrau, ...]:
    """As quatro faixas de V_c com a abertura da linha da `carga_g_s` (o docstring do módulo)."""
    carga = exigir_nao_negativo("carga", carga_g_s)
    inicios = (0.0,) + ca.FAIXAS_VC[:-1]
    saida = []
    for i, (inicio, fim) in enumerate(zip(inicios, ca.FAIXAS_VC)):
        abertura, _ = ca.abertura_minima(inicio, carga)
        saida.append(Degrau(inicio, fim, abertura, i == len(ca.FAIXAS_VC) - 1))
    return tuple(saida)


def curva_vc(p1_bara: float, rho1_m: float, rho2_m: float, n: int = N_CURVA) -> list[tuple[float, float]]:
    """(ΔP [bar], V_c [m/s]) em n pontos IGUALMENTE espaçados de ΔP = 0 a ΔP = P1: ΔP_i = P1·i/(n − 1)."""
    p1 = exigir_positivo("P1", p1_bara)
    if not isinstance(n, int) or isinstance(n, bool) or n < 2:
        raise ValueError(f"n = {n!r}: a curva pede pelo menos 2 pontos")   # um erro do programa, não do usuário
    pontos = []
    for i in range(n):
        dp_bar = p1 * i / (n - 1)
        pontos.append((dp_bar, ca.velocidade_por_queda(dp_bar * PA_POR_BAR, rho1_m, rho2_m)))
    return pontos


def queda_bar(p1_bara: float, p2_bara: float) -> float:
    """A queda P1 − P2 [bar] do caso (o ponto de operação no eixo da curva); P1 < P2 é recusado, como na conta."""
    return exigir_nao_negativo("P1-P2", exigir_positivo("P1", p1_bara) - exigir_positivo("P2", p2_bara))


def quedas_nas_fronteiras(rho1_m: float, rho2_m: float) -> tuple[tuple[float, float], ...]:
    """(a fronteira V_c [m/s], a queda P1 − P2 [bar] em que V_c a alcança) para 50, 100, 200 e 400 m/s."""
    return tuple((v, ca.queda_por_velocidade(v, rho1_m, rho2_m) / PA_POR_BAR) for v in ca.FAIXAS_VC)
