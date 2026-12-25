"""A conta do RISER flexível: a erosão da carcaça (DNV-RP-O501 secção 4.11, o modelo de curva da 4.7 com as regras
a) a d)) com o caso da análise de erosão BASE, que tem de ser um flexível. Nenhuma física nova: é o executor, com
UM campo trocado no caso — o MBR — quando o raio local do perfil é escolhido.

A secção 4.11 b) pede o menor raio de curvatura EM OPERAÇÃO, considerando também o comportamento dinâmico; a nota
3) aceita, conservadoramente, o MBR de projeto. A escolha do dono (D-2026-12-19-1):
  - o PADRÃO é o MBR de projeto da base: a conta é a da base, uma só; o perfil (core/geometria/riser.py) é desenhado
    e o seu menor raio é comparado com o MBR — um raio do perfil MENOR que o MBR vira aviso (o MBR de projeto não é
    o menor raio daquele perfil);
  - com `r_do_perfil`, cada ponto com raio finito é calculado com o SEU raio (o caso da base com mbr = R do ponto);
    a perda que governa é a maior. Avisos: sempre, que o raio local entrou por escolha e que a referência pede o
    raio em operação com a dinâmica; na catenária, que ela é estática; quando o menor raio do perfil é MAIOR que o
    MBR de projeto, que a perda sai menor que a do MBR (menos conservadora).
Os pontos sem raio (as pontas dos pontos importados) e os retos (raio infinito) ficam sem perda: o modelo de curva
não se aplica a eles. O aviso do modelo de curva acima de 50 diâmetros (4.11) vem UMA vez, com quantos pontos e o
maior R/D, em vez de um por ponto.

Por último, nos dois caminhos, os avisos da conferência da seção (core/geometria/secao_flexivel.py, D-2026-12-19-6):
a seção é só desenho, e a conferência não muda número nenhum.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

from core.dnv import executor
from core.dnv.avisos import Aviso, ErroEntrada
from core.dnv.caso import Caso
from core.dnv.componentes.flexivel import R_MAX_DIAMETROS
from core.dnv.resultado import Resultado
from core.geometria import secao_flexivel
from core.geometria.camadas import conferencia
from core.geometria.riser import EntradasRiser, Perfil, PontoPerfil, perfil

AVISO_R_MAXIMO = "aviso.flexivel_r_maximo"


@dataclass
class PontoCalculado:
    ponto: PontoPerfil
    caso: Caso
    resultado: Resultado


@dataclass
class ResultadoRiser:
    entradas: EntradasRiser
    caso_base: Caso                 # o caso da base com que a conta foi feita (o MBR de projeto é caso_base.mbr)
    perfil: Perfil
    base: Resultado                 # a conta com o MBR de projeto (sempre feita)
    pontos: list[PontoCalculado]    # vazio no padrão (MBR de projeto)
    avisos: list[Aviso]

    @property
    def governante(self) -> PontoCalculado | None:
        """Com o raio do perfil, o ponto de MAIOR perda anual E_L,y (o primeiro, no empate; sem E_L,y, a maior
        E_L,m); None no padrão."""
        if not self.pontos:
            return None
        com_taxa = [p for p in self.pontos if p.resultado.e_ly_mm_ano is not None]
        if com_taxa:
            maior = max(p.resultado.e_ly_mm_ano for p in com_taxa)
            return next(p for p in com_taxa if p.resultado.e_ly_mm_ano == maior)
        maior = max(p.resultado.e_lm_mm_ton for p in self.pontos)
        return next(p for p in self.pontos if p.resultado.e_lm_mm_ton == maior)

    @property
    def resultado(self) -> Resultado:
        """O resultado que vale: o do ponto que governa (raio do perfil) ou o da base (MBR de projeto)."""
        g = self.governante
        return self.base if g is None else g.resultado

    @property
    def caso_governante(self) -> Caso:
        """O caso do resultado que vale: o do ponto que governa (o caso da base com mbr = R do ponto) ou o da base
        (MBR de projeto). É o caso que os gráficos de sensibilidade, vida e F(α) usam com o riser selecionado:
        executor.calcular(caso_governante) reproduz `resultado` ao bit."""
        g = self.governante
        return self.caso_base if g is None else g.caso


def _da_secao(entradas: EntradasRiser, base: Caso) -> list[Aviso]:
    """Os da pilha e os dos dados de cada camada; nenhum muda a conta."""
    return secao_flexivel.conferir(entradas.camadas, entradas.familia) + conferencia.conferir(base.d, entradas.camadas, base.t_fita_mm)


def calcular(entradas: EntradasRiser, base: Caso) -> ResultadoRiser:
    if base.componente != "flexivel":
        raise ErroEntrada("erro.riser.base_componente", componente=base.componente)
    resultado_base = executor.calcular(base)
    prf = perfil(entradas)
    menor = prf.menor_raio
    avisos: list[Aviso] = list(resultado_base.avisos)
    calculados: list[PontoCalculado] = []
    if not entradas.r_do_perfil:
        if menor is not None and menor.r < base.mbr:
            avisos.append(Aviso("aviso.riser.r_abaixo_mbr", {"r": menor.r, "ponto": menor.numero, "s": menor.s,
                                                              "mbr": base.mbr}))
        avisos += _da_secao(entradas, base)
        return ResultadoRiser(entradas, base, prf, resultado_base, [], executor.sem_repeticao(avisos))
    if menor is None:
        raise ErroEntrada("erro.riser.sem_raio")
    avisos = [a for a in avisos if a.chave != AVISO_R_MAXIMO]
    avisos.append(Aviso("aviso.riser.r_do_perfil", {}))
    if entradas.fonte == "catenaria":
        avisos.append(Aviso("aviso.riser.catenaria_estatica", {}))
    if menor.r > base.mbr:
        avisos.append(Aviso("aviso.riser.r_acima_mbr", {"r": menor.r, "mbr": base.mbr}))
    acima_50 = 0
    maior_r_d = 0.0
    for ponto in prf.pontos:
        if ponto.r is None or not math.isfinite(ponto.r):
            continue
        caso = replace(base, mbr=ponto.r)
        try:
            resultado = executor.calcular(caso)
        except ErroEntrada as erro:
            raise ErroEntrada("erro.riser.ponto", ponto=ponto.numero, erro=erro) from erro
        for aviso in resultado.avisos:
            if aviso.chave == AVISO_R_MAXIMO:
                acima_50 += 1
                maior_r_d = max(maior_r_d, aviso.params["valor"])
            else:
                avisos.append(aviso)
        calculados.append(PontoCalculado(ponto, caso, resultado))
    if acima_50:
        avisos.append(Aviso("aviso.riser.r_acima_50d", {"n": acima_50, "maximo": R_MAX_DIAMETROS,
                                                         "maior": maior_r_d}))
    avisos += _da_secao(entradas, base)
    return ResultadoRiser(entradas, base, prf, resultado_base, calculados, executor.sem_repeticao(avisos))
