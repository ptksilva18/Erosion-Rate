"""As peças de um desenho 2D, em METROS, com y para cima e ângulos em radianos medidos a partir de +x no sentido
anti-horário. O domínio calcula as coordenadas; a tela (gui/desenhos/) só converte cada peça num item gráfico.

Os estilos são nomes, não cores (a tela escolhe a cor): «parede» (a superfície interna do tubo), «eixo» (a linha
de centro), «trajetoria» (o caminho de uma partícula), «tangente» (a reta de construção de um ângulo), «erosao» (a
superfície que a norma indica como exposta), «carcaca» (a parede de carcaça intertravada, desenhada como símbolo),
«componente» (um corpo sólido: o cordão de solda, o elemento da sonda, a gaiola do choke).

As cotas levam a CHAVE do texto (idiomas/), o VALOR exato (a tela mostra em repr) e a unidade: só a entrada do
modelo (ou o que sai dela por uma equação da norma) ganha cota; um trecho sem cota é esquemático.
"""
from __future__ import annotations

from dataclasses import dataclass, field

Ponto = tuple[float, float]


@dataclass(frozen=True)
class Linha:
    a: Ponto
    b: Ponto
    estilo: str = "parede"


@dataclass(frozen=True)
class Arco:
    """Do ângulo `inicio` ao `fim` (fim > inicio), anti-horário, em torno de `centro`."""

    centro: Ponto
    raio: float
    inicio: float
    fim: float
    estilo: str = "parede"


@dataclass(frozen=True)
class Circulo:
    centro: Ponto
    raio: float
    estilo: str = "parede"


@dataclass(frozen=True)
class Poligono:
    pontos: tuple[Ponto, ...]
    estilo: str = "componente"


@dataclass(frozen=True)
class Seta:
    """O sentido do escoamento, de `a` para `b`."""

    a: Ponto
    b: Ponto


@dataclass(frozen=True)
class Marca:
    """O ponto de impacto que o modelo considera."""

    ponto: Ponto


@dataclass(frozen=True)
class Cota:
    """Uma cota linear entre `a` e `b`, deslocada `deslocamento` metros para a ESQUERDA de a→b (negativo: direita)."""

    a: Ponto
    b: Ponto
    deslocamento: float
    chave: str
    valor: float
    unidade: str


@dataclass(frozen=True)
class CotaAngulo:
    """Um ângulo entre as direções `inicio` e `fim` (anti-horário) com vértice em `vertice`."""

    vertice: Ponto
    raio: float
    inicio: float
    fim: float
    chave: str
    valor: float
    unidade: str = "°"


@dataclass(frozen=True)
class Tubo:
    """Um trecho de tubo de uma rota (o isométrico), de `a` a `b`: `item` é a posição do componente na lista
    `core.geometria.rota.itens` — a tela o pinta com a cor da perda calculada desse componente."""

    a: Ponto
    b: Ponto
    item: int


@dataclass(frozen=True)
class Junta:
    """Um nó de uma rota: `item` é a posição do componente do nó em `core.geometria.rota.itens` (None = um nó sem
    componente, pintado neutro)."""

    ponto: Ponto
    item: int | None


@dataclass(frozen=True)
class Rotulo:
    """Um texto curto num ponto: a chave do texto (idiomas/) e os campos dele (o número do nó, o nome do eixo)."""

    ponto: Ponto
    chave: str
    campos: tuple[tuple[str, object], ...] = ()


@dataclass(frozen=True)
class ItemLegenda:
    """Um valor do desenho na legenda: a chave do texto, o valor exato, a unidade e a origem (equação/secção)."""

    chave: str
    valor: float
    unidade: str
    origem: str


Peca = Linha | Arco | Circulo | Poligono | Seta | Marca | Cota | CotaAngulo | Tubo | Junta | Rotulo


@dataclass
class Desenho:
    componente: str
    pecas: list[Peca] = field(default_factory=list)
    legenda: list[ItemLegenda] = field(default_factory=list)
    notas: list[str] = field(default_factory=list)   # chaves de texto (ex.: «des.nota.esquematico»)

    def add(self, *pecas: Peca) -> None:
        self.pecas.extend(pecas)

    def anotar(self, chave: str, valor: float, unidade: str, origem: str) -> None:
        self.legenda.append(ItemLegenda(chave, valor, unidade, origem))
