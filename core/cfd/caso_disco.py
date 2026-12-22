"""A PASTA DE UM CASO de CFD: o que o programa grava nela e como a lê de volta.

    caso.json                  o registro: de quem é a pasta, a impressão digital da malha, a versão do solver e a qualidade
    system/                    os dicionários do solver; o do gerador de blocos chama-se REFERENCIA
    constant/polyMesh/         a malha
    log.<utilitário>           o que cada utilitário escreveu

O DESENHO DE REFERÊNCIA (core/cfd/referencia.py) não tem o nome que o gerador de blocos procura sozinho: quem o chamasse à mão
na pasta trocaria a malha pelos quadrados de referência sem perceber. Com outro nome, ele para e diz que não achou o arquivo.

O REGISTRO é escrito primeiro sem a malha (a pasta é do programa, a geração está no meio) e de novo no fim, com ela. Uma pasta
sem ele não é do programa, e o programa não mexe nela (execucao/pastas.py).
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from core.cfd import dicionario, referencia
from core.cfd.malha_bloco import Malha
from core.cfd.qualidade import Qualidade

REGISTRO = "caso.json"
PROGRAMA = "Erosion Rate"
FORMATO = 1
REFERENCIA = "system/referenceBlocks"
PONTOS = "constant/polyMesh/points"
ARQUIVOS_DA_MALHA = (PONTOS, *("constant/polyMesh/" + nome for nome in ("faces", "owner", "neighbour", "boundary")))


class ErroRegistro(ValueError):
    """A pasta tem um caso.json que este programa não escreveu, ou que está pela metade."""


@dataclass(frozen=True)
class MalhaGravada:
    impressao: str            # a de core/cfd/malha_bloco.Malha.impressao: diz se a malha é a das entradas de agora
    solver: str               # a versão que a gerou e verificou
    criada: str               # a data e a hora, ISO 8601, em UTC
    qualidade: Qualidade

    def para_dict(self) -> dict[str, Any]:
        return {"impressao": self.impressao, "solver": self.solver, "criada": self.criada,
                "qualidade": self.qualidade.para_dict()}


# ---- escrever -----------------------------------------------------------------------------------------------------
def escrever_registro(pasta: Path, malha: MalhaGravada | None) -> None:
    corpo = {"programa": PROGRAMA, "formato": FORMATO, "malha": None if malha is None else malha.para_dict()}
    texto = json.dumps(corpo, ensure_ascii=False, indent=1, allow_nan=False) + "\n"
    (pasta / REGISTRO).write_bytes(texto.encode("utf-8"))


def escrever_sistema(pasta: Path, malha: Malha) -> None:
    """Os dicionários de que o gerador de blocos e o verificador precisam. Eles não resolvem equação nenhuma: os esquemas
    são os mínimos para o solver abrir a malha."""
    dicionario.escrever(pasta / "system/controlDict", {
        "application": "blockMesh", "startFrom": "startTime", "startTime": 0, "stopAt": "endTime", "endTime": 1, "deltaT": 1,
        "writeControl": "timeStep", "writeInterval": 1, "writeFormat": "binary", "writePrecision": 17,
        "writeCompression": "off", "timePrecision": 12, "runTimeModifiable": False})
    dicionario.escrever(pasta / "system/fvSchemes", {
        "ddtSchemes": {"default": "steadyState"}, "gradSchemes": {"default": "Gauss linear"}, "divSchemes": {"default": "none"},
        "laplacianSchemes": {"default": "none"}, "interpolationSchemes": {"default": "linear"},
        "snGradSchemes": {"default": "corrected"}})
    dicionario.escrever(pasta / "system/fvSolution", {"solvers": {}})
    dicionario.escrever(pasta / REFERENCIA, referencia.dicionario_blocos(malha))


def por_os_pontos(pasta: Path, malha: Malha) -> None:
    """Os pontos do desenho de referência, como o gerador os gravou, no lugar deles na malha. ErroFormato ou ValueError
    quando o arquivo não é o do desenho."""
    arquivo = pasta / PONTOS
    ordem = referencia.ordem_dos_pontos(malha, dicionario.ler_vetores(arquivo))
    dicionario.escrever_vetores(arquivo, malha.pontos()[ordem], "vectorField", "constant/polyMesh")


# ---- ler ------------------------------------------------------------------------------------------------------------
def _recusar(constante: str) -> None:
    raise ValueError(constante)                      # NaN e Infinity não são JSON, e este programa não os escreve


def ler_registro(pasta: Path) -> MalhaGravada | None:
    """A malha gravada na pasta; None quando a geração não chegou ao fim. FileNotFoundError sem o caso.json, e ErroRegistro
    quando ele não é o deste programa."""
    try:
        bruto = json.loads((pasta / REGISTRO).read_bytes().decode("utf-8"), parse_constant=_recusar)
    except ValueError as erro:                       # o JSON quebrado e o UTF-8 quebrado
        raise ErroRegistro(str(erro)) from None
    if not isinstance(bruto, dict) or bruto.get("programa") != PROGRAMA or bruto.get("formato") != FORMATO:
        raise ErroRegistro("programa")
    malha = bruto.get("malha")
    if malha is None:
        return None
    campos = ("impressao", "solver", "criada")
    if not isinstance(malha, dict) or not all(isinstance(malha.get(c), str) for c in campos):
        raise ErroRegistro("malha")
    try:
        criada = datetime.fromisoformat(malha["criada"])
        gravada = MalhaGravada(*(malha[c] for c in campos), Qualidade.de_dict(malha.get("qualidade")))
    except ValueError as erro:                       # a data; e ErroRelatorio, que é um ValueError
        raise ErroRegistro(str(erro)) from None
    if criada.tzinfo is None or not gravada.qualidade.aprovada:      # o programa só grava a data com o fuso e a malha aprovada
        raise ErroRegistro("malha")
    return gravada
