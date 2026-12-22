"""O RELATÓRIO DO VERIFICADOR DA MALHA do solver, lido, e o que faz o programa recusar a malha.

O verificador escreve um texto; dele saem as contagens, as medidas e as frases «***» do que ele reprovou. A malha serve quando
    - ele a aprova («Mesh OK.»);
    - a não ortogonalidade máxima não passa de 70°: entre 70° e 90° ele só conta as faces, e reprova a partir de 90°;
    - a razão de aspecto não passa de 1000 e a distorção não passa de 4, os limites com que ele mesmo reprova;
    - as células, os pontos, as faces de cada parede e o volume são os que o programa previu: outros são os de outra malha. O
      volume dos dois lados sai igual a menos de 2e-11 dele (19 malhas, medido); a folga é FOLGA_VOLUME.
Os três limites são os do próprio verificador (`primitiveMesh`: nonOrthThreshold, aspectThreshold e skewThreshold).

Uma malha reprovada pode vir sem uma das medidas (com um volume negativo ele não escreve o volume total); uma aprovada tem
todas. Um relatório que parou no meio (sem a frase final) ou a que falta o que devia ter é recusado: ErroRelatorio.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from typing import Any

from core.dnv.avisos import ErroEntrada

NAO_ORTOGONAL_MAXIMO = 70.0      # [°]
ASPECTO_MAXIMO = 1000.0
DISTORCAO_MAXIMA = 4.0
FOLGA_VOLUME = 1.0e-9            # [-]

_NUMERO = r"([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)"
# a medida → como ele a escreve, aprovada ou reprovada («Max aspect ratio = 25 OK.» e «Max aspect ratio: 1073, number…»)
_MEDIDAS = {
    "nao_ortogonal_maxima": rf"non-orthogonality Max:\s*{_NUMERO}",
    "nao_ortogonal_media": rf"non-orthogonality Max:.*?average:\s*{_NUMERO}",
    "distorcao": rf"Max skewness = {_NUMERO}",
    "aspecto": rf"Max aspect ratio(?: =|:) {_NUMERO}",
    "volume_minimo": rf"Min volume = {_NUMERO}\. ",
    "volume_total": rf"Total volume = {_NUMERO}\. ",
}
_CONTAGENS = {"pontos": "points", "celulas": "cells", "hexaedros": "hexahedra"}


class ErroRelatorio(ValueError):
    """O texto não é um relatório inteiro do verificador: o que falta nele."""


@dataclass(frozen=True)
class Qualidade:
    aprovada: bool                        # a frase final do verificador
    pontos: int
    celulas: int
    hexaedros: int
    paredes: dict[str, int]               # as faces de cada região do contorno
    nao_ortogonal_maxima: float | None    # [°]; None só numa malha reprovada, como as outras medidas
    nao_ortogonal_media: float | None
    distorcao: float | None
    aspecto: float | None
    volume_minimo: float | None           # [m³]
    volume_total: float | None
    reprovas: tuple[str, ...]             # as frases «***», como ele as escreveu

    def para_dict(self) -> dict[str, Any]:
        return {**asdict(self), "reprovas": list(self.reprovas)}

    @classmethod
    def de_dict(cls, bruto: Any) -> Qualidade:
        """O que `para_dict` gravou; ErroRelatorio quando não é isso."""
        if not isinstance(bruto, dict) or set(bruto) != set(cls.__dataclass_fields__):
            raise ErroRelatorio("campos")
        paredes, reprovas = bruto["paredes"], bruto["reprovas"]
        certo = (isinstance(bruto["aprovada"], bool) and all(type(bruto[c]) is int for c in _CONTAGENS)
                 and all(type(bruto[c]) in (int, float) or bruto[c] is None and not bruto["aprovada"] for c in _MEDIDAS)
                 and isinstance(paredes, dict) and all(type(n) is int for n in paredes.values())
                 and isinstance(reprovas, list) and all(isinstance(r, str) for r in reprovas))
        if not certo:
            raise ErroRelatorio("campos")
        return cls(**{**bruto, "paredes": dict(paredes), "reprovas": tuple(reprovas)})


def ler(texto: str) -> Qualidade:
    """O relatório de uma malha só, gravada em «constant»."""
    final = re.findall(r"(?m)^(Mesh OK\.|Failed \d+ mesh checks\.)\s*$", texto)
    if len(final) != 1:
        raise ErroRelatorio("a frase final")
    aprovada = final[0] == "Mesh OK."
    lidos: dict[str, Any] = {}
    for campo, rotulo in _CONTAGENS.items():
        achado = re.search(rf"(?m)^\s*{rotulo}:\s+(\d+)\s*$", texto)
        if achado is None:
            raise ErroRelatorio(rotulo)
        lidos[campo] = int(achado.group(1))
    for campo, expressao in _MEDIDAS.items():
        achado = re.search(expressao, texto)
        if achado is None and aprovada:
            raise ErroRelatorio(campo)
        lidos[campo] = None if achado is None else float(achado.group(1))
    tabela = re.search(r"(?s)Checking patch topology[^\n]*\n[^\n]*\n(.*?)\n\s*\n", texto)
    paredes = {} if tabela is None else {
        nome: int(faces) for nome, faces in re.findall(r"(?m)^\s*(\w+)\s+(\d+)\s+\d+\s+\S", tabela.group(1))}
    if not paredes:
        raise ErroRelatorio("as paredes")
    reprovas = tuple(linha.strip(" *") for linha in texto.splitlines() if linha.lstrip().startswith("***"))
    return Qualidade(aprovada=aprovada, paredes=paredes, reprovas=reprovas, **lidos)


def conferir(q: Qualidade, *, celulas: int, pontos: int, paredes: dict[str, int], volume: float) -> None:
    """ErroEntrada com o motivo de a malha não servir (o docstring do módulo); `celulas`, `pontos`, `paredes` e `volume`: o
    que o programa previu."""
    if (q.celulas, q.pontos, q.paredes) != (celulas, pontos, paredes):
        raise ErroEntrada("erro.cfd.malha_outra", celulas=q.celulas, previstas=celulas)
    if not q.aprovada:
        raise ErroEntrada("erro.cfd.malha_reprovada", motivo="; ".join(q.reprovas))
    if not abs(q.volume_total - volume) <= FOLGA_VOLUME * volume:
        raise ErroEntrada("erro.cfd.malha_volume", valor=q.volume_total, previsto=volume)
    if not q.nao_ortogonal_maxima <= NAO_ORTOGONAL_MAXIMO:
        raise ErroEntrada("erro.cfd.malha_nao_ortogonal", valor=q.nao_ortogonal_maxima, maximo=NAO_ORTOGONAL_MAXIMO)
    if not q.aspecto <= ASPECTO_MAXIMO:
        raise ErroEntrada("erro.cfd.malha_aspecto", valor=q.aspecto, maximo=ASPECTO_MAXIMO)
    if not q.distorcao <= DISTORCAO_MAXIMA:
        raise ErroEntrada("erro.cfd.malha_distorcao", valor=q.distorcao, maximo=DISTORCAO_MAXIMA)
