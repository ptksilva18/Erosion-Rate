"""A HASTE COMO PAREDE para o grão (core/cfd/livre/meio.py): a altura e a normal exatas, as da haste de verdade, em cada célula da casca e do miolo a que o
maior grão encostado nela ainda chega.

QUE FACE leva o choque de cada célula: a do lado da haste no mesmo nível e no mesmo lugar em volta, nas de cima da ponta; nas de baixo, a da ponta na mesma
coluna; e nas que ficam abaixo dela por fora da haste, onde o grão só alcança a borda, a face da ponta encostada na borda ali.

NA BORDA DA PONTA a normal salta de uma parede para a outra. Um ponto dela leva, na célula encostada numa das duas, a normal dessa; nas de fora, a média das
dos outros cantos da célula, que apontam da borda para eles.
"""
from __future__ import annotations

import numpy as np

from core.cfd.livre.meio import Exatas, MalhaDeHexaedros
from core.cfd.meio_do_grao import RENTE
from core.cfd.sonda.malha_sonda import MalhaComSonda
from core.cfd.sonda.parede_sonda import SuperficieComSonda

RENTE_A_BORDA = 1.0e-9               # em partes do raio da haste: um ponto mais perto dela que isto está nela


def _faces(malha: MalhaComSonda, parede: SuperficieComSonda) -> np.ndarray:
    """A da haste que leva o choque de cada uma das células que entram, na ordem delas."""
    c, volta = malha.coluna, malha.coluna.n_em_volta
    lado = np.arange(len(parede))[parede.faces(malha.faces_da_sonda.lado)].reshape(c.ponta, volta)
    ponta = np.arange(len(parede))[parede.faces(malha.faces_da_sonda.ponta)]
    casca, miolo = ponta[:c.n_dentro * volta].reshape(c.n_dentro, volta), ponta[c.n_dentro * volta:]
    fora = np.empty((c.n_niveis, c.n_fora, volta), dtype=np.int64)
    fora[:c.ponta], fora[c.ponta:] = lado[:, None], casca[0]
    abaixo = c.n_niveis - c.ponta
    return np.concatenate([fora.ravel(), np.broadcast_to(casca, (abaixo, *casca.shape)).ravel(), np.broadcast_to(miolo, (abaixo, len(miolo))).ravel()])


def exatas(m: MalhaDeHexaedros, malha: MalhaComSonda, parede: SuperficieComSonda, raio_maximo: float) -> Exatas:
    tubo, n = malha.tubo_da_sonda, malha.n_dos_tubos
    haste, eixos = tubo.desenho.haste, tubo.referencial[1]
    celulas = m.celulas[n:]
    usados, onde = np.unique(celulas, return_inverse=True)
    d, normal = haste.distancia(tubo.no_referencial(m.pontos[usados]))
    face = _faces(malha, parede)
    da_haste = m.encostadas.celula[face] == n + np.arange(len(celulas))                    # as células encostadas nela
    onde = onde.reshape(celulas.shape)
    altura = d[onde]
    quais = np.flatnonzero(da_haste | (altura.min(axis=1) <= (1.0 + RENTE) * raio_maximo))
    altura, normais, encosta = altura[quais], normal[onde[quais]], da_haste[quais]
    na_ponta = face[quais] >= parede.faces(malha.faces_da_sonda.ponta).start
    zero = np.abs(altura) <= RENTE_A_BORDA * haste.raio                                    # os cantos na própria parede
    altura[zero] = 0.0
    da_ponta = np.broadcast_to(haste.normal, normais.shape)
    x = tubo.no_referencial(m.pontos[celulas[quais]])
    para_fora = np.stack([x[..., 0], np.zeros(x.shape[:2]), x[..., 2]], axis=-1) / haste.raio
    media = np.where(zero[..., None], 0.0, normais).sum(axis=1)
    media = np.broadcast_to((media / np.linalg.norm(media, axis=1, keepdims=True))[:, None], normais.shape)
    da_celula = np.where(encosta[:, None, None], np.where(na_ponta[:, None, None], da_ponta, para_fora), media)
    normais = np.where(zero[..., None], da_celula, normais)
    no_miolo, normal_do_miolo = haste.distancia(tubo.no_referencial(m.tetra.centros[n + quais]))
    no_centro, _normal = haste.distancia(tubo.no_referencial(m.poliedros.centros[n + quais]))
    normais = np.concatenate([normais, normal_do_miolo[:, None]], axis=1)
    return Exatas(n + quais, face[quais], np.concatenate([altura, no_miolo[:, None]], axis=1), -normais @ eixos, no_centro)
