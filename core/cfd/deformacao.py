"""A PAREDE QUE A AREIA GASTA, na malha: para onde vai cada ponto dela, e a malha com os pontos fora do lugar de projeto.

CADA FACE da parede perde a espessura δ na normal dela, para fora do fluido. Um ponto da parede é de várias faces, e o que se pede a ele é que o plano
de cada uma ande o que ela gastou:
    n_f·x = δ_f        para as faces f em volta do ponto
que se resolve por mínimos quadrados, cada face com o peso do ângulo w_f do canto dela ali: A·x = b, A = Σ w_f·n_f·n_fᵀ, b = Σ w_f·δ_f·n_f. Escrito
nos três autovetores e_i de A, de autovalor λ_i,
    x = Σ (e_i·b/λ_i)·e_i,    só com os de λ_i > tan²(QUINA/2)·λ_1
Numa parede lisa os planos são quase um só, sobra o primeiro autovetor, a normal, e o ponto anda por ela a média das profundidades; numa quina (a
beira da ponta de uma haste, a da janela de um choke) cada parede recua o que ela gastou, e a quina continua uma quina. Dois planos do mesmo peso com
o ângulo θ entre as normais têm λ_2/λ_1 = tan²(θ/2), e daí o limite. É a maneira de Jiao (2007) mover uma superfície pelos planos das faces dela, que
ali pesam pela área: com o ângulo, uma face grande ao lado de uma pequena não esconde o plano dela.

O FUNDO DE UMA COVA. A média em volta de cada ponto, e a dos quatro cantos numa face, alisam o que se pede: uma face no fundo de uma cova que cabe em
poucas delas andaria menos do que gastou. Mede-se então quanto cada face andou de fato, a média de n_f·x nos cantos (`andou`), e o que faltou soma-se ao
que se pede, `PASSADAS` vezes e nunca abaixo de zero (a iteração de van Cittert). Cada passada deixa uma fração menor do erro; o que a malha não consegue
mostrar, uma profundidade que alterna de uma face para a outra, continua fora, e nenhuma onda da profundidade sai maior do que entrou. O que ainda falta
não se perde: a profundidade que o programa dá de cada face o conta (core/cfd/recuo.py). Mais passadas dariam a mesma média nas faces com os pontos a
passarem muito além dela, e uma parede com ondas que a erosão não fez.

AO LONGO DA PAREDE os pontos se ajeitam (core/cfd/molas.py): quem está perto de uma quina que recuou vai com ela, e onde as normais se cruzam, na boca
de um cone, os pontos se afastam. Um ponto liso só escorrega no plano dele, e a forma da parede não muda. Numa etapa, ele leva a profundidade do lugar
em que estava no começo dela: o erro disso, como o de a taxa de erosão ser a do começo da etapa, cai com o número delas (core/cfd/recuo.py).

NA BOCA DE SAÍDA do domínio o plano dela entra na conta como mais uma face, de peso igual ao das outras juntas e com δ = 0: o ponto da beira fica
nele.

A TOPOLOGIA NÃO MUDA: a malha gasta tem as mesmas células, com os mesmos números, e cada campo passa de uma à outra célula por célula. O recuo
conta-se sempre da malha de projeto, e os pontos de dentro acham o lugar deles pelas molas entre todos os vizinhos dela.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

import numpy as np

from core.cfd import molas, tetraedros
from core.cfd.avulsas.malha_avulsas import MalhaComAvulsas
from core.cfd.malha_bloco import FACES_DO_HEXAEDRO, Malha
from core.cfd.superficie import Superficie
from core.dnv.avisos import ErroEntrada

QUINA = math.radians(45.0)           # o ângulo entre as normais a partir do qual um ponto é de duas paredes, e não de uma
LIMITE = math.tan(QUINA / 2.0) ** 2
PASSADAS = 2
ARESTAS = np.array(((0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)))      # as de um hexaedro


@dataclass(frozen=True)
class Beira:
    """Os pontos da borda do domínio, na numeração de `Malha.pontos`."""

    das_faces: np.ndarray            # (faces, 4): os cantos de cada face da parede, na ordem de core/cfd/superficie.py
    parede: np.ndarray               # os da parede, em ordem
    entrada: np.ndarray              # os da boca de entrada
    saida: np.ndarray


def _celulas(malha: Malha) -> tuple[np.ndarray, np.ndarray]:
    """(os pontos de cada célula, o que há do outro lado de cada face dela na borda), como em core/cfd/tetraedros.py."""
    if isinstance(malha, MalhaComAvulsas):
        return malha.celulas, malha.borda
    return tetraedros.celulas_dos_tubos(malha), tetraedros.borda_dos_tubos(malha)


def beira(malha: Malha) -> Beira:
    celulas, borda = _celulas(malha)

    def cantos(quais: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        celula, face = np.nonzero(quais)
        return borda[celula, face], celulas[celula[:, None], FACES_DO_HEXAEDRO[face]]

    qual, nos = cantos(borda <= tetraedros.PAREDE)
    das_faces = np.empty_like(nos)
    das_faces[tetraedros.PAREDE - qual] = nos
    return Beira(das_faces, np.unique(das_faces), *(np.unique(cantos(borda == boca)[1]) for boca in (tetraedros.ENTRADA, tetraedros.SAIDA)))


def na_saida(malha: Malha) -> np.ndarray:
    """A normal do plano da boca de saída, para fora."""
    linha = malha.dominio.linha
    return np.array(linha.tangente(linha.comprimento))


# ---- a parede ---------------------------------------------------------------------------------------------------------------------------------------
def recuar(parede: Superficie, b: Beira, profundidade: np.ndarray) -> np.ndarray:
    """(pontos da parede, 3): quanto cada um de `b.parede` anda [m]. `parede`: a de agora; `profundidade`: a que cada face dela perde [m]."""
    dos_cantos = np.searchsorted(b.parede, b.das_faces)
    onde, n, normais = dos_cantos.ravel(), len(b.parede), np.repeat(parede.normais, 4, axis=0)
    peso = _angulos(parede.cantos).ravel()
    a = np.empty((n, 3, 3))
    for i in range(3):
        for j in range(i, 3):
            a[:, i, j] = a[:, j, i] = np.bincount(onde, peso * normais[:, i] * normais[:, j], n)
    a[np.isin(b.parede, b.saida)] += np.bincount(onde, peso, n)[np.isin(b.parede, b.saida), None, None] * np.outer(*(na_saida(parede.malha),) * 2)
    lam, e = np.linalg.eigh(a)
    contam = lam > LIMITE * lam[:, -1:]

    def pelos_planos(delta: np.ndarray) -> np.ndarray:
        soma = np.stack([np.bincount(onde, peso * np.repeat(delta, 4) * normais[:, i], n) for i in range(3)], axis=1)
        return np.einsum("nij,nj->ni", e, np.einsum("nij,ni->nj", e, soma) / np.where(contam, lam, np.inf))

    pedido, x = profundidade, pelos_planos(profundidade)
    for _ in range(PASSADAS):
        pedido = np.maximum(pedido + profundidade - andou(parede, dos_cantos, x), 0.0)
        x = pelos_planos(pedido)
    lisos = (contam.sum(axis=1) == 1) & ~np.isin(b.parede, b.entrada)
    pontos = np.empty((n, 3))
    pontos[dos_cantos] = parede.cantos
    lados = np.stack([dos_cantos, np.roll(dos_cantos, -1, axis=1)], axis=2)
    return molas.equilibrar(pontos, *molas.pares(lados, n), x, lisos, plano=e[:, :, -1])


def andou(parede: Superficie, dos_cantos: np.ndarray, x: np.ndarray) -> np.ndarray:
    """(faces,) [m]: quanto cada face da parede andou na normal dela, com os pontos a andarem `x`; `dos_cantos`: a linha de cada canto em `x`."""
    return np.einsum("fci,fi->f", x[dos_cantos], parede.normais) / 4.0


def _angulos(cantos: np.ndarray) -> np.ndarray:
    """(faces, 4): o de cada canto [rad]."""
    a, c = np.roll(cantos, -1, axis=1) - cantos, np.roll(cantos, 1, axis=1) - cantos
    return np.arctan2(np.linalg.norm(np.cross(a, c), axis=2), (a * c).sum(axis=2))


def exigir_sem_dobras(antes: Superficie, depois: Superficie) -> None:
    """ErroEntrada quando alguma face da parede `depois` olha para o lado contrário ao em que olhava `antes`: ela dobrou-se sobre si mesma."""
    def metade(i: int, j: int, k: int) -> np.ndarray:
        a, b, c = (depois.cantos[:, q] for q in (i, j, k))
        return (np.cross(b - a, c - a) * antes.normais).sum(axis=1)

    # basta uma das duas diagonais: a outra pode passar por fora de uma face que não é convexa
    if not np.maximum(np.minimum(metade(0, 1, 2), metade(0, 2, 3)), np.minimum(metade(0, 1, 3), metade(1, 2, 3))).min() > 0.0:
        raise ErroEntrada("erro.cfd.parede_dobrada")


# ---- a malha inteira ----------------------------------------------------------------------------------------------------------------------------------
def mover(malha: Malha, b: Beira, na_parede: np.ndarray, partida: np.ndarray | None = None) -> np.ndarray:
    """O deslocamento de cada ponto da malha de projeto `malha`, na numeração de `Malha.pontos` [m]. `na_parede`: o dos pontos de `b.parede`;
    `partida`: o que esta função deu com a parede um pouco menos gasta."""
    pontos = malha.pontos()
    u, livres, plano = np.zeros_like(pontos), np.ones(len(pontos), dtype=bool), np.zeros_like(pontos)
    u[b.parede] = na_parede
    livres[b.parede] = livres[b.entrada] = False
    plano[b.saida] = na_saida(malha)
    lados = _celulas(malha)[0][:, ARESTAS]
    return molas.equilibrar(pontos, *molas.pares(lados, len(pontos)), u, livres, plano, partida)


def deslocar(malha: Malha, u: np.ndarray) -> Malha:
    """A malha de projeto `malha` com cada ponto (na numeração de `Malha.pontos`) fora do lugar dele em `u` [m]."""
    if malha.de_projeto is not None:
        raise ValueError("a malha já está fora do lugar de projeto")
    todos, cheia = u, malha
    if isinstance(malha, MalhaComAvulsas):
        cheia = malha.cheia
        todos = np.zeros((cheia.n_pontos + malha.n_pontos_novos, 3))
        todos[malha.usados] = u
    tubos = tuple(replace(tubo, desloca=np.stack([todos[cheia.topologia.numeros(i, k)] for k in range(tubo.n_estacoes)]))
                  for i, tubo in enumerate(malha.tubos))
    return replace(malha, tubos=tubos, de_projeto=malha, desloca=todos)
