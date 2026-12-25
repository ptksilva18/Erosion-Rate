"""OS PONTOS QUENTES DA EROSÃO CALCULADA: onde a parede perde mais, com o que faz de cada um um ponto de verdade ou um acaso.

Um ponto quente é uma face da parede cuja erosão no disco (core/cfd/disco_erosao.py) é a maior de todas a até SEPARACAO_D diâmetros dela.
Ficam até MAXIMO deles, do maior para o menor, e só os que têm pelo menos PARTE_MINIMA do primeiro.

DE CADA UM, as perguntas da referência de cálculo (C.10):
  erro         é grande o bastante para valer, ou é um acaso? O desvio padrão da erosão dele, em partes dela
  maior        são choques isolados? A parte da erosão que veio de uma partícula só, a que mais tirou
  angulo       é impacto direto ou areia que raspa? O ângulo médio e
  velocidade   a velocidade média dos choques, pesados pelo que cada um tirou
  primeiros    a parte da erosão das partículas que ainda não tinham batido na parede-alvo. O resto vem de ricochetes, e depende das duas
               restituições (core/cfd/caso_areia.py) tanto quanto do modelo da erosão
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np

from core.cfd import disco_erosao
from core.cfd.disco_erosao import Grade, NoDisco
from core.cfd.impactos import Impactos
from core.cfd.superficie import Superficie

MAXIMO = 5
SEPARACAO_D = 0.5
PARTE_MINIMA = 0.1


@dataclass(frozen=True)
class PontoErosao:
    e_lm: float                          # [m/kg]
    erro: float                          # um desvio padrão, em partes de e_lm
    choques: int
    s: float                             # contado da entrada do domínio [m]
    volta: float                         # o ângulo em volta do tubo (core/cfd/superficie.py) [°]
    lugar: tuple[float, float, float]    # [m]
    no_alvo: bool                        # se está na parede-alvo
    na_perna_cega: bool
    angulo: float                        # [°]
    velocidade: float                    # [m/s]
    primeiros: float
    maior: float
    parte: str | None = None             # a da parede-alvo em que ele está, quando ela tem partes com nome (core/cfd/superficie.Superficie.por_parte)

    def para_dict(self) -> dict[str, Any]:
        tudo = asdict(self)
        if self.parte is None:
            del tudo["parte"]                                     # como no registro de antes de haver partes
        return tudo


def achar(superficie: Superficie, medida: NoDisco, separacao: float) -> list[int]:
    """As linhas de `medida` que são pontos quentes, da maior erosão para a menor. No empate vale a primeira."""
    e = medida.erosao
    if not len(e) or not e.max() > 0.0:
        return []
    quais = np.flatnonzero(e >= PARTE_MINIMA * e.max())
    centros = superficie.centros[medida.faces[quais]]
    grade, melhor = Grade(centros, separacao), np.ones(len(quais), dtype=bool)
    for a in range(0, len(quais), disco_erosao.BLOCO):
        i, j, _distancia = grade.perto(centros[a:a + disco_erosao.BLOCO])
        i = i + a
        perde = (e[quais[j]] > e[quais[i]]) | ((e[quais[j]] == e[quais[i]]) & (j < i))
        melhor[i[perde]] = False
    achados = quais[melhor]
    return achados[np.argsort(-e[achados], kind="stable")][:MAXIMO].tolist()


def descrever(superficie: Superficie, medida: NoDisco, area: np.ndarray, raio: float, linha: int, i: Impactos, w: np.ndarray, repetido: np.ndarray,
              lancadas: int) -> PontoErosao:
    """`area`: a do disco de cada linha de `medida`; `w`: o que cada choque tirou (core/cfd/erosao_impacto.py); `repetido`: os choques de partículas que já tinham batido no alvo."""
    face = int(medida.faces[linha])
    centro = superficie.centros[face]
    no_disco = np.flatnonzero(np.linalg.norm(i.posicao - centro, axis=1) <= raio)
    w = w[no_disco]
    total = float(w.sum())
    _quem, de_quem = np.unique(i.particula[no_disco], return_inverse=True)
    s, volta = superficie.lugares
    return PontoErosao(
        e_lm=float(medida.erosao[linha]), erro=disco_erosao.desvio(i.particula[no_disco], w, lancadas) / total, choques=len(no_disco),
        s=float(s[face]), volta=math.degrees(float(volta[face])), lugar=tuple(map(float, centro)), no_alvo=bool(superficie.no_alvo[face]),
        na_perna_cega=bool(superficie.na_perna_cega[face]), angulo=math.degrees(float((i.angulo[no_disco] * w).sum() / total)),
        velocidade=float((i.velocidade[no_disco] * w).sum() / total), primeiros=float(w[~repetido[no_disco]].sum() / total),
        maior=float(np.bincount(de_quem, w).max() / total), parte=next((nome for nome, dela in superficie.por_parte.items() if dela[face]), None))


def de_dict(bruto: Any) -> PontoErosao:
    """O caminho de volta do registro; ValueError, TypeError ou KeyError quando ele não está inteiro."""
    lido = dict(bruto)
    x, y, z = (numero(v) for v in lido.pop("lugar"))
    marcas = {nome: lido.pop(nome) for nome in ("no_alvo", "na_perna_cega")}
    parte = lido.pop("parte", None)
    if not all(isinstance(v, bool) for v in marcas.values()) or not isinstance(parte, (str, type(None))):
        raise ValueError("ponto")
    return PontoErosao(choques=inteiro(lido.pop("choques")), lugar=(x, y, z), parte=parte, **marcas, **{nome: numero(v) for nome, v in lido.items()})


def numero(valor: Any) -> float:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ValueError(str(valor))
    return float(valor)


def inteiro(valor: Any) -> int:
    if isinstance(valor, bool) or not isinstance(valor, int):
        raise ValueError(str(valor))
    return valor
