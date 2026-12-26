"""AS CAMADAS DA FACE DO OBTURADOR de um choke, postas na malha pronta do corpo (core/cfd/choke/corpo.py).

As linhas da malha do furo chegam à face do obturador com o tamanho das células das janelas, e não podem apertar-se ali: numa janela que ele corta, as mesmas linhas
atravessam a gaiola e dão a volta na galeria. Em vez disso, uma folha de células entra na malha já feita. Ela acompanha a face; numa janela cortada, sai pela borda
do obturador, segue no meio da janela à altura dela até a metade da espessura da gaiola, onde as células são largas, e sobe dali até a parede de cima da janela.
O que fica entre a folha e o lado do obturador é o RECANTO: as células dele não mudam, e já têm as camadas desse lado e as da parede da janela.

    entrada  →  galeria  | ▒▒▒▒▒▒▒▒ parede da gaiola ▒▒▒▒▒▒▒▒ |
                         |            ┌──────── o recanto ────┤█████████
                         |            │ a folha               ├█ obturador
                         |            └───────────────────────┴═════════   a folha encosta-se na face
                         |          a parte aberta da janela       o furo

Cada ponto da folha vira uma fila deles, e a célula de fora dela encolhe para dar lugar. As cópias andam pelas linhas que já existem, da folha ao ponto seguinte
(FORA DO RECANTO), e por isso nada muda no resto da malha: na face, até a mesma primeira célula das outras paredes; na subida, em partes iguais.

NA SUBIDA ELAS ATRAVESSAM O JATO, e não há parede ali: células finas só fazem mal. Com a folha a tomar 0.15 da célula de fora, as dela eram 13 vezes mais finas
que a vizinha com duas camadas, e 33 com cinco. Numa conta no tempo a pressão delas caía a −13 MPa, e dali nascia um jato de 300 m/s que nenhum fluido faz
(core/cfd/energia.py): com duas camadas e o Courant em 40, e com cinco já em 20. Com 0.45 são 4 e 11 vezes, e até COURANT_MAXIMO (core/cfd/caso_tempo.py) o
jato não nasceu com nenhuma das duas, nem com as seis da malha de início; em 40 nasce com cinco. Com 0.6 a quina da folha já leva a não
ortogonalidade acima de BOA (core/cfd/choke/malha_choke.py) na maior parte dos chokes medidos (BUGS.md §52).
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np

from core.cfd import secao_malha
from core.cfd.choke.corpo import Blocos, Corpo, Cortada, raios_dos_aneis
from core.cfd.choke.grades import suave
from core.cfd.guarnicao import Medidas
from core.cfd.hexaedros import PONTA_OPOSTA
from core.cfd.malha_bloco import FACES_DO_HEXAEDRO

PARTE_DA_CELULA = 0.6               # quanto da célula de fora a folha toma, na face
QUINA = 1.3                         # onde a folha vira para cima, a altura dela em partes da largura: as células ali são quase quadradas
RENTE = 1.0e-9                      # um ponto mais perto da parede que isto, em partes do raio do furo, está nela


def profundidades(m: Medidas, b: Blocos) -> np.ndarray:
    """(camadas + 1,): as da folha na face [m]: a primeira célula das outras paredes e a mesma progressão, até PARTE_DA_CELULA da célula que lá estava."""
    cabe, h1, g = PARTE_DA_CELULA * float(b.cotas_do_furo[-1] - b.cotas_do_furo[-2]), b.secao.h1, b.secao.crescimento
    n = 1
    while secao_malha.profundidades(h1, g, n + 1)[-1] <= cabe:
        n += 1
    fundo = secao_malha.profundidades(h1, g, n)
    return fundo * min(1.0, cabe / float(fundo[-1]))


def onde_sobe(b: Blocos) -> int:
    """A estação, na espessura da gaiola, em que a folha sobe: a de fora da maior célula, contada da parede de fora; a célula que ela aperta é a seguinte para fora."""
    larguras = -np.diff(b.na_gaiola)
    return int(min(max(np.argmax(larguras) + 1, 1), b.espessura - 1))


@dataclass(frozen=True)
class _NaJanela:
    """A folha numa janela cortada, pelos números dos pontos."""

    deitada: np.ndarray             # (f, 4): os quadriláteros à altura da borda
    em_pe: np.ndarray               # os da subida
    recanto: np.ndarray             # os pontos dele todo, com os da folha
    na_parede: np.ndarray           # (camadas da janela + 1, k): os da folha nas camadas da parede da janela, da parede ao miolo, na espessura da gaiola
    no_furo: np.ndarray             # (camadas da janela + 1, 2, j): os das duas pontas da borda, furo adentro, a começar na boca da janela


def _na_janela(b: Blocos, c: Cortada) -> _NaJanela:
    o, camadas, k = c.forrado.miolo, c.forrado.camadas, c.linha
    sobe = c.fora + onde_sobe(b)
    d = slice(sobe, c.dentro + 1)
    # o contorno do bloco acima da borda, da ponta de um lado à do outro, em cada camada da parede da janela
    volta = np.concatenate([camadas[:, 0, k:, d], camadas[:, 1:, -1, d], camadas[:, -1, -2:k - 1:-1, d]], axis=1)      # (camadas, contorno, d)
    deitada = [_quadrilateros(o[:, k, d])] + [_quadrilateros(volta[:, ponta]) for ponta in (0, -1)]
    em_pe = [_quadrilateros(o[:, k:, sobe]), _quadrilateros(volta[:, :, 0])]
    return _NaJanela(np.concatenate([x.reshape(-1, 4) for x in deitada]), np.concatenate([x.reshape(-1, 4) for x in em_pe]),
                     np.unique(np.concatenate([o[:, k:, d].ravel(), volta.ravel()])),
                     np.concatenate([volta[:, 0], volta[:, -1], volta[:, 1:-1, 0]], axis=1),
                     np.stack([camadas[:, 0, k, c.dentro:], camadas[:, -1, k, c.dentro:]], axis=1))


def _quadrilateros(o: np.ndarray) -> np.ndarray:
    return np.stack([o[:-1, :-1], o[1:, :-1], o[1:, 1:], o[:-1, 1:]], axis=-1)


def _faces_em(celulas: np.ndarray, nos: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(as células, qual das seis faces): as que têm os quatro pontos em `nos` (pontos,)."""
    quais = np.flatnonzero(nos[celulas].sum(axis=1) >= 4)
    dela = nos[celulas[quais][:, FACES_DO_HEXAEDRO]].all(axis=2)
    linha, face = np.nonzero(dela)
    return quais[linha], face


def vestir(m: Medidas, b: Blocos, corpo: Corpo, na_subida: float) -> Corpo:
    """O corpo com a folha: os pontos de antes nos mesmos números, e os novos depois. `na_subida`: quanto ela toma da célula de fora ali."""
    fundo, perto, x, celulas = profundidades(m, b), RENTE * m.raio_furo, corpo.pontos, corpo.celulas
    camadas = len(fundo) - 1
    janelas = [_na_janela(b, c) for c in corpo.cortadas]
    na_face = (np.abs(x[:, 2] - m.obturador) <= perto) & (np.hypot(x[:, 0], x[:, 1]) <= m.raio_furo + perto)
    deitados, em_pe, do_recanto = na_face.copy(), np.zeros(len(x), dtype=bool), np.zeros(len(x), dtype=bool)
    for j in janelas:
        deitados[j.deitada], em_pe[j.em_pe], do_recanto[j.recanto] = True, True, True
    no_recanto = do_recanto[celulas].all(axis=1)
    fora = np.flatnonzero(~no_recanto)
    # de cada ponto, o seguinte para fora do recanto, por baixo e pelo lado; e o da célula entre os dois
    quads, seguinte = [], np.full((2, len(x)), -1, dtype=np.int64)
    for qual, nos in enumerate((deitados, em_pe)):
        quais, face = _faces_em(celulas[fora], nos)
        dela = celulas[fora[quais]]
        pontas = FACES_DO_HEXAEDRO[face]
        quads.append(np.take_along_axis(dela, pontas, axis=1))
        seguinte[qual, quads[-1]] = np.take_along_axis(dela, np.take_along_axis(PONTA_OPOSTA[face], pontas, axis=1), axis=1)
    quads = np.concatenate(quads)
    na_folha = np.unique(quads)
    baixo, lado = seguinte[:, na_folha]
    tem_baixo, tem_lado = baixo >= 0, lado >= 0
    na_quina = tem_baixo & tem_lado
    entre = np.where(na_quina, 0, na_folha)
    entre[na_quina] = _entre(celulas[fora], baixo[na_quina], lado[na_quina], na_folha[na_quina])
    # cada cópia, na célula de fora: a parte dela por baixo e a pelo lado
    por_baixo = np.zeros((camadas + 1, len(na_folha)))
    desce = np.abs(x[na_folha[tem_baixo], 2] - x[baixo[tem_baixo], 2])
    descidas = _descidas(b, fundo, na_subida, np.hypot(x[na_folha[tem_baixo], 0], x[na_folha[tem_baixo], 1]))
    por_baixo[:, tem_baixo] = descidas / np.maximum(desce, descidas[-1] / PARTE_DA_CELULA)
    pelo_lado = np.where(tem_lado, na_subida * np.arange(camadas + 1)[:, None] / camadas, 0.0)
    a, l = por_baixo[..., None], pelo_lado[..., None]
    cantos = [x[na_folha], x[np.where(tem_baixo, baixo, na_folha)], x[np.where(tem_lado, lado, na_folha)], x[entre]]
    pesos = [(1.0 - a) * (1.0 - l), a * (1.0 - l), (1.0 - a) * l, a * l]
    copias = sum(p * c for p, c in zip(pesos, cantos))
    r = sum(p[..., 0] * np.hypot(c[:, 0], c[:, 1]) for p, c in zip(pesos, cantos))      # entre dois pontos do mesmo cilindro, no cilindro
    copias = _no_raio(copias, r, perto)
    lugar = np.full(len(x), -1, dtype=np.int64)
    lugar[na_folha] = np.arange(len(na_folha))
    for c, j in zip(corpo.cortadas, janelas):
        _acompanhar(m, b, c, j, copias, lugar)
    copias[0] = x[na_folha]
    numeros = np.concatenate([na_folha[None], len(x) + np.arange(camadas * len(na_folha)).reshape(camadas, -1)])
    novo = np.arange(len(x))
    novo[na_folha] = numeros[-1]
    saida = celulas.copy()
    saida[fora] = novo[celulas[fora]]
    # a normal dos quadriláteros sai da célula de fora, e por isso ela vem antes na ordem de um hexaedro
    da_folha = [np.concatenate([numeros[k + 1][lugar[quads]], numeros[k][lugar[quads]]], axis=1) for k in range(camadas)]
    return replace(corpo, pontos=np.concatenate([x, copias[1:].reshape(-1, 3)]), celulas=np.concatenate([saida, *da_folha]))


def _descidas(b: Blocos, fundo: np.ndarray, na_subida: float, r: np.ndarray) -> np.ndarray:
    """(camadas + 1, len(r)): quanto cada cópia desce, a cada raio [m]: as profundidades da face até a boca da janela, e dali, em linha reta, até partes iguais de
    uma altura proporcional à largura da folha onde ela sobe."""
    sobe = onde_sobe(b)
    largura = na_subida * float(b.na_gaiola[sobe - 1] - b.na_gaiola[sobe])
    na_quina = min(float(fundo[-1]), QUINA * largura) * np.arange(len(fundo)) / (len(fundo) - 1)
    longe = np.clip((r - b.na_gaiola[-1]) / (b.na_gaiola[sobe] - b.na_gaiola[-1]), 0.0, 1.0)
    return fundo[:, None] + longe * (na_quina - fundo)[:, None]


def _entre(celulas: np.ndarray, baixo: np.ndarray, lado: np.ndarray, quina: np.ndarray) -> np.ndarray:
    """O quarto ponto do quadrilátero que tem na quina o ponto dela, e ao lado dele `baixo` e `lado`."""
    tres = np.zeros(int(celulas.max()) + 1, dtype=bool)
    tres[np.concatenate([baixo, lado, quina])] = True
    faces = celulas[tres[celulas].sum(axis=1) >= 3][:, FACES_DO_HEXAEDRO].reshape(-1, 4)
    da_quina = np.full(len(tres), -1, dtype=np.int64)
    da_quina[quina] = np.arange(len(quina))
    saida = np.full(len(quina), -1, dtype=np.int64)
    for canto in range(4):                                           # a face vista de cada ponta dela
        qual = da_quina[faces[:, canto]]
        um, quarto, outro = (faces[:, (canto + k) % 4] for k in (1, 2, 3))
        serve = (qual >= 0) & (((um == baixo[qual]) & (outro == lado[qual])) | ((um == lado[qual]) & (outro == baixo[qual])))
        saida[qual[serve]] = quarto[serve]
    if np.any(saida < 0):
        raise AssertionError("a quina da folha sem a célula de fora")
    return saida


def _no_raio(x: np.ndarray, r: np.ndarray, perto: float) -> np.ndarray:
    """Os pontos levados ao raio `r`, na direção em que estão."""
    tem = np.hypot(x[..., 0], x[..., 1])
    vezes = np.where(tem > perto, r / np.maximum(tem, perto), 1.0)
    return np.concatenate([x[..., :2] * vezes[..., None], x[..., 2:]], axis=-1)


def _acompanhar(m: Medidas, b: Blocos, c: Cortada, j: _NaJanela, copias: np.ndarray, lugar: np.ndarray) -> None:
    """Põe as cópias dos pontos da parede da janela na parede dela, e leva com elas as das camadas dessa parede, cada vez menos até o miolo;
    e, furo adentro, cada vez menos até o fim do bloco."""
    pilhas = lugar[j.na_parede]
    na_parede = c.vista.de(copias[:, pilhas[0]])
    r, plano = np.hypot(na_parede[..., 0], na_parede[..., 1]), na_parede[..., 1:]
    desvio = c.vista.no_cilindro(r, plano * (m.raio_janela / np.linalg.norm(plano, axis=-1))[..., None]) - copias[:, pilhas[0]]      # (cópias, k, 3)
    na_boca = np.searchsorted(pilhas[0], lugar[j.no_furo[0, :, 0]], sorter=(ordem := np.argsort(pilhas[0])))
    das_pontas = desvio[:, ordem[na_boca]]                           # (cópias, 2, 3)
    copias[:, pilhas] += _quanto(copias[0], pilhas)[None, ..., None] * desvio[:, None]
    dentro, raios = lugar[j.no_furo[:, :, 1:]], raios_dos_aneis(b.secao, m.raio_furo)[:j.no_furo.shape[2]]
    some = 1.0 - suave((raios[0] - raios[1:]) / (raios[0] - raios[-1]))
    copias[:, dentro] += (_quanto(copias[0], dentro) * some)[None, ..., None] * das_pontas[:, None, :, None]


def _quanto(x: np.ndarray, pilhas: np.ndarray) -> np.ndarray:
    """De cada ponto de cada pilha (camadas + 1, …), 1 na parede e 0 no miolo, pela distância."""
    longe = np.linalg.norm(x[pilhas] - x[pilhas[:1]], axis=-1)
    return 1.0 - longe / longe[-1:]
