"""O ESCOAMENTO NO TEMPO NO DISCO: uma pasta só dele dentro da do caso (core/cfd/caso_disco.py), que é também um caso do solver.

    no_tempo/tempo.json        o registro: de que escoamento permanente ele partiu, com que entradas, como acabou e as médias
    no_tempo/constant, system  a malha, a mesma do caso (o mesmo arquivo, onde o disco o permite), e os dicionários da conta no tempo
    no_tempo/0/                os campos de partida: os da última iteração do permanente
    no_tempo/<instante>/       os quadros da janela em que a areia anda
    no_tempo/postProcessing/   os monitores, com o instante no lugar da iteração (core/cfd/monitores.py)

Uma pasta à parte porque, na do caso, o nome de uma pasta de números é uma iteração do permanente; e porque ele continua lá, inteiro.

DE QUEM É. A data e a iteração do permanente dizem de onde a conta partiu. A impressão diz o que muda os campos: o Courant, as voltas e a duração do
quadro. A janela, o erro pedido e a duração máxima só dizem quando ela acaba: com outros, a mesma conta continua de onde parou.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from core import disco
from core.cfd import digital
from core.cfd.caso_disco import INTERROMPIDO, PAROU, ErroRegistro
from core.cfd.caso_tempo import CasoTempo
from core.cfd.energia import Energia
from core.cfd.monitores import instante
from core.cfd.pontos_erosao import inteiro, numero
from core.cfd.resultado_escoamento import REFLUXO_MINIMO
from core.dnv.avisos import Aviso

PASTA, REGISTRO = "no_tempo", "tempo.json"
FORMATO, VERSAO = 1, 1               # VERSAO sobe quando as mesmas entradas passam a dar outros campos
ASSENTOU = "assentou"                # as médias assentaram (core/cfd/assentou_no_tempo.py)
ESGOTOU = "esgotou"                  # chegou ao fim da duração sem elas assentarem
FINS = (ASSENTOU, ESGOTOU, PAROU, INTERROMPIDO)
DESVIO_P = 0.01                      # o quanto da pressão da entrada, e com ela da densidade e da vazão em massa, a média pode ficar longe do caso


@dataclass(frozen=True)
class MediaGravada:
    """A de um monitor depois do começo."""

    media: float                     # nas unidades do solver [m²/s²]
    erro: float                      # um desvio padrão da média, em partes dela
    desvio: float                    # quanto o sinal anda em volta da média: um desvio padrão, em partes dela
    janela: float                    # quanto a média só da janela em que a areia anda fica acima (ou abaixo) da outra, em partes dela


@dataclass(frozen=True)
class NumerosNoTempo:
    ate: float                       # quanto a conta avançou [s]
    comeco: float                    # de onde as médias contam [s]
    queda: MediaGravada              # a da pressão, entre a entrada e a saída
    tensao: MediaGravada             # a da parede do alvo
    refluxo: float                   # a média do que volta pela saída, em partes da vazão
    desvio_p: float | None = None    # a média da pressão da entrada menos a do caso, em partes dela; None num fluido que não se comprime
    cortada: float | None = None     # a parte do tempo em que o solver cortou a pressão em algum lugar (numerica_compressivel.cortada); None: idem, ou não medida
    energia: Energia | None = None   # a pior dos instantes gravados da janela (core/cfd/energia.py); None num registro de antes dela


@dataclass(frozen=True)
class TempoGravado:
    escoamento: tuple[str, int]      # (a data, a iteração) do permanente de onde partiu
    impressao: str
    solver: str
    criada: str
    fim: str                         # um de FINS
    quadro: float                    # a duração de um [s]
    primeiro: int                    # o número do primeiro quadro da janela,
    ultimo: int                      # e o do último; o instante de cada um é o número vezes a duração
    criterios: tuple[float, float, float]   # (o descarte e a janela [D/U], o erro [%]) com que foi julgado
    numeros: NumerosNoTempo | None   # None em INTERROMPIDO

    def para_dict(self) -> dict[str, Any]:
        return {**asdict(self), "escoamento": list(self.escoamento), "criterios": list(self.criterios)}

    def avisos(self) -> list[Aviso]:
        """O que sai dos números dele."""
        n = self.numeros
        if n is None:
            return []
        saida = []
        if n.energia is not None and n.energia.demais:
            saida.append(Aviso("aviso.cfd.tempo_energia", {"vezes": n.energia.vezes, "velocidade": n.energia.velocidade}))
        if self.fim != ASSENTOU:
            saida.append(Aviso("aviso.cfd.tempo_nao_assentou", {"pressao": 100.0 * n.queda.erro, "tensao": 100.0 * n.tensao.erro,
                                                                "maximo": self.criterios[2]}))
        # uma média que ainda não se sabe também se afasta da janela, e disso fala o aviso de cima
        if any(abs(m.janela) > max(m.erro, self.criterios[2] / 100.0) for m in (n.queda, n.tensao)):
            saida.append(Aviso("aviso.cfd.tempo_janela", {"pressao": 100.0 * n.queda.janela, "tensao": 100.0 * n.tensao.janela,
                                                          "maximo": self.criterios[2]}))
        if n.refluxo > REFLUXO_MINIMO:
            saida.append(Aviso("aviso.cfd.tempo_refluxo", {"parte": 100.0 * n.refluxo}))
        if n.desvio_p is not None and abs(n.desvio_p) > DESVIO_P:
            saida.append(Aviso("aviso.cfd.tempo_pressao", {"desvio": 100.0 * n.desvio_p, "maximo": 100.0 * DESVIO_P}))
        if n.cortada:
            saida.append(Aviso("aviso.cfd.tempo_pressao_cortada", {"parte": 100.0 * n.cortada}))
        return saida


def impressao(caso: CasoTempo, quadro: float) -> str:
    tudo = (VERSAO, caso.courant, caso.voltas, quadro)
    return digital.selar(hashlib.sha256(repr(tudo).encode("ascii")).hexdigest(), tudo)


# ---- os quadros --------------------------------------------------------------------------------------------------------------------------------
def quadros(pasta: Path, quadro: float) -> dict[int, Path]:
    """Os gravados em `pasta` (a da conta ou uma dos processos dela), pelo número. O de partida e o que não cai num instante certo não contam."""
    achados = {}
    for p in pasta.iterdir():
        t = instante(p.name) if p.is_dir() else None
        if t:
            n = round(t / quadro)
            if n and abs(t - n * quadro) <= 1.0e-6 * quadro * n:
                achados[n] = p
    return achados


# ---- o registro --------------------------------------------------------------------------------------------------------------------------------
def escrever(pasta: Path, gravado: TempoGravado) -> None:
    texto = json.dumps({"formato": FORMATO, **gravado.para_dict()}, ensure_ascii=False, indent=1, allow_nan=False) + "\n"
    novo = pasta / (REGISTRO + ".new")                       # como o registro do caso: uma queda no meio não deixa meio arquivo
    novo.write_bytes(texto.encode("utf-8"))
    disco.insistir(lambda: novo.replace(pasta / REGISTRO), disco.ESPERA)


def ler(caso: Path) -> TempoGravado | None:
    """O da pasta do caso; None quando não há um. OSError ou ErroRegistro quando o registro não se lê."""
    try:
        corpo = disco.insistir((caso / PASTA / REGISTRO).read_bytes, disco.ESPERA_LEITURA)
    except FileNotFoundError:
        return None
    try:
        bruto = json.loads(corpo.decode("utf-8"), parse_constant=_recusar)
        if bruto["formato"] != FORMATO:
            raise ValueError("formato")
        criada_em, iteracao = bruto["escoamento"]
        textos = {c: bruto[c] for c in ("impressao", "solver", "criada", "fim")}
        if not all(isinstance(v, str) for v in (criada_em, *textos.values())) or textos["fim"] not in FINS:
            raise ValueError("textos")
        if datetime.fromisoformat(textos["criada"]).tzinfo is None:
            raise ValueError("criada")
        numeros = bruto["numeros"]
        if (numeros is None) != (textos["fim"] == INTERROMPIDO):
            raise ValueError("numeros")
        descarte, janela, erro = bruto["criterios"]
        return TempoGravado((criada_em, inteiro(iteracao)), **textos, quadro=numero(bruto["quadro"]),
                            **{c: inteiro(bruto[c]) for c in ("primeiro", "ultimo")}, criterios=(numero(descarte), numero(janela), numero(erro)),
                            numeros=None if numeros is None else _numeros(numeros))
    except (ValueError, TypeError, KeyError) as erro:        # o JSON quebrado e o UTF-8 quebrado são ValueError
        raise ErroRegistro(f"{REGISTRO}: {erro}") from None


def _numeros(bruto: dict[str, Any]) -> NumerosNoTempo:
    medias = {nome: MediaGravada(*(numero(bruto[nome][c]) for c in ("media", "erro", "desvio", "janela"))) for nome in ("queda", "tensao")}
    opcionais = {c: None if bruto.get(c) is None else numero(bruto[c]) for c in ("desvio_p", "cortada")}         # um registro de antes deles não os tem
    dela = bruto.get("energia")
    return NumerosNoTempo(*(numero(bruto[c]) for c in ("ate", "comeco")), **medias, refluxo=numero(bruto["refluxo"]), **opcionais,
                          energia=None if dela is None else Energia(numero(dela["vezes"]), numero(dela["velocidade"])))


def _recusar(constante: str) -> None:
    raise ValueError(constante)
