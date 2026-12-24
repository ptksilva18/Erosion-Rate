"""OS MONITORES do escoamento: o que o solver mede a cada iteração e grava num arquivo de texto, e a leitura desses arquivos
enquanto ele roda.

    resíduos            o de cada equação, no começo de cada iteração
    faixa da velocidade o menor e o maior valor de cada componente dela no domínio (o peso dos resíduos, core/cfd/convergencia.py)
    pressão na entrada  a média na área [m²/s²]: a pressão do solver é dividida pela densidade, e a da saída é zero
    tensão no alvo      a média, na área da parede-alvo, do módulo da tensão na parede dividido pela densidade [m²/s²]
    vazão na entrada    a soma nas faces dela [m³/s]
    vazão na saída      a mesma soma, e a dos módulos: Σ|q| − Σq é duas vezes o que volta por ela, o REFLUXO

Cada um é um arquivo em postProcessing/<nome>/<iteração em que a corrida começou>/. Uma corrida retomada grava noutra pasta, e as
linhas da anterior depois da retomada (o que ela fez e não gravou) não valem, nem antes de a nova escrever a primeira dela.

NUMA CONTA NO TEMPO (core/cfd/numerica_no_tempo.py) os arquivos são os mesmos, com o instante, em segundos, no lugar da iteração.
"""
from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

from core.cfd.contorno import PRESSAO, VELOCIDADE
from core.cfd.malha_bloco import ENTRADA, PAREDE_ALVO, SAIDA

PASTA = "postProcessing"
RESIDUOS, FAIXA, P_ENTRADA, TENSAO, VAZAO_ENTRADA, VAZAO, VAZAO_ABS = LIDOS = (
    "residuals", "velocityRange", "inletPressure", "targetShear", "inletFlow", "outletFlow", "outletFlowAbs")
Y_MAIS, TENSAO_PAREDE, MODULO_TENSAO = "yPlus", "wallShearStress", "wallShearStressMag"    # os campos que o solver grava
CONVERGIU, PARAR = "CONVERGED", "STOP"      # os arquivos que mandam o solver acabar (execucao/simular.py)
CAMPOS, UTILIDADES = "(fieldFunctionObjects)", "(utilityFunctionObjects)"     # as bibliotecas do solver


# ---- o que se pede ao solver ----------------------------------------------------------------------------------------
def _na_regiao(regiao: str, campo: str, operacao: str) -> dict[str, Any]:
    return {"type": "surfaceFieldValue", "libs": CAMPOS, "writeControl": "timeStep", "writeInterval": 1, "writeFields": False,
            "log": False, "regionType": "patch", "name": regiao, "operation": operacao, "fields": f"({campo})"}


def funcoes(equacoes: Iterable[str]) -> dict[str, Any]:
    """O subdicionário «functions» do controle. `equacoes`: os campos resolvidos."""
    a_cada = {"executeControl": "timeStep", "executeInterval": 1, "writeControl": "writeTime", "log": False}
    return {
        RESIDUOS: {"type": "solverInfo", "libs": UTILIDADES, "fields": f"({' '.join(equacoes)})", "writeControl": "timeStep",
                   "writeInterval": 1, "writeResidualFields": False, "log": False},
        FAIXA: {"type": "fieldMinMax", "libs": CAMPOS, "mode": "component", "location": False, "fields": f"({VELOCIDADE})",
                "writeControl": "timeStep", "writeInterval": 1, "log": False},
        P_ENTRADA: _na_regiao(ENTRADA, PRESSAO, "areaAverage"),
        TENSAO_PAREDE: {"type": "wallShearStress", "libs": CAMPOS, **a_cada},
        MODULO_TENSAO: {"type": "mag", "libs": CAMPOS, "field": TENSAO_PAREDE, "result": MODULO_TENSAO, **a_cada},
        TENSAO: _na_regiao(PAREDE_ALVO, MODULO_TENSAO, "areaAverage"),
        VAZAO_ENTRADA: _na_regiao(ENTRADA, "phi", "sum"),
        VAZAO: _na_regiao(SAIDA, "phi", "sum"),
        VAZAO_ABS: _na_regiao(SAIDA, "phi", "sumMag"),
        Y_MAIS: {"type": "yPlus", "libs": CAMPOS, "executeControl": "writeTime", "writeControl": "writeTime", "log": False},
        # um arquivo com esse nome na pasta do caso: acabar já (a iteração que convergiu está gravada), ou gravar e acabar
        "stopWhenConverged": {"type": "abort", "libs": UTILIDADES, "file": f'"<case>/{CONVERGIU}"', "action": "noWriteNow"},
        "stopNow": {"type": "abort", "libs": UTILIDADES, "file": f'"<case>/{PARAR}"', "action": "writeNow"}}


# ---- a leitura ----------------------------------------------------------------------------------------------------------
_INSTANTE = re.compile(r"[0-9]+(\.[0-9]+)?(e[+-]?[0-9]+)?")


def instante(nome: str) -> float | None:
    """O instante de que uma pasta do solver tem o nome [s]; None quando ela não é de um."""
    return float(nome) if _INSTANTE.fullmatch(nome) else None


@dataclass(frozen=True)
class Historico:
    """Uma linha por iteração, da primeira à última que todos os arquivos têm."""

    iteracao: np.ndarray                   # ou o instante [s], numa conta no tempo
    residuos: dict[str, np.ndarray]        # Ux, Uy, Uz, p, k, omega → o resíduo inicial
    velocidade: np.ndarray                 # (n, 3): o maior módulo de cada componente no domínio [m/s]
    p_entrada: np.ndarray                  # [m²/s²]
    tensao: np.ndarray                     # [m²/s²]
    vazao_entrada: np.ndarray              # [m³/s]
    vazao: np.ndarray                      # a da saída [m³/s]
    refluxo: np.ndarray                    # o que volta pela saída, em partes da vazão da entrada [-]

    def __len__(self) -> int:
        return len(self.iteracao)

    def ate(self, iteracao: int) -> Historico:
        """O histórico até `iteracao`, com ela."""
        n = int(np.searchsorted(self.iteracao, iteracao, side="right"))
        return Historico(self.iteracao[:n], {nome: r[:n] for nome, r in self.residuos.items()}, self.velocidade[:n],
                         self.p_entrada[:n], self.tensao[:n], self.vazao_entrada[:n], self.vazao[:n], self.refluxo[:n])


@dataclass
class _Arquivo:
    lido: int = 0                                                  # quantos bytes já se leram
    cabecalho: list[str] = field(default_factory=list)
    linhas: dict[float, list[str]] = field(default_factory=dict)   # iteração ou instante → as colunas


class Leitura:
    """Os arquivos dos monitores de um caso; cada chamada de `ler` lê só o que eles ganharam. `desde`: a iteração de onde a corrida que
    se acompanha parte; `numero`: int quando a primeira coluna é a iteração, e float quando é o instante."""

    def __init__(self, caso: Path, desde: float = 0, numero: type[int] | type[float] = int) -> None:
        self.caso, self.desde, self.numero = caso, desde, numero
        self._arquivos: dict[Path, _Arquivo] = {}

    def ler(self) -> Historico:
        tabelas = [self._tabela(nome) for nome in LIDOS]
        comuns = sorted(set.intersection(*(set(linhas) for _cabecalho, linhas in tabelas)))
        valores = {nome: (cab, [linhas[i] for i in comuns]) for nome, (cab, linhas) in zip(LIDOS, tabelas)}
        cabecalho, linhas = valores[RESIDUOS]
        colunas = {nome[:-len("_initial")]: j for j, nome in enumerate(cabecalho) if nome.endswith("_initial")}
        residuos = {nome: np.array([float(linha[j]) for linha in linhas]) for nome, j in colunas.items()}
        faixas = np.array([[float(x.strip("()")) for x in linha[1:]] for linha in valores[FAIXA][1]]).reshape(-1, 2, 3)
        p, tensao, entra, sai, modulos = (np.array([float(linha[1]) for linha in valores[nome][1]])
                                          for nome in (P_ENTRADA, TENSAO, VAZAO_ENTRADA, VAZAO, VAZAO_ABS))
        return Historico(np.array(comuns, dtype=np.int64 if self.numero is int else float), residuos, np.abs(faixas).max(axis=1), p, tensao, -entra, sai,
                         (modulos - sai) / 2.0 / -entra)

    def _tabela(self, nome: str) -> tuple[list[str], dict[float, list[str]]]:
        """O cabeçalho e as linhas que valem, das pastas de todas as corridas."""
        pastas = sorted((p for p in (self.caso / PASTA / nome).glob("*") if self._e_numero(p.name)), key=lambda p: self.numero(p.name))
        cabecalho: list[str] = []
        linhas: dict[float, list[str]] = {}
        for pasta in pastas:
            comeco = self.numero(pasta.name)
            linhas = {i: colunas for i, colunas in linhas.items() if i <= comeco}
            for caminho in sorted(pasta.glob("*.dat")):
                arquivo = self._ler_arquivo(caminho)
                cabecalho = arquivo.cabecalho or cabecalho
                linhas.update(arquivo.linhas)
            if comeco < self.desde:
                linhas = {i: colunas for i, colunas in linhas.items() if i <= self.desde}
        return cabecalho, linhas

    def _e_numero(self, nome: str) -> bool:
        return nome.isdigit() if self.numero is int else instante(nome) is not None

    def _ler_arquivo(self, caminho: Path) -> _Arquivo:
        arquivo = self._arquivos.setdefault(caminho, _Arquivo())
        with caminho.open("rb") as aberto:
            aberto.seek(arquivo.lido)
            novo = aberto.read()
        novo = novo[:novo.rfind(b"\n") + 1]                       # a linha que ainda está sendo escrita fica para a próxima
        arquivo.lido += len(novo)
        for linha in novo.decode("ascii", "replace").splitlines():
            if linha.startswith("#"):
                arquivo.cabecalho = linha.lstrip("# ").split()
                continue
            colunas = linha.split()
            if colunas:
                arquivo.linhas[self.numero(colunas[0])] = colunas
        return arquivo
