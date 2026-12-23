"""O SOLVER DAS PARTÍCULAS IMITADO, para as réguas que correm em qualquer máquina (tests/solver_imitado.py o abre quando o programa lança
a areia). Ele lê os arquivos que o programa escreveu, conta as partículas que lançou no log com as mesmas palavras do de verdade, e no fim, ou
quando o programa o manda acabar, grava os choques e os caminhos no formato dele, com as faces de cada processo quando corre em vários.

As partículas dele não andam: cada uma bate, uma vez, duas ou nenhuma, em faces da parede sorteadas pelo diâmetro dela, mais vezes perto do
meio da parede-alvo. O choque cai no centro da face, para a régua saber em que face cada um tem de voltar."""
from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from core.cfd import caso_disco, dicionario, escrita_areia, trajetorias
from core.cfd.malha_bloco import PAREDE, PAREDE_ALVO
from core.cfd.monitores import PARAR
from tests import malha_util

QUEDA = "--> FOAM FATAL ERROR: a nuvem\n"
VELOCIDADE = 25.0                # a de todo choque, em módulo [m/s]


@dataclass
class Areia:
    """Como as partículas imitadas andam."""

    por_olhada: int = 10                       # as levas entre duas olhadas do programa
    dentro: int = 0                            # quantas nunca saem
    perdidas: int = 0                          # quantas o solver não acha onde pôr
    cai: bool = False                          # sai com erro a meio da corrida
    demora: int = 0                            # as olhadas antes de ele lançar a primeira
    batem: float = 0.8                         # a parte das partículas que bate em alguma parede
    sem_choques: bool = False                  # não grava arquivo nenhum
    para_em: tuple[int, int] | None = None     # (a corrida, a olhada) em que ele desliga a espera do solver imitado, e fica onde está


# ---- os arquivos que o solver grava -------------------------------------------------------------------------------------------------
def gravar_enderecos(arquivo: Path, partes: list[np.ndarray]) -> None:
    """O «faceProcAddressing» de vários processos num arquivo só."""
    dentro = dicionario.cabecalho("labelList", arquivo.name, "constant/polyMesh", binario=True).encode()
    corpos = [(dentro if i == 0 else b"") + f"\n{len(p)}\n(".encode() + p.astype("<i4").tobytes() + b")\n" for i, p in enumerate(partes)]
    cab = dicionario.cabecalho("decomposedBlockData", arquivo.name, "constant/polyMesh", binario=True).encode()
    arquivo.write_bytes(cab + b"".join(f"\n// Processor{i}\n\n{len(c)}\n(".encode() + c + b")\n" for i, c in enumerate(corpos)))


def gravar_nuvem(tempo: Path, lugares: np.ndarray, velocidade: np.ndarray, quem: np.ndarray) -> None:
    """Os caminhos: em binário, uma linha «(x y z célula)» por ponto, e os campos em listas ao lado."""
    dela = tempo / "lagrangian" / (trajetorias.NUVEM + trajetorias.FINAL)
    dela.mkdir(parents=True)
    linhas = np.zeros(len(lugares), dtype=[("a", "S1"), ("p", "<f8", 3), ("c", "<i4"), ("f", "S2")])
    linhas["a"], linhas["p"], linhas["f"] = b"(", lugares, b")\n"
    for nome, classe, corpo in (("positions", "Cloud<passiveParticle>", linhas.tobytes()), ("U", "vectorField", velocidade.astype("<f8").tobytes()),
                                ("origId", "labelField", quem.astype("<i4").tobytes())):
        cab = dicionario.cabecalho(classe, nome, tempo.name, binario=True)
        (dela / nome).write_bytes(f"{cab}{len(lugares)}\n(".encode() + corpo + b")\n")


def partes_das_faces(n_faces: int, n: int) -> list[np.ndarray]:
    """As faces de cada processo, como o divisor as numera: somadas de um, e negativas quando estão viradas ao contrário."""
    return [(np.arange(p, n_faces, n) + 1) * (-1 if p % 2 else 1) for p in range(n)]


# ---- a corrida ---------------------------------------------------------------------------------------------------------------------------------
def ler_partida(caso: Path) -> tuple[np.ndarray, list[int]]:
    """(uma linha por partícula: o lugar, a velocidade, o diâmetro, a densidade e a massa; quantas em cada leva)."""
    levas = dicionario.ler(caso / f"constant/{trajetorias.NUVEM}Properties")["subModels"]["injectionModels"]
    linhas = [np.array((caso / "constant" / leva["inputFile"].strip('"')).read_text("ascii").split("\n(\n")[1].rsplit("\n)", 1)[0]
                       .replace("(", " ").replace(")", " ").split(), dtype=float).reshape(-1, 9) for leva in levas.values()]
    return np.concatenate(linhas), [len(x) for x in linhas]


class AreiaAndando:
    """O que `aberto` devolve: anda quando o programa espera por ele."""

    def __init__(self, solver, caso: Path, n: int) -> None:
        self.solver, self.caso, self.n, self.como = solver, caso, n, solver.areia
        self.partida, self.levas = ler_partida(caso)
        self.funcoes = dicionario.ler(caso / f"constant/{trajetorias.NUVEM}Properties")["cloudFunctions"]
        self.total = len(self.partida) - self.como.perdidas
        self.log = caso / f"log.{escrita_areia.SOLVER}"
        self.log.write_text("", "utf-8")
        self.olhadas, self.codigo, self.espera = 0, None, self.como.demora
        self.vez = [chamada[0] for chamada in solver.chamadas].count(escrita_areia.SOLVER)
        assert (caso / caso_disco.PONTOS).is_file(), "sem a malha"
        assert (caso / "0/U").read_bytes().count(b"fixedGradient") == 2, "o grão encostado na parede veria o fluido parado"

    def esperar(self, _segundos: float) -> int | None:
        time.sleep(0.001)
        if self.codigo is not None:
            return self.codigo
        if self.espera:
            self.espera -= 1
            return None
        if self.solver.espera is not None and not self.solver.espera.is_set():
            return None
        if self.como.cai and self.olhadas:
            self.log.write_text(QUEDA, "utf-8")
            self.codigo = 1
            return self.codigo
        self.olhadas += 1
        levas = min(self.olhadas * self.como.por_olhada, len(self.levas))
        lancadas = min(sum(self.levas[:levas]), self.total)
        saiu_tudo = levas == len(self.levas) and self.olhadas * self.como.por_olhada > len(self.levas)
        dentro = self.como.dentro if saiu_tudo else min(self.levas[levas - 1] + self.como.dentro, lancadas)
        self._escrever_passo(lancadas, dentro)
        if self.como.para_em == (self.vez, self.olhadas):
            self.solver.espera.clear()
        if (self.caso / PARAR).exists() or self.olhadas > 200:
            self._gravar()
            self.codigo = 0
        return self.codigo

    def _escrever_passo(self, lancadas: int, dentro: int) -> None:
        texto = f"\nCloud: {trajetorias.NUVEM}\n    Current number of parcels       = {dentro}\n    Current mass in system          = 1e-05\n"
        falta = lancadas
        for i, da_leva in enumerate(self.levas):
            dela = min(da_leva, falta)
            falta -= dela
            texto += f"    Injector batch{i}:\n      - parcels added               = {dela}\n      - mass introduced             = 0\n"
        with self.log.open("a", encoding="utf-8") as saida:
            saida.write(texto + "ExecutionTime = 1 s\n\n")

    # ---- o que fica no disco ------------------------------------------------------------------------------------------------------------------
    def _gravar(self) -> None:
        if "tracks" in self.funcoes:
            passos = np.arange(1, 5)[:, None, None] * 0.1
            quem = np.tile(np.arange(len(self.partida)), 4)
            gravar_nuvem(self.caso / "0.5", (self.partida[None, :, :3] + passos * self.partida[None, :, 3:6] * 0.01).reshape(-1, 3),
                         np.tile(self.partida[:, 3:6], (4, 1)), quem)
            return
        if self.como.sem_choques:
            return
        quem, face, velocidade, idade = self._choques()
        centros, _normais, primeira = self._parede()
        processo = np.zeros(len(face), dtype=np.int64)
        gravada = face.copy()
        if self.n > 1:
            processo, gravada = face % self.n, face // self.n
        # uma gravação a cada tanto: os choques de uma rodada se repartem pelos instantes, e no último não houve nenhum
        instante = np.arange(len(face)) % 2
        for i, hora in enumerate(("0.25", "0.5", "0.75")):
            pasta = self.caso / f"postProcessing/lagrangian/{trajetorias.NUVEM}/{escrita_areia.CHOQUES}/{hora}"
            pasta.mkdir(parents=True)
            for nome, (comeco, fim) in primeira.items():
                quais = np.flatnonzero((face >= comeco) & (face < fim) & (instante == i))
                nomes = "" if not len(quais) else "(position0 position1 position2) facei origProc origId d (U0 U1 U2) age"
                linhas = [f'# Time                    currentProc "{nomes}"']
                for k in quais.tolist():
                    (x, y, z), (u, v, w) = centros[face[k]].tolist(), velocidade[k].tolist()
                    linhas.append(f"{hora}\t{processo[k]} ({x!r} {y!r} {z!r}) {gravada[k]} 0 {quem[k]} {float(self.partida[quem[k], 6])!r} "
                                  f"({u!r} {v!r} {w!r}) {float(idade[k])!r}")
                (pasta / f"{nome}.dat").write_text("\n".join(linhas) + "\n", "ascii")

    def _parede(self) -> tuple[np.ndarray, np.ndarray, dict[str, tuple[int, int]]]:
        """(o centro e a normal de cada face da malha, na ordem do solver; onde começam e acabam as das paredes)."""
        do_caso = self.caso.parent                                     # os arquivos da malha são os mesmos; os blocos, só ele tem
        pontos = dicionario.ler_vetores(self.caso / caso_disco.PONTOS)
        oito = dicionario.ler_rotulos(do_caso / "constant/polyMesh/faces").reshape(-1, 8)
        lados = malha_util.faces_do_contorno(dicionario.ler(do_caso / caso_disco.REFERENCIA))
        contorno = dicionario.ler_contorno(self.caso / "constant/polyMesh/boundary")
        n = sum(r["nFaces"] for r in contorno.values())
        centros, normais, primeira = np.zeros((n, 3)), np.zeros((n, 3)), {}
        for nome in (PAREDE, PAREDE_ALVO):
            celulas, lado = lados[nome]
            comeco = contorno[nome]["startFace"]
            primeira[nome] = comeco, comeco + len(celulas)
            centros[slice(*primeira[nome])], area = malha_util.centro_e_area(pontos[oito[celulas][np.arange(len(lado))[:, None], malha_util.FACES[lado]]])
            normais[slice(*primeira[nome])] = area / np.linalg.norm(area, axis=1)[:, None]
        return centros, normais, primeira

    def _choques(self) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """(a partícula, a face, a velocidade, a idade) de cada um, fora de ordem, como os de vários processos chegam."""
        centros, normais, primeira = self._parede()
        n = len(self.partida)
        r = np.random.default_rng(np.frombuffer(self.partida[:4, 6].tobytes(), dtype=np.uint32).tolist())
        quantos = np.where(r.random(n) < self.como.batem, r.integers(1, 3, n), 0)
        quem = np.repeat(np.arange(n), quantos)
        alvo, todas = np.arange(*primeira[PAREDE_ALVO]), np.concatenate([np.arange(*faixa) for faixa in primeira.values()])
        meio = centros[alvo].mean(axis=0)
        perto = alvo[np.argmin(np.linalg.norm(centros[alvo] - meio, axis=1))]
        tamanho = float(np.linalg.norm(centros[alvo] - meio, axis=1).max())
        chance = np.exp(-((centros[todas] - centros[perto]) ** 2).sum(axis=1) / (0.1 * tamanho) ** 2) + 1.0e-4
        face = r.choice(todas, len(quem), p=chance / chance.sum())
        # 30° com a parede
        ao_longo = np.cross(normais[face], np.array([0.36, 0.48, 0.8]))
        ao_longo /= np.linalg.norm(ao_longo, axis=1)[:, None]
        velocidade = VELOCIDADE * (0.5 * normais[face] + np.sqrt(0.75) * ao_longo)
        idade = 1.0 + np.arange(len(quem)) * 1.0e-6
        ordem = r.permutation(len(quem))
        return quem[ordem], face[ordem], velocidade[ordem], idade[ordem]
