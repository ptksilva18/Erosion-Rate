"""DE ONDE PARTE O ESCOAMENTO DE UM FLUIDO QUE SE COMPRIME: a pressão e a temperatura da conta em uma dimensão (core/cfd/em_uma_dimensao.py) nas
estações da malha, uma por fatia de células. A velocidade e a turbulência são as de core/cfd/contorno.py. É só o começo: o que a simulação dá no fim
não depende dele.

Uma perna cega começa com o estado do encontro em que ela nasce. Onde a conta em uma dimensão chega à velocidade do som ela para, e dali à saída os
campos começam no último estado dela.

OS AVISOS de antes da simulação saem da mesma conta (`avisos`). Se o escoamento chega nela à velocidade do som, a vazão não passa. Se não chega, vale a
FOLGA do lugar de maior Mach: quanto a vazão por área ainda poderia crescer ali, sem mais atrito, até a velocidade do som. A conta não tem a perda das
curvas, dos tês e das quinas, que a gasta. Com menos de FOLGA_MINIMA sai um aviso: das três reduções da prova com o mesmo desenho, a de 13 % de folga e
a de 6 % passam, e a de 2 % não passa (BUGS.md §47). NAS JANELAS DE UM CHOKE a folga que se pede é outra: a do jato, que aperta depois da quina e enche no
mínimo 61 % delas (core/cfd/em_uma_dimensao.CONTRACAO).

O PESO DO FLUIDO fica fora da simulação, como no de densidade constante (core/cfd/contorno.py). Ali ele não muda o escoamento; aqui muda, porque embaixo a
pressão é maior e o gás ocupa menos. Entre o ponto mais baixo e o mais alto dos eixos dos tubos, a uma altura H um do outro, a densidade mudaria de
    ρ_m·g·H·(1 − b·ρ_m)/P₀,
a derivada da equação de estado a temperatura constante, na entrada. Acima de DENSIDADE_MAXIMA, o mesmo limite de um fluido de densidade constante, sai
um aviso.
"""
from __future__ import annotations

from dataclasses import replace

import numpy as np

from core.cfd import em_uma_dimensao, ordem_celulas
from core.cfd.contorno import PRESSAO, TEMPERATURA
from core.cfd.em_uma_dimensao import CONTRACAO, EmLinha
from core.cfd.fluido import RE_TURBULENTO, Fluido
from core.cfd.malha_bloco import NO_JATO, Malha
from core.cfd.resultado_escoamento import DENSIDADE_MAXIMA, atrito_desenvolvido
from core.dnv.avisos import Aviso
from core.geometria.malha3d import Ponto3

FOLGA_MINIMA = 0.1           # [-]
FOLGA_DO_JATO = 1.0 / CONTRACAO - 1.0        # a que o aperto do jato gasta nas janelas de um choke, no máximo [-]


def em_linha(fluido: Fluido, malha: Malha, rugosidade: float) -> EmLinha:
    """A conta nas estações dos tubos da linha de centro, da entrada à saída, sem as pernas cegas; a de um encontro aparece uma vez por tubo. Onde uma
    haste entra, o diâmetro é o do círculo com a área que ela deixa livre. Com a carcaça exata a parede da conta é a de um tubo com a perda de pressão
    dela."""
    rugosidade = rugosidade if malha.rugosidade_equivalente is None else malha.rugosidade_equivalente
    s, d, antes = [], [], 0.0
    for tubo in malha.tubos[:malha.n_na_linha]:
        s.append(antes + tubo.estacoes)
        d.append(tubo.diametros_livres)
        antes += float(tubo.estacoes[-1])

    def atrito(g: float, diametro: float) -> float:
        re = g * diametro / fluido.mu
        do_tubo = atrito_desenvolvido(re, fluido.modelo, rugosidade / diametro)
        return atrito_desenvolvido(RE_TURBULENTO, fluido.modelo, rugosidade / diametro) if do_tubo is None else do_tubo

    return em_uma_dimensao.seguir(fluido.mistura, fluido.u, np.concatenate(s), np.concatenate(d), atrito, malha.gargalo)


def pelo_peso(fluido: Fluido, malha: Malha, gravidade: Ponto3) -> float:
    """Quanto o peso da coluna de fluido mudaria a densidade entre o ponto mais baixo e o mais alto dos eixos [-]. `gravidade` em m/s²."""
    eixos = np.concatenate([tubo.varredura.triedros(tubo.estacoes)[:, 0] for tubo in malha.tubos])
    return fluido.rho * float(np.ptp(eixos @ np.array(gravidade))) * (1.0 - fluido.mistura.b * fluido.rho) / fluido.mistura.p0


def avisos(fluido: Fluido, linha: EmLinha, malha: Malha, gravidade: Ponto3) -> list[Aviso]:
    peso = pelo_peso(fluido, malha, gravidade)
    do_peso = [Aviso("aviso.cfd.peso_do_fluido", {"valor": 100.0 * peso, "maximo": 100.0 * DENSIDADE_MAXIMA})] if peso > DENSIDADE_MAXIMA else []
    return do_peso + _do_som(fluido, linha, malha.dominio.linha.comprimento)


def _do_som(fluido: Fluido, linha: EmLinha, comprimento: float) -> list[Aviso]:
    if linha.som is not None:
        if linha.som_no_gargalo:
            return [Aviso("aviso.cfd.som_no_choke", {})]
        return [Aviso("aviso.cfd.som_no_corte", {"s": linha.som, "comprimento": comprimento})]
    do_jato = [] if linha.jato is None or linha.jato.folga >= FOLGA_DO_JATO else [
        Aviso("aviso.cfd.perto_do_som_choke", {"folga": 100.0 * linha.jato.folga, "cheio": 100.0 * CONTRACAO})]
    i = int(np.argmax(linha.mach))
    la = replace(fluido.mistura, p0=float(linha.p[i]), t0=float(linha.t[i]))
    folga = la.vazao_maxima(float(linha.mach[i]) * la.som(la.p0, la.t0)) - 1.0
    if folga < FOLGA_MINIMA:
        do_jato.append(Aviso("aviso.cfd.perto_do_som", {"mach": float(linha.mach[i]), "folga": 100.0 * folga}))
    return do_jato


def _no_jato(linha: EmLinha, malha: Malha) -> tuple[float, float]:
    """(a pressão, a temperatura) nas janelas de um choke; sem ela, as de onde a conta parou."""
    if linha.jato is not None:
        return linha.jato.p, linha.jato.t
    ali = 0 if malha.gargalo is None else malha.gargalo.depois
    return float(linha.p[ali]), float(linha.t[ali])


def campos(linha: EmLinha, malha: Malha) -> dict[str, np.ndarray]:
    """O valor de cada célula da pressão e da temperatura, na ordem do solver."""
    por_tubo: list[tuple[np.ndarray, np.ndarray]] = []
    lido = 0
    for tubo in malha.tubos[:malha.n_na_linha]:
        do_tubo = slice(lido, lido + tubo.n_estacoes)
        por_tubo.append(tuple((v[do_tubo][:-1] + v[do_tubo][1:]) / 2.0 for v in (linha.p, linha.t)))
        lido += tubo.n_estacoes
    do_no = {te.cega: por_tubo[te.chega] for te in malha.tes}
    lugares, saida = ordem_celulas.lugares(malha), {}
    for k, nome in enumerate((PRESSAO, TEMPERATURA)):
        valores = []
        for i, tubo in enumerate(malha.tubos):
            por_fatia = por_tubo[i][k] if i < malha.n_na_linha else np.full(tubo.n_ao_longo, do_no[i][k][-1])
            valores.append(np.repeat(por_fatia[:, None], malha.secao.n_celulas, axis=1))
        do_tubo, camadas = malha.fora_dos_tubos
        if len(do_tubo):
            soltas = np.full(len(do_tubo), _no_jato(linha, malha)[k])
            for i in np.unique(do_tubo[do_tubo != NO_JATO]):
                soltas[do_tubo == i] = por_tubo[i][k][camadas[do_tubo == i]]
            valores.append(soltas)
        saida[nome] = lugares.no_solver(valores)
    return saida
