"""POR ONDE AS PARTÍCULAS PASSAM: o caminho de algumas delas, para o desenho em 3D.

O solver grava o lugar da partícula em cada face de célula que ela cruza e em cada choque com a parede, numa corrida de QUANTAS partículas, as
primeiras da sequência (core/cfd/injecao_areia.py). O caminho é a linha quebrada por esses pontos, a partir de onde ela partiu.

Para desenhar, sai de cada linha o ponto que não a muda: aquele a menos de TOLERANCIA_D diâmetros da reta entre os que ficam (Douglas e
Peucker, 1973). Nenhuma conta usa os caminhos.
"""
from __future__ import annotations

import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from core.cfd import dicionario
from core.cfd.dicionario import ErroFormato
from core.cfd.injecao_areia import Partida

NUVEM = "kinematicCloud"               # o nome da nuvem de partículas no disco; o dos caminhos é ele mais FINAL
FINAL = "Tracks"
QUANTAS = 200
MAXIMO_PONTOS = 1_000_000              # os que o solver guarda de cada uma: todos
TOLERANCIA_D = 0.002


@dataclass(frozen=True)
class Trajetorias:
    pontos: np.ndarray                 # (n, 3) [m], uma partícula depois da outra, cada uma na ordem do caminho
    velocidade: np.ndarray             # (n,) o módulo [m/s]
    comeco: np.ndarray                 # onde começa cada partícula em `pontos`, e o fim da última

    def __len__(self) -> int:
        return len(self.comeco) - 1

    def de(self, k: int) -> slice:
        return slice(int(self.comeco[k]), int(self.comeco[k + 1]))


def registro() -> dict[str, Any]:
    return {"tracks": {"type": "particleTracks", "trackInterval": 1, "maxSamples": MAXIMO_PONTOS, "resetOnWrite": False}}


def ler_do_solver(tempo: Path, partida: Partida, d: float) -> Trajetorias:
    """`tempo`: a pasta do instante gravado; `partida`: a das partículas da corrida. OSError ou ErroFormato."""
    pasta = tempo / "lagrangian" / (NUVEM + FINAL)
    lugares, velocidade, numero = (dicionario.ler_lugares(pasta / "positions"), dicionario.ler_vetores(pasta / "U"),
                                   dicionario.ler_rotulos(pasta / "origId"))
    if not len(lugares) == len(velocidade) == len(numero) or np.any((numero < 0) | (numero >= len(partida.diametro))):
        raise ErroFormato(f"{pasta.name}: caminhos de partículas que esta corrida não lançou")
    modulo = np.linalg.norm(velocidade, axis=1)
    ordem = np.argsort(numero, kind="stable")                      # o solver grava os pontos de cada uma na ordem do caminho
    cortes = np.searchsorted(numero[ordem], np.arange(len(partida.diametro) + 1))
    pontos, modulos = [], []
    for k, (a, b) in enumerate(zip(cortes, cortes[1:])):
        linha = np.concatenate([partida.posicao[k][None], lugares[ordem[a:b]]])
        u = np.concatenate([[np.linalg.norm(partida.velocidade[k])], modulo[ordem[a:b]]])
        ficam = enxugar(linha, TOLERANCIA_D * d)
        pontos.append(linha[ficam])
        modulos.append(u[ficam])
    return Trajetorias(np.concatenate(pontos), np.concatenate(modulos), np.cumsum([0, *map(len, pontos)]))


def enxugar(linha: np.ndarray, tolerancia: float) -> np.ndarray:
    """Quais pontos de uma linha quebrada ficam (o docstring do módulo): (n,) de bool. As pontas ficam sempre."""
    ficam = np.zeros(len(linha), dtype=bool)
    ficam[[0, -1]] = True
    abertos = [(0, len(linha) - 1)]
    while abertos:
        a, b = abertos.pop()
        if b - a < 2:
            continue
        meio, corda = linha[a + 1:b] - linha[a], linha[b] - linha[a]
        quadrado = float(corda @ corda)
        ao_longo = np.clip(meio @ corda / quadrado, 0.0, 1.0) if quadrado > 0.0 else np.zeros(len(meio))
        longe = np.linalg.norm(meio - ao_longo[:, None] * corda, axis=1)
        k = int(np.argmax(longe))
        if longe[k] > tolerancia:
            ficam[a + 1 + k] = True
            abertos += [(a, a + 1 + k), (a + 1 + k, b)]
    return ficam


# ---- o arranjo do programa ---------------------------------------------------------------------------------------------------
def gravar(arquivo: Path, t: Trajetorias) -> None:
    with arquivo.open("wb") as saida:
        np.savez(saida, **{campo: getattr(t, campo) for campo in Trajetorias.__dataclass_fields__})


def ler(arquivo: Path) -> Trajetorias:
    """OSError ou ErroFormato quando ele não está lá ou não se lê."""
    try:
        with np.load(arquivo, allow_pickle=False) as lido:
            t = Trajetorias(*(lido[campo] for campo in Trajetorias.__dataclass_fields__))
    except (KeyError, ValueError, EOFError, zipfile.BadZipFile) as erro:
        raise ErroFormato(f"{arquivo.name}: {erro}") from None
    if len(t.comeco) < 1 or not len(t.pontos) == len(t.velocidade) == t.comeco[-1]:
        raise ErroFormato(f"{arquivo.name}: colunas de tamanhos diferentes")
    return t
