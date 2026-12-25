"""A PAREDE GASTA em 3D na aba Model: a de um instante da conta em que ela recua (core/cfd/parede_no_tempo.py), na forma dela, cada face com a cor da
profundidade. A faixa de cores é a mesma em todos os instantes, de zero à maior do último: passar de um para o outro mostra a cova a crescer.

A câmera olha para o lugar que acaba mais fundo, em todos os instantes.
"""
from __future__ import annotations

from core.cfd import cena_campos, cena_malha, vista_do_pico
from core.cfd.parede_no_tempo import ParedeNoTempo
from core.cfd.recuo import MM
from core.geometria.cena3d import Cena3D, Marca3D, Rotulo3D
from core.geometria.exibicao import Exibicao

PROFUNDIDADE = "des.leg.cfd.profundidade"


def cena_profundidade(p: ParedeNoTempo, k: int, exibicao: Exibicao = Exibicao(), maximo: int = cena_malha.FACES_DESENHO) -> Cena3D:
    parede, conta = p.projeto.parede, p.conta(k)
    da_face, *extremos = (parede.na_parede(p.fundo(i) / MM) for i in (k, 0, p.ultimo))
    cena = cena_campos.cena_pintada(conta, da_face, PROFUNDIDADE, "mm", exibicao, maximo, tambem=tuple(extremos))
    fundo = p.gravado.etapas[-1].mais_fundo
    onde = tuple(p.superficie(k).centros[fundo.face].tolist())
    cena.marcas.append(Marca3D(onde, None))
    cena.rotulos.append(Rotulo3D(onde, "des.cfd.mais_fundo"))
    cena.marcas_pequenas = True
    if not cena.por_dentro:
        cena.frente = tuple(parede.normais[fundo.face].tolist())
    elif not conta.malha.sonda_no_alvo:                                   # como no mapa da erosão (core/cfd/cena_erosao.py)
        cena.olhar = vista_do_pico.direcao(parede, p.fundo(p.ultimo))
    cena.notas[0] = ("des3d.nota.cfd_recuo", ())                          # no lugar da de um valor calculado na face
    return cena
