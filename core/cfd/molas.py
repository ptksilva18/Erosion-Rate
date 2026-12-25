"""UMA REDE DE MOLAS entre os pontos vizinhos de uma malha: onde ficam os pontos soltos quando os outros saem do lugar.

Cada aresta da malha é uma mola entre os dois pontos dela, com a rigidez do inverso do quadrado do comprimento, w = 1/l². O deslocamento u de cada
ponto solto é o que deixa a rede com a menor energia,
    Σ w·|u_a − u_b|²,
ou, ponto por ponto, o que faz Σ w·(u_b − u_a) = 0 em volta dele. Uma aresta curta é dura e quase não muda; as células finas junto da parede andam
inteiras com ela, e quem cede são as compridas, no meio do tubo. É a analogia das molas de Batina (1990), que usa 1/l: numa parede que recua muito em
pouco espaço, com 1/l as arestas ao longo da parede puxam as camadas finas para fora dela, e as células se cruzam (medido: BUGS.md §50).

UM PONTO PRESO A UM PLANO (a boca de saída, que não sai do lugar; uma parede, ao longo da qual o ponto escorrega) só anda nele: a força que conta é a
parte dela que está no plano.

A CONTA é a dos gradientes conjugados com o precondicionador da diagonal, até a sobra cair a TOLERANCIA da do começo, medidas as duas na norma do
precondicionador, ou até ela ser só o arredondamento das forças, RUIDO delas: numa parede que recua por igual os pontos presos já estão em equilíbrio, e
não há força nenhuma a diminuir. A mesma malha e os mesmos deslocamentos dão, no mesmo computador, os mesmos números; noutro, o arredondamento das somas
pode mudar o último algarismo, e por isso quem precisa dos mesmos pontos os guarda (core/cfd/recuo_disco.py).
"""
from __future__ import annotations

import numpy as np

TOLERANCIA = 1.0e-7
RUIDO = 1.0e-12
MAXIMO = 20_000                      # as iterações: uma rede ligada chega muito antes, em algumas centenas


def pares(lados: np.ndarray, n: int) -> tuple[np.ndarray, np.ndarray]:
    """As arestas, uma vez cada. `lados`: (…, 2), os números dos pontos; `n`: quantos pontos há."""
    a, b = np.sort(lados.reshape(-1, 2), axis=1).T.astype(np.int64)
    chaves = np.unique(a * n + b)
    return chaves // n, chaves % n


def equilibrar(pontos: np.ndarray, a: np.ndarray, b: np.ndarray, u: np.ndarray, livres: np.ndarray, plano: np.ndarray | None = None,
               partida: np.ndarray | None = None) -> np.ndarray:
    """O deslocamento de todos os pontos (n, 3) [m]. `a`, `b`: os dois pontos de cada mola; `u`: o que os presos andam e, num ponto livre preso a um
    plano, o que ele anda na normal; `plano`: (n, 3), a normal unitária do de cada ponto, zero nos que não têm; `partida`: um deslocamento parecido
    com o que se procura."""
    n = len(pontos)
    w = 1.0 / ((pontos[a] - pontos[b]) ** 2).sum(axis=1)
    grau = (np.bincount(a, w, n) + np.bincount(b, w, n))[:, None]

    def solta(v: np.ndarray) -> np.ndarray:
        """A parte de `v` em que cada ponto pode andar."""
        if plano is not None:
            v = v - (v * plano).sum(axis=1, keepdims=True) * plano
        v[~livres] = 0.0
        return v

    def dos_vizinhos(v: np.ndarray) -> np.ndarray:
        return np.stack([np.bincount(a, w * v[b, i], n) + np.bincount(b, w * v[a, i], n) for i in range(3)], axis=1)

    x = np.zeros_like(u) if partida is None else solta(partida - u)
    do_comeco = solta(dos_vizinhos(u) - grau * u)
    sobra = do_comeco if partida is None else do_comeco - solta(grau * x - dos_vizinhos(x))
    basta = max(TOLERANCIA ** 2 * float((do_comeco * do_comeco / grau).sum()), RUIDO ** 2 * float((grau * u * u).sum()))
    z = sobra / grau
    direcao, rz = z, float((sobra * z).sum())
    for _volta in range(MAXIMO):
        if rz <= basta:
            return u + x
        ad = solta(grau * direcao - dos_vizinhos(direcao))
        passo = rz / float((direcao * ad).sum())
        x, sobra = x + passo * direcao, sobra - passo * ad
        z = sobra / grau
        rz, antes = float((sobra * z).sum()), rz
        direcao = z + rz / antes * direcao
    raise ArithmeticError("as molas não assentaram")
