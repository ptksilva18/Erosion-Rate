"""A escala de cores da perda: cada componente da rota pintado pela sua E_L,y, do menor valor da rota (azul) ao
maior (vermelho). A cor é só a leitura rápida: o número exato fica na legenda, em repr, ao lado da própria cor.

A cor de v é a interpolação LINEAR, em RGB, entre as paradas vizinhas, na fração f = (v − mínimo)/(máximo − mínimo);
com todos os valores iguais (f indefinida), todos levam a 1.ª parada — e a legenda mostra que são iguais. Os
canais saem arredondados ao inteiro mais próximo (0–255): é a cor, não o dado.
"""
from __future__ import annotations

# azul → azul claro → amarelo claro → laranja → vermelho (divergente, legível para quem não distingue vermelho e verde)
PARADAS = ((44, 123, 182), (171, 217, 233), (255, 255, 191), (253, 174, 97), (215, 25, 28))


def _hex(rgb: tuple[float, float, float]) -> str:
    return "#" + "".join(f"{round(c):02x}" for c in rgb)


def cor(valor: float, minimo: float, maximo: float) -> str:
    if maximo <= minimo:
        return _hex(PARADAS[0])
    f = min(max((valor - minimo) / (maximo - minimo), 0.0), 1.0)
    posicao = f * (len(PARADAS) - 1)
    i = min(int(posicao), len(PARADAS) - 2)
    resto = posicao - i
    a, b = PARADAS[i], PARADAS[i + 1]
    return _hex(tuple(a[k] + (b[k] - a[k]) * resto for k in range(3)))


def cores(valores: dict[int, float]) -> dict[int, str]:
    """A cor de cada item (a chave) pelo seu valor; vazio sem valores."""
    if not valores:
        return {}
    minimo, maximo = min(valores.values()), max(valores.values())
    return {item: cor(v, minimo, maximo) for item, v in valores.items()}
