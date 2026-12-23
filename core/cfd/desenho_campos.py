"""OS CAMPOS do escoamento calculado na aba Model: a velocidade e a pressão no corte pelo eixo (core/cfd/plano_corte.py) e a
velocidade na seção do meio do alvo, um quadrilátero por célula, sem alisar as cores.

O QUE CADA COR DIZ. O plano do corte passa entre as células: a cor de cada quadrilátero é a média das duas que se encostam nele, a
interpolação linear do solver num plano de simetria da malha. A seção é uma estação da malha, também entre duas camadas de células: a
média das duas ou, na ponta de um tubo, a da camada que ele tem ali.

A escala vai do menor ao maior valor do que está no papel, e a legenda diz os dois.
"""
from __future__ import annotations

import numpy as np

from core.cfd import desenho_malha, janela_malha, plano_corte, secao_malha
from core.cfd.dominio import ResultadoCFD
from core.cfd.resultado_escoamento import CamposDaMalha
from core.cfd.secao_malha import Secao
from core.geometria.primitivas import Circulo, Desenho, EscalaCores, Mapa, Ponto

ESPESSURA_ESCALA = 0.03       # a da faixa de cores, em fração da largura dela
FOLGA_ESCALA = 0.12           # a distância do desenho a ela, idem
LARGURA_MINIMA_ESCALA = 0.6   # um desenho mais alto que largo: a faixa tem pelo menos esta fração da altura dele
VELOCIDADE, PRESSAO = "velocidade", "pressao"
# o campo → (a chave do nome dele, a unidade)
NOMES = {VELOCIDADE: ("des.leg.cfd.velocidade", "m/s"), PRESSAO: ("des.leg.cfd.pressao", "Pa")}


def _vizinhas_do_diametro(s: Secao, diametro: np.ndarray) -> np.ndarray:
    """(segmentos do diâmetro, 2): as duas células da seção que se encostam em cada um."""
    donas: dict[tuple[int, int], list[int]] = {}
    for celula, cantos in enumerate(secao_malha.quadrilateros(s).tolist()):
        for a, b in zip(cantos, cantos[1:] + cantos[:1]):
            donas.setdefault((min(a, b), max(a, b)), []).append(celula)
    return np.array([donas[min(a, b), max(a, b)] for a, b in zip(diametro.tolist(), diametro[1:].tolist())], dtype=np.int64)


def _com_escala(des: Desenho, mapa: Mapa, campo: str) -> None:
    """A faixa de cores embaixo do desenho e os extremos na legenda."""
    pontos = mapa.quadrilateros.reshape(-1, 2)
    (x0, y0), (x1, y1) = pontos.min(axis=0), pontos.max(axis=0)
    largura = max(x1 - x0, LARGURA_MINIMA_ESCALA * (y1 - y0))
    meio, y = (x0 + x1) / 2.0, y0 - FOLGA_ESCALA * largura
    chave, unidade = NOMES[campo]
    a: Ponto = (float(meio - largura / 2.0), float(y))
    des.add(EscalaCores(a, (float(meio + largura / 2.0), float(y)), float(ESPESSURA_ESCALA * largura), mapa.minimo, mapa.maximo,
                        chave, unidade))
    des.anotar(chave + "_minima", mapa.minimo, unidade, "solver")
    des.anotar(chave + "_maxima", mapa.maximo, unidade, "solver")


def desenhar_corte(res: ResultadoCFD, campos: CamposDaMalha, campo: str) -> Desenho:
    """`campo`: VELOCIDADE ou PRESSAO."""
    corte = plano_corte.do_corte(res)
    vizinhas = _vizinhas_do_diametro(res.malha.secao, corte.diametro)
    do_campo = campos.velocidade if campo == VELOCIDADE else campos.pressao
    quadrilateros, valores = [], []
    for i, a, b in corte.partes():
        xy = corte.papel(i, a, b)
        quadrilateros.append(np.stack([xy[:-1, :-1], xy[1:, :-1], xy[1:, 1:], xy[:-1, 1:]], axis=2).reshape(-1, 4, 2))
        valores.append(do_campo[i][a:b][:, vizinhas].mean(axis=2).reshape(-1))
    cores = np.concatenate(valores)
    mapa = Mapa(np.concatenate(quadrilateros), cores, float(cores.min()), float(cores.max()))
    des = Desenho("cfd_campo")
    des.add(mapa, *corte.contorno())
    _com_escala(des, mapa, campo)
    des.anotar("des.leg.cfd.desenhado", corte.janela.comprimento(), "m", "malha")
    des.notas += ["des.nota.cfd_campo_corte" if corte.plano else "des.nota.cfd_campo_esticado",
                  *(["des.nota.cfd_pressao"] if campo == PRESSAO else [])]
    return des


def desenhar_secao(res: ResultadoCFD, campos: CamposDaMalha) -> Desenho:
    """A velocidade na seção do meio do alvo, vista como em core/cfd/desenho_malha.py."""
    malha = res.malha
    i, k = janela_malha.estacao_do_meio(malha)
    tubo = malha.tubos[i]
    pontos, direita, cima = desenho_malha.no_papel_da_secao(tubo, k)
    camadas = campos.velocidade[i][max(k - 1, 0):min(k + 1, tubo.n_ao_longo)]
    cores = camadas.mean(axis=0)
    mapa = Mapa(pontos[secao_malha.quadrilateros(malha.secao)], cores, float(cores.min()), float(cores.max()))
    des = Desenho("cfd_campo")
    raio = float(tubo.raios[k])
    des.add(mapa, Circulo((0.0, 0.0), raio, "parede"), *desenho_malha.rotulo_do_lado(malha, i, k, direita, cima, raio))
    _com_escala(des, mapa, VELOCIDADE)
    des.notas += ["des.nota.cfd_malha_secao", "des.nota.cfd_campo_secao"]
    return des
