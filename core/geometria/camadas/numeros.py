"""O QUE SE DIZ DE CADA CAMADA MEDIDA (core/geometria/camadas/medidas.py), na janela dela, na legenda do corte e nas propriedades: pares de chave e
valor, na ordem da tela. Uma camada a que faltam dados diz só o que já se pode calcular."""
from __future__ import annotations

from dataclasses import dataclass

from core.geometria.camadas import medidas
from core.geometria.camadas.dados import RETANGULAR, Fios, Fitas, Perfis, Tira
from core.geometria.camadas.medidas import Medida

MILIMETRO, GRAU, PARTE = "mm", "°", "%"
CHAVES = ("angulo", "avanco", "abertura", "preenchimento", "trespasse", "sobreposicao", "fibras", "espessura_media", "espessura_maior", "profundidade", "reto",
          "alma", "folga_encostada", "braco", "sobra")


@dataclass(frozen=True)
class Numero:
    chave: str                         # uma de CHAVES
    valor: float
    unidade: str
    ply: int | None = None             # o de que ply é, de 1; None quando é da camada


def _da_tira(m: Medida) -> list[Numero]:
    saida = []
    if m.perfil is not None:
        p = m.perfil
        saida += [Numero("profundidade", p.profundidade, MILIMETRO), Numero("reto", p.reto, MILIMETRO), Numero("alma", p.alma, MILIMETRO),
                  Numero("folga_encostada", p.folga_encostada, MILIMETRO)]
    if m.escondido is not None:
        saida += [Numero("braco", m.escondido.braco, MILIMETRO), Numero("sobra", m.escondido.sobra, MILIMETRO)]
    return saida


def numeros(m: Medida) -> list[Numero]:
    saida: list[Numero] = []
    for i, h in enumerate(m.helices, start=1):
        ply = i if isinstance(m.dados, Fitas) else None
        saida += [Numero("angulo", h.angulo, GRAU, ply), Numero("avanco", h.avanco, MILIMETRO, ply)]
        if isinstance(m.dados, Fitas):
            saida.append(Numero("sobreposicao", -h.abertura, MILIMETRO, ply))
            saida += [Numero("fibras", angulo, GRAU, ply) for angulo in medidas.fibras(m.dados, h)]
        elif isinstance(m.dados, Fios) or (isinstance(m.dados, Perfis) and m.dados.perfil == RETANGULAR):
            saida += [Numero("abertura", h.abertura, MILIMETRO), Numero("preenchimento", 100.0 * h.preenchimento, PARTE)]
        elif isinstance(m.dados, Perfis):
            saida.append(Numero("trespasse", m.dados.folga - h.abertura, MILIMETRO))
    if isinstance(m.dados, Fitas) and m.helices:
        media, maior = medidas.espessura_das_fitas(m.dados, m.helices)
        saida += [Numero("espessura_media", media, MILIMETRO), Numero("espessura_maior", maior, MILIMETRO)]
    return saida + (_da_tira(m) if isinstance(m.dados, Tira) else [])
