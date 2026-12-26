"""As peças de um desenho 2D, em METROS, com y para cima e ângulos em radianos medidos a partir de +x no sentido
anti-horário. O domínio calcula as coordenadas; a tela (gui/desenhos/) só converte cada peça num item gráfico.

Os estilos são nomes, não cores (a tela escolhe a cor): «parede» (a superfície interna do tubo), «eixo» (a linha
de centro), «trajetoria» (o caminho de uma partícula), «tangente» (a reta de construção de um ângulo), «erosao» (a
superfície que a norma indica como exposta), «carcaca» (a parede de carcaça intertravada, desenhada como símbolo),
«componente» (um corpo sólido: o cordão de solda, o elemento da sonda, a gaiola do choke, um fio do duto flexível),
«fita» (uma fita dele), «corte» (a faixa do que a análise de CFD corta), «malha» (as linhas da malha do CFD). Um `Mapa`
leva os valores de um campo do CFD, e a `EscalaCores` diz que valor é cada cor dele; a tela escolhe as cores.

As cotas levam a CHAVE do texto (idiomas/), o VALOR exato (a tela mostra em repr) e a unidade: só a entrada do
modelo (ou o que sai dela por uma equação da norma) ganha cota; um trecho sem cota é esquemático.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from core.geometria.faixa import Faixa
from core.geometria.suave import Triangulos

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
class Tracado:
    """Muitas linhas quebradas de um estilo só (as da malha do CFD), que a tela desenha de uma vez: uma peça por linha seria
    uma cena com milhares de itens."""

    linhas: tuple[tuple[Ponto, ...], ...]
    estilo: str = "malha"


@dataclass(frozen=True, eq=False)
class Mapa:
    """Um campo do CFD no papel: um quadrilátero por célula, com o valor dela."""

    quadrilateros: np.ndarray            # (Q, 4, 2) [m], os cantos em volta de cada um
    valores: np.ndarray                  # (Q,)
    faixa: Faixa                         # que valor é cada cor
    suave: Triangulos | None = None      # as cores sem degrau de uma célula à outra (core/geometria/suave.py); None: uma cor por célula
    linhas: bool = False                 # se as da malha se desenham por cima das cores

    def extremos(self) -> tuple[float, float]:
        """O menor e o maior valor do que está no papel."""
        valores = self.valores if self.suave is None else self.suave.valores
        return float(valores.min()), float(valores.max())


@dataclass(frozen=True)
class EscalaCores:
    """A faixa de cores de um Mapa, de `a` (o mínimo) a `b` (o máximo), com `espessura` para a direita de a→b, os números embaixo
    dela e a grandeza em cima."""

    a: Ponto
    b: Ponto
    espessura: float
    faixa: Faixa
    chave: str
    unidade: str
    nome: str = ""               # o que o usuário deu à grandeza, no lugar do da `chave`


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
    """Uma cota linear entre `a` e `b`, deslocada `deslocamento` metros para a ESQUERDA de a→b (negativo: direita).

    `ident` (não vazio): a cota pode ser arrastada na tela, e o arranjo (core/geometria/arranjo.py) guarda a distância
    e a posição do texto por esse nome; vazio = uma cota fixa (os desenhos de componente). `encaixe`: o do texto (o de
    `Rotulo`); None: para fora, do lado para onde a cota se deslocou. `texto`: o ponto da linha em que o texto de uma cota fixa se
    prende (None: o meio), para um tubo fino demais para o texto caber dentro dele."""

    a: Ponto
    b: Ponto
    deslocamento: float
    chave: str
    valor: float
    unidade: str
    ident: str = ""
    encaixe: tuple[float, float] | None = None
    texto: Ponto | None = None


@dataclass(frozen=True)
class CotaAngulo:
    """Um ângulo entre as direções `inicio` e `fim` (anti-horário) com vértice em `vertice`. `texto` e `encaixe`: onde o texto se prende e por que
    canto (None: no meio do arco, para fora dele); um texto preso ao vértice fica fora da marca que está nele."""

    vertice: Ponto
    raio: float
    inicio: float
    fim: float
    chave: str
    valor: float
    unidade: str = "°"
    texto: Ponto | None = None
    encaixe: tuple[float, float] | None = None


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
    """Um texto curto num ponto: a chave do texto (idiomas/) e os campos dele (o número do nó, o nome do eixo).
    `ident` (não vazio): o texto pode ser arrastado na tela, preso ao ponto por uma linha de chamada (o arranjo).
    `afastamento` (dx, dy) [m do papel]: o lugar AUTOMÁTICO do texto, longe do ponto (a seção do riser: os nomes das
    camadas fora do círculo, cada um ligado à sua camada pela linha de chamada); (0, 0) = no ponto. O arranjo do
    usuário, quando há, vale no lugar dele.
    `encaixe` (fx, fy), só com `ident`: o ponto do retângulo do texto que fica no lugar dele, em fração da largura (0 = a
    borda esquerda, 1 = a direita) e da altura (0 = a de cima, 1 = a de baixo). O texto tem o tamanho da tela, que o
    domínio não conhece: com o encaixe, um texto posto à esquerda de um tubo não volta por cima dele. Um texto no ponto de
    uma Junta ou de uma Marca fica fora do círculo dela, em qualquer escala (gui/desenhos/cena.py)."""

    ponto: Ponto
    chave: str
    campos: tuple[tuple[str, object], ...] = ()
    ident: str = ""
    afastamento: tuple[float, float] = (0.0, 0.0)
    encaixe: tuple[float, float] = (0.0, 0.0)


@dataclass(frozen=True)
class ItemLegenda:
    """Um valor do desenho na legenda: a chave do texto, o valor exato (uma contagem, inteira), a unidade e a origem
    (equação/secção)."""

    chave: str
    valor: float | int
    unidade: str
    origem: str


Peca = Linha | Arco | Circulo | Poligono | Tracado | Mapa | EscalaCores | Seta | Marca | Cota | CotaAngulo | Tubo | Junta | Rotulo


@dataclass
class Desenho:
    componente: str
    pecas: list[Peca] = field(default_factory=list)
    legenda: list[ItemLegenda] = field(default_factory=list)
    notas: list[str] = field(default_factory=list)   # chaves de texto (ex.: «des.nota.esquematico»)

    def add(self, *pecas: Peca) -> None:
        self.pecas.extend(pecas)

    def anotar(self, chave: str, valor: float | int, unidade: str, origem: str) -> None:
        self.legenda.append(ItemLegenda(chave, valor, unidade, origem))
