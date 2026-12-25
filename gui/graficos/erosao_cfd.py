"""Os gráficos da EROSÃO POR IMPACTO da análise de CFD (a aba Charts e o relatório):

  ao longo     a maior perda em volta do tubo e a média em volta, da entrada à saída, com os pontos de maior erosão numerados, a perda do modelo
               empírico no alvo (só o número, na legenda, quando ela passa de EMPIRICO_LONGE vezes a maior do CFD) e a faixa clara do alvo. Numa
               sonda, um losango marca a média na face da ponta dela, que é o que ela mede e o que o modelo empírico dá
  partículas   o pico com cada vez mais partículas e o erro estatístico dele: um pico que não assentou mostra-se aqui
               No corpo de um choke, que não é um tubo, as curvas param: os pontos dele ficam à distância do pé da perpendicular na linha de centro
  malha        o pico nas malhas do estudo contra o tamanho relativo das células e, quando a conta de Roache vale, o valor para onde ele vai

Tudo em mm por tonelada de areia. Cada função devolve o texto de baixo do gráfico, com as casas da tela e o exato
(gui/widgets/celulas.TradutorDuplo).
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from core.cfd import estudo_malha, resultado_areia
from core.cfd.dominio import ResultadoCFD
from core.cfd.erosao_disco import ErosaoGravada
from core.cfd.pernas import sondas
from core.cfd.resultado_areia import MapaErosao
from core.cfd.superficie import Superficie
from core.cfd.tempo_disco import TempoGravado
from core.cfd.trajetorias import Trajetorias
from core.dnv.componentes import saidas
from gui.graficos import legenda
from gui.widgets.celulas import TradutorDuplo, juntar
from gui.widgets.partes import DA_CARCACA, DO_CHOKE, nome, onde

AO_LONGO, PARTICULAS, MALHA = "cfd_erosao_ao_longo", "cfd_erosao_particulas", "cfd_erosao_malha"
GRAFICOS = (AO_LONGO, PARTICULAS, MALHA)
COR_MAIOR, COR_MEDIA, COR_EMPIRICO, COR_FAIXA, COR_EXTRAPOLADO = "#0072B2", "#E69F00", "#d7191c", "#abd9e9", "#009E73"
COR_PONTA = "#CC79A7"
EMPIRICO_LONGE = 3.0            # acima de tantas vezes a maior perda do CFD, a linha do empírico achataria as curvas: a escala fica com elas
SOBRA_NO_ALTO = 1.15            # e o eixo acaba um pouco acima da maior perda, com lugar para o número do ponto


@dataclass(frozen=True)
class DadosDaErosao:
    """Uma erosão calculada das entradas de agora; as duas funções leem o disco só quando um desenho as pede (ErroEntrada quando os arquivos
    saíram do lugar)."""

    conta: ResultadoCFD
    gravada: ErosaoGravada                             # com os números
    estudo_atual: bool                                 # se o estudo de malha do registro é o destas entradas
    mapa: Callable[[], tuple[Superficie, MapaErosao]]
    caminhos: Callable[[], Trajetorias]
    tempo: TempoGravado | None = None                  # o escoamento no tempo em que os grãos andaram; None com o permanente


def vezes_da_ponta(d: DadosDaErosao) -> float | None:
    """Quantas vezes a perda do modelo empírico é a média na face da ponta de uma sonda; None sem uma, ou sem perda no modelo empírico."""
    ponta, empirico = d.gravada.numeros.ponta, d.conta.alvo.e_lm_mm_ton
    return None if ponta is None or not empirico > 0.0 else saidas.mm_por_ton(ponta.e_lm) / empirico


def ao_longo(eixos, d: DadosDaErosao, t: TradutorDuplo) -> str:
    a, dominio = resultado_areia.ao_longo(*d.mapa()), d.conta.dominio
    if dominio.s1_alvo > dominio.s0_alvo:
        eixos.axvspan(dominio.s0_alvo, dominio.s1_alvo, color=COR_FAIXA, alpha=0.4, linewidth=0.0)
    else:
        eixos.axvline(dominio.s0_alvo, color=COR_FAIXA, linewidth=2.0)
    eixos.plot(a.s, saidas.mm_por_ton(a.maior), color=COR_MAIOR, linewidth=1.2, label=t("ui.graf.cfd.erosao_maior"))
    eixos.plot(a.s, saidas.mm_por_ton(a.media), color=COR_MEDIA, linewidth=1.2, linestyle="--", label=t("ui.graf.cfd.erosao_media"))
    ponta, vezes = d.gravada.numeros.ponta, vezes_da_ponta(d)
    if ponta is not None:
        (s, _haste), = sondas(dominio)                 # no corte; o s do alvo da análise de base é o da linha dela
        eixos.plot([s], [saidas.mm_por_ton(ponta.e_lm)], "D", color=COR_PONTA, markersize=6, label=t("ui.graf.cfd.erosao_ponta"))
    empirico, maior = d.conta.alvo.e_lm_mm_ton, saidas.mm_por_ton(max([float(np.nanmax(a.maior)), *(p.e_lm for p in d.gravada.numeros.pontos)]))
    longe = 0.0 < EMPIRICO_LONGE * maior < empirico
    if longe:
        eixos.plot([], [], color=COR_EMPIRICO, linestyle=":", linewidth=1.5, label=t("ui.graf.cfd.erosao_empirica_longe", valor=empirico))
    else:
        eixos.axhline(empirico, color=COR_EMPIRICO, linestyle=":", linewidth=1.5, label=t("ui.graf.cfd.erosao_empirica"))
    linhas = [t("ui.graf.cfd.erosao_ao_longo_texto", d=resultado_areia.disco_d(d.conta))]
    na_cega = []
    for i, ponto in enumerate(d.gravada.numeros.pontos, start=1):
        if ponto.na_perna_cega:                        # a perna cega não está na linha de centro
            na_cega.append(str(i))
            continue
        eixos.plot([ponto.s], [saidas.mm_por_ton(ponto.e_lm)], "o", color=COR_MAIOR, markersize=5)
        eixos.annotate(str(i), (ponto.s, saidas.mm_por_ton(ponto.e_lm)), textcoords="offset points", xytext=(6, 3))
    if na_cega:
        linhas.append(t("ui.graf.cfd.erosao_na_cega", pontos=", ".join(na_cega)))
    pico = d.gravada.numeros.pico
    if any(p.parte in DO_CHOKE for p in d.gravada.numeros.partes):
        linhas.append(t("ui.graf.cfd.erosao_no_choke"))
    if pico is None:
        linhas.append(t("ui.cfd.areia.sem_erosao"))
    elif pico.parte in DO_CHOKE:
        linhas.append(t("ui.graf.cfd.erosao_pico_choke", pico=saidas.mm_por_ton(pico.e_lm), lugar=onde(d.conta, pico, t), empirico=empirico))
    else:
        valor = saidas.mm_por_ton(pico.e_lm)
        linhas.append(t("ui.graf.cfd.erosao_pico", pico=valor, s=pico.s, empirico=empirico, vezes=valor / empirico)
                      if empirico > 0.0 and ponta is None else t("ui.graf.cfd.erosao_pico_so", pico=valor, s=pico.s))
        if pico.parte in DA_CARCACA:
            linhas.append(t("ui.graf.cfd.erosao_na_tira", parte=nome(pico.parte, t)))
    if vezes is not None:
        linhas.append(t("ui.graf.cfd.erosao_ponta_texto", ponta=saidas.mm_por_ton(ponta.e_lm), empirico=empirico, vezes=vezes))
    eixos.set_ylim(0.0, SOBRA_NO_ALTO * maior if longe else None)
    _nomes(eixos, t("ui.graf.cfd.s"), t)
    legenda.embaixo(eixos)
    return juntar(linhas)


def particulas(eixos, d: DadosDaErosao, t: TradutorDuplo) -> str:
    numeros = d.gravada.numeros
    if numeros.pico is None:
        eixos.set_axis_off()
        return t("ui.cfd.areia.sem_erosao")
    n = [a.particulas for a in numeros.estudo]
    picos = [saidas.mm_por_ton(a.pico) for a in numeros.estudo]
    barras = [saidas.mm_por_ton(a.erro * a.pico) for a in numeros.estudo]
    eixos.axhspan(picos[-1] * (1.0 - d.gravada.erro_pct / 100.0), picos[-1] * (1.0 + d.gravada.erro_pct / 100.0), color=COR_FAIXA, alpha=0.4,
                  linewidth=0.0)
    eixos.errorbar(n, picos, yerr=barras, color=COR_MAIOR, marker="o", markersize=5, linewidth=1.2, capsize=4)
    eixos.set_xscale("log", base=2)
    eixos.set_xticks(n, [str(k) for k in n])
    eixos.minorticks_off()
    _nomes(eixos, t("ui.graf.cfd.erosao_n"), t)
    linhas = [t("ui.graf.cfd.erosao_particulas_texto", erro=d.gravada.erro_pct)]
    linhas += [t("ui.graf.cfd.erosao_particulas_linha", n=k, pico=pico, erro=100.0 * a.erro) for k, pico, a in zip(n, picos, numeros.estudo)]
    return juntar(linhas)


def malha(eixos, d: DadosDaErosao, t: TradutorDuplo) -> str:
    estudo = d.gravada.estudo
    if estudo is None or not d.estudo_atual:
        eixos.set_axis_off()
        return t("ui.graf.cfd.sem_estudo_malha")
    niveis = estudo.niveis
    passo = [(niveis[0].celulas / nivel.celulas) ** (1.0 / 3.0) for nivel in niveis]       # 1 é a malha da análise
    picos = [saidas.mm_por_ton(nivel.pico) for nivel in niveis]
    eixos.errorbar(passo, picos, yerr=[pico * nivel.erro for pico, nivel in zip(picos, niveis)], color=COR_MAIOR, marker="o", markersize=5,
                   linewidth=1.2, capsize=4, label=t("ui.graf.cfd.erosao_pico_malha"))
    conta = estudo_malha.roache(niveis) if estudo_malha.semelhantes(d.conta.entradas) else None
    if conta is not None:
        eixos.errorbar([1.0], [picos[0]], yerr=[conta.indice * picos[0]], color=COR_EXTRAPOLADO, linewidth=4.0, alpha=0.5, capsize=0.0,
                       label=t("ui.graf.cfd.erosao_indice"))
        eixos.plot([0.0], [saidas.mm_por_ton(conta.extrapolado)], marker="*", markersize=11, linestyle="none", color=COR_EXTRAPOLADO,
                   label=t("ui.graf.cfd.erosao_extrapolado"))
    eixos.set_xlim(0.0 if conta is None else -0.1, None)
    eixos.margins(y=0.1)                               # a estrela não encosta na borda
    eixos.set_ylim(0.0, None)
    _nomes(eixos, t("ui.graf.cfd.erosao_passo"), t)
    legenda.embaixo(eixos)
    linhas = [t("ui.graf.cfd.erosao_malha_linha", n=nivel.celulas, h1=1.0e6 * nivel.h1, pico=pico, erro=100.0 * nivel.erro)
              for nivel, pico in zip(niveis, picos)]
    return juntar([t("ui.graf.cfd.erosao_malha_texto"), *linhas, *do_estudo(d, t)])


def do_estudo(d: DadosDaErosao, t: TradutorDuplo) -> list[str]:
    """O que as três malhas dizem juntas; vazio enquanto faltam."""
    niveis = d.gravada.estudo.niveis
    if len(niveis) < estudo_malha.MALHAS:
        return []
    conta = estudo_malha.roache(niveis) if estudo_malha.semelhantes(d.conta.entradas) else None
    linhas = [t("ui.cfd.areia.estudo.dispersao", valor=100.0 * estudo_malha.dispersao(niveis)) if conta is None else
              t("ui.cfd.areia.estudo.roache", ordem=conta.ordem, extrapolado=saidas.mm_por_ton(conta.extrapolado), indice=100.0 * conta.indice)]
    if estudo_malha.no_ruido(niveis):
        linhas.append(t("ui.cfd.areia.estudo.no_ruido"))
    return linhas


def _nomes(eixos, horizontal: str, t: TradutorDuplo) -> None:
    eixos.set_xlabel(horizontal, loc="right")
    eixos.set_ylabel(t("ui.graf.cfd.erosao_eixo"))
    eixos.grid(True, alpha=0.3)
