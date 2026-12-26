"""Um ícone por tipo de análise (core/analises.py), o mesmo no menu Tools, na barra de ferramentas e na árvore do projeto."""
from __future__ import annotations

from math import cos, pi, sin

from PyQt6.QtGui import QIcon

from core import analises as an
from gui.icones import traco
from gui.icones.traco import COR_AREIA, COR_CERTO, COR_CLARA, COR_EROSAO, COR_ERRO, COR_FACE, COR_MEDIA, COR_PAPEL, Desenho, Pena


def _roda(centro: tuple[float, float], raio: float, de: float, ate: float, passos: int = 12) -> list[tuple[float, float]]:
    """Os pontos de um arco, de `de` a `ate` [graus]."""
    angulos = [(de + (ate - de) * k / passos) * pi / 180.0 for k in range(passos + 1)]
    return [(centro[0] + raio * cos(a), centro[1] - raio * sin(a)) for a in angulos]


def _erosao(p: Pena) -> None:
    """A curva de tubo com a marca da erosão na parede de fora."""
    centro = (0.10, 0.90)
    p.poligono([*_roda(centro, 0.76, 90.0, 0.0), *_roda(centro, 0.38, 0.0, 90.0)], COR_CLARA)
    p.linha(*_roda(centro, 0.76, 68.0, 26.0), cor=COR_EROSAO, fator=2.8)
    for x in (0.20, 0.36):
        p.circulo(x, 0.34, 0.045, COR_AREIA, COR_AREIA, 0.5)


def _choke(p: Pena) -> None:
    """A válvula: dois cones, a haste e o volante."""
    p.poligono([(0.08, 0.42), (0.50, 0.65), (0.08, 0.88)], COR_CLARA)
    p.poligono([(0.92, 0.42), (0.50, 0.65), (0.92, 0.88)], COR_MEDIA)
    p.linha((0.50, 0.65), (0.50, 0.22), fator=1.6)
    p.linha((0.28, 0.18), (0.72, 0.18), cor=COR_FACE, fator=2.6)


def _rota(p: Pena) -> None:
    """A linha em trechos, com os nós."""
    nos = ((0.12, 0.84), (0.12, 0.46), (0.56, 0.46), (0.56, 0.16), (0.88, 0.16))
    p.linha(*nos, cor=COR_FACE, fator=2.8)
    for x, y in nos:
        p.circulo(x, y, 0.085, COR_PAPEL)


def _riser(p: Pena) -> None:
    """A unidade em cima, o fundo embaixo e a catenária entre os dois."""
    p.linha((0.06, 0.88), (0.94, 0.88), cor=COR_AREIA, fator=2.0)
    curva = [(0.24 + 0.62 * s, 0.80 - 0.52 * (1.0 - s) ** 2.6) for s in (k / 14.0 for k in range(15))]
    p.linha(*curva, cor=COR_FACE, fator=2.6)
    p.poligono([(0.06, 0.12), (0.46, 0.12), (0.38, 0.28), (0.14, 0.28)], COR_CLARA)


def _ensaio(p: Pena) -> None:
    """Os pontos medidos e a reta ajustada."""
    p.linha((0.14, 0.10), (0.14, 0.86), (0.90, 0.86))
    p.linha((0.22, 0.76), (0.84, 0.20), cor=COR_FACE, fator=1.8)
    for x, y in ((0.32, 0.58), (0.50, 0.57), (0.66, 0.30)):
        p.circulo(x, y, 0.065, COR_EROSAO, COR_EROSAO, 0.5)


def _sonda(p: Pena) -> None:
    """O tubo com a haste que entra pela parede de cima."""
    p.caixa(0.06, 0.36, 0.88, 0.50, fundo=COR_CLARA)
    p.caixa(0.42, 0.08, 0.16, 0.56, fundo=COR_FACE)
    for x, y in ((0.16, 0.50), (0.26, 0.66), (0.14, 0.74)):
        p.circulo(x, y, 0.045, COR_AREIA, COR_AREIA, 0.5)


def _gestao(p: Pena) -> None:
    """O monte de areia e o visto."""
    p.poligono([(0.06, 0.86), (0.40, 0.36), (0.74, 0.86)], COR_AREIA)
    p.linha((0.50, 0.30), (0.64, 0.44), (0.92, 0.12), cor=COR_CERTO, fator=2.8)


def _diagnostico(p: Pena) -> None:
    """A lupa sobre a guarnição furada de um choke."""
    p.caixa(0.08, 0.12, 0.46, 0.66, fundo=COR_CLARA)
    for y in (0.28, 0.46, 0.64):
        p.circulo(0.22, y, 0.045, COR_FACE, COR_FACE, 0.5)
    p.linha((0.74, 0.74), (0.90, 0.90), cor=COR_ERRO, fator=3.0)
    p.circulo(0.58, 0.58, 0.23, COR_PAPEL, COR_ERRO, 1.8)


def _cfd(p: Pena) -> None:
    """A malha com as cores de um campo."""
    cores = ("#2c7bb6", "#5ab4c8", "#a6d96a", "#fdc25e", "#e0533a")
    passo = 0.80 / 3.0
    for i in range(3):
        for k in range(3):
            p.caixa(0.10 + k * passo, 0.10 + i * passo, passo, passo, fundo=cores[k + 2 - i], fator=0.9)


_DESENHOS: dict[str, Desenho] = {
    an.TIPO_EROSAO: _erosao, an.TIPO_CHOKE: _choke, an.TIPO_ROTA: _rota, an.TIPO_RISER: _riser, an.TIPO_ENSAIO: _ensaio,
    an.TIPO_SONDA_INVERSA: _sonda, an.TIPO_GESTAO: _gestao, an.TIPO_DIAGNOSTICO: _diagnostico, an.TIPO_CFD: _cfd,
}
TIPOS = tuple(_DESENHOS)


def icone(tipo: str) -> QIcon:
    """O do tipo; um tipo que esta versão não conhece fica sem ícone."""
    return traco.fazer(_DESENHOS[tipo]) if tipo in _DESENHOS else QIcon()
