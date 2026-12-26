"""O PAPEL DE UM CAMPO dado por células: as faces do corte pelo eixo (core/cfd/plano_corte.py) ou as da seção do meio do alvo, um quadrilátero por célula, as
duas células que se encostam em cada uma e o que vai por cima delas. Serve a qualquer campo: os do escoamento (core/cfd/desenho_campos.py), os de cada instante
dele (core/cfd/instantes_corte.py) e os que o usuário escreve (core/cfd/desenho_equacao.py).

O VALOR DE CADA FACE. O plano do corte passa entre as células: o de cada quadrilátero é a média das duas que se encostam nele, a interpolação linear do solver
num plano de simetria da malha. A seção é uma estação da malha, também entre duas camadas de células: a média das duas ou, na ponta de um tubo, a da camada que
ele tem ali. No corpo de um choke os planos não são linhas da malha, e na carcaça de um duto flexível o da seção não é: com uma cor por célula o valor é o da
célula que eles cortam, e com as cores suaves, o do lugar do plano dentro dela (core/cfd/no_corte.py).
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from core.cfd import desenho_malha, janela_malha, no_corte, ordem_celulas, plano_corte, retalho, secao_malha
from core.cfd.dominio import ResultadoCFD
from core.cfd.faces_no_papel import FacesNoPapel, numeradas, pontos_de
from core.cfd.malha_bloco import Malha
from core.cfd.no_corte import NoCorte
from core.cfd.plano_corte import PlanoDoCorte
from core.cfd.retalho import PlanoDaSecao
from core.cfd.secao_malha import Secao
from core.geometria.faixa import Faixa
from core.geometria.primitivas import Circulo, Desenho, EscalaCores, Mapa, Peca, Ponto, Tracado

ESPESSURA_ESCALA = 0.03       # a da faixa de cores, em fração da largura dela
FOLGA_ESCALA = 0.12           # a distância do desenho a ela, idem
LARGURA_MINIMA_ESCALA = 0.6   # um desenho mais alto que largo: a faixa tem pelo menos esta fração da altura dele


@dataclass(frozen=True)
class Papel:
    faces: FacesNoPapel
    # um campo arrumado por tubo (core/cfd/ordem_celulas.Lugares.em_ordem) → (Q + V, 2): o que ele tem nas duas células de cada quadrilátero e, depois, em
    # cada célula em volta das cortadas, duas vezes
    pegar: Callable[[list[np.ndarray]], np.ndarray]
    enfeites: tuple[Peca, ...]
    notas: tuple[str, ...]
    desenhado: float | None = None              # quanto da linha de centro o corte mostra [m]

    def desenhar(self, mapa: Mapa, chave: str, unidade: str, extremos: tuple[float, float] | None = None, nome: str = "") -> Desenho:
        """Com a faixa de cores embaixo e os extremos na legenda, os do papel ou os que se dão. `chave`: a do nome do campo; `nome`: o que o usuário lhe deu."""
        des = Desenho("cfd_campo")
        des.add(mapa, *self.enfeites, self._escala(mapa.faixa, chave, unidade, nome))
        for final, valor in zip(("_minima", "_maxima"), mapa.extremos() if extremos is None else extremos):
            des.anotar(chave + final, valor, unidade, "solver")
        des.notas += self.notas
        return des

    def _escala(self, faixa: Faixa, chave: str, unidade: str, nome: str) -> EscalaCores:
        pontos = self.faces.quadrilateros.reshape(-1, 2)
        (x0, y0), (x1, y1) = pontos.min(axis=0), pontos.max(axis=0)
        largura = max(x1 - x0, LARGURA_MINIMA_ESCALA * (y1 - y0))
        meio, y = (x0 + x1) / 2.0, y0 - FOLGA_ESCALA * largura
        a: Ponto = (float(meio - largura / 2.0), float(y))
        return EscalaCores(a, (float(meio + largura / 2.0), float(y)), float(ESPESSURA_ESCALA * largura), faixa, chave, unidade, nome)


# ---- o corte pelo eixo -----------------------------------------------------------------------------------------------------------------------------
def do_corte(res: ResultadoCFD) -> Papel:
    corte = plano_corte.do_corte(res)
    dos_tubos = [_da_grade(corte.papel(parte)) for parte in corte.partes()]
    paredes, do_alvo = corte.paredes()
    inteiras = sum(len(q) for q in dos_tubos)
    cortadas = no_corte.montar(res.malha, corte.retalhos, inteiras)
    faces = FacesNoPapel(np.concatenate([*dos_tubos, *(corte.papel_das_avulsas(r.quadrilateros) for r in corte.retalhos)]),
                         numeradas(inteiras, [r.celulas for r in corte.retalhos]), pontos_de([Tracado(tuple(paredes)), Tracado(tuple(do_alvo))]), cortadas)
    vizinhas = _vizinhas_do_diametro(res.malha.secao, corte.diametro)

    def pegar(por_tubo: list[np.ndarray]) -> np.ndarray:
        return np.concatenate([*(por_tubo[i][a:b][:, vizinhas[fora:len(vizinhas) - fora]].reshape(-1, 2) for i, a, b, fora in corte.partes()),
                               *(por_tubo[-1][r.celulas] for r in corte.retalhos), *_em_volta(res.malha, cortadas, por_tubo)])

    return Papel(faces, pegar, tuple(corte.contorno()), _notas_do_corte(corte), corte.janela.comprimento())


def _em_volta(malha: Malha, cortadas: NoCorte | None, por_tubo: list[np.ndarray]) -> list[np.ndarray]:
    """(V, 2): o de cada uma das células em volta, duas vezes. Nenhum quando o plano não corta nenhuma."""
    if cortadas is None:
        return []
    return [np.repeat(ordem_celulas.lugares(malha).no_solver(por_tubo)[cortadas.celulas][:, None], 2, axis=1)]


def _notas_do_corte(corte: PlanoDoCorte) -> tuple[str, ...]:
    return ("des.nota.cfd_campo_corte" if corte.plano else "des.nota.cfd_campo_esticado", *(["des.nota.cfd_corte_projetado"] if corte.projeta else []),
            *retalho.notas_do_solido(corte.retalhos))


def _vizinhas_do_diametro(s: Secao, diametro: np.ndarray) -> np.ndarray:
    """(segmentos do diâmetro, 2): as duas células da seção que se encostam em cada um."""
    donas: dict[tuple[int, int], list[int]] = {}
    for celula, cantos in enumerate(secao_malha.quadrilateros(s).tolist()):
        for a, b in zip(cantos, cantos[1:] + cantos[:1]):
            donas.setdefault((min(a, b), max(a, b)), []).append(celula)
    return np.array([donas[min(a, b), max(a, b)] for a, b in zip(diametro.tolist(), diametro[1:].tolist())], dtype=np.int64)


def _da_grade(xy: np.ndarray) -> np.ndarray:
    return np.stack([xy[:-1, :-1], xy[1:, :-1], xy[1:, 1:], xy[:-1, 1:]], axis=2).reshape(-1, 4, 2)


# ---- a seção do meio do alvo -------------------------------------------------------------------------------------------------------------------------
def da_secao(res: ResultadoCFD) -> Papel:
    """Vista como em core/cfd/desenho_malha.py."""
    malha = res.malha
    plano = retalho.plano_da_secao(malha)
    if plano is not None:
        return _numa_fatia(malha, plano)
    i, k = janela_malha.estacao_do_meio(malha)
    tubo = malha.tubos[i]
    camadas = np.array([max(k - 1, 0), min(k, tubo.n_ao_longo - 1)])
    pontos, direita, cima = desenho_malha.no_papel_da_secao(tubo, k)
    das_avulsas = retalho.no_plano(malha, False) if desenho_malha.nas_avulsas(malha, i, k) else []
    redonda = desenho_malha.redonda(malha, i, k)
    numeros = ordem_celulas.lugares(malha).em_ordem(malha, np.arange(malha.n_celulas))
    existem = (numeros[i][camadas] >= 0).all(axis=0)         # na caixa de uma sonda ou de uma carcaça falta o que é delas
    da_estacao = pontos[secao_malha.quadrilateros(malha.secao)[existem]]
    paredes = desenho_malha.das_avulsas(tubo, k, das_avulsas)
    cortadas = no_corte.montar(malha, das_avulsas, len(da_estacao))
    faces = FacesNoPapel(np.concatenate([da_estacao, *(desenho_malha.no_papel(tubo, k, r.quadrilateros) for r in das_avulsas)]),
                         numeradas(len(da_estacao), [r.celulas for r in das_avulsas]),
                         np.concatenate([pontos[:malha.secao.n_volta if redonda else 0], pontos_de(paredes)]), cortadas)

    def pegar(por_tubo: list[np.ndarray]) -> np.ndarray:
        return np.concatenate([por_tubo[i][camadas][:, existem].T, *(por_tubo[-1][r.celulas] for r in das_avulsas), *_em_volta(malha, cortadas, por_tubo)])

    circulo = [Circulo((0.0, 0.0), float(tubo.raios[k]), "parede")] if redonda else []
    rotulo = desenho_malha.rotulo_do_lado(malha, i, k, direita, cima, desenho_malha.raio_desenhado(tubo, k, das_avulsas))
    return Papel(faces, pegar, (*circulo, *desenho_malha.contorno_das_avulsas(tubo, k, das_avulsas), *rotulo),
                 (*desenho_malha.notas_da_secao(malha, i, k, das_avulsas), "des.nota.cfd_campo_secao" if cortadas is None else "des.nota.cfd_campo_cortado"))


def _numa_fatia(malha: Malha, plano: PlanoDaSecao) -> Papel:
    """A seção que não é uma estação de um tubo."""
    partes = retalho.no_plano(malha, False)
    paredes = desenho_malha.contorno(plano, partes)
    cortadas = no_corte.montar(malha, partes, 0)
    faces = FacesNoPapel(np.concatenate([plano.papel(r.quadrilateros) for r in partes]), numeradas(0, [r.celulas for r in partes]), pontos_de(paredes),
                         cortadas)
    return Papel(faces, lambda por_tubo: np.concatenate([*(por_tubo[-1][r.celulas] for r in partes), *_em_volta(malha, cortadas, por_tubo)]),
                 tuple(paredes), ("des.nota.cfd_secao_choke",))
