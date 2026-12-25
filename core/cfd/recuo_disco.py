"""O QUE A CONTA DA PAREDE QUE RECUA GRAVA na pasta do caso da análise, numa pasta só dela, e como o programa a lê de volta.

    recuo/recuo.json           o registro: de que análise e de que erosão ela é, como acabou, as etapas e a história do lugar mais fundo
    recuo/etapa<k>.npz         da etapa k, contada de 1:
        taxa        a velocidade com que cada face da parede recuou nela [m/ano]
        fundo       a profundidade de cada face no fim dela [m]
        falta       o que dessa profundidade a malha não mostra (core/cfd/recuo.py) [m]
        na_parede   quanto cada ponto da parede saiu do lugar de projeto até ali (core/cfd/deformacao.Beira) [m]
        malha       quanto cada ponto da malha saiu, quando outra etapa começou dali; senão, vazio [m]

Os deslocamentos guardam-se porque refazê-los noutro computador podia mudar o último algarismo, e uma malha com um ponto noutro lugar é outra malha: o
escoamento já simulado nela deixaria de valer. Continuar uma conta parada lê-os daqui.

DE QUEM É. A impressão digital diz as entradas (core/cfd/recuo.impressao); a data e o número de rodadas da erosão da análise dizem que é a que está no
disco: a primeira etapa é ela.
"""
from __future__ import annotations

import json
import zipfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

from core import disco
from core.cfd import recuo
from core.cfd.caso_disco import INTERROMPIDO, PAROU, ErroRegistro
from core.cfd.dicionario import ErroFormato
from core.cfd.pontos_erosao import inteiro, numero
from core.cfd.recuo import ATRAVESSOU, HORIZONTE, LIMITE, MALHA, PERFUROU, RECUSAS, Etapa, Historia, Lugar
from core.dnv.avisos import ErroEntrada

PASTA = "recuo"
REGISTRO = "recuo.json"
FORMATO = 1
FINS = (HORIZONTE, PERFUROU, ATRAVESSOU, LIMITE, MALHA, PAROU, INTERROMPIDO)


@dataclass(frozen=True)
class RecuoGravado:
    impressao: str                   # a de core/cfd/recuo.impressao
    erosao: tuple[str, int]          # (a data, as rodadas) da erosão da análise, a da primeira etapa
    solver: str
    criada: str
    fim: str                         # um de FINS
    etapas: tuple[Etapa, ...]
    historia: Historia | None        # None sem etapa nenhuma
    vida_sem_recuo: float | None = None      # a de core/cfd/recuo.ParedeDeProjeto.vida_sem_recuo com a taxa da primeira [anos]
    furo: Lugar | None = None        # onde o metal acabou, em PERFUROU e ATRAVESSOU; o valor é a profundidade ali [m]
    motivo: ErroEntrada | None = None        # o de MALHA

    @property
    def tempo(self) -> float:
        """Até onde a conta chegou [anos]."""
        return self.etapas[-1].fim if self.etapas else 0.0

    def para_dict(self) -> dict[str, Any]:
        return {"impressao": self.impressao, "erosao": list(self.erosao), "solver": self.solver, "criada": self.criada, "fim": self.fim,
                "etapas": [e.para_dict() for e in self.etapas], "historia": None if self.historia is None else self.historia.para_dict(),
                "vida_sem_recuo": self.vida_sem_recuo,
                "furo": None if self.furo is None else self.furo.para_dict(),
                "motivo": None if self.motivo is None else {"chave": self.motivo.chave, "params": self.motivo.params}}


@dataclass(frozen=True)
class CamposDaEtapa:
    taxa: np.ndarray
    fundo: np.ndarray
    falta: np.ndarray
    na_parede: np.ndarray
    malha: np.ndarray


def arquivo(caso: Path, etapa: int) -> Path:
    """O da etapa, contada de 1."""
    return caso / PASTA / f"etapa{etapa}.npz"


def escrever(caso: Path, gravado: RecuoGravado) -> None:
    texto = json.dumps({"formato": FORMATO, **gravado.para_dict()}, ensure_ascii=False, indent=1, allow_nan=False) + "\n"
    pasta = caso / PASTA
    pasta.mkdir(exist_ok=True)
    novo = pasta / (REGISTRO + ".new")                       # como o registro do caso: uma queda no meio não deixa meio arquivo
    novo.write_bytes(texto.encode("utf-8"))
    disco.insistir(lambda: novo.replace(pasta / REGISTRO), disco.ESPERA)


def ler(caso: Path) -> RecuoGravado | None:
    """None quando não há um. OSError ou ErroRegistro quando o registro não se lê."""
    try:
        corpo = disco.insistir((caso / PASTA / REGISTRO).read_bytes, disco.ESPERA_LEITURA)
    except FileNotFoundError:
        return None
    try:
        bruto = json.loads(corpo.decode("utf-8"), parse_constant=_recusar)
        if bruto["formato"] != FORMATO:
            raise ValueError("formato")
        criada_em, rodadas = bruto["erosao"]
        textos = {c: bruto[c] for c in ("impressao", "solver", "criada", "fim")}
        if not all(isinstance(v, str) for v in (criada_em, *textos.values())) or textos["fim"] not in FINS:
            raise ValueError("textos")
        if datetime.fromisoformat(textos["criada"]).tzinfo is None:
            raise ValueError("criada")
        etapas, historia, motivo, furo = tuple(recuo.etapa_de(e) for e in bruto["etapas"]), bruto["historia"], bruto["motivo"], bruto["furo"]
        if (historia is None) == bool(etapas) or (motivo is not None) != (textos["fim"] == MALHA):
            raise ValueError("etapas")
        if (furo is not None) != (textos["fim"] in (PERFUROU, ATRAVESSOU)):
            raise ValueError("furo")
        historia = None if historia is None else recuo.historia_de(historia)
        if historia is not None and len(historia.taxa) != len(etapas):
            raise ValueError("historia")
        return RecuoGravado(erosao=(criada_em, inteiro(rodadas)), etapas=etapas, historia=historia, **textos,
                            vida_sem_recuo=None if bruto["vida_sem_recuo"] is None else numero(bruto["vida_sem_recuo"]),
                            furo=None if furo is None else recuo.lugar_de(furo), motivo=_motivo(motivo))
    except (ValueError, TypeError, KeyError, AttributeError) as erro:        # o JSON quebrado e o UTF-8 quebrado são ValueError
        raise ErroRegistro(f"{REGISTRO}: {erro}") from None


def _motivo(bruto: Any) -> ErroEntrada | None:
    if bruto is None:
        return None
    campos = {c: v if isinstance(v, (str, int)) else numero(v) for c, v in bruto["params"].items()}
    if set(campos) != set(RECUSAS[bruto["chave"]]):
        raise ValueError("motivo")
    return ErroEntrada(bruto["chave"], **campos)


def _recusar(constante: str) -> None:
    raise ValueError(constante)


# ---- os campos de cada etapa ------------------------------------------------------------------------------------------------------------------------
def gravar_campos(caso: Path, etapa: int, campos: CamposDaEtapa) -> None:
    destino = arquivo(caso, etapa)
    destino.parent.mkdir(exist_ok=True)
    novo = destino.with_name(destino.name + ".new")
    with novo.open("wb") as saida:
        np.savez(saida, **{c: getattr(campos, c) for c in CamposDaEtapa.__dataclass_fields__})
    disco.insistir(lambda: novo.replace(destino), disco.ESPERA)


def ler_campos(caso: Path, etapa: int, faces: int, com_malha: bool = False) -> CamposDaEtapa:
    """`faces`: quantas a parede tem; `com_malha`: ler também o deslocamento da malha, que é grande; sem isso ele vem vazio. OSError ou ErroFormato
    quando o arquivo não está lá, não se lê ou é de outra malha."""
    qual = arquivo(caso, etapa)
    try:
        with np.load(qual, allow_pickle=False) as lido:
            campos = CamposDaEtapa(*(lido[c] if c != "malha" or com_malha else np.zeros((0, 3)) for c in CamposDaEtapa.__dataclass_fields__))
    except (KeyError, ValueError, EOFError, zipfile.BadZipFile) as erro:
        raise ErroFormato(f"{qual.name}: {erro}") from None
    if any(getattr(campos, c).shape != (faces,) for c in ("taxa", "fundo", "falta")) or campos.na_parede.ndim != 2:
        raise ErroFormato(f"{qual.name}: outra malha")
    return campos
