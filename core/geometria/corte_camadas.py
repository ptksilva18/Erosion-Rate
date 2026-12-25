"""O CORTE AO LONGO DO DUTO FLEXÍVEL: a parede dele, do furo para fora, cortada por um plano que passa pelo eixo. Em metros, com o escoamento da
esquerda para a direita e o furo embaixo; o eixo do duto fica D/2 abaixo da face de dentro, fora do papel.

Os fios, os perfis, as fitas e a tira da carcaça saem na forma, no ângulo e no passo deles (core/geometria/camadas/secoes.py); uma capa em subcamadas,
com a linha entre elas. Uma camada a que faltam dados é só a faixa da espessura dela. O comprimento à vista é do desenho: PASSOS passos da carcaça ou
RAZAO vezes a espessura da parede, o que for maior.
"""
from __future__ import annotations

import math
from collections.abc import Sequence

from core.geometria.camadas import conferencia, secoes
from core.geometria.camadas.dados import Extrudada, Fitas, Tira
from core.geometria.camadas.medidas import Medida
from core.geometria.primitivas import Cota, Desenho, Linha, Poligono, Rotulo, Seta
from core.geometria.riser import Camada

PASSOS = 4
RAZAO = 2.5
MM = 1.0e-3
CHAMADA = 0.12                     # onde a linha de chamada de um nome toca a camada, em comprimentos do corte, a contar da direita
TEXTOS = 1.06                      # a coluna dos nomes, em comprimentos do corte
SETA = 0.35                        # a do escoamento, em comprimentos do corte
FURO = 0.18                        # quanto do furo aparece, em espessuras da parede


def ident_corte(numero: int) -> str:
    """O nome do texto da camada no arranjo; os da seção são outros, porque os lugares dos dois desenhos são outros."""
    return f"corte:{numero}"


def subcamadas(m: Medida) -> list[float]:
    """Os raios das divisões entre as subcamadas de uma capa [mm]."""
    if not isinstance(m.dados, Extrudada) or m.faltam:
        return []
    return [m.dentro / 2.0 + math.fsum(s.espessura for s in m.dados.subcamadas[:i]) for i in range(1, len(m.dados.subcamadas))]


def estilo(m: Medida) -> str:
    return "fita" if isinstance(m.dados, Fitas) else "componente"


def notas(medidas: Sequence[Medida]) -> list[str]:
    """As dos desenhos que mostram as camadas por dentro."""
    saida = ["des.nota.camadas_formas"] if any(secoes.formas(m) for m in medidas) else []
    saida += ["des.nota.camadas_so_vao"] if any(secoes.so_o_vao(m) and not m.faltam for m in medidas) else []
    return saida + (["des.nota.camadas_so_espessura"] if any(m.dados is None or m.faltam for m in medidas) else [])


def comprimento(medidas: Sequence[Medida]) -> float:
    """[mm]"""
    parede = (medidas[-1].fora - medidas[0].dentro) / 2.0
    dados = medidas[0].dados
    passo = dados.passo if isinstance(dados, Tira) and dados.passo is not None else 0.0
    return max(PASSOS * passo, RAZAO * parede)


def desenhar(d: float, camadas: Sequence[Camada]) -> Desenho:
    """`d`: o menor diâmetro interno da carcaça [m]; `camadas`: pelo menos uma, de dentro para fora."""
    medidas = conferencia.medir(d, camadas).camadas
    des = Desenho("corte_camadas")
    dentro, comp = medidas[0].dentro / 2.0, comprimento(medidas)
    parede = medidas[-1].fora / 2.0 - dentro

    def papel(z: float, raio: float) -> tuple[float, float]:
        return z * MM, (raio - dentro) * MM

    def reta(raio: float, qual: str) -> Linha:
        return Linha(papel(0.0, raio), papel(comp, raio), qual)

    for m in medidas:
        for f in secoes.formas(m):
            des.add(*(Poligono(tuple(papel(z, r) for z, r in p.tolist()), estilo(m)) for p in secoes.no_corte_longitudinal(f, m.dentro, comp)))
        des.add(*(reta(raio, "tangente") for raio in subcamadas(m)))
    # a face de dentro de uma carcaça desenhada não é uma linha: o vão entre as tiras é aberto
    des.add(*(reta(m.dentro / 2.0, "parede") for m in medidas if not (isinstance(m.dados, Tira) and secoes.formas(m))),
            reta(medidas[-1].fora / 2.0, "parede"), *(Linha(papel(z, dentro), papel(z, dentro + parede), "tangente") for z in (0.0, comp)))
    des.add(Seta(papel(0.0, dentro - FURO * parede), papel(SETA * comp, dentro - FURO * parede)))
    n = len(medidas)
    for i, (camada, m) in enumerate(zip(camadas, medidas)):
        ancora = papel(comp * (1.0 - CHAMADA), m.d_medio / 2.0)
        texto = papel(comp * TEXTOS, dentro + parede * ((i + 0.5) / n))
        des.add(Rotulo(ancora, "camada." + camada.tipo, ident=ident_corte(i + 1), afastamento=(texto[0] - ancora[0], texto[1] - ancora[1]), encaixe=(0.0, 0.5)))
    des.add(Cota(papel(0.0, dentro), papel(0.0, dentro + parede), CHAMADA * parede * MM, "des.cota.parede_flexivel", parede, "mm", ident="cota:parede",
                 encaixe=(1.0, 0.5)))
    dados = medidas[0].dados
    if isinstance(dados, Tira) and dados.passo is not None:
        des.add(Cota(papel(0.0, dentro), papel(dados.passo, dentro), -2.0 * FURO * parede * MM, "des.cota.passo_carcaca", dados.passo, "mm",
                     ident="cota:passo"))
    des.anotar("des.leg.riser.d_min", d, "m", "4.11 a)")
    des.anotar("des.leg.riser.d_externo", medidas[-1].fora * MM, "m", "geometria")
    des.notas += ["des.nota.corte_camadas", *notas(medidas)]
    return des
