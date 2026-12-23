"""As contas da malha que o solver faz (as células, os volumes, a não ortogonalidade, a distorção), refeitas para as réguas sem
o solver: as células saem da topologia (core/cfd/topologia.py), e as definições são as do verificador dele. E o que o gerador
de blocos faz com o dicionário que recebe (`montar`)."""
from __future__ import annotations

import numpy as np

from core.cfd import dicionario
from core.cfd.malha_bloco import Malha

FACES = np.array(((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)))   # para fora da célula


def hexaedros(malha: Malha) -> np.ndarray:
    """(n_celulas, 8): os quatro pontos de montante e os quatro de jusante de cada célula."""
    return np.concatenate([malha.topologia.celulas(i) for i in range(len(malha.tubos))])


def centro_e_area(v: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """O centro e o vetor área de cada face (…, 4, 3), pelos triângulos em volta da média dos vértices."""
    meio = v.mean(axis=-2, keepdims=True)
    seguinte = np.roll(v, -1, axis=-2)
    a = 0.5 * np.cross(seguinte - v, meio - v)
    total = a.sum(axis=-2)
    peso = (a * (total / np.linalg.norm(total, axis=-1, keepdims=True))[..., None, :]).sum(axis=-1)
    centro = (peso[..., None] * (v + seguinte + meio) / 3.0).sum(axis=-2) / peso.sum(axis=-1)[..., None]
    return centro, total


def medir(pontos: np.ndarray, celulas: np.ndarray) -> dict:
    """Os volumes e a razão de aspecto das células; a não ortogonalidade [°], a distorção e o centro das faces de dentro; a maior
    soma das áreas de uma célula, que é zero numa fechada; e quantas faces são de uma célula só."""
    cf, sf = centro_e_area(pontos[celulas][:, FACES])                # (células, 6, 3)
    estimado = cf.mean(axis=1, keepdims=True)
    piramide = (sf * (cf - estimado)).sum(axis=-1) / 3.0
    volume = piramide.sum(axis=1)
    centro = (piramide[..., None] * (0.75 * cf + 0.25 * estimado)).sum(axis=1) / volume[:, None]
    somas = np.abs(sf).sum(axis=1)
    aspecto = np.maximum(somas.max(axis=1) / somas.min(axis=1), somas.sum(axis=1) / 6.0 / np.abs(volume) ** (2.0 / 3.0))
    chaves = np.sort(celulas[:, FACES], axis=-1).reshape(-1, 4)
    _u, indice, conta = np.unique(chaves, axis=0, return_inverse=True, return_counts=True)
    indice = indice.reshape(-1)
    ordem = np.argsort(indice, kind="stable")
    inicio = np.concatenate(([0], np.cumsum(conta)[:-1]))[conta == 2]
    f1, f2 = ordem[inicio], ordem[inicio + 1]
    c1, c2 = f1 // 6, f2 // 6
    sf1, cf1 = sf.reshape(-1, 3)[f1], cf.reshape(-1, 3)[f1]
    d = centro[c2] - centro[c1]
    cosseno = (d * sf1).sum(1) / np.linalg.norm(d, axis=1) / np.linalg.norm(sf1, axis=1)
    cpf = cf1 - centro[c1]
    fora = cpf - ((sf1 * cpf).sum(1) / (sf1 * d).sum(1))[:, None] * d
    unit = fora / (np.linalg.norm(fora, axis=1)[:, None] + 1e-300)
    v = pontos[celulas[:, FACES].reshape(-1, 4)[f1]]
    fd = np.maximum(0.2 * np.linalg.norm(d, axis=1), np.abs((unit[:, None] * (v - cf1[:, None])).sum(-1)).max(axis=1))
    return {"volumes": volume, "aspecto": aspecto, "nao_ortogonal": np.degrees(np.arccos(np.clip(cosseno, -1.0, 1.0))),
            "distorcao": np.linalg.norm(fora, axis=1) / fd, "centro_das_faces": cf1,
            "fechamento": np.abs(sf.sum(axis=1)).max(), "faces_externas": int((conta == 1).sum())}


def maior_razao(malha: Malha) -> float:
    """A maior razão entre dois lados seguidos de uma linha da malha ao longo de um tubo, entre todas as linhas, no lugar de
    verdade dos pontos."""
    saida = 1.0
    for tubo in malha.tubos:
        lados = np.linalg.norm(np.diff(tubo.secoes(), axis=0), axis=2)
        razao = lados[1:] / lados[:-1]
        saida = max(saida, float(np.maximum(razao, 1.0 / razao).max(initial=1.0)))
    return saida


def reler(corpo: dict) -> dict:
    """O dicionário como quem o lê do arquivo o recebe."""
    return dicionario.ler_texto(dicionario.texto(corpo))


def blocos(lido: dict) -> list[tuple]:
    """Os blocos do dicionário: (hex, os oito vértices, as células em cada direção, simpleGrading, as razões)."""
    return list(zip(*(iter(lido["blocks"]),) * 5, strict=True))


def regioes(lido: dict) -> dict[str, dict]:
    return dict(zip(lido["boundary"][::2], lido["boundary"][1::2], strict=True))


def montar(lido: dict) -> tuple[np.ndarray, np.ndarray, dict[str, np.ndarray]]:
    """(os pontos, as células (n, 8), os vértices (m, 4, 3) das faces de cada região) do dicionário dos blocos, como lido do
    arquivo: os pontos de cada bloco saem da interpolação trilinear dos oito vértices dele."""
    vertices = np.array(lido["vertices"], dtype=float)
    pontos, celulas, total = [], [], 0
    for forma, rotulos, (nx, ny, nz), grade, razoes in blocos(lido):
        assert (forma, grade, razoes) == ("hex", "simpleGrading", [1, 1, 1])
        v = vertices[rotulos]
        z, y, x = np.meshgrid(np.arange(nz + 1) / nz, np.arange(ny + 1) / ny, np.arange(nx + 1) / nx, indexing="ij")
        x, y, z = (a.reshape(-1, 1) for a in (x, y, z))
        # a ordem dos vértices de um «hex»: 0 a 3 em volta da face de baixo, 4 a 7 da de cima
        peso = [(1 - x) * (1 - y) * (1 - z), x * (1 - y) * (1 - z), x * y * (1 - z), (1 - x) * y * (1 - z),
                (1 - x) * (1 - y) * z, x * (1 - y) * z, x * y * z, (1 - x) * y * z]
        pontos.append(sum(p * canto for p, canto in zip(peso, v)))
        k, j, i = np.meshgrid(np.arange(nz), np.arange(ny), np.arange(nx), indexing="ij")
        n = lambda a, b, c: total + ((k + c) * (ny + 1) + j + b) * (nx + 1) + i + a      # noqa: B023, E731
        celulas.append(np.stack([n(*c) for c in ((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1),
                                                 (0, 1, 1))], axis=-1).reshape(-1, 8))
        total += len(pontos[-1])
    todos = np.concatenate(pontos)
    # os que coincidem: a mesma casa numa grade fina (a menor célula do desenho mede mais que 1e-3)
    _u, primeiro, qual = np.unique(np.round(todos * 1.0e7).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    faces = {nome: np.array(regiao["faces"]) for nome, regiao in regioes(lido).items()}
    return todos[primeiro], qual.reshape(-1)[np.concatenate(celulas)], {n: vertices[f] for n, f in faces.items()}


def faces_do_contorno(lido: dict) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Cada face das células que dá em cada região, na ordem em que o gerador de blocos as põe na malha: (a célula dela, a face da célula,
    em FACES). Ele segue a lista das faces dos blocos de cada região, e em cada uma, as células dela."""
    dos_blocos = [(rotulos, tamanho) for _forma, rotulos, tamanho, _grade, _razoes in blocos(lido)]
    primeira = np.concatenate(([0], np.cumsum([np.prod(tamanho) for _r, tamanho in dos_blocos])))
    # a face do bloco pelos quatro vértices dela → o bloco e a face, na ordem de FACES
    qual = {frozenset(rotulos[v] for v in face): (b, f) for b, (rotulos, _t) in enumerate(dos_blocos) for f, face in enumerate(FACES.tolist())}
    saida = {}
    for nome, regiao in regioes(lido).items():
        celulas, lados = [], []
        for face in regiao["faces"]:
            b, f = qual[frozenset(face)]
            nx, ny, nz = dos_blocos[b][1]
            numero = primeira[b] + np.arange(nx * ny * nz).reshape(nz, ny, nx)
            da_face = (numero[0], numero[-1], numero[:, 0], numero[:, :, -1], numero[:, -1], numero[:, :, 0])[f].reshape(-1)
            celulas.append(da_face)
            lados.append(np.full(len(da_face), f))
        saida[nome] = np.concatenate(celulas), np.concatenate(lados)
    return saida
