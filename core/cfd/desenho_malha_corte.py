"""O CORTE da malha pelo eixo na aba Model: as células por um plano que passa pela linha de centro (core/cfd/plano_corte.py), em volta
do alvo, com a parede do alvo marcada. Ele sai dos pontos da malha calculada, os mesmos que vão ao solver: não é preciso tê-la
gerado.
"""
from __future__ import annotations

from core.cfd import plano_corte, retalho
from core.cfd.desenho_malha import em_pontos, legenda
from core.cfd.dominio import ResultadoCFD
from core.geometria.primitivas import Desenho, Tracado


def desenhar_corte(res: ResultadoCFD) -> Desenho:
    corte = plano_corte.do_corte(res)
    linhas = []
    for parte in corte.partes():
        i, a, b, _fora = parte
        xy = corte.papel(parte)                                                     # (estações, pontos do diâmetro, 2)
        # num tubo que começa num tê a primeira estação já saiu com o tubo que acaba nele
        comeca = 1 if a == 0 and res.malha.tubos[i].comeco is not None and corte.plano else 0
        linhas += [em_pontos(xy[k]) for k in range(comeca, b - a + 1)]
        linhas += [em_pontos(xy[:, j]) for j in range(1, xy.shape[1] - 1)]
    for r in corte.retalhos:
        linhas += [em_pontos(corte.papel_das_avulsas(linha)) for linha in r.linhas]
    des = Desenho("cfd_malha_corte")
    des.add(Tracado(tuple(linhas)), *corte.contorno())
    legenda(des, res.malha)
    des.anotar("des.leg.cfd.desenhado", corte.janela.comprimento(), "m", "malha")
    des.notas += ["des.nota.cfd_malha_corte" if corte.plano else "des.nota.cfd_malha_esticada",
                  *(["des.nota.cfd_corte_projetado"] if corte.projeta else []), *retalho.notas_do_solido(corte.retalhos), "des.nota.cfd_malha_prevista"]
    return des
