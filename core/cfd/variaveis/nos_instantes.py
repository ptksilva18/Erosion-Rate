"""OS VALORES das variáveis em cada instante gravado do escoamento no tempo (core/cfd/tempo_disco.py), só nos pontos que um desenho mostra: de centenas de
quadros não cabem todas as células na memória. Os pontos são células e, depois delas, faces da parede; `vol` numa face é o da célula encostada.

UMA EQUAÇÃO COM MÉDIAS NO TEMPO, como u.mag − time_average(u.mag), passa mais de uma vez pelos quadros: primeiro soma-se cada média, da de dentro para a de
fora, e só depois se calcula a equação em cada um (core/equacoes/avaliar.Seguidos). Uma que não muda de um instante para outro, como a média sozinha, calcula-se
uma vez.

Todos os quadros da janela valem o mesmo: eles saem a intervalos iguais.
"""
from __future__ import annotations

from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from core.cfd import contorno
from core.cfd.dominio import ResultadoCFD
from core.cfd.variaveis import catalogo_cfd
from core.cfd.variaveis.campos_lidos import DIRETOS, CamposLidos
from core.cfd.variaveis.malha_lida import MalhaLida
from core.cfd.variaveis.no_permanente import EIXOS
from core.equacoes import equacao
from core.equacoes.avaliar import Seguidos
from core.equacoes.catalogo import Catalogo, Lugar
from core.equacoes.equacao import Conferida


@dataclass(frozen=True)
class Pontos:
    celulas: np.ndarray                                    # os números delas
    faces: np.ndarray                                      # os das da parede, na ordem de core/cfd/superficie.Superficie

    def __len__(self) -> int:
        return len(self.celulas) + len(self.faces)


class NoInstante:
    """Os `Dados` (core/equacoes/avaliar.py) de um quadro, nos `onde` da malha."""

    def __init__(self, res: ResultadoCFD, malha: MalhaLida, constantes: Mapping[str, float], onde: Pontos, pasta: Path, t: float) -> None:
        self.res, self.malha, self.constantes, self.onde, self.campos, self.t = res, malha, constantes, onde, CamposLidos(malha, pasta), t

    def pontos(self, _lugar: Lugar) -> int:
        return len(self.onde)

    def pesos(self, lugar: Lugar) -> np.ndarray:
        raise ValueError(lugar.value)                       # as funções da sequência já vêm feitas

    def regiao(self, nome: str) -> tuple[slice, np.ndarray]:
        raise ValueError(nome)                              # um número do permanente não entra num instante (core/equacoes/tipos.py)

    def gradiente(self, valores: Mapping[Lugar, np.ndarray], lugar: Lugar) -> np.ndarray:
        raise ValueError(lugar.value)

    def valor(self, nome: str, _lugar: Lugar) -> np.ndarray | float:
        if nome in self.constantes:
            return self.constantes[nome]
        if nome == "t":
            return self.t
        if nome in EIXOS:
            i = EIXOS.index(nome)
            return np.concatenate([self.malha.centros(lugar)[quais, i] for lugar, quais in self._partes()])
        if nome == "vol":
            encostadas = self.malha.malha.dona[self.malha.faces[Lugar.PAREDE][self.onde.faces]]
            return self.malha.malha.volumes[np.concatenate([self.onde.celulas, encostadas])]
        if nome in DIRETOS:
            return self._do_campo(DIRETOS[nome])
        p = self._do_campo(contorno.PRESSAO)
        if nome == "p_abs":
            return p
        if nome == "p":
            return self.res.fluido.por_pressao * (p - self.campos.pressao_da_saida())
        return self.res.fluido.mistura.rho(p, self._do_campo(contorno.TEMPERATURA))

    def _partes(self) -> tuple[tuple[Lugar, np.ndarray], ...]:
        return (Lugar.FLUIDO, self.onde.celulas), (Lugar.PAREDE, self.onde.faces)

    def _do_campo(self, campo: str) -> np.ndarray:
        return np.concatenate([self.campos.em(campo, lugar)[quais] for lugar, quais in self._partes()])


def leituras(conferida: Conferida, catalogo: Catalogo, quadros: int) -> int:
    """Quantos passos dá `calcular`."""
    return max(1, quadros * (Seguidos(conferida.arvore, catalogo).passadas + (Lugar.INSTANTES in conferida.tipo.muda)))


def calcular(res: ResultadoCFD, malha: MalhaLida, conferida: Conferida, catalogo: Catalogo, pontos: Pontos, pastas: list[Path], tempos: list[float]
             ) -> Iterator[np.ndarray | None]:
    """Um passo por quadro percorrido, para quem lê poder dizer quantos já leu e desistir no meio: None enquanto as médias se somam, e depois o valor em
    cada ponto, na unidade da equação, de um instante de cada vez, ou uma vez só quando ela não muda de um para outro. OSError, ErroFormato ou ValueError
    quando um arquivo não se lê."""
    constantes, onde = catalogo_cfd.constantes(res), Lugar.INSTANTES

    def quadros() -> Iterator[NoInstante]:
        return (NoInstante(res, malha, constantes, pontos, pasta, t) for pasta, t in zip(pastas, tempos))

    seguidos, muda = Seguidos(conferida.arvore, catalogo), onde in conferida.tipo.muda
    while seguidos.passadas:
        for k, dados in enumerate(quadros()):
            seguidos.somar(dados, onde)
            if muda or seguidos.passadas > 1 or k + 1 < len(pastas):          # o último passo de uma que não muda é o que traz o valor
                yield None
        seguidos.fechar()
    for dados in quadros():
        yield equacao.valores(conferida, dados, onde, catalogo, seguidos.feitas)
        if not muda:
            return
