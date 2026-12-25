"""O QUE AS CAMADAS DIZEM JUNTAS: a medida de cada uma, de dentro para fora, e os AVISOS do que não bate. Nada disto muda a conta da erosão.

    recusada      os dados de uma camada que core/geometria/camadas/medidas.py recusa: a camada desenha-se só com a espessura
    sentidos      duas armaduras de tração seguidas enroladas para o mesmo lado. Elas vão cruzadas, para a tração não torcer o duto (a Tabela 1 da
                  especificação, core/geometria/secao_flexivel.py)
    tira          a espessura da tira da carcaça diferente da que a análise de erosão tem, que é a da erosão tolerável
    fitas         a espessura da camada fora da que as fitas dela dão, entre uma fita em cada ply e as voltas empilhadas
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

from core.dnv.avisos import Aviso, ErroEntrada
from core.geometria.camadas import medidas
from core.geometria.camadas.dados import Fitas, Tira
from core.geometria.camadas.medidas import Medida
from core.geometria.camadas.tira import RENTE

if TYPE_CHECKING:                       # o riser importa este pacote: a importação de volta seria circular
    from core.geometria.riser import Camada


@dataclass(frozen=True)
class Medidas:
    camadas: tuple[Medida, ...]         # de dentro para fora
    recusas: tuple[tuple[int, ErroEntrada], ...]      # (o número da camada, de 1, o motivo)


def medir(d: float, camadas: Sequence[Camada]) -> Medidas:
    """`d`: o menor diâmetro interno da carcaça [m]. Uma camada recusada fica sem os dados dela."""
    feitas, recusas, dentro = [], [], d * 1.0e3
    for numero, camada in enumerate(camadas, start=1):
        try:
            feita = medidas.medir(camada.dados, dentro, camada.espessura_mm, numero)
        except ErroEntrada as erro:
            feita = Medida(dentro, camada.espessura_mm, None)
            recusas.append((numero, erro))
        feitas.append(feita)
        dentro = feita.fora
    return Medidas(tuple(feitas), tuple(recusas))


def conferir(d: float, camadas: Sequence[Camada], t_tira: float | None) -> list[Aviso]:
    """`t_tira`: a espessura da tira na análise de erosão de base [mm]; None quando ela não a tem."""
    juntas = medir(d, camadas)
    avisos = [Aviso("aviso.camada.recusada", {"camada": numero, "erro": erro}) for numero, erro in juntas.recusas]
    anterior: tuple[int, str] | None = None
    for numero, (camada, medida) in enumerate(zip(camadas, juntas.camadas), start=1):
        if camada.tipo == "armadura_tracao":
            sentido = medida.helices[0].sentido if medida.helices else None
            if sentido is not None and anterior is not None and anterior[1] == sentido:
                avisos.append(Aviso("aviso.camada.mesmo_sentido", {"dentro": anterior[0], "fora": numero}))
            anterior = (numero, sentido) if sentido is not None else None
        if isinstance(medida.dados, Tira) and None not in (medida.dados.espessura, t_tira) and medida.dados.espessura != t_tira:
            avisos.append(Aviso("aviso.camada.tira_base", {"camada": numero, "tira": medida.dados.espessura, "base": t_tira}))
        if isinstance(medida.dados, Fitas) and medida.helices:
            uma = medida.dados.espessura * len(medida.helices)
            maior = medidas.espessura_das_fitas(medida.dados, medida.helices)[1]
            if not uma * (1.0 - RENTE) <= medida.espessura <= maior * (1.0 + RENTE):
                avisos.append(Aviso("aviso.camada.espessura_fitas", {"camada": numero, "espessura": medida.espessura, "minimo": uma, "maximo": maior}))
    return avisos
