"""LEVAR UM ESCOAMENTO DE UMA MALHA A OUTRA da mesma análise, para a conta partir dele: a malha nova é a de antes com a saída mais longe
(execucao/simular.py, quando o fluido volta por ela).

As duas começam na mesma entrada, com a mesma seção: a célula nova toma os valores da célula de antes que está no mesmo lugar da seção,
no mesmo tubo e à mesma distância do começo dele (a do meio de célula mais perto). Além da saída de antes valem os da última seção, com
a velocidade girada com o tubo: ela vai pelas componentes dela na direção do tubo e nas duas da seção (core/cfd/varredura.py). Uma perna
cega que não existia começa parada. É só o começo da conta: o que ela dá no fim não depende dele.

NUMA MALHA COM UMA SONDA OU COM UM CHOKE, as células que não são dos tubos são as mesmas nas duas e levam os valores como estão. Uma célula nova que cai no
lugar das que saíram dos tubos leva os da estação inteira mais perto. As da carcaça de um duto flexível vão até à saída: com ela mais longe são outras, e a
conta parte do zero.
"""
from __future__ import annotations

import numpy as np

from core.cfd import ordem_celulas
from core.cfd.malha_bloco import Malha
from core.cfd.malha_tubo import Tubo


def _meios(tubo: Tubo) -> np.ndarray:
    return (tubo.estacoes[:-1] + tubo.estacoes[1:]) / 2.0


def _direcoes(tubo: Tubo, s: np.ndarray) -> np.ndarray:
    """(n, 3, 3): em linhas, a direção do tubo e as duas da seção em cada s."""
    return tubo.varredura.triedros(s)[:, 1:]


def _sem_buracos(valores: np.ndarray, quais: np.ndarray) -> np.ndarray:
    """Os das estações `quais`; onde a célula não existe, com nan, os da estação inteira mais perto."""
    saida, vazias = valores[quais], np.isnan(valores).reshape(*valores.shape[:2], -1).any(axis=2)
    if vazias.any():
        inteiras = np.flatnonzero(~vazias.any(axis=1))
        perto = inteiras[np.abs(inteiras[:, None] - quais).argmin(axis=0)]
        saida[vazias[quais]] = valores[perto][vazias[quais]]
    return saida


def transportar(de: Malha, para: Malha, campos: dict[str, np.ndarray]) -> dict[str, np.ndarray] | None:
    """Os `campos` por célula de `de`, na ordem do solver, como campos por célula de `para`. None quando a seção das duas não é a
    mesma, ou as células fora dos tubos, e a conta tem de partir do zero."""
    if de.secao != para.secao or len(de.fora_dos_tubos[0]) != len(para.fora_dos_tubos[0]):
        return None
    antes, depois = ordem_celulas.lugares(de), ordem_celulas.lugares(para)
    arrumados = {nome: antes.em_ordem(de, valores) for nome, valores in campos.items()}
    # o tubo de antes de cada tubo novo: na linha, na ordem dela; as pernas cegas, na ordem dos tês
    da_linha = list(range(min(de.n_na_linha, para.n_na_linha)))
    pares = {i: i for i in da_linha}
    pares.update({nova.cega: velha.cega for velha, nova in zip(de.tes, para.tes)})
    ultimo = de.n_na_linha - 1                                    # o que acabava na saída
    saida: dict[str, list[np.ndarray]] = {nome: [] for nome in campos}
    for i, tubo in enumerate(para.tubos):
        s = _meios(tubo)
        fonte = pares.get(i, ultimo)
        velho = de.tubos[fonte]
        if i in pares:
            meios = _meios(velho)
            quais = np.searchsorted((meios[:-1] + meios[1:]) / 2.0, s)            # o mais perto
        else:                                                    # um tubo depois da saída de antes
            quais = np.full(len(s), velho.n_ao_longo - 1)
        parado = tubo.cego and i not in pares
        giro = np.einsum("kai,kaj->kij", _direcoes(velho, _meios(velho))[quais], _direcoes(tubo, s))
        for nome, tubos in arrumados.items():
            valores = _sem_buracos(tubos[fonte], quais)
            if valores.ndim == 3:
                valores = np.zeros_like(valores) if parado else np.einsum("kci,kij->kcj", valores, giro)
            saida[nome].append(valores)
    for nome, tubos in arrumados.items():
        saida[nome] += tubos[len(de.tubos):]
    return {nome: depois.no_solver(tubos) for nome, tubos in saida.items()}
