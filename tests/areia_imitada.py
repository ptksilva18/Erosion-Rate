"""A CONTA DAS TRAJETÓRIAS IMITADA, para as réguas do que o programa faz com os choques: as rodadas, a medida, parar, continuar, a tela. Ela
entra no lugar de execucao/levar_graos.levar e acompanhar (tests/solver_imitado.imitar), lê da pasta o meio que o programa escreveu e conta os
grãos como a de verdade.

Os grãos dela não andam: cada um bate, uma vez, duas ou nenhuma, em faces da parede sorteadas pelo número dele, mais vezes perto do meio da
parede-alvo. O choque cai no centro da face, para a régua saber em que face cada um tem de estar. A de verdade está em
tests/unit/test_cfd_trajetoria.py e test_execucao_levar_graos.py."""
from __future__ import annotations

import math
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from threading import Event

import numpy as np

from core.cfd import caso_disco, dicionario, meio_disco, tetraedros, trajetorias
from core.cfd.impactos import Chegadas, Impactos, Levados
from core.cfd.injecao_areia import Graos
from core.cfd.livre import poliedros
from core.cfd.livre.tetraedros import TetraedrosLivres
from core.cfd.malha_bloco import FACES_DO_HEXAEDRO, PAREDE_ALVO
from core.cfd.meio_do_grao import Meio
from execucao.erros import ErroExecucao, Parado
from execucao.levar_graos import FISICA, LOG
from tests import malha_util

LEVAR, ACOMPANHAR = "levar", "acompanhar"
QUEDA = "MemoryError\n"
VELOCIDADE = 25.0                # a de todo choque [m/s]
ANGULO = math.radians(30.0)      # e o ângulo dele com a parede
PELO_FUNDO = 0.25               # a parte dos grãos que chega ao alvo pelo fundo do tubo, nas geometrias que começam o alvo na origem
LEVAS = 50                       # em quantas partes seguidas a rodada parte


@dataclass
class Areia:
    """Como os grãos imitados andam."""

    por_olhada: int = 10                       # as levas entre duas olhadas do programa
    dentro: int = 0                            # quantos nunca saem
    cai: bool = False                          # um processo sai com erro a meio da rodada
    demora: int = 0                            # as olhadas antes de o primeiro partir
    batem: float = 0.8                         # a parte dos grãos que bate em alguma parede
    para_em: tuple[int, int] | None = None     # (a rodada, a olhada) em que ele desliga a espera do solver imitado, e fica onde está


class AreiaImitada:
    """`solver`: o de tests/solver_imitado.py, que tem a espera, o `areia` e a lista das chamadas."""

    def __init__(self, solver) -> None:
        self.solver = solver

    def levar(self, pasta: Path, graos: Graos, processos: int, contar: Callable[[int, int], None], parar: Event) -> tuple[Levados, int]:
        solver = self.solver
        solver.chamadas.append((LEVAR,))
        solver.processos.append(processos)
        assert (pasta / FISICA).is_file()
        rodada = solver.chamadas.count((LEVAR,))
        olhadas, espera, n = 0, solver.areia.demora, len(graos)
        while True:
            if parar.is_set():
                raise Parado
            if espera:
                espera -= 1
                contar(0, 0)
                continue
            if solver.espera is not None and not solver.espera.is_set():
                time.sleep(0.001)
                continue
            if solver.areia.cai and olhadas:
                log = pasta.parent / LOG
                log.write_text(QUEDA, "utf-8")
                raise ErroExecucao("erro.cfd.graos", codigo="1", log=str(log), final=QUEDA)
            olhadas += 1
            levas = olhadas * solver.areia.por_olhada
            partiram, acabaram = (min(n * max(x, 0) // LEVAS, n) for x in (levas, levas - 1))
            contar(partiram, min(acabaram, n))
            if solver.areia.para_em == (rodada, olhadas):
                solver.espera.clear()
            if acabaram == n:
                return self._levados(meio_disco.abrir(pasta), _centro_do_alvo(pasta.parent), graos), solver.areia.dentro

    def acompanhar(self, _pasta: Path, graos: Graos, d: float, parar: Event) -> trajetorias.Trajetorias:
        self.solver.chamadas.append((ACOMPANHAR,))
        self.solver.processos.append(1)
        if parar.is_set():
            raise Parado
        passos = np.repeat(np.arange(1, 5), len(graos))[:, None] * 1.0e-3
        numero, partida, u = (np.tile(x, (4, *(1,) * (x.ndim - 1))) for x in (graos.numero, graos.posicao, graos.velocidade))
        return trajetorias.montar(graos, numero, partida + passos * u, np.linalg.norm(u, axis=1), d)

    def _levados(self, meio: Meio, alvo: np.ndarray, graos: Graos) -> Levados:
        centros = centros_da_parede(meio)
        n = len(graos)
        r = np.random.default_rng(int(graos.numero[0]))
        quantos = np.where(r.random(n) < self.solver.areia.batem, r.integers(1, 3, n), 0)
        quem = np.repeat(graos.numero, quantos)
        longe = np.linalg.norm(centros - alvo, axis=1)
        perto, tamanho = centros[np.argmin(longe)], 0.05 * np.ptp(centros, axis=0).max()
        chance = np.exp(-((centros - perto) ** 2).sum(axis=1) / tamanho ** 2) + 1.0e-4
        face = r.choice(len(centros), len(quem), p=chance / chance.sum())
        # todos chegam ao alvo, um em quatro pelo fundo e os outros pelos lados
        lado = np.array([[0.0, 0.0, -1.0], [0.0, 1.0, 0.0], [0.0, -1.0, 0.0], [0.0, 1.0, 0.0]])[graos.numero % 4]
        return Levados(Impactos(quem, face, centros[face], np.full(len(quem), VELOCIDADE), np.full(len(quem), ANGULO)),
                       Chegadas(graos.numero, 0.01 * lado, np.full(n, VELOCIDADE)))


def centros_da_parede(meio: Meio) -> np.ndarray:
    """O de cada face, na ordem em que o meio as numera."""
    t = meio.tetra
    if isinstance(t, TetraedrosLivres):                # os dois triângulos de cada face, pesados pela área
        tetra, _vertice = np.nonzero(t.vizinhos <= tetraedros.PAREDE)
        face, v = tetraedros.PAREDE - t.vizinhos[tetra].min(axis=1), t.pontos[t.de_fora[tetra]]
        area = np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1)
        return np.stack([np.bincount(face, area * x) for x in v.mean(axis=1).T], axis=1) / np.bincount(face, area)[:, None]
    celula, lado = np.nonzero(t.vizinhas <= tetraedros.PAREDE)
    centros = np.empty((len(celula), 3))
    centros[tetraedros.PAREDE - t.vizinhas[celula, lado]] = malha_util.centro_e_area(t.pontos[t.celulas[celula[:, None], FACES_DO_HEXAEDRO[lado]]])[0]
    return centros


def _centro_do_alvo(caso: Path) -> np.ndarray:
    """O meio das faces da parede-alvo, na malha que o gerador imitado gravou (ele guarda os oito pontos de cada célula em «faces») ou na que o programa
    gravou inteira."""
    if not (caso / caso_disco.REFERENCIA).exists():
        inteira = poliedros.ler(caso)
        return inteira.centros_das_faces[inteira.regiao(PAREDE_ALVO).faces].mean(axis=0)
    pontos = dicionario.ler_vetores(caso / caso_disco.PONTOS)
    celulas = dicionario.ler_rotulos(caso / "constant/polyMesh/faces").reshape(-1, 8)
    da_face, lado = malha_util.faces_do_contorno(dicionario.ler(caso / caso_disco.REFERENCIA))[PAREDE_ALVO]
    return pontos[celulas[da_face][np.arange(len(lado))[:, None], malha_util.FACES[lado]]].mean(axis=(0, 1))
