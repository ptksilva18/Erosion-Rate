"""OS CAMPOS do escoamento calculado na aba Model: a velocidade e a pressão no corte pelo eixo (core/cfd/plano_corte.py) e a
velocidade na seção do meio do alvo, um quadrilátero por célula, sem alisar as cores.

O QUE CADA COR DIZ. O plano do corte passa entre as células: a cor de cada quadrilátero é a média das duas que se encostam nele, a
interpolação linear do solver num plano de simetria da malha. A seção é uma estação da malha, também entre duas camadas de células: a
média das duas ou, na ponta de um tubo, a da camada que ele tem ali. No corpo de um choke os planos não são linhas da malha: a cor é a da célula que
eles cortam.

A escala vai do menor ao maior valor do que está no papel, e a legenda diz os dois.
"""
from __future__ import annotations

import numpy as np

from core.cfd import desenho_malha, janela_malha, plano_corte, retalho, secao_malha
from core.cfd.dominio import ResultadoCFD
from core.cfd.malha_bloco import Malha
from core.cfd.plano_corte import PlanoDoCorte
from core.cfd.resultado_escoamento import CamposDaMalha
from core.cfd.retalho import PlanoDaSecao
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


def quadrilateros(corte: PlanoDoCorte) -> np.ndarray:
    """(quadriláteros, 4, 2): os cantos de cada um no papel [m]."""
    return np.concatenate([*(_da_grade(corte.papel(i, a, b)) for i, a, b in corte.partes()),
                           *(corte.papel_das_avulsas(r.quadrilateros) for r in corte.retalhos)])


def _da_grade(xy: np.ndarray) -> np.ndarray:
    return np.stack([xy[:-1, :-1], xy[1:, :-1], xy[1:, 1:], xy[:-1, 1:]], axis=2).reshape(-1, 4, 2)


def nas_celulas_do_corte(res: ResultadoCFD, corte: PlanoDoCorte, por_tubo: list[np.ndarray]) -> np.ndarray:
    """(quadriláteros, 2): o que `por_tubo` tem em cada uma das duas células que se encostam em cada um, na ordem de `quadrilateros`."""
    vizinhas = _vizinhas_do_diametro(res.malha.secao, corte.diametro)
    return np.concatenate([*(por_tubo[i][a:b][:, vizinhas].reshape(-1, 2) for i, a, b in corte.partes()),
                           *(por_tubo[-1][r.celulas] for r in corte.retalhos)])


def com_escala(des: Desenho, mapa: Mapa, chave: str, unidade: str) -> None:
    """A faixa de cores embaixo do desenho e os extremos na legenda."""
    pontos = mapa.quadrilateros.reshape(-1, 2)
    (x0, y0), (x1, y1) = pontos.min(axis=0), pontos.max(axis=0)
    largura = max(x1 - x0, LARGURA_MINIMA_ESCALA * (y1 - y0))
    meio, y = (x0 + x1) / 2.0, y0 - FOLGA_ESCALA * largura
    a: Ponto = (float(meio - largura / 2.0), float(y))
    des.add(EscalaCores(a, (float(meio + largura / 2.0), float(y)), float(ESPESSURA_ESCALA * largura), mapa.minimo, mapa.maximo,
                        chave, unidade))
    des.anotar(chave + "_minima", mapa.minimo, unidade, "solver")
    des.anotar(chave + "_maxima", mapa.maximo, unidade, "solver")


def desenhar_corte(res: ResultadoCFD, campos: CamposDaMalha, campo: str) -> Desenho:
    """`campo`: VELOCIDADE ou PRESSAO."""
    corte = plano_corte.do_corte(res)
    cores = nas_celulas_do_corte(res, corte, campos.velocidade if campo == VELOCIDADE else campos.pressao).mean(axis=1)
    mapa = Mapa(quadrilateros(corte), cores, float(cores.min()), float(cores.max()))
    des = Desenho("cfd_campo")
    des.add(mapa, *corte.contorno())
    com_escala(des, mapa, *NOMES[campo])
    des.anotar("des.leg.cfd.desenhado", corte.janela.comprimento(), "m", "malha")
    des.notas += ["des.nota.cfd_campo_corte" if corte.plano else "des.nota.cfd_campo_esticado",
                  *(["des.nota.cfd_corte_projetado"] if corte.projeta else []), *(["des.nota.cfd_pressao"] if campo == PRESSAO else [])]
    return des


def desenhar_secao(res: ResultadoCFD, campos: CamposDaMalha) -> Desenho:
    """A velocidade na seção do meio do alvo, vista como em core/cfd/desenho_malha.py."""
    malha = res.malha
    plano = retalho.plano_da_secao(malha)
    if plano is not None:
        return _numa_fatia(malha, campos, plano)
    i, k = janela_malha.estacao_do_meio(malha)
    tubo = malha.tubos[i]
    pontos, direita, cima = desenho_malha.no_papel_da_secao(tubo, k)
    camadas = campos.velocidade[i][max(k - 1, 0):min(k + 1, tubo.n_ao_longo)]
    da_haste = retalho.no_plano(malha, False) if desenho_malha.na_haste(malha, i, k) else []
    existem = ~np.isnan(camadas).any(axis=0)                 # na caixa de uma sonda a seção é a dos retalhos dela
    cores = np.concatenate([camadas.mean(axis=0)[existem], *(campos.velocidade[-1][r.celulas].mean(axis=1) for r in da_haste)])
    no_papel = [desenho_malha.no_papel(tubo, k, r.quadrilateros) for r in da_haste]
    mapa = Mapa(np.concatenate([pontos[secao_malha.quadrilateros(malha.secao)[existem]], *no_papel]), cores, float(cores.min()), float(cores.max()))
    des = Desenho("cfd_campo")
    raio = float(tubo.raios[k])
    des.add(mapa, Circulo((0.0, 0.0), raio, "parede"), *desenho_malha.da_haste(tubo, k, da_haste),
            *desenho_malha.rotulo_do_lado(malha, i, k, direita, cima, raio))
    com_escala(des, mapa, *NOMES[VELOCIDADE])
    des.notas += ["des.nota.cfd_malha_secao", "des.nota.cfd_campo_secao"]
    return des


def _numa_fatia(malha: Malha, campos: CamposDaMalha, plano: PlanoDaSecao) -> Desenho:
    """A seção que não é uma estação de um tubo."""
    partes = retalho.no_plano(malha, False)
    cores = np.concatenate([campos.velocidade[-1][r.celulas].mean(axis=1) for r in partes])
    mapa = Mapa(np.concatenate([plano.papel(r.quadrilateros) for r in partes]), cores, float(cores.min()), float(cores.max()))
    des = Desenho("cfd_campo")
    des.add(mapa, *desenho_malha.contorno(plano, partes))
    com_escala(des, mapa, *NOMES[VELOCIDADE])
    des.notas += ["des.nota.cfd_secao_choke", "des.nota.cfd_campo_fatia"]
    return des
