"""O PERFIL de uma linha flexível (o riser): os pontos do topo ao fundo, o raio de curvatura em cada um, e a seção
transversal como o usuário a descreve. É a entrada de uma análise do tipo «riser» (core/analises.py); a conta da
erosão está em core/dnv/riser.py.

O perfil vem de UMA de duas fontes (`fonte`):
  pontos     — os pontos da configuração que o usuário colou ou importou (x, y, z em METROS, z para cima, do topo
               para o fundo, a mesma convenção da rota). O raio em cada ponto interno é o do círculo pelos três
               vizinhos (core/geometria/curvatura.py, a curvatura de Menger); as duas pontas não têm raio.
  catenaria  — a catenária estática (core/geometria/catenaria.py) pela altura h do topo acima do fundo e pelo
               ângulo θ do topo com a vertical, com um ponto a cada `passo` metros de arco; o raio de cada ponto é o
               exato da catenária, R(s) = (a² + s²)/a.
As entradas da fonte que não está em uso ficam guardadas (trocar de fonte não perde o que foi digitado), mas
também têm de ser válidas quando presentes.

O raio que entra na conta (D-2026-12-19-1, a escolha do dono): o MBR de projeto da análise de erosão base, como
sempre; o raio LOCAL do perfil só quando `r_do_perfil` é verdadeiro.

A seção (`camadas`): as camadas de dentro para fora, cada uma com o tipo e a espessura em milímetros, como o
usuário der (o programa não tem cópia da especificação de dutos flexíveis e não põe nenhum valor dela). A carcaça,
quando existe, é a camada de dentro, e o seu diâmetro interno é o D da base (o D mínimo da carcaça).

O desenho do perfil usa a coordenada horizontal DESENVOLVIDA u: a soma das distâncias horizontais entre pontos
seguidos desde o topo (com a compensação de Neumaier). Para um perfil num plano vertical, u é a distância no plano.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from core.dnv.avisos import ErroEntrada
from core.geometria import catenaria as cat
from core.geometria import curvatura

FONTES = ("pontos", "catenaria")
CHAVES = ("fonte", "pontos", "h", "theta", "passo", "r_do_perfil", "camadas")
CHAVES_PONTO = ("x", "y", "z")
CAMADAS = ("carcaca", "barreira_pressao", "armadura_pressao", "armadura_tracao", "fita_antidesgaste",
           "isolamento", "capa_externa")
CHAVES_CAMADA = ("tipo", "espessura_mm")
PONTOS_MIN = 3


@dataclass(frozen=True)
class Camada:
    tipo: str
    espessura_mm: float


@dataclass(frozen=True)
class EntradasRiser:
    fonte: str
    pontos: tuple[tuple[float, float, float], ...]
    h: float | None
    theta: float | None
    passo: float | None
    r_do_perfil: bool
    camadas: tuple[Camada, ...]

    def para_dict(self) -> dict[str, Any]:
        return {"fonte": self.fonte, "pontos": [{"x": x, "y": y, "z": z} for x, y, z in self.pontos],
                "h": self.h, "theta": self.theta, "passo": self.passo, "r_do_perfil": self.r_do_perfil,
                "camadas": [{"tipo": c.tipo, "espessura_mm": c.espessura_mm} for c in self.camadas]}


@dataclass(frozen=True)
class PontoPerfil:
    numero: int          # de 1, do topo ao fundo
    s: float             # o comprimento desde o topo [m] (pontos: a poligonal; catenária: o arco)
    u: float             # a coordenada horizontal desenvolvida desde o topo [m]
    x: float
    y: float
    z: float
    r: float | None      # o raio de curvatura [m]; None numa ponta dos pontos; math.inf onde é reto


@dataclass(frozen=True)
class Perfil:
    fonte: str
    pontos: tuple[PontoPerfil, ...]
    catenaria: cat.Catenaria | None

    @property
    def menor_raio(self) -> PontoPerfil | None:
        """O ponto de MENOR raio finito (o primeiro, no empate); None se nenhum ponto tem raio finito."""
        finitos = [p for p in self.pontos if p.r is not None and math.isfinite(p.r)]
        if not finitos:
            return None
        menor = min(p.r for p in finitos)
        return next(p for p in finitos if p.r == menor)


def _numero(valor: Any, campo: str) -> float:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)) or not math.isfinite(valor):
        raise ErroEntrada("erro.riser.numero", campo=campo, valor=valor)
    return float(valor)


def _opcional(valor: Any, campo: str) -> float | None:
    return None if valor is None else _numero(valor, campo)


def _pontos(brutos: Any) -> tuple[tuple[float, float, float], ...]:
    if not isinstance(brutos, list):
        raise ErroEntrada("erro.riser.pontos_lista", tipo=type(brutos).__name__)
    pontos = []
    for numero, bruto in enumerate(brutos, start=1):
        if not isinstance(bruto, dict):
            raise ErroEntrada("erro.riser.ponto_campos", ponto=numero, chaves=type(bruto).__name__)
        diferentes = sorted(set(bruto) ^ set(CHAVES_PONTO))
        if diferentes:
            raise ErroEntrada("erro.riser.ponto_campos", ponto=numero, chaves=", ".join(diferentes))
        pontos.append(tuple(_numero(bruto[e], f"{e} ({numero})") for e in CHAVES_PONTO))
    for i in range(1, len(pontos)):
        if math.dist(pontos[i - 1], pontos[i]) == 0.0:
            raise ErroEntrada("erro.riser.pontos_iguais", de=i, ate=i + 1)
    return tuple(pontos)


def _camadas(brutas: Any) -> tuple[Camada, ...]:
    if not isinstance(brutas, list):
        raise ErroEntrada("erro.riser.camadas_lista", tipo=type(brutas).__name__)
    camadas = []
    for numero, bruta in enumerate(brutas, start=1):
        if not isinstance(bruta, dict):
            raise ErroEntrada("erro.riser.camada_campos", camada=numero, chaves=type(bruta).__name__)
        diferentes = sorted(set(bruta) ^ set(CHAVES_CAMADA))
        if diferentes:
            raise ErroEntrada("erro.riser.camada_campos", camada=numero, chaves=", ".join(diferentes))
        if bruta["tipo"] not in CAMADAS:
            raise ErroEntrada("erro.riser.camada_tipo", camada=numero, chave=bruta["tipo"])
        espessura = _numero(bruta["espessura_mm"], f"t ({numero})")
        if espessura <= 0.0:
            raise ErroEntrada("erro.riser.camada_espessura", camada=numero, valor=espessura)
        if bruta["tipo"] == "carcaca" and numero != 1:
            raise ErroEntrada("erro.riser.carcaca_dentro", camada=numero)
        camadas.append(Camada(bruta["tipo"], espessura))
    return tuple(camadas)


def validar(entradas: Any) -> EntradasRiser:
    """As entradas guardadas (JSON) → EntradasRiser, ou ErroEntrada com o campo e o motivo. Recusa chave
    desconhecida ou faltando, número que não é finito, dois pontos seguidos iguais, camada fora da lista e a fonte em
    uso incompleta (o docstring do módulo)."""
    if not isinstance(entradas, dict):
        raise TypeError(type(entradas).__name__)
    faltam = [c for c in CHAVES if c not in entradas]
    sobram = sorted(c for c in entradas if c not in CHAVES)
    if faltam:
        raise ErroEntrada("erro.analise.campo_faltando", campo=faltam[0])
    if sobram:
        raise ErroEntrada("erro.caso_chave_desconhecida", chaves=", ".join(sobram))
    if entradas["fonte"] not in FONTES:
        raise ErroEntrada("erro.riser.fonte", chave=entradas["fonte"])
    if not isinstance(entradas["r_do_perfil"], bool):
        raise ErroEntrada("erro.riser.numero", campo="r_do_perfil", valor=entradas["r_do_perfil"])
    pontos = _pontos(entradas["pontos"])
    h, theta, passo = (_opcional(entradas[c], c) for c in ("h", "theta", "passo"))
    camadas = _camadas(entradas["camadas"])
    if entradas["fonte"] == "pontos":
        if len(pontos) < PONTOS_MIN:
            raise ErroEntrada("erro.riser.poucos_pontos", n=len(pontos), minimo=PONTOS_MIN)
    else:
        for campo, valor in (("h", h), ("theta", theta), ("passo", passo)):
            if valor is None:
                raise ErroEntrada("erro.riser.catenaria_campo", campo=campo)
    return EntradasRiser(entradas["fonte"], pontos, h, theta, passo, entradas["r_do_perfil"], camadas)


def _horizontal_desenvolvida(pontos: list[tuple[float, float, float]]) -> list[float]:
    u = [0.0]
    soma, compensacao = 0.0, 0.0
    for i in range(1, len(pontos)):
        passo = math.hypot(pontos[i][0] - pontos[i - 1][0], pontos[i][1] - pontos[i - 1][1])
        t = soma + passo
        compensacao += ((soma - t) + passo) if abs(soma) >= abs(passo) else ((passo - t) + soma)
        soma = t
        u.append(soma + compensacao)
    return u


def perfil(entradas: EntradasRiser) -> Perfil:
    """Os pontos do topo ao fundo com s, u e o raio (o docstring do módulo)."""
    if entradas.fonte == "pontos":
        pontos = list(entradas.pontos)
        raios = curvatura.raios(pontos)
        s = curvatura.comprimento_acumulado(pontos)
        u = _horizontal_desenvolvida(pontos)
        return Perfil("pontos", tuple(PontoPerfil(i + 1, s[i], u[i], *pontos[i], raios[i])
                                      for i in range(len(pontos))), None)
    c = cat.resolver(entradas.h, entradas.theta)
    lista = cat.perfil(c, entradas.passo)
    return Perfil("catenaria", tuple(PontoPerfil(i + 1, p.s, c.alcance - p.x, c.alcance - p.x, 0.0, p.z, p.r)
                                     for i, p in enumerate(lista)), c)
