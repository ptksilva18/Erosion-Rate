"""A PASTA DE UM CASO de CFD: o que o programa grava nela e como a lê de volta.

    caso.json                  o registro: de quem é a pasta, a impressão digital da malha, a versão do solver e a qualidade; e o
                               escoamento, quando há um
    system/                    os dicionários do solver; o do gerador de blocos chama-se REFERENCIA
    constant/polyMesh/         a malha
    log.<utilitário>           o que cada utilitário escreveu
    0/, constant/, system/     o que o escoamento precisa (core/cfd/escrita_escoamento.py)
    <iteração>/                os campos dela, os da última gravada
    postProcessing/            os monitores (core/cfd/monitores.py)
    processors<n>/             os campos divididos entre os processos: só enquanto o solver roda, ou depois de uma queda dele

UMA MALHA COM CÉLULAS AVULSAS (core/cfd/avulsas/malha_avulsas.py: a da haste de uma sonda, a de um choke, a da carcaça exata) o programa grava inteira, sem
desenho de referência.

O DESENHO DE REFERÊNCIA (core/cfd/referencia.py) não tem o nome que o gerador de blocos procura sozinho: quem o chamasse à mão
na pasta trocaria a malha pelos quadrados de referência sem perceber. Com outro nome, ele para e diz que não achou o arquivo.

O REGISTRO é escrito primeiro sem a malha (a pasta é do programa, a geração está no meio) e de novo no fim, com ela. Uma pasta
sem ele não é do programa, e o programa não mexe nela (execucao/pastas.py). O do escoamento faz o mesmo: antes de o solver rodar ele diz
INTERROMPIDO, e só no fim diz como acabou.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from core import disco
from core.cfd import dicionario, referencia, resultado_escoamento
from core.cfd.avulsas.malha_avulsas import MalhaComAvulsas
from core.cfd.livre import poliedros
from core.cfd.malha_bloco import Malha
from core.cfd.monitores import P_ENTRADA, TENSAO
from core.cfd.qualidade import Qualidade
from core.cfd.resultado_escoamento import NumerosDoEscoamento
from core.dnv.avisos import Aviso

REGISTRO = "caso.json"
PROGRAMA = "Erosion Rate"
FORMATO = 1
REFERENCIA = "system/referenceBlocks"
PONTOS = "constant/polyMesh/points"
ARQUIVOS_DA_MALHA = (PONTOS, *("constant/polyMesh/" + nome for nome in ("faces", "owner", "neighbour", "boundary")))


# como a última corrida do escoamento acabou
CONVERGIU = "convergiu"
ESGOTOU = "esgotou"                # chegou ao máximo de iterações sem convergir
PAROU = "parou"                    # o usuário a parou
INTERROMPIDO = "interrompido"      # ela não chegou ao fim: o programa ou o computador fechou no meio
FINS = (CONVERGIU, ESGOTOU, PAROU, INTERROMPIDO)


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


@dataclass(frozen=True)
class EscoamentoGravado:
    impressao: str            # a de core/cfd/escrita_escoamento.impressao
    solver: str
    criada: str
    fim: str                  # um de FINS
    iteracao: int             # a dos campos gravados; zero, nenhum
    criterios: tuple[float, float, int]        # os com que ela foi julgada (core/cfd/caso_escoamento.CasoEscoamento.criterios)
    tentativas: tuple[tuple[float, float], ...] = ()     # (o comprimento a jusante [D], o refluxo) de cada saída que foi alongada
    numeros: NumerosDoEscoamento | None = None           # None em INTERROMPIDO

    def para_dict(self) -> dict[str, Any]:
        return {"impressao": self.impressao, "solver": self.solver, "criada": self.criada, "fim": self.fim,
                "iteracao": self.iteracao, "criterios": list(self.criterios), "tentativas": [list(t) for t in self.tentativas],
                "numeros": None if self.numeros is None else self.numeros.para_dict()}

    def avisos(self) -> list[Aviso]:
        """O que sai dos números dele (core/cfd/resultado_escoamento.py). Numa conta que chegou ao fim das iterações com a pressão ou a
        tensão ainda andando, antes dos outros: os números são os de uma iteração, e na seguinte eles já são outros."""
        if self.numeros is None:
            return []
        _residuo, limite, janela = self.criterios
        pressao, tensao = (100.0 * self.numeros.variacoes[nome] for nome in (P_ENTRADA, TENSAO))
        assentou = self.fim != ESGOTOU or max(pressao, tensao) <= limite
        return [*([] if assentou else [Aviso("aviso.cfd.nao_assentou", {"janela": janela, "pressao": pressao, "tensao": tensao})]),
                *resultado_escoamento.avisos(self.numeros)]


# ---- escrever -----------------------------------------------------------------------------------------------------
def escrever_registro(pasta: Path, malha: MalhaGravada | None, escoamento: EscoamentoGravado | None = None) -> None:
    corpo = {"programa": PROGRAMA, "formato": FORMATO, "malha": None if malha is None else malha.para_dict(),
             "escoamento": None if escoamento is None else escoamento.para_dict()}
    texto = json.dumps(corpo, ensure_ascii=False, indent=1, allow_nan=False) + "\n"
    # num arquivo ao lado, que toma o lugar do anterior já inteiro: uma queda no meio não deixa a pasta sem registro
    novo = pasta / (REGISTRO + ".new")
    novo.write_bytes(texto.encode("utf-8"))
    disco.insistir(lambda: novo.replace(pasta / REGISTRO), disco.ESPERA)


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
    if malha.em_blocos:
        dicionario.escrever(pasta / REFERENCIA, referencia.dicionario_blocos(malha))


def escrever_a_malha(pasta: Path, malha: MalhaComAvulsas) -> None:
    """A que o gerador de blocos não faz: as faces e os pontos, de uma vez."""
    poliedros.escrever(pasta, malha.poliedros)


def por_os_pontos(pasta: Path, malha: Malha) -> None:
    """Os pontos do desenho de referência, como o gerador os gravou, no lugar deles na malha. ErroFormato ou ValueError
    quando o arquivo não é o do desenho."""
    arquivo = pasta / PONTOS
    ordem = referencia.ordem_dos_pontos(malha, dicionario.ler_vetores(arquivo))
    dicionario.escrever_vetores(arquivo, malha.pontos()[ordem], "vectorField", "constant/polyMesh")


# ---- ler ------------------------------------------------------------------------------------------------------------
def _recusar(constante: str) -> None:
    raise ValueError(constante)                      # NaN e Infinity não são JSON, e este programa não os escreve


def _ler_json(pasta: Path) -> dict[str, Any]:
    try:
        corpo = disco.insistir((pasta / REGISTRO).read_bytes, disco.ESPERA_LEITURA)
        bruto = json.loads(corpo.decode("utf-8"), parse_constant=_recusar)
    except ValueError as erro:                       # o JSON quebrado e o UTF-8 quebrado
        raise ErroRegistro(str(erro)) from None
    if not isinstance(bruto, dict) or bruto.get("programa") != PROGRAMA or bruto.get("formato") != FORMATO:
        raise ErroRegistro("programa")
    return bruto


def ler_registro(pasta: Path) -> MalhaGravada | None:
    """A malha gravada na pasta; None quando a geração não chegou ao fim. FileNotFoundError sem o caso.json, e ErroRegistro
    quando ele não é o deste programa."""
    malha = _ler_json(pasta).get("malha")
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


def ler_escoamento(pasta: Path) -> EscoamentoGravado | None:
    """O escoamento gravado na pasta; None quando não há um. Os erros são os de `ler_registro`."""
    bruto = _ler_json(pasta).get("escoamento")
    if bruto is None:
        return None
    try:
        residuo, variacao, janela = bruto["criterios"]
        numeros = bruto["numeros"]
        lido = EscoamentoGravado(
            _texto(bruto["impressao"]), _texto(bruto["solver"]), _texto(bruto["criada"]), _texto(bruto["fim"]),
            _inteiro(bruto["iteracao"]), (float(residuo), float(variacao), _inteiro(janela)),
            tuple((float(l_jusante), float(refluxo)) for l_jusante, refluxo in bruto["tentativas"]),
            None if numeros is None else resultado_escoamento.de_dict(numeros))
        criada = datetime.fromisoformat(lido.criada)
    except (TypeError, KeyError, ValueError) as erro:
        raise ErroRegistro(f"escoamento: {erro}") from None
    # só um escoamento interrompido não tem números, e a data vai com o fuso
    if lido.fim not in FINS or criada.tzinfo is None or (lido.numeros is None) != (lido.fim == INTERROMPIDO):
        raise ErroRegistro("escoamento")
    return lido


def _texto(valor: Any) -> str:
    if not isinstance(valor, str):
        raise TypeError(str(valor))
    return valor


def _inteiro(valor: Any) -> int:
    if isinstance(valor, bool) or not isinstance(valor, int):
        raise TypeError(str(valor))
    return valor
