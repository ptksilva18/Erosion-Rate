"""A malha do CFD em 3D na aba Model: as faces da parede e as da primeira seção do desenho, com as linhas da malha, dos mesmos pontos
que vão ao solver (core/cfd/malha_bloco.py). A parede-alvo leva o item do alvo, que a tela pinta à parte. A haste de uma sonda sai como ela é na malha.

Uma malha com mais de FACES_DESENHO faces de parede sai só em volta do alvo, o que cabe nesse número: a nota diz quanto da linha
ficou fora do desenho, que continua na malha.
"""
from __future__ import annotations

import numpy as np

from core.cfd import janela_malha, secao_malha
from core.cfd.dominio import ResultadoCFD
from core.cfd.janela_malha import Janela
from core.geometria import cena3d, grade3d
from core.geometria.cena3d import Cena3D, Rotulo3D

FACES_DESENHO = 400_000       # o que uma placa de vídeo comum gira sem travar; a malha não tem esse limite
FOCO_D = 1.0                  # quanto a vista ajustada mostra além do alvo, em diâmetros
FOCO_CHOKE_D = 0.25           # e além do corpo de um choke, em que o que se quer ver está dentro


def cena_malha(res: ResultadoCFD, maximo: int = FACES_DESENHO) -> Cena3D:
    malha = res.malha
    janela = janela_malha.em_volta_do_alvo(malha, max(1, maximo // malha.faces_por_estacao))
    cena = Cena3D("cfd_malha", res.caso.d)
    trechos = janela.trechos()
    faces = secao_malha.quadrilateros(malha.secao)
    for t, a, b in [*trechos, *((c, 0, malha.tubos[c].n_ao_longo) for c in janela.cegas())]:
        tubo = malha.tubos[t]
        for i, f, item in ((a, min(tubo.alvo0, b), None), (max(a, tubo.alvo0), min(tubo.alvo1, b), res.alvo.item),
                           (max(tubo.alvo1, a), b, None)):
            if f > i:
                cena.grades.append(grade3d.tubo(tubo.secoes(slice(i, f + 1), aneis=1), item, malha.existem(t)[i:f]))
        if tubo.cego:                       # o fundo, com a normal para fora do tubo
            cena.grades.append(grade3d.de_quadrilateros(tubo.secoes(slice(-1, None))[0], faces,
                                                        res.alvo.item if tubo.fundo_alvo else None))
    cena.grades += [grade3d.soltos(cantos, res.alvo.item if no_alvo else None) for cantos, _quais, no_alvo in paredes_avulsas(janela)]
    primeiro, a, _b = trechos[0]
    # a seção de montante do desenho, também com a normal para fora: a ordem dos cantos ao contrário
    cena.grades.append(grade3d.de_quadrilateros(malha.tubos[primeiro].secoes(slice(a, a + 1))[0], faces[:, ::-1], None))
    por_o_resto(cena, res, janela)
    aberta(cena, res)
    cena.notas[:0] = [("des3d.nota.cfd_malha", ()), ("des.nota.cfd_malha_prevista", ())]
    return cena


def paredes_avulsas(janela: Janela) -> list[tuple[np.ndarray, slice | np.ndarray, bool]]:
    """As de core/cfd/malha_bloco.Malha.paredes_avulsas que estão na janela."""
    return janela.malha.paredes_avulsas_em(janela.trechos()) if janela.com_avulsas else []


def aberta(cena: Cena3D, res: ResultadoCFD) -> None:
    """Num alvo que está dentro do tubo, uma sonda ou a guarnição de um choke, a parede da frente não se desenha, e a vista ajustada olha para ele."""
    frente = res.malha.frente_de_dentro
    if frente is not None:
        cena.por_dentro, cena.frente = True, frente


def por_o_resto(cena: Cena3D, res: ResultadoCFD, janela: Janela) -> None:
    """O que não é a parede: o foco, a entrada e a saída, os eixos e a nota da parte que ficou de fora do desenho."""
    malha = res.malha
    dom, linha = malha.dominio, malha.dominio.linha
    # a vista ajustada mostra o alvo: com a linha inteira à vista, as linhas da malha cobrem o tubo
    raio = max([(dom.s1_alvo - dom.s0_alvo) / 2.0, *(float(tubo.estacoes[-1]) for tubo in malha.tubos if tubo.fundo_alvo)])
    no_choke = any(c.choke is not None and dom.s0_alvo <= c.s_no <= dom.s1_alvo for c in dom.componentes)
    cena.foco = (linha.ponto((dom.s0_alvo + dom.s1_alvo) / 2.0), raio + (FOCO_CHOKE_D if no_choke else FOCO_D) * res.caso.d)
    if janela.a == 0:
        cena.rotulos.append(Rotulo3D(linha.ponto(0.0), "des.cfd.entrada"))
    if janela.b == malha.n_ao_longo:
        cena.rotulos.append(Rotulo3D(linha.ponto(linha.comprimento), "des.cfd.saida"))
    if not janela.inteira:
        cena.notas.append(("des3d.nota.cfd_malha_parte", (("desenhado", janela.comprimento()), ("total", linha.comprimento))))
    cena3d.por_eixos(cena, linha.comprimento)
