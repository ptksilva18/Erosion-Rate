"""O formato de arquivo do solver, com leitor e escritor próprios (a decisão D3 do plano: nenhuma biblioteca GPL).

UM DICIONÁRIO é `chave valor;` e `chave { … }`. Aqui ele é um dict do Python, na ordem em que se escreve:
  str              vai como está (uma palavra, um vetor «(0 0 1)», uma entrada de bloco)
  bool             yes / no;        int e float   o repr (o número volta igual ao bit)
  list e tuple     uma lista «( … )», um elemento por linha; um dict dentro dela é uma entrada `{ … }`, com o nome dela na
                   linha de cima quando o elemento anterior é o nome (o «boundary» do gerador de blocos)
  dict             um subdicionário

`ler` faz o caminho inverso: os números voltam int ou float, as listas voltam list, e as palavras, str. Uma diretiva (`#…`) ou
uma macro (`$…`) é recusada: o programa não as escreve, e adivinhar o que elas valem seria inventar dado.

UMA LISTA GRANDE (os pontos da malha) mora num arquivo só dela, com o cabeçalho e «N ( … )»; em binário, os números vão entre
os parênteses como estão na memória, e o cabeçalho diz a ordem dos bytes e o tamanho deles (`arch`).
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import numpy as np

ARQUITETURA = "LSB;label=32;scalar=64"      # o que os executáveis distribuídos do solver escrevem e leem
ARQUITETURAS_LIDAS = (ARQUITETURA, "LSB;label=64;scalar=64")   # os vetores são os mesmos com índices de 32 ou de 64 bits
RECUO = "    "


class ErroFormato(ValueError):
    """Um arquivo do solver que este leitor não entende: o arquivo e o motivo."""


# ---- escrever -----------------------------------------------------------------------------------------------------
def cabecalho(classe: str, objeto: str, local: str = "", binario: bool = False) -> str:
    linhas = ["FoamFile", "{", f"{RECUO}version     2.0;", f"{RECUO}format      {'binary' if binario else 'ascii'};"]
    if binario:
        linhas.append(f'{RECUO}arch        "{ARQUITETURA}";')
    linhas.append(f"{RECUO}class       {classe};")
    if local:
        linhas.append(f'{RECUO}location    "{local}";')
    linhas += [f"{RECUO}object      {objeto};", "}", ""]
    return "\n".join(linhas) + "\n"


def _simples(valor: Any) -> str:
    if isinstance(valor, bool):
        return "yes" if valor else "no"
    if isinstance(valor, (int, float)):
        return repr(valor)
    if isinstance(valor, str):
        return valor
    raise TypeError(type(valor).__name__)


def texto(dicionario: dict[str, Any], nivel: int = 0) -> str:
    """O corpo do dicionário."""
    recuo = RECUO * nivel
    linhas = []
    for chave, valor in dicionario.items():
        if isinstance(valor, dict):
            linhas += [f"{recuo}{chave}", f"{recuo}{{", texto(valor, nivel + 1).rstrip("\n"), f"{recuo}}}"]
        elif isinstance(valor, (list, tuple)):
            linhas += [f"{recuo}{chave}", _lista(valor, nivel) + ";"]
        else:
            linhas.append(f"{recuo}{chave:<15} {_simples(valor)};")
    return "\n".join(linha for linha in linhas if linha) + "\n"


def _lista(valores: list | tuple, nivel: int) -> str:
    recuo, dentro = RECUO * nivel, RECUO * (nivel + 1)
    linhas = [f"{recuo}("]
    for valor in valores:
        if isinstance(valor, dict):
            linhas += [f"{dentro}{{", texto(valor, nivel + 2).rstrip("\n"), f"{dentro}}}"]
        elif isinstance(valor, (list, tuple)):
            linhas.append(_lista(valor, nivel + 1))
        else:
            linhas.append(dentro + _simples(valor))
    return "\n".join([*linhas, f"{recuo})"])


def escrever(arquivo: Path, dicionario: dict[str, Any]) -> None:
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    corpo = cabecalho("dictionary", arquivo.name, arquivo.parent.name) + texto(dicionario)
    arquivo.write_bytes(corpo.encode("ascii"))


# ---- ler ------------------------------------------------------------------------------------------------------------
_PEDACOS = re.compile(r"""\s+ | //[^\n]* | /\*.*?\*/ | ("(?:[^"\\]|\\.)*") | ([(){};]) | ([^\s(){};"]+)""", re.X | re.S)


def _pedacos(conteudo: str) -> list[str]:
    saida, i = [], 0
    while i < len(conteudo):
        achado = _PEDACOS.match(conteudo, i)
        if achado is None:
            raise ErroFormato(f"caractere inesperado na posição {i}")
        pedaco = achado.group(1) or achado.group(2) or achado.group(3)
        if pedaco:
            if pedaco[0] in "#$":
                raise ErroFormato(f"diretiva ou macro: {pedaco}")
            saida.append(pedaco)
        i = achado.end()
    return saida


_INTEIRO = re.compile(r"[+-]?[0-9]+")
_REAL = re.compile(r"[+-]?(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


def _valor(pedaco: str) -> Any:
    """Um número só quando ele está escrito como número: o int e o float do Python também leriam «1_000» e «nan»."""
    if pedaco.startswith('"'):
        return pedaco[1:-1]
    if _INTEIRO.fullmatch(pedaco):
        return int(pedaco)
    return float(pedaco) if _REAL.fullmatch(pedaco) else pedaco


class _Leitor:
    def __init__(self, conteudo: str) -> None:
        self.p = _pedacos(conteudo)
        self.i = 0

    def proximo(self) -> str:
        if self.i >= len(self.p):
            raise ErroFormato("fim do arquivo no meio de uma entrada")
        self.i += 1
        return self.p[self.i - 1]

    def olhar(self) -> str | None:
        return self.p[self.i] if self.i < len(self.p) else None

    def dicionario(self, dentro: bool) -> dict[str, Any]:
        saida: dict[str, Any] = {}
        while True:
            chave = self.olhar()
            if chave is None:
                if dentro:
                    raise ErroFormato("falta fechar «}»")
                return saida
            self.i += 1
            if chave == "}" and dentro:
                return saida
            if chave in "(){};":
                raise ErroFormato(f"«{chave}» no lugar de uma chave")
            saida[chave.strip('"')] = self.entrada()

    def entrada(self) -> Any:
        """O valor de uma chave: um subdicionário, ou o que vem até «;» (um valor só, ou a lista dos valores)."""
        if self.olhar() == "{":
            self.i += 1
            return self.dicionario(True)
        valores = []
        while (pedaco := self.proximo()) != ";":
            valores.append(self.elemento(pedaco))
        return valores[0] if len(valores) == 1 else valores

    def elemento(self, pedaco: str) -> Any:
        if pedaco == "(":
            itens = []
            while (seguinte := self.proximo()) != ")":
                itens.append(self.elemento(seguinte))
            return itens
        if pedaco == "{":
            return self.dicionario(True)
        if pedaco in ")};":
            raise ErroFormato(f"«{pedaco}» fora de lugar")
        return _valor(pedaco)


def ler_texto(conteudo: str) -> dict[str, Any]:
    """O dicionário inteiro, com o cabeçalho em «FoamFile»."""
    return _Leitor(conteudo).dicionario(False)


def ler(arquivo: Path) -> dict[str, Any]:
    try:
        return ler_texto(arquivo.read_text("utf-8"))
    except ErroFormato as erro:
        raise ErroFormato(f"{arquivo.name}: {erro}") from None


# ---- as listas da malha ------------------------------------------------------------------------------------------------
_CABECALHO = re.compile(rb"FoamFile\s*\{(.*?)\}", re.S)
_CONTAGEM = re.compile(rb"(?:\s|//[^\n]*\n)*(\d+)\s*\(")


def _abrir_lista(arquivo: Path) -> tuple[bytes, int, int, str | None]:
    """(os bytes, quantos elementos, onde o primeiro começa, a arquitetura dos binários; None num arquivo de texto)."""
    bruto = arquivo.read_bytes()
    cab = _CABECALHO.search(bruto)
    if cab is None:
        raise ErroFormato(f"{arquivo.name}: sem o cabeçalho")
    campos = ler_texto(cab.group(1).decode("ascii"))
    binario = campos.get("format") == "binary"
    if binario and campos.get("arch") not in ARQUITETURAS_LIDAS:
        raise ErroFormato(f"{arquivo.name}: binário de outra arquitetura ({campos.get('arch')})")
    conta = _CONTAGEM.match(bruto, cab.end())
    if conta is None:
        raise ErroFormato(f"{arquivo.name}: sem a contagem da lista")
    return bruto, int(conta.group(1)), conta.end(), campos["arch"] if binario else None


def ler_vetores(arquivo: Path) -> np.ndarray:
    """Uma lista de vetores, como a dos pontos da malha: (N, 3)."""
    bruto, n, inicio, arquitetura = _abrir_lista(arquivo)
    if arquitetura is not None:
        fim = inicio + 24 * n
        if bruto[fim:fim + 1] != b")":
            raise ErroFormato(f"{arquivo.name}: a lista não tem os {n} vetores que diz")
        return np.frombuffer(bruto, dtype="<f8", count=3 * n, offset=inicio).reshape(-1, 3).copy()
    corpo = bruto[inicio:bruto.rindex(b")")].translate(bytes.maketrans(b"()", b"  "))
    valores = np.array(corpo.split(), dtype=float)
    if len(valores) != 3 * n:
        raise ErroFormato(f"{arquivo.name}: a lista não tem os {n} vetores que diz")
    return valores.reshape(-1, 3)


def ler_rotulos(arquivo: Path) -> np.ndarray:
    """Uma lista de números inteiros, como a da célula de cada face (o arquivo «owner»)."""
    bruto, n, inicio, arquitetura = _abrir_lista(arquivo)
    if arquitetura is not None:
        tipo = np.dtype("<i8" if "label=64" in arquitetura else "<i4")
        fim = inicio + tipo.itemsize * n
        if bruto[fim:fim + 1] != b")":
            raise ErroFormato(f"{arquivo.name}: a lista não tem os {n} números que diz")
        return np.frombuffer(bruto, dtype=tipo, count=n, offset=inicio).astype(np.int64)
    valores = np.array(bruto[inicio:bruto.rindex(b")")].split(), dtype=np.int64)
    if len(valores) != n:
        raise ErroFormato(f"{arquivo.name}: a lista não tem os {n} números que diz")
    return valores


def ler_lugares(arquivo: Path) -> np.ndarray:
    """Onde está cada partícula de uma nuvem (o arquivo «positions» dela, em binário): (N, 3). Cada uma é uma linha «(x y z célula)»."""
    bruto, n, inicio, arquitetura = _abrir_lista(arquivo)
    if arquitetura is None:
        raise ErroFormato(f"{arquivo.name}: não é binário")
    linha = np.dtype([("abre", "S1"), ("lugar", "<f8", 3), ("celula", "<i8" if "label=64" in arquitetura else "<i4"), ("fecha", "S2")])
    inicio += bruto[inicio:inicio + 1] == b"\n"
    fim = inicio + n * linha.itemsize
    if bruto[fim:fim + 1] != b")":
        raise ErroFormato(f"{arquivo.name}: a nuvem não tem as {n} partículas que diz")
    lidas = np.frombuffer(bruto, dtype=linha, count=n, offset=inicio)
    if np.any(lidas["abre"] != b"(") or np.any(lidas["fecha"] != b")\n"):
        raise ErroFormato(f"{arquivo.name}: outra forma de linha")
    return lidas["lugar"].copy()


_BLOCO = re.compile(rb"\s*(?://[^\n]*\n\s*)*(\d+)\s*\(")


def ler_rotulos_dos_processos(arquivo: Path) -> list[np.ndarray]:
    """O que `ler_rotulos` lê, de cada processo: com os campos de todos os processos num arquivo só, ele traz um bloco de bytes por
    processo, e cada bloco é uma lista (a do primeiro, com o cabeçalho dela na frente)."""
    bruto = arquivo.read_bytes()
    cab = _CABECALHO.search(bruto)
    if cab is None or b"decomposedBlockData" not in cab.group(1):
        raise ErroFormato(f"{arquivo.name}: não é um arquivo de vários processos")
    i, listas = cab.end(), []
    while (bloco := _BLOCO.match(bruto, i)) is not None:
        fim = bloco.end() + int(bloco.group(1))
        corpo = bruto[bloco.end():fim]
        if bruto[fim:fim + 1] != b")":
            raise ErroFormato(f"{arquivo.name}: um bloco sem os bytes que diz")
        if not listas:
            dele = _CABECALHO.search(corpo)
            campos = {} if dele is None else ler_texto(dele.group(1).decode("latin-1"))
            if campos.get("format") != "binary" or campos.get("arch") not in ARQUITETURAS_LIDAS:
                raise ErroFormato(f"{arquivo.name}: um bloco que não é binário, ou de outra arquitetura ({campos.get('arch')})")
            tipo, corpo = np.dtype("<i8" if "label=64" in campos["arch"] else "<i4"), corpo[dele.end():]
        conta = _CONTAGEM.match(corpo)
        n = 0 if conta is None else int(conta.group(1))
        if conta is None or corpo[conta.end() + tipo.itemsize * n:].strip() != b")":
            raise ErroFormato(f"{arquivo.name}: um bloco sem a lista")
        listas.append(np.frombuffer(corpo, dtype=tipo, count=n, offset=conta.end()).astype(np.int64))
        i = fim + 1
    return listas


def escrever_vetores(arquivo: Path, valores: np.ndarray, classe: str, local: str) -> None:
    """A mesma lista, em binário."""
    corpo = np.ascontiguousarray(valores, dtype="<f8")
    with arquivo.open("wb") as saida:
        saida.write(cabecalho(classe, arquivo.name, local, binario=True).encode("ascii"))
        saida.write(f"\n{len(corpo)}\n(".encode("ascii"))
        saida.write(corpo.tobytes())
        saida.write(b")\n")


def ler_contorno(arquivo: Path) -> dict[str, dict[str, Any]]:
    """As paredes da malha (o arquivo «boundary»): o nome → o tipo, `nFaces` e `startFace`."""
    texto_ = arquivo.read_text("ascii")
    cab = re.search(r"FoamFile\s*\{.*?\}", texto_, re.S)
    if cab is None:
        raise ErroFormato(f"{arquivo.name}: sem o cabeçalho")
    pedacos = _pedacos(texto_[cab.end():])
    if len(pedacos) < 3 or not pedacos[0].isdigit() or pedacos[1] != "(" or pedacos[-1] != ")":
        raise ErroFormato(f"{arquivo.name}: não é uma lista de paredes")
    leitor = _Leitor("")
    leitor.p = pedacos[2:-1]
    paredes = leitor.dicionario(False)
    if len(paredes) != int(pedacos[0]):
        raise ErroFormato(f"{arquivo.name}: {len(paredes)} paredes, {pedacos[0]} declaradas")
    return paredes
