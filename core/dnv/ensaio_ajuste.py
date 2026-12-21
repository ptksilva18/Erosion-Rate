"""A análise «ajuste de K e n»: os parâmetros de resistência à erosão de um material a partir do ensaio dele —
DNV-RP-O501, Apêndice B.10 (a conta: core/dnv/ensaio_material.py).

As entradas: para cada velocidade de impacto do ensaio, U_p [m/s] e a perda E [kg de material por kg de areia] medida
no ângulo em que F(α) = 1; e um material da biblioteca (Tabela 3-2) só para comparação. As velocidades vão à conta em
ordem crescente (o n é a média das inclinações entre velocidades VIZINHAS), seja qual for a ordem digitada.

O que a análise devolve além de K e n:
  - em cada velocidade, a perda da curva ajustada K·U_p^n e a razão medida / ajustada (a dispersão do ensaio em volta da
    lei de potência: a B.10 não dá um critério de aceitação, e nenhum é inventado aqui);
  - o n local entre cada par de velocidades vizinhas, ln(E_2/E_1)/ln(U_2/U_1), cuja média é o n;
  - a perda do material de comparação na mesma velocidade, K_ref·U_p^n_ref (Eq. 3.1 com F(α) = 1), e a razão.
Avisos: menos de 3 velocidades (a B.6 pede no mínimo três); n ≤ 0 (a perda não cresce com a velocidade); perda acima de
1 kg/kg (mais material que areia: a unidade do ensaio é outra). A biblioteca de materiais continua a da Tabela 3-2: o K e
o n ajustados só entram na conta de erosão que os pede, a do material do usuário ligado a este ensaio
(core/dnv/material_alvo.py, D-2026-12-21-7).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

from core.dnv import ensaio_material, materiais
from core.dnv.avisos import Aviso, ErroEntrada
from core.dnv.entradas import exatas, numero
from core.dnv.resposta import perda_massa_relativa

CHAVES = ("pontos", "material")
CHAVES_PONTO = ("u_p", "e")
VELOCIDADES_MINIMAS = 3                       # B.6: pelo menos três velocidades de impacto
VELOCIDADES_RECOMENDADAS = (20.0, 50.0, 200.0)  # B.6 [m/s]
PERDA_MAXIMA_PLAUSIVEL = 1.0                  # [kg/kg]: acima dela, o ensaio perdeu mais material que a areia que passou


@dataclass(frozen=True)
class EntradasEnsaio:
    velocidades: tuple[float, ...]   # [m/s]
    perdas: tuple[float, ...]        # [kg/kg], a F(α) = 1
    material: str                    # o material de comparação (a chave da Tabela 3-2)


@dataclass(frozen=True)
class PontoAjustado:
    u_p: float                # [m/s]
    e: float                  # medida [kg/kg]
    ajustada: float           # K·U_p^n [kg/kg]
    referencia: float         # K_ref·U_p^n_ref [kg/kg]
    n_local: float | None     # a inclinação até a velocidade seguinte (None na última)

    @property
    def razao(self) -> float:
        """medida / ajustada."""
        return self.e / self.ajustada

    @property
    def razao_referencia(self) -> float:
        """medida / material de comparação."""
        return self.e / self.referencia


@dataclass
class ResultadoEnsaio:
    k: float                  # [(m/s)^-n]
    n: float                  # [-]
    material: materiais.Material
    pontos: list[PontoAjustado]
    avisos: list[Aviso] = field(default_factory=list)


def validar(bruto: Any) -> EntradasEnsaio:
    dados = exatas(bruto, CHAVES)
    if not isinstance(dados["pontos"], list):
        raise TypeError(type(dados["pontos"]).__name__)
    pontos = [exatas(p, CHAVES_PONTO) for p in dados["pontos"]]
    if not isinstance(dados["material"], str):
        raise TypeError(type(dados["material"]).__name__)
    materiais.material(dados["material"])   # uma chave que a biblioteca não tem é recusada
    return EntradasEnsaio(tuple(numero(p, "u_p") for p in pontos), tuple(numero(p, "e") for p in pontos),
                          dados["material"])


def calcular(entradas: EntradasEnsaio) -> ResultadoEnsaio:
    pares = sorted(zip(entradas.velocidades, entradas.perdas))
    velocidades, perdas = [u for u, _ in pares], [e for _, e in pares]
    ref = materiais.material(entradas.material)
    try:
        k, n = ensaio_material.ajustar(velocidades, perdas)
        ajustadas = [k * u ** n for u in velocidades]
        referencias = [perda_massa_relativa(ref.k, u, ref.n, 1.0) for u in velocidades]
    except (OverflowError, ZeroDivisionError):   # U_p^n fora do que um float guarda: velocidades quase iguais
        raise ErroEntrada("erro.ensaio_expoente") from None
    if not all(math.isfinite(v) and v > 0.0 for v in [k, *ajustadas, *referencias]) or not math.isfinite(n):
        raise ErroEntrada("erro.ensaio_expoente")
    locais = [math.log(perdas[i + 1] / perdas[i]) / math.log(velocidades[i + 1] / velocidades[i])
              for i in range(len(pares) - 1)]
    pontos = [PontoAjustado(u, e, a, r, nl)
              for u, e, a, r, nl in zip(velocidades, perdas, ajustadas, referencias, [*locais, None])]
    avisos: list[Aviso] = []
    if len(pares) < VELOCIDADES_MINIMAS:
        avisos.append(Aviso("aviso.ensaio.poucas_velocidades", {"n": len(pares), "minimo": VELOCIDADES_MINIMAS}))
    if n <= 0.0:
        avisos.append(Aviso("aviso.ensaio.n_nao_positivo", {"n": n}))
    if max(perdas) > PERDA_MAXIMA_PLAUSIVEL:
        avisos.append(Aviso("aviso.ensaio.perda_alta", {"valor": max(perdas), "maximo": PERDA_MAXIMA_PLAUSIVEL}))
    return ResultadoEnsaio(k, n, ref, pontos, avisos)


def curvas(resultado: ResultadoEnsaio, pontos: int = 101) -> list[tuple[float, float, float]]:
    """(U_p, a perda ajustada, a perda do material de comparação) da menor à maior velocidade do ensaio, em progressão
    geométrica (o gráfico é log-log); os extremos exatos."""
    inicio, fim = resultado.pontos[0].u_p, resultado.pontos[-1].u_p
    razao = math.log(fim / inicio)
    grade = [inicio * math.exp(razao * i / (pontos - 1)) for i in range(pontos)]
    grade[0], grade[-1] = inicio, fim
    ref = resultado.material
    return [(u, resultado.k * u ** resultado.n, perda_massa_relativa(ref.k, u, ref.n, 1.0)) for u in grade]
