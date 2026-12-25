"""A EROSÃO e OS CAMINHOS DAS PARTÍCULAS em 3D, na aba Model.

O MAPA pinta cada face da parede pela erosão no disco em volta dela (core/cfd/disco_erosao.py), a mesma medida do pico: a cor da ponta de cima da
faixa é o número da aba Results, também com as cores suaves. Os pontos de maior erosão levam o número deles, que se vê também quando estão do outro
lado do tubo.

OS CAMINHOS são as linhas de algumas partículas (core/cfd/trajetorias.py), cada pedaço com a cor da velocidade média nas duas pontas dele. A
parede que fica na frente de quem olha não se desenha, e o tubo aparece aberto para o lado de cá, em qualquer ângulo.
"""
from __future__ import annotations

import numpy as np

from core.cfd import cena_campos, cena_malha, resultado_areia, vista_do_pico
from core.cfd.dominio import ResultadoCFD
from core.cfd.pontos_erosao import PontoErosao
from core.cfd.resultado_areia import MapaErosao
from core.cfd.superficie import Superficie
from core.cfd.trajetorias import Trajetorias
from core.dnv.componentes import saidas
from core.geometria.cena3d import Cena3D, Escala3D, Marca3D, Rotulo3D, Trilhas3D
from core.geometria.exibicao import Exibicao

EROSAO = "des.leg.cfd.erosao"
VELOCIDADE = "des.leg.cfd.velocidade_areia"


def cena_mapa(res: ResultadoCFD, parede: Superficie, mapa: MapaErosao, pontos: tuple[PontoErosao, ...],
              exibicao: Exibicao = Exibicao(), maximo: int = cena_malha.FACES_DESENHO) -> Cena3D:
    em_mm_ton = parede.na_parede(saidas.mm_por_ton(mapa.no_disco))
    cena = cena_campos.cena_pintada(res, em_mm_ton, EROSAO, "mm/ton", exibicao, maximo)
    for i, p in enumerate(pontos, start=1):
        cena.marcas.append(Marca3D(p.lugar, None))
        cena.rotulos.append(Rotulo3D(p.lugar, "des.cfd.ponto_erosao", (("n", i),)))
    cena.marcas_pequenas = True
    cena.notas[0] = ("des3d.nota.cfd_mapa", (("d", resultado_areia.disco_d(res)),))       # no lugar da de um valor calculado na face
    if pontos:
        do_pico = int(np.argmax(mapa.no_disco))
        if not cena.por_dentro:
            cena.frente = tuple(parede.normais[do_pico].tolist())                            # o pico à vista
        elif not res.malha.sonda_no_alvo:                                                    # o de uma sonda já olha para a ponta dela
            cena.olhar = vista_do_pico.direcao(parede, mapa.no_disco)                        # num choke, o obturador e a gaiola podem tapá-lo
        cena.notas.append(("des3d.nota.cfd_mapa_pontos", ()))
    return cena


def cena_caminhos(res: ResultadoCFD, caminhos: Trajetorias, exibicao: Exibicao = Exibicao(), maximo: int = cena_malha.FACES_DESENHO) -> Cena3D:
    cena, janela = cena_campos.cena_da_parede(res, maximo)
    cena.por_dentro = True
    ultimos = caminhos.comeco[1:] - 1                                # nenhum pedaço liga uma partícula à seguinte
    de = np.setdiff1d(np.arange(len(caminhos.pontos)), ultimos)
    pares = np.stack([caminhos.pontos[de], caminhos.pontos[de + 1]], axis=1)
    velocidade = (caminhos.velocidade[de] + caminhos.velocidade[de + 1]) / 2.0
    cena.trilhas = Trilhas3D(pares, velocidade)
    cena.escala = Escala3D(exibicao.faixa.em(velocidade), VELOCIDADE, "m/s", (float(velocidade.min()), float(velocidade.max())))
    cena_malha.por_o_resto(cena, res, janela)
    cena.notas[:0] = [("des3d.nota.cfd_caminhos", (("n", len(caminhos)),)), *((chave, ()) for chave in exibicao.notas(cena.escala.faixa)[1:])]
    return cena
