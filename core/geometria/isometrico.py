"""O ISOMÉTRICO da rota: a projeção padrão de tubulação, com os eixos horizontais a 30° da horizontal do papel.

A projeção (o plano da janela principal, secção «Rota e isométrico»), com x para o leste, y para o norte e z para
cima (core/geometria/rota.py):
    x′ = (x − y)·cos 30°        y′ = z + (x + y)·sin 30°
    cos 30° = √3/2 (math.sqrt é corretamente arredondada; a divisão por 2 é exata)   sin 30° = 1/2 (exato)
O leste vai para a direita e para cima, o norte para a esquerda e para cima, o «para cima» fica vertical. As
distâncias no papel NÃO são as verdadeiras (é uma projeção): toda cota leva o comprimento VERDADEIRO do trecho em
3D (core.geometria.rota.comprimento). Um trecho paralelo a (1, 1, −1) projeta-se num ponto (uma propriedade da
projeção isométrica, não um erro): a cota dele ainda diz o comprimento verdadeiro.

O desenho sai como peças do domínio (core/geometria/primitivas.py), sem Qt: `Tubo` (o trecho, com a posição do
componente na lista `rota.itens`, para a tela o pintar pela perda calculada), `Junta` (o nó), `Rotulo` (o número do
nó — o 1.º marcado como a ENTRADA e o último como a SAÍDA — e os eixos), `Cota` (o comprimento) e `Seta` (o sentido
do escoamento: saindo da entrada e chegando à saída). Os textos e as cotas levam um `ident` (`ident_no`,
`ident_cota`, «eixo:x|y|z»): a tela os deixa arrastar e o arranjo da análise (core/geometria/arranjo.py) guarda onde
ficaram. Os tamanhos que não são dado (o afastamento das cotas, o tamanho dos eixos e das setas) são frações da
extensão do desenho: esquemáticos.
"""
from __future__ import annotations

import math

from core.geometria.lado_livre import direcao, encaixe, esquerda, lado_livre
from core.geometria.primitivas import Cota, Desenho, Junta, Linha, Rotulo, Seta, Tubo
from core.geometria.rota import NO, TRECHO, Ponto3, Rota, comprimentos, itens

COS_30 = math.sqrt(3.0) / 2.0
SIN_30 = 0.5
FRACAO_COTA = 0.04     # o afastamento das cotas, em fração da extensão do desenho
FRACAO_EIXOS = 0.15    # o comprimento dos eixos de referência, idem (0.10 encavalava os rótulos na captura)
FRACAO_SETA = 0.25     # a seta que sai da entrada, em fração do 1.º trecho projetado
SETA_SAIDA = (0.70, 0.95)  # a seta que chega à saída, de/até, em fração do último trecho (a ponta fica fora do nó)
EIXOS_PROJETADOS = (("des.rota.eixo_x", (COS_30, SIN_30)), ("des.rota.eixo_y", (-COS_30, SIN_30)),
                    ("des.rota.eixo_z", (0.0, 1.0)))


def ident_no(numero: int) -> str:
    """O nome do texto do nó `numero` no arranjo (core/geometria/arranjo.py)."""
    return f"no:{numero}"


def ident_cota(de: int, ate: int) -> str:
    """O nome da cota do trecho `de`–`ate` no arranjo."""
    return f"cota:{de}-{ate}"


def _em(a: tuple[float, float], b: tuple[float, float], fracao: float) -> tuple[float, float]:
    """O ponto a + fracao·(b − a)."""
    return (a[0] + fracao * (b[0] - a[0]), a[1] + fracao * (b[1] - a[1]))


def projetar(p: Ponto3) -> tuple[float, float]:
    """(x, y, z) [m] → (x′, y′) [m] no papel."""
    x, y, z = p
    return ((x - y) * COS_30, z + (x + y) * SIN_30)


def extensao(pontos: list[tuple[float, float]], reserva: float) -> float:
    """A diagonal da caixa dos pontos projetados; `reserva` (> 0) quando todos caem no mesmo ponto."""
    xs = [p[0] for p in pontos]
    ys = [p[1] for p in pontos]
    diagonal = math.hypot(max(xs) - min(xs), max(ys) - min(ys))
    return diagonal if diagonal > 0.0 else reserva


def desenhar(rota: Rota) -> Desenho:
    des = Desenho("rota")
    papel = [projetar(no.ponto) for no in rota.nos]
    trechos = comprimentos(rota)
    escala = extensao(papel, max(trechos))
    lista = itens(rota)
    indice_trecho = {item.inicio: i for i, item in enumerate(lista) if item.tipo == TRECHO}
    indice_no = {item.inicio: i for i, item in enumerate(lista) if item.tipo == NO}
    for numero in range(1, len(papel)):
        a, b = papel[numero - 1], papel[numero]
        des.add(Tubo(a, b, indice_trecho[numero]),
                Cota(a, b, FRACAO_COTA * escala, "des.cota.l", trechos[numero - 1], "m",
                     ident=ident_cota(numero, numero + 1)))
    ultimo = len(papel)
    for numero, p in enumerate(papel, start=1):
        chave = "des.rota.no_entrada" if numero == 1 else "des.rota.no_saida" if numero == ultimo else "des.rota.no"
        vizinhos = [papel[k - 1] for k in (numero - 1, numero + 1) if 1 <= k <= ultimo]
        # os tubos que saem do nó e, para o lado das cotas (a esquerda do sentido do escoamento), as chamadas delas
        sentidos = [direcao(a, b) for a, b in zip(papel[max(numero - 2, 0):numero + 1], papel[max(numero - 1, 1):numero + 1])]
        lado = lado_livre([*(direcao(p, v) for v in vizinhos), *(esquerda(s) for s in sentidos if s is not None)])
        des.add(Junta(p, indice_no.get(numero)),
                Rotulo(p, chave, (("n", numero),), ident=ident_no(numero), encaixe=encaixe(lado)))
    # o sentido do escoamento: a seta que sai da ENTRADA (o nó 1) e a que chega à SAÍDA (o último nó)
    a, b = papel[0], papel[1]
    des.add(Seta(_em(a, b, 0.0), _em(a, b, FRACAO_SETA)))
    a, b = papel[-2], papel[-1]
    des.add(Seta(_em(a, b, SETA_SAIDA[0]), _em(a, b, SETA_SAIDA[1])))
    # os eixos de referência à esquerda e abaixo do desenho
    xs = [p[0] for p in papel]
    ys = [p[1] for p in papel]
    origem = (min(xs) - 2.0 * FRACAO_EIXOS * escala, min(ys) - FRACAO_EIXOS * escala)
    for chave, (ux, uy) in EIXOS_PROJETADOS:
        ponta = (origem[0] + FRACAO_EIXOS * escala * ux, origem[1] + FRACAO_EIXOS * escala * uy)
        des.add(Linha(origem, ponta, "eixo"), Rotulo(ponta, chave, ident="eixo:" + chave.rsplit("_", 1)[1], encaixe=encaixe((ux, uy))))
    des.anotar("des.leg.rota.comprimento", math.fsum(trechos), "m", "geometria")
    des.notas.append("des.nota.rota_iso")
    if any(no.componente == "curva" for no in rota.nos):
        des.notas.append("des.nota.rota_deflexao")
    des.notas.append("des.nota.rota_um_estado")
    return des
