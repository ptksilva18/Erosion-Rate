"""A COVA EM DOIS CORTES na aba Model: a parede gasta de um instante (core/cfd/parede_no_tempo.py) por cima da de projeto, na mesma escala nas duas
direções. Os dois planos passam pela normal n da parede de projeto no lugar que acaba mais fundo, e n sai do fluido:

    AO_LONGO     o plano de n e do sentido do escoamento t: ele anda para a direita, e n aponta para cima
    ATRAVES      o plano de n e de t × n: é o que vê quem está a montante, com n para cima

ONDE t E n QUASE SE CONFUNDEM (o fundo de uma perna cega, a haste de uma sonda de frente para o escoamento) não há um plano ao longo do escoamento: o
primeiro corte segue então a haste, ou o tubo de saída, ou o de entrada, o primeiro deles que faça com n um ângulo maior que `DE_LADO`.

A LINHA de cada parede é o corte das faces dela, cada uma em dois triângulos, na janela de `JANELA_D` diâmetros para cada lado do meio do tubo. A parede
gasta só se desenha onde ela saiu do lugar. Com a espessura dada, sai também a face de fora da parede de projeto.
"""
from __future__ import annotations

import math

import numpy as np

from core.cfd.parede_no_tempo import ParedeNoTempo
from core.cfd.recuo import MM
from core.geometria.primitivas import Desenho, Ponto, Rotulo, Seta, Tracado

AO_LONGO, ATRAVES = "recuo_ao_longo", "recuo_atraves"
JANELA_D = 1.0
DE_LADO = math.radians(30.0)
SAIU = 1.0e-3                        # a parte da maior profundidade a partir da qual uma face se desenha gasta
SETA_D, ROTULO_D = 0.25, 0.2         # o meio comprimento da seta e a altura do texto acima da parede, em diâmetros


def desenhar(p: ParedeNoTempo, k: int, corte: str) -> Desenho:
    """`corte`: AO_LONGO ou ATRAVES; `k`: o instante, contado do projeto, 0."""
    parede, res = p.projeto.parede, p.projeto.res
    face, d = p.gravado.etapas[-1].mais_fundo.face, res.caso.d
    origem, n = parede.centros[face], parede.normais[face]
    lado, com_o_escoamento = _ao_longo(p, face)
    direita = lado if corte == AO_LONGO else np.cross(lado, n)
    base = np.stack([direita, n], axis=1)                                # no papel, a origem é o lugar mais fundo da parede de projeto
    menor, maior = np.array((-JANELA_D * d, -(JANELA_D + 0.5) * d)), np.array((JANELA_D * d, (JANELA_D - 0.5) * d))

    def linha(cantos: np.ndarray) -> tuple[tuple[Ponto, Ponto], ...]:
        dentro = na_janela(cortar(cantos - origem, np.cross(direita, n)) @ base, menor, maior)
        return tuple((tuple(a), tuple(b)) for a, b in dentro.tolist())

    des, fundo = Desenho("cfd_" + corte), p.fundo(k)
    de_fora = p.parede_de_fora
    if de_fora is not None:
        des.add(Tracado(linha(de_fora.cantos[~p.projeto.cercadas]), "componente"))
    des.add(Tracado(linha(parede.cantos), "parede"))
    if k:
        des.add(Tracado(linha(p.superficie(k).cantos[fundo > SAIU * fundo.max()]), "erosao"))
        des.add(Rotulo((0.0, float(fundo[face])), "des.cfd.fundo_ali", (("valor", float(fundo[face]) / MM),), ident=f"{corte}:fundo",
                       afastamento=(0.0, ROTULO_D * d), encaixe=(0.5, 1.0)))
    if corte == AO_LONGO and com_o_escoamento:
        des.add(Seta((-SETA_D * d, -0.5 * d), (SETA_D * d, -0.5 * d)))
    _legenda(des, p, k, float(fundo[face]), float(fundo.max()))
    des.notas.append("des.nota." + des.componente if com_o_escoamento else "des.nota.cfd_recuo_de_frente")
    if k:
        des.notas.append("des.nota.cfd_recuo_onde")
    if de_fora is not None:
        des.notas.append("des.nota.cfd_recuo_de_fora")
    return des


def _legenda(des: Desenho, p: ParedeNoTempo, k: int, ali: float, maior: float) -> None:
    des.anotar("des.leg.cfd.recuo_tempo", p.tempos[k], "ano", "erosao")
    des.anotar("des.leg.cfd.recuo_ali", ali / MM, "mm", "erosao")
    des.anotar("des.leg.cfd.recuo_maior", maior / MM, "mm", "erosao")
    if p.projeto.caso.espessura is not None:
        des.anotar("des.leg.cfd.recuo_espessura", p.projeto.caso.espessura, "mm", "corte")
    des.anotar("des.leg.d", p.projeto.res.caso.d, "m", "base")


def _ao_longo(p: ParedeNoTempo, face: int) -> tuple[np.ndarray, bool]:
    """(a direção do primeiro corte, perpendicular à normal da face; se ela é a do escoamento ali)."""
    dom, n = p.projeto.res.dominio, p.projeto.parede.normais[face]
    linha, s = dom.linha, float(p.projeto.parede.lugares[0][face])
    hastes = [c.haste.direcao(linha.tangente((c.s0 + c.s1) / 2.0)) for c in dom.componentes if c.haste is not None]
    candidatas = [linha.tangente(min(max(s, 0.0), linha.comprimento)), *hastes, linha.tangente(linha.comprimento), linha.tangente(0.0), *np.eye(3)]
    for i, v in enumerate(np.array(candidatas)):
        de_lado = v - (v @ n) * n
        tamanho = float(np.linalg.norm(de_lado))
        if tamanho > math.sin(DE_LADO):                                  # dos três eixos, algum faz sempre mais que ele com a normal
            break
    return de_lado / tamanho, i == 0


# ---- o corte -----------------------------------------------------------------------------------------------------------------------------------------------
def cortar(cantos: np.ndarray, normal: np.ndarray) -> np.ndarray:
    """(pedaços, 2, 3): onde o plano pela origem corta as faces, cada uma em dois triângulos. Um ponto no plano conta como à frente dele, e cada triângulo
    que ele atravessa dá um pedaço."""
    t = np.concatenate([cantos[:, [0, 1, 2]], cantos[:, [0, 2, 3]]])
    longe = t @ normal
    frente = longe >= 0.0
    quais = frente.any(axis=1) & ~frente.all(axis=1)
    t, longe, frente = t[quais], longe[quais], frente[quais]
    b, longe_b = np.roll(t, -1, axis=1), np.roll(longe, -1, axis=1)
    corta = frente != np.roll(frente, -1, axis=1)                        # em cada linha, dois dos três lados
    parte = longe[corta] / (longe[corta] - longe_b[corta])
    return (t[corta] + parte[:, None] * (b[corta] - t[corta])).reshape(-1, 2, 3)


def na_janela(pedacos: np.ndarray, menor: np.ndarray, maior: np.ndarray) -> np.ndarray:
    """O que dos pedaços (n, 2, 2) está no retângulo de `menor` a `maior`: cada um cortado nas beiras dele (Liang e Barsky, 1984)."""
    a, passo = pedacos[:, 0], pedacos[:, 1] - pedacos[:, 0]
    with np.errstate(divide="ignore", invalid="ignore"):
        t1, t2 = (menor - a) / passo, (maior - a) / passo
    parado, dentro = passo == 0.0, (a >= menor) & (a <= maior)
    entra = np.where(parado, np.where(dentro, -np.inf, np.inf), np.minimum(t1, t2)).max(axis=1)
    sai = np.where(parado, np.where(dentro, np.inf, -np.inf), np.maximum(t1, t2)).min(axis=1)
    entra, sai = np.maximum(entra, 0.0), np.minimum(sai, 1.0)
    fica = entra < sai
    a, passo = a[fica], passo[fica]
    return np.stack([a + entra[fica, None] * passo, a + sai[fica, None] * passo], axis=1)
