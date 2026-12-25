"""O QUE UM CORTE MOSTRA das células em volta de uma sonda (core/cfd/retalho.py), nos dois planos que são linhas da malha: o que passa pelo eixo do tubo e
pelo da haste, z = 0 no referencial dela (core/cfd/haste.py), e o da seção do tubo pelo eixo da haste, x = 0.

Em cada um há três grades: a casca dos dois lados da haste, da parede por onde ela entra à oposta, e o que está embaixo da ponta, de um lado ao outro dela.
"""
from __future__ import annotations

import numpy as np

from core.cfd import retalho
from core.cfd.retalho import Retalho, Trecho, da_grade
from core.cfd.sonda.malha_sonda import MalhaComSonda


@retalho.no_plano.register
def no_plano(malha: MalhaComSonda, pelo_eixo: bool, _trecho: Trecho | None = None) -> list[Retalho]:
    """`pelo_eixo`: o plano z = 0; senão, o x = 0."""
    c = malha.coluna
    casca, miolo = malha.novos_pontos                                             # (níveis + 1, camadas + 1, em volta, 3), (níveis + 1, n_x + 1, n_x + 1, 3)
    n, volta, meio, abaixo = c.n_x, c.n_em_volta, c.n_x // 2, c.n_niveis - c.ponta
    de, ate = (3 * n + meio, n + meio) if pelo_eixo else (meio, 2 * n + meio)     # o lugar em volta de cada um dos dois lados
    niveis, camadas = np.arange(c.n_niveis)[:, None], np.arange(c.n_fora)
    embaixo, dentro = np.arange(abaixo)[:, None], np.arange(c.n_dentro)

    def fora(j: int) -> np.ndarray:
        """As células dos dois lados do plano na casca de fora, (níveis, camadas, 2)."""
        return ((niveis * c.n_fora + camadas) * volta)[..., None] + np.array([(j - 1) % volta, j])

    def de_dentro(j: int) -> np.ndarray:
        return volta * c.n_fora * c.n_niveis + ((embaixo * c.n_dentro + dentro) * volta)[..., None] + np.array([(j - 1) % volta, j])

    saida = []

    def por(p: np.ndarray, celulas: np.ndarray, parede: list[np.ndarray], haste: np.ndarray) -> None:
        saida.append(da_grade(p, celulas, parede, [haste]) if malha.sonda_no_alvo else da_grade(p, celulas, [*parede, haste], []))

    for j in (de, ate):
        p = casca[:, :c.n_fora + 1, j]
        por(p, fora(j), [p[0], p[-1]], p[:c.ponta + 1, -1])
    no_miolo, i = miolo[c.ponta:, :, meio] if pelo_eixo else miolo[c.ponta:, meio], np.arange(n)
    pares = np.stack([i * n + meio - 1, i * n + meio] if pelo_eixo else [(meio - 1) * n + i, meio * n + i], axis=-1)
    do_miolo = c.n_da_casca + (embaixo * n * n)[..., None] + pares
    lados = [casca[c.ponta:, c.n_fora:, j] for j in (de, ate)]
    p = np.concatenate([lados[0], no_miolo[:, 1:-1], lados[1][:, ::-1]], axis=1)
    por(p, np.concatenate([de_dentro(de), do_miolo, de_dentro(ate)[:, ::-1]], axis=1), [p[-1]], p[0])
    return saida
