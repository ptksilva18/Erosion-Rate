"""OS CAMPOS do escoamento calculado na aba Model: a velocidade e a pressão no corte pelo eixo (core/cfd/plano_corte.py) e a
velocidade na seção do meio do alvo, um quadrilátero por célula.

O QUE CADA COR DIZ. O plano do corte passa entre as células: o valor de cada quadrilátero é a média das duas que se encostam nele, a
interpolação linear do solver num plano de simetria da malha. A seção é uma estação da malha, também entre duas camadas de células: a
média das duas ou, na ponta de um tubo, a da camada que ele tem ali. No corpo de um choke os planos não são linhas da malha: o valor é o da célula que
eles cortam. Com as cores suaves (core/geometria/suave.py) esse é o valor no meio do quadrilátero, e a velocidade na parede é zero, a condição do solver
nela; sem elas, o quadrilátero tem uma cor só.

A escala vai do menor ao maior valor do que está no papel, ou é a que o usuário escolheu; a legenda diz o menor e o maior do papel.
"""
from __future__ import annotations

import numpy as np

from core.cfd import desenho_malha, janela_malha, plano_corte, retalho, secao_malha
from core.cfd.dominio import ResultadoCFD
from core.cfd.faces_no_papel import FacesNoPapel, numeradas, pontos_de
from core.cfd.malha_bloco import Malha
from core.cfd.plano_corte import PlanoDoCorte
from core.cfd.resultado_escoamento import CamposDaMalha
from core.cfd.retalho import PlanoDaSecao
from core.cfd.secao_malha import Secao
from core.geometria.exibicao import Exibicao
from core.geometria.primitivas import Circulo, Desenho, EscalaCores, Mapa, Ponto, Tracado

ESPESSURA_ESCALA = 0.03       # a da faixa de cores, em fração da largura dela
FOLGA_ESCALA = 0.12           # a distância do desenho a ela, idem
LARGURA_MINIMA_ESCALA = 0.6   # um desenho mais alto que largo: a faixa tem pelo menos esta fração da altura dele
VELOCIDADE, PRESSAO = "velocidade", "pressao"
# o campo → (a chave do nome dele, a unidade)
NOMES = {VELOCIDADE: ("des.leg.cfd.velocidade", "m/s"), PRESSAO: ("des.leg.cfd.pressao", "Pa")}
NA_PAREDE = {VELOCIDADE: 0.0, PRESSAO: None}     # o que se sabe do campo nela


def _vizinhas_do_diametro(s: Secao, diametro: np.ndarray) -> np.ndarray:
    """(segmentos do diâmetro, 2): as duas células da seção que se encostam em cada um."""
    donas: dict[tuple[int, int], list[int]] = {}
    for celula, cantos in enumerate(secao_malha.quadrilateros(s).tolist()):
        for a, b in zip(cantos, cantos[1:] + cantos[:1]):
            donas.setdefault((min(a, b), max(a, b)), []).append(celula)
    return np.array([donas[min(a, b), max(a, b)] for a, b in zip(diametro.tolist(), diametro[1:].tolist())], dtype=np.int64)


def faces_do_corte(corte: PlanoDoCorte) -> FacesNoPapel:
    dos_tubos = [_da_grade(corte.papel(i, a, b)) for i, a, b in corte.partes()]
    paredes, do_alvo = corte.paredes()
    return FacesNoPapel(np.concatenate([*dos_tubos, *(corte.papel_das_avulsas(r.quadrilateros) for r in corte.retalhos)]),
                        numeradas(sum(len(q) for q in dos_tubos), [r.celulas for r in corte.retalhos]),
                        pontos_de([Tracado(tuple(paredes)), Tracado(tuple(do_alvo))]))


def _da_grade(xy: np.ndarray) -> np.ndarray:
    return np.stack([xy[:-1, :-1], xy[1:, :-1], xy[1:, 1:], xy[:-1, 1:]], axis=2).reshape(-1, 4, 2)


def nas_celulas_do_corte(res: ResultadoCFD, corte: PlanoDoCorte, por_tubo: list[np.ndarray]) -> np.ndarray:
    """(quadriláteros, 2): o que `por_tubo` tem em cada uma das duas células que se encostam em cada um, na ordem de `faces_do_corte`."""
    vizinhas = _vizinhas_do_diametro(res.malha.secao, corte.diametro)
    return np.concatenate([*(por_tubo[i][a:b][:, vizinhas].reshape(-1, 2) for i, a, b in corte.partes()),
                           *(por_tubo[-1][r.celulas] for r in corte.retalhos)])


def com_escala(des: Desenho, mapa: Mapa, chave: str, unidade: str, extremos: tuple[float, float] | None = None) -> None:
    """A faixa de cores embaixo do desenho e os extremos na legenda: os do papel ou os que se dão."""
    pontos = mapa.quadrilateros.reshape(-1, 2)
    (x0, y0), (x1, y1) = pontos.min(axis=0), pontos.max(axis=0)
    largura = max(x1 - x0, LARGURA_MINIMA_ESCALA * (y1 - y0))
    meio, y = (x0 + x1) / 2.0, y0 - FOLGA_ESCALA * largura
    a: Ponto = (float(meio - largura / 2.0), float(y))
    des.add(EscalaCores(a, (float(meio + largura / 2.0), float(y)), float(ESPESSURA_ESCALA * largura), mapa.faixa, chave, unidade))
    menor, maior = mapa.extremos() if extremos is None else extremos
    des.anotar(chave + "_minima", menor, unidade, "solver")
    des.anotar(chave + "_maxima", maior, unidade, "solver")


def desenhar_corte(res: ResultadoCFD, campos: CamposDaMalha, campo: str, exibicao: Exibicao = Exibicao()) -> Desenho:
    """`campo`: VELOCIDADE ou PRESSAO."""
    corte = plano_corte.do_corte(res)
    valores = nas_celulas_do_corte(res, corte, campos.velocidade if campo == VELOCIDADE else campos.pressao).mean(axis=1)
    mapa = faces_do_corte(corte).mapa(valores, exibicao, NA_PAREDE[campo])
    des = Desenho("cfd_campo")
    des.add(mapa, *corte.contorno())
    com_escala(des, mapa, *NOMES[campo])
    des.anotar("des.leg.cfd.desenhado", corte.janela.comprimento(), "m", "malha")
    des.notas += ["des.nota.cfd_campo_corte" if corte.plano else "des.nota.cfd_campo_esticado",
                  *(["des.nota.cfd_corte_projetado"] if corte.projeta else []), *(["des.nota.cfd_pressao"] if campo == PRESSAO else []),
                  *exibicao.notas(mapa.faixa, campo == VELOCIDADE)]
    return des


def desenhar_secao(res: ResultadoCFD, campos: CamposDaMalha, exibicao: Exibicao = Exibicao()) -> Desenho:
    """A velocidade na seção do meio do alvo, vista como em core/cfd/desenho_malha.py."""
    malha = res.malha
    plano = retalho.plano_da_secao(malha)
    if plano is not None:
        return _numa_fatia(malha, campos, plano, exibicao)
    i, k = janela_malha.estacao_do_meio(malha)
    tubo = malha.tubos[i]
    pontos, direita, cima = desenho_malha.no_papel_da_secao(tubo, k)
    camadas = campos.velocidade[i][max(k - 1, 0):min(k + 1, tubo.n_ao_longo)]
    da_haste = retalho.no_plano(malha, False) if desenho_malha.na_haste(malha, i, k) else []
    existem = ~np.isnan(camadas).any(axis=0)                 # na caixa de uma sonda a seção é a dos retalhos dela
    valores = np.concatenate([camadas.mean(axis=0)[existem], *(campos.velocidade[-1][r.celulas].mean(axis=1) for r in da_haste)])
    da_estacao = pontos[secao_malha.quadrilateros(malha.secao)[existem]]
    paredes = desenho_malha.da_haste(tubo, k, da_haste)
    faces = FacesNoPapel(np.concatenate([da_estacao, *(desenho_malha.no_papel(tubo, k, r.quadrilateros) for r in da_haste)]),
                         numeradas(len(da_estacao), [r.celulas for r in da_haste]),
                         np.concatenate([pontos[:malha.secao.n_volta], pontos_de(paredes)]))
    mapa = faces.mapa(valores, exibicao, NA_PAREDE[VELOCIDADE])
    des = Desenho("cfd_campo")
    raio = float(tubo.raios[k])
    des.add(mapa, Circulo((0.0, 0.0), raio, "parede"), *paredes,
            *desenho_malha.rotulo_do_lado(malha, i, k, direita, cima, raio))
    com_escala(des, mapa, *NOMES[VELOCIDADE])
    des.notas += ["des.nota.cfd_malha_secao", "des.nota.cfd_campo_secao", *exibicao.notas(mapa.faixa, True)]
    return des


def _numa_fatia(malha: Malha, campos: CamposDaMalha, plano: PlanoDaSecao, exibicao: Exibicao) -> Desenho:
    """A seção que não é uma estação de um tubo."""
    partes = retalho.no_plano(malha, False)
    valores = np.concatenate([campos.velocidade[-1][r.celulas].mean(axis=1) for r in partes])
    paredes = desenho_malha.contorno(plano, partes)
    faces = FacesNoPapel(np.concatenate([plano.papel(r.quadrilateros) for r in partes]), numeradas(0, [r.celulas for r in partes]), pontos_de(paredes))
    mapa = faces.mapa(valores, exibicao, NA_PAREDE[VELOCIDADE])
    des = Desenho("cfd_campo")
    des.add(mapa, *paredes)
    com_escala(des, mapa, *NOMES[VELOCIDADE])
    des.notas += ["des.nota.cfd_secao_choke", "des.nota.cfd_campo_fatia", *exibicao.notas(mapa.faixa, True)]
    return des
