"""Os ícones das ações: o arquivo, a edição, as ferramentas do CFD, a ajuda e a gravidade das mensagens."""
from __future__ import annotations

from math import cos, pi, sin

from PyQt6.QtGui import QIcon

from gui.icones import traco
from gui.icones.traco import COR_AVISO, COR_CERTO, COR_CLARA, COR_ERRO, COR_FACE, COR_MEDIA, COR_PAPEL, Desenho, Pena

NOVO, ABRIR, SALVAR, SALVAR_COMO, EXEMPLO, SAIR = "novo", "abrir", "salvar", "salvar_como", "exemplo", "sair"
EDITAR, RECALCULAR, DUPLICAR, RENOMEAR, APAGAR = "editar", "recalcular", "duplicar", "renomear", "apagar"
AMBIENTE, EQUACOES = "ambiente", "equacoes"
MANUAL_USUARIO, MANUAL_TECNICO, SOBRE = "manual_usuario", "manual_tecnico", "sobre"
PROJETO, INFO, AVISO, ERRO, CERTO = "projeto", "info", "aviso", "erro", "certo"


def _folha(p: Pena, x: float = 0.22, y: float = 0.10, largura: float = 0.56, altura: float = 0.80) -> None:
    dobra = 0.20
    p.poligono([(x, y), (x + largura - dobra, y), (x + largura, y + dobra), (x + largura, y + altura), (x, y + altura)], COR_PAPEL)
    p.poligono([(x + largura - dobra, y), (x + largura - dobra, y + dobra), (x + largura, y + dobra)], COR_MEDIA)


def _novo(p: Pena) -> None:
    _folha(p)
    p.linha((0.50, 0.44), (0.50, 0.76), cor=COR_FACE, fator=2.0)
    p.linha((0.34, 0.60), (0.66, 0.60), cor=COR_FACE, fator=2.0)


def _pasta(p: Pena) -> None:
    p.poligono([(0.10, 0.22), (0.38, 0.22), (0.46, 0.32), (0.82, 0.32), (0.82, 0.80), (0.10, 0.80)], COR_MEDIA)
    p.poligono([(0.24, 0.46), (0.94, 0.46), (0.82, 0.80), (0.10, 0.80)], COR_CLARA)


def _exemplo(p: Pena) -> None:
    """A pasta com um tubo em curva: um projeto já feito."""
    _pasta(p)
    p.linha((0.34, 0.70), (0.52, 0.70), cor=COR_FACE, fator=2.0)
    p.arco(0.52, 0.58, 0.12, 270.0, 90.0, cor=COR_FACE, fator=2.0)


def _disquete(p: Pena) -> None:
    p.poligono([(0.14, 0.14), (0.74, 0.14), (0.86, 0.26), (0.86, 0.86), (0.14, 0.86)], COR_FACE)
    p.caixa(0.30, 0.14, 0.38, 0.24, fundo=COR_CLARA, fator=0.7)
    p.caixa(0.26, 0.52, 0.48, 0.34, fundo=COR_PAPEL, fator=0.7)


def _lapis(p: Pena, x: float, y: float, tamanho: float) -> None:
    """Um lápis inclinado a 45°, com a ponta em (x, y) embaixo, à esquerda."""
    g, c = 0.16 * tamanho, tamanho                     # a meia largura do corpo e o comprimento, na diagonal
    p.poligono([(x, y), (x + 0.10 * c, y - 0.38 * c), (x + 0.62 * c, y - 0.90 * c), (x + 0.90 * c, y - 0.62 * c), (x + 0.38 * c, y - 0.10 * c)],
               COR_AVISO)
    p.poligono([(x, y), (x + g * 0.35, y - g * 1.3), (x + g * 1.3, y - g * 0.35)], p.linha_padrao, fator=0.5)


def _salvar_como(p: Pena) -> None:
    _disquete(p)
    _lapis(p, 0.46, 0.96, 0.54)


def _editar(p: Pena) -> None:
    """As entradas: uma folha com linhas e o lápis."""
    _folha(p, 0.10, 0.10, 0.56, 0.80)
    for y in (0.44, 0.58, 0.72):
        p.linha((0.20, y), (0.44, y), cor=COR_FACE)
    _lapis(p, 0.42, 0.84, 0.56)


def _recalcular(p: Pena) -> None:
    """As duas setas em roda."""
    for comeco, lado in ((25.0, 1.0), (205.0, -1.0)):
        p.arco(0.50, 0.50, 0.32, comeco, 130.0, cor=COR_FACE, fator=2.2)
        angulo = comeco * pi / 180.0
        x, y = 0.50 + 0.32 * cos(angulo), 0.50 - 0.32 * sin(angulo)
        p.poligono([(x + 0.02 * lado, y + 0.17 * lado), (x - 0.18 * lado, y - 0.02 * lado), (x + 0.17 * lado, y - 0.07 * lado)], COR_FACE, COR_FACE, 0.5)


def _duplicar(p: Pena) -> None:
    p.caixa(0.12, 0.12, 0.50, 0.58, 0.04, COR_MEDIA)
    p.caixa(0.36, 0.30, 0.50, 0.58, 0.04, COR_PAPEL)
    for y in (0.46, 0.59, 0.72):
        p.linha((0.47, y), (0.75, y), cor=COR_FACE)


def _renomear(p: Pena) -> None:
    """Uma caixa de texto com o cursor."""
    p.caixa(0.08, 0.32, 0.84, 0.36, 0.05, COR_PAPEL)
    p.linha((0.18, 0.50), (0.44, 0.50), cor=COR_FACE, fator=2.0)
    p.linha((0.60, 0.16), (0.60, 0.84))
    p.linha((0.50, 0.16), (0.70, 0.16))
    p.linha((0.50, 0.84), (0.70, 0.84))


def _apagar(p: Pena) -> None:
    p.poligono([(0.24, 0.32), (0.76, 0.32), (0.70, 0.90), (0.30, 0.90)], COR_CLARA)
    p.linha((0.14, 0.27), (0.86, 0.27), cor=COR_ERRO, fator=2.0)
    p.linha((0.40, 0.25), (0.40, 0.13), (0.60, 0.13), (0.60, 0.25), cor=COR_ERRO, fator=1.4)
    for x in (0.42, 0.58):
        p.linha((x, 0.44), (x, 0.78))


def _sair(p: Pena) -> None:
    p.poligono([(0.14, 0.12), (0.56, 0.12), (0.56, 0.88), (0.14, 0.88)], COR_CLARA)
    p.linha((0.40, 0.50), (0.88, 0.50), cor=COR_FACE, fator=2.0)
    p.linha((0.72, 0.34), (0.88, 0.50), (0.72, 0.66), cor=COR_FACE, fator=2.0)


def _engrenagem(p: Pena) -> None:
    dentes, pontos = 8, []
    for k in range(dentes):
        for desvio, raio in ((-0.30, 0.30), (-0.19, 0.42), (0.19, 0.42), (0.30, 0.30)):
            angulo = 2.0 * pi * (k + desvio) / dentes
            pontos.append((0.50 + raio * cos(angulo), 0.50 + raio * sin(angulo)))
    p.poligono(pontos, COR_MEDIA)
    p.circulo(0.50, 0.50, 0.13, COR_PAPEL)


def _equacoes(p: Pena) -> None:
    """A função f(x)."""
    p.linha((0.44, 0.17), (0.36, 0.14), (0.29, 0.22), (0.21, 0.80), (0.14, 0.87), (0.07, 0.83), cor=COR_FACE, fator=1.8)
    p.linha((0.13, 0.42), (0.40, 0.42), cor=COR_FACE, fator=1.8)
    p.linha((0.56, 0.48), (0.78, 0.82), fator=1.6)
    p.linha((0.78, 0.48), (0.56, 0.82), fator=1.6)
    p.arco(0.70, 0.65, 0.27, 125.0, 110.0)
    p.arco(0.64, 0.65, 0.27, -55.0, 110.0)


def _livro(p: Pena, capa: str) -> None:
    p.caixa(0.18, 0.10, 0.64, 0.80, 0.05, capa)
    p.linha((0.30, 0.10), (0.30, 0.90))


def _manual_usuario(p: Pena) -> None:
    _livro(p, COR_CLARA)
    for y, x in ((0.30, 0.70), (0.44, 0.70), (0.58, 0.60)):
        p.linha((0.41, y), (x, y), cor=COR_FACE, fator=1.4)


def _manual_tecnico(p: Pena) -> None:
    """O livro com um gráfico."""
    _livro(p, COR_MEDIA)
    p.linha((0.41, 0.26), (0.41, 0.70), (0.73, 0.70))
    p.linha((0.45, 0.64), (0.55, 0.58), (0.63, 0.46), (0.71, 0.28), cor=COR_ERRO, fator=1.6)


def _info(p: Pena) -> None:
    p.circulo(0.50, 0.50, 0.40, COR_FACE, COR_FACE)
    p.circulo(0.50, 0.29, 0.055, COR_PAPEL, COR_PAPEL, 0.5)
    p.linha((0.50, 0.46), (0.50, 0.72), cor=COR_PAPEL, fator=2.2)


def _aviso(p: Pena) -> None:
    p.poligono([(0.50, 0.12), (0.92, 0.86), (0.08, 0.86)], COR_AVISO, "#8a5a00")
    p.linha((0.50, 0.38), (0.50, 0.60), cor=traco.COR_LINHA, fator=2.0)
    p.circulo(0.50, 0.74, 0.045, traco.COR_LINHA, traco.COR_LINHA, 0.5)


def _erro(p: Pena) -> None:
    p.circulo(0.50, 0.50, 0.40, COR_ERRO, COR_ERRO)
    p.linha((0.35, 0.35), (0.65, 0.65), cor=COR_PAPEL, fator=2.2)
    p.linha((0.65, 0.35), (0.35, 0.65), cor=COR_PAPEL, fator=2.2)


def _certo(p: Pena) -> None:
    p.linha((0.16, 0.54), (0.40, 0.78), (0.86, 0.24), cor=COR_CERTO, fator=3.0)


_DESENHOS: dict[str, Desenho] = {
    NOVO: _novo, ABRIR: _pasta, SALVAR: _disquete, SALVAR_COMO: _salvar_como, EXEMPLO: _exemplo, SAIR: _sair,
    EDITAR: _editar, RECALCULAR: _recalcular, DUPLICAR: _duplicar, RENOMEAR: _renomear, APAGAR: _apagar,
    AMBIENTE: _engrenagem, EQUACOES: _equacoes,
    MANUAL_USUARIO: _manual_usuario, MANUAL_TECNICO: _manual_tecnico, SOBRE: _info,
    PROJETO: _pasta, INFO: _info, AVISO: _aviso, ERRO: _erro, CERTO: _certo,
}
NOMES = tuple(_DESENHOS)


def icone(nome: str) -> QIcon:
    return traco.fazer(_DESENHOS[nome])
