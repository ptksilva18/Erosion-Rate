"""O QUE UM CORTE MOSTRA das células da carcaça enrolada (core/cfd/retalho.py), que tomam os anéis de fora do tubo:

O PELO EIXO é uma linha da malha: os dois lados do diâmetro são dois passos em volta, e neles o corte das tiras é o do molde (core/cfd/carcaca/lugar.py). Num
plano em que um vão começa ou acaba (core/cfd/carcaca/enrolado.py) os dois lados não têm as mesmas células: o desenho mostra as do lado para onde κ cresce.

O DA SEÇÃO, perpendicular ao eixo na estação do meio do alvo, atravessa a hélice, e não é uma linha da malha: as células saem cortadas (core/cfd/fatia.py). O
miolo do tubo tem ali uma estação, com os pontos do encontro nela.
"""
from __future__ import annotations

import numpy as np

from core.cfd import fatia, janela_malha, retalho, tetraedros
from core.cfd.carcaca.enrolado import FECHO, LADO_0
from core.cfd.carcaca.malha_carcaca import MalhaComCarcaca
from core.cfd.malha_bloco import FACES_DO_HEXAEDRO
from core.cfd.retalho import Retalho, Trecho

PERTO = 2                      # a quantas tiras do plano da seção se procuram as células que ele corta


@retalho.no_plano.register
def no_plano(malha: MalhaComCarcaca, pelo_eixo: bool, trecho: Trecho | None = None) -> list[Retalho]:
    if not pelo_eixo:
        return _da_secao(malha)
    de, ate = next(((a, b) for i, a, b in trecho.estacoes if i == malha.na_carcaca), (0, 0))
    n = malha.secao.n_volta
    return [_num_passo(malha, (trecho.quarto * (n // 4) + lado) % n, de, ate) for lado in (0, n // 2)]


# ---- o corte pelo eixo -----------------------------------------------------------------------------------------------------------------------------------
def _num_passo(malha: MalhaComCarcaca, ponto: int, de: int, ate: int) -> Retalho:
    """O da metade do plano que passa pelo `ponto` da parede da seção, entre as estações `de` e `ate` do tubo."""
    x, t = malha.enrolado, malha.enrolado.encaixe
    nos, lado = malha.celulas[malha.n_dos_tubos:], np.arange(4) + (4 if x.do_avesso else 0)               # a face de κ, na ordem do molde
    tabela = np.concatenate([np.column_stack([x.da_moldura, np.zeros(len(x.da_moldura), dtype=np.int64)]),
                             np.column_stack([x.do_recheio, np.zeros(len(x.do_recheio), dtype=np.int64), np.ones(len(x.do_recheio), dtype=np.int64)])])
    kappa, e, j, _r, no_vao = tabela.T
    coluna = np.where(no_vao == 1, x.molde.n_faixa, j)

    def quais(mais: int) -> np.ndarray:
        """As células cuja face em κ + `mais` está no plano, e no trecho."""
        q = np.stack([x.coluna(kappa + mais, e, coluna + dj) for dj in (0, 1)])
        dentro = (np.clip(q, 0, t.estacoes)[0] != np.clip(q, 0, t.estacoes)[1])
        estacao = t.k0 + (t.estacoes - q[1] if t.ao_contrario else q[0])
        return np.flatnonzero(((t.giro * (kappa + mais) - ponto) % t.n_volta == 0) & dentro & (estacao >= de) & (estacao < ate))

    depois, antes = quais(0), quais(1)
    chaves = [np.ravel_multi_index((kappa[c] + mais - x.kappas[0], *tabela[c, 1:].T), (x.kappas[1] - x.kappas[0] + 2, *(tabela[:, 1:].max(axis=0) + 1)))
              for c, mais in ((depois, 0), (antes, 1))]
    ordem = np.argsort(chaves[1])
    onde = np.minimum(np.searchsorted(chaves[1][ordem], chaves[0]), len(ordem) - 1)
    do_outro_lado = antes[ordem][onde]
    pares = np.stack([np.where(chaves[1][ordem][onde] == chaves[0], do_outro_lado, depois), depois], axis=1)
    pontos, faces = malha.pontos(), nos[depois][:, lado]
    # ---- cada linha está em duas faces, e conta-se uma vez
    arestas = np.sort(np.stack([faces, np.roll(faces, -1, axis=1)], axis=2).reshape(-1, 2), axis=1)
    arestas = np.unique(arestas[arestas[:, 0] != arestas[:, 1]], axis=0)
    # ---- a parede
    na_parede = x.parede[:, 2] != FECHO
    celula, face = x.parede[na_parede, 0], x.parede[na_parede, 1]
    numero = np.full(len(tabela), -1)
    numero[depois] = np.arange(len(depois))
    aqui = numero[celula] >= 0
    linhas, k = faces[numero[celula[aqui]]], face[aqui] - LADO_0
    i = np.arange(len(k))
    linhas, no_alvo = pontos[np.stack([linhas[i, k], linhas[i, (k + 1) % 4]], axis=1)], malha.avulsa_no_alvo[na_parede][aqui]
    return Retalho(list(pontos[arestas]), pontos[faces], pares, list(linhas[~no_alvo]), list(linhas[no_alvo]))


# ---- a seção ----------------------------------------------------------------------------------------------------------------------------------------------
def _da_secao(malha: MalhaComCarcaca) -> list[Retalho]:
    x, (i, k) = malha.enrolado, janela_malha.estacao_do_meio(malha)
    tubo, (_tubo, estacao) = malha.tubos[i], malha.fora_dos_tubos
    centro, tangente, _e1, _e2 = tubo.varredura.triedros(tubo.estacoes[k:k + 1])[0]
    perto = np.flatnonzero(np.abs(estacao - k) <= PERTO * x.m)
    celulas = malha.celulas[malha.n_dos_tubos:][perto]
    f = fatia.cortar(malha.pontos(), celulas, centro, tangente)
    lados, celula, face = f.segmentos()
    na_parede = malha.borda_das_avulsas[perto[celula], face] <= tetraedros.PAREDE
    dentro = np.flatnonzero(~na_parede)
    nos = np.sort(celulas[celula[dentro, None], FACES_DO_HEXAEDRO[face[dentro]]], axis=1)
    _nos, primeiro = np.unique(nos, axis=0, return_index=True)
    quadrilateros, donas = f.quadrilateros()
    donas = perto[donas]
    return [Retalho(list(lados[dentro[primeiro]]), quadrilateros, np.stack([donas, donas], axis=1), [], list(lados[na_parede]))]
