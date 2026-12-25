"""O solver NO TEMPO das réguas, imitado (tests/solver_imitado.py): anda uns passos a cada olhada do programa, escreve os monitores com o instante no
lugar da iteração, grava um quadro em cada múltiplo do intervalo do controle, apaga os mais velhos que ele gravou, e obedece aos sinais. O nome da pasta de
um instante é o do solver de verdade: doze algarismos."""
from __future__ import annotations

import math
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from core.cfd import dicionario
from core.cfd.monitores import CONVERGIU, FAIXA, FAIXA_P, P_ENTRADA, P_SAIDA, PARAR, PASTA, RESIDUOS, TENSAO, VAZAO, VAZAO_ABS, VAZAO_ENTRADA, instante

QUEDA = "#1  Foam::sigFpe::sigHandler(int)\n"
_ACASO = np.random.default_rng(11).standard_normal((2, 100_000))


def oscila(media: float, qual: int, largura: float = 0.05, comeco: float = 10.0) -> Callable[[float], float]:
    """O monitor `qual`: um começo que se perde em `comeco` quadros e, em cada quadro, um valor ao acaso em volta da média."""
    return lambda q: media * (1.0 + math.exp(-q / comeco) + largura * float(_ACASO[qual, int(q)]))


@dataclass
class AndarNoTempo:
    """Os monitores são contas do instante, em quadros."""

    passos_por_quadro: int = 4
    por_olhada: int = 40                       # os passos entre duas olhadas do programa
    p_entrada: Callable[[float], float] = oscila(100.0, 0)
    tensao: Callable[[float], float] = oscila(2.0, 1)
    na_entrada: Callable[[float], float] = lambda _q: 50.0e5     # a pressão absoluta num fluido que se comprime,
    faixa_p: Callable[[float], tuple[float, float]] = lambda _q: (45.0e5, 51.0e5)        # e a menor e a maior do domínio
    refluxo: Callable[[float], float] = lambda _q: 0.0
    velocidade_maxima: Callable[[float], float] = lambda _q: 25.0
    surdo: bool = False
    cai_em: float | None = None                # sai com erro neste instante, em quadros
    para_em: int | None = None                 # o quadro em que ele desliga a espera do solver imitado, e fica onde está
    demora: int = 0                            # as olhadas em que ele ainda se carrega, sem passo nenhum


def nome_do_instante(t: float) -> str:
    return f"{t:.12g}"


class SolverNoTempo:
    """O que `aberto` devolve quando o utilitário é o do tempo."""

    def __init__(self, solver, caso: Path, n: int, nome: str) -> None:
        self.solver, self.caso, self.n, self.andar = solver, caso, n, solver.no_tempo
        self.controle = dicionario.ler(caso / "system/controlDict")
        self.onde = caso if n == 1 else caso / f"processors{n}"
        self.desde = max((p.name for p in self.onde.iterdir() if instante(p.name) is not None), key=float)
        self.quadro = self.controle["writeInterval"]
        self.comeco = round(float(self.desde) / self.quadro)
        self.k = 0                                                              # os passos desta corrida
        self.gravados: list[Path] = []
        self.log = caso / f"log.{nome}"
        self.log.write_text("", "utf-8")
        self.codigo: int | None = None
        self.carregando = self.andar.demora

    def esperar(self, _segundos: float) -> int | None:
        time.sleep(0.0005)
        if self.carregando:
            self.carregando -= 1
            if not self.carregando:              # como o solver: no fim de se carregar, ele apaga os sinais que já lá estejam
                for sinal in (CONVERGIU, PARAR):
                    (self.caso / sinal).unlink(missing_ok=True)
            return None
        for _ in range(self.andar.por_olhada):
            if self.codigo is not None or self.solver.espera is not None and not self.solver.espera.is_set():
                break
            self._andar()
        return self.codigo

    def _andar(self) -> None:
        self.k += 1
        q = self.comeco + self.k / self.andar.passos_por_quadro
        if self.andar.cai_em is not None and q >= self.andar.cai_em:
            self.log.write_text(QUEDA, "utf-8")
            self.codigo = 136
            return
        self._monitores(q)
        if self.k % self.andar.passos_por_quadro == 0:
            self._gravar(round(q))
            if round(q) == self.andar.para_em:
                self.solver.espera.clear()
        if q * self.quadro >= self.controle["endTime"] * (1.0 - 1.0e-12) or not self.andar.surdo and any((self.caso / s).exists() for s in (CONVERGIU, PARAR)):
            self.codigo = 0

    def _gravar(self, q: int) -> None:
        pasta = self.onde / nome_do_instante(q * self.quadro)
        if self.n == 1:
            self.solver.gravar(self.caso, pasta.name, 0)
        else:
            pasta.mkdir()
            (pasta / "U").write_text("gravado", "utf-8")
        self.gravados.append(pasta)
        if len(self.gravados) > self.controle["purgeWrite"]:
            self.solver.apagar(self.gravados.pop(0))

    def _monitores(self, q: float) -> None:
        a, vazao, maior = self.andar, 0.25, self.andar.velocidade_maxima(q)
        comprime = P_SAIDA in self.controle["functions"]
        equacoes = ["Ux", "Uy", "Uz", "p", *(["h"] if comprime else []), *(["k", "omega"] if (self.caso / "0/k").exists() else [])]
        # um valor por quadro: o do quadro em que o passo cabe, que acaba com ele
        dentro = math.ceil(q) - 1 + 0.5
        colunas = {
            RESIDUOS: ("solverInfo.dat", " ".join(f"{e}_initial {e}_final {e}_iters" for e in equacoes), " ".join("1e-4 1e-9 2" for _ in equacoes)),
            FAIXA: ("fieldMinMax.dat", "min(U) max(U)", f"(0 0 -1) ({maior!r} {maior / 10.0!r} 2)"),
            P_ENTRADA: ("surfaceFieldValue.dat", "areaAverage(p)", repr(a.na_entrada(dentro) if comprime else a.p_entrada(dentro))),
            **({P_SAIDA: ("surfaceFieldValue.dat", "areaAverage(p)", repr(a.na_entrada(dentro) - a.p_entrada(dentro))),
                FAIXA_P: ("fieldMinMax.dat", "min(p) max(p)", " ".join(map(repr, a.faixa_p(dentro))))} if comprime else {}),
            TENSAO: ("surfaceFieldValue.dat", "areaAverage(wallShearStressMag)", repr(a.tensao(dentro))),
            VAZAO_ENTRADA: ("surfaceFieldValue.dat", "sum(phi)", repr(-vazao)),
            VAZAO: ("surfaceFieldValue.dat", "sum(phi)", repr(vazao)),
            VAZAO_ABS: ("surfaceFieldValue.dat", "sumMag(phi)", repr(vazao * (1.0 + 2.0 * a.refluxo(q))))}
        for nome, (arquivo, cabecalho, linha) in colunas.items():
            onde = self.caso / PASTA / nome / self.desde / arquivo
            if not onde.exists():
                onde.parent.mkdir(parents=True, exist_ok=True)
                onde.write_text(f"# Time {cabecalho}\n", "utf-8")
            with onde.open("a", encoding="utf-8") as saida:
                saida.write(f"{nome_do_instante(q * self.quadro)} {linha}\n")
