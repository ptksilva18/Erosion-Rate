"""A malha do CFD em 3D na aba Model: as faces da parede e as da primeira seção do desenho, com as linhas da malha, dos mesmos pontos
que vão ao solver (core/cfd/malha_bloco.py). A parede-alvo leva o item do alvo, que a tela pinta à parte.

Uma malha com mais de FACES_DESENHO faces de parede sai só em volta do alvo, o que cabe nesse número: a nota diz quanto da linha
ficou fora do desenho, que continua na malha.
"""
from __future__ import annotations

from core.cfd import janela_malha, secao_malha
from core.cfd.dominio import ResultadoCFD
from core.cfd.janela_malha import Janela
from core.geometria import cena3d, grade3d
from core.geometria.cena3d import Cena3D, Rotulo3D

FACES_DESENHO = 400_000       # o que uma placa de vídeo comum gira sem travar; a malha não tem esse limite
FOCO_D = 1.0                  # quanto a vista ajustada mostra além do alvo, em diâmetros


def cena_malha(res: ResultadoCFD, maximo: int = FACES_DESENHO) -> Cena3D:
    malha = res.malha
    janela = janela_malha.em_volta_do_alvo(malha, max(1, maximo // malha.secao.n_volta))
    cena = Cena3D("cfd_malha", res.caso.d)
    trechos = janela.trechos()
    faces = secao_malha.quadrilateros(malha.secao)
    for t, a, b in [*trechos, *((c, 0, malha.tubos[c].n_ao_longo) for c in janela.cegas())]:
        tubo = malha.tubos[t]
        for i, f, item in ((a, min(tubo.alvo0, b), None), (max(a, tubo.alvo0), min(tubo.alvo1, b), res.alvo.item),
                           (max(tubo.alvo1, a), b, None)):
            if f > i:
                cena.grades.append(grade3d.tubo(tubo.secoes(slice(i, f + 1), aneis=1), item))
        if tubo.cego:                       # o fundo, com a normal para fora do tubo
            cena.grades.append(grade3d.de_quadrilateros(tubo.secoes(slice(-1, None))[0], faces,
                                                        res.alvo.item if tubo.fundo_alvo else None))
    primeiro, a, _b = trechos[0]
    # a seção de montante do desenho, também com a normal para fora: a ordem dos cantos ao contrário
    cena.grades.append(grade3d.de_quadrilateros(malha.tubos[primeiro].secoes(slice(a, a + 1))[0], faces[:, ::-1], None))
    por_o_resto(cena, res, janela)
    cena.notas[:0] = [("des3d.nota.cfd_malha", ()), ("des.nota.cfd_malha_prevista", ())]
    return cena


def por_o_resto(cena: Cena3D, res: ResultadoCFD, janela: Janela) -> None:
    """O que não é a parede: o foco, a entrada e a saída, os eixos e a nota da parte que ficou de fora do desenho."""
    malha = res.malha
    dom, linha = malha.dominio, malha.dominio.linha
    # a vista ajustada mostra o alvo: com a linha inteira à vista, as linhas da malha cobrem o tubo
    raio = max([(dom.s1_alvo - dom.s0_alvo) / 2.0, *(float(tubo.estacoes[-1]) for tubo in malha.tubos if tubo.fundo_alvo)])
    cena.foco = (linha.ponto((dom.s0_alvo + dom.s1_alvo) / 2.0), raio + FOCO_D * res.caso.d)
    if janela.a == 0:
        cena.rotulos.append(Rotulo3D(linha.ponto(0.0), "des.cfd.entrada"))
    if janela.b == malha.n_ao_longo:
        cena.rotulos.append(Rotulo3D(linha.ponto(linha.comprimento), "des.cfd.saida"))
    if not janela.inteira:
        cena.notas.append(("des3d.nota.cfd_malha_parte", (("desenhado", janela.comprimento()), ("total", linha.comprimento))))
    cena3d.por_eixos(cena, linha.comprimento)
