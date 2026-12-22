"""A análise «vazão de areia pela sonda»: a areia que explica a erosão que a sonda intrusiva mediu — DNV-RP-O501, secção
4.10, Eq. 4.63 (a conta: core/dnv/componentes/sonda.py, `vazao_areia_medida`).

    m_p = E_L,measured / (E_L,m · C_unit')          [kg/s]

A base é a análise de erosão da SONDA (o tubo, o escoamento, a areia, o material e o ângulo dela): dela sai o E_L,m
[mm/ton]. A carga de areia digitada na base não entra na conta inversa; ela só se compara com a deduzida. A entrada é a
perda de espessura medida, em mm/ano.

O fechamento: o caso da base com a areia deduzida (kg/s) volta pelo executor e tem de dar a perda medida; os avisos da
análise são os DESSA conta (o ppmV conferido é o da areia deduzida, não o da base), mais o da Eq. 4.63: a norma manda
não usar a inversa com V_m < 5 m/s (a distribuição da areia na secção é incerta).

O F(α) = 1 da base (4.10, passo 2) é conservador para a EROSÃO: dá mais perda por tonelada. Na inversa ele troca de
lado: a mesma perda medida se explica com MENOS areia (num dúctil, 60 % da areia, com a sonda a 90°). A conta segue a
base como ela está, e um aviso dá a areia com o F(α) da curva (D-2026-12-21-6).
"""
from __future__ import annotations

import dataclasses
import math
from dataclasses import dataclass, field
from typing import Any

from core.dnv import agentes, areia, executor, material_alvo
from core.dnv.angulo import f_material
from core.dnv.avisos import Aviso, ErroEntrada, exigir_nao_negativo, exigir_positivo
from core.dnv.caso import Caso
from core.dnv.choke_abertura import G_POR_KG
from core.dnv.componentes.sonda import V_MIN_INVERSA, vazao_areia_medida
from core.dnv.entradas import exatas, numero
from core.dnv.escala_escoamento import PontoVelocidade, escalar, ponto
from core.dnv.resultado import Resultado

CHAVES = ("e_medida_mm_ano",)
COMPONENTE_BASE = "sonda"
V_LIMITE = V_MIN_INVERSA   # [m/s] abaixo dela a inversa não se usa (Eq. 4.63)


@dataclass(frozen=True)
class EntradasSondaInversa:
    e_medida_mm_ano: float   # a perda de espessura medida pela sonda [mm/ano]


@dataclass
class ResultadoSondaInversa:
    entradas: EntradasSondaInversa
    caso_base: Caso
    m_p: float                    # a vazão de areia deduzida [kg/s]
    m_p_base: float               # a vazão de areia digitada na base [kg/s]
    e_lm_mm_ton: float            # a perda relativa da sonda [mm/ton]
    v_m: float                    # [m/s]
    ppmv: float | None            # a concentração em volume que m_p representa na vazão real (Eq. 4.20 invertida)
    caso_fechado: Caso            # a base com a areia deduzida
    fechado: Resultado            # a conta dele: E_L,y tem de voltar à perda medida
    avisos: list[Aviso] = field(default_factory=list)

    @property
    def g_s(self) -> float:
        return self.m_p * G_POR_KG

    @property
    def ton_ano(self) -> float:
        return areia.para_ton_ano(self.m_p)

    @property
    def razao_base(self) -> float | None:
        """deduzida / digitada na base; None sem areia na base."""
        return self.m_p / self.m_p_base if self.m_p_base > 0.0 else None


def validar(bruto: Any) -> EntradasSondaInversa:
    return EntradasSondaInversa(exigir_nao_negativo("E_L,measured", numero(exatas(bruto, CHAVES), CHAVES[0])))


def calcular(entradas: EntradasSondaInversa, base: Caso) -> ResultadoSondaInversa:
    if base.componente != COMPONENTE_BASE:
        raise ErroEntrada("erro.sonda_inversa.base_componente", componente=base.componente)
    direto = executor.calcular(base)
    v_m, q_m = direto.intermediarios["V_m"].valor, direto.intermediarios["Q_m"].valor
    m_p, avisos = vazao_areia_medida(entradas.e_medida_mm_ano, direto.e_lm_mm_ton, v_m)
    avisos += _aviso_f_conservador(entradas, base, m_p, v_m)
    rho_p = executor.densidade_particula(base, agentes.agente(base.agente))
    caso = dataclasses.replace(base, unidade_areia=areia.UnidadeAreia.KG_S.value, carga_areia=m_p)
    fechado = executor.calcular(caso)
    return ResultadoSondaInversa(entradas, base, m_p, direto.intermediarios["m_p"].valor, direto.e_lm_mm_ton, v_m,
                                 areia.ppmv_equivalente(m_p, rho_p, q_m), caso, fechado,
                                 executor.sem_repeticao(avisos + fechado.avisos))


def _aviso_f_conservador(entradas: EntradasSondaInversa, base: Caso, m_p: float, v_m: float) -> list[Aviso]:
    """Com o F(α) = 1 da base e o F(α) da curva abaixo de 1, a areia deduzida sai menor que a da curva: quanto."""
    if not base.f_conservador or m_p == 0.0:
        return []
    f = f_material(math.radians(base.alfa_sonda), material_alvo.do_caso(base))
    if f >= 1.0:   # um material frágil a 90°: a curva também dá 1
        return []
    pela_curva = executor.calcular(dataclasses.replace(base, f_conservador=False))
    m_p_curva, _ = vazao_areia_medida(entradas.e_medida_mm_ano, pela_curva.e_lm_mm_ton, v_m)
    return [Aviso("aviso.sonda_inversa.f_conservador", {"f": f, "deduzida": areia.para_ton_ano(m_p),
                                                         "da_curva": areia.para_ton_ano(m_p_curva)})]


def curva_velocidade(resultado: ResultadoSondaInversa, v_fim: float, pontos: int = 101) -> list[PontoVelocidade]:
    """(V_m [m/s], a areia deduzida [ton/ano], fora de uma faixa ou não) para a MESMA perda medida, com todas as vazões da
    base escaladas (core/dnv/escala_escoamento.py), de V_m = V_LIMITE a `v_fim`: abaixo de V_LIMITE a inversa não se usa."""
    fim = exigir_positivo("V_m", v_fim)
    if fim <= V_LIMITE:
        return []
    saida = []
    for i in range(pontos):
        v = V_LIMITE + (fim - V_LIMITE) * i / (pontos - 1)
        caso = escalar(resultado.caso_base, v / resultado.v_m)
        m_p, _ = vazao_areia_medida(resultado.entradas.e_medida_mm_ano, executor.calcular(caso).e_lm_mm_ton, v)
        saida.append(ponto(caso, v, areia.para_ton_ano(m_p)))
    return saida
