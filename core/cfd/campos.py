"""Os CAMPOS que o solver grava e lê (a velocidade, a pressão, a turbulência), com os números em binário: o leitor e o escritor.

Um arquivo de campo é um dicionário (core/cfd/dicionario.py) com os números grandes no meio dele: `nonuniform List<vector>`, a
contagem e, entre os parênteses, os números de 64 bits como estão na memória. Um valor igual em todas as células vem como `uniform`
e o número. O texto se lê pedaço a pedaço, e cada lista se salta pelo tamanho que ela diz ter: um byte dela que parecesse um «;» ou
um «}» não engana o leitor.

As células e as faces saem na ordem da malha gravada (core/cfd/malha_bloco.py); as listas das paredes, na ordem das faces delas.
"""
from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from core.cfd import dicionario
from core.cfd.dicionario import ARQUITETURAS_LIDAS, ErroFormato, ler_texto

COMPONENTES = {"scalar": 1, "vector": 3}
_CABECALHO = re.compile(rb"FoamFile\s*\{(.*?)\}", re.S)
_PEDACO = re.compile(rb"""(?:\s+|//[^\n]*\n|/\*.*?\*/)*(?:("(?:[^"\\]|\\.)*")|([(){};\[\]])|([^\s(){};\[\]"]+))""", re.S)


@dataclass(frozen=True)
class Campo:
    vetorial: bool
    dentro: np.ndarray                       # (células,) ou (células, 3); sem a dimensão das células, um valor só para todas
    paredes: dict[str, np.ndarray | None]    # as faces de cada parede; None quando ela não traz valor (a de velocidade zero)


class _Leitor:
    def __init__(self, bruto: bytes, inicio: int, binario: bool) -> None:
        self.b, self.i, self.binario = bruto, inicio, binario

    def pedaco(self) -> bytes:
        achado = _PEDACO.match(self.b, self.i)
        if achado is None:
            raise ErroFormato("fim do arquivo no meio de uma entrada")
        self.i = achado.end()
        return achado.group(1) or achado.group(2) or achado.group(3)

    def exigir(self, esperado: bytes) -> None:
        lido = self.pedaco()
        if lido != esperado:
            raise ErroFormato(f"«{lido.decode('latin-1')}» no lugar de «{esperado.decode()}»")

    def numero(self) -> float:
        lido = self.pedaco()
        try:
            return float(lido)
        except ValueError:
            raise ErroFormato(f"«{lido.decode('latin-1')}» no lugar de um número") from None

    def valor(self, n_componentes: int) -> np.ndarray:
        """Depois da chave: `uniform x;` (sem a dimensão das células) ou `nonuniform List<…> N(…);`."""
        modo = self.pedaco()
        if modo == b"uniform":
            lidos = self.numeros(n_componentes)
            lido = np.array(lidos[0] if n_componentes == 1 else lidos)
        elif modo == b"nonuniform":
            lido = self.lista(n_componentes)
        else:
            raise ErroFormato(f"«{modo.decode('latin-1')}» no lugar de um valor")
        self.exigir(b";")
        return lido

    def lista(self, n_componentes: int | None = None) -> np.ndarray:
        """`List<…> N(…)`; com `n_componentes`, só uma lista desse tipo."""
        tipo = re.fullmatch(rb"List<(\w+)>", self.pedaco())
        n_do_tipo = None if tipo is None else COMPONENTES.get(tipo.group(1).decode("latin-1"))
        if n_do_tipo is None or n_componentes not in (None, n_do_tipo):
            raise ErroFormato("uma lista de outro tipo")
        conta = self.pedaco()
        if not conta.isdigit():
            raise ErroFormato("uma lista sem a contagem")
        n, forma = int(conta), (-1,) if n_do_tipo == 1 else (-1, n_do_tipo)
        self.exigir(b"(")
        if self.binario:
            fim = self.i + 8 * n * n_do_tipo
            if self.b[fim:fim + 1] != b")":
                raise ErroFormato(f"uma lista sem os {n} valores que diz")
            lidos = np.frombuffer(self.b, dtype="<f8", count=n * n_do_tipo, offset=self.i).reshape(forma)
            self.i = fim + 1
            return lidos
        valores = [self.numeros(n_do_tipo) for _ in range(n)]
        self.exigir(b")")
        return np.array(valores, dtype=float).reshape(forma)

    def numeros(self, quantos: int) -> list[float]:
        """Um número solto, ou os de um vetor, entre parênteses."""
        if quantos == 1:
            return [self.numero()]
        self.exigir(b"(")
        lidos = [self.numero() for _ in range(quantos)]
        self.exigir(b")")
        return lidos

    def saltar(self) -> None:
        """O valor de uma chave que não interessa: até o «;», ou o subdicionário inteiro."""
        abertos = 0
        while True:
            p = self.pedaco()
            if p == b"nonuniform":
                self.lista()
            elif p in (b"{", b"("):
                abertos += 1
            elif p in (b"}", b")"):
                abertos -= 1
                if abertos == 0 and p == b"}":
                    return
            elif p == b";" and abertos == 0:
                return


def escrever(arquivo: Path, classe: str, corpo: dict[str, Any], dentro: np.ndarray | None = None,
             nas_faces: Mapping[str, np.ndarray] | None = None, gradiente: bool = False) -> None:
    """O campo de `corpo` (core/cfd/contorno.py); com `dentro`, o valor de cada célula no lugar do que ele traz para todas. `nas_faces`: só com
    `dentro`, o valor em cada face das paredes que ele traz, no lugar da condição de `corpo`; com `gradiente`, o gradiente do campo nela,
    perpendicular a ela e para fora do fluido."""
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    inicio = dicionario.cabecalho(classe, arquivo.name, arquivo.parent.name, binario=dentro is not None)
    if dentro is None:
        arquivo.write_bytes((inicio + dicionario.texto(corpo)).encode("ascii"))
        return
    nas_faces = nas_faces or {}
    contornos = {nome: valor for nome, valor in corpo["boundaryField"].items() if nome not in nas_faces}
    condicao = "type fixedGradient;\ngradient " if gradiente else "type fixedValue;\nvalue "
    with arquivo.open("wb") as saida:
        saida.write((inicio + dicionario.texto({"dimensions": corpo["dimensions"]}) + "internalField   ").encode("ascii"))
        saida.write(_por_valor(dentro))
        saida.write(b"boundaryField\n{\n")
        for nome, valores in nas_faces.items():
            saida.write(f"{nome}\n{{\n{condicao}".encode("ascii") + _por_valor(valores) + b"}\n")
        saida.write((dicionario.texto(contornos) + "}\n").encode("ascii"))


def _por_valor(valores: np.ndarray) -> bytes:
    tipo = "vector" if valores.ndim == 2 else "scalar"
    return f"nonuniform List<{tipo}>\n{len(valores)}\n(".encode("ascii") + np.ascontiguousarray(valores, dtype="<f8").tobytes() + b")\n;\n"


def ler(arquivo: Path) -> Campo:
    """O campo inteiro. ErroFormato quando o arquivo não é um campo de escalares ou de vetores que este leitor entende."""
    bruto = arquivo.read_bytes()
    try:
        return _ler(bruto)
    except ErroFormato as erro:
        raise ErroFormato(f"{arquivo.name}: {erro}") from None


def _ler(bruto: bytes) -> Campo:
    cab = _CABECALHO.search(bruto)
    if cab is None:
        raise ErroFormato("sem o cabeçalho")
    campos = ler_texto(cab.group(1).decode("latin-1"))
    classe = re.fullmatch(r"(?:vol|surface)(Scalar|Vector)Field", str(campos.get("class")))
    if classe is None:
        raise ErroFormato(f"não é um campo ({campos.get('class')})")
    binario = campos.get("format") == "binary"
    if binario and campos.get("arch") not in ARQUITETURAS_LIDAS:
        raise ErroFormato(f"binário de outra arquitetura ({campos.get('arch')})")
    n = COMPONENTES[classe.group(1).lower()]
    leitor = _Leitor(bruto, cab.end(), binario)
    dentro, paredes = None, None
    while paredes is None:
        chave = leitor.pedaco()
        if chave == b"internalField":
            dentro = leitor.valor(n)
        elif chave == b"boundaryField":
            paredes = _paredes(leitor, n)
        else:
            leitor.saltar()
    if dentro is None:
        raise ErroFormato("sem os valores das células")
    return Campo(n == COMPONENTES["vector"], dentro, paredes)


def _paredes(leitor: _Leitor, n: int) -> dict[str, np.ndarray | None]:
    paredes: dict[str, np.ndarray | None] = {}
    leitor.exigir(b"{")
    while (nome := leitor.pedaco()) != b"}":
        leitor.exigir(b"{")
        valor = None
        while (chave := leitor.pedaco()) != b"}":
            if chave == b"value":
                valor = leitor.valor(n)
            else:
                leitor.saltar()
        paredes[nome.decode("latin-1")] = valor
    return paredes
