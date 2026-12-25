"""O SOLVER das réguas: o que há nesta máquina, para as que o usam de verdade, e um imitado, para as que correm em qualquer uma.

O IMITADO faz o que os utilitários fazem com os arquivos da pasta. O gerador de blocos lê o dicionário dos blocos e grava a malha inteira, com
os pontos embaralhados; o verificador escreve um relatório com os números medidos aqui. Uma malha que o programa grava inteira lê-se do disco. O solver do escoamento anda umas iterações a cada olhada
do programa: escreve as linhas dos monitores, grava os campos quando o controle manda e obedece aos arquivos que o mandam acabar. A conta
das trajetórias, que é do programa, também se imita (tests/areia_imitada.py). Como o de verdade, ele conta os passos da gravação pelo contador que achar ao lado dos campos de onde parte, e a
divisão entre os processos não o leva. Os campos dele não são um escoamento: são contas do lugar de cada célula e de cada face (PRESSAO,
TENSAO, …), para a régua saber que valor cada uma tem de ter na tela."""
from __future__ import annotations

import functools
import math
import shutil
import time
from collections.abc import Callable
from contextlib import contextmanager
from dataclasses import dataclass, replace
from pathlib import Path
from threading import Event

import numpy as np

from core.cfd import caso_disco, dicionario, numerica_compressivel_no_tempo, numerica_no_tempo
from core.cfd.contorno import CLASSES, NU_T, PRESSAO, TEMPERATURA, VELOCIDADE
from core.cfd.livre import medidas, poliedros
from core.cfd.malha_bloco import PAREDE, PAREDE_ALVO, SAIDA
from core.cfd.monitores import (CONVERGIU, FAIXA, FAIXA_P, P_ENTRADA, P_SAIDA, PARAR, PASTA, RESIDUOS, TENSAO, TENSAO_PAREDE, VAZAO, VAZAO_ABS,
                                VAZAO_ENTRADA, Y_MAIS)
from execucao import ambiente, gerar_malha, levar_graos, medir_processos, simular, simular_tempo
from execucao.ambiente import Instalacao
from execucao.erros import ErroExecucao, Parado
from execucao.pastas import CONTADOR
from tests import malha_util
from tests.areia_imitada import Areia, AreiaImitada
from tests.solver_no_tempo import AndarNoTempo, SolverNoTempo

IMITADA = Instalacao(Path("/solver/OpenFOAM-v2606"), Path("/solver/OpenFOAM-v2606/platforms/linux64GccDPInt32Opt/bin"), 2606, 32, False)

RELATORIO = """Mesh stats
    points:           {pontos}
    cells:            {celulas}

Overall number of cells of each type:
    hexahedra:     {celulas}

Checking patch topology for multiply connected surfaces...
    Patch               Faces    Points     Surface topology
{regioes}

Checking geometry...
    Max aspect ratio = {aspecto!r} OK.
    Min volume = {menor!r}. Max volume = {maior!r}.  Total volume = {volume!r}.  Cell volumes OK.
    Mesh non-orthogonality Max: {nao_ortogonal!r} average: {media!r}
    Max skewness = {distorcao!r} OK.

Mesh OK.

End
"""


def instalacao_de_verdade() -> Instalacao | None:
    """A da versão provada, se há uma nesta máquina."""
    return next((i for i in ambiente.procurar() if i.versao == ambiente.VERSAO_PROVADA), None)


QUEDA = "#1  Foam::sigFpe::sigHandler(int)\n"          # o que o solver escreve quando para numa operação impossível


# ---- os campos: um número por lugar [m] -------------------------------------------------------------------------------------
def pressao(centros: np.ndarray) -> np.ndarray:
    """p/ρ na célula [m²/s²]."""
    return 40.0 - 7.0 * centros[:, 0] + 3.0 * centros[:, 1] + 11.0 * centros[:, 2]


NA_SAIDA = 49.0e5                                      # a pressão absoluta na saída de um fluido que se comprime [Pa]


def temperatura(centros: np.ndarray) -> np.ndarray:
    """[K]"""
    return 310.0 + 20.0 * centros[:, 1]


def velocidade(centros: np.ndarray) -> np.ndarray:
    """[m/s]"""
    return np.stack([20.0 + 2.0 * centros[:, 0], centros[:, 1], 5.0 * centros[:, 2]], axis=1)


def tensao(centros: np.ndarray) -> np.ndarray:
    """O módulo de τ/ρ na face [m²/s²]."""
    return 1.0 + 0.1 * centros[:, 0] + 0.2 * centros[:, 1] - 0.3 * centros[:, 2]


def y_mais(centros: np.ndarray) -> np.ndarray:
    return 150.0 + 10.0 * centros[:, 0]


def nu_na_parede(centros: np.ndarray) -> np.ndarray:
    """A viscosidade turbulenta na face, a da lei de parede, pela célula encostada nela [m²/s]."""
    return 1.0e-5 + 1.0e-6 * centros[:, 0]


def turbulencia(centros: np.ndarray) -> np.ndarray:
    """O valor de k e o de ω."""
    return 1.0 + np.abs(pressao(centros))


@dataclass
class Andar:
    """Como o solver imitado anda. O que ele escreve em cada iteração i sai destas contas."""

    por_olhada: int = 40                       # as iterações entre duas olhadas do programa
    residuo: Callable[[int], float] = lambda i: 10.0 ** (-i / 40.0)
    p_entrada: Callable[[int], float] = lambda i: 100.0 * (1.0 + math.exp(-i / 15.0))         # [m²/s²]
    tensao: Callable[[int], float] = lambda i: 2.0 * (1.0 + math.exp(-i / 15.0))              # [m²/s²]
    na_entrada: Callable[[int], float] = lambda _i: 50.0e5    # a pressão absoluta num fluido que se comprime, em que as duas de cima são em Pa
    refluxo: Callable[[int], float] = lambda _i: 0.0          # a parte da vazão que volta pela saída
    velocidade_maxima: Callable[[int], float] = lambda _i: 25.0
    surdo: bool = False                        # não obedece aos arquivos que o mandam acabar
    cai_em: int | None = None                  # sai com erro nesta iteração
    demora: int = 0                            # as olhadas em que ele ainda se carrega, sem iteração nenhuma


@functools.lru_cache(maxsize=8)
def _do_gerador(blocos: str) -> tuple[np.ndarray, np.ndarray]:
    """(os pontos, os oito de cada célula) que o gerador imitado faz do dicionário dos blocos, na ordem em que os grava."""
    pontos, celulas, _regioes = malha_util.montar(dicionario.ler_texto(blocos))
    ordem = np.random.default_rng(3).permutation(len(pontos))
    return pontos[ordem], np.argsort(ordem)[celulas]


def gravar_campo(arquivo: Path, classe: str, dentro: np.ndarray, paredes: dict[str, np.ndarray | None]) -> None:
    """None: uma borda em que o solver não grava valor."""
    def lista(valores: np.ndarray) -> bytes:
        tipo = "vector" if valores.ndim == 2 else "scalar"
        return f"nonuniform List<{tipo}>\n{len(valores)}\n(".encode() + np.ascontiguousarray(valores, "<f8").tobytes() + b");\n"

    arquivo.parent.mkdir(parents=True, exist_ok=True)
    corpo = [dicionario.cabecalho(classe, arquivo.name, arquivo.parent.name, binario=True).encode(),
             b"dimensions [0 0 0 0 0 0 0];\ninternalField ", lista(dentro), b"boundaryField\n{\n"]
    for nome, valores in paredes.items():
        corpo += [f"{nome}\n{{\ntype zeroGradient;\n}}\n".encode()] if valores is None else [
            f"{nome}\n{{\ntype calculated;\nvalue ".encode(), lista(valores), b"}\n"]
    arquivo.write_bytes(b"".join([*corpo, b"}\n"]))


class SolverImitado:
    """O que entra no lugar de execucao/processo.rodar e aberto (`imitar`). `chamadas` guarda o que se pediu, e `processos`, em quantos;
    `falha` é o utilitário que sai com erro; `troca`, o que se troca no relatório; com `espera`, cada utilitário só acaba depois de ela
    ser ligada; e `andar`, `no_tempo` e `areia` dizem o que fazem o solver do escoamento, o do escoamento no tempo e a conta das trajetórias."""

    def __init__(self, falha: str = "", troca: tuple[str, str] | None = None, espera: Event | None = None,
                 andar: Andar | None = None, areia: Areia | None = None, no_tempo: AndarNoTempo | None = None) -> None:
        self.chamadas: list[tuple[str, ...]] = []
        self.processos: list[int] = []
        self.falha, self.troca, self.espera, self.andar = falha, troca, espera, andar or Andar()
        self.areia, self.no_tempo = areia or Areia(), no_tempo or AndarNoTempo()

    def rodar(self, _instalacao: Instalacao, caso: Path, nome: str, *args: str, parar, n: int = 1) -> str:
        if parar.is_set():
            raise Parado
        self.chamadas.append((nome, *args))
        self.processos.append(n)
        while self.espera is not None and not self.espera.is_set():
            if parar.is_set():
                raise Parado
            time.sleep(0.005)
        fazer = {"blockMesh": lambda: self._gerar(caso, args[1]), "checkMesh": lambda: self._verificar(caso),
                 "decomposePar": lambda: self._dividir(caso, args[1]), "potentialFoam": lambda: "End\n",
                 "reconstructPar": lambda: self._juntar(caso, args[1])}
        texto = fazer[nome]()
        (caso / f"log.{nome}").write_text(texto, "utf-8")
        if nome == self.falha:
            raise ErroExecucao("erro.cfd.passo", utilitario=nome, codigo="1", log=str(caso / f"log.{nome}"), final="o fim do log")
        return texto

    def _gerar(self, caso: Path, blocos: str) -> str:
        (pontos, celulas), nomes, por_ordem = _do_gerador((caso / blocos).read_text("utf-8")), [], []
        borda = np.full((len(celulas), 6), -1)
        for nome, (das_celulas, lados) in malha_util.faces_do_contorno(dicionario.ler(caso / blocos)).items():
            borda[das_celulas, lados] = len(nomes)
            nomes.append((nome, nome in (PAREDE, PAREDE_ALVO)))
            por_ordem.append(6 * das_celulas + lados)
        malha = poliedros.de_hexaedros(pontos, celulas, borda, nomes)
        # as da borda na ordem do gerador, que segue a lista de cada região: numa célula com duas, a do lado do tubo antes da do fundo
        onde = np.empty(6 * len(celulas), dtype=np.int64)
        onde[poliedros.ordem_da_borda(borda)] = np.arange(malha.n_dentro, malha.n_faces)
        ordem = np.concatenate([np.arange(malha.n_dentro), onde[np.concatenate(por_ordem)]])
        poliedros.escrever(caso, replace(malha, das_faces=malha.das_faces.reshape(-1, 4)[ordem].ravel(), dona=malha.dona[ordem]))
        return "End\n"

    @staticmethod
    def _os_oito(caso: Path) -> np.ndarray:
        return _do_gerador((caso / caso_disco.REFERENCIA).read_text("utf-8"))[1]

    @staticmethod
    def _do_programa(caso: Path) -> poliedros.Poliedros | None:
        """A malha que ele gravou inteira; None com a do gerador de blocos imitado."""
        return None if (caso / caso_disco.REFERENCIA).exists() else poliedros.ler(caso)

    def _centros(self, caso: Path) -> np.ndarray:
        inteira = self._do_programa(caso)
        return dicionario.ler_vetores(caso / caso_disco.PONTOS)[self._os_oito(caso)].mean(axis=1) if inteira is None else inteira.centros

    def _verificar(self, caso: Path) -> str:
        pontos, inteira = dicionario.ler_vetores(caso / caso_disco.PONTOS), self._do_programa(caso)
        m = malha_util.medir(pontos, self._os_oito(caso)) if inteira is None else {
            "volumes": inteira.volumes, "aspecto": np.ones(1), "nao_ortogonal": medidas.nao_ortogonalidade(inteira), "distorcao": medidas.distorcao(inteira)}
        regioes = "\n".join(f"    {nome:<20}{r['nFaces']:<9}{r['nFaces'] + 9:<11}ok (non-closed singly connected)"
                            for nome, r in dicionario.ler_contorno(caso / "constant/polyMesh/boundary").items())
        texto = RELATORIO.format(
            pontos=len(pontos), celulas=len(m["volumes"]), regioes=regioes, aspecto=float(m["aspecto"].max()),
            menor=float(m["volumes"].min()), maior=float(m["volumes"].max()), volume=float(m["volumes"].sum()),
            nao_ortogonal=float(m["nao_ortogonal"].max()), media=float(m["nao_ortogonal"].mean()),
            distorcao=float(m["distorcao"].max()))
        if self.troca is not None:
            assert self.troca[0] in texto
            texto = texto.replace(*self.troca)
        return texto

    # ---- o escoamento ---------------------------------------------------------------------------------------------------------
    @staticmethod
    def _dividir(caso: Path, desde: str) -> str:
        n = dicionario.ler(caso / "system/decomposeParDict")["numberOfSubdomains"]
        for pasta in ("constant/polyMesh", desde):
            (caso / f"processors{n}" / pasta).mkdir(parents=True)
        for nome in ("constant/polyMesh/points", f"{desde}/U"):
            (caso / f"processors{n}" / nome).write_text("dividido", "utf-8")
        return "End\n"

    def _juntar(self, caso: Path, quais: str) -> str:
        dos_processos = next(caso.glob("processors*"))
        for iteracao in quais.split(","):
            if (dos_processos / iteracao / "U").read_text("utf-8") != "gravado":
                raise ErroExecucao("erro.cfd.passo", utilitario="reconstructPar", codigo="1", log="", final="a gravação está pela metade")
            self.gravar(caso, iteracao, int(iteracao) if iteracao.isdigit() else 0)
        return "End\n"

    @staticmethod
    def apagar(pasta: Path) -> None:
        shutil.rmtree(pasta)

    def gravar(self, caso: Path, iteracao: int | str, passos: int) -> None:
        """Os campos dela na pasta do caso, na ordem das células e das faces do solver, e o contador dos passos."""
        donos = dicionario.ler_rotulos(caso / "constant/polyMesh/owner")
        contorno = dicionario.ler_contorno(caso / "constant/polyMesh/boundary")
        centros = self._centros(caso)
        das_faces = {nome: centros[donos[r["startFace"]:r["startFace"] + r["nFaces"]]]
                     for nome, r in contorno.items() if nome in (PAREDE, PAREDE_ALVO)}
        pasta, resolvidos = caso / str(iteracao), [p.name for p in (caso / "0").iterdir() if p.name in CLASSES]
        (pasta / CONTADOR).mkdir(parents=True)
        (pasta / CONTADOR / "time").write_text(dicionario.cabecalho("dictionary", "time") + f"index {passos};\n", "utf-8")
        for nome in resolvidos:
            valores = {VELOCIDADE: velocidade, PRESSAO: pressao, TEMPERATURA: temperatura}.get(nome, turbulencia)(centros)
            paredes = {n: nu_na_parede(c) for n, c in das_faces.items()} if nome == NU_T else {}
            if nome == PRESSAO and TEMPERATURA in resolvidos:
                valores, paredes = NA_SAIDA + 1.0e3 * valores, {SAIDA: np.full(contorno[SAIDA]["nFaces"], NA_SAIDA)}
            gravar_campo(pasta / nome, CLASSES[nome][0], valores, paredes)
        gravar_campo(pasta / TENSAO_PAREDE, "volVectorField", np.zeros_like(centros),
                      {nome: tensao(c)[:, None] * np.array([0.6, 0.0, -0.8]) for nome, c in das_faces.items()})
        if "k" in resolvidos:
            gravar_campo(pasta / Y_MAIS, "volScalarField", np.zeros(len(centros)), {n: y_mais(c) for n, c in das_faces.items()})

    @contextmanager
    def aberto(self, _instalacao: Instalacao, caso: Path, nome: str, *args: str, n: int = 1):
        self.chamadas.append((nome, *args))
        self.processos.append(n)
        no_tempo = nome in (numerica_no_tempo.RESOLVE, numerica_compressivel_no_tempo.RESOLVE)
        yield (SolverNoTempo if no_tempo else _SolverAndando)(self, caso, n, nome)


class _SolverAndando:
    """O solver do escoamento, que só anda quando o programa espera por ele."""

    def __init__(self, solver: SolverImitado, caso: Path, n: int, nome: str) -> None:
        self.solver, self.caso, self.n, self.andar = solver, caso, n, solver.andar
        self.controle = dicionario.ler(caso / "system/controlDict")
        gravadas = [int(p.name) for p in caso.iterdir() if p.name.isdigit()]
        self.i = self.desde = max(gravadas)                  # a partida, a pasta 0, existe sempre
        contador = caso / str(self.desde) / CONTADOR / "time"
        self.passos = dicionario.ler(contador)["index"] if n == 1 and contador.exists() else 0
        self.log = caso / f"log.{nome}"
        self.log.write_text("", "utf-8")
        self.comprime = P_SAIDA in self.controle["functions"]
        self.equacoes = ["Ux", "Uy", "Uz", "p", *(["h"] if self.comprime else []), *(["k", "omega"] if (caso / "0/k").exists() else [])]
        self.codigo: int | None = None
        self.carregando = self.andar.demora

    def esperar(self, _segundos: float) -> int | None:
        time.sleep(0.001)
        if self.carregando:
            self.carregando -= 1
            if not self.carregando:              # como o solver: no fim de se carregar, ele apaga os sinais que já lá estejam
                for sinal in (CONVERGIU, PARAR):
                    (self.caso / sinal).unlink(missing_ok=True)
            return None
        if self.solver.espera is not None and not self.solver.espera.is_set():
            return self.codigo
        for _ in range(self.andar.por_olhada):
            if self.codigo is not None:
                break
            self._iterar()
        return self.codigo

    def _iterar(self) -> None:
        self.i, self.passos = self.i + 1, self.passos + 1
        if self.i == self.andar.cai_em:
            self.log.write_text(QUEDA, "utf-8")
            self.codigo = 136
            return
        self._monitores()
        ultima = self.i >= self.controle["endTime"]
        parar = not self.andar.surdo and (self.caso / PARAR).exists()
        if ultima or parar or self.passos % self.controle["writeInterval"] == 0:
            self._gravar()
        if ultima or parar or (not self.andar.surdo and (self.caso / CONVERGIU).exists()):
            self.codigo = 0

    def _gravar(self) -> None:
        if self.n == 1:
            self.solver.gravar(self.caso, self.i, self.passos)
            return
        pasta = self.caso / f"processors{self.n}" / str(self.i)
        pasta.mkdir()
        (pasta / "U").write_text("gravado", "utf-8")

    def _monitores(self) -> None:
        i, a = self.i, self.andar
        volta, vazao = a.refluxo(i), 0.25
        maior = a.velocidade_maxima(i)
        colunas = {
            RESIDUOS: ("solverInfo.dat", " ".join(f"{e}_initial {e}_final {e}_iters" for e in self.equacoes),
                       " ".join(f"{a.residuo(i)!r} 1e-9 2" for _ in self.equacoes)),
            FAIXA: ("fieldMinMax.dat", "min(U) max(U)", f"(0 0 -1) ({maior!r} {maior / 10.0!r} 2)"),
            P_ENTRADA: ("surfaceFieldValue.dat", "areaAverage(p)", repr(a.na_entrada(i) if self.comprime else a.p_entrada(i))),
            **({P_SAIDA: ("surfaceFieldValue.dat", "areaAverage(p)", repr(a.na_entrada(i) - a.p_entrada(i))),
                FAIXA_P: ("fieldMinMax.dat", "min(p) max(p)", f"{a.na_entrada(i) - a.p_entrada(i)!r} {a.na_entrada(i)!r}")} if self.comprime else {}),
            TENSAO: ("surfaceFieldValue.dat", "areaAverage(wallShearStressMag)", repr(a.tensao(i))),
            VAZAO_ENTRADA: ("surfaceFieldValue.dat", "sum(phi)", repr(-vazao)),
            VAZAO: ("surfaceFieldValue.dat", "sum(phi)", repr(vazao)),
            VAZAO_ABS: ("surfaceFieldValue.dat", "sumMag(phi)", repr(vazao * (1.0 + 2.0 * volta)))}
        for nome, (arquivo, cabecalho, linha) in colunas.items():
            onde = self.caso / PASTA / nome / str(self.desde) / arquivo
            if not onde.exists():
                onde.parent.mkdir(parents=True, exist_ok=True)
                onde.write_text(f"# Time {cabecalho}\n", "utf-8")
            with onde.open("a", encoding="utf-8") as saida:
                saida.write(f"{i} {linha}\n")


def imitar(monkeypatch, **como) -> SolverImitado:
    solver = SolverImitado(**como)
    for modulo in (gerar_malha, simular, simular_tempo, medir_processos):
        monkeypatch.setattr(modulo, "rodar", solver.rodar)
    for modulo in (simular, simular_tempo, medir_processos):
        monkeypatch.setattr(modulo, "aberto", solver.aberto)
    graos = AreiaImitada(solver)
    monkeypatch.setattr(levar_graos, "levar", graos.levar)
    monkeypatch.setattr(levar_graos, "acompanhar", graos.acompanhar)
    return solver
