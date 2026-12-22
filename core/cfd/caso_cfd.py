"""As entradas da análise de CFD (a leitura estrita do que o projeto guarda) e os valores iniciais delas.

  alvo          None = o ponto quente de maior perda anual (o 1.º do registro, core/cfd/alvo.py); ou o escolhido, pela
                identidade dele na base: {"tipo", "inicio", "componente"}
  n_tempos      quantas constantes de tempo a partícula tem para alcançar o fluido antes do alvo [-]
  l_reciclo_d   a distância entre a entrada e o plano de onde ela copia o escoamento (a entrada reciclada) [D]
  l_montante_d  o comprimento a montante pedido [D]; None = o mínimo calculado (core/cfd/comprimentos.py)
  l_jusante_d   o comprimento a jusante pedido [D]; None = o piso (idem)
  l_alvo_d      o comprimento do alvo onde a base não o tem (o trecho reto e o ponto de um riser) [D]; None = automático
  deflexao      a deflexão de uma curva ou de um flexível calculado sozinho [°]: a análise de erosão não a tem
  sentido       o sentido do escoamento no riser: «subindo» (a produção) ou «descendo»

O registro dos pontos quentes e o corte saem da conta da base e não são gravados: como todo resultado do programa, valem
na sessão (core/analises.py). Fica no arquivo a ESCOLHA do usuário.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from core.cfd.tracado import SENTIDOS, SUBINDO
from core.dnv import entradas as en
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import COMPONENTES
from core.geometria.rota import NO, TRECHO

PONTO, COMPONENTE = "ponto", "componente"
TIPOS_ALVO = (TRECHO, NO, PONTO, COMPONENTE)   # o trecho e o nó da rota, o ponto do riser, o componente isolado
CHAVES = ("alvo", "n_tempos", "l_reciclo_d", "l_montante_d", "l_jusante_d", "l_alvo_d", "deflexao", "sentido")
CHAVES_ALVO = ("tipo", "inicio", "componente")
N_TEMPOS = 5.0          # e⁻⁵ = 0.67 %: a diferença de velocidade cai abaixo de 1 % (a decisão do plano)
L_RECICLO_D = 5.0       # o que a F0 usou (D-2026-12-22-3); sem fonte publicada que fixe um valor: visível e editável
DEFLEXAO = 90.0


@dataclass(frozen=True)
class Identidade:
    """Um ponto quente pelo lugar dele na base: o trecho que começa no nó `inicio`, o nó `inicio`, o ponto `inicio` do
    perfil, ou o componente isolado (`inicio` = 1)."""

    tipo: str
    inicio: int
    componente: str

    def para_dict(self) -> dict[str, Any]:
        return {"tipo": self.tipo, "inicio": self.inicio, "componente": self.componente}


@dataclass(frozen=True)
class CasoCFD:
    alvo: Identidade | None = None
    n_tempos: float = N_TEMPOS
    l_reciclo_d: float = L_RECICLO_D
    l_montante_d: float | None = None
    l_jusante_d: float | None = None
    l_alvo_d: float | None = None
    deflexao: float = DEFLEXAO
    sentido: str = SUBINDO

    def para_dict(self) -> dict[str, Any]:
        return {"alvo": None if self.alvo is None else self.alvo.para_dict(), "n_tempos": self.n_tempos,
                "l_reciclo_d": self.l_reciclo_d, "l_montante_d": self.l_montante_d, "l_jusante_d": self.l_jusante_d,
                "l_alvo_d": self.l_alvo_d, "deflexao": self.deflexao, "sentido": self.sentido}


def _positivo(bruto: dict[str, Any], chave: str) -> float:
    valor = en.numero(bruto, chave)
    if valor <= 0.0:
        raise ErroEntrada("erro.nao_positivo", nome=chave, valor=valor)
    return valor


def _alvo(bruto: Any) -> Identidade | None:
    if bruto is None:
        return None
    if not isinstance(bruto, dict):
        raise ErroEntrada("erro.analise.opcao", campo="alvo", valor=type(bruto).__name__)
    en.exatas(bruto, CHAVES_ALVO)
    inicio = bruto["inicio"]
    if isinstance(inicio, bool) or not isinstance(inicio, int) or inicio < 1:
        raise ErroEntrada("erro.analise.opcao", campo="alvo.inicio", valor=str(inicio))
    return Identidade(en.opcao(bruto, "tipo", TIPOS_ALVO), inicio, en.opcao(bruto, "componente", COMPONENTES))


def validar(entradas: Any) -> CasoCFD:
    """As entradas guardadas (JSON) → CasoCFD, ou ErroEntrada com o campo e o motivo."""
    bruto = en.exatas(entradas, CHAVES)
    opcionais = {c: None if bruto[c] is None else _positivo(bruto, c) for c in ("l_montante_d", "l_jusante_d",
                                                                               "l_alvo_d")}
    deflexao = _positivo(bruto, "deflexao")
    if deflexao > 180.0:
        raise ErroEntrada("erro.fora_do_dominio", nome="deflexao", valor=deflexao, minimo=0.0, maximo=180.0)
    return CasoCFD(alvo=_alvo(bruto["alvo"]), n_tempos=_positivo(bruto, "n_tempos"),
                   l_reciclo_d=_positivo(bruto, "l_reciclo_d"), deflexao=deflexao,
                   sentido=en.opcao(bruto, "sentido", SENTIDOS), **opcionais)
