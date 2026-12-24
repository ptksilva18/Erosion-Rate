"""O QUE A EROSÃO GRAVA na pasta do caso (core/cfd/caso_disco.py), numa pasta só dela, e como o programa a lê de volta.

    erosao/erosao.json         o registro: de que escoamento e de que areia ela é, como acabou, os números, e o estudo de malha
    erosao/choques<k>.npz      os choques da rodada k (core/cfd/impactos.py)
    erosao/mapa.npz            a erosão de cada face da parede (core/cfd/resultado_areia.py)
    erosao/trajetorias.npz     os caminhos de algumas partículas (core/cfd/trajetorias.py)
    areia/                     o que os processos da conta leem e escrevem (execucao/levar_graos.py): só enquanto os grãos correm

DE QUEM É. A impressão digital dos choques diz as entradas; a data e a iteração do escoamento gravado dizem que são os campos que estão no
disco: um escoamento que andou mais umas iterações é outro, mesmo com as mesmas entradas. A impressão da medida diz o material e o disco.

O registro escreve-se no começo, a cada rodada feita e no fim: enquanto a conta não acaba ele diz INTERROMPIDO, com as rodadas que já valem.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from core import disco
from core.cfd import estudo_malha, resultado_areia
from core.cfd.caso_disco import INTERROMPIDO, PAROU, EscoamentoGravado, ErroRegistro
from core.cfd.estudo_malha import EstudoMalha
from core.cfd.pontos_erosao import inteiro, numero
from core.cfd.resultado_areia import NumerosDaErosao
from core.cfd.tempo_disco import TempoGravado

PASTA, PASTA_DA_CONTA = "erosao", "areia"
REGISTRO = "erosao.json"
MAPA, TRAJETORIAS = "mapa.npz", "trajetorias.npz"
FORMATO = 1

ASSENTOU = "assentou"                # o pico assentou (core/cfd/estudo_particulas.py)
ESGOTOU = "esgotou"                  # fez todas as rodadas sem ele assentar
FINS = (ASSENTOU, ESGOTOU, PAROU, INTERROMPIDO)


@dataclass(frozen=True)
class ErosaoGravada:
    escoamento: tuple[str, int]      # (a data, a iteração) do escoamento gravado em que as partículas andaram
    impressao: str                   # a dos choques (core/cfd/lancamento.impressao)
    medida: str                      # a da medida (core/cfd/resultado_areia.impressao)
    solver: str                      # o que calculou o escoamento
    criada: str
    fim: str                         # um de FINS
    rodadas: int                     # as que estão no disco
    lancadas: int                    # as partículas delas
    dentro: int                      # as que não tinham saído
    erro_pct: float                  # o erro com que o pico foi julgado
    numeros: NumerosDaErosao | None  # None em INTERROMPIDO
    estudo: EstudoMalha | None = None

    def para_dict(self) -> dict[str, Any]:
        campos = {c: getattr(self, c) for c in ("impressao", "medida", "solver", "criada", "fim", "rodadas", "lancadas", "dentro", "erro_pct")}
        return {"escoamento": list(self.escoamento), **campos, "numeros": None if self.numeros is None else self.numeros.para_dict(),
                "estudo_malha": None if self.estudo is None else self.estudo.para_dict()}


def do_escoamento(gravado: EscoamentoGravado, no_tempo: TempoGravado | None = None) -> tuple[str, int]:
    """`no_tempo`: o que as partículas levam no lugar do permanente, e então o número do último quadro no lugar da iteração."""
    return (gravado.criada, gravado.iteracao) if no_tempo is None else (no_tempo.criada, no_tempo.ultimo)


def choques(caso: Path, rodada: int) -> Path:
    """O arquivo da rodada, contada de 1."""
    return caso / PASTA / f"choques{rodada}.npz"


def escrever(caso: Path, gravada: ErosaoGravada) -> None:
    texto = json.dumps({"formato": FORMATO, **gravada.para_dict()}, ensure_ascii=False, indent=1, allow_nan=False) + "\n"
    pasta = caso / PASTA
    pasta.mkdir(exist_ok=True)
    novo = pasta / (REGISTRO + ".new")                       # como o registro do caso: uma queda no meio não deixa meio arquivo
    novo.write_bytes(texto.encode("utf-8"))
    disco.insistir(lambda: novo.replace(pasta / REGISTRO), disco.ESPERA)


def ler(caso: Path) -> ErosaoGravada | None:
    """None quando não há uma. OSError ou ErroRegistro quando o registro não se lê."""
    arquivo = caso / PASTA / REGISTRO
    try:
        corpo = disco.insistir(arquivo.read_bytes, disco.ESPERA_LEITURA)
    except FileNotFoundError:
        return None
    try:
        bruto = json.loads(corpo.decode("utf-8"), parse_constant=_recusar)
        if bruto["formato"] != FORMATO:
            raise ValueError("formato")
        criada_em, iteracao = bruto["escoamento"]
        textos = {c: bruto[c] for c in ("impressao", "medida", "solver", "criada", "fim")}
        if not all(isinstance(v, str) for v in (criada_em, *textos.values())) or textos["fim"] not in FINS:
            raise ValueError("textos")
        if datetime.fromisoformat(textos["criada"]).tzinfo is None:
            raise ValueError("criada")
        numeros, estudo = bruto["numeros"], bruto["estudo_malha"]
        if (numeros is None) != (textos["fim"] == INTERROMPIDO):
            raise ValueError("numeros")
        return ErosaoGravada(
            (criada_em, inteiro(iteracao)), **textos, **{c: inteiro(bruto[c]) for c in ("rodadas", "lancadas", "dentro")},
            erro_pct=numero(bruto["erro_pct"]), numeros=None if numeros is None else resultado_areia.de_dict(numeros),
            estudo=None if estudo is None else estudo_malha.de_dict(estudo))
    except (ValueError, TypeError, KeyError) as erro:        # o JSON quebrado e o UTF-8 quebrado são ValueError
        raise ErroRegistro(f"{REGISTRO}: {erro}") from None


def _recusar(constante: str) -> None:
    raise ValueError(constante)
