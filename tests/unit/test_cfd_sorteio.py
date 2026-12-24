"""OS NÚMEROS SORTEADOS (core/cfd/sorteio.py): o gerador contra os valores que os autores dele publicaram, e cada sorteio, o de um grão só."""
from __future__ import annotations

import numpy as np
import pytest

from core.cfd import sorteio


@pytest.mark.parametrize("contador, chave, certo", [
    ((0, 0, 0, 0), (0, 0), (0x6627E8D5, 0xE169C58D, 0xBC57AC4C, 0x9B00DBD8)),
    ((0xFFFFFFFF,) * 4, (0xFFFFFFFF,) * 2, (0x408F276D, 0x41C83B0E, 0xA20BC7C6, 0x6D5451FD)),
    ((0x243F6A88, 0x85A308D3, 0x13198A2E, 0x03707344), (0xA4093822, 0x299F31D0), (0xD16CFE09, 0x94FDCCEB, 0x5001E420, 0x24126EA1))])
def test_os_valores_publicados(contador, chave, certo):
    """Os três vetores de prova do Philox 4x32-10, na biblioteca dos autores (Random123, kat_vectors)."""
    saiu = sorteio.philox(np.array(contador)[:, None], np.array(chave)[:, None])
    assert saiu[:, 0].tolist() == list(certo)


def test_os_uniformes_e_as_normais():
    n = 100_000
    grao, vez = np.arange(1, n + 1), np.zeros(n, dtype=np.int64)
    u, z = sorteio.uniformes(sorteio.RICOCHETE, grao, vez), sorteio.normais(sorteio.TURBULENCIA, grao, vez)
    assert u.shape == z.shape == (4, n) and u.min() > 0.0 and u.max() < 1.0
    for x in u:
        conta = np.histogram(x, 50, (0.0, 1.0))[0]
        assert ((conta - n / 50) ** 2).sum() / (n / 50) < 90.0                    # χ² de 49 graus de liberdade: passa disso uma vez em 3000
    assert np.abs(z.mean(axis=1)).max() < 4.0 / n ** 0.5 and np.abs(z.var(axis=1) - 1.0).max() < 4.0 * (2.0 / n) ** 0.5
    assert np.abs((z ** 4).mean(axis=1) - 3.0).max() < 4.0 * (96.0 / n) ** 0.5
    juntos = np.corrcoef(np.concatenate([u, z]))
    assert np.abs(juntos - np.eye(8)).max() < 5.0 / n ** 0.5


def test_o_sorteio_e_do_grao_e_da_vez():
    """O mesmo com quem for que o grão se calcule, e outro em cada vez, em cada tentativa e em cada coisa que se sorteia."""
    grao, vez = np.arange(1, 501), np.arange(500) % 7
    todos = sorteio.normais(sorteio.FACETA, grao, vez, 3)
    mistura = np.random.default_rng(1).permutation(500)
    assert np.array_equal(sorteio.normais(sorteio.FACETA, grao[mistura], vez[mistura], 3), todos[:, mistura])
    assert np.array_equal(sorteio.normais(sorteio.FACETA, grao[40:41], vez[40:41], 3), todos[:, 40:41])
    outros = [sorteio.normais(sorteio.FACETA, grao, vez + 7, 3), sorteio.normais(sorteio.FACETA, grao, vez, 4),
              sorteio.normais(sorteio.ESCOLHA, grao, vez, 3), sorteio.normais(sorteio.FACETA, grao + 500, vez, 3)]
    assert all(not (x == todos).any() for x in outros)
