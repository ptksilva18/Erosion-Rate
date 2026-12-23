"""A EROSÃO DE CADA CHOQUE, pelo modelo de resposta da referência de cálculo (C.9: o padrão num CFD é o modelo dela), e a soma nas faces.

Cada choque é uma partícula que leva a massa dela de areia contra a parede, com a velocidade U e o ângulo α de antes do rebote. A Eq. 3.1
dá a massa de parede que sai por massa de areia, e a densidade ρ_t dela, o volume:
    v = K·U^n·F(α)/ρ_t      [m³ de parede por kg de areia que bate]
Com N partículas lançadas, cada uma leva 1/N da areia, e um choque tira w = v/N [m³ por kg de areia que passa pelo tubo]. A perda de
espessura relativa numa área A da parede é a soma dos choques nela sobre a área (Eq. 4.3):
    E_L,m = Σ w/A           [m/kg]
As outras saídas (mm/ton, mm/ano, mm) são as de sempre (core/dnv/componentes/saidas.py).

O ÂNGULO é o que a velocidade faz com a face em que a partícula bateu: sen α = U·n/|U|, com n a normal da face para fora do fluido. É a
mesma face em que o solver a faz ricochetear. As faces em volta do tubo fazem um polígono: o ângulo de um choque erra até meia face para
cada lado, e na média de um disco isso se cancela.

F(α) é a de core/dnv/angulo.py, Eq. 3.3 e 3.4, para um arranjo de ângulos de uma vez; a régua confere uma contra a outra.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from core.cfd.impactos import Impactos
from core.cfd.superficie import Superficie
from core.dnv import agentes, material_alvo
from core.dnv.caso import Caso
from core.dnv.constantes import DUCTIL_A, DUCTIL_B, DUCTIL_C, DUCTIL_K
from core.dnv.materiais import Ductilidade


@dataclass(frozen=True)
class Resposta:
    """O que a parede e a areia põem na Eq. 3.1. Outra resposta não pede outra simulação: os choques são os mesmos."""

    k: float                      # [(m/s)^-n]
    n: float
    rho_t: float                  # [kg/m³]
    ductilidade: Ductilidade


@dataclass(frozen=True)
class Choques:
    """O que sai de cada choque, na ordem de core/cfd/impactos.Impactos."""

    velocidade: np.ndarray        # o módulo [m/s]
    angulo: np.ndarray            # [rad]
    w: np.ndarray                 # [m³ por kg de areia lançada]


def resposta(caso: Caso) -> Resposta:
    """A da análise de erosão que está por baixo: o material dela e o K do agente erosivo (core/dnv/executor.py). ErroEntrada quando o
    material do usuário não está inteiro ou o agente não tem um K para ele."""
    mat = material_alvo.do_caso(caso)
    return Resposta(agentes.k_efetivo(agentes.agente(caso.agente), mat), mat.n, mat.rho_t, mat.ductilidade)


def f_alfa(alfa: np.ndarray, ductilidade: Ductilidade) -> np.ndarray:
    """Eq. 3.3 (dúctil) ou 3.4 (frágil); α em radianos, entre 0 e π/2."""
    if ductilidade is Ductilidade.FRAGIL:
        return 2.0 * alfa / math.pi
    s = np.sin(alfa)
    return DUCTIL_A * (s + DUCTIL_B * (s - s * s)) ** DUCTIL_K * (1.0 - np.exp(-DUCTIL_C * alfa))


def calcular(i: Impactos, superficie: Superficie, r: Resposta, lancadas: int) -> Choques:
    """`lancadas`: as partículas que entraram, também as que não bateram em lugar nenhum."""
    u = np.linalg.norm(i.velocidade, axis=1)
    contra = (i.velocidade * superficie.normais[i.face]).sum(axis=1)
    # uma velocidade nula não tem ângulo nem tira nada; e o arredondamento pode pôr um choque rasante do lado de dentro
    alfa = np.arcsin(np.clip(np.divide(contra, u, out=np.zeros_like(u), where=u > 0.0), 0.0, 1.0))
    return Choques(u, alfa, r.k * u ** r.n * f_alfa(alfa, r.ductilidade) / (r.rho_t * lancadas))


def por_face(i: Impactos, c: Choques, superficie: Superficie) -> np.ndarray:
    """E_L,m em cada face da parede [m/kg]."""
    return np.bincount(i.face, c.w, minlength=len(superficie)) / superficie.areas
