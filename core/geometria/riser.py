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
usuário der (nenhuma espessura vem da especificação). Os tipos (`CAMADAS`) são as camadas do duto flexível não
aderido da especificação (core/geometria/secao_flexivel.py: a Tabela 1 e a «outer layer» da Tabela 2), na ordem da
Tabela 1; as chaves dos sete tipos de antes ficam as mesmas (os arquivos gravados continuam lidos), e a
«fita_antidesgaste» é a camada antidesgaste da Tabela 1 (fita ou extrudada). A carcaça, quando existe, é a camada de
dentro, e o seu diâmetro interno é o D da base (o D mínimo da carcaça).

Os dados de cada camada (`dados`, D-2026-12-25-5): o que ela é por dentro, a tira, os fios, as fitas ou as subcamadas
(core/geometria/camadas/dados.py). Também opcionais: a camada sem eles sai no arquivo como antes.

A família de produto (`familia`, D-2026-12-19-6): None (não informada), "II" ou "III" (secao_flexivel.FAMILIAS). Ela
só escolhe a pilha típica que a janela preenche e a conferência da pilha (avisos); a conta não a usa. É a única chave
OPCIONAL: o arquivo de antes dela não a tem e se lê com None, e `para_dict` só a escreve quando há família (o arquivo
sem família sai igual ao de antes, byte a byte).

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
from core.geometria.camadas import dados as dados_da_camada
from core.geometria.camadas.dados import Dados
from core.geometria.secao_flexivel import FAMILIAS

FONTES = ("pontos", "catenaria")
CHAVES = ("fonte", "pontos", "h", "theta", "passo", "r_do_perfil", "camadas", "familia")
OPCIONAIS = ("familia",)   # pode faltar no arquivo: lê-se None (o docstring do módulo)
CHAVES_PONTO = ("x", "y", "z")
CARCACA = "carcaca"
CAMADAS = (CARCACA, "barreira_pressao", "armadura_pressao", "anticolapso", "capa_intermediaria",
           "fita_antidesgaste", "armadura_tracao", "antiflambagem", "isolamento", "capa_externa", "camada_externa")
CHAVES_CAMADA = ("tipo", "espessura_mm")
DADOS = "dados"            # a chave opcional de uma camada
PONTOS_MIN = 3


@dataclass(frozen=True)
class Camada:
    tipo: str
    espessura_mm: float
    dados: Dados | None = None

    def para_dict(self) -> dict[str, Any]:
        bruta: dict[str, Any] = {"tipo": self.tipo, "espessura_mm": self.espessura_mm}
        if self.dados is not None:
            bruta[DADOS] = dados_da_camada.para_dict(self.dados)
        return bruta


@dataclass(frozen=True)
class EntradasRiser:
    fonte: str
    pontos: tuple[tuple[float, float, float], ...]
    h: float | None
    theta: float | None
    passo: float | None
    r_do_perfil: bool
    camadas: tuple[Camada, ...]
    familia: str | None = None

    def para_dict(self) -> dict[str, Any]:
        dados: dict[str, Any] = {
            "fonte": self.fonte, "pontos": [{"x": x, "y": y, "z": z} for x, y, z in self.pontos],
            "h": self.h, "theta": self.theta, "passo": self.passo, "r_do_perfil": self.r_do_perfil,
            "camadas": [c.para_dict() for c in self.camadas]}
        if self.familia is not None:
            dados["familia"] = self.familia
        return dados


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


def camada(bruta: Any, numero: int) -> Camada:
    """A camada guardada de número `numero`, de 1, de dentro para fora; ErroEntrada com o campo e o motivo."""
    if not isinstance(bruta, dict):
        raise ErroEntrada("erro.riser.camada_campos", camada=numero, chaves=type(bruta).__name__)
    diferentes = sorted((set(bruta) - {DADOS}) ^ set(CHAVES_CAMADA))
    if diferentes:
        raise ErroEntrada("erro.riser.camada_campos", camada=numero, chaves=", ".join(diferentes))
    if bruta["tipo"] not in CAMADAS:
        raise ErroEntrada("erro.riser.camada_tipo", camada=numero, chave=bruta["tipo"])
    espessura = _numero(bruta["espessura_mm"], f"t ({numero})")
    if espessura <= 0.0:
        raise ErroEntrada("erro.riser.camada_espessura", camada=numero, valor=espessura)
    if bruta["tipo"] == CARCACA and numero != 1:
        raise ErroEntrada("erro.riser.carcaca_dentro", camada=numero)
    dados = dados_da_camada.validar(bruta["tipo"], bruta[DADOS], numero) if bruta.get(DADOS) is not None else None
    return Camada(bruta["tipo"], espessura, dados)


def _camadas(brutas: Any) -> tuple[Camada, ...]:
    if not isinstance(brutas, list):
        raise ErroEntrada("erro.riser.camadas_lista", tipo=type(brutas).__name__)
    return tuple(camada(bruta, numero) for numero, bruta in enumerate(brutas, start=1))


def validar(entradas: Any) -> EntradasRiser:
    """As entradas guardadas (JSON) → EntradasRiser, ou ErroEntrada com o campo e o motivo. Recusa chave
    desconhecida ou faltando (exceto as OPCIONAIS), número que não é finito, dois pontos seguidos iguais, camada fora
    da lista, família fora de FAMILIAS e a fonte em uso incompleta (o docstring do módulo)."""
    if not isinstance(entradas, dict):
        raise TypeError(type(entradas).__name__)
    faltam = [c for c in CHAVES if c not in entradas and c not in OPCIONAIS]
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
    familia = entradas.get("familia")
    if familia is not None and (not isinstance(familia, str) or familia not in FAMILIAS):
        raise ErroEntrada("erro.riser.familia", chave=familia)
    if entradas["fonte"] == "pontos":
        if len(pontos) < PONTOS_MIN:
            raise ErroEntrada("erro.riser.poucos_pontos", n=len(pontos), minimo=PONTOS_MIN)
    else:
        for campo, valor in (("h", h), ("theta", theta), ("passo", passo)):
            if valor is None:
                raise ErroEntrada("erro.riser.catenaria_campo", campo=campo)
    return EntradasRiser(entradas["fonte"], pontos, h, theta, passo, entradas["r_do_perfil"], camadas, familia)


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
