"""POR ONDE AS PARTÍCULAS PASSAM: o caminho de algumas delas, para o desenho em 3D.

São QUANTAS partículas, as primeiras da sequência (core/cfd/injecao_areia.py), levadas à parte. O caminho de cada uma é a linha quebrada pelos
lugares dela no meio de cada passo, em cada choque e na saída (core/cfd/trajetoria.py), a partir de onde ela partiu.

Para desenhar, sai de cada linha o ponto que não a muda: aquele a menos de TOLERANCIA_D diâmetros da reta entre os que ficam (Douglas e
Peucker, 1973). Nenhuma conta usa os caminhos.
"""
from __future__ import annotations

import zipfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from core.cfd.dicionario import ErroFormato
from core.cfd.injecao_areia import Graos

QUANTAS = 200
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


class Caderno:
    """O que a conta diz de cada grão que se acompanha, na ordem em que diz (core/cfd/trajetoria.Caminhada)."""

    def __init__(self) -> None:
        self._partes: list[tuple[np.ndarray, np.ndarray, np.ndarray]] = []

    def anotar(self, numero: np.ndarray, lugar: np.ndarray, modulo: np.ndarray) -> None:
        self._partes.append((numero.copy(), lugar, modulo))

    def lido(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """(os números, os lugares, os módulos da velocidade)."""
        numero, lugar, modulo = (np.concatenate(x) for x in zip(*self._partes))
        return numero, lugar, modulo


def montar(graos: Graos, numero: np.ndarray, lugar: np.ndarray, modulo: np.ndarray, d: float) -> Trajetorias:
    """`graos`: os que partiram, com os números em ordem; os outros três: o Caderno deles."""
    ordem = np.argsort(numero, kind="stable")
    cortes = np.searchsorted(numero[ordem], np.append(graos.numero, graos.numero[-1] + 1))
    pontos, modulos = [], []
    for k, (a, b) in enumerate(zip(cortes, cortes[1:])):
        linha = np.concatenate([graos.posicao[k][None], lugar[ordem[a:b]]])
        u = np.concatenate([[np.linalg.norm(graos.velocidade[k])], modulo[ordem[a:b]]])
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
