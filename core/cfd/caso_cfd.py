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
  perna_cega_d  o comprimento da perna cega de um tê, do fim da boca do ramal ao fundo [D]: a base não o tem
  h_cordao      a altura do cordão das soldas [m], zero = sem cordão; None = a da análise de erosão de baixo
                (core/cfd/cordao.py)
  alfa_cordao   o ângulo entre a parede e o cordão, no pé dele [°]; None = o da análise de erosão de baixo
  d_haste       o diâmetro da haste das sondas [m]; None = ainda não dado, e o corte com uma sonda fica sem malha (core/cfd/haste.py)
  insercao_d    a distância da parede por onde ela entra ao meio da face da ponta [D]
  giro_haste    o lado por onde ela entra, em volta do tubo a partir de cima [°]
  choke         as medidas de um choke, que a análise de erosão da galeria dele não tem (core/cfd/caso_choke.py)
  carcaca       a carcaça exata de um duto flexível (core/cfd/caso_carcaca.py)
  malha         as entradas da malha (core/cfd/caso_malha.py)
  escoamento    as da simulação do escoamento (core/cfd/caso_escoamento.py)
  areia         as das partículas e da erosão (core/cfd/caso_areia.py)
  tempo         as do escoamento no tempo (core/cfd/caso_tempo.py)
  recuo         as da parede que recua com a erosão (core/cfd/caso_recuo.py)
Um projeto gravado antes de existirem as treze últimas não as tem, e `validar` põe as iniciais.

O registro dos pontos quentes e o corte saem da conta da base e não são gravados: como todo resultado do programa, valem
na sessão (core/analises.py). Fica no arquivo a ESCOLHA do usuário.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from core.cfd import caso_areia, caso_carcaca, caso_choke, caso_escoamento, caso_malha, caso_recuo, caso_tempo
from core.cfd.caso_areia import CasoAreia
from core.cfd.caso_carcaca import CasoCarcaca
from core.cfd.caso_choke import CasoChoke
from core.cfd.caso_escoamento import CasoEscoamento
from core.cfd.caso_malha import CasoMalha
from core.cfd.caso_recuo import CasoRecuo
from core.cfd.caso_tempo import CasoTempo
from core.cfd.tracado import SENTIDOS, SUBINDO
from core.dnv import entradas as en
from core.dnv.avisos import ErroEntrada, exigir_nao_negativo
from core.dnv.caso import COMPONENTES
from core.geometria.componentes.te_cego import PERNA_CEGA_D
from core.geometria.rota import NO, TRECHO

PONTO, COMPONENTE = "ponto", "componente"
TIPOS_ALVO = (TRECHO, NO, PONTO, COMPONENTE)   # o trecho e o nó da rota, o ponto do riser, o componente isolado
CHAVES = ("alvo", "n_tempos", "l_reciclo_d", "l_montante_d", "l_jusante_d", "l_alvo_d", "deflexao", "sentido",
          "perna_cega_d", "h_cordao", "alfa_cordao", "d_haste", "insercao_d", "giro_haste", "choke", "carcaca", "malha", "escoamento", "areia", "tempo",
          "recuo")
CHAVES_ALVO = ("tipo", "inicio", "componente")
N_TEMPOS = 5.0          # e⁻⁵ = 0.67 %: a diferença de velocidade cai abaixo de 1 % (a decisão do plano)
L_RECICLO_D = 5.0       # o que a F0 usou (D-2026-12-22-3); sem fonte publicada que fixe um valor: visível e editável
DEFLEXAO = 90.0
# os limites da perna cega: abaixo do mínimo as camadas do fundo e a volta do canto da boca não cabem nela
PERNA_CEGA_MINIMA, PERNA_CEGA_MAXIMA = 0.2, 100.0
INSERCAO_D = 0.5        # o meio da ponta no eixo do tubo, onde a areia passa mais concentrada num tubo reto e longo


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
    perna_cega_d: float = PERNA_CEGA_D
    h_cordao: float | None = None
    alfa_cordao: float | None = None
    d_haste: float | None = None
    insercao_d: float = INSERCAO_D
    giro_haste: float = 0.0
    choke: CasoChoke = CasoChoke()
    carcaca: CasoCarcaca = CasoCarcaca()
    malha: CasoMalha = CasoMalha()
    escoamento: CasoEscoamento = CasoEscoamento()
    areia: CasoAreia = CasoAreia()
    tempo: CasoTempo = CasoTempo()
    recuo: CasoRecuo = CasoRecuo()

    def para_dict(self) -> dict[str, Any]:
        return {"alvo": None if self.alvo is None else self.alvo.para_dict(), "n_tempos": self.n_tempos,
                "l_reciclo_d": self.l_reciclo_d, "l_montante_d": self.l_montante_d, "l_jusante_d": self.l_jusante_d,
                "l_alvo_d": self.l_alvo_d, "deflexao": self.deflexao, "sentido": self.sentido,
                "perna_cega_d": self.perna_cega_d, "h_cordao": self.h_cordao, "alfa_cordao": self.alfa_cordao,
                "d_haste": self.d_haste, "insercao_d": self.insercao_d, "giro_haste": self.giro_haste,
                "choke": self.choke.para_dict(), "carcaca": self.carcaca.para_dict(), "malha": self.malha.para_dict(),
                "escoamento": self.escoamento.para_dict(), "areia": self.areia.para_dict(), "tempo": self.tempo.para_dict(), "recuo": self.recuo.para_dict()}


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
    if isinstance(entradas, dict):
        entradas = {"perna_cega_d": PERNA_CEGA_D, "h_cordao": None, "alfa_cordao": None, "d_haste": None, "insercao_d": INSERCAO_D,
                    "giro_haste": 0.0, "choke": CasoChoke().para_dict(), "carcaca": CasoCarcaca().para_dict(),
                    "malha": CasoMalha().para_dict(), "escoamento": CasoEscoamento().para_dict(), "areia": CasoAreia().para_dict(),
                    "tempo": CasoTempo().para_dict(), "recuo": CasoRecuo().para_dict(), **entradas}
    bruto = en.exatas(entradas, CHAVES)
    opcionais = {c: None if bruto[c] is None else _positivo(bruto, c)
                 for c in ("l_montante_d", "l_jusante_d", "l_alvo_d", "alfa_cordao", "d_haste")}
    altura = None if bruto["h_cordao"] is None else exigir_nao_negativo("h_cordao", en.numero(bruto, "h_cordao"))
    if opcionais["alfa_cordao"] is not None and opcionais["alfa_cordao"] > 90.0:
        raise ErroEntrada("erro.fora_do_dominio", nome="alfa_cordao", valor=opcionais["alfa_cordao"], minimo=0.0, maximo=90.0)
    deflexao = _positivo(bruto, "deflexao")
    if deflexao > 180.0:
        raise ErroEntrada("erro.fora_do_dominio", nome="deflexao", valor=deflexao, minimo=0.0, maximo=180.0)
    perna = en.numero(bruto, "perna_cega_d")
    if not PERNA_CEGA_MINIMA <= perna <= PERNA_CEGA_MAXIMA:
        raise ErroEntrada("erro.fora_do_dominio", nome="perna_cega_d", valor=perna, minimo=PERNA_CEGA_MINIMA,
                          maximo=PERNA_CEGA_MAXIMA)
    insercao, giro = en.numero(bruto, "insercao_d"), en.numero(bruto, "giro_haste")
    for chave, valor, maximo in (("insercao_d", insercao, 1.0), ("giro_haste", giro, 360.0)):
        if not 0.0 <= valor <= maximo:
            raise ErroEntrada("erro.fora_do_dominio", nome=chave, valor=valor, minimo=0.0, maximo=maximo)
    return CasoCFD(alvo=_alvo(bruto["alvo"]), n_tempos=_positivo(bruto, "n_tempos"),
                   l_reciclo_d=_positivo(bruto, "l_reciclo_d"), deflexao=deflexao,
                   sentido=en.opcao(bruto, "sentido", SENTIDOS), perna_cega_d=perna, h_cordao=altura, insercao_d=insercao, giro_haste=giro,
                   choke=caso_choke.validar(bruto["choke"]), carcaca=caso_carcaca.validar(bruto["carcaca"]), malha=caso_malha.validar(bruto["malha"]),
                   escoamento=caso_escoamento.validar(bruto["escoamento"]),
                   areia=caso_areia.validar(bruto["areia"]), tempo=caso_tempo.validar(bruto["tempo"]), recuo=caso_recuo.validar(bruto["recuo"]),
                   **opcionais)
