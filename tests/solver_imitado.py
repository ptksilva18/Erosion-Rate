"""O SOLVER das réguas: o que há nesta máquina, para as que o usam de verdade, e um imitado, para as que correm em qualquer uma.

O IMITADO faz o que o gerador de blocos e o verificador fazem com os arquivos da pasta: lê o dicionário dos blocos, grava os
pontos (na ordem dele, embaralhada) e os outros arquivos da malha, e escreve um relatório com os números medidos aqui."""
from __future__ import annotations

import time
from pathlib import Path
from threading import Event

import numpy as np

from core.cfd import caso_disco, dicionario
from execucao import ambiente, gerar_malha
from execucao.ambiente import Instalacao
from execucao.erros import ErroExecucao, Parado
from tests import malha_util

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


class SolverImitado:
    """O que entra no lugar de execucao/processo.rodar (`imitar`). `chamadas` guarda o que se pediu; `falha` é o utilitário que
    sai com erro; `troca`, o que se troca no relatório; e, com `espera`, cada utilitário só acaba depois de ela ser ligada."""

    def __init__(self, falha: str = "", troca: tuple[str, str] | None = None, espera: Event | None = None) -> None:
        self.chamadas: list[tuple[str, ...]] = []
        self.falha, self.troca, self.espera = falha, troca, espera
        self._celulas = self._faces = None

    def rodar(self, _instalacao: Instalacao, caso: Path, nome: str, *args: str, parar) -> str:
        if parar.is_set():
            raise Parado
        self.chamadas.append((nome, *args))
        while self.espera is not None and not self.espera.is_set():
            if parar.is_set():
                raise Parado
            time.sleep(0.005)
        texto = self._gerar(caso, args[1]) if nome == "blockMesh" else self._verificar(caso)
        (caso / f"log.{nome}").write_text(texto, "utf-8")
        if nome == self.falha:
            raise ErroExecucao("erro.cfd.passo", utilitario=nome, codigo="1", log=str(caso / f"log.{nome}"), final="o fim do log")
        return texto

    def _gerar(self, caso: Path, blocos: str) -> str:
        corpo = dicionario.ler(caso / blocos)
        pontos, celulas, _regioes = malha_util.montar(corpo)
        ordem = np.random.default_rng(3).permutation(len(pontos))
        self._celulas = np.argsort(ordem)[celulas]
        pasta = caso / "constant/polyMesh"
        pasta.mkdir(parents=True)
        dicionario.escrever_vetores(pasta / "points", pontos[ordem], "vectorField", "constant/polyMesh")
        for arquivo in caso_disco.ARQUIVOS_DA_MALHA[1:]:
            (caso / arquivo).write_text("", "utf-8")
        self._faces = {nome: self._quantas(corpo, regiao["faces"]) for nome, regiao in malha_util.regioes(corpo).items()}
        return "End\n"

    @staticmethod
    def _quantas(corpo: dict, faces: list) -> int:
        """As faces de célula das faces de bloco: cada aresta tem a conta da direção dela no bloco de que ela é."""
        divisao = {}
        for _forma, v, conta, _grade, _razoes in malha_util.blocos(corpo):
            for direcao, pares in enumerate((((0, 1), (3, 2), (4, 5), (7, 6)), ((0, 3), (1, 2), (4, 7), (5, 6)),
                                             ((0, 4), (1, 5), (2, 6), (3, 7)))):
                for a, b in pares:
                    divisao[frozenset((v[a], v[b]))] = conta[direcao]
        return sum(divisao[frozenset(f[:2])] * divisao[frozenset(f[1:3])] for f in faces)

    def _verificar(self, caso: Path) -> str:
        pontos = dicionario.ler_vetores(caso / caso_disco.PONTOS)
        m = malha_util.medir(pontos, self._celulas)
        regioes = "\n".join(f"    {n:<20}{q:<9}{q + 9:<11}ok (non-closed singly connected)" for n, q in self._faces.items())
        texto = RELATORIO.format(
            pontos=len(pontos), celulas=len(self._celulas), regioes=regioes, aspecto=float(m["aspecto"].max()),
            menor=float(m["volumes"].min()), maior=float(m["volumes"].max()), volume=float(m["volumes"].sum()),
            nao_ortogonal=float(m["nao_ortogonal"].max()), media=float(m["nao_ortogonal"].mean()),
            distorcao=float(m["distorcao"].max()))
        if self.troca is not None:
            assert self.troca[0] in texto
            texto = texto.replace(*self.troca)
        return texto


def imitar(monkeypatch, **como) -> SolverImitado:
    solver = SolverImitado(**como)
    monkeypatch.setattr(gerar_malha, "rodar", solver.rodar)
    return solver
